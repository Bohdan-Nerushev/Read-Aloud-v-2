"""Piper TTS settings panel (local CPU ProcessPoolExecutor 2..4 workers)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PySide6.QtWidgets import QComboBox, QDoubleSpinBox, QSpinBox, QVBoxLayout, QWidget

from read_aloud.ui.engine_panels.base import EngineSettingsPanel
from read_aloud.ui.widgets.hybrid_weights_widget import HybridWeightsWidget

DEFAULT_PIPER_VOICES: tuple[str, ...] = (
    "uk_UA-ukrainian_tts-medium",
    "uk_UA-lada-x_low",
    "en_US-lessac-medium",
    "de_DE-thorsten-medium",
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

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(10)

        form = self._create_form_layout()

        self.voice_combo = QComboBox()
        self.voice_combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.voice_combo.setMinimumContentsLength(18)
        self.voice_combo.addItems(DEFAULT_PIPER_VOICES)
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

        root.addLayout(form)

        self.weights_widget = HybridWeightsWidget(
            validator=_validate_piper_weights,
            dialog_title="Select Piper Voice Weights Directory",
        )
        root.addWidget(self.weights_widget)

        self.voice_combo.currentTextChanged.connect(lambda _: self.config_changed.emit())
        self.workers_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.onnx_threads_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.speed_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.noise_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.weights_widget.validity_changed.connect(lambda _: self.config_changed.emit())

    def get_config(self) -> dict[str, Any]:
        return {
            "voice": self.voice_combo.currentText(),
            "workers": self.workers_spin.value(),
            "onnx_threads": self.onnx_threads_spin.value(),
            "length_scale": round(self.speed_spin.value(), 3),
            "noise_scale": round(self.noise_spin.value(), 3),
            "weights_dir": str(self.weights_widget.weights_dir)
            if self.weights_widget.weights_dir
            else "",
        }

    def set_config(self, config: dict[str, Any]) -> None:
        voice = str(config.get("voice", ""))
        if voice:
            idx = self.voice_combo.findText(voice)
            if idx >= 0:
                self.voice_combo.setCurrentIndex(idx)
            else:
                self.voice_combo.addItem(voice)
                self.voice_combo.setCurrentText(voice)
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
        if not self.voice_combo.currentText().strip():
            errors.append("Piper voice is required.")
        if not (2 <= self.workers_spin.value() <= 4):
            errors.append("Piper worker count must be between 2 and 4.")
        if not self.weights_widget.is_valid:
            errors.append("Download or select a valid Piper weights directory.")
        return errors
