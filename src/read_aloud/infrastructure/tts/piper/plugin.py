"""Piper TTS Open/Closed engine plugin."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Final

from read_aloud.infrastructure.tts.gpu_lock import GLOBAL_GPU_LOCK, SingleGpuSlotLock
from read_aloud.infrastructure.tts.piper.catalog import PIPER_SUPPORTED_LANGUAGES
from read_aloud.infrastructure.tts.piper.pipeline import PiperPipeline
from read_aloud.infrastructure.xdg import XdgPaths

MIN_WORKERS: Final[int] = 2
MAX_WORKERS: Final[int] = 4


def resolve_piper_model_path(config: dict[str, Any]) -> str:
    """Resolve Piper .onnx model_path from explicit model_path or weights_dir + voice."""
    explicit = str(config.get("model_path") or "").strip()
    if explicit:
        return explicit
    weights_dir = str(config.get("weights_dir") or "").strip()
    voice = str(config.get("voice") or "").strip()
    if weights_dir and voice:
        return str(Path(weights_dir) / f"{voice}.onnx")
    return ""


class PiperPlugin:
    """TtsEnginePlugin implementation for local Piper ONNX TTS."""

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
        return "piper"

    @property
    def display_name(self) -> str:
        return "Piper TTS"

    @property
    def is_local(self) -> bool:
        return True

    def requires_gpu(self, config: dict[str, Any]) -> bool:
        return bool(config.get("use_cuda", False))

    def supported_languages(self) -> tuple[str, ...]:
        return PIPER_SUPPORTED_LANGUAGES

    def validate_config(self, config: dict[str, Any]) -> list[str]:
        errors: list[str] = []
        model_path = resolve_piper_model_path(config)
        if not model_path:
            errors.append("Piper requires a non-empty 'model_path' (.onnx voice file).")

        workers = config.get("workers", MIN_WORKERS)
        if isinstance(workers, bool) or not isinstance(workers, int) or not (
            MIN_WORKERS <= workers <= MAX_WORKERS
        ):
            errors.append(
                f"Piper 'workers' must be an integer between {MIN_WORKERS} and {MAX_WORKERS}."
            )

        length_scale = config.get("length_scale", 1.0)
        if not isinstance(length_scale, (int, float)) or isinstance(length_scale, bool) or length_scale <= 0:
            errors.append("Piper 'length_scale' must be a positive number.")

        noise_scale = config.get("noise_scale", 0.667)
        if not isinstance(noise_scale, (int, float)) or isinstance(noise_scale, bool) or noise_scale < 0:
            errors.append("Piper 'noise_scale' must be >= 0.")

        noise_w_scale = config.get("noise_w_scale", 0.8)
        if not isinstance(noise_w_scale, (int, float)) or isinstance(noise_w_scale, bool) or noise_w_scale < 0:
            errors.append("Piper 'noise_w_scale' must be >= 0.")

        volume = config.get("volume", 1.0)
        if not isinstance(volume, (int, float)) or isinstance(volume, bool) or volume <= 0:
            errors.append("Piper 'volume' must be a positive number.")

        use_cuda = config.get("use_cuda", False)
        if not isinstance(use_cuda, bool):
            errors.append("Piper 'use_cuda' must be a boolean.")

        return errors

    def create_pipeline(self, config: dict[str, Any], workspace: Path) -> PiperPipeline:
        py_exec = self._resolve_python(config)
        resolved_cfg = dict(config)
        model_path = resolve_piper_model_path(resolved_cfg)
        if model_path:
            resolved_cfg["model_path"] = model_path
        return PiperPipeline(
            config=resolved_cfg,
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
        return XdgPaths.resolve().runtimes_dir / "piper" / "venv" / "bin" / "python"
