"""Microsoft Edge TTS Open/Closed engine plugin."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Final

from read_aloud.infrastructure.tts.edge.pipeline import EdgePipeline

EDGE_SUPPORTED_LANGUAGES: Final[tuple[str, ...]] = (
    "ar",
    "bg",
    "ca",
    "cs",
    "da",
    "de",
    "el",
    "en",
    "es",
    "fi",
    "fr",
    "he",
    "hi",
    "hu",
    "it",
    "ja",
    "ko",
    "ms",
    "nl",
    "no",
    "pl",
    "pt",
    "ro",
    "ru",
    "sk",
    "sv",
    "sw",
    "tr",
    "uk",
    "vi",
    "zh",
)

MIN_CONCURRENCY: Final[int] = 1
MAX_CONCURRENCY: Final[int] = 5
DEFAULT_CONCURRENCY: Final[int] = 3

_PERCENT_RE = re.compile(r"^[+-]\d+%$")
_PITCH_RE = re.compile(r"^[+-]\d+Hz$")


class EdgePlugin:
    """TtsEnginePlugin implementation for Microsoft Edge TTS (Python 3.15.2 native)."""

    @property
    def engine_id(self) -> str:
        return "edge"

    @property
    def display_name(self) -> str:
        return "Microsoft Edge TTS"

    @property
    def is_local(self) -> bool:
        return False

    def requires_gpu(self, config: dict[str, Any]) -> bool:
        return False

    def supported_languages(self) -> tuple[str, ...]:
        return EDGE_SUPPORTED_LANGUAGES

    def validate_config(self, config: dict[str, Any]) -> list[str]:
        errors: list[str] = []

        voice = config.get("voice", "en-US-EmmaMultilingualNeural")
        if not isinstance(voice, str) or not voice.strip():
            errors.append("Edge TTS requires a non-empty 'voice' identifier.")

        concurrency = config.get("concurrency", DEFAULT_CONCURRENCY)
        if (
            isinstance(concurrency, bool)
            or not isinstance(concurrency, int)
            or not (MIN_CONCURRENCY <= concurrency <= MAX_CONCURRENCY)
        ):
            errors.append(
                f"Edge TTS 'concurrency' must be an integer between "
                f"{MIN_CONCURRENCY} and {MAX_CONCURRENCY}."
            )

        rate = str(config.get("rate", "+0%"))
        if not _PERCENT_RE.match(rate):
            errors.append("Edge TTS 'rate' must match '[+-]<int>%' (e.g., '+0%', '-10%').")

        volume = str(config.get("volume", "+0%"))
        if not _PERCENT_RE.match(volume):
            errors.append("Edge TTS 'volume' must match '[+-]<int>%' (e.g., '+0%').")

        pitch = str(config.get("pitch", "+0Hz"))
        if not _PITCH_RE.match(pitch):
            errors.append("Edge TTS 'pitch' must match '[+-]<int>Hz' (e.g., '+0Hz').")

        return errors

    def create_pipeline(self, config: dict[str, Any], workspace: Path) -> EdgePipeline:
        return EdgePipeline(config=config, workspace=workspace)
