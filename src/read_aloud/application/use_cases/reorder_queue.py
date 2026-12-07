"""Use case for persisting user-triggered queue reordering."""

from __future__ import annotations

from collections.abc import Sequence

from read_aloud.application.queue_service import QueueService
from read_aloud.domain.errors import ValidationError
from read_aloud.domain.models import Job


class ReorderQueueUseCase:
    """Reorders jobs in the queue and persists their new sequence."""

    def __init__(self, queue_service: QueueService) -> None:
        self._queue_service = queue_service

    def execute(self, ordered_job_ids: Sequence[str]) -> list[Job]:
        return self._queue_service.reorder_jobs(ordered_job_ids)

    def move_job(self, job_id: str, target_index: int) -> list[Job]:
        """Move a single job to target_index (clamped to valid bounds) and persist order."""
        ids = [job.id for job in self._queue_service.list_jobs()]
        if job_id not in ids:
            raise ValidationError(f"Job not found: '{job_id}'")

        ids.remove(job_id)
        clamped = max(0, min(target_index, len(ids)))
        ids.insert(clamped, job_id)
        return self._queue_service.reorder_jobs(ids)
