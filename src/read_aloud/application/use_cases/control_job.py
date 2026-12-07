"""Use cases for per-job and global lifecycle controls (pause, resume, retry, cancel)."""

from __future__ import annotations

from read_aloud.application.event_bus import EventBus
from read_aloud.application.queue_service import QueueService
from read_aloud.application.recovery_service import WorkspacePort
from read_aloud.domain.errors import ValidationError
from read_aloud.domain.models import ChunkStatus, Job, JobStatus
from read_aloud.domain.ports import JobRepositoryPort

_REMOVABLE_STATUSES = frozenset({JobStatus.COMPLETED, JobStatus.CANCELLED, JobStatus.FAILED})


class ControlJobUseCase:
    """Executes user-triggered pause, resume, retry, cancel, and global queue controls."""

    def __init__(
        self,
        queue_service: QueueService,
        repo: JobRepositoryPort,
        workspace_manager: WorkspacePort | None = None,
        event_bus: EventBus | None = None,
    ) -> None:
        self._queue_service = queue_service
        self._repo = repo
        self._workspace_manager = workspace_manager
        self._event_bus = event_bus

    def pause_job(self, job_id: str) -> Job:
        return self._queue_service.transition_job(job_id, JobStatus.PAUSED)

    def resume_job(self, job_id: str) -> Job:
        job = self._require_job(job_id)
        if job.status != JobStatus.PAUSED:
            raise ValidationError(
                f"Only PAUSED jobs can be resumed (job '{job_id}' is {job.status.value})."
            )
        return self._queue_service.transition_job(job_id, JobStatus.QUEUED)

    def retry_job(self, job_id: str) -> Job:
        job = self._require_job(job_id)
        if job.status != JobStatus.FAILED:
            raise ValidationError(
                f"Only FAILED jobs can be retried (job '{job_id}' is {job.status.value})."
            )
        for chunk in self._repo.get_chunks(job_id):
            if chunk.status == ChunkStatus.FAILED:
                self._repo.update_chunk_status(job_id, chunk.index, ChunkStatus.PENDING)
        return self._queue_service.transition_job(job_id, JobStatus.QUEUED, error_message=None)

    def cancel_job(self, job_id: str, *, confirmed: bool = False) -> Job:
        """Transition job through CANCELLING -> CANCELLED and safely delete its workspace."""
        if not confirmed:
            raise ValidationError("Job cancellation requires explicit user confirmation.")

        job = self._require_job(job_id)
        if job.status == JobStatus.CANCELLED:
            return job

        self._queue_service.transition_job(job_id, JobStatus.CANCELLING)
        if self._workspace_manager is not None and job.workspace_dir:
            self._workspace_manager.delete_workspace(job.workspace_dir)
        return self._queue_service.transition_job(job_id, JobStatus.CANCELLED)

    def remove_job(self, job_id: str) -> None:
        """Remove a terminal or failed job from the queue and clean up any leftover workspace."""
        job = self._require_job(job_id)
        if job.status not in _REMOVABLE_STATUSES:
            raise ValidationError(
                f"Cannot remove active job '{job_id}' in state {job.status.value}; cancel it first."
            )
        if self._workspace_manager is not None and job.workspace_dir and job.workspace_dir.exists():
            self._workspace_manager.delete_workspace(job.workspace_dir)
        self._repo.delete_job(job_id)
        if self._event_bus is not None:
            self._event_bus.publish("job.removed", {"job_id": job_id})

    def pause_all(self) -> bool:
        """Activate global pause and pause any currently running job."""
        self._queue_service.set_globally_paused(True)
        for job in self._repo.list_jobs():
            if job.status == JobStatus.RUNNING:
                self._queue_service.transition_job(job.id, JobStatus.PAUSED)
        return True

    def resume_all(self) -> bool:
        """Clear global pause and requeue all paused jobs so execution resumes."""
        self._queue_service.set_globally_paused(False)
        for job in self._repo.list_jobs():
            if job.status == JobStatus.PAUSED:
                self._queue_service.transition_job(job.id, JobStatus.QUEUED)
        return False

    def _require_job(self, job_id: str) -> Job:
        job = self._repo.get_job(job_id)
        if job is None:
            raise ValidationError(f"Job not found: '{job_id}'")
        return job
