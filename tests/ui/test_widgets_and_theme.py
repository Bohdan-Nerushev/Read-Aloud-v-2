"""Headless tests for Dark Audio Workstation QSS theme, reusable widgets, and dialogs."""

from __future__ import annotations

from pathlib import Path

import pytest
from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QSizePolicy

from read_aloud.domain.configs import ExportFormat
from read_aloud.domain.models import (
    EngineSnapshot,
    Job,
    JobStatus,
    RuntimeMetrics,
    SystemResources,
)
from read_aloud.ui.dialogs import (
    CancelJobDialog,
    DeleteWeightsDialog,
    EngineRequirementsDialog,
    LocalModelMetricsDialog,
    LogsDialog,
)
from read_aloud.ui.styles import ICONS_DIR, THEME_TOKENS, load_dark_workstation_qss
from read_aloud.ui.widgets import (
    JOB_CARD_ITEM_SIZE,
    ElidedLabel,
    HybridWeightsWidget,
    JobCardWidget,
    ModelStatusPill,
    OomBanner,
    QueueListWidget,
)

pytestmark = pytest.mark.ui


def _sample_job(
    job_id: str = "01J00000000000000000000001",
    *,
    status: JobStatus = JobStatus.QUEUED,
    error_message: str | None = None,
) -> Job:
    return Job(
        id=job_id,
        source_path=Path("/books/very_long_audiobook_chapter_01_source.txt"),
        source_name="very_long_audiobook_chapter_01_source.txt",
        output_name="chapter_01_master",
        output_dir=Path("final"),
        export_format=ExportFormat.MP3,
        engine_snapshot=EngineSnapshot(
            engine_id="piper",
            display_name="Piper TTS (Local CPU)",
            config={"voice": "uk_UA-ukrainian_tts-medium", "workers": 2},
        ),
        status=status,
        total_chunks=68,
        completed_chunks=42,
        error_message=error_message,
    )


def test_dark_workstation_qss_tokens_fonts_spinbox_and_focus_ring() -> None:
    qss = load_dark_workstation_qss()
    for token_name, hex_color in THEME_TOKENS.items():
        assert hex_color in qss, f"Missing color token {token_name}: {hex_color}"

    assert '"Noto Sans", "Ubuntu", "DejaVu Sans", sans-serif' in qss
    assert '"DejaVu Sans Mono", "Noto Mono", monospace' in qss
    assert "border: 2px solid #E5A00D;" in qss
    assert "outline: none;" in qss
    assert "combobox-popup: 0;" in qss
    assert "font-size: 18px;" in qss
    assert "border-radius: 14px;" in qss
    assert "border-radius: 12px;" in qss
    assert "border-radius: 10px;" in qss

    for selector in (
        "QSpinBox::up-button",
        "QSpinBox::down-button",
        "QDoubleSpinBox::up-button",
        "QDoubleSpinBox::down-button",
        "QSpinBox::up-arrow",
        "QSpinBox::down-arrow",
    ):
        assert selector in qss

    assert (ICONS_DIR / "chevron_up.svg").is_file()
    assert (ICONS_DIR / "chevron_down.svg").is_file()
    assert f"url({ICONS_DIR.as_posix()}/chevron_up.svg)" in qss
    assert f"url({ICONS_DIR.as_posix()}/chevron_down.svg)" in qss


def test_elided_label_uses_ignored_policy_and_elides_long_text(qtbot) -> None:
    long_path = "/home/user/very/deeply/nested/library/books/war_and_peace_complete_edition_2026.txt"
    label = ElidedLabel(long_path)
    qtbot.addWidget(label)
    label.resize(160, 24)
    label.show()
    qtbot.waitExposed(label)

    assert label.sizePolicy().horizontalPolicy() == QSizePolicy.Policy.Ignored
    assert label.full_text() == long_path
    assert label.text() != long_path
    assert label.toolTip() == long_path


