"""Edge TTS settings panel (online cloud synthesis, concurrency 1..5 default 3)."""

from __future__ import annotations

from typing import Any

from PySide6.QtWidgets import QComboBox, QLabel, QSpinBox, QVBoxLayout, QWidget

from read_aloud.infrastructure.tts.edge.catalog import (
    EDGE_LANGUAGE_NAMES,
    EDGE_VOICES_BY_LANGUAGE,
    format_edge_voice_label,
    language_for_edge_voice,
)
from read_aloud.ui.engine_panels.base import EngineSettingsPanel

DEFAULT_EDGE_LANGUAGE = "uk"
DEFAULT_EDGE_VOICES: tuple[str, ...] = tuple(
    voice for voices in EDGE_VOICES_BY_LANGUAGE.values() for voice in voices
)


class EdgeSettingsPanel(EngineSettingsPanel):
    """Settings panel for Microsoft Edge TTS without any chunk-size override."""

    engine_id = "edge"
    display_name = "Edge TTS (Online)"

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(10)

        form = self._create_form_layout()

        self.language_combo = QComboBox()
        self.language_combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.language_combo.setMinimumContentsLength(14)
        for lang_code, lang_name in EDGE_LANGUAGE_NAMES.items():
            self.language_combo.addItem(lang_name, lang_code)
        self._add_form_row(form, "Language:", self.language_combo)

        self.voice_combo = QComboBox()
        self.voice_combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.voice_combo.setMinimumContentsLength(18)
        self._add_form_row(form, "Voice:", self.voice_combo)

        self.concurrency_spin = QSpinBox()
        self.concurrency_spin.setRange(1, 5)
        self.concurrency_spin.setValue(3)
        self._add_form_row(form, "Concurrency (1-5):", self.concurrency_spin)

        self.rate_spin = QSpinBox()
        self.rate_spin.setRange(-50, 100)
        self.rate_spin.setValue(0)
        self.rate_spin.setSuffix("%")
        self._add_form_row(form, "Rate:", self.rate_spin)

        self.pitch_spin = QSpinBox()
        self.pitch_spin.setRange(-50, 50)
        self.pitch_spin.setValue(0)
        self.pitch_spin.setSuffix("Hz")
        self._add_form_row(form, "Pitch:", self.pitch_spin)

        self.volume_spin = QSpinBox()
        self.volume_spin.setRange(-50, 50)
        self.volume_spin.setValue(0)
        self.volume_spin.setSuffix("%")
        self._add_form_row(form, "Volume:", self.volume_spin)

        root.addLayout(form)

        self.note_label = QLabel(
            "Online synthesis uses 0 MB local model memory. Requires internet access."
        )
        self.note_label.setProperty("role", "secondary")
        self.note_label.setWordWrap(True)
        root.addWidget(self.note_label)

        self._select_language(DEFAULT_EDGE_LANGUAGE)

        self.language_combo.currentIndexChanged.connect(self._on_language_changed)
        self.voice_combo.currentIndexChanged.connect(lambda _: self.config_changed.emit())
        self.concurrency_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.rate_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.pitch_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.volume_spin.valueChanged.connect(lambda _: self.config_changed.emit())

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
        for voice_id in EDGE_VOICES_BY_LANGUAGE.get(lang_code, ()):
            self.voice_combo.addItem(format_edge_voice_label(lang_code, voice_id), voice_id)
        self.voice_combo.blockSignals(False)

    def _on_language_changed(self, _index: int) -> None:
        self._populate_voices_for_language(self.current_language())
        self.config_changed.emit()

    @staticmethod
    def _fmt_signed(value: int, unit: str) -> str:
        sign = "+" if value >= 0 else ""
        return f"{sign}{value}{unit}"

    @staticmethod
    def _parse_signed(raw: str | int, unit: str) -> int:
        if isinstance(raw, int):
            return raw
        cleaned = str(raw).strip().removesuffix(unit)
        return int(cleaned) if cleaned else 0

    def get_config(self) -> dict[str, Any]:
        return {
            "language": self.current_language(),
            "voice": self.current_voice(),
            "concurrency": self.concurrency_spin.value(),
            "rate": self._fmt_signed(self.rate_spin.value(), "%"),
            "pitch": self._fmt_signed(self.pitch_spin.value(), "Hz"),
            "volume": self._fmt_signed(self.volume_spin.value(), "%"),
        }

    def set_config(self, config: dict[str, Any]) -> None:
        voice = str(config.get("voice", "")).strip()
        lang = str(config.get("language", "")).strip().lower()
        if not lang and voice:
            lang = language_for_edge_voice(voice) or ""
        if lang and self.language_combo.findData(lang) >= 0:
            self._select_language(lang)
        if voice:
            idx = self.voice_combo.findData(voice)
            if idx >= 0:
                self.voice_combo.setCurrentIndex(idx)
            else:
                label = format_edge_voice_label(self.current_language(), voice)
                self.voice_combo.addItem(label, voice)
                self.voice_combo.setCurrentIndex(self.voice_combo.count() - 1)
        if "concurrency" in config:
            self.concurrency_spin.setValue(int(config["concurrency"]))
        if "rate" in config:
            self.rate_spin.setValue(self._parse_signed(config["rate"], "%"))
        if "pitch" in config:
            self.pitch_spin.setValue(self._parse_signed(config["pitch"], "Hz"))
        if "volume" in config:
            self.volume_spin.setValue(self._parse_signed(config["volume"], "%"))

    def validate(self) -> list[str]:
        errors: list[str] = []
        if self.current_language() not in EDGE_VOICES_BY_LANGUAGE:
            errors.append("Unsupported Edge TTS language selected.")
        if not self.current_voice():
            errors.append("Edge voice is required.")
        if not (1 <= self.concurrency_spin.value() <= 5):
            errors.append("Edge concurrency must be between 1 and 5.")
        return errors
