"""Headless UI and logging tests for LogsDialog formatting, filtering, and Clear."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import pytest
from PySide6.QtCore import Qt

from read_aloud.infrastructure.logging.jsonl_logger import (
    clear_log_files,
    configure_jsonl_logger,
)
from read_aloud.ui.dialogs.logs_dialog import (
    _MAX_LOG_READ_BYTES,
    EMPTY_LOG_PLACEHOLDER,
    LogsDialog,
)

pytestmark = pytest.mark.ui


def _close_logger_handlers(logger_name: str) -> None:
    logger = logging.getLogger(logger_name)
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()


def test_logs_dialog_formats_jsonl_and_handles_invalid_lines(
    qtbot, tmp_path: Path
) -> None:
    log_file = tmp_path / "app.jsonl"
    valid_line = json.dumps(
        {
            "ts": "2026-12-10T20:15:30+00:00",
            "level": "INFO",
            "logger": "read_aloud",
            "message": "Job started",
            "job_id": "abc123",
        }
    )
    log_file.write_text(f"{valid_line}\nraw non-json line\n", encoding="utf-8")

    dialog = LogsDialog(log_file)
    qtbot.addWidget(dialog)

    displayed = dialog.viewer.toPlainText()
    assert "[20:15:30] [INFO] [read_aloud] Job started | job_id=abc123" in displayed
    assert "raw non-json line" in displayed


def test_logs_dialog_level_filter(qtbot, tmp_path: Path) -> None:
    log_file = tmp_path / "app.jsonl"
    lines = [
        json.dumps(
            {
                "ts": "2026-12-10T20:15:30+00:00",
                "level": "INFO",
                "logger": "read_aloud",
                "message": "info event",
            }
        ),
        json.dumps(
            {
                "ts": "2026-12-10T20:15:31+00:00",
                "level": "WARNING",
                "logger": "read_aloud",
                "message": "warn event",
            }
        ),
        json.dumps(
            {
                "ts": "2026-12-10T20:15:32+00:00",
                "level": "ERROR",
                "logger": "read_aloud",
                "message": "error event",
            }
        ),
    ]
    log_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    dialog = LogsDialog(log_file)
    qtbot.addWidget(dialog)

    assert "info event" in dialog.viewer.toPlainText()
    assert "warn event" in dialog.viewer.toPlainText()
    assert "error event" in dialog.viewer.toPlainText()

    dialog.level_combo.setCurrentText("WARNING+")
    text_warn = dialog.viewer.toPlainText()
    assert "info event" not in text_warn
    assert "warn event" in text_warn
    assert "error event" in text_warn

    dialog.level_combo.setCurrentText("ERROR")
    text_err = dialog.viewer.toPlainText()
    assert "info event" not in text_err
    assert "warn event" not in text_err
    assert "error event" in text_err

    dialog.level_combo.setCurrentText("All")
    assert "info event" in dialog.viewer.toPlainText()


def test_logs_dialog_respects_max_read_bytes(qtbot, tmp_path: Path) -> None:
    log_file = tmp_path / "large.jsonl"
    entry = json.dumps(
        {
            "ts": "2026-12-10T20:15:30+00:00",
            "level": "INFO",
            "logger": "read_aloud",
            "message": "x" * 200,
        }
    )
    repeat = (_MAX_LOG_READ_BYTES // len(entry)) + 200
    log_file.write_text((entry + "\n") * repeat, encoding="utf-8")

    dialog = LogsDialog(log_file)
    qtbot.addWidget(dialog)

    text = dialog.viewer.toPlainText()
    assert text
    assert len(text.encode("utf-8")) <= _MAX_LOG_READ_BYTES + 1024


def test_clear_log_files_and_dialog_clear_button_keep_handler_working(
    qtbot, tmp_path: Path
) -> None:
    log_file = tmp_path / "app.jsonl"
    logger = configure_jsonl_logger(
        log_file,
        logger_name="read_aloud",
        max_bytes=220,
        backup_count=3,
    )
    try:
        for i in range(12):
            logger.info("log entry %d padding data for rotation", i)

        rotated = sorted(tmp_path.glob("app.jsonl.*"))
        assert rotated, "Expected rotated backup files before clear"

        dialog = LogsDialog(log_file)
        qtbot.addWidget(dialog)

        qtbot.mouseClick(dialog.clear_button, Qt.MouseButton.LeftButton)

        assert log_file.read_text(encoding="utf-8") == ""
        assert list(tmp_path.glob("app.jsonl.*")) == []
        assert dialog.viewer.toPlainText() == EMPTY_LOG_PLACEHOLDER

        logger.info("post clear message")
        dialog.refresh()
        assert "post clear message" in dialog.viewer.toPlainText()
    finally:
        _close_logger_handlers("read_aloud")


def test_clear_log_files_missing_file_and_no_handler_is_safe(tmp_path: Path) -> None:
    missing = tmp_path / "missing.jsonl"
    clear_log_files(missing, logger_name="read_aloud_nonexistent_test_logger")
    assert not missing.exists()