def test_model_status_pill_reflects_active_and_inactive_metrics(qtbot) -> None:
    pill = ModelStatusPill()
    qtbot.addWidget(pill)

    assert not pill.icon().isNull(), "ModelStatusPill must display a gear icon"
    assert not pill.is_active
    assert "Not active" in pill.text()
    assert pill.property("active") == "false"

    pill.update_metrics(
        RuntimeMetrics(
            status="active",
            engine_id="chatterbox",
            device="cuda",
            ram_rss_mb=912.4,
            vram_used_mb=3820.0,
            active_workers=1,
            uptime_sec=14.2,
        )
    )
    assert pill.is_active
    assert "Active" in pill.text()
    assert "chatterbox" in pill.text()
    assert pill.property("active") == "true"


def test_oom_banner_actions_emit_signals(qtbot) -> None:
    banner = OomBanner()
    qtbot.addWidget(banner)
    banner.show_oom("job-oom-1", "CUDA out of memory on 6 GB GPU")
    assert banner.isVisible()

    with qtbot.waitSignal(banner.retry_cpu_requested, timeout=1000) as sig_cpu:
        banner.retry_cpu_button.click()
    assert sig_cpu.args == ["job-oom-1"]

    banner.show_oom("job-oom-2", "CUDA OOM")
    with qtbot.waitSignal(banner.switch_engine_requested, timeout=1000) as sig_switch:
        banner.switch_engine_button.click()
    assert sig_switch.args == ["job-oom-2"]


def test_hybrid_weights_widget_download_and_local_dir_validation(qtbot, tmp_path: Path) -> None:
    widget = HybridWeightsWidget()
    qtbot.addWidget(widget)
    widget.resize(320, 64)
    widget.show()
    qtbot.waitExposed(widget)

    assert not widget.is_valid
    assert not widget.progress_bar.isVisible()
    assert not hasattr(widget, "select_dir_button")
    assert not hasattr(widget, "path_label")
    assert widget.status_indicator.isVisible()
    assert widget.status_indicator.text() == ""
    assert widget.indicator_state == "empty"
    assert widget.download_button.isVisible()
    assert not widget.delete_button.isVisible()
    assert not widget.status_label.isVisible()

    # In-app download progress and cancel: progress bar shares top row with Cancel and expands wide
    with qtbot.waitSignal(widget.download_requested, timeout=1000):
        widget.download_button.click()
    qtbot.wait(20)
    assert widget.is_downloading
    assert widget.progress_bar.isVisible()
    assert not widget.status_indicator.isVisible()
    assert not widget.download_button.isVisible()
    assert not widget.delete_button.isVisible()
    assert widget.cancel_download_button.isVisible()
    widget.set_download_progress(65, "Downloading uk_UA-ukrainian_tts-medium.onnx (1/2) — 29.1/63.2 MB")
    qtbot.wait(20)
    assert widget.progress_bar.value() == 65
    assert widget.status_label.isVisible()

    bar_geo = widget.progress_bar.geometry()
    cancel_geo = widget.cancel_download_button.geometry()
    status_geo = widget.status_label.geometry()
    assert bar_geo.right() <= cancel_geo.left()
    assert abs(bar_geo.center().y() - cancel_geo.center().y()) <= 8
    assert bar_geo.width() > cancel_geo.width()
    assert status_geo.top() >= bar_geo.bottom()

    with qtbot.waitSignal(widget.download_cancelled, timeout=1000):
        widget.cancel_download_button.click()
    assert not widget.is_downloading
    assert not widget.progress_bar.isVisible()
    assert widget.status_indicator.isVisible()
    assert not widget.status_label.isVisible()
    assert widget.status_indicator.text() == ""
    assert widget.indicator_state == "empty"

    # Download failure shows red ✗ indicator
    widget.start_download()
    widget.fail_download("Network timeout")
    assert not widget.is_valid
    assert widget.status_indicator.text() == "✗"
    assert widget.indicator_state == "error"
    assert "Network timeout" in widget.status_indicator.toolTip()

    # Empty dir is rejected with ✗ when report_missing_as_error=True
    empty_dir = tmp_path / "empty_weights"
    empty_dir.mkdir()
    assert widget.set_weights_dir(empty_dir) is False
    assert not widget.is_valid
    assert widget.status_indicator.text() == "✗"

    # Non-empty dir is accepted with green ✓ and no path displayed
    valid_dir = tmp_path / "valid_weights"
    valid_dir.mkdir()
    (valid_dir / "model.onnx").write_bytes(b"weights")
    assert widget.set_weights_dir(valid_dir) is True
    assert widget.is_valid
    assert widget.status_indicator.text() == "✓"
    assert widget.indicator_state == "success"
    assert not widget.status_label.isVisible()
    assert widget.delete_button.isVisible()


