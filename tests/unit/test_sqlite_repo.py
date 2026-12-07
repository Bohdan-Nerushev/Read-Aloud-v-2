"""Unit tests for SqliteJobRepository WAL mode, CRUD, ordering, and snapshots."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from read_aloud.domain.configs import ExportFormat
from read_aloud.domain.models import Chunk, ChunkStatus, EngineSnapshot, Job, JobStatus
from read_aloud.domain.ports import JobRepositoryPort
from read_aloud.infrastructure.persistence.sqlite_repo import SqliteJobRepository


def _make_job(
    job_id: str,
    tmp_path: Path,
    *,
    queue_order: int = 0,
    engine_id: str = "piper",
    config: dict[str, object] | None = None,
) -> Job:
    return Job(
        id=job_id,
        source_path=tmp_path / f"{job_id}.txt",
        source_name=f"{job_id}.txt",
        output_name=f"{job_id}_out",
        output_dir=tmp_path / "final",
        export_format=ExportFormat.MP3,
        engine_snapshot=EngineSnapshot(
            engine_id=engine_id,
            display_name=engine_id.title(),
            config=dict(config or {"voice": "uk_UA-lada-x_low"}),
        ),
        status=JobStatus.QUEUED,
        queue_order=queue_order,
        total_chunks=2,
        completed_chunks=0,
        workspace_dir=tmp_path / "jobs" / job_id,
    )


def test_sqlite_repo_implements_port_and_enables_wal_pragmas(tmp_path: Path) -> None:
    db_path = tmp_path / "state.db"
    with SqliteJobRepository(db_path) as repo:
        assert isinstance(repo, JobRepositoryPort)
        mode = repo._conn.execute("PRAGMA journal_mode;").fetchone()[0]
        fk = repo._conn.execute("PRAGMA foreign_keys;").fetchone()[0]
        busy = repo._conn.execute("PRAGMA busy_timeout;").fetchone()[0]
        assert str(mode).lower() == "wal"
        assert fk == 1
        assert busy == 5000


def test_job_and_chunk_crud_snapshot_and_cascade_delete(tmp_path: Path) -> None:
    db_path = tmp_path / "state.db"
    with SqliteJobRepository(db_path) as repo:
        job = _make_job("01JOB_A", tmp_path, config={"voice": "uk_UA", "workers": 3})
        chunks = [
            Chunk(index=0, text="Sentence one.", paragraph_end=False),
            Chunk(index=1, text="Sentence two.", paragraph_end=True),
        ]
        repo.create_job(job, chunks)

        fetched = repo.get_job("01JOB_A")
        assert fetched is not None
        assert fetched.engine_snapshot.engine_id == "piper"
        assert fetched.engine_snapshot.config == {"voice": "uk_UA", "workers": 3}
        assert fetched.export_format == ExportFormat.MP3

        # Update chunk and job progress/status.
        chunk_wav = tmp_path / "chunk_00001.wav"
        repo.update_chunk_status(
            "01JOB_A", 0, ChunkStatus.DONE, audio_path=chunk_wav, duration_sec=1.5
        )
        repo.update_job_progress("01JOB_A", 1)
        repo.update_job_status(
            "01JOB_A", JobStatus.COMPLETED, output_path=tmp_path / "final" / "01JOB_A_out.mp3"
        )

        updated = repo.get_job("01JOB_A")
        assert updated is not None
        assert updated.status == JobStatus.COMPLETED
        assert updated.completed_chunks == 1
        assert updated.output_path == tmp_path / "final" / "01JOB_A_out.mp3"

        fetched_chunks = repo.get_chunks("01JOB_A")
        assert len(fetched_chunks) == 2
        assert fetched_chunks[0].status == ChunkStatus.DONE
        assert fetched_chunks[0].audio_path == chunk_wav
        assert fetched_chunks[0].duration_sec == pytest.approx(1.5)
        assert fetched_chunks[1].paragraph_end is True

        # Deleting job cascades to job_chunks.
        repo.delete_job("01JOB_A")
        assert repo.get_job("01JOB_A") is None
        assert repo.get_chunks("01JOB_A") == []


def test_queue_ordering_and_app_state_persist_across_reopen(tmp_path: Path) -> None:
    db_path = tmp_path / "state.db"
    with SqliteJobRepository(db_path) as repo:
        for idx, job_id in enumerate(("01JOB_1", "01JOB_2", "01JOB_3")):
            repo.create_job(_make_job(job_id, tmp_path, queue_order=idx), [])

        repo.update_queue_order(["01JOB_3", "01JOB_1", "01JOB_2"])
        repo.set_app_state("global_paused", "true")
        repo.set_app_state("global_paused", "false")

    # Reopen a fresh repository instance on the same WAL database.
    with SqliteJobRepository(db_path) as reopened:
        assert [j.id for j in reopened.list_jobs()] == ["01JOB_3", "01JOB_1", "01JOB_2"]
        assert reopened.get_app_state("global_paused") == "false"
        assert reopened.get_app_state("missing_key") is None

    # Verify raw sqlite3 sees persisted data too.
    raw_conn = sqlite3.connect(str(db_path))
    try:
        count = raw_conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
        assert count == 3
    finally:
        raw_conn.close()
