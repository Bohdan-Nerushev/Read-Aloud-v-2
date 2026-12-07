"""Single-active-engine job orchestrator for Read-Aloud v2."""

from __future__ import annotations

import atexit
import json
import signal
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any, Protocol

from read_aloud.domain.configs import ExportConfig
from read_aloud.domain.errors import FatalError, OomError, ReadAloudError, ValidationError
from read_aloud.domain.models import ChunkStatus, EngineSnapshot, Job, JobStatus, RuntimeMetrics
from read_aloud.domain.ports import (
    AudioProcessorPort,
    JobRepositoryPort,
    MonitorPort,
    TtsEnginePlugin,
    TtsPipeline,
)


class EventBusPort(Protocol):
    """Duck-typed pub/sub event bus."""

    def publish(self, topic: str, payload: Any = None) -> None: ...


class EngineRegistryPort(Protocol):
    """Duck-typed TTS engine plugin registry."""

    def get(self, engine_id: str) -> TtsEnginePlugin: ...


class JobOrchestrator:
    """Coordinates queue execution while enforcing at most one active TTS engine."""

    def __init__(
        self,
        *,
        repo: JobRepositoryPort,
        audio_processor: AudioProcessorPort,
        monitor: MonitorPort,
        registry: EngineRegistryPort,
        event_bus: EventBusPort | None = None,
        workspace_cleaner: Callable[[Path], None] | None = None,
    ) -> None:
        self._repo = repo
        self._audio_processor = audio_processor
        self._monitor = monitor
        self._registry = registry
        self._event_bus = event_bus
        self._workspace_cleaner = workspace_cleaner

        self._lock = threading.RLock()
        self._active_pipeline: TtsPipeline | None = None
        self._active_binding_key: str | None = None
        self._active_engine_id: str | None = None
        self._active_device: str | None = None
        self._active_started_at: float | None = None
        self._active_job_id: str | None = None

        self._global_paused = False
        self._shutdown_requested = False
        self._pause_requested: set[str] = set()
        self._cancel_requested: set[str] = set()
        self._hooks_registered = False

    @property
    def active_engine_id(self) -> str | None:
        with self._lock:
            return self._active_engine_id

    @property
    def active_job_id(self) -> str | None:
        with self._lock:
            return self._active_job_id

    @property
    def is_globally_paused(self) -> bool:
        with self._lock:
            return self._global_paused

    def get_metrics(self) -> RuntimeMetrics:
        with self._lock:
            pipeline = self._active_pipeline
            engine_id = self._active_engine_id
            device = self._active_device
            started_at = self._active_started_at
        if pipeline is None:
            return RuntimeMetrics(
                status="not_active",
                engine_id=None,
                device=None,
                ram_rss_mb=0.0,
                vram_used_mb=0.0,
                active_workers=0,
                uptime_sec=0.0,
            )
        uptime = max(0.0, time.monotonic() - started_at) if started_at is not None else 0.0
        return self._monitor.sample(
            pipeline.get_worker_pids(),
            engine_id=engine_id,
            device=device,
            uptime_sec=uptime,
        )

    def unload_active_engine(self, timeout_sec: float = 3.0) -> RuntimeMetrics:
        """Stop the active TTS pipeline and verify zero retained RAM/VRAM."""
        with self._lock:
            pipeline = self._active_pipeline
            previous_engine = self._active_engine_id
            self._active_pipeline = None
            self._active_binding_key = None
            self._active_engine_id = None
            self._active_device = None
            self._active_started_at = None

        if pipeline is not None:
            pipeline.stop(timeout_sec=timeout_sec)

        metrics = self._monitor.sample([], engine_id=None, device=None, uptime_sec=0.0)
        if metrics.status != "not_active" or metrics.ram_rss_mb != 0.0 or metrics.vram_used_mb != 0.0:
            raise FatalError(
                f"Engine '{previous_engine}' failed zero-retention verification: {metrics}"
            )
        self._publish("metrics_updated", metrics)
        if previous_engine is not None:
            self._publish("engine_unloaded", {"engine_id": previous_engine, "metrics": metrics})
        return metrics

    def pause_job(self, job_id: str) -> None:
        with self._lock:
            self._pause_requested.add(job_id)
            is_active = self._active_job_id == job_id
        if not is_active:
            job = self._repo.get_job(job_id)
            if job is not None and job.status == JobStatus.QUEUED:
                self._repo.update_job_status(job_id, JobStatus.PAUSED)
                self._publish("job_status_changed", {"job_id": job_id, "status": JobStatus.PAUSED})

    def resume_job(self, job_id: str) -> None:
        with self._lock:
            self._pause_requested.discard(job_id)
        job = self._repo.get_job(job_id)
        if job is not None and job.status == JobStatus.PAUSED:
            self._repo.update_job_status(job_id, JobStatus.QUEUED, error_message=None)
            self._publish("job_status_changed", {"job_id": job_id, "status": JobStatus.QUEUED})

    def rebind_job_engine(self, job_id: str, snapshot: EngineSnapshot) -> Job:
        """Rebind a paused or failed job to another engine/device (e.g. OOM fallback) and requeue."""
        job = self._repo.get_job(job_id)
        if job is None:
            raise ValidationError(f"Job '{job_id}' not found.")
        if job.status not in {JobStatus.PAUSED, JobStatus.FAILED}:
            raise ValidationError(
                f"Cannot rebind engine for job '{job_id}' in status {job.status.value}."
            )
        updater = getattr(self._repo, "update_job_engine_snapshot", None)
        if updater is not None:
            updater(job_id, snapshot)
        else:
            job.engine_snapshot = snapshot
        self._repo.update_job_status(job_id, JobStatus.QUEUED, error_message=None)
        updated = self._repo.get_job(job_id) or job
        self._publish("job_status_changed", {"job_id": job_id, "status": JobStatus.QUEUED})
        return updated

    def retry_on_cpu(self, job_id: str) -> Job:
        """Switch a paused/failed local GPU job to CPU and requeue it."""
        job = self._repo.get_job(job_id)
        if job is None:
            raise ValidationError(f"Job '{job_id}' not found.")
        cfg = dict(job.engine_snapshot.config)
        cfg["device"] = "cpu"
        if "use_cuda" in cfg:
            cfg["use_cuda"] = False
        fallback_snapshot = EngineSnapshot(
            engine_id=job.engine_snapshot.engine_id,
            display_name=job.engine_snapshot.display_name,
            config=cfg,
        )
        return self.rebind_job_engine(job_id, fallback_snapshot)

    def cancel_job(self, job_id: str) -> None:
        with self._lock:
            self._cancel_requested.add(job_id)
            is_active = self._active_job_id == job_id
        if not is_active:
            job = self._repo.get_job(job_id)
            if job is not None and job.status not in {JobStatus.COMPLETED, JobStatus.CANCELLED}:
                self._finalize_cancel(job)

    def pause_all(self) -> None:
        with self._lock:
            self._global_paused = True
            has_active_job = self._active_job_id is not None
        self._publish("queue_paused", {"paused": True})
        if not has_active_job:
            self.unload_active_engine()

    def resume_all(self) -> None:
        with self._lock:
            self._global_paused = False
        self._publish("queue_resumed", {"paused": False})

    def shutdown(self, timeout_sec: float = 3.0) -> None:
        with self._lock:
            self._shutdown_requested = True
        self.unload_active_engine(timeout_sec=timeout_sec)

    def register_shutdown_hooks(
        self,
        *,
        register_atexit: bool = True,
        register_signals: bool = True,
    ) -> None:
        """Register atexit and SIGTERM/SIGINT handlers for clean worker teardown."""
        with self._lock:
            if self._hooks_registered:
                return
            self._hooks_registered = True

        if register_atexit:
            atexit.register(self.shutdown)

        if register_signals and threading.current_thread() is threading.main_thread():
            for sig in (signal.SIGTERM, signal.SIGINT):
                previous = signal.getsignal(sig)

                def _handler(signum: int, frame: Any, prev: Any = previous) -> None:
                    self.shutdown()
                    if callable(prev):
                        prev(signum, frame)

                signal.signal(sig, _handler)

    def run_next_queued(self) -> JobStatus | None:
        with self._lock:
            if self._global_paused or self._shutdown_requested:
                return None
        queued = [
            job for job in self._repo.list_jobs() if job.status == JobStatus.QUEUED
        ]
        if not queued:
            return None
        queued.sort(key=lambda j: j.queue_order)
        return self.run_job(queued[0].id)

    def run_queue(self) -> list[tuple[str, JobStatus]]:
        results: list[tuple[str, JobStatus]] = []
        while True:
            with self._lock:
                if self._global_paused or self._shutdown_requested:
                    break
            queued = [
                job for job in self._repo.list_jobs() if job.status == JobStatus.QUEUED
            ]
            if not queued:
                break
            queued.sort(key=lambda j: j.queue_order)
            next_job = queued[0]
            status = self.run_job(next_job.id)
            results.append((next_job.id, status))
        if self._active_pipeline is not None:
            self.unload_active_engine()
        return results

    def run_job(self, job_id: str) -> JobStatus:
        job = self._repo.get_job(job_id)
        if job is None:
            raise ValidationError(f"Job '{job_id}' not found.")

        plugin = self._registry.get(job.engine_snapshot.engine_id)
        errors = plugin.validate_config(job.engine_snapshot.config)
        if errors:
            msg = "; ".join(errors)
            self._repo.update_job_status(job_id, JobStatus.FAILED, error_message=msg)
            self._publish("job_failed", {"job_id": job_id, "error": msg})
            return JobStatus.FAILED

        binding_key = _engine_binding_key(plugin, job.engine_snapshot)
        self._ensure_single_active_engine(plugin, job, binding_key)

        with self._lock:
            self._active_job_id = job_id
        try:
            return self._execute_job_loop(job, plugin, binding_key)
        finally:
            with self._lock:
                if self._active_job_id == job_id:
                    self._active_job_id = None

    def _ensure_single_active_engine(
        self,
        plugin: TtsEnginePlugin,
        job: Job,
        binding_key: str,
    ) -> None:
        with self._lock:
            needs_switch = (
                self._active_pipeline is not None
                and self._active_binding_key != binding_key
            )
        if needs_switch:
            self.unload_active_engine()

        with self._lock:
            if self._active_pipeline is not None:
                return

        pipeline = plugin.create_pipeline(dict(job.engine_snapshot.config), job.workspace_dir)
        pipeline.start()
        device = _resolve_device_label(plugin, job.engine_snapshot.config)
        with self._lock:
            self._active_pipeline = pipeline
            self._active_binding_key = binding_key
            self._active_engine_id = plugin.engine_id
            self._active_device = device
            self._active_started_at = time.monotonic()
        self._publish("metrics_updated", self.get_metrics())

    def _execute_job_loop(
        self,
        job: Job,
        plugin: TtsEnginePlugin,
        binding_key: str,
    ) -> JobStatus:
        job_id = job.id
        self._repo.update_job_status(job_id, JobStatus.RUNNING, error_message=None)
        self._publish("job_status_changed", {"job_id": job_id, "status": JobStatus.RUNNING})

        chunks = self._repo.get_chunks(job_id)
        audio_dir = job.workspace_dir / "audio_chunks"
        audio_dir.mkdir(parents=True, exist_ok=True)
        completed_paths: list[Path] = []
        completed_count = 0

        for chunk in chunks:
            interrupted = self._check_interruption(job)
            if interrupted is not None:
                return interrupted

            final_chunk_path = audio_dir / f"chunk_{chunk.index:05d}.wav"
            if (
                chunk.status == ChunkStatus.DONE
                and chunk.audio_path is not None
                and chunk.audio_path.is_file()
                and chunk.audio_path.stat().st_size > 0
            ):
                completed_paths.append(chunk.audio_path)
                completed_count += 1
                continue

            self._repo.update_chunk_status(job_id, chunk.index, ChunkStatus.RUNNING)
            raw_path = audio_dir / f"chunk_{chunk.index:05d}.raw.wav"
            try:
                pipeline = self._active_pipeline
                if pipeline is None:
                    raise FatalError("Active TTS pipeline disappeared unexpectedly.")
                synthesized = pipeline.synthesize_chunk(chunk, raw_path)
                duration = self._audio_processor.post_process_chunk(
                    synthesized,
                    final_chunk_path,
                    paragraph_end=chunk.paragraph_end,
                )
                if raw_path != final_chunk_path and raw_path.exists():
                    raw_path.unlink(missing_ok=True)
            except OomError as exc:
                self._repo.update_chunk_status(
                    job_id, chunk.index, ChunkStatus.PENDING, error=str(exc)
                )
                self.unload_active_engine()
                self._repo.update_job_status(job_id, JobStatus.PAUSED, error_message=str(exc))
                self._publish(
                    "oom_detected",
                    {
                        "job_id": job_id,
                        "engine_id": job.engine_snapshot.engine_id,
                        "error": str(exc),
                    },
                )
                self._publish(
                    "job_status_changed", {"job_id": job_id, "status": JobStatus.PAUSED}
                )
                return JobStatus.PAUSED
            except (ReadAloudError, Exception) as exc:
                self._repo.update_chunk_status(
                    job_id, chunk.index, ChunkStatus.FAILED, error=str(exc)
                )
                self._repo.update_job_status(job_id, JobStatus.FAILED, error_message=str(exc))
                if plugin.is_local:
                    self.unload_active_engine()
                self._publish("job_failed", {"job_id": job_id, "error": str(exc)})
                self._publish(
                    "job_status_changed", {"job_id": job_id, "status": JobStatus.FAILED}
                )
                return JobStatus.FAILED

            self._repo.update_chunk_status(
                job_id,
                chunk.index,
                ChunkStatus.DONE,
                audio_path=final_chunk_path,
                duration_sec=duration,
            )
            completed_paths.append(final_chunk_path)
            completed_count += 1
            self._repo.update_job_progress(job_id, completed_count)
            self._publish(
                "job_progress",
                {
                    "job_id": job_id,
                    "completed_chunks": completed_count,
                    "total_chunks": len(chunks),
                },
            )

        interrupted = self._check_interruption(job)
        if interrupted is not None:
            return interrupted

        self._repo.update_job_status(job_id, JobStatus.POST_PROCESSING)
        self._publish(
            "job_status_changed", {"job_id": job_id, "status": JobStatus.POST_PROCESSING}
        )
        export_config = ExportConfig(
            format=job.export_format,
            output_dir=job.output_dir,
            output_name=job.output_name,
        )
        try:
            output_path = self._audio_processor.export_audiobook(
                completed_paths,
                export_config,
                title=job.output_name,
            )
        except Exception as exc:
            self._repo.update_job_status(job_id, JobStatus.FAILED, error_message=str(exc))
            if plugin.is_local:
                self.unload_active_engine()
            self._publish("job_failed", {"job_id": job_id, "error": str(exc)})
            self._publish("job_status_changed", {"job_id": job_id, "status": JobStatus.FAILED})
            return JobStatus.FAILED

        self._repo.update_job_status(job_id, JobStatus.COMPLETED, output_path=output_path)
        self._publish(
            "job_completed", {"job_id": job_id, "output_path": str(output_path)}
        )
        self._publish("job_status_changed", {"job_id": job_id, "status": JobStatus.COMPLETED})

        if not self._next_queued_uses_same_binding(binding_key):
            self.unload_active_engine()
        return JobStatus.COMPLETED

    def _check_interruption(self, job: Job) -> JobStatus | None:
        with self._lock:
            cancelled = job.id in self._cancel_requested
            paused = (
                job.id in self._pause_requested
                or self._global_paused
                or self._shutdown_requested
            )
        if cancelled:
            self._finalize_cancel(job)
            return JobStatus.CANCELLED
        if paused:
            with self._lock:
                self._pause_requested.discard(job.id)
            self.unload_active_engine()
            self._repo.update_job_status(job.id, JobStatus.PAUSED)
            self._publish("job_status_changed", {"job_id": job.id, "status": JobStatus.PAUSED})
            return JobStatus.PAUSED
        return None

    def _finalize_cancel(self, job: Job) -> None:
        with self._lock:
            self._cancel_requested.discard(job.id)
            self._pause_requested.discard(job.id)
        self._repo.update_job_status(job.id, JobStatus.CANCELLING)
        self._publish("job_status_changed", {"job_id": job.id, "status": JobStatus.CANCELLING})
        if self._active_pipeline is not None:
            self.unload_active_engine()
        if self._workspace_cleaner is not None and job.workspace_dir:
            self._workspace_cleaner(job.workspace_dir)
        self._repo.update_job_status(job.id, JobStatus.CANCELLED)
        self._publish("job_status_changed", {"job_id": job.id, "status": JobStatus.CANCELLED})

    def _next_queued_uses_same_binding(self, current_binding_key: str) -> bool:
        with self._lock:
            if self._global_paused or self._shutdown_requested:
                return False
        queued = [j for j in self._repo.list_jobs() if j.status == JobStatus.QUEUED]
        if not queued:
            return False
        queued.sort(key=lambda j: j.queue_order)
        next_job = queued[0]
        try:
            next_plugin = self._registry.get(next_job.engine_snapshot.engine_id)
        except KeyError:
            return False
        return _engine_binding_key(next_plugin, next_job.engine_snapshot) == current_binding_key

    def _publish(self, topic: str, payload: Any = None) -> None:
        if self._event_bus is not None:
            self._event_bus.publish(topic, payload)


