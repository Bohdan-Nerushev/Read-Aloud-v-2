"""Isolated ULID job workspace management with atomic writes and path confinement."""

from __future__ import annotations

import json
import os
import shutil
from collections.abc import Sequence
from pathlib import Path
from typing import Final

from ulid import ULID

from read_aloud.domain.errors import StorageError
from read_aloud.domain.models import Chunk, ChunkStatus

CHUNKS_FILENAME: Final[str] = "chunks.json"
AUDIO_CHUNKS_DIRNAME: Final[str] = "audio_chunks"


def atomic_write_bytes(target_path: Path, data: bytes) -> Path:
    """Write bytes atomically using .tmp -> flush + fsync -> os.replace."""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target_path.with_name(f"{target_path.name}.tmp")
    try:
        with tmp_path.open("wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, target_path)
    except OSError as exc:
        tmp_path.unlink(missing_ok=True)
        raise StorageError(f"Atomic write failed for '{target_path}': {exc}") from exc
    return target_path


def atomic_write_text(target_path: Path, content: str, encoding: str = "utf-8") -> Path:
    """Write UTF-8 text atomically using .tmp -> flush + fsync -> os.replace."""
    return atomic_write_bytes(target_path, content.encode(encoding))


class JobWorkspaceManager:
    """Manages isolated per-job ULID directories under the XDG state jobs root."""

    def __init__(self, jobs_root: Path) -> None:
        self._jobs_root = jobs_root

    @property
    def jobs_root(self) -> Path:
        return self._jobs_root

    def create_workspace(self, job_id: str | None = None) -> Path:
        """Create an isolated ULID workspace directory with an audio_chunks subdirectory."""
        ulid_str = str(ULID()) if job_id is None else job_id.strip()
        if not ulid_str or "/" in ulid_str or "\\" in ulid_str or ulid_str in {".", ".."}:
            raise StorageError(f"Invalid workspace job identifier: '{job_id}'")

        self._jobs_root.mkdir(parents=True, exist_ok=True)
        workspace_dir = self._jobs_root / ulid_str
        self._ensure_confined(workspace_dir)

        try:
            workspace_dir.mkdir(parents=True, exist_ok=False)
            (workspace_dir / AUDIO_CHUNKS_DIRNAME).mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise StorageError(f"Failed to create workspace '{workspace_dir}': {exc}") from exc
        return workspace_dir

    def chunk_audio_path(self, workspace_dir: Path, chunk_index: int) -> Path:
        """Return the canonical 1-based WAV path (audio_chunks/chunk_00001.wav) for a chunk."""
        if chunk_index < 0:
            raise StorageError(f"Chunk index must be non-negative, got {chunk_index}")
        return workspace_dir / AUDIO_CHUNKS_DIRNAME / f"chunk_{chunk_index + 1:05d}.wav"

    def save_chunks(self, workspace_dir: Path, chunks: Sequence[Chunk]) -> Path:
        """Atomically persist chunk text and metadata to workspace/chunks.json."""
        self._ensure_confined(workspace_dir)
        payload = [
            {
                "index": chunk.index,
                "text": chunk.text,
                "paragraph_end": chunk.paragraph_end,
                "status": chunk.status.value,
                "audio_path": str(chunk.audio_path) if chunk.audio_path is not None else None,
                "duration_sec": chunk.duration_sec,
                "error": chunk.error,
            }
            for chunk in chunks
        ]
        return atomic_write_text(
            workspace_dir / CHUNKS_FILENAME,
            json.dumps(payload, ensure_ascii=False, indent=2),
        )

    def load_chunks(self, workspace_dir: Path) -> list[Chunk]:
        """Load persisted chunks from workspace/chunks.json."""
        self._ensure_confined(workspace_dir)
        chunks_file = workspace_dir / CHUNKS_FILENAME
        try:
            raw = json.loads(chunks_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise StorageError(f"Failed to load chunks from '{chunks_file}': {exc}") from exc

        return [
            Chunk(
                index=int(item["index"]),
                text=str(item["text"]),
                paragraph_end=bool(item.get("paragraph_end", False)),
                status=ChunkStatus(item.get("status", ChunkStatus.PENDING.value)),
                audio_path=Path(item["audio_path"]) if item.get("audio_path") else None,
                duration_sec=float(item["duration_sec"]) if item.get("duration_sec") is not None else None,
                error=item.get("error"),
            )
            for item in raw
        ]

    def delete_workspace(self, workspace_dir: Path) -> bool:
        """Safely delete a job workspace after verifying strict confinement inside jobs_root."""
        resolved_target = self._ensure_confined(workspace_dir)
        if not resolved_target.exists():
            return False
        try:
            shutil.rmtree(resolved_target)
        except OSError as exc:
            raise StorageError(f"Failed to delete workspace '{resolved_target}': {exc}") from exc
        return True

    def cleanup_tmp_files(self, workspace_dir: Path) -> int:
        """Remove leftover *.tmp files inside a workspace directory and return the count removed."""
        return self._cleanup_patterns(workspace_dir, ("*.tmp",))

    def cleanup_stale_artifacts(self, workspace_dir: Path) -> int:
        """Remove leftover *.tmp and *.raw.wav files inside a confined workspace directory."""
        return self._cleanup_patterns(workspace_dir, ("*.tmp", "*.raw.wav"))

    def cleanup_orphaned_workspaces(self, active_workspace_dirs: set[Path]) -> int:
        """Delete top-level subdirectories under jobs_root not referenced by any active job."""
        if not self._jobs_root.exists():
            return 0
        resolved_active = {path.resolve() for path in active_workspace_dirs}
        removed = 0
        for entry in self._jobs_root.iterdir():
            if not entry.is_dir():
                continue
            if entry.resolve() not in resolved_active and self.delete_workspace(entry):
                removed += 1
        return removed

    def _cleanup_patterns(self, workspace_dir: Path, patterns: tuple[str, ...]) -> int:
        resolved_target = self._ensure_confined(workspace_dir)
        if not resolved_target.exists():
            return 0

        removed = 0
        for pattern in patterns:
            for artifact in resolved_target.rglob(pattern):
                if artifact.is_file():
                    try:
                        artifact.unlink()
                        removed += 1
                    except OSError as exc:
                        raise StorageError(f"Failed to remove temp file '{artifact}': {exc}") from exc
        return removed

    def _ensure_confined(self, workspace_dir: Path) -> Path:
        resolved_root = self._jobs_root.resolve()
        resolved_target = workspace_dir.resolve()
        if resolved_target == resolved_root or not resolved_target.is_relative_to(resolved_root):
            raise StorageError(
                f"Workspace path '{workspace_dir}' escapes managed jobs root '{self._jobs_root}'."
            )
        return resolved_target
