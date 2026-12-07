"""Modal info dialog displaying verified system requirements for a local TTS engine."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class EngineRequirementsDialog(QDialog):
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
        self.setWindowTitle(title)
        self.setMinimumWidth(480)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 16, 18, 16)
        root.setSpacing(12)

        heading = QLabel(title)
        heading.setProperty("role", "paneHeading")
        root.addWidget(heading)

        card = QFrame()
        card.setObjectName("metricsCard")
        form = QFormLayout(card)
        form.setContentsMargins(14, 12, 14, 12)
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(8)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

        self.row_labels: dict[str, QLabel] = {}
        for key, value in rows:
            val_label = QLabel(value)
            val_label.setWordWrap(True)
            val_label.setProperty("role", "monoPrimary")
            form.addRow(f"{key}:", val_label)
            self.row_labels[key] = val_label
        root.addWidget(card)

        self.note_label = QLabel(note)
        self.note_label.setProperty("role", "secondary")
        self.note_label.setWordWrap(True)
        if note:
            root.addWidget(self.note_label)
        else:
            self.note_label.hide()

        actions = QHBoxLayout()
        actions.addStretch(1)
        self.close_button = QPushButton("Close")
        self.close_button.setDefault(True)
        actions.addWidget(self.close_button)
        root.addLayout(actions)

        self.close_button.clicked.connect(self.accept)
