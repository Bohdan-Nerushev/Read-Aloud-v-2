"""Startup crash recovery and workspace reconciliation service."""

from __future__ import annotations

import logging
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

from read_aloud.application.event_bus import EventBus
from read_aloud.domain.models import Chunk, ChunkStatus, JobStatus
from read_aloud.domain.ports import JobRepositoryPort

_logger = logging.getLogger("read_aloud")

_INTERRUPTED_JOB_STATUSES = frozenset(
    {JobStatus.RUNNING, JobStatus.POST_PROCESSING, JobStatus.CANCELLING}
)
_TERMINAL_JOB_STATUSES = frozenset({JobStatus.COMPLETED, JobStatus.CANCELLED})


class WorkspacePort(Protocol):
    """Minimal workspace operations required by application services."""

    def create_workspace(self, job_id: str | None = None) -> Path: ...

    def save_chunks(self, workspace_dir: Path, chunks: Sequence[Chunk]) -> Path: ...

    def delete_workspace(self, workspace_dir: Path) -> bool: ...

    def cleanup_tmp_files(self, workspace_dir: Path) -> int: ...


@dataclass(slots=True)
class RecoveryReport:
    """Summary of crash recovery actions performed on startup."""

    recovered_job_ids: list[str] = field(default_factory=list)
    reset_chunks: int = 0
    removed_tmp_files: int = 0
    removed_orphaned_workspaces: int = 0


class RecoveryService:
    """Reconciles interrupted jobs, stale *.tmp files, and chunk integrity on startup."""

    def __init__(
        self,
        repo: JobRepositoryPort,
        workspace_manager: WorkspacePort,
        event_bus: EventBus | None = None,
    ) -> None:
        self._repo = repo
        self._workspace_manager = workspace_manager
        self._event_bus = event_bus

    def reconcile(self) -> RecoveryReport:
        """Transition interrupted jobs to PAUSED, clean stale artifacts, and verify DONE chunks."""
        report = RecoveryReport()
        active_workspace_dirs: set[Path] = set()
        cleanup_stale = getattr(self._workspace_manager, "cleanup_stale_artifacts", None)

        for job in self._repo.list_jobs():
            if job.workspace_dir is not None:
                active_workspace_dirs.add(job.workspace_dir)

            if job.status in _TERMINAL_JOB_STATUSES:
                continue

            if job.workspace_dir and job.workspace_dir.exists():
                if callable(cleanup_stale):
                    report.removed_tmp_files += cleanup_stale(job.workspace_dir)
                else:
                    report.removed_tmp_files += self._workspace_manager.cleanup_tmp_files(
                        job.workspace_dir
                    )

            chunks = self._repo.get_chunks(job.id)
            valid_done = 0

            for chunk in chunks:
                if chunk.status == ChunkStatus.RUNNING:
                    self._repo.update_chunk_status(job.id, chunk.index, ChunkStatus.PENDING)
                    report.reset_chunks += 1
                elif chunk.status == ChunkStatus.DONE:
                    if _chunk_file_is_valid(chunk.audio_path):
                        valid_done += 1
                    else:
                        self._repo.update_chunk_status(job.id, chunk.index, ChunkStatus.PENDING)
                        report.reset_chunks += 1

            if valid_done != job.completed_chunks:
                self._repo.update_job_progress(job.id, valid_done)

            if job.status in _INTERRUPTED_JOB_STATUSES:
                self._repo.update_job_status(job.id, JobStatus.PAUSED)
                report.recovered_job_ids.append(job.id)

        cleanup_orphaned = getattr(self._workspace_manager, "cleanup_orphaned_workspaces", None)
        if callable(cleanup_orphaned):
            report.removed_orphaned_workspaces = cleanup_orphaned(active_workspace_dirs)

        _logger.info(
            "Startup recovery reconcile completed",
            extra={
                "recovered_count": len(report.recovered_job_ids),
                "reset_chunks": report.reset_chunks,
                "removed_tmp_files": report.removed_tmp_files,
                "removed_orphaned_workspaces": report.removed_orphaned_workspaces,
            },
        )

        if self._event_bus is not None:
            self._event_bus.publish(
                "recovery.completed",
                {
                    "recovered_job_ids": list(report.recovered_job_ids),
                    "reset_chunks": report.reset_chunks,
                    "removed_tmp_files": report.removed_tmp_files,
                    "removed_orphaned_workspaces": report.removed_orphaned_workspaces,
                },
            )
        return report


def _chunk_file_is_valid(audio_path: Path | None) -> bool:
    if audio_path is None:
        return False
    try:
        return audio_path.is_file() and audio_path.stat().st_size > 0
    except OSError:
        return False
