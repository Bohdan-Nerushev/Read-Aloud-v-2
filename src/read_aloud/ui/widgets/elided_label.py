"""Single-line label that elides long paths/filenames without stretching layouts."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QFontMetrics, QResizeEvent
from PySide6.QtWidgets import QLabel, QSizePolicy, QWidget


class ElidedLabel(QLabel):
    """QLabel with QSizePolicy.Ignored horizontally and QFontMetrics elision."""

    def __init__(
        self,
        text: str = "",
        parent: QWidget | None = None,
        *,
        elide_mode: Qt.TextElideMode = Qt.TextElideMode.ElideMiddle,
    ) -> None:
        super().__init__(parent)
        self._full_text = text
        self._elide_mode = elide_mode
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.setWordWrap(False)
        self._update_elided_text()

    def full_text(self) -> str:
        """Return the un-elided source text."""
        return self._full_text

    def setText(self, text: str) -> None:  # noqa: N802 (Qt override)
        self._full_text = text
        self._update_elided_text()

    def resizeEvent(self, event: QResizeEvent) -> None:  # noqa: N802 (Qt override)
        super().resizeEvent(event)
        self._update_elided_text()

    def _update_elided_text(self) -> None:
        avail_width = max(1, self.contentsRect().width())
        metrics = QFontMetrics(self.font())
        elided = metrics.elidedText(self._full_text, self._elide_mode, avail_width)
        super().setText(elided)
        self.setToolTip(self._full_text if elided != self._full_text else "")