def test_metrics_dialog_escaped_ampersand_and_live_unload(qtbot) -> None:
    active_metrics = RuntimeMetrics(
        status="active",
        engine_id="piper",
        device="cpu",
        ram_rss_mb=245.5,
        vram_used_mb=0.0,
        active_workers=3,
        uptime_sec=42.0,
    )
    sys_resources = SystemResources(
        cpu_percent=18.5,
        cpu_cores_physical=8,
        cpu_cores_logical=16,
        cpu_freq_mhz=3200.0,
        load_avg_1m=1.25,
        cpu_temp_c=54.0,
        ram_used_gb=8.4,
        ram_total_gb=32.0,
        ram_available_gb=23.6,
        ram_percent=26.2,
        swap_used_gb=0.0,
        swap_total_gb=8.0,
        swap_percent=0.0,
        gpu_name="NVIDIA RTX A1000 6GB",
        gpu_util_percent=12.0,
        gpu_vram_used_mb=512.0,
        gpu_vram_total_mb=6144.0,
        gpu_temp_c=58.0,
        disk_free_gb=42.5,
        disk_total_gb=500.0,
        disk_percent=91.5,
    )
    dialog = LocalModelMetricsDialog(active_metrics, sys_resources)
    qtbot.addWidget(dialog)
    dialog.show()

    # Dialog must be enlarged to house runtime + live host resource telemetry
    assert dialog.minimumWidth() >= 580
    assert dialog.minimumHeight() >= 500

    # Literal ampersand MUST be escaped as && in QPushButton text.
    assert dialog.unload_button.text() == "Unload Model && Free Memory"
    assert dialog.unload_button.isVisible()
    assert dialog.unload_button.isEnabled()
    assert dialog.ram_value.text() == "245.5 MB"
    assert dialog.vram_value.text() == "0 MiB"
    assert dialog.workers_value.text() == "3"
    assert "18.5%" in dialog.sys_cpu_value.text()
    assert "8.4 / 32.0 GB" in dialog.sys_ram_value.text()
    assert "NVIDIA RTX A1000" in dialog.sys_gpu_value.text()
    assert "512 / 6144 MiB" in dialog.sys_gpu_vram_value.text()
    assert "42.5 GB free" in dialog.sys_disk_value.text()

    with qtbot.waitSignal(dialog.unload_requested, timeout=1000):
        dialog.unload_button.click()

    # When model is not active, Unload Model button MUST be hidden
    dialog.update_metrics(RuntimeMetrics(status="not_active"))
    assert dialog.status_value.text() == "Not active"
    assert dialog.ram_value.text() == "0.0 MB"
    assert dialog.vram_value.text() == "0 MiB"
    assert not dialog.unload_button.isVisible()

    # Unavailable system metrics must render cleanly as N/A
    dialog.update_system_resources(SystemResources())
    assert dialog.sys_cpu_value.text() == "N/A"
    assert dialog.sys_ram_value.text() == "N/A"
    assert "N/A" in dialog.sys_gpu_value.text()
    assert dialog.sys_gpu_vram_value.text() == "N/A"
    assert dialog.sys_disk_value.text() == "N/A"
    assert dialog.sys_temp_value.text() == "N/A"


