"""Clickable status pill displaying local TTS model active/inactive state."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QPushButton, QWidget

from read_aloud.domain.models import RuntimeMetrics


class ModelStatusPill(QPushButton):
    """Header indicator for local model memory state; click opens metrics dialog."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("modelStatusPill")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._metrics = RuntimeMetrics()
        self.update_metrics(self._metrics)

    @property
    def is_active(self) -> bool:
        return self._metrics.status == "active"

    @property
    def metrics(self) -> RuntimeMetrics:
        return self._metrics

    def update_metrics(self, metrics: RuntimeMetrics) -> None:
        """Update label text and semantic active/not_active QSS state."""
        self._metrics = metrics
        active = metrics.status == "active"
        if active:
            engine = metrics.engine_id or "local"
            self.setText(f"Local Model: Active ({engine})")
        else:
            self.setText("Local Model: Not active")
        self.setProperty("active", "true" if active else "false")
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()
