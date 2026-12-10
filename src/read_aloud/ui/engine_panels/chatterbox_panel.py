"""Chatterbox Multilingual TTS settings panel (verified target languages, GPU/CPU, OOM hint)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Final

from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QHBoxLayout,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from read_aloud.infrastructure.models.downloader import missing_chatterbox_files
from read_aloud.infrastructure.tts.chatterbox.plugin import CHATTERBOX_UI_LANGUAGE_NAMES
from read_aloud.ui.engine_panels.base import (
    EngineRequirementsInfo,
    EngineSettingsPanel,
    configure_combo_box,
)
from read_aloud.ui.widgets.elided_label import ElidedLabel
from read_aloud.ui.widgets.hybrid_weights_widget import HybridWeightsWidget

# Verified subset of target languages supported by chatterbox-tts 0.1.7 (excludes 'uk').
CHATTERBOX_LANGUAGES: Final[tuple[str, ...]] = tuple(CHATTERBOX_UI_LANGUAGE_NAMES.keys())

CHATTERBOX_REQUIREMENTS_INFO = EngineRequirementsInfo(
    title="Chatterbox Multilingual TTS — System Requirements",
    tooltip=(
        "Chatterbox Multilingual TTS (Local GPU/CPU):\n"
        "• GPU VRAM: 6 GB minimum, 10–12 GB+ recommended (CUDA)\n"
        "• RAM: 8 GB minimum, 16 GB+ recommended\n"
        "• Disk: ~3.3–3.5 GB shared weights + PyTorch venv\n"
        "• Languages: 6 UI languages (en, de, ru, fr, es, it; no uk)\n"
        "Click for details."
    ),
    rows=(
        ("Compute", "NVIDIA CUDA GPU strongly recommended; CPU fallback supported (slower)"),
        ("GPU VRAM", "6 GB minimum (single GPU slot safe mode); 10–12 GB+ recommended"),
        ("System RAM", "8 GB minimum; 16 GB+ recommended (especially for CPU fallback)"),
        ("Disk (weights)", "~3.3–3.5 GB for shared multilingual model (6 files) + PyTorch CUDA venv"),
        ("Runtime", "Isolated Python 3.12 venv (chatterbox-tts 0.1.7, PyTorch)"),
        ("Weights sharing", "Single shared weight set for all languages and reference voices"),
    ),
    note="Ukrainian (uk) is not supported by chatterbox-tts 0.1.7. CUDA OOM triggers automatic CPU fallback.",
)


def _validate_chatterbox_weights(path: Path) -> tuple[bool, str]:
    if not path.exists() or not path.is_dir():
        return False, "Chatterbox weights directory not found"
    missing = missing_chatterbox_files(path)
    if missing:
        return False, f"Missing Chatterbox files ({len(missing)}): {', '.join(missing)}"
    return True, "Chatterbox multilingual weights verified"


class ChatterboxSettingsPanel(EngineSettingsPanel):
    """Settings panel for Chatterbox Multilingual TTS without any chunk-size override."""

    engine_id = "chatterbox"
    display_name = "Chatterbox TTS (Local GPU/CPU)"
    is_local = True

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._reference_audio: Path | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(10)

        form = self._create_form_layout()

        self.language_combo = configure_combo_box(QComboBox(), min_contents_length=10)
        for lang_code, lang_name in CHATTERBOX_UI_LANGUAGE_NAMES.items():
            self.language_combo.addItem(lang_name, lang_code)
        default_idx = self.language_combo.findData("en")
        if default_idx >= 0:
            self.language_combo.setCurrentIndex(default_idx)
        self._add_form_row(form, "Language:", self.language_combo)

        self.device_combo = configure_combo_box(QComboBox(), min_contents_length=10)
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
        self.cfg_weight_spin.setValue(0.40)
        self._add_form_row(form, "CFG weight:", self.cfg_weight_spin)

        self.temperature_spin = QDoubleSpinBox()
        self.temperature_spin.setRange(0.05, 2.00)
        self.temperature_spin.setSingleStep(0.05)
        self.temperature_spin.setDecimals(2)
        self.temperature_spin.setValue(0.70)
        self._add_form_row(form, "Temperature:", self.temperature_spin)

        self.repetition_penalty_spin = QDoubleSpinBox()
        self.repetition_penalty_spin.setRange(1.00, 5.00)
        self.repetition_penalty_spin.setSingleStep(0.10)
        self.repetition_penalty_spin.setDecimals(2)
        self.repetition_penalty_spin.setValue(2.00)
        self._add_form_row(form, "Repetition penalty:", self.repetition_penalty_spin)

        # Reference audio picker row
        ref_container = QWidget()
        ref_container.setObjectName("fieldRow")
        ref_layout = QHBoxLayout(ref_container)
        ref_layout.setContentsMargins(0, 0, 0, 0)
        ref_layout.setSpacing(6)
        self.ref_audio_label = ElidedLabel("Default voice")
        self.ref_audio_label.setProperty("role", "mono")
        self.ref_browse_btn = QPushButton("Select")
        self.ref_browse_btn.setProperty("variant", "compact")
        self.ref_clear_btn = QPushButton("Clear")
        self.ref_clear_btn.setProperty("variant", "compact")
        self.ref_clear_btn.setEnabled(False)
        ref_layout.addWidget(self.ref_audio_label, 1)
        ref_layout.addWidget(self.ref_browse_btn)
        ref_layout.addWidget(self.ref_clear_btn)
        self._add_form_row(form, "Reference audio:", ref_container)

        self.weights_widget = HybridWeightsWidget(
            validator=_validate_chatterbox_weights,
            dialog_title="Select Chatterbox Weights Directory",
        )
        self._add_form_row(form, "Model weights:", self.weights_widget)

        root.addLayout(form)

        self.ref_browse_btn.clicked.connect(self._on_browse_reference)
        self.ref_clear_btn.clicked.connect(self._on_clear_reference)
        self.language_combo.currentIndexChanged.connect(lambda _: self.config_changed.emit())
        self.device_combo.currentTextChanged.connect(lambda _: self.config_changed.emit())
        self.exaggeration_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.cfg_weight_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.temperature_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.repetition_penalty_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.weights_widget.validity_changed.connect(lambda _: self.config_changed.emit())

    def current_language(self) -> str:
        return str(self.language_combo.currentData() or "")

    def system_requirements_info(self) -> EngineRequirementsInfo:
        return CHATTERBOX_REQUIREMENTS_INFO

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
        lang = self.current_language()
        ref_audio = str(self._reference_audio) if self._reference_audio else ""
        weights_dir = str(self.weights_widget.weights_dir) if self.weights_widget.weights_dir else ""
        return {
            "language": lang,
            "language_id": lang,
            "device": self.device_combo.currentText(),
            "exaggeration": round(self.exaggeration_spin.value(), 3),
            "cfg_weight": round(self.cfg_weight_spin.value(), 3),
            "temperature": round(self.temperature_spin.value(), 3),
            "repetition_penalty": round(self.repetition_penalty_spin.value(), 3),
            "reference_audio": ref_audio,
            "audio_prompt_path": ref_audio,
            "weights_dir": weights_dir,
            "model_dir": weights_dir,
        }

    def set_config(self, config: dict[str, Any]) -> None:
        raw_lang = config.get("language_id") or config.get("language") or ""
        lang = str(raw_lang).strip().lower()
        if lang:
            idx = self.language_combo.findData(lang)
            if idx >= 0:
                self.language_combo.setCurrentIndex(idx)
        device = str(config.get("device", ""))
        if device and self.device_combo.findText(device) >= 0:
            self.device_combo.setCurrentText(device)
        if "exaggeration" in config:
            self.exaggeration_spin.setValue(float(config["exaggeration"]))
        if "cfg_weight" in config:
            self.cfg_weight_spin.setValue(float(config["cfg_weight"]))
        if "temperature" in config:
            self.temperature_spin.setValue(float(config["temperature"]))
        if "repetition_penalty" in config:
            self.repetition_penalty_spin.setValue(float(config["repetition_penalty"]))
        if "audio_prompt_path" in config or "reference_audio" in config:
            ref = config.get("audio_prompt_path") or config.get("reference_audio") or None
            self.set_reference_audio(ref)
        weights = config.get("model_dir") or config.get("weights_dir")
        if weights:
            self.weights_widget.set_weights_dir(Path(str(weights)))

    def validate(self) -> list[str]:
        errors: list[str] = []
        if self.current_language() not in CHATTERBOX_LANGUAGES:
            errors.append("Unsupported Chatterbox language selected.")
        if self.device_combo.currentText() not in {"cuda", "cpu"}:
            errors.append("Chatterbox device must be 'cuda' or 'cpu'.")
        if not self.weights_widget.is_valid:
            errors.append("Download or select a valid Chatterbox weights directory.")
        return errors
