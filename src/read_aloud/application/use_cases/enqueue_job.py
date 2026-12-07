"""Use case for enqueueing a synthesis job with ULID workspace and frozen engine snapshot."""

from __future__ import annotations

import copy
from collections.abc import Sequence
from pathlib import Path

from ulid import ULID

from read_aloud.application.event_bus import EventBus
from read_aloud.application.recovery_service import WorkspacePort
from read_aloud.domain.chunker import TextChunker
from read_aloud.domain.configs import ExportConfig
from read_aloud.domain.errors import ValidationError
from read_aloud.domain.models import Chunk, EngineSnapshot, Job, JobStatus
from read_aloud.domain.ports import JobRepositoryPort


class EnqueueJobUseCase:
    """Assigns a ULID, creates an isolated workspace, and persists job + immutable snapshot."""

    def __init__(
        self,
        repo: JobRepositoryPort,
        workspace_manager: WorkspacePort,
        chunker: TextChunker | None = None,
        event_bus: EventBus | None = None,
    ) -> None:
        self._repo = repo
        self._workspace_manager = workspace_manager
        self._chunker = chunker if chunker is not None else TextChunker()
        self._event_bus = event_bus

    def execute(
        self,
        *,
        source_path: Path,
        engine_snapshot: EngineSnapshot,
        export_config: ExportConfig,
        text: str | None = None,
        chunks: Sequence[Chunk] | None = None,
    ) -> Job:
        chunk_list = list(chunks) if chunks is not None else self._chunker.chunk(text or "")
        if not chunk_list:
            raise ValidationError(f"Cannot enqueue '{source_path.name}': no chunks to synthesize.")

        job_id = str(ULID())
        workspace_dir = self._workspace_manager.create_workspace(job_id)

        try:
            self._workspace_manager.save_chunks(workspace_dir, chunk_list)

            frozen_snapshot = EngineSnapshot(
                engine_id=engine_snapshot.engine_id,
                display_name=engine_snapshot.display_name,
                config=copy.deepcopy(engine_snapshot.config),
            )
            existing_jobs = self._repo.list_jobs()
            next_order = max((existing.queue_order for existing in existing_jobs), default=-1) + 1
            output_name = export_config.output_name.strip() or source_path.stem

            job = Job(
                id=job_id,
                source_path=source_path,
                source_name=source_path.name,
                output_name=output_name,
                output_dir=export_config.output_dir,
                export_format=export_config.format,
                engine_snapshot=frozen_snapshot,
                status=JobStatus.QUEUED,
                queue_order=next_order,
                total_chunks=len(chunk_list),
                completed_chunks=0,
                workspace_dir=workspace_dir,
            )
            self._repo.create_job(job, chunk_list)
        except Exception:
            self._workspace_manager.delete_workspace(workspace_dir)
            raise

        if self._event_bus is not None:
            self._event_bus.publish(
                "job.enqueued",
                {
                    "job_id": job.id,
                    "source_name": job.source_name,
                    "engine_id": job.engine_snapshot.engine_id,
                    "total_chunks": job.total_chunks,
                },
            )
        return job
