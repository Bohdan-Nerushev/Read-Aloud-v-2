"""Headless MainWindow geometry, responsiveness jitter, and visual regression tests."""

from __future__ import annotations

import os
import threading
import time
from pathlib import Path

import pytest
from PIL import Image, ImageChops
from PySide6.QtCore import QRect, Qt, QTimer
from PySide6.QtWidgets import QComboBox, QPushButton, QWidget

from read_aloud.domain.configs import ExportFormat
from read_aloud.domain.models import EngineSnapshot, Job, JobStatus, RuntimeMetrics
from read_aloud.ui.dialogs import CancelJobDialog, LocalModelMetricsDialog, LogsDialog
from read_aloud.ui.main_window import MainWindow
from read_aloud.ui.presenter import AppPresenter

pytestmark = pytest.mark.ui


def _populate_demo_state(window: MainWindow) -> None:
    window.set_source_file(Path("/home/user/Books/kobzar_shevchenko_complete_edition.txt"))
    window.select_engine("chatterbox")
    window.presenter.emit_metrics(
        RuntimeMetrics(
            status="active",
            engine_id="chatterbox",
            device="cuda",
            ram_rss_mb=1240.5,
            vram_used_mb=4120.0,
            active_workers=1,
            uptime_sec=63.4,
        )
    )
    window.presenter.emit_crash_recovered(1)
    window.presenter.emit_jobs_updated(
        [
            Job(
                id="01J00000000000000000000001",
                source_path=Path("/books/chapter_01.txt"),
                source_name="chapter_01.txt",
                output_name="kobzar_chapter_01",
                output_dir=Path("final"),
                export_format=ExportFormat.MP3,
                engine_snapshot=EngineSnapshot("chatterbox", "Chatterbox TTS (Local GPU/CPU)"),
                status=JobStatus.RUNNING,
                total_chunks=68,
                completed_chunks=42,
            ),
            Job(
                id="01J00000000000000000000002",
                source_path=Path("/books/chapter_02.txt"),
                source_name="chapter_02.txt",
                output_name="kobzar_chapter_02",
                output_dir=Path("final"),
                export_format=ExportFormat.WAV,
                engine_snapshot=EngineSnapshot("piper", "Piper TTS (Local CPU)"),
                status=JobStatus.PAUSED,
                total_chunks=50,
                completed_chunks=15,
            ),
            Job(
                id="01J00000000000000000000003",
                source_path=Path("/books/chapter_03.txt"),
                source_name="chapter_03.txt",
                output_name="kobzar_chapter_03",
                output_dir=Path("final"),
                export_format=ExportFormat.MP3,
                engine_snapshot=EngineSnapshot("edge", "Edge TTS (Online)"),
                status=JobStatus.FAILED,
                total_chunks=30,
                completed_chunks=4,
                error_message="HTTP 403: Update edge-tts package",
            ),
        ]
    )


def _assert_siblings_non_overlapping(container: QWidget, widgets: list[QWidget]) -> None:
    rects: list[tuple[str, QRect]] = []
    for w in widgets:
        if not w.isVisible():
            continue
        top_left = w.mapTo(container, w.rect().topLeft())
        rect = QRect(top_left, w.size())
        assert rect.width() > 0 and rect.height() > 0, f"Collapsed widget: {w}"
        rects.append((w.objectName() or w.__class__.__name__, rect))

    for i in range(len(rects)):
        name_a, rect_a = rects[i]
        for j in range(i + 1, len(rects)):
            name_b, rect_b = rects[j]
            assert not rect_a.intersects(rect_b), (
                f"Overlap detected between {name_a} ({rect_a}) and {name_b} ({rect_b})"
            )


def _image_diff_percent(path_a: Path, path_b: Path) -> float:
    img_a = Image.open(path_a).convert("RGB")
    img_b = Image.open(path_b).convert("RGB")
    assert img_a.size == img_b.size
    diff = ImageChops.difference(img_a, img_b)
    pixels = diff.get_flattened_data()
    changed = sum(1 for r, g, b in pixels if (r or g or b))
    total = img_a.width * img_a.height
    return (changed / total) * 100.0


