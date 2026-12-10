"""Queue list widget with fixed 98px row hints, empty state, and crash-recovery banner."""

from __future__ import annotations

from collections.abc import Sequence

from PySide6.QtCore import QEvent, QObject, QSize, Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QListView,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from read_aloud.domain.models import Job
from read_aloud.ui.widgets.job_card import JobCardWidget

JOB_CARD_ITEM_SIZE = QSize(0, 122)


class QueueListWidget(QWidget):
    """Displays queued/active synthesis jobs, empty prompt, and recovery banner."""

    pause_resume_requested = Signal(str)
    cancel_requested = Signal(str)
    retry_requested = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._cards: dict[str, JobCardWidget] = {}
        self._ordered_job_ids: list[str] = []
        self._eta_map: dict[str, str] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(8)

        # Crash-recovered inline banner (hidden by default)
        self.recovery_banner = QFrame()
        self.recovery_banner.setObjectName("crashRecoveredBanner")
        banner_layout = QHBoxLayout(self.recovery_banner)
        banner_layout.setContentsMargins(10, 6, 10, 6)
        banner_layout.setSpacing(8)
        self.recovery_label = QLabel("")
        self.recovery_label.setWordWrap(True)
        self.dismiss_recovery_btn = QPushButton("Dismiss")
        self.dismiss_recovery_btn.setProperty("variant", "compact")
        self.dismiss_recovery_btn.clicked.connect(self.recovery_banner.hide)
        banner_layout.addWidget(self.recovery_label, 1)
        banner_layout.addWidget(self.dismiss_recovery_btn)
        self.recovery_banner.hide()
        root.addWidget(self.recovery_banner)

        # Empty queue prompt
        self.empty_label = QLabel(
            "Queue is empty. Select a book file and click Add to Queue to start synthesis."
        )
        self.empty_label.setProperty("role", "secondary")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setWordWrap(True)
        root.addWidget(self.empty_label, 1)

        # Queue QListWidget
        self.list_widget = QListWidget()
        self.list_widget.setObjectName("queueList")
        self.list_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.list_widget.setResizeMode(QListView.ResizeMode.Adjust)
        self.list_widget.setSelectionMode(QListWidget.SelectionMode.NoSelection)
        self.list_widget.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.list_widget.setSpacing(4)
        self.list_widget.viewport().installEventFilter(self)
        self.list_widget.hide()
        root.addWidget(self.list_widget, 1)

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:  # noqa: N802 (Qt override)
        if watched is self.list_widget.viewport() and event.type() == QEvent.Type.Resize:
            self._sync_card_widths()
        return super().eventFilter(watched, event)

    def _sync_card_widths(self) -> None:
        """Keep every job card width constrained to the list viewport so resizing never clips."""
        avail = max(1, self.list_widget.viewport().width() - 2)
        for idx in range(self.list_widget.count()):
            item = self.list_widget.item(idx)
            card = self.list_widget.itemWidget(item)
            if card is not None:
                card.setMaximumWidth(avail)
                card.resize(avail, card.height())
        self.list_widget.doItemsLayout()

    def show_crash_recovered_banner(self, recovered_count: int) -> None:
        """Show inline banner when startup recovery paused interrupted jobs."""
        if recovered_count <= 0:
            self.recovery_banner.hide()
            return
        noun = "job was" if recovered_count == 1 else "jobs were"
        self.recovery_label.setText(
            f"Crash-recovered: {recovered_count} interrupted {noun} restored in Paused state. "
            "Completed chunks are preserved."
        )
        self.recovery_banner.show()

    def set_jobs(self, jobs: Sequence[Job]) -> None:
        """Update existing job cards in-place when order matches, or rebuild the list."""
        incoming = list(jobs)
        incoming_ids = [job.id for job in incoming]

        if (
            incoming_ids
            and incoming_ids == self._ordered_job_ids
            and all(job_id in self._cards for job_id in incoming_ids)
        ):
            self.empty_label.hide()
            self.list_widget.show()
            for job in incoming:
                card = self._cards[job.id]
                card.update_job(job, eta_text=self._eta_map.get(job.id))
            return

        self.list_widget.clear()
        self._cards.clear()
        self._ordered_job_ids = incoming_ids

        if not incoming:
            self.list_widget.hide()
            self.empty_label.show()
            return

        self.empty_label.hide()
        self.list_widget.show()
        for job in incoming:
            item = QListWidgetItem()
            item.setSizeHint(JOB_CARD_ITEM_SIZE)
            card = JobCardWidget(job)
            card.pause_resume_requested.connect(self.pause_resume_requested)
            card.cancel_requested.connect(self.cancel_requested)
            card.retry_requested.connect(self.retry_requested)
            if job.id in self._eta_map:
                card.set_eta_text(self._eta_map[job.id])
            self.list_widget.addItem(item)
            self.list_widget.setItemWidget(item, card)
            self._cards[job.id] = card
        self._sync_card_widths()

    def update_job(self, job: Job) -> None:
        """Update an existing job card in place if present."""
        card = self._cards.get(job.id)
        if card is not None:
            card.update_job(job)

    def set_job_pause_pending(self, job_id: str, pending: bool) -> None:
        """Toggle pending-pause visual state on a specific job card."""
        card = self._cards.get(job_id)
        if card is not None:
            card.set_pause_pending(pending)

    def set_job_eta(self, job_id: str, eta_text: str) -> None:
        """Update the ETA label for a single job card."""
        self._eta_map[job_id] = eta_text
        card = self._cards.get(job_id)
        if card is not None:
            card.set_eta_text(eta_text)

    def update_etas(self, eta_map: dict[str, str]) -> None:
        """Apply a mapping of job_id -> formatted ETA string across all visible cards."""
        self._eta_map = dict(eta_map)
        for job_id, card in self._cards.items():
            card.set_eta_text(self._eta_map.get(job_id, ""))

    def card_for(self, job_id: str) -> JobCardWidget | None:
        """Return the JobCardWidget for a given job_id, if present."""
        return self._cards.get(job_id)
