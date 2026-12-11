"""Single-active-engine job orchestrator for Read-Aloud v2."""

from __future__ import annotations

import atexit
import json
import logging
import os
import signal
import threading
import time
import wave
from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from read_aloud.domain.chunker import has_speakable_text
from read_aloud.domain.configs import ExportConfig
from read_aloud.domain.errors import FatalError, OomError, ValidationError
from read_aloud.domain.models import Chunk, ChunkStatus, EngineSnapshot, Job, JobStatus, RuntimeMetrics
from read_aloud.domain.ports import (
    AudioProcessorPort,
    JobRepositoryPort,
    MonitorPort,
    TtsEnginePlugin,
    TtsPipeline,
)

_logger = logging.getLogger("read_aloud")


@dataclass(slots=True)
class _PendingPost:
    """In-flight chunk post-processing task waiting to be committed on the main thread."""

    chunk: Chunk
    raw_path: Path
    final_path: Path
    future: Future[float]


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
        self._cancel_delete_requested: set[str] = set()
        self._hooks_registered = False

        self._wake_cond = threading.Condition()
        self._wake_pending = False
        self._runner_stop = False
        self._runner_thread: threading.Thread | None = None

        self._wire_event_bus()

    def _wire_event_bus(self) -> None:
        subscribe = getattr(self._event_bus, "subscribe", None)
        if not callable(subscribe):
            return
        try:
            subscribe("job.enqueued", self._on_job_enqueued)
            subscribe("job.status_changed", self._on_job_status_changed)
        except TypeError:
            pass

    def _on_job_enqueued(self, *_args: Any) -> None:
        self.wake()

    def _on_job_status_changed(self, *args: Any) -> None:
        payload = args[-1] if args else None
        if isinstance(payload, dict):
            status = payload.get("status")
            if status == JobStatus.QUEUED or status == JobStatus.QUEUED.value:
                self.wake()

    def start_background_runner(self) -> None:
        """Start the daemon queue runner thread (idempotent)."""
        with self._lock:
            if self._shutdown_requested:
                return
            if self._runner_thread is not None and self._runner_thread.is_alive():
                return
            self._runner_stop = False
            thread = threading.Thread(
                target=self._runner_loop,
                name="job-orchestrator-runner",
                daemon=True,
            )
            self._runner_thread = thread
        thread.start()
        self.wake()

    def wake(self) -> None:
        """Signal the background runner thread to check for queued jobs immediately."""
        with self._wake_cond:
            self._wake_pending = True
            self._wake_cond.notify_all()

    def stop_background_runner(self, timeout_sec: float = 3.0) -> None:
        """Signal the background runner thread to stop and wait for it to exit."""
        with self._lock:
            self._shutdown_requested = True
            self._runner_stop = True
            thread = self._runner_thread
        self.wake()
        if thread is not None and thread is not threading.current_thread():
            thread.join(timeout=timeout_sec)
        with self._lock:
            if thread is not None and self._runner_thread is thread and not thread.is_alive():
                self._runner_thread = None

    def _has_runnable_queued_jobs(self) -> bool:
        with self._lock:
            if self._global_paused or self._shutdown_requested or self._runner_stop:
                return False
        return any(job.status == JobStatus.QUEUED for job in self._repo.list_jobs())

    def _runner_loop(self) -> None:
        while True:
            with self._lock:
                should_stop = self._runner_stop or self._shutdown_requested
            if should_stop:
                break
            if self._has_runnable_queued_jobs():
                try:
                    self.run_queue()
                except Exception:
                    _logger.exception("Unhandled error in background queue runner")
                continue
            with self._wake_cond:
                if self._runner_stop or self._shutdown_requested:
                    break
                if not self._wake_pending:
                    self._wake_cond.wait(timeout=0.5)
                self._wake_pending = False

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

    def is_pause_requested(self, job_id: str) -> bool:
        with self._lock:
            return job_id in self._pause_requested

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
            _logger.info("Engine unloaded", extra={"engine_id": previous_engine})
        return metrics

    def pause_job(self, job_id: str) -> None:
        with self._lock:
            self._pause_requested.add(job_id)
            is_active = self._active_job_id == job_id
            has_other_running = (
                self._active_job_id is not None and self._active_job_id != job_id
            )
            has_pipeline = self._active_pipeline is not None
        if not is_active:
            job = self._repo.get_job(job_id)
            if job is not None and job.status == JobStatus.QUEUED:
                self._repo.update_job_status(job_id, JobStatus.PAUSED)
                self._publish("job_status_changed", {"job_id": job_id, "status": JobStatus.PAUSED})
                _logger.info("Job paused", extra={"job_id": job_id})
            if not has_other_running and has_pipeline:
                self.unload_active_engine()

    def resume_job(self, job_id: str) -> None:
        with self._lock:
            self._pause_requested.discard(job_id)
        job = self._repo.get_job(job_id)
        if job is not None and job.status == JobStatus.PAUSED:
            self._repo.update_job_status(job_id, JobStatus.QUEUED, error_message=None)
            self._publish("job_status_changed", {"job_id": job_id, "status": JobStatus.QUEUED})
            _logger.info("Job resumed", extra={"job_id": job_id})
            self.wake()

    def rebind_job_engine(self, job_id: str, snapshot: EngineSnapshot) -> Job:
        """Rebind a paused or failed job to another engine/device (e.g. OOM fallback) and requeue."""
        job = self._repo.get_job(job_id)
        if job is None:
            raise ValidationError(f"Job '{job_id}' not found.")
        if job.status not in {JobStatus.PAUSED, JobStatus.FAILED}:
            raise ValidationError(
                f"Cannot rebind engine for job '{job_id}' in status {job.status.value}."
            )
        with self._lock:
            self._pause_requested.discard(job_id)
        updater = getattr(self._repo, "update_job_engine_snapshot", None)
        if updater is not None:
            updater(job_id, snapshot)
        else:
            job.engine_snapshot = snapshot
        self._repo.update_job_status(job_id, JobStatus.QUEUED, error_message=None)
        updated = self._repo.get_job(job_id) or job
        self._publish("job_status_changed", {"job_id": job_id, "status": JobStatus.QUEUED})
        _logger.info(
            "Job engine rebound and queued",
            extra={"job_id": job_id, "engine_id": snapshot.engine_id},
        )
        self.wake()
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

    def cancel_job(self, job_id: str, *, delete_record: bool = False) -> None:
        with self._lock:
            self._cancel_requested.add(job_id)
            if delete_record:
                self._cancel_delete_requested.add(job_id)
            is_active = self._active_job_id == job_id
        if not is_active:
            job = self._repo.get_job(job_id)
            if job is not None and job.status not in {JobStatus.COMPLETED, JobStatus.CANCELLED}:
                self._finalize_cancel(job, delete_record=delete_record)
            elif job is not None and delete_record and job.status == JobStatus.CANCELLED:
                with self._lock:
                    self._cancel_requested.discard(job.id)
                    self._cancel_delete_requested.discard(job.id)
                self._cleanup_workspace(job)
                self._repo.delete_job(job.id)
                self._publish("job.removed", {"job_id": job.id})
                _logger.info("Cancelled job record removed", extra={"job_id": job.id})

    def pause_all(self) -> None:
        with self._lock:
            self._global_paused = True
            has_active_job = self._active_job_id is not None
        self._publish("queue_paused", {"paused": True})
        _logger.info("Queue paused")
        if not has_active_job:
            self.unload_active_engine()

    def resume_all(self) -> None:
        with self._lock:
            self._global_paused = False
            self._pause_requested.clear()
        resumed_ids: list[str] = []
        for job in self._repo.list_jobs():
            if job.status == JobStatus.PAUSED:
                self._repo.update_job_status(job.id, JobStatus.QUEUED, error_message=None)
                resumed_ids.append(job.id)
        for job_id in resumed_ids:
            self._publish("job_status_changed", {"job_id": job_id, "status": JobStatus.QUEUED})
        self._publish("queue_resumed", {"paused": False, "resumed_jobs": len(resumed_ids)})
        _logger.info("Queue resumed", extra={"resumed_jobs": len(resumed_ids)})
        self.wake()

    def shutdown(self, timeout_sec: float = 3.0) -> None:
        with self._lock:
            self._shutdown_requested = True
        self.stop_background_runner(timeout_sec=timeout_sec)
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

        try:
            plugin = self._registry.get(job.engine_snapshot.engine_id)
        except Exception as exc:
            return self._fail_job(job_id, str(exc), log_msg="Job failed engine lookup")

        errors = plugin.validate_config(job.engine_snapshot.config)
        if errors:
            return self._fail_job(job_id, "; ".join(errors), log_msg="Job failed validation")

        binding_key = _engine_binding_key(plugin, job.engine_snapshot)
        with self._lock:
            self._active_job_id = job_id
        try:
            try:
                self._ensure_single_active_engine(plugin, job, binding_key)
            except OomError as exc:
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
                _logger.warning(
                    "Job paused due to OOM during engine startup",
                    extra={
                        "job_id": job_id,
                        "engine_id": job.engine_snapshot.engine_id,
                        "error": str(exc),
                    },
                )
                return JobStatus.PAUSED
            except Exception as exc:
                return self._fail_job(job_id, str(exc), log_msg="Job failed engine startup")
            return self._execute_job_loop(job, plugin, binding_key)
        finally:
            with self._lock:
                if self._active_job_id == job_id:
                    self._active_job_id = None

    def _fail_job(self, job_id: str, error: str, *, log_msg: str) -> JobStatus:
        self._repo.update_job_status(job_id, JobStatus.FAILED, error_message=error)
        self._publish("job_failed", {"job_id": job_id, "error": error})
        self._publish("job_status_changed", {"job_id": job_id, "status": JobStatus.FAILED})
        _logger.error(log_msg, extra={"job_id": job_id, "error": error})
        return JobStatus.FAILED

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
        _logger.info(
            "Engine loaded",
            extra={"engine_id": plugin.engine_id, "device": device, "job_id": job.id},
        )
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
        _logger.info(
            "Job started",
            extra={
                "job_id": job_id,
                "engine_id": plugin.engine_id,
                "total_chunks": len(chunks),
            },
        )
        audio_dir = job.workspace_dir / "audio_chunks"
        audio_dir.mkdir(parents=True, exist_ok=True)
        completed_paths: list[Path] = []
        completed_count = 0
        pending_post: _PendingPost | None = None

        def _flush_pending() -> JobStatus | None:
            nonlocal pending_post, completed_count
            if pending_post is None:
                return None
            current_pending = pending_post
            pending_post = None
            completed_count, err_status = self._flush_pending_post(
                job, plugin, current_pending, completed_paths, completed_count, len(chunks)
            )
            return err_status

        with ThreadPoolExecutor(max_workers=1, thread_name_prefix="chunk-post") as post_pool:
            for chunk in chunks:
                if self._has_interruption(job):
                    if (err_status := _flush_pending()) is not None:
                        return err_status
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
                    if (err_status := _flush_pending()) is not None:
                        return err_status
                    completed_paths.append(chunk.audio_path)
                    completed_count += 1
                    continue

                if not has_speakable_text(chunk.text):
                    if (err_status := _flush_pending()) is not None:
                        return err_status
                    pause_sec = self._resolve_pause_sec(chunk.paragraph_end)
                    duration = _write_silence_wav_atomic(final_chunk_path, duration_sec=pause_sec)
                    _logger.info(
                        "Generated pause for non-speakable chunk",
                        extra={"job_id": job_id, "chunk_index": chunk.index, "duration_sec": duration},
                    )
                    completed_count = self._record_completed_chunk(
                        job_id,
                        chunk.index,
                        final_chunk_path,
                        duration,
                        completed_paths,
                        completed_count,
                        len(chunks),
                    )
                    continue

                self._repo.update_chunk_status(job_id, chunk.index, ChunkStatus.RUNNING)
                raw_path = audio_dir / f"chunk_{chunk.index:05d}.raw.wav"
                try:
                    pipeline = self._active_pipeline
                    if pipeline is None:
                        raise FatalError("Active TTS pipeline disappeared unexpectedly.")
                    synthesized = pipeline.synthesize_chunk(chunk, raw_path)
                except Exception as exc:
                    if raw_path != final_chunk_path:
                        raw_path.unlink(missing_ok=True)
                    if pending_post is not None:
                        current_pending = pending_post
                        pending_post = None
                        try:
                            completed_count = self._commit_pending_post(
                                job_id,
                                current_pending,
                                completed_paths,
                                completed_count,
                                len(chunks),
                            )
                        except Exception as post_exc:
                            post_status = (
                                ChunkStatus.PENDING
                                if isinstance(post_exc, OomError)
                                else ChunkStatus.FAILED
                            )
                            self._repo.update_chunk_status(
                                job_id,
                                current_pending.chunk.index,
                                post_status,
                                error=str(post_exc),
                            )
                            _logger.warning(
                                "Pending chunk post-processing failed during synthesis error",
                                extra={
                                    "job_id": job_id,
                                    "chunk_index": current_pending.chunk.index,
                                    "error": str(post_exc),
                                },
                            )
                    if isinstance(exc, OomError):
                        return self._handle_oom_pause(job, chunk, exc)
                    return self._handle_chunk_failure(job_id, chunk, plugin, exc)

                if (err_status := _flush_pending()) is not None:
                    if raw_path != final_chunk_path:
                        raw_path.unlink(missing_ok=True)
                    self._repo.update_chunk_status(job_id, chunk.index, ChunkStatus.PENDING)
                    return err_status

                future = post_pool.submit(
                    self._audio_processor.post_process_chunk,
                    synthesized,
                    final_chunk_path,
                    paragraph_end=chunk.paragraph_end,
                )
                pending_post = _PendingPost(
                    chunk=chunk,
                    raw_path=raw_path,
                    final_path=final_chunk_path,
                    future=future,
                )

            if (err_status := _flush_pending()) is not None:
                return err_status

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
            _logger.error("Job export failed", extra={"job_id": job_id, "error": str(exc)})
            return JobStatus.FAILED

        self._repo.update_job_status(job_id, JobStatus.COMPLETED, output_path=output_path)
        self._publish(
            "job_completed", {"job_id": job_id, "output_path": str(output_path)}
        )
        self._publish("job_status_changed", {"job_id": job_id, "status": JobStatus.COMPLETED})
        _logger.info(
            "Job completed",
            extra={"job_id": job_id, "output_path": str(output_path)},
        )

        if not self._next_queued_uses_same_binding(binding_key):
            self.unload_active_engine()
        return JobStatus.COMPLETED

    def _flush_pending_post(
        self,
        job: Job,
        plugin: TtsEnginePlugin,
        pending: _PendingPost,
        completed_paths: list[Path],
        completed_count: int,
        total_chunks: int,
    ) -> tuple[int, JobStatus | None]:
        try:
            completed_count = self._commit_pending_post(
                job.id,
                pending,
                completed_paths,
                completed_count,
                total_chunks,
            )
            return completed_count, None
        except OomError as exc:
            return completed_count, self._handle_oom_pause(job, pending.chunk, exc)
        except Exception as exc:
            return completed_count, self._handle_chunk_failure(job.id, pending.chunk, plugin, exc)

    def _commit_pending_post(
        self,
        job_id: str,
        pending: _PendingPost,
        completed_paths: list[Path],
        completed_count: int,
        total_chunks: int,
    ) -> int:
        try:
            duration = pending.future.result()
        finally:
            if pending.raw_path != pending.final_path:
                pending.raw_path.unlink(missing_ok=True)
        return self._record_completed_chunk(
            job_id,
            pending.chunk.index,
            pending.final_path,
            duration,
            completed_paths,
            completed_count,
            total_chunks,
        )

    def _record_completed_chunk(
        self,
        job_id: str,
        chunk_index: int,
        final_path: Path,
        duration: float,
        completed_paths: list[Path],
        completed_count: int,
        total_chunks: int,
    ) -> int:
        # All repository updates stay on the main orchestrator thread for SQLite safety.
        self._repo.update_chunk_status(
            job_id,
            chunk_index,
            ChunkStatus.DONE,
            audio_path=final_path,
            duration_sec=duration,
        )
        completed_paths.append(final_path)
        completed_count += 1
        self._repo.update_job_progress(job_id, completed_count)
        self._publish(
            "job_progress",
            {
                "job_id": job_id,
                "completed_chunks": completed_count,
                "total_chunks": total_chunks,
            },
        )
        if self._active_pipeline is not None:
            self._publish("metrics_updated", self.get_metrics())
        return completed_count

    def _resolve_pause_sec(self, paragraph_end: bool) -> float:
        attr = "_paragraph_pause_sec" if paragraph_end else "_sentence_pause_sec"
        default = 0.65 if paragraph_end else 0.30
        raw = getattr(self._audio_processor, attr, default)
        try:
            return max(0.05, float(raw))
        except (TypeError, ValueError):
            return default

    def _handle_oom_pause(self, job: Job, chunk: Chunk, exc: OomError) -> JobStatus:
        job_id = job.id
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
        _logger.warning(
            "Job paused due to OOM",
            extra={
                "job_id": job_id,
                "engine_id": job.engine_snapshot.engine_id,
                "error": str(exc),
            },
        )
        return JobStatus.PAUSED

    def _handle_chunk_failure(
        self,
        job_id: str,
        chunk: Chunk,
        plugin: TtsEnginePlugin,
        exc: Exception,
    ) -> JobStatus:
        message = _format_chunk_error(chunk, plugin.engine_id, exc)
        self._repo.update_chunk_status(
            job_id, chunk.index, ChunkStatus.FAILED, error=message
        )
        self._repo.update_job_status(job_id, JobStatus.FAILED, error_message=message)
        if plugin.is_local:
            self.unload_active_engine()
        self._publish("job_failed", {"job_id": job_id, "error": message})
        self._publish(
            "job_status_changed", {"job_id": job_id, "status": JobStatus.FAILED}
        )
        _logger.error("Job failed", extra={"job_id": job_id, "error": message})
        return JobStatus.FAILED

    def _has_interruption(self, job: Job) -> bool:
        with self._lock:
            return (
                job.id in self._cancel_requested
                or job.id in self._pause_requested
                or self._global_paused
                or self._shutdown_requested
            )

    def _check_interruption(self, job: Job) -> JobStatus | None:
        with self._lock:
            cancelled = job.id in self._cancel_requested
            delete_record = job.id in self._cancel_delete_requested
            paused = (
                job.id in self._pause_requested
                or self._global_paused
                or self._shutdown_requested
            )
        if cancelled:
            self._finalize_cancel(job, delete_record=delete_record)
            return JobStatus.CANCELLED
        if paused:
            with self._lock:
                self._pause_requested.discard(job.id)
            self.unload_active_engine()
            self._repo.update_job_status(job.id, JobStatus.PAUSED)
            self._publish("job_status_changed", {"job_id": job.id, "status": JobStatus.PAUSED})
            _logger.info("Job paused", extra={"job_id": job.id})
            return JobStatus.PAUSED
        return None

    def _finalize_cancel(self, job: Job, *, delete_record: bool = False) -> None:
        with self._lock:
            self._cancel_requested.discard(job.id)
            self._cancel_delete_requested.discard(job.id)
            self._pause_requested.discard(job.id)
            other_job_active = self._active_job_id is not None and self._active_job_id != job.id
            has_pipeline = self._active_pipeline is not None
        self._repo.update_job_status(job.id, JobStatus.CANCELLING)
        self._publish("job_status_changed", {"job_id": job.id, "status": JobStatus.CANCELLING})
        if has_pipeline and not other_job_active:
            self.unload_active_engine()
        self._cleanup_workspace(job)
        if delete_record:
            self._repo.delete_job(job.id)
            self._publish("job.removed", {"job_id": job.id})
            _logger.info("Job cancelled and removed", extra={"job_id": job.id})
        else:
            self._repo.update_job_status(job.id, JobStatus.CANCELLED)
            self._publish("job_status_changed", {"job_id": job.id, "status": JobStatus.CANCELLED})
            _logger.info("Job cancelled", extra={"job_id": job.id})

    def _cleanup_workspace(self, job: Job) -> None:
        if self._workspace_cleaner is None or not job.workspace_dir:
            return
        try:
            self._workspace_cleaner(job.workspace_dir)
        except OSError as exc:
            _logger.warning(
                "Failed to clean job workspace",
                extra={"job_id": job.id, "error": str(exc)},
            )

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
            "exaggeration",
            "cfg_weight",
            "temperature",
            "repetition_penalty",
            "audio_prompt_path",
            "reference_audio",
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


