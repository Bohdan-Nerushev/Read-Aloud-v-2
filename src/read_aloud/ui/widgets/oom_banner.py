"""Inline CUDA OOM alert banner with 1-click recovery actions."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class OomBanner(QFrame):
    """Inline danger banner shown on GPU OOM with CPU retry and engine switch actions."""

    retry_cpu_requested = Signal(str)
    switch_engine_requested = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("oomBanner")
        self._job_id: str = ""

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 8, 10, 8)
        root.setSpacing(6)

        self.message_label = QLabel(
            "GPU out of memory. Worker terminated and VRAM freed (0 MiB)."
        )
        self.message_label.setWordWrap(True)
        self.message_label.setProperty("role", "error")
        root.addWidget(self.message_label)

        actions = QHBoxLayout()
        actions.setSpacing(8)
        self.retry_cpu_button = QPushButton("Retry on Chatterbox CPU")
        self.retry_cpu_button.setProperty("variant", "compact")
        self.switch_engine_button = QPushButton("Switch Engine")
        self.switch_engine_button.setProperty("variant", "compact")
        self.dismiss_button = QPushButton("Dismiss")
        self.dismiss_button.setProperty("variant", "compact")

        actions.addWidget(self.retry_cpu_button)
        actions.addWidget(self.switch_engine_button)
        actions.addStretch(1)
        actions.addWidget(self.dismiss_button)
        root.addLayout(actions)

        self.retry_cpu_button.clicked.connect(self._on_retry_cpu)
        self.switch_engine_button.clicked.connect(self._on_switch_engine)
        self.dismiss_button.clicked.connect(self.hide)
        self.hide()

    @property
    def job_id(self) -> str:
        return self._job_id

    def show_oom(self, job_id: str, message: str = "") -> None:
        """Display the OOM alert for a specific job."""
        self._job_id = job_id
        detail = message.strip() or (
            "CUDA out of memory. GPU worker was terminated and VRAM freed."
        )
        self.message_label.setText(detail)
        self.show()

    def _on_retry_cpu(self) -> None:
        self.retry_cpu_requested.emit(self._job_id)
        self.hide()

    def _on_switch_engine(self) -> None:
        self.switch_engine_requested.emit(self._job_id)
        self.hide()
