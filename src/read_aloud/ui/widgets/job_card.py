"""Queue job card widget showing bound engine badge, progress, and per-job actions."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap, QPolygonF
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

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


def _build_media_icon(kind: str, color_hex: str) -> QIcon:
    """Render a crisp font-independent pause (two bars) or play (triangle) icon."""
    pixmap = QPixmap(14, 14)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(color_hex))
    if kind == "pause":
        painter.drawRoundedRect(QRectF(2.5, 2.0, 3.2, 10.0), 0.9, 0.9)
        painter.drawRoundedRect(QRectF(8.3, 2.0, 3.2, 10.0), 0.9, 0.9)
    else:
        triangle = QPolygonF(
            [
                QPointF(3.5, 1.8),
                QPointF(12.2, 7.0),
                QPointF(3.5, 12.2),
            ]
        )
        painter.drawPolygon(triangle)
    painter.end()
    return QIcon(pixmap)


class JobCardWidget(QFrame):
    """Single queue row displaying immutable job snapshot, progress, and controls."""

    pause_resume_requested = Signal(str)
    cancel_requested = Signal(str)
    retry_requested = Signal(str)

    def __init__(self, job: Job, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("jobCard")
        self._job = job
        self._pause_pending = False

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

        # Row 2: Progress bar + monospace chunk counter + ETA label
        progress_row = QHBoxLayout()
        progress_row.setSpacing(8)
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(False)
        self.chunk_counter = QLabel("0/0")
        self.chunk_counter.setProperty("role", "mono")
        self.eta_label = QLabel("")
        self.eta_label.setProperty("role", "mono")
        self.eta_label.hide()
        progress_row.addWidget(self.progress_bar, 1)
        progress_row.addWidget(self.chunk_counter)
        progress_row.addWidget(self.eta_label)
        root.addLayout(progress_row)

        # Row 3: Per-job controls (right-aligned compact media + cancel buttons)
        actions_row = QHBoxLayout()
        actions_row.setSpacing(6)

        self.error_label = ElidedLabel("")
        self.error_label.setProperty("role", "error")
        self.error_label.hide()

        self._actions_spacer = QWidget()
        self._actions_spacer.setObjectName("actionsSpacer")
        self._actions_spacer.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        self._pause_icon = _build_media_icon("pause", "#FBBF24")
        self._play_icon = _build_media_icon("play", "#4ADE80")

        self.pause_resume_btn = QPushButton("")
        self.pause_resume_btn.setObjectName("cardPauseResumeBtn")
        self.pause_resume_btn.setFixedSize(36, 30)
        self.pause_resume_btn.setIconSize(QSize(16, 16))
        self.pause_resume_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        self.retry_btn = QPushButton("Retry")
        self.retry_btn.setProperty("variant", "compact")

        self.cancel_btn = QPushButton("✕")
        self.cancel_btn.setObjectName("cardCancelBtn")
        self.cancel_btn.setProperty("variant", "danger")
        self.cancel_btn.setFixedSize(34, 30)
        self.cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.cancel_btn.setToolTip("Cancel and delete intermediate files")

        actions_row.addWidget(self.error_label, 1)
        actions_row.addWidget(self._actions_spacer, 1)
        actions_row.addWidget(self.pause_resume_btn, 0)
        actions_row.addWidget(self.retry_btn, 0)
        actions_row.addWidget(self.cancel_btn, 0)
        root.addLayout(actions_row)

        self.pause_resume_btn.clicked.connect(
            lambda: self.pause_resume_requested.emit(self._job.id)
        )
        self.cancel_btn.clicked.connect(lambda: self.cancel_requested.emit(self._job.id))
        self.retry_btn.clicked.connect(lambda: self.retry_requested.emit(self._job.id))

        self.update_job(job)

    @property
    def job_id(self) -> str:
        return self._job.id

    def set_eta_text(self, text: str) -> None:
        """Display or hide the per-job estimated time remaining label."""
        cleaned = text.strip()
        self.eta_label.setText(cleaned)
        self.eta_label.setVisible(bool(cleaned))

    def set_pause_pending(self, pending: bool) -> None:
        """Show immediate pausing feedback while an active worker finishes its current chunk."""
        next_pending = bool(pending) and self._job.status == JobStatus.RUNNING
        if next_pending == self._pause_pending:
            return
        self._pause_pending = next_pending
        self._apply_pause_state()

    def _apply_pause_state(self) -> None:
        is_paused = self._job.status == JobStatus.PAUSED
        is_terminal = self._job.status in {JobStatus.COMPLETED, JobStatus.CANCELLED, JobStatus.FAILED}
        prev_action = self.pause_resume_btn.property("cardAction")
        prev_status_prop = self.status_badge.property("status")

        if is_paused:
            self.status_badge.setText(_STATUS_LABELS.get(self._job.status, str(self._job.status)))
            self.status_badge.setProperty("status", self._job.status.value)
            self.pause_resume_btn.setIcon(self._play_icon)
            self.pause_resume_btn.setProperty("cardAction", "resume")
            self.pause_resume_btn.setToolTip("Resume job")
            self.pause_resume_btn.setAccessibleName("Resume")
            self.pause_resume_btn.setEnabled(True)
        elif self._pause_pending and self._job.status == JobStatus.RUNNING:
            self.status_badge.setText("Pausing...")
            self.status_badge.setProperty("status", JobStatus.PAUSED.value)
            self.pause_resume_btn.setIcon(self._pause_icon)
            self.pause_resume_btn.setProperty("cardAction", "pause")
            self.pause_resume_btn.setToolTip("Pausing after current chunk...")
            self.pause_resume_btn.setAccessibleName("Pausing")
            self.pause_resume_btn.setEnabled(False)
        else:
            self.status_badge.setText(_STATUS_LABELS.get(self._job.status, str(self._job.status)))
            self.status_badge.setProperty("status", self._job.status.value)
            self.pause_resume_btn.setIcon(self._pause_icon)
            self.pause_resume_btn.setProperty("cardAction", "pause")
            self.pause_resume_btn.setToolTip("Pause job")
            self.pause_resume_btn.setAccessibleName("Pause")
            self.pause_resume_btn.setEnabled(True)

        self.pause_resume_btn.setVisible(not is_terminal)
        if self.status_badge.property("status") != prev_status_prop:
            self.status_badge.style().unpolish(self.status_badge)
            self.status_badge.style().polish(self.status_badge)
        if self.pause_resume_btn.property("cardAction") != prev_action:
            self.pause_resume_btn.style().unpolish(self.pause_resume_btn)
            self.pause_resume_btn.style().polish(self.pause_resume_btn)

    def update_job(self, job: Job, eta_text: str | None = None) -> None:
        """Refresh card state, progress bar, border accent, and visible buttons."""
        self._job = job
        if job.status != JobStatus.RUNNING:
            self._pause_pending = False

        self.title_label.setText(job.output_name or job.source_name)
        self.engine_badge.setText(job.engine_snapshot.display_name)

        total = max(0, job.total_chunks)
        done = max(0, min(job.completed_chunks, total)) if total else 0
        self.progress_bar.setRange(0, max(1, total))
        self.progress_bar.setValue(done)
        self.chunk_counter.setText(f"{done}/{total}")
        if eta_text is not None:
            self.set_eta_text(eta_text)

        is_running = job.status == JobStatus.RUNNING
        is_failed = job.status == JobStatus.FAILED
        is_paused = job.status == JobStatus.PAUSED
        is_terminal = job.status in {JobStatus.COMPLETED, JobStatus.CANCELLED, JobStatus.FAILED}

        prev_running = self.property("running")
        prev_failed = self.property("failed")
        next_running = "true" if is_running else "false"
        next_failed = "true" if is_failed else "false"
        self.setProperty("running", next_running)
        self.setProperty("failed", next_failed)

        prev_bar = self.progress_bar.property("barVariant")
        if job.status == JobStatus.COMPLETED:
            next_bar = "completed"
        elif is_paused:
            next_bar = "paused"
        elif is_failed:
            next_bar = "danger"
        else:
            next_bar = "active"
        self.progress_bar.setProperty("barVariant", next_bar)

        self._apply_pause_state()
        self.retry_btn.setVisible(is_failed)
        self.cancel_btn.setVisible(True)
        if is_terminal:
            self.set_eta_text("")

        if is_failed and job.error_message:
            self.error_label.setText(job.error_message)
            self.error_label.show()
            self._actions_spacer.hide()
        else:
            self.error_label.setText("")
            self.error_label.hide()
            self._actions_spacer.show()

        if next_running != prev_running or next_failed != prev_failed:
            self.style().unpolish(self)
            self.style().polish(self)
        if next_bar != prev_bar:
            self.progress_bar.style().unpolish(self.progress_bar)
            self.progress_bar.style().polish(self.progress_bar)