@pytest.mark.parametrize(("width", "height"), [(1380, 860), (1080, 700)])
def test_main_window_layout_geometry_no_clipping_and_visual_regression(
    qtbot, tmp_path: Path, width: int, height: int
) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    _populate_demo_state(window)
    window.resize(width, height)
    window.show()
    qtbot.waitExposed(window)
    qtbot.wait(50)

    # Minimum size and splitter checks
    assert window.minimumSize().width() >= 920
    assert window.minimumSize().height() == 700
    assert window.width() >= width
    assert window.height() >= height

    # Pinned footer CTA MUST be outside QScrollArea and fully visible inside viewport
    assert not window.inspector_scroll.isAncestorOf(window.inspector_footer)
    assert window.add_to_queue_btn.isVisible()
    cta_rect = QRect(
        window.add_to_queue_btn.mapTo(window, window.add_to_queue_btn.rect().topLeft()),
        window.add_to_queue_btn.size(),
    )
    assert window.rect().contains(cta_rect), f"Footer CTA clipped at {width}x{height}: {cta_rect}"

    # Header controls must not overlap and must fit inside header bar
    _assert_siblings_non_overlapping(
        window.header_bar,
        [window.global_pause_btn, window.logs_btn, window.model_status_pill],
    )

    # Input file button must appear AFTER the file path label (matching Output dir row)
    file_label_x = window.active_file_label.mapTo(window, window.active_file_label.rect().topLeft()).x()
    select_btn_x = window.select_file_btn.mapTo(window, window.select_file_btn.rect().topLeft()).x()
    assert file_label_x < select_btn_x, "Select TXT button must be placed after the file path"

    # Export format dropdown must display clean format names without technical suffixes
    format_items = [window.format_combo.itemText(i) for i in range(window.format_combo.count())]
    assert format_items == ["MP3", "WAV"]

    # All combo boxes must use AdjustToMinimumContentsLengthWithIcon, bounded popup, and scrollbar
    for combo in window.findChildren(QComboBox):
        assert (
            combo.sizeAdjustPolicy()
            == QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        assert combo.maxVisibleItems() == 10
        assert combo.view().verticalScrollBarPolicy() == Qt.ScrollBarPolicy.ScrollBarAsNeeded

    # No unescaped single ampersand in any QPushButton
    for btn in window.findChildren(QPushButton):
        cleaned = btn.text().replace("&&", "")
        assert "&" not in cleaned, f"Unescaped mnemonic in button: {btn.text()!r}"

    # Capture screenshot via widget.grab().save(...) and verify deterministic render (<= 0.5% diff)
    shot_1 = tmp_path / f"main_window_{width}x{height}_a.png"
    shot_2 = tmp_path / f"main_window_{width}x{height}_b.png"
    assert window.grab().save(str(shot_1))
    assert window.grab().save(str(shot_2))
    assert shot_1.stat().st_size > 1000
    assert _image_diff_percent(shot_1, shot_2) <= 0.5

    # Optionally export screenshots to artifact directory when requested
    export_dir = os.environ.get("READ_ALOUD_SCREENSHOT_DIR")
    if export_dir:
        out_path = Path(export_dir) / f"main_window_{width}x{height}.png"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        assert window.grab().save(str(out_path))


def test_dialogs_render_cleanly_without_overlap(qtbot, tmp_path: Path) -> None:
    metrics_dialog = LocalModelMetricsDialog(
        RuntimeMetrics(
            status="active",
            engine_id="chatterbox",
            device="cuda",
            ram_rss_mb=1024.0,
            vram_used_mb=3900.0,
            active_workers=1,
            uptime_sec=12.5,
        )
    )
    qtbot.addWidget(metrics_dialog)
    metrics_dialog.show()
    qtbot.waitExposed(metrics_dialog)
    _assert_siblings_non_overlapping(
        metrics_dialog,
        [metrics_dialog.unload_button, metrics_dialog.close_button],
    )
    assert metrics_dialog.grab().save(str(tmp_path / "metrics_dialog.png"))

    cancel_dialog = CancelJobDialog("kobzar_chapter_01")
    qtbot.addWidget(cancel_dialog)
    cancel_dialog.show()
    qtbot.waitExposed(cancel_dialog)
    _assert_siblings_non_overlapping(
        cancel_dialog,
        [cancel_dialog.keep_button, cancel_dialog.cancel_job_button],
    )
    assert cancel_dialog.grab().save(str(tmp_path / "cancel_dialog.png"))


def test_ui_event_loop_jitter_under_50ms_during_background_queued_updates(qtbot) -> None:
    presenter = AppPresenter()
    window = MainWindow(presenter=presenter)
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)

    interval_ms = 20
    timestamps: list[float] = []
    timer = QTimer()
    timer.setInterval(interval_ms)
    timer.timeout.connect(lambda: timestamps.append(time.perf_counter()))
    timer.start()

    done = threading.Event()

    def background_emitter() -> None:
        for i in range(1, 21):
            presenter.emit_metrics(
                RuntimeMetrics(
                    status="active",
                    engine_id="piper",
                    device="cpu",
                    ram_rss_mb=150.0 + i,
                    vram_used_mb=0.0,
                    active_workers=2,
                    uptime_sec=float(i),
                )
            )
            time.sleep(0.01)
        done.set()

    worker = threading.Thread(target=background_emitter, daemon=True)
    worker.start()
    qtbot.waitUntil(done.is_set, timeout=3000)
    qtbot.wait(60)
    timer.stop()
    worker.join(timeout=1.0)

    assert len(timestamps) >= 5
    max_jitter_ms = max(
        abs((timestamps[i] - timestamps[i - 1]) * 1000.0 - interval_ms)
        for i in range(1, len(timestamps))
    )
    assert max_jitter_ms < 50.0, f"Event loop jitter too high: {max_jitter_ms:.2f} ms"
    assert window.model_status_pill.is_active


