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
from read_aloud.domain.models import EngineSnapshot, Job, RuntimeMetrics
from read_aloud.ui.dialogs.cancel_dialog import CancelJobDialog
from read_aloud.ui.dialogs.metrics_dialog import LocalModelMetricsDialog
from read_aloud.ui.engine_panels.base import EngineSettingsPanel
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


def get_app_icon() -> QIcon:
    """Return the application QIcon when bundled asset exists."""
    return QIcon(str(APP_ICON_PATH)) if APP_ICON_PATH.is_file() else QIcon()


class MainWindow(QMainWindow):
    """Dark Audio Workstation 40% / 60% split workspace with pinned footer CTA."""

    def __init__(
        self,
        presenter: AppPresenter | None = None,
        registry: EngineSettingsRegistry | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Read-Aloud v2 — Audio Workstation")
        icon = get_app_icon()
        if not icon.isNull():
            self.setWindowIcon(icon)
        self.setMinimumSize(880, 620)
        self.resize(1280, 800)
        self.setStyleSheet(load_dark_workstation_qss())

        self.presenter = presenter or AppPresenter(parent=self)
        self.registry = registry or create_default_registry()

        self._selected_source_path: Path | None = None
        self._output_dir: Path = Path("final")
        self._global_paused = False
        self._panels: dict[str, EngineSettingsPanel] = {}
        self._metrics_dialog: LocalModelMetricsDialog | None = None

        self._build_ui()
        self._populate_engine_panels()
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

        title = QLabel("Read-Aloud Studio")
        title.setProperty("role", "appTitle")
        self.global_pause_btn = QPushButton("Pause All")
        self.global_pause_btn.setProperty("variant", "paused")
        self.model_status_pill = ModelStatusPill()

        header_layout.addWidget(title)
        header_layout.addStretch(1)
        header_layout.addWidget(self.global_pause_btn)
        header_layout.addWidget(self.model_status_pill)
        root.addWidget(self.header_bar)

        # 40% / 60% QSplitter
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setChildrenCollapsible(False)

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
        pane.setMinimumWidth(380)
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
        self.select_file_btn = QPushButton("Select TXT...")
        self.select_file_btn.setProperty("variant", "compact")
        self.active_file_label = ElidedLabel("No TXT file selected")
        self.active_file_label.setProperty("role", "mono")
        file_row.addWidget(self.select_file_btn)
        file_row.addWidget(self.active_file_label, 1)
        _add_form_row(source_form, "Input file:", file_row_widget)

        # Output filename
        self.output_name_edit = QLineEdit()
        self.output_name_edit.setPlaceholderText("Derived from TXT filename")
        _add_form_row(source_form, "Output name:", self.output_name_edit)

        # Output directory (defaults to final/)
        out_dir_widget = QWidget()
        out_dir_row = QHBoxLayout(out_dir_widget)
        out_dir_row.setContentsMargins(0, 0, 0, 0)
        out_dir_row.setSpacing(6)
        self.output_dir_label = ElidedLabel(f"{self._output_dir.as_posix()}/")
        self.output_dir_label.setProperty("role", "mono")
        self.output_dir_btn = QPushButton("Browse...")
        self.output_dir_btn.setProperty("variant", "compact")
        out_dir_row.addWidget(self.output_dir_label, 1)
        out_dir_row.addWidget(self.output_dir_btn)
        _add_form_row(source_form, "Output dir:", out_dir_widget)

        # Export format selector (MP3 default, WAV)
        self.format_combo = QComboBox()
        self.format_combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.format_combo.setMinimumContentsLength(16)
        self.format_combo.addItem("MP3 (128k mono)", ExportFormat.MP3)
        self.format_combo.addItem("WAV (PCM 16-bit)", ExportFormat.WAV)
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

        self.engine_combo = QComboBox()
        self.engine_combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.engine_combo.setMinimumContentsLength(24)
        _add_form_row(engine_form, "Engine:", self.engine_combo)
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
        pane.setMinimumWidth(420)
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

        self.engine_combo.blockSignals(False)
        if self.engine_combo.count() > 0:
            self.engine_combo.setCurrentIndex(0)
            self.engine_stack.setCurrentIndex(0)

    def _wire_signals(self) -> None:
        # Local UI controls
        self.select_file_btn.clicked.connect(self._on_select_txt)
        self.output_dir_btn.clicked.connect(self._on_select_output_dir)
        self.engine_combo.currentIndexChanged.connect(self._on_engine_changed)
        self.add_to_queue_btn.clicked.connect(self._on_add_to_queue)
        self.global_pause_btn.clicked.connect(self._on_toggle_pause_all)
        self.model_status_pill.clicked.connect(self.open_metrics_dialog)

        # Queue & OOM banner actions
        self.queue_list.pause_resume_requested.connect(self.presenter.pause_resume_job)
        self.queue_list.cancel_requested.connect(self._on_cancel_job_requested)
        self.queue_list.move_up_requested.connect(lambda jid: self.presenter.move_job(jid, -1))
        self.queue_list.move_down_requested.connect(lambda jid: self.presenter.move_job(jid, 1))
        self.queue_list.retry_requested.connect(self.presenter.retry_job)
        self.queue_list.remove_requested.connect(self.presenter.remove_job)

        self.oom_banner.retry_cpu_requested.connect(self._on_oom_retry_cpu)
        self.oom_banner.switch_engine_requested.connect(self._on_oom_switch_engine)

        # Presenter -> View strictly over Qt.QueuedConnection
        queued = Qt.ConnectionType.QueuedConnection
        self.presenter.jobs_updated.connect(self._on_jobs_updated, queued)
        self.presenter.job_updated.connect(self._on_job_updated, queued)
        self.presenter.metrics_updated.connect(self._on_metrics_updated, queued)
        self.presenter.oom_occurred.connect(self._on_oom_occurred, queued)
        self.presenter.crash_recovered.connect(self._on_crash_recovered, queued)
        self.presenter.error_occurred.connect(self._on_error_occurred, queued)
        self.presenter.download_progress.connect(self._on_download_progress, queued)
        self.presenter.download_finished.connect(self._on_download_finished, queued)
        self.presenter.download_failed.connect(self._on_download_failed, queued)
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
        self.setTabOrder(self.global_pause_btn, self.model_status_pill)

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
        self.active_file_label.setText(str(path))
        if not self.output_name_edit.text().strip():
            self.output_name_edit.setText(path.stem)
        self.validation_label.hide()

    def set_output_dir(self, path: Path) -> None:
        self._output_dir = path
        self.output_dir_label.setText(f"{path.as_posix()}/")

    def open_metrics_dialog(self) -> LocalModelMetricsDialog:
        dialog = LocalModelMetricsDialog(self.presenter.latest_metrics, parent=self)
        dialog.unload_requested.connect(self.presenter.unload_local_model)
        self._metrics_dialog = dialog
        dialog.finished.connect(self._on_metrics_dialog_closed)
        dialog.show()
        return dialog

    # --- Slots ---

    def _on_metrics_dialog_closed(self) -> None:
        self._metrics_dialog = None

    def _on_select_txt(self) -> None:
        chosen, _ = QFileDialog.getOpenFileName(
            self,
            "Select Book TXT File",
            "",
            "Text Files (*.txt);;All Files (*)",
        )
        if chosen:
            self.set_source_file(Path(chosen))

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
        self.validation_label.hide()

    def _on_add_to_queue(self) -> None:
        if self._selected_source_path is None:
            self._show_validation_error("Select a TXT file before adding to queue.")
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

        self.presenter.enqueue(
            source_path=self._selected_source_path,
            output_name=self.output_name_edit.text().strip() or self._selected_source_path.stem,
            output_dir=self._output_dir,
            export_format=export_format,
            engine_snapshot=snapshot,
        )

    def _on_toggle_pause_all(self) -> None:
        self._global_paused = not self._global_paused
        self.global_pause_btn.setText("Resume All" if self._global_paused else "Pause All")
        self.presenter.toggle_pause_all(self._global_paused)

    def _on_cancel_job_requested(self, job_id: str) -> None:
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

    def _on_jobs_updated(self, jobs: list[Job]) -> None:
        self.queue_list.set_jobs(jobs)
        count = len(jobs)
        self.queue_count_label.setText(f"{count} {'job' if count == 1 else 'jobs'}")

    def _on_job_updated(self, job: Job) -> None:
        self.queue_list.update_job(job)

    def _on_metrics_updated(self, metrics: RuntimeMetrics) -> None:
        self.model_status_pill.update_metrics(metrics)
        if self._metrics_dialog is not None:
            self._metrics_dialog.update_metrics(metrics)

    def _on_oom_occurred(self, job_id: str, message: str) -> None:
        self.oom_banner.show_oom(job_id, message)

    def _on_crash_recovered(self, count: int) -> None:
        self.queue_list.show_crash_recovered_banner(count)

    def _on_error_occurred(self, message: str) -> None:
        self._show_validation_error(message)

    def _on_download_progress(self, engine_id: str, percent: int, detail: str) -> None:
        widget = self._weights_widget_for(engine_id)
        if widget is not None:
            widget.set_download_progress(percent, detail)

    def _on_download_finished(self, engine_id: str, target_dir: object) -> None:
        widget = self._weights_widget_for(engine_id)
        if widget is not None and isinstance(target_dir, (Path, str)):
            widget.finish_download(target_dir)

    def _on_download_failed(self, engine_id: str, reason: str) -> None:
        widget = self._weights_widget_for(engine_id)
        if widget is not None:
            widget.fail_download(reason)

    def _weights_widget_for(self, engine_id: str) -> HybridWeightsWidget | None:
        panel = self._panels.get(engine_id)
        widget = getattr(panel, "weights_widget", None) if panel is not None else None
        return widget if isinstance(widget, HybridWeightsWidget) else None

    def _on_download_progress(self, engine_id: str, percent: int, detail: str) -> None:
        widget = self._weights_widget_for(engine_id)
        if widget is not None:
            widget.set_download_progress(percent, detail)

    def _on_download_finished(self, engine_id: str, target_dir: Path) -> None:
        widget = self._weights_widget_for(engine_id)
        if widget is not None:
            widget.finish_download(target_dir)

    def _on_download_failed(self, engine_id: str, reason: str) -> None:
        widget = self._weights_widget_for(engine_id)
        if widget is not None:
            widget.fail_download(reason)

    def _weights_widget_for(self, engine_id: str) -> HybridWeightsWidget | None:
        panel = self._panels.get(engine_id)
        widget = getattr(panel, "weights_widget", None)
        return widget if isinstance(widget, HybridWeightsWidget) else None

    def _show_validation_error(self, message: str) -> None:
        self.validation_label.setText(message)
        self.validation_label.show()
