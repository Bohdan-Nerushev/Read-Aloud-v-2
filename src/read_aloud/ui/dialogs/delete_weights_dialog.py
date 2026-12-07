"""Confirmation dialog for deleting downloaded model weights with safe default focus."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QLayout,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class DeleteWeightsDialog(QDialog):
    """Warns before deleting downloaded model weights; defaults focus to Cancel."""

    def __init__(self, target_label: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Delete Model Weights")

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 16, 18, 16)
        root.setSpacing(12)
        root.setSizeConstraint(QLayout.SizeConstraint.SetFixedSize)

        heading = QLabel(f'Delete weights for "{target_label}"?')
        heading.setProperty("role", "paneHeading")
        heading.setWordWrap(True)
        heading.setMaximumWidth(380)
        root.addWidget(heading)

        body = QLabel(
            "This permanently removes the downloaded model weight files from local storage. "
            "You will need to download them again before synthesizing with this model."
        )
        body.setProperty("role", "secondary")
        body.setWordWrap(True)
        body.setMaximumWidth(380)
        root.addWidget(body)

        buttons = QHBoxLayout()
        buttons.setSpacing(8)
        buttons.addStretch(1)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setDefault(True)
        self.cancel_button.setAutoDefault(True)

        self.delete_button = QPushButton("Delete Weights")
        self.delete_button.setProperty("variant", "danger")
        self.delete_button.setAutoDefault(False)

        buttons.addWidget(self.cancel_button)
        buttons.addWidget(self.delete_button)
        root.addLayout(buttons)

        self.cancel_button.clicked.connect(self.reject)
        self.delete_button.clicked.connect(self.accept)
        self.cancel_button.setFocus()
