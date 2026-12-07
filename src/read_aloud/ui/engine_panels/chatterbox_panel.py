"""Chatterbox Multilingual TTS settings panel (23 languages, GPU/CPU, OOM hint)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Final

from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from read_aloud.ui.engine_panels.base import EngineSettingsPanel
from read_aloud.ui.widgets.elided_label import ElidedLabel
from read_aloud.ui.widgets.hybrid_weights_widget import HybridWeightsWidget

# Verified 23 supported languages in chatterbox-tts 0.1.7 (deliberately excludes uk).
CHATTERBOX_LANGUAGES: Final[tuple[str, ...]] = (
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


def _validate_chatterbox_weights(path: Path) -> tuple[bool, str]:
    if not path.exists() or not path.is_dir():
        return False, "Chatterbox weights directory not found"
    if not any(path.iterdir()):
        return False, "Chatterbox weights directory is empty"
    return True, "Chatterbox weights verified"


class ChatterboxSettingsPanel(EngineSettingsPanel):
    """Settings panel for Chatterbox Multilingual TTS without any chunk-size override."""

    engine_id = "chatterbox"
    display_name = "Chatterbox TTS (Local GPU/CPU)"

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._reference_audio: Path | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(10)

        form = self._create_form_layout()

        self.language_combo = QComboBox()
        self.language_combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.language_combo.setMinimumContentsLength(10)
        self.language_combo.addItems(CHATTERBOX_LANGUAGES)
        self.language_combo.setCurrentText("en")
        self._add_form_row(form, "Language (23):", self.language_combo)

        self.device_combo = QComboBox()
        self.device_combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.device_combo.setMinimumContentsLength(10)
        self.device_combo.addItems(["cuda", "cpu"])
        self._add_form_row(form, "Compute device:", self.device_combo)

        self.exaggeration_spin = QDoubleSpinBox()
        self.exaggeration_spin.setRange(0.00, 2.00)
        self.exaggeration_spin.setSingleStep(0.05)
        self.exaggeration_spin.setDecimals(2)
        self.exaggeration_spin.setValue(0.50)
        self._add_form_row(form, "Exaggeration:", self.exaggeration_spin)

        self.cfg_weight_spin = QDoubleSpinBox()
        self.cfg_weight_spin.setRange(0.00, 1.00)
        self.cfg_weight_spin.setSingleStep(0.05)
        self.cfg_weight_spin.setDecimals(2)
        self.cfg_weight_spin.setValue(0.50)
        self._add_form_row(form, "CFG weight:", self.cfg_weight_spin)

        # Reference audio picker row
        ref_container = QWidget()
        ref_container.setObjectName("fieldRow")
        ref_layout = QHBoxLayout(ref_container)
        ref_layout.setContentsMargins(0, 0, 0, 0)
        ref_layout.setSpacing(6)
        self.ref_audio_label = ElidedLabel("Default voice")
        self.ref_audio_label.setProperty("role", "mono")
        self.ref_browse_btn = QPushButton("Browse...")
        self.ref_browse_btn.setProperty("variant", "compact")
        self.ref_clear_btn = QPushButton("Clear")
        self.ref_clear_btn.setProperty("variant", "compact")
        self.ref_clear_btn.setEnabled(False)
        ref_layout.addWidget(self.ref_audio_label, 1)
        ref_layout.addWidget(self.ref_browse_btn)
        ref_layout.addWidget(self.ref_clear_btn)
        self._add_form_row(form, "Reference audio:", ref_container)

        root.addLayout(form)

        self.weights_widget = HybridWeightsWidget(
            validator=_validate_chatterbox_weights,
            dialog_title="Select Chatterbox Weights Directory",
        )
        root.addWidget(self.weights_widget)

        self.oom_hint_label = QLabel(
            "6 GB VRAM safe mode: single GPU worker with automatic CUDA OOM CPU fallback."
        )
        self.oom_hint_label.setProperty("role", "secondary")
        self.oom_hint_label.setWordWrap(True)
        root.addWidget(self.oom_hint_label)

        self.ref_browse_btn.clicked.connect(self._on_browse_reference)
        self.ref_clear_btn.clicked.connect(self._on_clear_reference)
        self.language_combo.currentTextChanged.connect(lambda _: self.config_changed.emit())
        self.device_combo.currentTextChanged.connect(lambda _: self.config_changed.emit())
        self.exaggeration_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.cfg_weight_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.weights_widget.validity_changed.connect(lambda _: self.config_changed.emit())

    def set_device(self, device: str) -> None:
        """Switch compute device programmatically (e.g. OOM fallback to cpu)."""
        idx = self.device_combo.findText(device)
        if idx >= 0:
            self.device_combo.setCurrentIndex(idx)

    def set_reference_audio(self, path: Path | str | None) -> None:
        if not path:
            self._reference_audio = None
            self.ref_audio_label.setText("Default voice")
            self.ref_clear_btn.setEnabled(False)
        else:
            self._reference_audio = Path(path)
            self.ref_audio_label.setText(str(self._reference_audio))
            self.ref_clear_btn.setEnabled(True)
        self.config_changed.emit()

    def _on_browse_reference(self) -> None:
        chosen, _ = QFileDialog.getOpenFileName(
            self,
            "Select Reference Audio",
            "",
            "Audio Files (*.wav *.mp3 *.flac);;All Files (*)",
        )
        if chosen:
            self.set_reference_audio(Path(chosen))

    def _on_clear_reference(self) -> None:
        self.set_reference_audio(None)

    def get_config(self) -> dict[str, Any]:
        return {
            "language": self.language_combo.currentText(),
            "device": self.device_combo.currentText(),
            "exaggeration": round(self.exaggeration_spin.value(), 3),
            "cfg_weight": round(self.cfg_weight_spin.value(), 3),
            "reference_audio": str(self._reference_audio) if self._reference_audio else "",
            "weights_dir": str(self.weights_widget.weights_dir)
            if self.weights_widget.weights_dir
            else "",
        }

    def set_config(self, config: dict[str, Any]) -> None:
        lang = str(config.get("language", ""))
        if lang and self.language_combo.findText(lang) >= 0:
            self.language_combo.setCurrentText(lang)
        device = str(config.get("device", ""))
        if device and self.device_combo.findText(device) >= 0:
            self.device_combo.setCurrentText(device)
        if "exaggeration" in config:
            self.exaggeration_spin.setValue(float(config["exaggeration"]))
        if "cfg_weight" in config:
            self.cfg_weight_spin.setValue(float(config["cfg_weight"]))
        if "reference_audio" in config:
            self.set_reference_audio(config["reference_audio"] or None)
        if "weights_dir" in config and config["weights_dir"]:
            self.weights_widget.set_weights_dir(Path(str(config["weights_dir"])))

    def validate(self) -> list[str]:
        errors: list[str] = []
        if self.language_combo.currentText() not in CHATTERBOX_LANGUAGES:
            errors.append("Unsupported Chatterbox language selected.")
        if self.device_combo.currentText() not in {"cuda", "cpu"}:
            errors.append("Chatterbox device must be 'cuda' or 'cpu'.")
        if not self.weights_widget.is_valid:
            errors.append("Download or select a valid Chatterbox weights directory.")
        return errors
