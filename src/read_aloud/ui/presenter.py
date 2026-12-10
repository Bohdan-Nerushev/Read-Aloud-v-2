"""Qt presenter bridging background orchestration events to MainWindow via QueuedConnection."""

from __future__ import annotations

from collections.abc import Sequence
import logging
from pathlib import Path
import threading
from typing import Any

from PySide6.QtCore import QObject, Signal

from read_aloud.application.eta import EtaEstimator, format_eta, resolve_job_device_bucket
from read_aloud.domain.configs import ExportConfig, ExportFormat
from read_aloud.domain.errors import ReadAloudError, ValidationError
from read_aloud.domain.models import (
    EngineSnapshot,
    Job,
    JobStatus,
    RuntimeMetrics,
    SystemResources,
)
from read_aloud.infrastructure.xdg import XdgPaths

_logger = logging.getLogger("read_aloud")
_TERMINAL_STATUSES = frozenset({JobStatus.COMPLETED, JobStatus.CANCELLED, JobStatus.FAILED})


class AppPresenter(QObject):
    """Thin presenter decoupling MainWindow from application services and worker threads.

    All signals are intended to be connected to UI slots using Qt.QueuedConnection so
    background threads never touch Qt widgets directly.
    """

    jobs_updated = Signal(object)  # list[Job]
    job_updated = Signal(object)  # Job
    pause_pending_changed = Signal(str, bool)  # (job_id, pending)
    etas_updated = Signal(object, str)  # (dict[str, str], total_eta_text)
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
        log_file: Path | None = None,
        default_output_dir: Path | None = None,
        eta_estimator: Any | None = None,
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
        resolved_xdg = (
            XdgPaths.resolve()
            if (log_file is None or default_output_dir is None)
            else None
        )
        self._log_file: Path = (
            Path(log_file) if log_file is not None else resolved_xdg.log_file  # type: ignore[union-attr]
        )
        self._default_output_dir: Path = (
            Path(default_output_dir)
            if default_output_dir is not None
            else resolved_xdg.default_output_dir  # type: ignore[union-attr]
        )
        self._eta_estimator: Any = eta_estimator if eta_estimator is not None else EtaEstimator()
        self._jobs: list[Job] = []
        self._pending_pause_jobs: set[str] = set()
        self._latest_metrics = RuntimeMetrics()
        self._latest_system_resources = SystemResources()
        self._resource_sampling_lock = threading.Lock()
        self._resource_sampling_active = False

        if self._event_bus is not None:
            self._wire_event_bus(self._event_bus)

    @property
    def log_file(self) -> Path:
        return self._log_file

    @property
    def default_output_dir(self) -> Path:
        return self._default_output_dir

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
            "job_progress": self._on_bus_job_progress,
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

    def _on_bus_job_progress(self, *args: Any) -> None:
        payload = args[-1] if args else None
        if isinstance(payload, dict):
            job_id = str(payload.get("job_id") or "")
            job = self._find_job(job_id) if job_id else None
            if job is not None:
                if "completed_chunks" in payload:
                    job.completed_chunks = int(payload["completed_chunks"])
                if "total_chunks" in payload:
                    job.total_chunks = int(payload["total_chunks"])
                self.emit_job_updated(job)
                return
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

    def _emit_etas(self) -> None:
        eta_map: dict[str, str] = {}
        for job in self._jobs:
            if job.status in _TERMINAL_STATUSES:
                self._eta_estimator.clear_job(job.id)
                eta_map[job.id] = ""
                continue
            if job.status == JobStatus.PAUSED:
                self._eta_estimator.mark_paused(job.id)
            elif job.status == JobStatus.RUNNING:
                self._eta_estimator.record_progress(
                    job.id,
                    job.engine_snapshot.engine_id,
                    resolve_job_device_bucket(job),
                    job.completed_chunks,
                    job.total_chunks,
                )
            sec = self._eta_estimator.estimate_job_eta_sec(job)
            formatted = format_eta(sec)
            eta_map[job.id] = f"ETA {formatted}" if formatted else ""

        total_sec = self._eta_estimator.estimate_queue_eta_sec(self._jobs)
        total_formatted = format_eta(total_sec)
        total_text = f"Est. {total_formatted}" if total_formatted else ""
        self.etas_updated.emit(eta_map, total_text)

    def _wake_orchestrator(self) -> None:
        if self._orchestrator is not None:
            getattr(self._orchestrator, "wake", lambda: None)()

    def is_pause_pending(self, job_id: str) -> bool:
        if job_id in self._pending_pause_jobs:
            return True
        if self._orchestrator is not None and hasattr(self._orchestrator, "is_pause_requested"):
            return bool(self._orchestrator.is_pause_requested(job_id))
        return False

    def is_global_pause_requested(self) -> bool:
        if self._orchestrator is not None and hasattr(self._orchestrator, "is_globally_paused"):
            return bool(self._orchestrator.is_globally_paused)
        return False

    def _sync_pending_pauses(self, jobs: Sequence[Job]) -> None:
        active_running = {job.id for job in jobs if job.status == JobStatus.RUNNING}
        self._pending_pause_jobs.intersection_update(active_running)

    def emit_jobs_updated(self, jobs: Sequence[Job]) -> None:
        self._jobs = list(jobs)
        self._sync_pending_pauses(self._jobs)
        self.jobs_updated.emit(list(self._jobs))
        self._emit_etas()

    def emit_job_updated(self, job: Job) -> None:
        if job.status != JobStatus.RUNNING:
            self._pending_pause_jobs.discard(job.id)
        replaced = False
        for idx, existing in enumerate(self._jobs):
            if existing.id == job.id:
                self._jobs[idx] = job
                replaced = True
                break
        if not replaced:
            self._jobs.append(job)
        self.job_updated.emit(job)
        self._emit_etas()
        self._emit_etas()

    def emit_metrics(self, metrics: RuntimeMetrics) -> None:
        self._latest_metrics = metrics
        self.metrics_updated.emit(metrics)

    def emit_system_resources(self, resources: SystemResources) -> None:
        self._latest_system_resources = resources
        try:
            self.system_resources_updated.emit(resources)
        except RuntimeError:
            return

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

    def _enqueue_single(
        self,
        *,
        source_path: Path,
        output_name: str,
        output_dir: Path,
        export_format: ExportFormat,
        engine_snapshot: EngineSnapshot,
    ) -> Job:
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
            return fn(**kwargs)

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
        return job

    def enqueue(
        self,
        *,
        source_path: Path,
        output_name: str,
        output_dir: Path,
        export_format: ExportFormat,
        engine_snapshot: EngineSnapshot,
    ) -> Job | None:
        used_use_case = self._enqueue_use_case is not None
        job = self._enqueue_single(
            source_path=source_path,
            output_name=output_name,
            output_dir=output_dir,
            export_format=export_format,
            engine_snapshot=engine_snapshot,
        )
        _logger.info(
            "Enqueued job",
            extra={
                "job_id": job.id,
                "source_name": source_path.name,
                "engine_id": engine_snapshot.engine_id,
            },
        )
        self._wake_orchestrator()
        if used_use_case:
            self.refresh_jobs()
        else:
            self.emit_jobs_updated(self._jobs)
        return job

    def enqueue_batch(
        self,
        paths: Sequence[Path],
        *,
        output_dir: Path,
        export_format: ExportFormat,
        engine_snapshot: EngineSnapshot,
    ) -> tuple[list[Job], list[tuple[Path, str]]]:
        """Enqueue multiple source files, skipping invalid ones without aborting the batch."""
        added: list[Job] = []
        failed: list[tuple[Path, str]] = []
        used_use_case = self._enqueue_use_case is not None

        for path in paths:
            try:
                job = self._enqueue_single(
                    source_path=path,
                    output_name=path.stem,
                    output_dir=output_dir,
                    export_format=export_format,
                    engine_snapshot=engine_snapshot,
                )
                added.append(job)
            except (ValidationError, ReadAloudError, OSError) as exc:
                failed.append((path, str(exc)))
                _logger.warning(
                    "Skipped invalid file during batch enqueue",
                    extra={"source_name": path.name, "error": str(exc)},
                )

        if added:
            _logger.info(
                "Batch enqueued jobs",
                extra={
                    "added_count": len(added),
                    "failed_count": len(failed),
                    "engine_id": engine_snapshot.engine_id,
                },
            )
            self._wake_orchestrator()
            if used_use_case:
                self.refresh_jobs()
            else:
                self.emit_jobs_updated(self._jobs)

        return added, failed

    def pause_resume_job(self, job_id: str) -> None:
        job = self._find_job(job_id)
        was_paused = job is not None and job.status == JobStatus.PAUSED
        if not was_paused and job_id in self._pending_pause_jobs:
            return
        _logger.info(
            "UI requested job %s",
            "resume" if was_paused else "pause",
            extra={"job_id": job_id},
        )
        if self._orchestrator is not None:
            if was_paused and hasattr(self._orchestrator, "resume_job"):
                self._pending_pause_jobs.discard(job_id)
                self.pause_pending_changed.emit(job_id, False)
                self._orchestrator.resume_job(job_id)
                self._wake_orchestrator()
            elif hasattr(self._orchestrator, "pause_job"):
                if job is not None and job.status == JobStatus.RUNNING:
                    self._pending_pause_jobs.add(job_id)
                    self.pause_pending_changed.emit(job_id, True)
                self._orchestrator.pause_job(job_id)
                self._eta_estimator.mark_paused(job_id)
            self.refresh_jobs()
            return
        if self._control_use_case is not None:
            if hasattr(self._control_use_case, "toggle_pause"):
                self._control_use_case.toggle_pause(job_id)
            elif was_paused and hasattr(self._control_use_case, "resume_job"):
                self._control_use_case.resume_job(job_id)
            elif hasattr(self._control_use_case, "pause_job"):
                self._control_use_case.pause_job(job_id)
            if was_paused:
                self._pending_pause_jobs.discard(job_id)
                self._wake_orchestrator()
            else:
                self._eta_estimator.mark_paused(job_id)
            self.refresh_jobs()
            return
        if job is not None:
            job.status = JobStatus.QUEUED if was_paused else JobStatus.PAUSED
            if not was_paused:
                self._eta_estimator.mark_paused(job_id)
            self.emit_job_updated(job)

    def cancel_job(self, job_id: str) -> None:
        _logger.info("UI requested job cancel", extra={"job_id": job_id})
        job = self._find_job(job_id)
        self._eta_estimator.clear_job(job_id)
        if job is not None and job.status in _TERMINAL_STATUSES:
            self.remove_job(job_id)
            return
        if self._orchestrator is not None and hasattr(self._orchestrator, "cancel_job"):
            self._orchestrator.cancel_job(job_id, delete_record=True)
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
        self.emit_jobs_updated(self._jobs)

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
        self.emit_jobs_updated(self._jobs)

    def retry_job(self, job_id: str) -> None:
        _logger.info("UI requested job retry", extra={"job_id": job_id})
        if self._control_use_case is not None:
            if hasattr(self._control_use_case, "retry_job"):
                self._control_use_case.retry_job(job_id)
                self._wake_orchestrator()
                self.refresh_jobs()
                return
            if hasattr(self._control_use_case, "retry"):
                self._control_use_case.retry(job_id)
                self._wake_orchestrator()
                self.refresh_jobs()
                return
        job = self._find_job(job_id)
        if job is not None:
            job.status = JobStatus.QUEUED
            job.error_message = None
            self._wake_orchestrator()
            self.emit_job_updated(job)

    def remove_job(self, job_id: str) -> None:
        self._eta_estimator.clear_job(job_id)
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
        self.emit_jobs_updated(self._jobs)

    def toggle_pause_all(self, paused: bool) -> None:
        if self._orchestrator is not None:
            if paused and hasattr(self._orchestrator, "pause_all"):
                self._orchestrator.pause_all()
            elif not paused and hasattr(self._orchestrator, "resume_all"):
                self._orchestrator.resume_all()
                self._wake_orchestrator()
            self.refresh_jobs()
            return
        for job in self._jobs:
            if paused and job.status in {JobStatus.QUEUED, JobStatus.RUNNING}:
                job.status = JobStatus.PAUSED
                self._eta_estimator.mark_paused(job.id)
            elif not paused and job.status == JobStatus.PAUSED:
                job.status = JobStatus.QUEUED
        if not paused:
            self._wake_orchestrator()
        self.emit_jobs_updated(self._jobs)

    def unload_local_model(self) -> None:
        if self._orchestrator is not None and hasattr(self._orchestrator, "unload_active_engine"):
            self._orchestrator.unload_active_engine()
        self.emit_metrics(RuntimeMetrics(status="not_active"))

    def retry_job_on_cpu(self, job_id: str) -> None:
        self._eta_estimator.clear_job(job_id)
        if self._orchestrator is not None and hasattr(self._orchestrator, "retry_on_cpu"):
            self._orchestrator.retry_on_cpu(job_id)
            self._wake_orchestrator()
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
            self._wake_orchestrator()
            self.emit_job_updated(job)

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