def test_main_entrypoint_bootstraps_window_cleanly(tmp_path: Path) -> None:
    """Verify read_aloud.main.main() wires UI registry, presenter, and MainWindow without error."""
    import os
    import subprocess
    import sys

    env = os.environ.copy()
    env["QT_QPA_PLATFORM"] = "offscreen"
    env["XDG_CONFIG_HOME"] = str(tmp_path / "config")
    env["XDG_STATE_HOME"] = str(tmp_path / "state")
    env["XDG_DATA_HOME"] = str(tmp_path / "data")
    env["XDG_CACHE_HOME"] = str(tmp_path / "cache")
    env["XDG_RUNTIME_DIR"] = str(tmp_path / "runtime")
    (tmp_path / "runtime").mkdir(parents=True, exist_ok=True)

    code = (
        "from PySide6.QtCore import QTimer; "
        "from PySide6.QtWidgets import QApplication; "
        "import read_aloud.main as app_main; "
        "orig_exec = QApplication.exec; "
        "QApplication.exec = staticmethod(lambda: (QTimer.singleShot(50, QApplication.quit), orig_exec())[1]); "
        "raise SystemExit(app_main.main([]))"
    )
    result = subprocess.run(
        [sys.executable, "-c", code],
        env=env,
        text=True,
        capture_output=True,
        timeout=15,
        check=False,
    )
    assert result.returncode == 0, f"stderr:\n{result.stderr}\nstdout:\n{result.stdout}"


