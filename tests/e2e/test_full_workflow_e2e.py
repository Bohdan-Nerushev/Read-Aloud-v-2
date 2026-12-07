"""Full end-to-end workflow test: download real English Piper weights, synthesize via UI,
exercise Pause/Resume/Pause All/Resume All/Cancel buttons, verify final audio, and clean up.
"""

from __future__ import annotations

import asyncio
import json
import shutil
import subprocess
import threading
import time
from pathlib import Path
from typing import Any

import pytest
from PySide6.QtWidgets import QApplication, QDialog

from read_aloud.domain.models import JobStatus
from read_aloud.infrastructure.xdg import XdgPaths
from read_aloud.main import build_container
from read_aloud.ui.dialogs.cancel_dialog import CancelJobDialog
from read_aloud.ui.engine_panels.registry import create_default_registry
from read_aloud.ui.main_window import MainWindow
from read_aloud.ui.presenter import AppPresenter

pytestmark = pytest.mark.e2e


def _wait_until(predicate: Any, *, timeout: float = 120.0, interval: float = 0.05) -> None:
    """Pump Qt events while polling predicate until True or timeout."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        QApplication.processEvents()
        if predicate():
            return
        time.sleep(interval)
    QApplication.processEvents()
    assert predicate(), f"Condition timed out after {timeout:.1f}s"


def _ffprobe_info(media_path: Path) -> dict[str, Any]:
    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration,format_name:stream=codec_name,channels,sample_rate",
            "-of",
            "json",
            str(media_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


def test_e2e_full_real_piper_download_pause_resume_cancel_and_cleanup(
    qtbot, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Exercise full UI + orchestrator + real Piper workflow in an isolated tmp_path sandbox."""
    piper_python = XdgPaths.resolve().runtimes_dir / "piper" / "venv" / "bin" / "python"
    assert piper_python.is_file(), f"Piper runtime not found at {piper_python}"
    assert shutil.which("ffprobe"), "ffprobe is required for final audio verification"
    assert shutil.which("ffmpeg"), "ffmpeg is required for final audio export"

    # Build isolated XDG paths inside tmp_path so project & user dirs stay clean.
    sandbox_paths = XdgPaths(
        config_dir=tmp_path / "config",
        state_dir=tmp_path / "state",
        data_dir=tmp_path / "data",
        cache_dir=tmp_path / "cache",
        runtime_lock_file=tmp_path / "app.lock",
        default_output_dir=tmp_path / "final",
    )
    container = build_container(paths=sandbox_paths, register_shutdown_hooks=False)

    presenter = AppPresenter(
        event_bus=container.event_bus,
        orchestrator=container.orchestrator,
        queue_service=container.queue_service,
        import_use_case=container.import_use_case,
        enqueue_use_case=container.enqueue_use_case,
        control_use_case=container.control_use_case,
        reorder_use_case=container.reorder_use_case,
        model_downloader=container.model_downloader,
        monitor=container.monitor,
        log_file=sandbox_paths.log_file,
        default_output_dir=sandbox_paths.default_output_dir,
    )
    window = MainWindow(
        presenter=presenter,
        registry=create_default_registry(),
        default_output_dir=sandbox_paths.default_output_dir,
    )
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)

    # Create a small multi-paragraph English text file (enough chunks to pause mid-run).
    sample_txt = tmp_path / "sample_en.txt"
    paragraph = (
        "The quick brown fox jumps over the lazy dog in the quiet morning forest. "
        "Clear speech synthesis turns written chapters into natural spoken audio files. "
        "Every sentence is processed cleanly so pausing and resuming preserves progress. "
        "Automated end-to-end checks verify the complete workflow from start to finish."
    )
    sample_txt.write_text("\n\n".join([paragraph] * 4), encoding="utf-8")

    # Configure Piper with lightweight English voice (en_US-danny-low).
    assert window.select_engine("piper")
    piper_panel = window.current_engine_panel()
    assert piper_panel is not None
    lang_idx = piper_panel.language_combo.findData("en")  # type: ignore[attr-defined]
    assert lang_idx >= 0
    piper_panel.language_combo.setCurrentIndex(lang_idx)  # type: ignore[attr-defined]
    voice_idx = piper_panel.voice_combo.findData("en_US-danny-low")  # type: ignore[attr-defined]
    assert voice_idx >= 0
    piper_panel.voice_combo.setCurrentIndex(voice_idx)  # type: ignore[attr-defined]

    # 1. Download real Piper weights into isolated tmp_path/data/models/piper.
    weights_widget = piper_panel.weights_widget  # type: ignore[attr-defined]
    assert weights_widget.download_button.isVisible()
    weights_widget.download_button.click()

    _wait_until(
        lambda: weights_widget.delete_button.isVisible() and not weights_widget.download_button.isVisible(),
        timeout=120.0,
    )
    onnx_path = sandbox_paths.models_dir / "piper" / "en_US-danny-low.onnx"
    json_path = sandbox_paths.models_dir / "piper" / "en_US-danny-low.onnx.json"
    assert onnx_path.is_file() and onnx_path.stat().st_size > 1_000_000
    assert json_path.is_file() and json_path.stat().st_size > 100

    # 2. Enqueue two jobs via the UI form.
    window.set_source_file(sample_txt)
    window.output_name_edit.setText("e2e_en_main")
    window.add_to_queue_btn.click()
    assert not window.validation_label.isVisible(), f"Validation error: {window.validation_label.text()}"

    window.set_source_file(sample_txt)
    window.output_name_edit.setText("e2e_en_cancel")
    window.add_to_queue_btn.click()
    assert not window.validation_label.isVisible(), f"Validation error: {window.validation_label.text()}"

    _wait_until(lambda: len(presenter.jobs) == 2, timeout=5.0)
    main_job_id = presenter.jobs[0].id
    cancel_job_id = presenter.jobs[1].id

    # 3. Start orchestrator background runner (matching production main.py).
    container.orchestrator.start_background_runner()

    final_mp3 = sandbox_paths.default_output_dir / "e2e_en_main.mp3"
    try:
        # Wait for Job 1 to start running.
        _wait_until(
            lambda: (j := presenter._find_job(main_job_id)) is not None and j.status == JobStatus.RUNNING,
            timeout=30.0,
        )

        # 4. Click per-card Pause button and verify PAUSED state.
        card1 = window.queue_list.card_for(main_job_id)
        assert card1 is not None
        card1.pause_resume_btn.click()
        _wait_until(
            lambda: (
                (j := presenter._find_job(main_job_id)) is not None
                and j.status == JobStatus.PAUSED
                and (c := window.queue_list.card_for(main_job_id)) is not None
                and c.pause_resume_btn.property("cardAction") == "resume"
            ),
            timeout=20.0,
        )

        # 5. Click red X Cancel on Job 2, confirm rounded CancelJobDialog, and verify cleanup.
        dialog_seen = {"rounded_surface": False}
        original_exec = CancelJobDialog.exec

        def _accept_cancel_dialog(dlg: CancelJobDialog) -> int:
            dialog_seen["rounded_surface"] = dlg.findChild(type(dlg._surface), "dialogSurface") is not None
            dlg.accept()
            return int(QDialog.DialogCode.Accepted)

        monkeypatch.setattr(CancelJobDialog, "exec", _accept_cancel_dialog)
        card2 = window.queue_list.card_for(cancel_job_id)
        assert card2 is not None
        card2.cancel_btn.click()
        monkeypatch.setattr(CancelJobDialog, "exec", original_exec)

        assert dialog_seen["rounded_surface"] is True
        _wait_until(
            lambda: (
                presenter._find_job(cancel_job_id) is None
                and window.queue_list.card_for(cancel_job_id) is None
            ),
            timeout=15.0,
        )
        assert not (sandbox_paths.jobs_dir / cancel_job_id).exists()

        # 6. Resume Job 1 via card Play button, then test Pause All / Resume All.
        card1 = window.queue_list.card_for(main_job_id)
        assert card1 is not None
        card1.pause_resume_btn.click()
        _wait_until(
            lambda: (j := presenter._find_job(main_job_id)) is not None and j.status == JobStatus.RUNNING,
            timeout=20.0,
        )

        assert window.global_pause_btn.isVisible()
        window.global_pause_btn.click()
        _wait_until(
            lambda: (
                (j := presenter._find_job(main_job_id)) is not None
                and j.status == JobStatus.PAUSED
                and window.global_pause_btn.text() == "Resume All"
            ),
            timeout=20.0,
        )

        window.global_pause_btn.click()
        _wait_until(
            lambda: (j := presenter._find_job(main_job_id)) is not None
            and j.status in {JobStatus.QUEUED, JobStatus.RUNNING, JobStatus.POST_PROCESSING, JobStatus.COMPLETED},
            timeout=15.0,
        )

        # 7. Wait for final completion and validate MP3 output with ffprobe.
        _wait_until(
            lambda: (j := presenter._find_job(main_job_id)) is not None and j.status == JobStatus.COMPLETED,
            timeout=120.0,
        )
        assert final_mp3.is_file()
        assert final_mp3.stat().st_size > 5_000

        probe = _ffprobe_info(final_mp3)
        streams = probe.get("streams", [])
        assert streams and streams[0].get("codec_name") == "mp3"
        assert float(probe["format"]["duration"]) > 1.0

        # 8. Remove final output file and confirm clean deletion.
        final_mp3.unlink()
        assert not final_mp3.exists()
    finally:
        if final_mp3.exists():
            final_mp3.unlink()
        container.close()
        window.close()
        QApplication.processEvents()
