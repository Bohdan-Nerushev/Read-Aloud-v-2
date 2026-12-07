"""Confirmation dialog for deleting downloaded model weights with safe default focus."""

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


class DeleteWeightsDialog(RoundedDialog):
    """Warns before deleting downloaded model weights; defaults focus to Cancel."""

    def __init__(self, target_label: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Delete Model Weights")
        self.setMinimumWidth(560)

        root = QVBoxLayout(self.content_widget)
        root.setContentsMargins(20, 16, 20, 20)
        root.setSpacing(14)

        # Header row with warning badge + title
        header_row = QHBoxLayout()
        header_row.setContentsMargins(0, 0, 0, 0)
        header_row.setSpacing(12)

        badge = QLabel("!")
        badge.setObjectName("dangerBadge")
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setFixedSize(34, 34)

        self.heading_label = QLabel("Delete downloaded model weights?")
        self.heading_label.setProperty("role", "paneHeading")
        self.heading_label.setWordWrap(True)

        header_row.addWidget(badge, 0, Qt.AlignmentFlag.AlignVCenter)
        header_row.addWidget(self.heading_label, 1)
        root.addLayout(header_row)

        # Target info card
        card = QFrame()
        card.setObjectName("metricsCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(14, 12, 14, 12)
        card_layout.setSpacing(6)

        target_caption = QLabel("Target model:")
        target_caption.setProperty("role", "secondary")
        self.target_value = QLabel(target_label)
        self.target_value.setProperty("role", "monoPrimary")
        self.target_value.setWordWrap(True)

        card_layout.addWidget(target_caption)
        card_layout.addWidget(self.target_value)
        root.addWidget(card)

        self.body_label = QLabel(
            "This permanently removes the downloaded weight files from local storage. "
            "You will need to download them again before synthesizing with this model."
        )
        self.body_label.setProperty("role", "secondary")
        self.body_label.setWordWrap(True)
        root.addWidget(self.body_label)

        buttons = QHBoxLayout()
        buttons.setContentsMargins(0, 4, 0, 0)
        buttons.setSpacing(10)
        buttons.addStretch(1)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setMinimumWidth(96)
        self.cancel_button.setDefault(True)
        self.cancel_button.setAutoDefault(True)

        self.delete_button = QPushButton("Delete Weights")
        self.delete_button.setProperty("variant", "danger")
        self.delete_button.setMinimumWidth(132)
        self.delete_button.setAutoDefault(False)

        buttons.addWidget(self.cancel_button)
        buttons.addWidget(self.delete_button)
        root.addLayout(buttons)

        self.cancel_button.clicked.connect(self.reject)
        self.delete_button.clicked.connect(self.accept)
        self.cancel_button.setFocus()
        self.adjustSize()
