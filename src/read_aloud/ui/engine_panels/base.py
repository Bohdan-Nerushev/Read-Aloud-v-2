"""Base class for pluggable TTS engine settings panels."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from PySide6.QtCore import QEvent, QObject, Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QAbstractScrollArea,
    QAbstractSpinBox,
    QApplication,
    QComboBox,
    QFormLayout,
    QLabel,
    QWidget,
)


DEFAULT_COMBO_MAX_VISIBLE_ITEMS: int = 10


class _NoWheelChangeFilter(QObject):
    """Block mouse-wheel value changes on closed combos and spin boxes, forwarding scroll to parent."""

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:  # noqa: N802 (Qt override)
        if event.type() == QEvent.Type.Wheel and isinstance(watched, QWidget):
            parent = watched.parentWidget()
            while parent is not None:
                if isinstance(parent, QAbstractScrollArea):
                    QApplication.sendEvent(parent.viewport(), event)
                    break
                parent = parent.parentWidget()
            event.ignore()
            return True
        return False


_SHARED_NO_WHEEL_FILTER: _NoWheelChangeFilter | None = None


def _get_no_wheel_filter() -> _NoWheelChangeFilter:
    global _SHARED_NO_WHEEL_FILTER
    if _SHARED_NO_WHEEL_FILTER is None:
        _SHARED_NO_WHEEL_FILTER = _NoWheelChangeFilter()
    return _SHARED_NO_WHEEL_FILTER


def disable_wheel_change(widget: QWidget) -> None:
    """Prevent mouse-wheel scrolling from changing a setting widget's value."""
    if widget.property("_no_wheel_filter_installed"):
        return
    widget.setProperty("_no_wheel_filter_installed", True)
    widget.installEventFilter(_get_no_wheel_filter())


def disable_wheel_for_settings(root: QWidget) -> None:
    """Disable wheel-based value changes on all combo boxes and spin boxes under root."""
    for ctrl_type in (QComboBox, QAbstractSpinBox):
        for ctrl in root.findChildren(ctrl_type):
            disable_wheel_change(ctrl)


@dataclass(frozen=True, slots=True)
class EngineRequirementsInfo:
    """Verified hardware and runtime requirements metadata for an engine panel."""

    title: str
    tooltip: str
    rows: tuple[tuple[str, str], ...]
    note: str = ""


def configure_combo_box(
    combo: QComboBox,
    *,
    min_contents_length: int = 14,
    max_visible_items: int = DEFAULT_COMBO_MAX_VISIBLE_ITEMS,
) -> QComboBox:
    """Apply consistent sizing, max popup length, and scrollbar scrolling to a QComboBox."""
    combo.setSizeAdjustPolicy(
        QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
    )
    combo.setMinimumContentsLength(min_contents_length)
    combo.setMaxVisibleItems(max_visible_items)
    view = combo.view()
    view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    view.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
    disable_wheel_change(combo)
    return combo


class EngineSettingsPanel(QWidget):
    """Base widget contract for an engine-specific settings panel."""

    PANEL_LABEL_MIN_WIDTH: int = 120

    engine_id: str = ""
    display_name: str = ""
    is_local: bool = False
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

    def system_requirements_info(self) -> EngineRequirementsInfo | None:
        """Return engine system requirements metadata if applicable (local models)."""
        return None
