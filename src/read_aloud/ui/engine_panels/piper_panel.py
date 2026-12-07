"""Piper TTS settings panel (local CPU ProcessPoolExecutor 2..4 workers)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PySide6.QtWidgets import QComboBox, QDoubleSpinBox, QSpinBox, QVBoxLayout, QWidget

from read_aloud.infrastructure.models.downloader import missing_piper_voice_files
from read_aloud.infrastructure.tts.piper.catalog import (
    PIPER_LANGUAGE_NAMES,
    PIPER_VOICES_BY_LANGUAGE,
    format_piper_voice_label,
    language_for_piper_voice,
)
from read_aloud.ui.engine_panels.base import (
    EngineRequirementsInfo,
    EngineSettingsPanel,
    configure_combo_box,
)
from read_aloud.ui.widgets.hybrid_weights_widget import HybridWeightsWidget

DEFAULT_PIPER_LANGUAGE = "uk"
DEFAULT_PIPER_VOICES: tuple[str, ...] = tuple(
    voice for voices in PIPER_VOICES_BY_LANGUAGE.values() for voice in voices
)

PIPER_REQUIREMENTS_INFO = EngineRequirementsInfo(
    title="Piper TTS — System Requirements",
    tooltip=(
        "Piper TTS (Local CPU):\n"
        "• Compute: CPU only (no GPU required)\n"
        "• RAM: ~150–300 MB per worker (2 GB+ free recommended)\n"
        "• Disk: ~15–150 MB per voice (.onnx + .onnx.json)\n"
        "• Runtime: Python 3.14 + onnxruntime + libespeak-ng1\n"
        "Click for details."
    ),
    rows=(
        ("Compute", "CPU only (x86_64 / ARM64); no GPU required"),
        ("CPU", "Multi-core CPU (2+ cores recommended for 2–4 parallel workers)"),
        ("RAM", "~150–300 MB per worker (~0.5–1.2 GB for 2–4 workers); 2 GB+ free recommended"),
        ("Disk (weights)", "~15–150 MB per voice (low ~15–20 MB, medium ~60–75 MB, high ~100–150 MB)"),
        ("Runtime", "Isolated Python 3.14 venv (piper-tts 1.9.0, onnxruntime 1.32.0)"),
        ("System packages", "libespeak-ng1, ffmpeg, ffprobe"),
        ("Weights sharing", "Each voice requires its own .onnx + .onnx.json pair (cached per voice)"),
    ),
    note="Supports 7 UI languages (en, uk, de, ru, fr, es, it). Downloaded voices are reused automatically.",
)


def _validate_piper_weights(path: Path) -> tuple[bool, str]:
    if not path.exists() or not path.is_dir():
        return False, "Piper weights directory not found"
    onnx_files = list(path.glob("*.onnx"))
    if not onnx_files:
        return False, "Directory must contain at least one .onnx voice model"
    return True, f"Found {len(onnx_files)} Piper voice model(s)"


class PiperSettingsPanel(EngineSettingsPanel):
    """Settings panel for Piper TTS without any chunk-size override."""

    engine_id = "piper"
    display_name = "Piper TTS (Local CPU)"
    is_local = True

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(10)

        form = self._create_form_layout()

        self.language_combo = configure_combo_box(QComboBox(), min_contents_length=14)
        for lang_code, lang_name in PIPER_LANGUAGE_NAMES.items():
            self.language_combo.addItem(lang_name, lang_code)
        self._add_form_row(form, "Language:", self.language_combo)

        self.voice_combo = configure_combo_box(QComboBox(), min_contents_length=18)
        self._add_form_row(form, "Voice:", self.voice_combo)

        self.workers_spin = QSpinBox()
        self.workers_spin.setRange(2, 4)
        self.workers_spin.setValue(2)
        self._add_form_row(form, "Workers (2-4):", self.workers_spin)

        self.onnx_threads_spin = QSpinBox()
        self.onnx_threads_spin.setRange(1, 16)
        self.onnx_threads_spin.setValue(2)
        self._add_form_row(form, "ONNX threads:", self.onnx_threads_spin)

        self.speed_spin = QDoubleSpinBox()
        self.speed_spin.setRange(0.50, 2.00)
        self.speed_spin.setSingleStep(0.05)
        self.speed_spin.setDecimals(2)
        self.speed_spin.setValue(1.00)
        self._add_form_row(form, "Speed scale:", self.speed_spin)

        self.noise_spin = QDoubleSpinBox()
        self.noise_spin.setRange(0.00, 1.50)
        self.noise_spin.setSingleStep(0.05)
        self.noise_spin.setDecimals(3)
        self.noise_spin.setValue(0.667)
        self._add_form_row(form, "Noise scale:", self.noise_spin)

        self.weights_widget = HybridWeightsWidget(
            validator=self._validate_selected_voice_weights,
            dialog_title="Select Piper Voice Weights Directory",
        )
        self._add_form_row(form, "Model weights:", self.weights_widget)

        root.addLayout(form)

        self._select_language(DEFAULT_PIPER_LANGUAGE)

        self.language_combo.currentIndexChanged.connect(self._on_language_changed)
        self.voice_combo.currentIndexChanged.connect(self._on_voice_changed)
        self.workers_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.onnx_threads_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.speed_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.noise_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.weights_widget.validity_changed.connect(lambda _: self.config_changed.emit())

    def current_language(self) -> str:
        return str(self.language_combo.currentData() or "")

    def current_voice(self) -> str:
        data = self.voice_combo.currentData()
        return str(data) if data else self.voice_combo.currentText().strip()

    def _select_language(self, lang_code: str) -> None:
        idx = self.language_combo.findData(lang_code)
        if idx >= 0:
            self.language_combo.blockSignals(True)
            self.language_combo.setCurrentIndex(idx)
            self.language_combo.blockSignals(False)
        self._populate_voices_for_language(self.current_language())

    def _populate_voices_for_language(self, lang_code: str) -> None:
        self.voice_combo.blockSignals(True)
        self.voice_combo.clear()
        for voice_id in PIPER_VOICES_BY_LANGUAGE.get(lang_code, ()):
            self.voice_combo.addItem(format_piper_voice_label(lang_code, voice_id), voice_id)
        self.voice_combo.blockSignals(False)

    def _validate_selected_voice_weights(self, path: Path) -> tuple[bool, str]:
        ok, message = _validate_piper_weights(path)
        if not ok:
            return False, message
        voice = self.current_voice()
        if voice:
            missing = missing_piper_voice_files(path, voice)
            if missing:
                return False, f"Missing Piper files for {voice}: {', '.join(missing)}"
            return True, f"Ready ({voice})"
        return True, message

    def system_requirements_info(self) -> EngineRequirementsInfo:
        return PIPER_REQUIREMENTS_INFO

    def _on_language_changed(self, _index: int) -> None:
        self._populate_voices_for_language(self.current_language())
        self.weights_widget.revalidate()
        self.config_changed.emit()

    def _on_voice_changed(self, _index: int) -> None:
        self.weights_widget.revalidate()
        self.config_changed.emit()

    def get_config(self) -> dict[str, Any]:
        voice = self.current_voice()
        weights_dir = self.weights_widget.weights_dir
        model_path = str(weights_dir / f"{voice}.onnx") if weights_dir and voice else ""
        return {
            "language": self.current_language(),
            "voice": voice,
            "workers": self.workers_spin.value(),
            "onnx_threads": self.onnx_threads_spin.value(),
            "length_scale": round(self.speed_spin.value(), 3),
            "noise_scale": round(self.noise_spin.value(), 3),
            "weights_dir": str(weights_dir) if weights_dir else "",
            "model_path": model_path,
        }

    def set_config(self, config: dict[str, Any]) -> None:
        voice = str(config.get("voice", "")).strip()
        lang = str(config.get("language", "")).strip().lower()
        if not lang and voice:
            lang = language_for_piper_voice(voice) or ""
        if lang and self.language_combo.findData(lang) >= 0:
            self._select_language(lang)
        if voice:
            idx = self.voice_combo.findData(voice)
            if idx >= 0:
                self.voice_combo.setCurrentIndex(idx)
            else:
                label = format_piper_voice_label(self.current_language(), voice)
                self.voice_combo.addItem(label, voice)
                self.voice_combo.setCurrentIndex(self.voice_combo.count() - 1)
        if "workers" in config:
            self.workers_spin.setValue(int(config["workers"]))
        if "onnx_threads" in config:
            self.onnx_threads_spin.setValue(int(config["onnx_threads"]))
        if "length_scale" in config:
            self.speed_spin.setValue(float(config["length_scale"]))
        if "noise_scale" in config:
            self.noise_spin.setValue(float(config["noise_scale"]))
        if "weights_dir" in config and config["weights_dir"]:
            self.weights_widget.set_weights_dir(Path(str(config["weights_dir"])))

    def validate(self) -> list[str]:
        errors: list[str] = []
        if self.current_language() not in PIPER_VOICES_BY_LANGUAGE:
            errors.append("Unsupported Piper language selected.")
        if not self.current_voice():
            errors.append("Piper voice is required.")
        if not (2 <= self.workers_spin.value() <= 4):
            errors.append("Piper worker count must be between 2 and 4.")
        if not self.weights_widget.is_valid:
            errors.append("Download or select a valid Piper weights directory.")
        return errors
