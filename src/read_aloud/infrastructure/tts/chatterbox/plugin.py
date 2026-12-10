"""Chatterbox Multilingual TTS Open/Closed engine plugin."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Final

from read_aloud.infrastructure.tts.chatterbox.pipeline import ChatterboxPipeline
from read_aloud.infrastructure.tts.gpu_lock import GLOBAL_GPU_LOCK, SingleGpuSlotLock
from read_aloud.infrastructure.xdg import XdgPaths

# Exact 23 languages supported by chatterbox-tts 0.1.7 (Ukrainian 'uk' excluded).
CHATTERBOX_SUPPORTED_LANGUAGES: Final[tuple[str, ...]] = (
    "ar",
    "da",
    "de",
    "el",
    "en",
    "es",
    "fi",
    "fr",
    "he",
    "hi",
    "it",
    "ja",
    "ko",
    "ms",
    "nl",
    "no",
    "pl",
    "pt",
    "ru",
    "sv",
    "sw",
    "tr",
    "zh",
)

# Ordered target languages for UI that Chatterbox Multilingual actually supports (excludes 'uk').
CHATTERBOX_UI_LANGUAGE_NAMES: Final[dict[str, str]] = {
    "en": "English",
    "de": "German",
    "ru": "Russian",
    "fr": "French",
    "es": "Spanish",
    "it": "Italian",
}

_DEVICE_RE = re.compile(r"^(cpu|cuda(:\d+)?)$")


class ChatterboxPlugin:
    """TtsEnginePlugin implementation for local Chatterbox Multilingual TTS."""

    def __init__(
        self,
        *,
        python_executable: Path | None = None,
        gpu_lock: SingleGpuSlotLock = GLOBAL_GPU_LOCK,
    ) -> None:
        self._python_executable = python_executable
        self._gpu_lock = gpu_lock

    @property
    def engine_id(self) -> str:
        return "chatterbox"

    @property
    def display_name(self) -> str:
        return "Chatterbox Multilingual TTS"

    @property
    def is_local(self) -> bool:
        return True

    def requires_gpu(self, config: dict[str, Any]) -> bool:
        return str(config.get("device", "cuda")).strip().lower().startswith("cuda")

    def supported_languages(self) -> tuple[str, ...]:
        return CHATTERBOX_SUPPORTED_LANGUAGES

    def validate_config(self, config: dict[str, Any]) -> list[str]:
        errors: list[str] = []

        raw_lang = config.get("language_id") or config.get("language") or "en"
        language_id = str(raw_lang).strip().lower()
        if language_id not in CHATTERBOX_SUPPORTED_LANGUAGES:
            errors.append(
                f"Chatterbox does not support language '{language_id}'. "
                f"Supported: {', '.join(CHATTERBOX_SUPPORTED_LANGUAGES)}."
            )

        device = str(config.get("device", "cuda")).strip().lower()
        if not _DEVICE_RE.match(device):
            errors.append("Chatterbox 'device' must be 'cpu', 'cuda', or 'cuda:<index>'.")

        exaggeration = config.get("exaggeration", 0.5)
        if not _is_real_number(exaggeration) or not (0.0 <= float(exaggeration) <= 2.0):
            errors.append("Chatterbox 'exaggeration' must be between 0.0 and 2.0.")

        cfg_weight = config.get("cfg_weight", 0.4)
        if not _is_real_number(cfg_weight) or not (0.0 <= float(cfg_weight) <= 1.0):
            errors.append("Chatterbox 'cfg_weight' must be between 0.0 and 1.0.")

        temperature = config.get("temperature", 0.7)
        if not _is_real_number(temperature) or float(temperature) <= 0.0:
            errors.append("Chatterbox 'temperature' must be > 0.0.")

        repetition_penalty = config.get("repetition_penalty", 2.0)
        if not _is_real_number(repetition_penalty) or float(repetition_penalty) < 1.0:
            errors.append("Chatterbox 'repetition_penalty' must be >= 1.0.")

        audio_prompt = config.get("audio_prompt_path") or config.get("reference_audio")
        if isinstance(audio_prompt, (str, Path)):
            prompt_str = str(audio_prompt).strip()
            if prompt_str and not Path(prompt_str).expanduser().is_file():
                errors.append(f"Chatterbox reference audio file not found: '{prompt_str}'.")
        elif audio_prompt is not None:
            errors.append("Chatterbox 'audio_prompt_path' must be a file path string.")

        return errors

    def create_pipeline(self, config: dict[str, Any], workspace: Path) -> ChatterboxPipeline:
        py_exec = self._resolve_python(config)
        return ChatterboxPipeline(
            config=config,
            workspace=workspace,
            python_executable=py_exec,
            gpu_lock=self._gpu_lock,
        )

    def _resolve_python(self, config: dict[str, Any]) -> Path:
        configured = config.get("python_executable")
        if configured:
            return Path(configured)
        if self._python_executable is not None:
            return self._python_executable
        return XdgPaths.resolve().runtimes_dir / "chatterbox" / "venv" / "bin" / "python"


def _is_real_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)
