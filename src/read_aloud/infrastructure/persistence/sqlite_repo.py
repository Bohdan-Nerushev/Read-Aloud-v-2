"""SQLite WAL repository implementing JobRepositoryPort."""

from __future__ import annotations

import json
import sqlite3
import threading
from collections.abc import Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Final

from read_aloud.domain.configs import ExportFormat
from read_aloud.domain.errors import StorageError
from read_aloud.domain.models import Chunk, ChunkStatus, EngineSnapshot, Job, JobStatus

_SCHEMA_SQL: Final[str] = """
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    source_path TEXT NOT NULL,
    source_name TEXT NOT NULL,
    output_name TEXT NOT NULL,
    output_dir TEXT NOT NULL,
    export_format TEXT NOT NULL,
    engine_snapshot_json TEXT NOT NULL,
    status TEXT NOT NULL,
    queue_order INTEGER NOT NULL,
    total_chunks INTEGER NOT NULL,
    completed_chunks INTEGER NOT NULL,
    workspace_dir TEXT NOT NULL,
    output_path TEXT,
    error_message TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS job_chunks (
    job_id TEXT NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL,
    text TEXT NOT NULL,
    paragraph_end INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL,
    audio_path TEXT,
    duration_sec REAL,
    error TEXT,
    PRIMARY KEY (job_id, chunk_index)
);

CREATE INDEX IF NOT EXISTS idx_jobs_queue_order ON jobs (queue_order, created_at);
CREATE INDEX IF NOT EXISTS idx_job_chunks_job_status ON job_chunks (job_id, status);

CREATE TABLE IF NOT EXISTS app_state (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class SqliteJobRepository:
    """Thread-safe SQLite WAL persistence adapter for jobs, chunks, and app_state."""

    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path
        self._lock = threading.RLock()
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            self._conn = sqlite3.connect(
                str(self._db_path),
                timeout=5.0,
                check_same_thread=False,
            )
            self._conn.row_factory = sqlite3.Row
            self._configure_pragmas()
            self._init_schema()
        except sqlite3.Error as exc:
            raise StorageError(f"Failed to initialize SQLite database '{db_path}': {exc}") from exc

    @property
    def db_path(self) -> Path:
        return self._db_path

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def __enter__(self) -> SqliteJobRepository:
        return self

    def __exit__(self, exc_type: object, exc_val: object, exc_tb: object) -> None:
        self.close()

    def create_job(self, job: Job, chunks: Sequence[Chunk]) -> None:
        snapshot_json = json.dumps(job.engine_snapshot.to_dict(), ensure_ascii=False)
        created_iso = job.created_at.isoformat()
        updated_iso = job.updated_at.isoformat()

        with self._lock:
            try:
                with self._conn:
                    self._conn.execute(
                        """
                        INSERT INTO jobs (
                            id, source_path, source_name, output_name, output_dir,
                            export_format, engine_snapshot_json, status, queue_order,
                            total_chunks, completed_chunks, workspace_dir, output_path,
                            error_message, created_at, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            job.id,
                            str(job.source_path),
                            job.source_name,
                            job.output_name,
                            str(job.output_dir),
                            job.export_format.value,
                            snapshot_json,
                            job.status.value,
                            job.queue_order,
                            job.total_chunks,
                            job.completed_chunks,
                            str(job.workspace_dir),
                            str(job.output_path) if job.output_path is not None else None,
                            job.error_message,
                            created_iso,
                            updated_iso,
                        ),
                    )
                    self._conn.executemany(
                        """
                        INSERT INTO job_chunks (
                            job_id, chunk_index, text, paragraph_end,
                            status, audio_path, duration_sec, error
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        [
                            (
                                job.id,
                                chunk.index,
                                chunk.text,
                                1 if chunk.paragraph_end else 0,
                                chunk.status.value,
                                str(chunk.audio_path) if chunk.audio_path is not None else None,
                                chunk.duration_sec,
                                chunk.error,
                            )
                            for chunk in chunks
                        ],
                    )
            except sqlite3.Error as exc:
                raise StorageError(f"Failed to create job '{job.id}': {exc}") from exc

    def get_job(self, job_id: str) -> Job | None:
        with self._lock:
            try:
                row = self._conn.execute(
                    "SELECT * FROM jobs WHERE id = ?",
                    (job_id,),
                ).fetchone()
            except sqlite3.Error as exc:
                raise StorageError(f"Failed to fetch job '{job_id}': {exc}") from exc
        return _row_to_job(row) if row is not None else None

    def list_jobs(self) -> list[Job]:
        with self._lock:
            try:
                rows = self._conn.execute(
                    "SELECT * FROM jobs ORDER BY queue_order ASC, created_at ASC"
                ).fetchall()
            except sqlite3.Error as exc:
                raise StorageError(f"Failed to list jobs: {exc}") from exc
        return [_row_to_job(row) for row in rows]

    def update_job_status(
        self,
        job_id: str,
        status: JobStatus,
        *,
        error_message: str | None = None,
        output_path: Path | None = None,
    ) -> None:
        with self._lock:
            try:
                with self._conn:
                    self._conn.execute(
                        """
                        UPDATE jobs
                        SET status = ?,
                            error_message = ?,
                            output_path = COALESCE(?, output_path),
                            updated_at = ?
                        WHERE id = ?
                        """,
                        (
                            status.value,
                            error_message,
                            str(output_path) if output_path is not None else None,
                            _utc_now_iso(),
                            job_id,
                        ),
                    )
            except sqlite3.Error as exc:
                raise StorageError(f"Failed to update status for job '{job_id}': {exc}") from exc

    def update_job_progress(self, job_id: str, completed_chunks: int) -> None:
        with self._lock:
            try:
                with self._conn:
                    self._conn.execute(
                        "UPDATE jobs SET completed_chunks = ?, updated_at = ? WHERE id = ?",
                        (completed_chunks, _utc_now_iso(), job_id),
                    )
            except sqlite3.Error as exc:
                raise StorageError(f"Failed to update progress for job '{job_id}': {exc}") from exc

    def update_job_engine_snapshot(self, job_id: str, snapshot: EngineSnapshot) -> None:
        """Replace a paused/failed job's bound engine snapshot (e.g. OOM fallback)."""
        with self._lock:
            try:
                with self._conn:
                    self._conn.execute(
                        "UPDATE jobs SET engine_snapshot_json = ?, updated_at = ? WHERE id = ?",
                        (json.dumps(snapshot.to_dict(), ensure_ascii=False), _utc_now_iso(), job_id),
                    )
            except sqlite3.Error as exc:
                raise StorageError(
                    f"Failed to update engine snapshot for job '{job_id}': {exc}"
                ) from exc

    def update_queue_order(self, ordered_job_ids: Sequence[str]) -> None:
        now = _utc_now_iso()
        with self._lock:
            try:
                with self._conn:
                    self._conn.executemany(
                        "UPDATE jobs SET queue_order = ?, updated_at = ? WHERE id = ?",
                        [(idx, now, job_id) for idx, job_id in enumerate(ordered_job_ids)],
                    )
            except sqlite3.Error as exc:
                raise StorageError(f"Failed to update queue order: {exc}") from exc

    def delete_job(self, job_id: str) -> None:
        with self._lock:
            try:
                with self._conn:
                    self._conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
            except sqlite3.Error as exc:
                raise StorageError(f"Failed to delete job '{job_id}': {exc}") from exc

    def get_chunks(self, job_id: str) -> list[Chunk]:
        with self._lock:
            try:
                rows = self._conn.execute(
                    "SELECT * FROM job_chunks WHERE job_id = ? ORDER BY chunk_index ASC",
                    (job_id,),
                ).fetchall()
            except sqlite3.Error as exc:
                raise StorageError(f"Failed to fetch chunks for job '{job_id}': {exc}") from exc
        return [_row_to_chunk(row) for row in rows]

    def update_chunk_status(
        self,
        job_id: str,
        chunk_index: int,
        status: ChunkStatus,
        *,
        audio_path: Path | None = None,
        duration_sec: float | None = None,
        error: str | None = None,
    ) -> None:
        with self._lock:
            try:
                with self._conn:
                    self._conn.execute(
                        """
                        UPDATE job_chunks
                        SET status = ?, audio_path = ?, duration_sec = ?, error = ?
                        WHERE job_id = ? AND chunk_index = ?
                        """,
                        (
                            status.value,
                            str(audio_path) if audio_path is not None else None,
                            duration_sec,
                            error,
                            job_id,
                            chunk_index,
                        ),
                    )
            except sqlite3.Error as exc:
                raise StorageError(
                    f"Failed to update chunk {chunk_index} for job '{job_id}': {exc}"
                ) from exc

    def get_app_state(self, key: str) -> str | None:
        with self._lock:
            try:
                row = self._conn.execute(
                    "SELECT value FROM app_state WHERE key = ?",
                    (key,),
                ).fetchone()
            except sqlite3.Error as exc:
                raise StorageError(f"Failed to read app_state '{key}': {exc}") from exc
        return str(row["value"]) if row is not None else None

    def set_app_state(self, key: str, value: str) -> None:
        with self._lock:
            try:
                with self._conn:
                    self._conn.execute(
                        """
                        INSERT INTO app_state (key, value, updated_at)
                        VALUES (?, ?, ?)
                        ON CONFLICT(key) DO UPDATE SET
                            value = excluded.value,
                            updated_at = excluded.updated_at
                        """,
                        (key, value, _utc_now_iso()),
                    )
            except sqlite3.Error as exc:
                raise StorageError(f"Failed to write app_state '{key}': {exc}") from exc

    def _configure_pragmas(self) -> None:
        self._conn.execute("PRAGMA journal_mode=WAL;")
        self._conn.execute("PRAGMA foreign_keys=ON;")
        self._conn.execute("PRAGMA busy_timeout=5000;")

    def _init_schema(self) -> None:
        with self._conn:
            self._conn.executescript(_SCHEMA_SQL)


def _row_to_job(row: sqlite3.Row) -> Job:
    snapshot_data = json.loads(row["engine_snapshot_json"])
    return Job(
        id=str(row["id"]),
        source_path=Path(row["source_path"]),
        source_name=str(row["source_name"]),
        output_name=str(row["output_name"]),
        output_dir=Path(row["output_dir"]),
        export_format=ExportFormat(row["export_format"]),
        engine_snapshot=EngineSnapshot.from_dict(snapshot_data),
        status=JobStatus(row["status"]),
        queue_order=int(row["queue_order"]),
        total_chunks=int(row["total_chunks"]),
        completed_chunks=int(row["completed_chunks"]),
        workspace_dir=Path(row["workspace_dir"]),
        output_path=Path(row["output_path"]) if row["output_path"] else None,
        error_message=row["error_message"],
        created_at=datetime.fromisoformat(row["created_at"]),
        updated_at=datetime.fromisoformat(row["updated_at"]),
    )


def _row_to_chunk(row: sqlite3.Row) -> Chunk:
    return Chunk(
        index=int(row["chunk_index"]),
        text=str(row["text"]),
        paragraph_end=bool(row["paragraph_end"]),
        status=ChunkStatus(row["status"]),
        audio_path=Path(row["audio_path"]) if row["audio_path"] else None,
        duration_sec=float(row["duration_sec"]) if row["duration_sec"] is not None else None,
        error=row["error"],
    )
