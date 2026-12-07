"""Confirmation dialog for destructive job cancellation with safe default focus."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from read_aloud.ui.dialogs.base import RoundedDialog


class CancelJobDialog(RoundedDialog):
    """Confirms job cancellation and intermediate chunk cleanup; defaults focus to Keep Job."""

    def __init__(self, job_title: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Cancel Synthesis Job")
        self.setMinimumWidth(560)

        root = QVBoxLayout(self.content_widget)
        root.setContentsMargins(20, 16, 20, 20)
        root.setSpacing(14)

        # Header row with danger badge + title
        header_row = QHBoxLayout()
        header_row.setContentsMargins(0, 0, 0, 0)
        header_row.setSpacing(12)

        badge = QLabel("!")
        badge.setObjectName("dangerBadge")
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setFixedSize(34, 34)

        self.heading_label = QLabel("Cancel synthesis job?")
        self.heading_label.setProperty("role", "paneHeading")
        self.heading_label.setWordWrap(True)

        header_row.addWidget(badge, 0, Qt.AlignmentFlag.AlignVCenter)
        header_row.addWidget(self.heading_label, 1)
        root.addLayout(header_row)

        # Target job info card
        card = QFrame()
        card.setObjectName("metricsCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(14, 12, 14, 12)
        card_layout.setSpacing(6)

        target_caption = QLabel("Target job:")
        target_caption.setProperty("role", "secondary")
        self.target_value = QLabel(job_title)
        self.target_value.setProperty("role", "monoPrimary")
        self.target_value.setWordWrap(True)

        card_layout.addWidget(target_caption)
        card_layout.addWidget(self.target_value)
        root.addWidget(card)

        self.body_label = QLabel(
            "Cancelling this job terminates active synthesis workers and permanently "
            "deletes its intermediate chunk files. Completed audiobooks in final/ "
            "are preserved and never deleted."
        )
        self.body_label.setProperty("role", "secondary")
        self.body_label.setWordWrap(True)
        root.addWidget(self.body_label)

        buttons = QHBoxLayout()
        buttons.setContentsMargins(0, 4, 0, 0)
        buttons.setSpacing(10)
        buttons.addStretch(1)

        self.keep_button = QPushButton("Keep Job")
        self.keep_button.setMinimumWidth(96)
        self.keep_button.setDefault(True)
        self.keep_button.setAutoDefault(True)

        self.cancel_job_button = QPushButton("Cancel Job")
        self.cancel_job_button.setProperty("variant", "danger")
        self.cancel_job_button.setMinimumWidth(116)
        self.cancel_job_button.setAutoDefault(False)

        buttons.addWidget(self.keep_button)
        buttons.addWidget(self.cancel_job_button)
        root.addLayout(buttons)

        self.keep_button.clicked.connect(self.reject)
        self.cancel_job_button.clicked.connect(self.accept)
        self.keep_button.setFocus()
        self.adjustSize()