def test_pause_all_visibility_tracks_active_jobs(qtbot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)

    # Hidden initially when there are no jobs
    assert not window.global_pause_btn.isVisible()

    # Visible when there is an active job (QUEUED / RUNNING / PAUSED)
    active_job = Job(
        id="01J00000000000000000000101",
        source_path=Path("/books/ch1.txt"),
        source_name="ch1.txt",
        output_name="ch1",
        output_dir=Path("final"),
        export_format=ExportFormat.MP3,
        engine_snapshot=EngineSnapshot("piper", "Piper TTS (Local CPU)"),
        status=JobStatus.RUNNING,
        total_chunks=10,
        completed_chunks=3,
    )
    window.presenter.emit_jobs_updated([active_job])
    qtbot.wait(30)
    assert window.global_pause_btn.isVisible()

    # Clicking Pause All toggles to Resume All and keeps button visible while paused
    window.global_pause_btn.click()
    qtbot.wait(30)
    assert window.global_pause_btn.text() == "Resume All"
    assert window.global_pause_btn.isVisible()

    # Once all jobs finish (COMPLETED / CANCELLED / FAILED), button hides and resets text
    completed_job = Job(
        id=active_job.id,
        source_path=active_job.source_path,
        source_name=active_job.source_name,
        output_name=active_job.output_name,
        output_dir=active_job.output_dir,
        export_format=active_job.export_format,
        engine_snapshot=active_job.engine_snapshot,
        status=JobStatus.COMPLETED,
        total_chunks=10,
        completed_chunks=10,
    )
    window.presenter.emit_job_updated(completed_job)
    qtbot.wait(30)
    assert not window.global_pause_btn.isVisible()
    assert window.global_pause_btn.text() == "Pause All"


def test_local_model_pill_and_info_button_visibility_per_engine(qtbot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)

    # Piper: Local Model pill (with gear icon) and info button visible
    window.select_engine("piper")
    assert window.model_status_pill.isVisible()
    assert not window.model_status_pill.icon().isNull()
    assert window.engine_info_btn.isVisible()
    piper_dialog = window.open_requirements_dialog()
    assert piper_dialog is not None
    assert "Piper" in piper_dialog.windowTitle()
    piper_dialog.close()

    # Chatterbox: Local Model pill and info button visible with Chatterbox-specific text
    window.select_engine("chatterbox")
    assert window.model_status_pill.isVisible()
    assert window.engine_info_btn.isVisible()
    chatterbox_dialog = window.open_requirements_dialog()
    assert chatterbox_dialog is not None
    assert "Chatterbox" in chatterbox_dialog.windowTitle()
    chatterbox_dialog.close()

    # Edge (online): both Local Model pill and info button hidden
    window.select_engine("edge")
    assert not window.model_status_pill.isVisible()
    assert not window.engine_info_btn.isVisible()
    assert window.open_requirements_dialog() is None


@pytest.mark.parametrize(("width", "height"), [(1280, 800), (900, 650)])
def test_weights_download_layout_no_overlap_or_clipping(
    qtbot, width: int, height: int
) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.resize(width, height)
    window.show()
    qtbot.waitExposed(window)

    window.select_engine("piper")
    panel = window.current_engine_panel()
    assert panel is not None
    weights_widget = getattr(panel, "weights_widget")
    weights_widget.start_download()
    weights_widget.set_download_progress(
        46,
        "Downloading uk_UA-ukrainian_tts-medium.onnx (1/2) — 29.1/63.2 MB",
    )
    qtbot.wait(50)

    # Only Cancel button is visible during download (Download & Delete hidden)
    assert not weights_widget.download_button.isVisible()
    assert not weights_widget.delete_button.isVisible()
    assert not weights_widget.status_indicator.isVisible()
    assert weights_widget.cancel_download_button.isVisible()
    assert weights_widget.progress_bar.isVisible()
    assert weights_widget.status_label.isVisible()

    # Progress bar must sit on the same horizontal row left of Cancel and expand wide
    bar_geo = weights_widget.progress_bar.geometry()
    cancel_geo = weights_widget.cancel_download_button.geometry()
    assert bar_geo.right() <= cancel_geo.left()
    assert abs(bar_geo.center().y() - cancel_geo.center().y()) <= 8
    assert bar_geo.width() > cancel_geo.width()

    # No overlap between widgets inside HybridWeightsWidget
    _assert_siblings_non_overlapping(
        weights_widget,
        [
            weights_widget.status_indicator,
            weights_widget.cancel_download_button,
            weights_widget.progress_bar,
            weights_widget.status_label,
        ],
    )

    # Status detail label must NOT overlap or be clipped by pinned Add to Queue footer
    detail_rect = QRect(
        weights_widget.status_label.mapTo(window, weights_widget.status_label.rect().topLeft()),
        weights_widget.status_label.size(),
    )
    footer_rect = QRect(
        window.inspector_footer.mapTo(window, window.inspector_footer.rect().topLeft()),
        window.inspector_footer.size(),
    )
    assert not detail_rect.intersects(footer_rect), (
        f"Download detail clipped by footer at {width}x{height}: {detail_rect} vs {footer_rect}"
    )


