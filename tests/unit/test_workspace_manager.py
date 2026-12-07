"""Unit tests for JobWorkspaceManager isolation, atomic writes, and path confinement."""

from __future__ import annotations

from pathlib import Path

import pytest

from read_aloud.domain.errors import StorageError
from read_aloud.domain.models import Chunk, ChunkStatus
from read_aloud.infrastructure.persistence.workspace_manager import (
    JobWorkspaceManager,
    atomic_write_bytes,
    atomic_write_text,
)


def test_duplicate_filename_imports_get_distinct_ulid_workspaces(tmp_path: Path) -> None:
    mgr = JobWorkspaceManager(tmp_path / "jobs")

    ws1 = mgr.create_workspace()
    ws2 = mgr.create_workspace()

    assert ws1 != ws2
    assert ws1.parent == mgr.jobs_root
    assert ws2.parent == mgr.jobs_root
    assert (ws1 / "audio_chunks").is_dir()
    assert (ws2 / "audio_chunks").is_dir()
    assert mgr.chunk_audio_path(ws1, 0) == ws1 / "audio_chunks" / "chunk_00001.wav"
    assert mgr.chunk_audio_path(ws2, 41) == ws2 / "audio_chunks" / "chunk_00042.wav"


def test_save_and_load_chunks_is_atomic_and_round_trips(tmp_path: Path) -> None:
    mgr = JobWorkspaceManager(tmp_path / "jobs")
    ws = mgr.create_workspace()
    chunks = [
        Chunk(index=0, text="Перший абзац.", paragraph_end=True, status=ChunkStatus.PENDING),
        Chunk(
            index=1,
            text="Другий абзац.",
            paragraph_end=False,
            status=ChunkStatus.DONE,
            audio_path=mgr.chunk_audio_path(ws, 1),
            duration_sec=2.45,
        ),
    ]

    saved_path = mgr.save_chunks(ws, chunks)
    assert saved_path == ws / "chunks.json"
    assert list(ws.rglob("*.tmp")) == []

    loaded = mgr.load_chunks(ws)
    assert len(loaded) == 2
    assert loaded[0].text == "Перший абзац."
    assert loaded[0].paragraph_end is True
    assert loaded[1].status == ChunkStatus.DONE
    assert loaded[1].audio_path == mgr.chunk_audio_path(ws, 1)
    assert loaded[1].duration_sec == pytest.approx(2.45)


def test_atomic_write_helpers_leave_no_tmp_files(tmp_path: Path) -> None:
    bin_target = tmp_path / "sub" / "data.bin"
    txt_target = tmp_path / "sub" / "notes.txt"

    atomic_write_bytes(bin_target, b"\x01\x02\x03")
    atomic_write_text(txt_target, "Привіт, світе!")

    assert bin_target.read_bytes() == b"\x01\x02\x03"
    assert txt_target.read_text(encoding="utf-8") == "Привіт, світе!"
    assert list(tmp_path.rglob("*.tmp")) == []


def test_delete_workspace_removes_confined_dir_and_rejects_escapes(tmp_path: Path) -> None:
    jobs_root = tmp_path / "jobs"
    outside_dir = tmp_path / "outside_important"
    outside_dir.mkdir(parents=True)
    sentinel = outside_dir / "keep.txt"
    sentinel.write_text("do not delete", encoding="utf-8")

    mgr = JobWorkspaceManager(jobs_root)
    ws = mgr.create_workspace()
    (ws / "audio_chunks" / "chunk_00001.wav").write_bytes(b"RIFF")

    # Reject deleting jobs_root itself.
    with pytest.raises(StorageError):
        mgr.delete_workspace(jobs_root)

    # Reject deleting parent or traversal path.
    with pytest.raises(StorageError):
        mgr.delete_workspace(outside_dir)
    with pytest.raises(StorageError):
        mgr.delete_workspace(jobs_root / ".." / "outside_important")

    # Reject symlink inside jobs_root pointing outside.
    escape_link = jobs_root / "symlink_escape"
    escape_link.symlink_to(outside_dir)
    with pytest.raises(StorageError):
        mgr.delete_workspace(escape_link)

    assert sentinel.exists()

    # Valid confined workspace deletes cleanly.
    assert mgr.delete_workspace(ws) is True
    assert not ws.exists()
    assert mgr.delete_workspace(ws) is False


def test_cleanup_tmp_files_removes_only_tmp_artifacts(tmp_path: Path) -> None:
    mgr = JobWorkspaceManager(tmp_path / "jobs")
    ws = mgr.create_workspace()

    keep_wav = ws / "audio_chunks" / "chunk_00001.wav"
    keep_wav.write_bytes(b"valid")
    tmp1 = ws / "chunks.json.tmp"
    tmp2 = ws / "audio_chunks" / "chunk_00002.wav.tmp"
    tmp1.write_text("partial", encoding="utf-8")
    tmp2.write_bytes(b"partial")

    removed = mgr.cleanup_tmp_files(ws)
    assert removed == 2
    assert keep_wav.exists()
    assert not tmp1.exists()
    assert not tmp2.exists()
