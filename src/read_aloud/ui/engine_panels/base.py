"""Base class for pluggable TTS engine settings panels."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFormLayout, QLabel, QWidget


class EngineSettingsPanel(QWidget):
    """Base widget contract for an engine-specific settings panel."""

    PANEL_LABEL_MIN_WIDTH: int = 120

    engine_id: str = ""
    display_name: str = ""
    config_changed = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

    def _create_form_layout(self) -> QFormLayout:
        form = QFormLayout()
        form.setContentsMargins(0, 0, 0, 0)
        form.setHorizontalSpacing(10)
        form.setVerticalSpacing(8)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        return form

    def _add_form_row(self, form: QFormLayout, label_text: str, field: QWidget) -> None:
        label = QLabel(label_text)
        label.setMinimumWidth(self.PANEL_LABEL_MIN_WIDTH)
        form.addRow(label, field)

    def get_config(self) -> dict[str, Any]:
        """Return the current validated engine configuration dictionary."""
        raise NotImplementedError

    def set_config(self, config: dict[str, Any]) -> None:
        """Populate panel controls from a saved configuration dictionary."""
        raise NotImplementedError

    def validate(self) -> list[str]:
        """Return validation error messages (empty list if valid)."""
        return []
