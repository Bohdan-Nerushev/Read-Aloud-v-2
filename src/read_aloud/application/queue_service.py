"""Queue state transitions, ordering, and global pause management."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Final

from read_aloud.application.event_bus import EventBus
from read_aloud.domain.errors import ValidationError
from read_aloud.domain.models import Job, JobStatus
from read_aloud.domain.ports import JobRepositoryPort

GLOBAL_PAUSE_STATE_KEY: Final[str] = "global_paused"

VALID_JOB_TRANSITIONS: Final[dict[JobStatus, frozenset[JobStatus]]] = {
    JobStatus.QUEUED: frozenset(
        {JobStatus.RUNNING, JobStatus.PAUSED, JobStatus.CANCELLING, JobStatus.FAILED}
    ),
    JobStatus.RUNNING: frozenset(
        {JobStatus.PAUSED, JobStatus.POST_PROCESSING, JobStatus.CANCELLING, JobStatus.FAILED}
    ),
    JobStatus.PAUSED: frozenset(
        {JobStatus.QUEUED, JobStatus.RUNNING, JobStatus.CANCELLING, JobStatus.FAILED}
    ),
    JobStatus.POST_PROCESSING: frozenset(
        {JobStatus.COMPLETED, JobStatus.PAUSED, JobStatus.CANCELLING, JobStatus.FAILED}
    ),
    JobStatus.CANCELLING: frozenset({JobStatus.CANCELLED, JobStatus.FAILED}),
    JobStatus.COMPLETED: frozenset(),
    JobStatus.CANCELLED: frozenset(),
    JobStatus.FAILED: frozenset({JobStatus.QUEUED, JobStatus.CANCELLING}),
}


class QueueService:
    """Enforces valid job lifecycle transitions, queue ordering, and global pause state."""

    def __init__(
        self,
        repo: JobRepositoryPort,
        event_bus: EventBus | None = None,
    ) -> None:
        self._repo = repo
        self._event_bus = event_bus

    @staticmethod
    def can_transition(current: JobStatus, target: JobStatus) -> bool:
        return target in VALID_JOB_TRANSITIONS.get(current, frozenset())

    def get_job(self, job_id: str) -> Job | None:
        return self._repo.get_job(job_id)

    def list_jobs(self) -> list[Job]:
        return self._repo.list_jobs()

    def transition_job(
        self,
        job_id: str,
        target: JobStatus,
        *,
        error_message: str | None = None,
        output_path: Path | None = None,
    ) -> Job:
        """Validate and persist a job status transition, publishing job.status_changed."""
        job = self._repo.get_job(job_id)
        if job is None:
            raise ValidationError(f"Job not found: '{job_id}'")

        if job.status != target and not self.can_transition(job.status, target):
            raise ValidationError(
                f"Invalid job state transition for '{job_id}': {job.status.value} -> {target.value}"
            )

        previous = job.status
        self._repo.update_job_status(
            job_id,
            target,
            error_message=error_message,
            output_path=output_path,
        )
        updated = self._repo.get_job(job_id)
        assert updated is not None

        if self._event_bus is not None:
            self._event_bus.publish(
                "job.status_changed",
                {
                    "job_id": job_id,
                    "previous_status": previous.value,
                    "status": target.value,
                    "error_message": error_message,
                },
            )
        return updated

    def get_next_runnable_job(self) -> Job | None:
        """Return the highest-priority QUEUED job unless global pause is active."""
        if self.is_globally_paused():
            return None
        for job in self._repo.list_jobs():
            if job.status == JobStatus.QUEUED:
                return job
        return None

    def reorder_jobs(self, ordered_job_ids: Sequence[str]) -> list[Job]:
        """Persist updated queue order for existing jobs and emit queue.reordered."""
        existing = self._repo.list_jobs()
        existing_ids = {job.id for job in existing}

        seen: set[str] = set()
        normalized_order: list[str] = []
        for job_id in ordered_job_ids:
            if job_id not in existing_ids:
                raise ValidationError(f"Cannot reorder unknown job: '{job_id}'")
            if job_id in seen:
                raise ValidationError(f"Duplicate job ID in reorder request: '{job_id}'")
            seen.add(job_id)
            normalized_order.append(job_id)

        for job in existing:
            if job.id not in seen:
                normalized_order.append(job.id)

        self._repo.update_queue_order(normalized_order)
        reordered = self._repo.list_jobs()
        if self._event_bus is not None:
            self._event_bus.publish(
                "queue.reordered",
                {"ordered_job_ids": [job.id for job in reordered]},
            )
        return reordered

    def is_globally_paused(self) -> bool:
        return self._repo.get_app_state(GLOBAL_PAUSE_STATE_KEY) == "true"

    def set_globally_paused(self, paused: bool) -> bool:
        self._repo.set_app_state(GLOBAL_PAUSE_STATE_KEY, "true" if paused else "false")
        if self._event_bus is not None:
            self._event_bus.publish("queue.global_pause_changed", {"paused": paused})
        return paused