def test_popup_dialogs_are_single_instance_and_raised_on_repeat_click(qtbot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)

    # Local Model metrics dialog: repeated clicks reuse single instance
    window.select_engine("piper")
    m1 = window.open_metrics_dialog()
    m2 = window.open_metrics_dialog()
    assert m1 is m2
    assert len(window.findChildren(LocalModelMetricsDialog)) == 1
    m1.close()
    qtbot.wait(20)
    assert window._metrics_dialog is None

    # Engine requirements dialog: repeated clicks reuse single instance and update on engine switch
    r1 = window.open_requirements_dialog()
    r2 = window.open_requirements_dialog()
    assert r1 is not None
    assert r1 is r2
    assert "Piper" in r1.windowTitle()

    window.select_engine("chatterbox")
    r3 = window.open_requirements_dialog()
    assert r3 is r1
    assert "Chatterbox" in r3.windowTitle()
    r1.close()
    qtbot.wait(20)
    assert window._requirements_dialog is None

    # Logs dialog: repeated clicks reuse single instance
    l1 = window.open_logs_dialog()
    l2 = window.open_logs_dialog()
    assert l1 is l2
    assert len(window.findChildren(LogsDialog)) == 1
    l1.close()
    qtbot.wait(20)
    assert window._logs_dialog is None