def test_engine_requirements_dialog_renders_rows_and_note(qtbot) -> None:
    dialog = EngineRequirementsDialog(
        "Piper TTS — System Requirements",
        (("Compute", "CPU only"), ("RAM", "2 GB+ recommended")),
        note="Offline synthesis.",
    )
    qtbot.addWidget(dialog)
    dialog.show()
    assert dialog.windowTitle() == "Piper TTS — System Requirements"
    assert dialog.row_labels["Compute"].text() == "CPU only"
    assert dialog.note_label.isVisible()


def test_delete_weights_dialog_sizing_and_safe_default(qtbot) -> None:
    dialog = DeleteWeightsDialog("Piper TTS (Local CPU) (uk_UA-ukrainian_tts-medium)")
    qtbot.addWidget(dialog)
    dialog.show()
    qtbot.waitExposed(dialog)

    assert dialog.minimumWidth() >= 460
    assert dialog.width() >= 460
    assert dialog.cancel_button.isDefault()
    assert not dialog.delete_button.autoDefault()
    assert dialog.delete_button.property("variant") == "danger"
    assert "uk_UA-ukrainian_tts-medium" in dialog.target_value.text()


def test_cancel_job_dialog_safe_default_focus_and_polished_layout(qtbot) -> None:
    dialog = CancelJobDialog("long_audiobook_title_to_cancel")
    qtbot.addWidget(dialog)
    dialog.show()
    qtbot.waitExposed(dialog)

    assert dialog.minimumWidth() >= 460
    assert dialog.width() >= 460
    assert dialog.keep_button.isDefault()
    assert not dialog.cancel_job_button.autoDefault()
    assert dialog.cancel_job_button.property("variant") == "danger"
    assert "long_audiobook_title_to_cancel" in dialog.target_value.text()
    badges = [lbl for lbl in dialog.findChildren(QLabel) if lbl.objectName() == "dangerBadge"]
    assert len(badges) == 1
    assert badges[0].text() == "!"
    # Verify no unescaped single ampersand in any dialog button
    for btn in dialog.findChildren(QPushButton):
        cleaned = btn.text().replace("&&", "")
        assert "&" not in cleaned


def test_logs_dialog_empty_live_refresh_selectable_and_copyable(qtbot, tmp_path: Path) -> None:
    log_file = tmp_path / "read_aloud.jsonl"
    dialog = LogsDialog(log_file, refresh_interval_ms=500)
    qtbot.addWidget(dialog)
    dialog.show()
    qtbot.waitExposed(dialog)

    assert dialog.viewer.objectName() == "logsViewer"
    assert dialog.viewer.isReadOnly()
    flags = dialog.viewer.textInteractionFlags()
    assert flags & Qt.TextInteractionFlag.TextSelectableByMouse
    assert flags & Qt.TextInteractionFlag.TextSelectableByKeyboard
    assert dialog.viewer.toPlainText() == "No log entries yet."
    assert dialog._refresh_timer.isActive()

    log_file.write_text('{"level":"INFO","msg":"Job started"}\n', encoding="utf-8")
    dialog.refresh_button.click()
    assert "Job started" in dialog.viewer.toPlainText()

    dialog.copy_all_button.click()
    clipboard = QApplication.clipboard()
    assert clipboard is not None
    assert "Job started" in clipboard.text()

    dialog.close()
    qtbot.wait(20)
    assert not dialog._refresh_timer.isActive()


