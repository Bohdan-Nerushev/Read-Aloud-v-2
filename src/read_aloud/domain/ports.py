"""Hexagonal port contracts (protocols) for Read-Aloud v2."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any, Protocol, runtime_checkable

from read_aloud.domain.configs import ExportConfig
from read_aloud.domain.models import Chunk, ChunkStatus, Job, JobStatus, RuntimeMetrics


@runtime_checkable
class TtsPipeline(Protocol):
    """Active synthesis pipeline bound to a single job execution."""

    @property
    def engine_id(self) -> str: ...

    def start(self) -> None: ...

    def synthesize_chunk(self, chunk: Chunk, output_path: Path) -> Path: ...

    def stop(self, timeout_sec: float = 3.0) -> None: ...

    def get_worker_pids(self) -> list[int]: ...


@runtime_checkable
class TtsEnginePlugin(Protocol):
    """Open/Closed plugin contract for registering a TTS engine."""

    @property
    def engine_id(self) -> str: ...

    @property
    def display_name(self) -> str: ...

    @property
    def is_local(self) -> bool: ...

    def requires_gpu(self, config: dict[str, Any]) -> bool: ...

    def supported_languages(self) -> tuple[str, ...]: ...

    def validate_config(self, config: dict[str, Any]) -> list[str]:
        """Return a list of validation error messages (empty if valid)."""
        ...

    def create_pipeline(self, config: dict[str, Any], workspace: Path) -> TtsPipeline: ...


@runtime_checkable
class JobRepositoryPort(Protocol):
    """Persistence contract for jobs, chunks, queue order, and app state."""

    def create_job(self, job: Job, chunks: Sequence[Chunk]) -> None: ...

    def get_job(self, job_id: str) -> Job | None: ...

    def list_jobs(self) -> list[Job]: ...

    def update_job_status(
        self,
        job_id: str,
        status: JobStatus,
        *,
        error_message: str | None = None,
        output_path: Path | None = None,
    ) -> None: ...

    def update_job_progress(self, job_id: str, completed_chunks: int) -> None: ...

    def update_queue_order(self, ordered_job_ids: Sequence[str]) -> None: ...

    def delete_job(self, job_id: str) -> None: ...

    def get_chunks(self, job_id: str) -> list[Chunk]: ...

    def update_chunk_status(
        self,
        job_id: str,
        chunk_index: int,
        status: ChunkStatus,
        *,
        audio_path: Path | None = None,
        duration_sec: float | None = None,
        error: str | None = None,
    ) -> None: ...

    def get_app_state(self, key: str) -> str | None: ...

    def set_app_state(self, key: str, value: str) -> None: ...


@runtime_checkable
class AudioProcessorPort(Protocol):
    """Audio validation, post-processing, and final export contract."""

    def validate_chunk_audio(self, wav_path: Path) -> float: ...

    def post_process_chunk(
        self,
        input_path: Path,
        output_path: Path,
        *,
        paragraph_end: bool = False,
    ) -> float: ...

    def export_audiobook(
        self,
        chunk_paths: Sequence[Path],
        export_config: ExportConfig,
        *,
        title: str | None = None,
    ) -> Path: ...


@runtime_checkable
class MonitorPort(Protocol):
    """System RAM and GPU VRAM telemetry contract."""

    def sample(
        self,
        pids: Sequence[int],
        *,
        engine_id: str | None = None,
        device: str | None = None,
        uptime_sec: float = 0.0,
    ) -> RuntimeMetrics: ...

    def get_gpu_vram_used_mb(self) -> float: ...


@runtime_checkable
class ModelDownloaderPort(Protocol):
    """Background downloader for verified local TTS model weights."""

    def start_download(
        self,
        engine_id: str,
        options: dict[str, Any],
        *,
        on_progress: Callable[[int, str], None],
        on_finished: Callable[[Path], None],
        on_failed: Callable[[str], None],
    ) -> None: ...

    def cancel_download(self, engine_id: str) -> None: ...

    def cancel_all(self) -> None: ...

    def is_downloading(self, engine_id: str) -> bool: ...