def test_red_x_cancel_flow_eta_display_and_orchestrator_wake(
    qtbot, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    class FakeOrchestrator:
        def __init__(self) -> None:
            self.wake_calls = 0
            self.cancelled: list[tuple[str, bool]] = []

        def wake(self) -> None:
            self.wake_calls += 1

        def cancel_job(self, job_id: str, *, delete_record: bool = False) -> None:
            self.cancelled.append((job_id, delete_record))

    orch = FakeOrchestrator()
    log_path = tmp_path / "app.jsonl"
    presenter = AppPresenter(orchestrator=orch, log_file=log_path)
    window = MainWindow(presenter=presenter)
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)

    assert presenter.log_file == log_path

    running_job = Job(
        id="job-run-1",
        source_path=Path("/books/a.txt"),
        source_name="a.txt",
        output_name="book_a",
        output_dir=Path("final"),
        export_format=ExportFormat.MP3,
        engine_snapshot=EngineSnapshot("piper", "Piper TTS (Local CPU)"),
        status=JobStatus.RUNNING,
        total_chunks=40,
        completed_chunks=10,
    )
    completed_job = Job(
        id="job-done-2",
        source_path=Path("/books/b.txt"),
        source_name="b.txt",
        output_name="book_b",
        output_dir=Path("final"),
        export_format=ExportFormat.MP3,
        engine_snapshot=EngineSnapshot("piper", "Piper TTS (Local CPU)"),
        status=JobStatus.COMPLETED,
        total_chunks=20,
        completed_chunks=20,
    )
    presenter.emit_jobs_updated([running_job, completed_job])
    qtbot.wait(40)

    # Queue count shows total ETA and running card shows per-job ETA
    assert "2 jobs" in window.queue_count_label.text()
    assert "Est." in window.queue_count_label.text()
    run_card = window.queue_list.card_for("job-run-1")
    done_card = window.queue_list.card_for("job-done-2")
    assert run_card is not None and done_card is not None
    assert run_card.eta_label.isVisible()
    assert "ETA" in run_card.eta_label.text()
    assert not done_card.eta_label.isVisible()

    # Clicking red X on terminal job removes it directly without confirmation dialog
    dialog_shown = {"count": 0}

    def _fake_exec(self: CancelJobDialog) -> int:
        dialog_shown["count"] += 1
        return int(CancelJobDialog.DialogCode.Accepted)

    monkeypatch.setattr(CancelJobDialog, "exec", _fake_exec)

    done_card.cancel_btn.click()
    qtbot.wait(40)
    assert dialog_shown["count"] == 0
    assert window.queue_list.card_for("job-done-2") is None

    # Clicking red X on active job and rejecting ("Keep Job") keeps job intact without cancelling
    def _reject_exec(self: CancelJobDialog) -> int:
        dialog_shown["count"] += 1
        return int(CancelJobDialog.DialogCode.Rejected)

    monkeypatch.setattr(CancelJobDialog, "exec", _reject_exec)
    run_card = window.queue_list.card_for("job-run-1")
    assert run_card is not None
    run_card.cancel_btn.click()
    qtbot.wait(40)
    assert dialog_shown["count"] == 1
    assert orch.cancelled == []
    assert window.queue_list.card_for("job-run-1") is not None

    # Clicking red X on active job and accepting opens CancelJobDialog and invokes orchestrator cancel_job(delete_record=True)
    monkeypatch.setattr(CancelJobDialog, "exec", _fake_exec)
    run_card = window.queue_list.card_for("job-run-1")
    assert run_card is not None
    run_card.cancel_btn.click()
    qtbot.wait(40)
    assert dialog_shown["count"] == 2
    assert orch.cancelled == [("job-run-1", True)]

    # Enqueue wakes orchestrator
    presenter.enqueue(
        source_path=Path("/books/c.txt"),
        output_name="book_c",
        output_dir=Path("final"),
        export_format=ExportFormat.MP3,
        engine_snapshot=EngineSnapshot("piper", "Piper TTS (Local CPU)"),
    )
    assert orch.wake_calls >= 1


def test_select_labels_default_desktop_dir_and_splitter_no_clipping(qtbot, tmp_path: Path) -> None:
    expected_desktop = tmp_path / "Schreibtisch"
    expected_desktop.mkdir(parents=True, exist_ok=True)
    window = MainWindow(default_output_dir=expected_desktop)
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)

    # All picker buttons display concise "Select" text
    assert window.select_file_btn.text() == "Select"
    assert window.output_dir_btn.text() == "Select"
    window.select_engine("chatterbox")
    chatterbox_panel = window.current_engine_panel()
    assert chatterbox_panel is not None
    assert chatterbox_panel.ref_browse_btn.text() == "Select"  # type: ignore[attr-defined]

    # Default output dir matches resolved Desktop directory
    assert window._output_dir == expected_desktop
    assert window.output_dir_label.full_text() == f"{expected_desktop.as_posix()}/"

    # Splitter drag left & right never clips inspector controls or crushes queue pane
    window.select_engine("piper")
    window.splitter.setSizes([100, 1180])
    qtbot.wait(30)
    assert window.inspector_pane.width() >= 420
    assert (
        window.select_file_btn.mapTo(window.inspector_pane, window.select_file_btn.rect().bottomRight()).x()
        <= window.inspector_pane.rect().right()
    )
    assert (
        window.output_dir_btn.mapTo(window.inspector_pane, window.output_dir_btn.rect().bottomRight()).x()
        <= window.inspector_pane.rect().right()
    )

    window.presenter.emit_jobs_updated(
        [
            Job(
                id="job-split-check",
                source_path=expected_desktop / "book.txt",
                source_name="book.txt",
                output_name="book",
                output_dir=expected_desktop,
                export_format=ExportFormat.MP3,
                engine_snapshot=EngineSnapshot("piper", "Piper TTS (Local CPU)"),
                status=JobStatus.RUNNING,
                total_chunks=100,
                completed_chunks=50,
            )
        ]
    )
    qtbot.wait(30)

    window.splitter.setSizes([1180, 100])
    qtbot.wait(30)
    assert window.queue_pane.width() >= 460
    card = window.queue_list.card_for("job-split-check")
    assert card is not None
    assert (
        card.cancel_btn.mapTo(window.queue_pane, card.cancel_btn.rect().bottomRight()).x()
        <= window.queue_pane.rect().right()
    )


