"""Headless UI tests for multi-file selection, output naming, and Chatterbox controls."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from PySide6.QtCore import Qt

from read_aloud.domain.configs import ExportFormat
from read_aloud.domain.errors import ValidationError
from read_aloud.domain.models import EngineSnapshot, Job, JobStatus
from read_aloud.ui.engine_panels.chatterbox_panel import ChatterboxSettingsPanel
from read_aloud.ui.main_window import MainWindow
from read_aloud.ui.presenter import AppPresenter

pytestmark = pytest.mark.ui


def _make_snapshot() -> EngineSnapshot:
    return EngineSnapshot(
        engine_id="edge",
        display_name="Edge TTS",
        config={"voice": "en-US-AriaNeural"},
    )


def test_output_name_updates_on_reselect_unless_manually_edited(
    qtbot, tmp_path: Path
) -> None:
    window = MainWindow(default_output_dir=tmp_path)
    qtbot.addWidget(window)

    window.set_source_file(tmp_path / "book_one.txt")
    assert window.output_name_edit.text() == "book_one"

    window.set_source_file(tmp_path / "book_two.txt")
    assert window.output_name_edit.text() == "book_two"

    window.output_name_edit.setText("custom_title")
    window.set_source_file(tmp_path / "book_three.txt")
    assert window.output_name_edit.text() == "custom_title"


def test_set_source_files_multi_and_single_toggle(qtbot, tmp_path: Path) -> None:
    window = MainWindow(default_output_dir=tmp_path)
    qtbot.addWidget(window)

    f1 = tmp_path / "alpha.txt"
    f2 = tmp_path / "beta.txt"

    window.set_source_files([f1, f2])
    assert window.active_file_label.text() == "2 files selected"
    assert str(f1) in window.active_file_label.toolTip()
    assert str(f2) in window.active_file_label.toolTip()
    assert not window.output_name_edit.isEnabled()
    assert window.output_name_edit.placeholderText() == "Using source filenames"

    window.set_source_files([f1])
    assert window.output_name_edit.isEnabled()
    assert window.output_name_edit.placeholderText() == "Derived from TXT filename"
    assert window.output_name_edit.text() == "alpha"

    window.set_source_files([])


def test_enqueue_batch_adds_valid_skips_invalid_and_wakes_once(tmp_path: Path) -> None:
    class _FakeEnqueueUseCase:
        def __init__(self) -> None:
            self.jobs: list[Job] = []

        def execute(
            self,
            *,
            source_path: Path,
            engine_snapshot: EngineSnapshot,
            export_config: Any,
        ) -> Job:
            if source_path.name == "invalid.txt":
                raise ValidationError("Empty TXT file")
            job = Job(
                id=f"job-{len(self.jobs) + 1}",
                source_path=source_path,
                source_name=source_path.name,
                output_name=export_config.output_name,
                output_dir=export_config.output_dir,
                export_format=export_config.format,
                engine_snapshot=engine_snapshot,
                status=JobStatus.QUEUED,
                queue_order=len(self.jobs),
            )
            self.jobs.append(job)
            return job

    class _FakeOrchestrator:
        def __init__(self) -> None:
            self.wake_calls = 0

        def wake(self) -> None:
            self.wake_calls += 1

    class _FakeQueueService:
        def __init__(self, enqueue_uc: _FakeEnqueueUseCase) -> None:
            self._enqueue_uc = enqueue_uc
            self.list_calls = 0

        def list_jobs(self) -> list[Job]:
            self.list_calls += 1
            return list(self._enqueue_uc.jobs)

    enqueue_uc = _FakeEnqueueUseCase()
    orchestrator = _FakeOrchestrator()
    queue_service = _FakeQueueService(enqueue_uc)
    presenter = AppPresenter(
        orchestrator=orchestrator,
        queue_service=queue_service,
        enqueue_use_case=enqueue_uc,
        default_output_dir=tmp_path,
    )

    f1 = tmp_path / "valid_one.txt"
    bad = tmp_path / "invalid.txt"
    f2 = tmp_path / "valid_two.txt"

    added, failed = presenter.enqueue_batch(
        [f1, bad, f2],
        output_dir=tmp_path,
        export_format=ExportFormat.MP3,
        engine_snapshot=_make_snapshot(),
    )

    assert [j.output_name for j in added] == ["valid_one", "valid_two"]
    assert len(failed) == 1
    assert failed[0][0] == bad
    assert "Empty TXT file" in failed[0][1]
    assert orchestrator.wake_calls == 1
    assert queue_service.list_calls == 1


def test_add_to_queue_multi_file_all_invalid_shows_warning(
    qtbot, tmp_path: Path
) -> None:
    class _AlwaysInvalidEnqueue:
        def execute(self, **_kwargs: Any) -> Job:
            raise ValidationError("Invalid UTF-8")

    presenter = AppPresenter(
        enqueue_use_case=_AlwaysInvalidEnqueue(),
        default_output_dir=tmp_path,
    )
    window = MainWindow(presenter=presenter, default_output_dir=tmp_path)
    qtbot.addWidget(window)
    window.show()
    window.select_engine("edge")

    bad1 = tmp_path / "bad1.txt"
    bad2 = tmp_path / "bad2.txt"
    window.set_source_files([bad1, bad2])
    qtbot.mouseClick(window.add_to_queue_btn, Qt.MouseButton.LeftButton)

    assert presenter.jobs == []
    assert window.validation_label.isVisible()
    assert "bad1.txt" in window.validation_label.text()
    assert "bad2.txt" in window.validation_label.text()


def test_chatterbox_panel_defaults_and_sampling_controls(qtbot) -> None:
    panel = ChatterboxSettingsPanel()
    qtbot.addWidget(panel)

    assert panel.cfg_weight_spin.value() == pytest.approx(0.40)
    assert panel.temperature_spin.minimum() == pytest.approx(0.05)
    assert panel.temperature_spin.maximum() == pytest.approx(2.00)
    assert panel.temperature_spin.value() == pytest.approx(0.70)
    assert panel.repetition_penalty_spin.minimum() == pytest.approx(1.00)
    assert panel.repetition_penalty_spin.maximum() == pytest.approx(5.00)
    assert panel.repetition_penalty_spin.value() == pytest.approx(2.00)

    emitted: list[bool] = []
    panel.config_changed.connect(lambda: emitted.append(True))

    panel.temperature_spin.setValue(0.85)
    panel.repetition_penalty_spin.setValue(1.50)
    assert len(emitted) >= 2

    cfg = panel.get_config()
    assert cfg["cfg_weight"] == pytest.approx(0.40)
    assert cfg["temperature"] == pytest.approx(0.85)
    assert cfg["repetition_penalty"] == pytest.approx(1.50)

    panel.set_config({"cfg_weight": 0.30, "temperature": 1.10, "repetition_penalty": 2.40})
    assert panel.cfg_weight_spin.value() == pytest.approx(0.30)
    assert panel.temperature_spin.value() == pytest.approx(1.10)
    assert panel.repetition_penalty_spin.value() == pytest.approx(2.40)