def _engine_binding_key(plugin: TtsEnginePlugin, snapshot: EngineSnapshot) -> str:
    if not plugin.is_local:
        # Cloud engines must rebind if voice/language or synthesis parameters change.
        cloud_relevant = {
            k: snapshot.config.get(k)
            for k in ("voice", "language", "rate", "pitch", "volume", "concurrency")
            if k in snapshot.config
        }
        if not cloud_relevant:
            return snapshot.engine_id
        return f"{snapshot.engine_id}:{json.dumps(cloud_relevant, sort_keys=True, default=str)}"
    # Local engines must reload if model, device, language, or worker configuration changes.
    relevant = {
        k: snapshot.config.get(k)
        for k in (
            "model_path",
            "model_dir",
            "weights_dir",
            "voice",
            "device",
            "use_cuda",
            "workers",
            "language_id",
            "language",
        )
        if k in snapshot.config
    }
    return f"{snapshot.engine_id}:{json.dumps(relevant, sort_keys=True, default=str)}"


def _resolve_device_label(plugin: TtsEnginePlugin, config: dict[str, Any]) -> str:
    if not plugin.is_local:
        return "cloud"
    if plugin.requires_gpu(config):
        return str(config.get("device", "cuda"))
    return str(config.get("device", "cpu"))
