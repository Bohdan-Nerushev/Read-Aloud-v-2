"""Live application logs viewer dialog with selectable/copyable text and auto-refresh."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QCloseEvent, QFontDatabase
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from read_aloud.ui.dialogs.base import RoundedDialog
from read_aloud.ui.widgets.elided_label import ElidedLabel

EMPTY_LOG_PLACEHOLDER = "No log entries yet."
_MAX_LOG_READ_BYTES = 256 * 1024


class LogsDialog(RoundedDialog):
    """Single-instance dialog displaying live application log contents."""

    def __init__(
        self,
        log_file: Path,
        *,
        refresh_interval_ms: int = 1500,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._log_file = Path(log_file)
        self._last_text: str | None = None

        self.setWindowTitle("Application Logs")
        self.setMinimumSize(760, 520)
        self.resize(860, 580)

        root = QVBoxLayout(self.content_widget)
        root.setContentsMargins(18, 14, 18, 18)
        root.setSpacing(10)

        heading = QLabel("Application logs")
        heading.setProperty("role", "paneHeading")
        root.addWidget(heading)

        self.path_label = ElidedLabel(str(self._log_file))
        self.path_label.setProperty("role", "mono")
        root.addWidget(self.path_label)

        self.viewer = QPlainTextEdit()
        self.viewer.setObjectName("logsViewer")
        self.viewer.setReadOnly(True)
        self.viewer.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.viewer.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
            | Qt.TextInteractionFlag.TextSelectableByKeyboard
        )
        fixed_font = QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont)
        fixed_font.setPixelSize(17)
        self.viewer.setFont(fixed_font)
        root.addWidget(self.viewer, 1)

        buttons = QHBoxLayout()
        buttons.setSpacing(8)

        self.copy_all_button = QPushButton("Copy All")
        self.refresh_button = QPushButton("Refresh")
        self.close_button = QPushButton("Close")
        self.close_button.setDefault(True)

        buttons.addWidget(self.copy_all_button)
        buttons.addWidget(self.refresh_button)
        buttons.addStretch(1)
        buttons.addWidget(self.close_button)
        root.addLayout(buttons)

        self.copy_all_button.clicked.connect(self.copy_all)
        self.refresh_button.clicked.connect(self.refresh)
        self.close_button.clicked.connect(self.accept)

        self._refresh_timer = QTimer(self)
        self._refresh_timer.setInterval(max(500, int(refresh_interval_ms)))
        self._refresh_timer.timeout.connect(self.refresh)
        self.finished.connect(self._refresh_timer.stop)

        self.refresh()

    @property
    def log_file(self) -> Path:
        return self._log_file

    def showEvent(self, event: object) -> None:
        super().showEvent(event)  # type: ignore[arg-type]
        self.refresh()
        self._refresh_timer.start()

    def closeEvent(self, event: QCloseEvent) -> None:
        self._refresh_timer.stop()
        super().closeEvent(event)

    def refresh(self) -> None:
        """Reload log file contents without disrupting active selection if unchanged."""
        text = self._read_log_text()
        if text == self._last_text:
            return
        scrollbar = self.viewer.verticalScrollBar()
        was_at_bottom = self._last_text is None or scrollbar.value() >= scrollbar.maximum() - 4
        self._last_text = text
        self.viewer.setPlainText(text)
        if was_at_bottom:
            scrollbar.setValue(scrollbar.maximum())

    def copy_all(self) -> None:
        """Copy the entire displayed log text to the system clipboard."""
        clipboard = QApplication.clipboard()
        if clipboard is not None:
            clipboard.setText(self.viewer.toPlainText())

    def _read_log_text(self) -> str:
        if not self._log_file.is_file():
            return EMPTY_LOG_PLACEHOLDER
        try:
            file_size = self._log_file.stat().st_size
            with self._log_file.open("rb") as handle:
                truncated = file_size > _MAX_LOG_READ_BYTES
                if truncated:
                    handle.seek(-_MAX_LOG_READ_BYTES, 2)
                raw = handle.read(_MAX_LOG_READ_BYTES)
            content = raw.decode("utf-8", errors="replace")
            if truncated:
                first_nl = content.find("\n")
                if first_nl != -1:
                    content = content[first_nl + 1 :]
        except OSError as exc:
            return f"Unable to read log file: {exc}"
        return content if content.strip() else EMPTY_LOG_PLACEHOLDER
