"""Edge TTS settings panel (online cloud synthesis, concurrency 1..5 default 3)."""

from __future__ import annotations

from typing import Any

from PySide6.QtWidgets import QComboBox, QLabel, QSpinBox, QVBoxLayout, QWidget

from read_aloud.ui.engine_panels.base import EngineSettingsPanel

DEFAULT_EDGE_VOICES: tuple[str, ...] = (
    "uk-UA-OstapNeural",
    "uk-UA-PolinaNeural",
    "en-US-AriaNeural",
    "en-US-GuyNeural",
    "de-DE-ConradNeural",
    "de-DE-KatjaNeural",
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

        self.voice_combo = QComboBox()
        self.voice_combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.voice_combo.setMinimumContentsLength(18)
        self.voice_combo.addItems(DEFAULT_EDGE_VOICES)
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

        self.voice_combo.currentTextChanged.connect(lambda _: self.config_changed.emit())
        self.concurrency_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.rate_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.pitch_spin.valueChanged.connect(lambda _: self.config_changed.emit())
        self.volume_spin.valueChanged.connect(lambda _: self.config_changed.emit())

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
            "voice": self.voice_combo.currentText(),
            "concurrency": self.concurrency_spin.value(),
            "rate": self._fmt_signed(self.rate_spin.value(), "%"),
            "pitch": self._fmt_signed(self.pitch_spin.value(), "Hz"),
            "volume": self._fmt_signed(self.volume_spin.value(), "%"),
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
        if not self.voice_combo.currentText().strip():
            errors.append("Edge voice is required.")
        if not (1 <= self.concurrency_spin.value() <= 5):
            errors.append("Edge concurrency must be between 1 and 5.")
        return errors
