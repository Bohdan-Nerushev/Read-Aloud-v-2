"""Domain configuration models and immutable chunking bounds."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any, Final

# Fixed global chunking window (no user override permitted).
CHUNK_MIN_CHARS: Final[int] = 200
CHUNK_MAX_CHARS: Final[int] = 250


class ExportFormat(StrEnum):
    """Supported final audiobook export formats."""

    MP3 = "mp3"
    WAV = "wav"


@dataclass(slots=True)
class ExportConfig:
    """Output audio export settings bound to a synthesis job."""

    format: ExportFormat = ExportFormat.MP3
    output_dir: Path = Path("final")
    output_name: str = ""
    bitrate: str = "128k"
    sample_rate: int = 24000
    channels: int = 1


@dataclass(slots=True)
class AppConfig:
    """Application-level user preferences (never exposes chunk-size overrides)."""

    default_engine_id: str = "piper"
    default_export_format: ExportFormat = ExportFormat.MP3
    default_output_dir: Path = Path("final")
    sentence_pause_sec: float = 0.30
    paragraph_pause_sec: float = 0.65
    engine_settings: dict[str, dict[str, Any]] = field(default_factory=dict)
