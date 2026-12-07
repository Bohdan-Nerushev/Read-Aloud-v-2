"""Headless tests for pluggable EngineSettingsPanel implementations and OCP registry."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from read_aloud.infrastructure.models.downloader import CHATTERBOX_MODEL_FILES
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

    piper_langs = tuple(
        panel.language_combo.itemData(i) for i in range(panel.language_combo.count())
    )
    assert piper_langs == ("en", "uk", "de", "ru", "fr", "es", "it")
    assert panel.voice_combo.currentText() == "uk_UA-ukrainian_tts-medium"
    assert "(" not in panel.voice_combo.currentText()
    assert panel.current_voice() == "uk_UA-ukrainian_tts-medium"

    de_idx = panel.language_combo.findData("de")
    panel.language_combo.setCurrentIndex(de_idx)
    assert panel.current_language() == "de"
    assert panel.voice_combo.currentText() == panel.current_voice()
    assert "(" not in panel.voice_combo.currentText()
    assert panel.current_voice().startswith("de_")

    panel.set_config({"voice": "uk_UA-ukrainian_tts-medium"})
    assert panel.current_language() == "uk"
    assert panel.current_voice() == "uk_UA-ukrainian_tts-medium"

    weights_dir = tmp_path / "piper_weights"
    weights_dir.mkdir()
    # Missing .onnx.json must be rejected
    (weights_dir / "uk_UA-ukrainian_tts-medium.onnx").write_bytes(b"onnx")
    assert panel.weights_widget.set_weights_dir(weights_dir) is False
    assert panel.validate()

    # Both .onnx and .onnx.json present -> valid
    (weights_dir / "uk_UA-ukrainian_tts-medium.onnx.json").write_text("{}", encoding="utf-8")
    assert panel.weights_widget.set_weights_dir(weights_dir) is True
    assert panel.validate() == []
    assert panel.is_local is True
    req_info = panel.system_requirements_info()
    assert req_info is not None
    assert "Piper" in req_info.title

    panel.workers_spin.setValue(4)
    panel.onnx_threads_spin.setValue(3)
    panel.speed_spin.setValue(1.15)
    panel.noise_spin.setValue(0.50)

    cfg = panel.get_config()
    assert cfg["language"] == "uk"
    assert cfg["voice"] == "uk_UA-ukrainian_tts-medium"
    assert cfg["model_path"] == str(weights_dir / "uk_UA-ukrainian_tts-medium.onnx")
    assert cfg["workers"] == 4
    assert cfg["onnx_threads"] == 3
    assert cfg["length_scale"] == 1.15
    assert cfg["noise_scale"] == 0.5
    assert cfg["weights_dir"] == str(weights_dir)
    _assert_no_chunk_override(panel)


def test_chatterbox_panel_target_languages_no_uk_and_no_chunk_override(
    qtbot, tmp_path: Path
) -> None:
    panel = ChatterboxSettingsPanel()
    qtbot.addWidget(panel)

    expected = ("en", "de", "ru", "fr", "es", "it")
    assert CHATTERBOX_LANGUAGES == expected
    assert "uk" not in CHATTERBOX_LANGUAGES

    combo_langs = tuple(
        panel.language_combo.itemData(i) for i in range(panel.language_combo.count())
    )
    assert combo_langs == expected
    assert panel.language_combo.currentText() == "English"
    combo_labels = [panel.language_combo.itemText(i) for i in range(panel.language_combo.count())]
    assert all("-(" not in label for label in combo_labels)
    assert [panel.device_combo.itemText(i) for i in range(panel.device_combo.count())] == [
        "cuda",
        "cpu",
    ]

    assert panel.validate(), "Chatterbox panel must require weights directory"
    weights_dir = tmp_path / "chatterbox_weights"
    weights_dir.mkdir()
    # Partial Chatterbox directory (1 of 6 files) must be rejected
    (weights_dir / "t3_mtl23ls_v2.safetensors").write_bytes(b"safetensors")
    assert panel.weights_widget.set_weights_dir(weights_dir) is False
    assert panel.validate()

    # All 6 shared multilingual files present -> valid across any language
    for fname in CHATTERBOX_MODEL_FILES:
        (weights_dir / fname).write_bytes(b"weights")
    assert panel.weights_widget.set_weights_dir(weights_dir) is True
    assert panel.validate() == []
    assert panel.is_local is True
    req_info = panel.system_requirements_info()
    assert req_info is not None
    assert "Chatterbox" in req_info.title

    de_idx = panel.language_combo.findData("de")
    panel.language_combo.setCurrentIndex(de_idx)
    panel.set_device("cpu")
    cfg = panel.get_config()
    assert cfg["device"] == "cpu"
    assert cfg["language"] == "de"
    assert cfg["language_id"] == "de"
    assert cfg["model_dir"] == str(weights_dir)
    _assert_no_chunk_override(panel)


def test_edge_panel_concurrency_1_to_5_default_3_and_no_chunk_override(qtbot) -> None:
    panel = EdgeSettingsPanel()
    qtbot.addWidget(panel)

    edge_langs = tuple(
        panel.language_combo.itemData(i) for i in range(panel.language_combo.count())
    )
    assert edge_langs == ("en", "uk", "de", "ru", "fr", "es", "it")
    assert panel.current_language() == "uk"
    assert panel.voice_combo.currentText() == "uk-UA-OstapNeural"
    assert "(" not in panel.voice_combo.currentText()
    assert panel.current_voice() == "uk-UA-OstapNeural"

    de_idx = panel.language_combo.findData("de")
    panel.language_combo.setCurrentIndex(de_idx)
    assert panel.current_language() == "de"
    assert panel.voice_combo.currentText() == "de-DE-ChristophNeural"
    assert "(" not in panel.voice_combo.currentText()
    assert panel.current_voice() == "de-DE-ChristophNeural"

    assert panel.concurrency_spin.minimum() == 1
    assert panel.concurrency_spin.maximum() == 5
    assert panel.concurrency_spin.value() == 3
    assert panel.validate() == []
    assert panel.is_local is False
    assert panel.system_requirements_info() is None

    panel.concurrency_spin.setValue(5)
    panel.rate_spin.setValue(10)
    panel.pitch_spin.setValue(-5)
    panel.volume_spin.setValue(0)
    cfg = panel.get_config()
    assert cfg["language"] == "de"
    assert cfg["voice"] == "de-DE-ChristophNeural"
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
