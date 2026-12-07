"""Core domain entities and value objects for Read-Aloud v2."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from pathlib import Path
from typing import Any, Literal

from read_aloud.domain.configs import ExportFormat


class JobStatus(StrEnum):
    """Lifecycle states for a synthesis job."""

    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    POST_PROCESSING = "POST_PROCESSING"
    CANCELLING = "CANCELLING"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
    FAILED = "FAILED"


class ChunkStatus(StrEnum):
    """Execution states for an individual text chunk."""

    PENDING = "PENDING"
    RUNNING = "RUNNING"
    DONE = "DONE"
    FAILED = "FAILED"


@dataclass(frozen=True, slots=True)
class EngineSnapshot:
    """Immutable engine selection and configuration bound to a job at enqueue time."""

    engine_id: str
    display_name: str
    config: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "engine_id": self.engine_id,
            "display_name": self.display_name,
            "config": dict(self.config),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EngineSnapshot:
        return cls(
            engine_id=str(data["engine_id"]),
            display_name=str(data.get("display_name", data["engine_id"])),
            config=dict(data.get("config", {})),
        )


@dataclass(slots=True)
class Chunk:
    """Single deterministic text chunk with synthesis metadata."""

    index: int
    text: str
    paragraph_end: bool = False
    status: ChunkStatus = ChunkStatus.PENDING
    audio_path: Path | None = None
    duration_sec: float | None = None
    error: str | None = None


@dataclass(slots=True)
class Job:
    """Synthesis job persisted in SQLite and isolated in a ULID workspace."""

    id: str
    source_path: Path
    source_name: str
    output_name: str
    output_dir: Path
    export_format: ExportFormat
    engine_snapshot: EngineSnapshot
    status: JobStatus = JobStatus.QUEUED
    queue_order: int = 0
    total_chunks: int = 0
    completed_chunks: int = 0
    workspace_dir: Path = field(default_factory=Path)
    output_path: Path | None = None
    error_message: str | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass(frozen=True, slots=True)
class RuntimeMetrics:
    """Live telemetry snapshot for the active TTS engine runtime."""

    status: Literal["not_active", "active"] = "not_active"
    engine_id: str | None = None
    device: str | None = None
    ram_rss_mb: float = 0.0
    vram_used_mb: float = 0.0
    active_workers: int = 0
    uptime_sec: float = 0.0
    idle_policy: str = "ephemeral_zero_retention"


@dataclass(frozen=True, slots=True)
class SystemResources:
    """Live host resource snapshot collected without elevated privileges.

    Unavailable metrics are represented explicitly as ``None`` rather than 0.
    """

    cpu_percent: float | None = None
    cpu_cores_physical: int | None = None
    cpu_cores_logical: int | None = None
    cpu_freq_mhz: float | None = None
    load_avg_1m: float | None = None
    cpu_temp_c: float | None = None
    ram_used_gb: float | None = None
    ram_total_gb: float | None = None
    ram_available_gb: float | None = None
    ram_percent: float | None = None
    swap_used_gb: float | None = None
    swap_total_gb: float | None = None
    swap_percent: float | None = None
    gpu_name: str | None = None
    gpu_util_percent: float | None = None
    gpu_vram_used_mb: float | None = None
    gpu_vram_total_mb: float | None = None
    gpu_temp_c: float | None = None
    disk_free_gb: float | None = None
    disk_total_gb: float | None = None
    disk_percent: float | None = None
