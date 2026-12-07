"""Frameless translucent dialog shell providing genuinely rounded window corners."""

from __future__ import annotations

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from read_aloud.ui.styles import load_dark_workstation_qss


class RoundedDialog(QDialog):
    """Base QDialog with rounded surface corners, title bar, drag support, and close button."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowFlags(
            self.windowFlags()
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Dialog
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        if parent is None:
            self.setStyleSheet(load_dark_workstation_qss())
        self._drag_offset: QPoint | None = None

        outer = QVBoxLayout(self)
        outer.setContentsMargins(6, 6, 6, 6)
        outer.setSpacing(0)

        self._surface = QFrame(self)
        self._surface.setObjectName("dialogSurface")
        outer.addWidget(self._surface)

        surface_layout = QVBoxLayout(self._surface)
        surface_layout.setContentsMargins(0, 0, 0, 0)
        surface_layout.setSpacing(0)

        self._header_bar = QFrame(self._surface)
        self._header_bar.setObjectName("dialogHeaderBar")
        header_layout = QHBoxLayout(self._header_bar)
        header_layout.setContentsMargins(18, 12, 14, 10)
        header_layout.setSpacing(10)

        self._title_label = QLabel("", self._header_bar)
        self._title_label.setObjectName("dialogTitleLabel")
        header_layout.addWidget(self._title_label, 1)

        self._window_close_btn = QPushButton("✕", self._header_bar)
        self._window_close_btn.setObjectName("dialogCloseBtn")
        self._window_close_btn.setToolTip("Close")
        self._window_close_btn.setAutoDefault(False)
        self._window_close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._window_close_btn.clicked.connect(self.reject)
        header_layout.addWidget(self._window_close_btn, 0, Qt.AlignmentFlag.AlignRight)

        surface_layout.addWidget(self._header_bar)

        self._content_container = QWidget(self._surface)
        self._content_container.setObjectName("dialogContent")
        surface_layout.addWidget(self._content_container, 1)

    @property
    def content_widget(self) -> QWidget:
        """Return the inner widget where subclasses should attach their root layout."""
        return self._content_container

    def setWindowTitle(self, title: str) -> None:  # noqa: N802 (Qt override)
        super().setWindowTitle(title)
        self._title_label.setText(title)

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802 (Qt override)
        if event.button() == Qt.MouseButton.LeftButton:
            pos_in_header = self._header_bar.mapFrom(self, event.position().toPoint())
            if self._header_bar.rect().contains(pos_in_header):
                self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802 (Qt override)
        if self._drag_offset is not None and (event.buttons() & Qt.MouseButton.LeftButton):
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802 (Qt override)
        self._drag_offset = None
        super().mouseReleaseEvent(event)
