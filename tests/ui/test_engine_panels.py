"""Headless tests for pluggable EngineSettingsPanel implementations and OCP registry."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from read_aloud.ui.engine_panels import (
    CHATTERBOX_LANGUAGES,
    ChatterboxSettingsPanel,
    EdgeSettingsPanel,
    EngineSettingsPanel,
    PiperSettingsPanel,
    create_default_registry,
)
from read_aloud.ui.main_window import MainWindow

pytestmark = pytest.mark.ui


def _assert_no_chunk_override(panel: EngineSettingsPanel) -> None:
    cfg = panel.get_config()
    for key in cfg:
        assert "chunk" not in key.lower(), f"Forbidden chunk-size config key: {key}"
    for label in panel.findChildren(QLabel):
        assert "chunk size" not in label.text().lower()
        assert "chunk_size" not in label.text().lower()


def test_piper_panel_bounds_validation_and_no_chunk_override(qtbot, tmp_path: Path) -> None:
    panel = PiperSettingsPanel()
    qtbot.addWidget(panel)

    assert panel.workers_spin.minimum() == 2
    assert panel.workers_spin.maximum() == 4
    assert panel.workers_spin.value() == 2
    assert panel.validate(), "Piper panel must require weights directory"

    weights_dir = tmp_path / "piper_weights"
    weights_dir.mkdir()
    (weights_dir / "uk_UA-ukrainian_tts-medium.onnx").write_bytes(b"onnx")
    panel.weights_widget.set_weights_dir(weights_dir)
    assert panel.validate() == []

    panel.workers_spin.setValue(4)
    panel.onnx_threads_spin.setValue(3)
    panel.speed_spin.setValue(1.15)
    panel.noise_spin.setValue(0.50)

    cfg = panel.get_config()
    assert cfg["workers"] == 4
    assert cfg["onnx_threads"] == 3
    assert cfg["length_scale"] == 1.15
    assert cfg["noise_scale"] == 0.5
    assert cfg["weights_dir"] == str(weights_dir)
    _assert_no_chunk_override(panel)


def test_chatterbox_panel_23_languages_no_uk_and_no_chunk_override(
    qtbot, tmp_path: Path
) -> None:
    panel = ChatterboxSettingsPanel()
    qtbot.addWidget(panel)

    expected = (
        "ar",
        "da",
        "de",
        "el",
        "en",
        "es",
        "fi",
        "fr",
        "he",
        "hi",
        "it",
        "ja",
        "ko",
        "ms",
        "nl",
        "no",
        "pl",
        "pt",
        "ru",
        "sv",
        "sw",
        "tr",
        "zh",
    )
    assert len(CHATTERBOX_LANGUAGES) == 23
    assert CHATTERBOX_LANGUAGES == expected
    assert "uk" not in CHATTERBOX_LANGUAGES

    combo_langs = tuple(
        panel.language_combo.itemText(i) for i in range(panel.language_combo.count())
    )
    assert combo_langs == expected
    assert [panel.device_combo.itemText(i) for i in range(panel.device_combo.count())] == [
        "cuda",
        "cpu",
    ]

    assert panel.validate(), "Chatterbox panel must require weights directory"
    weights_dir = tmp_path / "chatterbox_weights"
    weights_dir.mkdir()
    (weights_dir / "t3_mtl23ls_v2.safetensors").write_bytes(b"safetensors")
    panel.weights_widget.set_weights_dir(weights_dir)
    assert panel.validate() == []

    panel.set_device("cpu")
    cfg = panel.get_config()
    assert cfg["device"] == "cpu"
    assert cfg["language"] == "en"
    _assert_no_chunk_override(panel)


def test_edge_panel_concurrency_1_to_5_default_3_and_no_chunk_override(qtbot) -> None:
    panel = EdgeSettingsPanel()
    qtbot.addWidget(panel)

    assert panel.concurrency_spin.minimum() == 1
    assert panel.concurrency_spin.maximum() == 5
    assert panel.concurrency_spin.value() == 3
    assert panel.validate() == []

    panel.concurrency_spin.setValue(5)
    panel.rate_spin.setValue(10)
    panel.pitch_spin.setValue(-5)
    panel.volume_spin.setValue(0)
    cfg = panel.get_config()
    assert cfg["concurrency"] == 5
    assert cfg["rate"] == "+10%"
    assert cfg["pitch"] == "-5Hz"
    assert cfg["volume"] == "+0%"
    _assert_no_chunk_override(panel)


def test_dynamic_panel_switching_and_ocp_fourth_mock_engine_registration(qtbot) -> None:
    class MockFourthEnginePanel(EngineSettingsPanel):
        engine_id = "kokoro_mock"
        display_name = "Kokoro Mock TTS"

        def __init__(self, parent: QWidget | None = None) -> None:
            super().__init__(parent)
            layout = QVBoxLayout(self)
            layout.addWidget(QLabel("Mock 4th engine registered via OCP"))

        def get_config(self) -> dict[str, Any]:
            return {"mock_voice": "af_bella"}

        def set_config(self, config: dict[str, Any]) -> None:
            return None

    registry = create_default_registry()
    registry.register(
        MockFourthEnginePanel.engine_id,
        MockFourthEnginePanel.display_name,
        MockFourthEnginePanel,
    )

    window = MainWindow(registry=registry)
    qtbot.addWidget(window)
    window.show()

    engine_ids = [window.engine_combo.itemData(i) for i in range(window.engine_combo.count())]
    assert engine_ids == ["piper", "chatterbox", "edge", "kokoro_mock"]

    for eid, expected_cls in (
        ("piper", PiperSettingsPanel),
        ("chatterbox", ChatterboxSettingsPanel),
        ("edge", EdgeSettingsPanel),
        ("kokoro_mock", MockFourthEnginePanel),
    ):
        assert window.select_engine(eid)
        assert isinstance(window.current_engine_panel(), expected_cls)
        assert window.engine_stack.currentWidget() is window.current_engine_panel()
