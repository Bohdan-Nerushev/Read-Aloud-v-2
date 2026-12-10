"""Dark Audio Workstation MainWindow (Thin View)."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSplitter,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from read_aloud.domain.configs import ExportFormat
from read_aloud.domain.errors import ReadAloudError, ValidationError
from read_aloud.domain.models import EngineSnapshot, Job, JobStatus, RuntimeMetrics, SystemResources
from read_aloud.ui.dialogs.cancel_dialog import CancelJobDialog
from read_aloud.ui.dialogs.delete_weights_dialog import DeleteWeightsDialog
from read_aloud.ui.dialogs.logs_dialog import LogsDialog
from read_aloud.ui.dialogs.metrics_dialog import LocalModelMetricsDialog
from read_aloud.ui.dialogs.requirements_dialog import EngineRequirementsDialog
from read_aloud.ui.engine_panels.base import (
    EngineSettingsPanel,
    configure_combo_box,
    disable_wheel_for_settings,
)
from read_aloud.ui.engine_panels.registry import (
    EngineSettingsRegistry,
    create_default_registry,
)
from read_aloud.ui.presenter import AppPresenter
from read_aloud.ui.styles import load_dark_workstation_qss
from read_aloud.ui.widgets.elided_label import ElidedLabel
from read_aloud.ui.widgets.hybrid_weights_widget import HybridWeightsWidget
from read_aloud.ui.widgets.model_status_pill import ModelStatusPill
from read_aloud.ui.widgets.oom_banner import OomBanner
from read_aloud.ui.widgets.queue_list import QueueListWidget


APP_ICON_PATH = Path(__file__).resolve().parent / "assets" / "read-aloud-v2.png"

_ACTIVE_PAUSE_STATUSES = frozenset(
    {
        JobStatus.QUEUED,
        JobStatus.RUNNING,
        JobStatus.PAUSED,
        JobStatus.POST_PROCESSING,
        JobStatus.CANCELLING,
    }
)
_TERMINAL_STATUSES = frozenset({JobStatus.COMPLETED, JobStatus.CANCELLED, JobStatus.FAILED})


def get_app_icon() -> QIcon:
    """Return the application QIcon when bundled asset exists."""
    return QIcon(str(APP_ICON_PATH)) if APP_ICON_PATH.is_file() else QIcon()


class MainWindow(QMainWindow):
    """Dark Audio Workstation 40% / 60% split workspace with pinned footer CTA."""

    def __init__(
        self,
        presenter: AppPresenter | None = None,
        registry: EngineSettingsRegistry | None = None,
        default_output_dir: Path | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Read-Aloud v2 — Audio Workstation")
        icon = get_app_icon()
        if not icon.isNull():
            self.setWindowIcon(icon)
        self.setMinimumSize(1080, 700)
        self.resize(1380, 860)
        self.setStyleSheet(load_dark_workstation_qss())

        self.presenter = presenter or AppPresenter(parent=self)
        self.registry = registry or create_default_registry()

        self._selected_source_path: Path | None = None
        self._selected_source_paths: list[Path] = []
        self._auto_output_name: str = ""
        self._output_dir: Path = (
            Path(default_output_dir)
            if default_output_dir is not None
            else self.presenter.default_output_dir
        )
        self._global_paused = False
        self._total_eta_text = ""
        self._panels: dict[str, EngineSettingsPanel] = {}
        self._metrics_dialog: LocalModelMetricsDialog | None = None
        self._requirements_dialog: EngineRequirementsDialog | None = None
        self._logs_dialog: LogsDialog | None = None

        self._build_ui()
        self._populate_engine_panels()
        disable_wheel_for_settings(self.inspector_pane)
        self._enforce_splitter_minimums()
        self._wire_signals()
        self._configure_tab_order()

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        # Header bar
        self.header_bar = QFrame()
        self.header_bar.setObjectName("headerBar")
        header_layout = QHBoxLayout(self.header_bar)
        header_layout.setContentsMargins(12, 8, 12, 8)
        header_layout.setSpacing(10)

        self.app_logo_label = QLabel()
        self.app_logo_label.setObjectName("appLogo")
        self.app_logo_label.setFixedSize(28, 28)
        app_icon = self.windowIcon()
        if not app_icon.isNull():
            self.app_logo_label.setPixmap(app_icon.pixmap(28, 28))
        else:
            self.app_logo_label.hide()

        title = QLabel("Read-Aloud Studio")
        title.setProperty("role", "appTitle")
        self.global_pause_btn = QPushButton("Pause All")
        self.global_pause_btn.setProperty("variant", "paused")
        self.global_pause_btn.hide()
        self.logs_btn = QPushButton("Logs")
        self.model_status_pill = ModelStatusPill()

        header_layout.addWidget(self.app_logo_label)
        header_layout.addWidget(title)
        header_layout.addStretch(1)
        header_layout.addWidget(self.global_pause_btn)
        header_layout.addWidget(self.logs_btn)
        header_layout.addWidget(self.model_status_pill)
        root.addWidget(self.header_bar)

        # 40% / 60% QSplitter
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setChildrenCollapsible(False)
        self.splitter.setHandleWidth(6)

        self.inspector_pane = self._build_inspector_pane()
        self.queue_pane = self._build_queue_pane()

        self.splitter.addWidget(self.inspector_pane)
        self.splitter.addWidget(self.queue_pane)
        self.splitter.setStretchFactor(0, 4)
        self.splitter.setStretchFactor(1, 6)
        self.splitter.setSizes([512, 768])
        root.addWidget(self.splitter, 1)

    def _build_inspector_pane(self) -> QFrame:
        pane = QFrame()
        pane.setObjectName("inspectorPane")
        pane.setMinimumWidth(420)
        pane_layout = QVBoxLayout(pane)
        pane_layout.setContentsMargins(0, 0, 0, 0)
        pane_layout.setSpacing(0)

        # Vertical QScrollArea for inspector controls
        self.inspector_scroll = QScrollArea()
        self.inspector_scroll.setWidgetResizable(True)
        self.inspector_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        scroll_content = QWidget()
        self._inspector_scroll_content = scroll_content
        content_layout = QVBoxLayout(scroll_content)
        content_layout.setContentsMargins(14, 12, 14, 12)
        content_layout.setSpacing(12)

        source_heading = QLabel("Source & export")
        source_heading.setProperty("role", "paneHeading")
        content_layout.addWidget(source_heading)

        source_form = QFormLayout()
        source_form.setContentsMargins(0, 0, 0, 0)
        source_form.setHorizontalSpacing(10)
        source_form.setVerticalSpacing(8)
        source_form.setLabelAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        source_form.setFieldGrowthPolicy(
            QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow
        )

        def _add_form_row(form: QFormLayout, label_text: str, field: QWidget) -> None:
            label = QLabel(label_text)
            # Match EngineSettingsPanel.PANEL_LABEL_MIN_WIDTH (120) + card inset (12px margin + 1px border)
            label.setMinimumWidth(133)
            form.addRow(label, field)

        # Active file picker row
        file_row_widget = QWidget()
        file_row = QHBoxLayout(file_row_widget)
        file_row.setContentsMargins(0, 0, 0, 0)
        file_row.setSpacing(6)
        self.select_file_btn = QPushButton("Select")
        self.select_file_btn.setProperty("variant", "compact")
        self.active_file_label = ElidedLabel("No book file selected")
        self.active_file_label.setProperty("role", "mono")
        file_row.addWidget(self.active_file_label, 1)
        file_row.addWidget(self.select_file_btn)
        _add_form_row(source_form, "Input file:", file_row_widget)

        # Output filename
        self.output_name_edit = QLineEdit()
        self.output_name_edit.setPlaceholderText("Derived from source filename")
        _add_form_row(source_form, "Output name:", self.output_name_edit)

        # Output directory (defaults to current Linux user's Desktop / Schreibtisch)
        out_dir_widget = QWidget()
        out_dir_row = QHBoxLayout(out_dir_widget)
        out_dir_row.setContentsMargins(0, 0, 0, 0)
        out_dir_row.setSpacing(6)
        self.output_dir_label = ElidedLabel(f"{self._output_dir.as_posix().rstrip('/')}/")
        self.output_dir_label.setProperty("role", "mono")
        self.output_dir_btn = QPushButton("Select")
        self.output_dir_btn.setProperty("variant", "compact")
        out_dir_row.addWidget(self.output_dir_label, 1)
        out_dir_row.addWidget(self.output_dir_btn)
        _add_form_row(source_form, "Output dir:", out_dir_widget)

        # Export format selector (MP3 default, WAV)
        self.format_combo = configure_combo_box(QComboBox(), min_contents_length=10)
        self.format_combo.addItem("MP3", ExportFormat.MP3)
        self.format_combo.addItem("WAV", ExportFormat.WAV)
        _add_form_row(source_form, "Format:", self.format_combo)

        content_layout.addLayout(source_form)

        # Engine selector + framed dynamic stacked panel
        engine_heading = QLabel("TTS engine")
        engine_heading.setProperty("role", "paneHeading")
        content_layout.addWidget(engine_heading)

        engine_form = QFormLayout()
        engine_form.setContentsMargins(0, 0, 0, 0)
        engine_form.setHorizontalSpacing(10)
        engine_form.setVerticalSpacing(8)
        engine_form.setLabelAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        engine_form.setFieldGrowthPolicy(
            QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow
        )

        engine_row_widget = QWidget()
        engine_row = QHBoxLayout(engine_row_widget)
        engine_row.setContentsMargins(0, 0, 0, 0)
        engine_row.setSpacing(6)
        self.engine_combo = configure_combo_box(QComboBox(), min_contents_length=14)
        self.engine_info_btn = QPushButton("i")
        self.engine_info_btn.setObjectName("engineInfoBtn")
        self.engine_info_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.engine_info_btn.hide()
        engine_row.addWidget(self.engine_combo, 1)
        engine_row.addWidget(self.engine_info_btn, 0)
        _add_form_row(engine_form, "Engine:", engine_row_widget)
        content_layout.addLayout(engine_form)

        self.engine_settings_card = QFrame()
        self.engine_settings_card.setObjectName("engineSettingsCard")
        card_layout = QVBoxLayout(self.engine_settings_card)
        card_layout.setContentsMargins(12, 12, 12, 12)
        card_layout.setSpacing(0)

        self.engine_stack = QStackedWidget()
        card_layout.addWidget(self.engine_stack)
        content_layout.addWidget(self.engine_settings_card)
        content_layout.addStretch(1)

        self.inspector_scroll.setWidget(scroll_content)
        pane_layout.addWidget(self.inspector_scroll, 1)

        # Pinned footer OUTSIDE QScrollArea
        self.inspector_footer = QFrame()
        self.inspector_footer.setObjectName("inspectorFooter")
        footer_layout = QVBoxLayout(self.inspector_footer)
        footer_layout.setContentsMargins(14, 10, 14, 10)
        footer_layout.setSpacing(6)

        self.validation_label = QLabel("")
        self.validation_label.setProperty("role", "error")
        self.validation_label.setWordWrap(True)
        self.validation_label.hide()
        footer_layout.addWidget(self.validation_label)

        self.add_to_queue_btn = QPushButton("Add to Queue")
        self.add_to_queue_btn.setProperty("variant", "primary")
        self.add_to_queue_btn.setMinimumHeight(34)
        footer_layout.addWidget(self.add_to_queue_btn)

        pane_layout.addWidget(self.inspector_footer, 0)
        return pane

    def _build_queue_pane(self) -> QFrame:
        pane = QFrame()
        pane.setObjectName("queuePane")
        pane.setMinimumWidth(460)
        layout = QVBoxLayout(pane)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)

        queue_header = QHBoxLayout()
        queue_heading = QLabel("Synthesis queue")
        queue_heading.setProperty("role", "paneHeading")
        self.queue_count_label = QLabel("0 jobs")
        self.queue_count_label.setProperty("role", "mono")
        queue_header.addWidget(queue_heading)
        queue_header.addStretch(1)
        queue_header.addWidget(self.queue_count_label)
        layout.addLayout(queue_header)

        self.oom_banner = OomBanner()
        layout.addWidget(self.oom_banner)

        self.queue_list = QueueListWidget()
        layout.addWidget(self.queue_list, 1)
        return pane

    def _populate_engine_panels(self) -> None:
        self.engine_combo.blockSignals(True)
        self.engine_combo.clear()
        while self.engine_stack.count():
            widget = self.engine_stack.widget(0)
            self.engine_stack.removeWidget(widget)
            widget.deleteLater()
        self._panels.clear()

        for engine_id, display_name in self.registry.registered_engines():
            panel = self.registry.create_panel(engine_id, self.engine_stack)
            self._panels[engine_id] = panel
            self.engine_stack.addWidget(panel)
            self.engine_combo.addItem(display_name, engine_id)
            weights_widget = getattr(panel, "weights_widget", None)
            if isinstance(weights_widget, HybridWeightsWidget):
                weights_widget.download_requested.connect(
                    lambda eid=engine_id, p=panel: self.presenter.start_weights_download(
                        eid, p.get_config()
                    )
                )
                weights_widget.download_cancelled.connect(
                    lambda eid=engine_id: self.presenter.cancel_weights_download(eid)
                )
                weights_widget.delete_requested.connect(
                    lambda eid=engine_id, p=panel: self._on_delete_weights_requested(eid, p)
                )
                self._detect_existing_weights(engine_id, weights_widget)

        self.engine_combo.blockSignals(False)
        if self.engine_combo.count() > 0:
            self.engine_combo.setCurrentIndex(0)
            self.engine_stack.setCurrentIndex(0)
        self._sync_engine_controls()

    def _enforce_splitter_minimums(self) -> None:
        """Prevent inspector/queue panes from shrinking past their minimum content width."""
        content_min = self._inspector_scroll_content.minimumSizeHint().width()
        safe_inspector_min = max(460, content_min + 28)
        self.inspector_pane.setMinimumWidth(safe_inspector_min)
        min_window_width = safe_inspector_min + self.queue_pane.minimumWidth() + 36
        if min_window_width > self.minimumWidth():
            self.setMinimumWidth(min_window_width)

    def _wire_signals(self) -> None:
        # Local UI controls
        self.select_file_btn.clicked.connect(self._on_select_txt)
        self.output_dir_btn.clicked.connect(self._on_select_output_dir)
        self.engine_combo.currentIndexChanged.connect(self._on_engine_changed)
        self.engine_info_btn.clicked.connect(self.open_requirements_dialog)
        self.add_to_queue_btn.clicked.connect(self._on_add_to_queue)
        self.global_pause_btn.clicked.connect(self._on_toggle_pause_all)
        self.logs_btn.clicked.connect(self.open_logs_dialog)
        self.model_status_pill.clicked.connect(self.open_metrics_dialog)

        # Queue & OOM banner actions
        self.queue_list.pause_resume_requested.connect(self.presenter.pause_resume_job)
        self.queue_list.cancel_requested.connect(self._on_cancel_job_requested)
        self.queue_list.retry_requested.connect(self.presenter.retry_job)

        self.oom_banner.retry_cpu_requested.connect(self._on_oom_retry_cpu)
        self.oom_banner.switch_engine_requested.connect(self._on_oom_switch_engine)

        # Presenter -> View strictly over Qt.QueuedConnection
        queued = Qt.ConnectionType.QueuedConnection
        self.presenter.jobs_updated.connect(self._on_jobs_updated, queued)
        self.presenter.job_updated.connect(self._on_job_updated, queued)
        self.presenter.pause_pending_changed.connect(
            self.queue_list.set_job_pause_pending, queued
        )
        self.presenter.etas_updated.connect(self._on_etas_updated, queued)
        self.presenter.metrics_updated.connect(self._on_metrics_updated, queued)
        self.presenter.system_resources_updated.connect(
            self._on_system_resources_updated, queued
        )
        self.presenter.oom_occurred.connect(self._on_oom_occurred, queued)
        self.presenter.crash_recovered.connect(self._on_crash_recovered, queued)
        self.presenter.error_occurred.connect(self._on_error_occurred, queued)
        self.presenter.download_progress.connect(self._on_download_progress, queued)
        self.presenter.download_finished.connect(self._on_download_finished, queued)
        self.presenter.download_failed.connect(self._on_download_failed, queued)

    def _configure_tab_order(self) -> None:
        self.setTabOrder(self.select_file_btn, self.output_name_edit)
        self.setTabOrder(self.output_name_edit, self.output_dir_btn)
        self.setTabOrder(self.output_dir_btn, self.format_combo)
        self.setTabOrder(self.format_combo, self.engine_combo)
        self.setTabOrder(self.engine_combo, self.add_to_queue_btn)
        self.setTabOrder(self.add_to_queue_btn, self.global_pause_btn)
        self.setTabOrder(self.global_pause_btn, self.logs_btn)
        self.setTabOrder(self.logs_btn, self.model_status_pill)

    # --- Public helpers ---

    def current_engine_id(self) -> str:
        return str(self.engine_combo.currentData() or "")

    def current_engine_panel(self) -> EngineSettingsPanel | None:
        return self._panels.get(self.current_engine_id())

    def select_engine(self, engine_id: str) -> bool:
        for idx in range(self.engine_combo.count()):
            if self.engine_combo.itemData(idx) == engine_id:
                self.engine_combo.setCurrentIndex(idx)
                return True
        return False

    def set_source_file(self, path: Path) -> None:
        self._selected_source_path = path
        self._selected_source_paths = [path]
        self.active_file_label.setText(str(path))
        self.active_file_label.setToolTip(str(path))
        self.output_name_edit.setEnabled(True)
        self.output_name_edit.setPlaceholderText("Derived from source filename")
        current = self.output_name_edit.text().strip()
        if not current or current == self._auto_output_name:
            self.output_name_edit.setText(path.stem)
            self._auto_output_name = path.stem
        self.validation_label.hide()

    def set_source_files(self, paths: list[Path]) -> None:
        if not paths:
            return
        if len(paths) == 1:
            self.set_source_file(paths[0])
            return
        self._selected_source_paths = list(paths)
        self._selected_source_path = paths[0]
        self.active_file_label.setText(f"{len(paths)} files selected")
        self.active_file_label.setToolTip("\n".join(str(p) for p in paths))
        if self.output_name_edit.text().strip() == self._auto_output_name:
            self.output_name_edit.clear()
            self._auto_output_name = ""
        self.output_name_edit.setEnabled(False)
        self.output_name_edit.setPlaceholderText("Using source filenames")
        self.validation_label.hide()

    def set_output_dir(self, path: Path) -> None:
        self._output_dir = path
        self.output_dir_label.setText(f"{path.as_posix().rstrip('/')}/")

    @staticmethod
    def _bring_dialog_to_front(dialog: QWidget) -> None:
        """Restore minimized dialog if needed, show it, and bring it to the foreground."""
        if dialog.isMinimized():
            dialog.setWindowState(
                (dialog.windowState() & ~Qt.WindowState.WindowMinimized)
                | Qt.WindowState.WindowActive
            )
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    def open_metrics_dialog(self) -> LocalModelMetricsDialog:
        if self._metrics_dialog is not None:
            self._bring_dialog_to_front(self._metrics_dialog)
            return self._metrics_dialog

        dialog = LocalModelMetricsDialog(
            self.presenter.latest_metrics,
            self.presenter.latest_system_resources,
            parent=self,
        )
        dialog.unload_requested.connect(self.presenter.unload_local_model)
        dialog.refresh_resources_requested.connect(self.presenter.request_system_resources)
        self._metrics_dialog = dialog
        dialog.finished.connect(self._on_metrics_dialog_closed)
        self._bring_dialog_to_front(dialog)
        return dialog

    def open_requirements_dialog(self) -> EngineRequirementsDialog | None:
        panel = self.current_engine_panel()
        req_info = panel.system_requirements_info() if panel is not None else None
        if req_info is None:
            return None

        if self._requirements_dialog is not None:
            self._requirements_dialog.set_requirements(
                req_info.title,
                req_info.rows,
                note=req_info.note,
            )
            self._bring_dialog_to_front(self._requirements_dialog)
            return self._requirements_dialog

        dialog = EngineRequirementsDialog(
            req_info.title,
            req_info.rows,
            note=req_info.note,
            parent=self,
        )
        self._requirements_dialog = dialog
        dialog.finished.connect(self._on_requirements_dialog_closed)
        self._bring_dialog_to_front(dialog)
        return dialog

    def open_logs_dialog(self) -> LogsDialog:
        if self._logs_dialog is not None:
            self._logs_dialog.refresh()
            self._bring_dialog_to_front(self._logs_dialog)
            return self._logs_dialog

        dialog = LogsDialog(self.presenter.log_file, parent=self)
        self._logs_dialog = dialog
        dialog.finished.connect(self._on_logs_dialog_closed)
        self._bring_dialog_to_front(dialog)
        return dialog

    def _sync_engine_controls(self) -> None:
        panel = self.current_engine_panel()
        is_local = bool(getattr(panel, "is_local", False))
        self.model_status_pill.setVisible(is_local)
        req_info = panel.system_requirements_info() if panel is not None else None
        self.engine_info_btn.setVisible(req_info is not None)
        self.engine_info_btn.setToolTip(req_info.tooltip if req_info is not None else "")

    def _sync_pause_all_visibility(self, jobs: list[Job]) -> None:
        active_jobs = [job for job in jobs if job.status in _ACTIVE_PAUSE_STATUSES]
        has_active = bool(active_jobs)
        self.global_pause_btn.setVisible(has_active)
        if not has_active:
            if self._global_paused:
                self._global_paused = False
                self.global_pause_btn.setText("Pause All")
            return
        if self.presenter.is_global_pause_requested() or all(
            job.status == JobStatus.PAUSED for job in active_jobs
        ):
            self._global_paused = True
            self.global_pause_btn.setText("Resume All")
        elif any(job.status == JobStatus.RUNNING for job in active_jobs):
            self._global_paused = False
            self.global_pause_btn.setText("Pause All")

    # --- Slots ---

    def _on_metrics_dialog_closed(self) -> None:
        self._metrics_dialog = None

    def _on_requirements_dialog_closed(self) -> None:
        self._requirements_dialog = None

    def _on_logs_dialog_closed(self) -> None:
        self._logs_dialog = None

    def _on_select_txt(self) -> None:
        chosen, _ = QFileDialog.getOpenFileNames(
            self,
            "Select Book Files",
            "",
            (
                "Book Files (*.txt *.fb2 *.epub *.md);;"
                "TXT Files (*.txt);;"
                "FB2 Books (*.fb2);;"
                "EPUB Books (*.epub);;"
                "Markdown Files (*.md);;"
                "All Files (*)"
            ),
        )
        if chosen:
            self.set_source_files([Path(p) for p in chosen])

    def _on_select_output_dir(self) -> None:
        chosen = QFileDialog.getExistingDirectory(
            self,
            "Select Output Directory",
            str(self._output_dir),
        )
        if chosen:
            self.set_output_dir(Path(chosen))

    def _on_engine_changed(self, index: int) -> None:
        engine_id = str(self.engine_combo.itemData(index) or "")
        panel = self._panels.get(engine_id)
        if panel is not None:
            self.engine_stack.setCurrentWidget(panel)
        self._sync_engine_controls()
        self.validation_label.hide()

    def _on_add_to_queue(self) -> None:
        paths = self._selected_source_paths or (
            [self._selected_source_path] if self._selected_source_path is not None else []
        )
        if not paths:
            self._show_validation_error("Select a book file before adding to queue.")
            return
        panel = self.current_engine_panel()
        if panel is None:
            self._show_validation_error("No TTS engine selected.")
            return
        errors = panel.validate()
        if errors:
            self._show_validation_error(errors[0])
            return

        self.validation_label.hide()
        snapshot = EngineSnapshot(
            engine_id=panel.engine_id,
            display_name=panel.display_name,
            config=panel.get_config(),
        )
        export_format = self.format_combo.currentData()
        if not isinstance(export_format, ExportFormat):
            export_format = ExportFormat.MP3

        if len(paths) == 1:
            source_path = paths[0]
            try:
                self.presenter.enqueue(
                    source_path=source_path,
                    output_name=self.output_name_edit.text().strip() or source_path.stem,
                    output_dir=self._output_dir,
                    export_format=export_format,
                    engine_snapshot=snapshot,
                )
            except (ValidationError, ReadAloudError, OSError) as exc:
                self._show_validation_error(str(exc))
            return

        added, failed = self.presenter.enqueue_batch(
            paths,
            output_dir=self._output_dir,
            export_format=export_format,
            engine_snapshot=snapshot,
        )
        if failed:
            skipped_names = ", ".join(p.name for p, _ in failed)
            self._show_validation_error(
                f"Added {len(added)} file(s); skipped {len(failed)} invalid file(s): {skipped_names}"
            )

    def _on_toggle_pause_all(self) -> None:
        self._global_paused = not self._global_paused
        self.global_pause_btn.setText("Resume All" if self._global_paused else "Pause All")
        self.presenter.toggle_pause_all(self._global_paused)

    def _on_cancel_job_requested(self, job_id: str) -> None:
        job = next((j for j in self.presenter.jobs if j.id == job_id), None)
        if job is not None and job.status in _TERMINAL_STATUSES:
            self.presenter.cancel_job(job_id)
            return
        card = self.queue_list.card_for(job_id)
        title = card.title_label.full_text() if card is not None else job_id
        dialog = CancelJobDialog(title, parent=self)
        if dialog.exec() == CancelJobDialog.DialogCode.Accepted:
            self.presenter.cancel_job(job_id)

    def _on_oom_retry_cpu(self, job_id: str) -> None:
        panel = self._panels.get("chatterbox")
        if panel is not None and hasattr(panel, "set_device"):
            panel.set_device("cpu")
        self.presenter.retry_job_on_cpu(job_id)

    def _on_oom_switch_engine(self, _job_id: str) -> None:
        # Focus engine selector so user can switch to Piper CPU or Edge TTS in one click.
        if self.current_engine_id() == "chatterbox" and self.registry.has_engine("piper"):
            self.select_engine("piper")
        self.engine_combo.setFocus()

    def _update_queue_count_label(self, count: int) -> None:
        base = f"{count} {'job' if count == 1 else 'jobs'}"
        if count > 0 and self._total_eta_text:
            self.queue_count_label.setText(f"{base} · {self._total_eta_text}")
        else:
            self.queue_count_label.setText(base)

    def _on_jobs_updated(self, jobs: list[Job]) -> None:
        self.queue_list.set_jobs(jobs)
        for job in jobs:
            self.queue_list.set_job_pause_pending(
                job.id, self.presenter.is_pause_pending(job.id)
            )
        self._update_queue_count_label(len(jobs))
        self._sync_pause_all_visibility(jobs)

    def _on_job_updated(self, job: Job) -> None:
        self.queue_list.update_job(job)
        self.queue_list.set_job_pause_pending(
            job.id, self.presenter.is_pause_pending(job.id)
        )
        self._sync_pause_all_visibility(self.presenter.jobs)

    def _on_etas_updated(self, eta_map: object, total_eta_text: str) -> None:
        self._total_eta_text = total_eta_text
        if isinstance(eta_map, dict):
            self.queue_list.update_etas(eta_map)
        self._update_queue_count_label(len(self.presenter.jobs))

    def _on_metrics_updated(self, metrics: RuntimeMetrics) -> None:
        self.model_status_pill.update_metrics(metrics)
        if self._metrics_dialog is not None:
            self._metrics_dialog.update_metrics(metrics)

    def _on_system_resources_updated(self, resources: SystemResources) -> None:
        if self._metrics_dialog is not None:
            self._metrics_dialog.update_system_resources(resources)

    def _on_oom_occurred(self, job_id: str, message: str) -> None:
        self.oom_banner.show_oom(job_id, message)

    def _on_crash_recovered(self, count: int) -> None:
        self.queue_list.show_crash_recovered_banner(count)

    def _on_error_occurred(self, message: str) -> None:
        self._show_validation_error(message)

    def _detect_existing_weights(self, engine_id: str, widget: HybridWeightsWidget) -> None:
        models_dir = self.presenter.models_dir()
        if models_dir is None:
            return
        candidate = models_dir / engine_id
        if candidate.is_dir() and any(candidate.iterdir()):
            widget.set_weights_dir(candidate, report_missing_as_error=False)

    def _on_delete_weights_requested(self, engine_id: str, panel: EngineSettingsPanel) -> None:
        widget = self._weights_widget_for(engine_id)
        if widget is None:
            return
        cfg = panel.get_config()
        voice = str(cfg.get("voice") or "").strip()
        target_label = f"{panel.display_name} ({voice})" if voice else panel.display_name
        dialog = DeleteWeightsDialog(target_label, parent=self)
        if dialog.exec() != DeleteWeightsDialog.DialogCode.Accepted:
            return
        try:
            self.presenter.delete_weights(engine_id, cfg)
        except Exception as exc:
            self._show_validation_error(f"Failed to delete weights: {exc}")
            return
        if engine_id == "piper" and widget.weights_dir is not None:
            widget.revalidate()
        else:
            widget.clear_weights()

    def _on_download_progress(self, engine_id: str, percent: int, detail: str) -> None:
        widget = self._weights_widget_for(engine_id)
        if widget is not None:
            widget.set_download_progress(percent, detail)

    def _on_download_finished(self, engine_id: str, target_dir: object) -> None:
        widget = self._weights_widget_for(engine_id)
        if widget is not None and isinstance(target_dir, (Path, str)):
            widget._end_download_ui()
            widget.set_weights_dir(target_dir, report_missing_as_error=False)

    def _on_download_failed(self, engine_id: str, reason: str) -> None:
        widget = self._weights_widget_for(engine_id)
        if widget is not None:
            widget.fail_download(reason)

    def _weights_widget_for(self, engine_id: str) -> HybridWeightsWidget | None:
        panel = self._panels.get(engine_id)
        widget = getattr(panel, "weights_widget", None) if panel is not None else None
        return widget if isinstance(widget, HybridWeightsWidget) else None

    def _show_validation_error(self, message: str) -> None:
        self.validation_label.setText(message)
        self.validation_label.show()