def _format_chunk_error(chunk: Chunk, engine_id: str, exc: Exception) -> str:
    collapsed = " ".join(chunk.text.split())
    preview = collapsed[:60] + ("..." if len(collapsed) > 60 else "")
    return f"Chunk #{chunk.index} ({engine_id}, text='{preview}'): {exc}"


def _write_silence_wav_atomic(
    final_output_wav: Path,
    *,
    duration_sec: float,
    sample_rate: int = 24000,
    channels: int = 1,
) -> float:
    """Write a normalized 24kHz mono 16-bit PCM silence WAV atomically."""
    final_output_wav.parent.mkdir(parents=True, exist_ok=True)
    nframes = max(1, int(round(duration_sec * sample_rate)))
    silence_bytes = b"\x00" * (nframes * channels * 2)
    tmp_path = final_output_wav.with_name(f"{final_output_wav.name}.tmp")
    try:
        with tmp_path.open("wb") as raw_handle:
            with wave.open(raw_handle, "wb") as dst:
                dst.setnchannels(channels)
                dst.setsampwidth(2)
                dst.setframerate(sample_rate)
                dst.writeframes(silence_bytes)
            raw_handle.flush()
            os.fsync(raw_handle.fileno())
        os.replace(tmp_path, final_output_wav)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise
    return nframes / sample_rate
