"""Confirmation dialog for destructive job cancellation with safe default focus."""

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


class CancelJobDialog(QDialog):
    """Confirms job cancellation and workspace cleanup; defaults focus to Keep Job."""

    def __init__(self, job_title: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Cancel Synthesis Job")

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 16, 18, 16)
        root.setSpacing(12)
        root.setSizeConstraint(QLayout.SizeConstraint.SetFixedSize)

        heading = QLabel(f"Cancel \"{job_title}\"?")
        heading.setProperty("role", "paneHeading")
        heading.setWordWrap(True)
        heading.setMaximumWidth(380)
        root.addWidget(heading)

        body = QLabel(
            "Cancelling this job terminates active synthesis workers and permanently "
            "deletes its temporary chunk workspace. Completed audiobooks in final/ "
            "are never deleted."
        )
        body.setProperty("role", "secondary")
        body.setWordWrap(True)
        body.setMaximumWidth(380)
        root.addWidget(body)

        buttons = QHBoxLayout()
        buttons.setSpacing(8)
        buttons.addStretch(1)

        self.keep_button = QPushButton("Keep Job")
        self.keep_button.setDefault(True)
        self.keep_button.setAutoDefault(True)

        self.cancel_job_button = QPushButton("Cancel Job")
        self.cancel_job_button.setProperty("variant", "danger")
        self.cancel_job_button.setAutoDefault(False)

        buttons.addWidget(self.keep_button)
        buttons.addWidget(self.cancel_job_button)
        root.addLayout(buttons)

        self.keep_button.clicked.connect(self.reject)
        self.cancel_job_button.clicked.connect(self.accept)
        self.keep_button.setFocus()
