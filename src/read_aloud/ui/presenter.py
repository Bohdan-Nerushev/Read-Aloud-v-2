"""Qt presenter bridging background orchestration events to MainWindow via QueuedConnection."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
import threading
from typing import Any

from PySide6.QtCore import QObject, Signal

from read_aloud.domain.configs import ExportConfig, ExportFormat
from read_aloud.domain.models import (
    EngineSnapshot,
    Job,
    JobStatus,
    RuntimeMetrics,
    SystemResources,
)


class AppPresenter(QObject):
    """Thin presenter decoupling MainWindow from application services and worker threads.

    All signals are intended to be connected to UI slots using Qt.QueuedConnection so
    background threads never touch Qt widgets directly.
    """

    jobs_updated = Signal(object)  # list[Job]
    job_updated = Signal(object)  # Job
    metrics_updated = Signal(object)  # RuntimeMetrics
    system_resources_updated = Signal(object)  # SystemResources
    oom_occurred = Signal(str, str)  # (job_id, message)
    crash_recovered = Signal(int)  # count
    error_occurred = Signal(str)  # message
    status_message = Signal(str)  # message
    download_progress = Signal(str, int, str)  # (engine_id, percent, detail)
    download_finished = Signal(str, object)  # (engine_id, Path)
    download_failed = Signal(str, str)  # (engine_id, reason)

    def __init__(
        self,
        *,
        event_bus: Any | None = None,
        orchestrator: Any | None = None,
        queue_service: Any | None = None,
        import_use_case: Any | None = None,
        enqueue_use_case: Any | None = None,
        control_use_case: Any | None = None,
        reorder_use_case: Any | None = None,
        model_downloader: Any | None = None,
        monitor: Any | None = None,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._event_bus = event_bus
        self._orchestrator = orchestrator
        self._queue_service = queue_service
        self._import_use_case = import_use_case
        self._enqueue_use_case = enqueue_use_case
        self._control_use_case = control_use_case
        self._reorder_use_case = reorder_use_case
        self._model_downloader = model_downloader
        self._monitor = monitor
        self._jobs: list[Job] = []
        self._latest_metrics = RuntimeMetrics()
        self._latest_system_resources = SystemResources()
        self._resource_sampling_lock = threading.Lock()
        self._resource_sampling_active = False

        if self._event_bus is not None:
            self._wire_event_bus(self._event_bus)

    @property
    def jobs(self) -> list[Job]:
        return list(self._jobs)

    @property
    def latest_metrics(self) -> RuntimeMetrics:
        return self._latest_metrics

    @property
    def latest_system_resources(self) -> SystemResources:
        return self._latest_system_resources

    def _wire_event_bus(self, bus: Any) -> None:
        subscribe = getattr(bus, "subscribe", None)
        if subscribe is None:
            return
        event_map = {
            "jobs_updated": self._on_bus_jobs_updated,
            "job_updated": self._on_bus_job_updated,
            "metrics_updated": self._on_bus_metrics_updated,
            "oom_error": self._on_bus_oom,
            "oom_detected": self._on_bus_oom,
            "crash_recovered": self._on_bus_crash_recovered,
            "recovery.completed": self._on_bus_crash_recovered,
            "error": self._on_bus_error,
            "job_failed": self._on_bus_error,
            "job_status_changed": self._on_bus_refresh,
            "job.status_changed": self._on_bus_refresh,
            "job_progress": self._on_bus_refresh,
            "job_completed": self._on_bus_refresh,
            "job.enqueued": self._on_bus_refresh,
            "job.removed": self._on_bus_refresh,
            "queue.reordered": self._on_bus_refresh,
        }
        for topic, handler in event_map.items():
            try:
                subscribe(topic, handler)
            except TypeError:
                break

    def _on_bus_refresh(self, *_args: Any) -> None:
        self.refresh_jobs()

    def _on_bus_jobs_updated(self, *args: Any) -> None:
        payload = args[-1] if args else None
        if isinstance(payload, Sequence):
            self.emit_jobs_updated(list(payload))

    def _on_bus_job_updated(self, *args: Any) -> None:
        payload = args[-1] if args else None
        if isinstance(payload, Job):
            self.emit_job_updated(payload)

    def _on_bus_metrics_updated(self, *args: Any) -> None:
        payload = args[-1] if args else None
        if isinstance(payload, RuntimeMetrics):
            self.emit_metrics(payload)

    def _on_bus_oom(self, *args: Any) -> None:
        payload = args[-1] if args else None
        if isinstance(payload, dict):
            msg = str(payload.get("message") or payload.get("error") or "")
            self.emit_oom(str(payload.get("job_id", "")), msg)
        else:
            self.emit_oom("", str(payload))

    def _on_bus_crash_recovered(self, *args: Any) -> None:
        payload = args[-1] if args else None
        if isinstance(payload, dict):
            count = len(payload.get("recovered_job_ids", ()))
        elif isinstance(payload, int):
            count = payload
        else:
            count = len(payload or [])
        if count > 0:
            self.emit_crash_recovered(count)

    def _on_bus_error(self, *args: Any) -> None:
        payload = args[-1] if args else None
        if isinstance(payload, dict):
            self.emit_error(str(payload.get("error") or payload.get("message") or payload))
        else:
            self.emit_error(str(payload))
        self.refresh_jobs()

    # --- Thread-safe emitters ---

    def emit_jobs_updated(self, jobs: Sequence[Job]) -> None:
        self._jobs = list(jobs)
        self.jobs_updated.emit(list(self._jobs))

    def emit_job_updated(self, job: Job) -> None:
        replaced = False
        for idx, existing in enumerate(self._jobs):
            if existing.id == job.id:
                self._jobs[idx] = job
                replaced = True
                break
        if not replaced:
            self._jobs.append(job)
        self.job_updated.emit(job)

    def emit_metrics(self, metrics: RuntimeMetrics) -> None:
        self._latest_metrics = metrics
        self.metrics_updated.emit(metrics)

    def emit_system_resources(self, resources: SystemResources) -> None:
        self._latest_system_resources = resources
        self.system_resources_updated.emit(resources)

    def request_system_resources(self) -> None:
        """Sample host CPU/RAM/GPU/Disk telemetry on a background thread without blocking UI."""
        with self._resource_sampling_lock:
            if self._resource_sampling_active:
                return
            self._resource_sampling_active = True

        def _worker() -> None:
            try:
                monitor = self._monitor
                if monitor is None:
                    from read_aloud.infrastructure.monitoring.resource_monitor import (
                        ResourceMonitor,
                    )

                    monitor = ResourceMonitor()
                    self._monitor = monitor
                sampler = getattr(monitor, "sample_system_resources", None)
                if callable(sampler):
                    resources = sampler(disk_path=self.models_dir())
                    if isinstance(resources, SystemResources):
                        self.emit_system_resources(resources)
            except Exception:
                self.emit_system_resources(SystemResources())
            finally:
                with self._resource_sampling_lock:
                    self._resource_sampling_active = False

        threading.Thread(
            target=_worker,
            name="system-resources-sample",
            daemon=True,
        ).start()

    def emit_oom(self, job_id: str, message: str = "") -> None:
        self.oom_occurred.emit(job_id, message)

    def emit_crash_recovered(self, recovered_count: int) -> None:
        self.crash_recovered.emit(recovered_count)

    def emit_error(self, message: str) -> None:
        self.error_occurred.emit(message)

    # --- UI commands ---

    def refresh_jobs(self) -> None:
        if self._queue_service is not None and hasattr(self._queue_service, "list_jobs"):
            self.emit_jobs_updated(self._queue_service.list_jobs())

    def enqueue(
        self,
        *,
        source_path: Path,
        output_name: str,
        output_dir: Path,
        export_format: ExportFormat,
        engine_snapshot: EngineSnapshot,
    ) -> Job | None:
        export_cfg = ExportConfig(
            format=export_format,
            output_dir=output_dir,
            output_name=output_name,
        )
        if self._enqueue_use_case is not None:
            chunks = None
            if self._import_use_case is not None:
                imported = self._import_use_case.execute(source_path)
                chunks = imported.chunks
            fn = getattr(self._enqueue_use_case, "execute", self._enqueue_use_case)
            kwargs: dict[str, Any] = {
                "source_path": source_path,
                "engine_snapshot": engine_snapshot,
                "export_config": export_cfg,
            }
            if chunks is not None:
                kwargs["chunks"] = chunks
            job = fn(**kwargs)
            self.refresh_jobs()
            return job

        # Standalone fallback for UI-only mode / tests
        job = Job(
            id=f"ui-job-{len(self._jobs) + 1}",
            source_path=source_path,
            source_name=source_path.name,
            output_name=output_name or source_path.stem,
            output_dir=output_dir,
            export_format=export_format,
            engine_snapshot=engine_snapshot,
            status=JobStatus.QUEUED,
            queue_order=len(self._jobs),
        )
        self._jobs.append(job)
        self.jobs_updated.emit(list(self._jobs))
        return job

    def pause_resume_job(self, job_id: str) -> None:
        job = self._find_job(job_id)
        if self._orchestrator is not None:
            if job and job.status == JobStatus.PAUSED and hasattr(self._orchestrator, "resume_job"):
                self._orchestrator.resume_job(job_id)
            elif hasattr(self._orchestrator, "pause_job"):
                self._orchestrator.pause_job(job_id)
            self.refresh_jobs()
            return
        if self._control_use_case is not None:
            if hasattr(self._control_use_case, "toggle_pause"):
                self._control_use_case.toggle_pause(job_id)
            elif job and job.status == JobStatus.PAUSED and hasattr(self._control_use_case, "resume_job"):
                self._control_use_case.resume_job(job_id)
            elif hasattr(self._control_use_case, "pause_job"):
                self._control_use_case.pause_job(job_id)
            self.refresh_jobs()
            return
        if job is not None:
            job.status = JobStatus.QUEUED if job.status == JobStatus.PAUSED else JobStatus.PAUSED
            self.job_updated.emit(job)

    def cancel_job(self, job_id: str) -> None:
        if self._orchestrator is not None and hasattr(self._orchestrator, "cancel_job"):
            self._orchestrator.cancel_job(job_id)
            self.refresh_jobs()
            return
        if self._control_use_case is not None:
            if hasattr(self._control_use_case, "cancel_job"):
                self._control_use_case.cancel_job(job_id, confirmed=True)
            elif hasattr(self._control_use_case, "cancel"):
                self._control_use_case.cancel(job_id)
            self.refresh_jobs()
            return
        self._jobs = [j for j in self._jobs if j.id != job_id]
        self.jobs_updated.emit(list(self._jobs))

    def move_job(self, job_id: str, delta: int) -> None:
        idx = next((i for i, j in enumerate(self._jobs) if j.id == job_id), None)
        if idx is None:
            return
        target = idx + delta
        if not (0 <= target < len(self._jobs)):
            return
        self._jobs[idx], self._jobs[target] = self._jobs[target], self._jobs[idx]
        ordered_ids = [j.id for j in self._jobs]
        if self._reorder_use_case is not None:
            fn = getattr(self._reorder_use_case, "execute", self._reorder_use_case)
            fn(ordered_ids)
        self.jobs_updated.emit(list(self._jobs))

    def retry_job(self, job_id: str) -> None:
        if self._control_use_case is not None:
            if hasattr(self._control_use_case, "retry_job"):
                self._control_use_case.retry_job(job_id)
                self.refresh_jobs()
                return
            if hasattr(self._control_use_case, "retry"):
                self._control_use_case.retry(job_id)
                self.refresh_jobs()
                return
        job = self._find_job(job_id)
        if job is not None:
            job.status = JobStatus.QUEUED
            job.error_message = None
            self.job_updated.emit(job)

    def remove_job(self, job_id: str) -> None:
        if self._control_use_case is not None:
            if hasattr(self._control_use_case, "remove_job"):
                self._control_use_case.remove_job(job_id)
                self.refresh_jobs()
                return
            if hasattr(self._control_use_case, "remove"):
                self._control_use_case.remove(job_id)
                self.refresh_jobs()
                return
        self._jobs = [j for j in self._jobs if j.id != job_id]
        self.jobs_updated.emit(list(self._jobs))

    def toggle_pause_all(self, paused: bool) -> None:
        if self._orchestrator is not None:
            if paused and hasattr(self._orchestrator, "pause_all"):
                self._orchestrator.pause_all()
            elif not paused and hasattr(self._orchestrator, "resume_all"):
                self._orchestrator.resume_all()
            self.refresh_jobs()
            return
        for job in self._jobs:
            if paused and job.status in {JobStatus.QUEUED, JobStatus.RUNNING}:
                job.status = JobStatus.PAUSED
            elif not paused and job.status == JobStatus.PAUSED:
                job.status = JobStatus.QUEUED
        self.jobs_updated.emit(list(self._jobs))

    def unload_local_model(self) -> None:
        if self._orchestrator is not None and hasattr(self._orchestrator, "unload_active_engine"):
            self._orchestrator.unload_active_engine()
        self.emit_metrics(RuntimeMetrics(status="not_active"))

    def retry_job_on_cpu(self, job_id: str) -> None:
        if self._orchestrator is not None and hasattr(self._orchestrator, "retry_on_cpu"):
            self._orchestrator.retry_on_cpu(job_id)
            self.refresh_jobs()
            return
        job = self._find_job(job_id)
        if job is not None:
            cfg = dict(job.engine_snapshot.config)
            cfg["device"] = "cpu"
            job.engine_snapshot = EngineSnapshot(
                engine_id=job.engine_snapshot.engine_id,
                display_name=job.engine_snapshot.display_name,
                config=cfg,
            )
            job.status = JobStatus.QUEUED
            job.error_message = None
            self.job_updated.emit(job)

    def models_dir(self) -> Path | None:
        if self._model_downloader is None:
            return None
        path = getattr(self._model_downloader, "models_dir", None)
        return Path(path) if path is not None else None

    def start_weights_download(self, engine_id: str, config: dict[str, Any]) -> None:
        if self._model_downloader is None:
            self.download_failed.emit(engine_id, "Model downloader service is not configured.")
            return
        self._model_downloader.start_download(
            engine_id,
            dict(config),
            on_progress=lambda pct, detail: self.download_progress.emit(engine_id, pct, detail),
            on_finished=lambda target_dir: self.download_finished.emit(engine_id, target_dir),
            on_failed=lambda reason: self.download_failed.emit(engine_id, reason),
        )

    def cancel_weights_download(self, engine_id: str) -> None:
        if self._model_downloader is not None:
            self._model_downloader.cancel_download(engine_id)

    def delete_weights(self, engine_id: str, config: dict[str, Any]) -> bool:
        if self._model_downloader is None:
            return False
        self._model_downloader.delete_weights(engine_id, dict(config))
        return True

    def _find_job(self, job_id: str) -> Job | None:
        return next((j for j in self._jobs if j.id == job_id), None)