def test_single_click_pause_and_in_place_updates_during_rapid_progress(
    qtbot, tmp_path: Path
) -> None:
    """Rapid job_progress events must update cards in-place and honour first Pause / Pause All click."""
    from read_aloud.application.event_bus import EventBus

    bus = EventBus()

    class _FakeQueueSvc:
        def __init__(self, jobs: list[Job]) -> None:
            self._jobs = jobs

        def list_jobs(self) -> list[Job]:
            return list(self._jobs)

    class _FakeOrchestrator:
        def __init__(self, jobs: list[Job]) -> None:
            self._jobs = jobs
            self._pause_requested: set[str] = set()
            self._global_paused = False
            self.pause_calls = 0
            self.resume_calls = 0

        @property
        def is_globally_paused(self) -> bool:
            return self._global_paused

        def is_pause_requested(self, job_id: str) -> bool:
            return job_id in self._pause_requested

        def pause_job(self, job_id: str) -> None:
            self.pause_calls += 1
            self._pause_requested.add(job_id)

        def resume_job(self, job_id: str) -> None:
            self.resume_calls += 1
            self._pause_requested.discard(job_id)
            for j in self._jobs:
                if j.id == job_id:
                    j.status = JobStatus.QUEUED

        def pause_all(self) -> None:
            self._global_paused = True

        def resume_all(self) -> None:
            self._global_paused = False
            self._pause_requested.clear()

        def wake(self) -> None:
            pass

    running_job = Job(
        id="job-rapid-1",
        source_path=tmp_path / "book.txt",
        source_name="book.txt",
        output_name="rapid_book",
        output_dir=tmp_path,
        export_format=ExportFormat.MP3,
        engine_snapshot=EngineSnapshot("piper", "Piper TTS (Local CPU)", {"workers": 4}),
        status=JobStatus.RUNNING,
        total_chunks=100,
        completed_chunks=10,
    )
    jobs_store = [running_job]
    orch = _FakeOrchestrator(jobs_store)
    presenter = AppPresenter(
        event_bus=bus,
        orchestrator=orch,
        queue_service=_FakeQueueSvc(jobs_store),
        default_output_dir=tmp_path,
    )
    window = MainWindow(presenter=presenter, default_output_dir=tmp_path)
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)
    presenter.refresh_jobs()
    qtbot.wait(30)

    card_before = window.queue_list.card_for("job-rapid-1")
    assert card_before is not None
    pause_btn_before = card_before.pause_resume_btn
    cancel_btn_before = card_before.cancel_btn

    # Rapid progress events must NOT recreate the card or buttons
    bus.publish("job_progress", {"job_id": "job-rapid-1", "completed_chunks": 15, "total_chunks": 100})
    qtbot.wait(20)
    card_after = window.queue_list.card_for("job-rapid-1")
    assert card_after is card_before
    assert card_after.pause_resume_btn is pause_btn_before
    assert card_after.cancel_btn is cancel_btn_before
    assert card_after.chunk_counter.text() == "15/100"

    # Single click on Pause must register immediately even before orchestrator flips DB status
    card_after.pause_resume_btn.click()
    qtbot.wait(20)
    assert orch.pause_calls == 1
    assert card_after.status_badge.text() == "Pausing..."
    assert not card_after.pause_resume_btn.isEnabled()

    # Subsequent progress update while worker finishes current chunk keeps card intact & pausing
    bus.publish("job_progress", {"job_id": "job-rapid-1", "completed_chunks": 16, "total_chunks": 100})
    qtbot.wait(20)
    assert window.queue_list.card_for("job-rapid-1") is card_before
    assert card_after.status_badge.text() == "Pausing..."

    # Single click on Pause All stays "Resume All" even when job_progress arrives while RUNNING
    window.global_pause_btn.click()
    qtbot.wait(20)
    assert window.global_pause_btn.text() == "Resume All"
    bus.publish("job_progress", {"job_id": "job-rapid-1", "completed_chunks": 17, "total_chunks": 100})
    qtbot.wait(20)
    assert window.global_pause_btn.text() == "Resume All"

    # Once orchestrator marks job PAUSED, card flips to enabled green Resume and works in 1 click
    running_job.status = JobStatus.PAUSED
    presenter.refresh_jobs()
    qtbot.wait(20)
    assert card_after.pause_resume_btn.isEnabled()
    assert card_after.pause_resume_btn.property("cardAction") == "resume"
    card_after.pause_resume_btn.click()
    qtbot.wait(20)
    assert orch.resume_calls == 1


