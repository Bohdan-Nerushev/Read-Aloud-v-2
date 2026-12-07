"""Queue job card widget showing bound engine badge, progress, and per-job actions."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QProgressBar, QPushButton, QVBoxLayout, QWidget

from read_aloud.domain.models import Job, JobStatus
from read_aloud.ui.widgets.elided_label import ElidedLabel

_STATUS_LABELS: dict[JobStatus, str] = {
    JobStatus.QUEUED: "Queued",
    JobStatus.RUNNING: "Running",
    JobStatus.PAUSED: "Paused",
    JobStatus.POST_PROCESSING: "Post-processing",
    JobStatus.CANCELLING: "Cancelling",
    JobStatus.COMPLETED: "Completed",
    JobStatus.CANCELLED: "Cancelled",
    JobStatus.FAILED: "Failed",
}


class JobCardWidget(QFrame):
    """Single queue row displaying immutable job snapshot, progress, and controls."""

    pause_resume_requested = Signal(str)
    cancel_requested = Signal(str)
    move_up_requested = Signal(str)
    move_down_requested = Signal(str)
    retry_requested = Signal(str)
    remove_requested = Signal(str)

    def __init__(self, job: Job, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("jobCard")
        self._job = job

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 6, 10, 6)
        root.setSpacing(4)

        # Row 1: Output title + engine badge + status badge
        top_row = QHBoxLayout()
        top_row.setSpacing(6)
        self.title_label = ElidedLabel(job.output_name or job.source_name)
        self.engine_badge = QLabel(job.engine_snapshot.display_name)
        self.engine_badge.setObjectName("engineBadge")
        self.status_badge = QLabel(_STATUS_LABELS.get(job.status, str(job.status)))
        self.status_badge.setObjectName("statusBadge")

        top_row.addWidget(self.title_label, 1)
        top_row.addWidget(self.engine_badge)
        top_row.addWidget(self.status_badge)
        root.addLayout(top_row)

        # Row 2: Progress bar + monospace chunk counter
        progress_row = QHBoxLayout()
        progress_row.setSpacing(8)
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(False)
        self.chunk_counter = QLabel("0/0")
        self.chunk_counter.setProperty("role", "mono")
        progress_row.addWidget(self.progress_bar, 1)
        progress_row.addWidget(self.chunk_counter)
        root.addLayout(progress_row)

        # Row 3: Per-job controls
        actions_row = QHBoxLayout()
        actions_row.setSpacing(6)

        self.error_label = ElidedLabel("")
        self.error_label.setProperty("role", "error")
        self.error_label.hide()

        self.pause_resume_btn = QPushButton("Pause")
        self.pause_resume_btn.setProperty("variant", "compact")
        self.move_up_btn = QPushButton("Up")
        self.move_up_btn.setProperty("variant", "compact")
        self.move_down_btn = QPushButton("Down")
        self.move_down_btn.setProperty("variant", "compact")
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setProperty("variant", "danger")
        self.cancel_btn.setProperty("compact", "true")

        self.retry_btn = QPushButton("Retry")
        self.retry_btn.setProperty("variant", "compact")
        self.remove_btn = QPushButton("Remove")
        self.remove_btn.setProperty("variant", "danger")

        actions_row.addWidget(self.error_label, 1)
        actions_row.addWidget(self.pause_resume_btn)
        actions_row.addWidget(self.move_up_btn)
        actions_row.addWidget(self.move_down_btn)
        actions_row.addWidget(self.cancel_btn)
        actions_row.addWidget(self.retry_btn)
        actions_row.addWidget(self.remove_btn)
        root.addLayout(actions_row)

        self.pause_resume_btn.clicked.connect(
            lambda: self.pause_resume_requested.emit(self._job.id)
        )
        self.cancel_btn.clicked.connect(lambda: self.cancel_requested.emit(self._job.id))
        self.move_up_btn.clicked.connect(lambda: self.move_up_requested.emit(self._job.id))
        self.move_down_btn.clicked.connect(lambda: self.move_down_requested.emit(self._job.id))
        self.retry_btn.clicked.connect(lambda: self.retry_requested.emit(self._job.id))
        self.remove_btn.clicked.connect(lambda: self.remove_requested.emit(self._job.id))

        self.update_job(job)

    @property
    def job_id(self) -> str:
        return self._job.id

    def update_job(self, job: Job) -> None:
        """Refresh card state, progress bar, border accent, and visible buttons."""
        self._job = job
        self.title_label.setText(job.output_name or job.source_name)
        self.engine_badge.setText(job.engine_snapshot.display_name)
        self.status_badge.setText(_STATUS_LABELS.get(job.status, str(job.status)))
        self.status_badge.setProperty("status", job.status.value)

        total = max(0, job.total_chunks)
        done = max(0, min(job.completed_chunks, total)) if total else 0
        self.progress_bar.setRange(0, max(1, total))
        self.progress_bar.setValue(done)
        self.chunk_counter.setText(f"{done}/{total}")

        is_running = job.status == JobStatus.RUNNING
        is_failed = job.status == JobStatus.FAILED
        is_paused = job.status == JobStatus.PAUSED
        is_terminal = job.status in {JobStatus.COMPLETED, JobStatus.CANCELLED, JobStatus.FAILED}

        self.setProperty("running", "true" if is_running else "false")
        self.setProperty("failed", "true" if is_failed else "false")

        if job.status == JobStatus.COMPLETED:
            self.progress_bar.setProperty("barVariant", "completed")
        elif is_paused:
            self.progress_bar.setProperty("barVariant", "paused")
        elif is_failed:
            self.progress_bar.setProperty("barVariant", "danger")
        else:
            self.progress_bar.setProperty("barVariant", "active")

        self.pause_resume_btn.setText("Resume" if is_paused else "Pause")
        self.pause_resume_btn.setVisible(not is_terminal)
        self.move_up_btn.setVisible(not is_terminal)
        self.move_down_btn.setVisible(not is_terminal)
        self.cancel_btn.setVisible(not is_terminal)
        self.retry_btn.setVisible(is_failed)
        self.remove_btn.setVisible(is_terminal)

        if is_failed and job.error_message:
            self.error_label.setText(job.error_message)
            self.error_label.show()
        else:
            self.error_label.setText("")
            self.error_label.hide()

        for widget in (self, self.status_badge, self.progress_bar):
            widget.style().unpolish(widget)
            widget.style().polish(widget)