def test_queue_list_and_job_card_states(qtbot) -> None:
    queue = QueueListWidget()
    qtbot.addWidget(queue)
    queue.resize(620, 420)
    queue.show()

    assert queue.empty_label.isVisible()
    assert queue.list_widget.horizontalScrollBarPolicy() == Qt.ScrollBarPolicy.ScrollBarAlwaysOff

    queue.show_crash_recovered_banner(2)
    assert queue.recovery_banner.isVisible()
    assert "2 interrupted jobs" in queue.recovery_label.text()

    running_job = _sample_job("job-1", status=JobStatus.RUNNING)
    failed_job = _sample_job("job-2", status=JobStatus.FAILED, error_message="HTTP 403 Forbidden")
    queue.set_jobs([running_job, failed_job])

    assert not queue.empty_label.isVisible()
    assert queue.list_widget.count() == 2
    assert queue.list_widget.item(0).sizeHint() == JOB_CARD_ITEM_SIZE == QSize(0, 122)

    running_card: JobCardWidget | None = queue.card_for("job-1")
    failed_card: JobCardWidget | None = queue.card_for("job-2")
    assert running_card is not None
    assert failed_card is not None

    # Up/Down/Remove controls are removed; red X cancel_btn is always shown
    for removed_attr in ("move_up_btn", "move_down_btn", "remove_btn"):
        assert not hasattr(running_card, removed_attr)
        assert not hasattr(failed_card, removed_attr)

    assert running_card.property("running") == "true"
    assert running_card.chunk_counter.text() == "42/68"
    assert running_card.pause_resume_btn.objectName() == "cardPauseResumeBtn"
    assert running_card.pause_resume_btn.text() == ""
    assert not running_card.pause_resume_btn.icon().isNull()
    assert running_card.pause_resume_btn.property("cardAction") == "pause"
    assert running_card.pause_resume_btn.width() <= 40
    assert running_card.pause_resume_btn.geometry().right() < running_card.cancel_btn.geometry().left()
    assert running_card.cancel_btn.text() == "✕"
    assert running_card.cancel_btn.objectName() == "cardCancelBtn"
    assert running_card.cancel_btn.property("variant") == "danger"
    assert running_card.cancel_btn.isVisible()

    # Switching a card to PAUSED flips icon button to green Play/Resume action
    paused_job = Job(
        id="job-1",
        source_path=Path("/books/dune.txt"),
        source_name="dune.txt",
        output_name="dune",
        output_dir=Path("final"),
        export_format=ExportFormat.MP3,
        engine_snapshot=EngineSnapshot("piper", "Piper TTS (Local CPU)"),
        status=JobStatus.PAUSED,
        total_chunks=68,
        completed_chunks=42,
    )
    running_card.update_job(paused_job)
    assert running_card.pause_resume_btn.property("cardAction") == "resume"
    assert running_card.pause_resume_btn.accessibleName() == "Resume"
    assert not running_card.pause_resume_btn.icon().isNull()

    # Completed card hides pause/retry/error and keeps cancel_btn pinned to the right edge
    completed_job = Job(
        id="job-1",
        source_path=Path("/books/dune.txt"),
        source_name="dune.txt",
        output_name="dune",
        output_dir=Path("final"),
        export_format=ExportFormat.MP3,
        engine_snapshot=EngineSnapshot("piper", "Piper TTS (Local CPU)"),
        status=JobStatus.COMPLETED,
        total_chunks=68,
        completed_chunks=68,
    )
    running_card.resize(520, 98)
    running_card.show()
    qtbot.waitExposed(running_card)
    running_card.update_job(completed_job)
    qtbot.wait(20)
    assert not running_card.pause_resume_btn.isVisible()
    assert not running_card.retry_btn.isVisible()
    assert running_card.cancel_btn.isVisible()
    assert running_card.cancel_btn.geometry().right() >= running_card.width() - 20

    # Per-job ETA updates cleanly
    queue.update_etas({"job-1": "ETA ~1m 15s", "job-2": ""})
    assert running_card.eta_label.isVisible()
    assert running_card.eta_label.text() == "ETA ~1m 15s"
    assert not failed_card.eta_label.isVisible()

    assert failed_card.property("failed") == "true"
    assert failed_card.retry_btn.isVisible()
    assert failed_card.cancel_btn.isVisible()
    assert not failed_card.pause_resume_btn.isVisible()