def test_mouse_wheel_never_changes_settings_but_dropdown_click_works(qtbot) -> None:
    """Mouse wheel over any QComboBox/QSpinBox/QDoubleSpinBox must not alter its value."""
    from PySide6.QtCore import QPoint, QPointF
    from PySide6.QtGui import QWheelEvent
    from PySide6.QtWidgets import QAbstractSpinBox, QApplication

    window = MainWindow()
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)

    def _send_wheel(widget: QWidget) -> None:
        center = QPointF(widget.rect().center())
        global_pos = QPointF(widget.mapToGlobal(widget.rect().center()))
        event = QWheelEvent(
            center,
            global_pos,
            QPoint(0, 0),
            QPoint(0, -120),
            Qt.MouseButton.NoButton,
            Qt.KeyboardModifier.NoModifier,
            Qt.ScrollPhase.NoScrollPhase,
            False,
        )
        QApplication.sendEvent(widget, event)
        qtbot.wait(10)

    # Check MainWindow-level combos (Format, Engine) and every engine panel's controls
    for engine_id in ("piper", "edge", "chatterbox"):
        assert window.select_engine(engine_id)
        qtbot.wait(10)
        for combo in window.inspector_pane.findChildren(QComboBox):
            if combo.count() < 2:
                continue
            before_idx = combo.currentIndex()
            combo.setFocus()
            _send_wheel(combo)
            assert combo.currentIndex() == before_idx, (
                f"Wheel changed combo '{combo}' in engine '{engine_id}'"
            )

        for spin in window.inspector_pane.findChildren(QAbstractSpinBox):
            before_val = spin.value()
            spin.setFocus()
            _send_wheel(spin)
            assert spin.value() == before_val, (
                f"Wheel changed spin '{spin}' in engine '{engine_id}'"
            )

    # Selecting via dropdown popup click still works normally
    window.select_engine("piper")
    assert window.format_combo.count() >= 2
    target_idx = 1 if window.format_combo.currentIndex() == 0 else 0
    window.format_combo.showPopup()
    qtbot.wait(20)
    view = window.format_combo.view()
    item_rect = view.visualRect(window.format_combo.model().index(target_idx, 0))
    qtbot.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, pos=item_rect.center())
    qtbot.wait(20)
    assert window.format_combo.currentIndex() == target_idx


def test_header_displays_app_logo_before_title(qtbot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)

    assert window.app_logo_label.isVisible()
    pixmap = window.app_logo_label.pixmap()
    assert not pixmap.isNull()
    assert pixmap.width() > 0
    assert pixmap.height() > 0
