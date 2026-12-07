"""Modal/non-modal info dialog displaying verified system requirements for a local TTS engine."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from read_aloud.ui.dialogs.base import RoundedDialog


class EngineRequirementsDialog(RoundedDialog):
    """Displays structured hardware and runtime requirements for a selected local TTS engine."""

    def __init__(
        self,
        title: str,
        rows: tuple[tuple[str, str], ...],
        *,
        note: str = "",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setMinimumWidth(620)

        root = QVBoxLayout(self.content_widget)
        root.setContentsMargins(18, 14, 18, 18)
        root.setSpacing(12)

        self.heading_label = QLabel()
        self.heading_label.setProperty("role", "paneHeading")
        root.addWidget(self.heading_label)

        card = QFrame()
        card.setObjectName("metricsCard")
        self._form = QFormLayout(card)
        self._form.setContentsMargins(14, 12, 14, 12)
        self._form.setHorizontalSpacing(16)
        self._form.setVerticalSpacing(8)
        self._form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        root.addWidget(card)

        self.note_label = QLabel()
        self.note_label.setProperty("role", "secondary")
        self.note_label.setWordWrap(True)
        root.addWidget(self.note_label)

        actions = QHBoxLayout()
        actions.addStretch(1)
        self.close_button = QPushButton("Close")
        self.close_button.setDefault(True)
        actions.addWidget(self.close_button)
        root.addLayout(actions)

        self.close_button.clicked.connect(self.accept)

        self.row_labels: dict[str, QLabel] = {}
        self.set_requirements(title, rows, note=note)

    def set_requirements(
        self,
        title: str,
        rows: tuple[tuple[str, str], ...],
        *,
        note: str = "",
    ) -> None:
        """Replace displayed requirements in-place so a single dialog instance can be reused."""
        self.setWindowTitle(title)
        self.heading_label.setText(title)

        while self._form.rowCount() > 0:
            self._form.removeRow(0)
        self.row_labels.clear()

        for key, value in rows:
            val_label = QLabel(value)
            val_label.setWordWrap(True)
            val_label.setProperty("role", "monoPrimary")
            self._form.addRow(f"{key}:", val_label)
            self.row_labels[key] = val_label

        self.note_label.setText(note)
        self.note_label.setVisible(bool(note))
        self.adjustSize()
