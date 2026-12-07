"""Unit tests for XDG path resolution, SingleInstanceLock, and redacted JSONL logging."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from read_aloud.domain.errors import InstanceAlreadyRunningError
from read_aloud.infrastructure.logging.jsonl_logger import (
    REDACTED_HOME,
    REDACTED_SECRET,
    REDACTED_TEXT,
    configure_jsonl_logger,
)
from read_aloud.infrastructure.xdg import APP_NAMESPACE, SingleInstanceLock, XdgPaths


def test_xdg_paths_default_and_custom_env(tmp_path: Path) -> None:
    fake_home = tmp_path / "home"
    paths = XdgPaths.resolve(env={}, home=fake_home)
    assert paths.config_dir == fake_home / ".config" / APP_NAMESPACE
    assert paths.state_dir == fake_home / ".local" / "state" / APP_NAMESPACE
    assert paths.data_dir == fake_home / ".local" / "share" / APP_NAMESPACE
    assert paths.cache_dir == fake_home / ".cache" / APP_NAMESPACE
    assert paths.jobs_dir == paths.state_dir / "jobs"
    assert paths.logs_dir == paths.state_dir / "logs"
    assert paths.log_file == paths.state_dir / "logs" / "app.jsonl"
    assert paths.models_dir == paths.data_dir / "models"
    assert paths.runtimes_dir == paths.data_dir / "runtimes"
    assert paths.default_output_dir == fake_home / "Schreibtisch"

    # Respect XDG user-dirs.dirs when configured
    user_dirs = fake_home / ".config" / "user-dirs.dirs"
    user_dirs.parent.mkdir(parents=True, exist_ok=True)
    user_dirs.write_text('XDG_DESKTOP_DIR="$HOME/Schreibtisch"\n', encoding="utf-8")
    resolved_from_xdg = XdgPaths.resolve(env={}, home=fake_home)
    assert resolved_from_xdg.default_output_dir == fake_home / "Schreibtisch"

    # Fallback to ~/Desktop if user-dirs.dirs is absent and Desktop exists
    other_home = tmp_path / "other_home"
    (other_home / "Desktop").mkdir(parents=True, exist_ok=True)
    resolved_desktop = XdgPaths.resolve(env={}, home=other_home)
    assert resolved_desktop.default_output_dir == other_home / "Desktop"

    env = {
        "XDG_CONFIG_HOME": str(tmp_path / "cfg"),
        "XDG_STATE_HOME": str(tmp_path / "st"),
        "XDG_DATA_HOME": str(tmp_path / "dt"),
        "XDG_CACHE_HOME": str(tmp_path / "ca"),
        "XDG_RUNTIME_DIR": str(tmp_path / "run"),
    }
    custom = XdgPaths.resolve(env=env, home=fake_home)
    assert custom.config_dir == tmp_path / "cfg" / APP_NAMESPACE
    assert custom.state_dir == tmp_path / "st" / APP_NAMESPACE
    assert custom.data_dir == tmp_path / "dt" / APP_NAMESPACE
    assert custom.cache_dir == tmp_path / "ca" / APP_NAMESPACE
    assert custom.runtime_lock_file == tmp_path / "run" / f"{APP_NAMESPACE}.lock"

    custom.ensure_dirs()
    assert custom.jobs_dir.is_dir()
    assert custom.logs_dir.is_dir()
    assert custom.models_dir.is_dir()
    assert custom.runtimes_dir.is_dir()


def test_single_instance_lock_rejects_duplicate_and_releases(tmp_path: Path) -> None:
    lock_file = tmp_path / "read-aloud-v2.lock"
    first = SingleInstanceLock(lock_file)
    second = SingleInstanceLock(lock_file)

    assert first.acquire() is True
    assert first.is_acquired is True
    assert lock_file.read_text(encoding="utf-8").strip() == str(os.getpid())

    assert second.acquire(raise_on_conflict=False) is False
    with pytest.raises(InstanceAlreadyRunningError):
        second.acquire(raise_on_conflict=True)

    first.release()
    assert first.is_acquired is False

    with second:
        assert second.is_acquired is True
    assert second.is_acquired is False


def test_jsonl_logger_redacts_book_text_secrets_and_home_paths(tmp_path: Path) -> None:
    log_path = tmp_path / "logs" / "app.jsonl"
    logger = configure_jsonl_logger(
        log_path,
        logger_name="read_aloud.test.redaction",
        max_bytes=4096,
        backup_count=2,
        home_dir="/home/alice",
    )

    logger.error(
        "Synthesis failed for /home/alice/books/secret.txt with Bearer tok_12345 and password=hunter2",
        extra={
            "job_id": "01JABCDEF1234567890ABCDEFG",
            "engine_id": "edge",
            "chunk_index": 3,
            "chunk_text": "Private unpublished manuscript sentence.",
            "api_key": "sk-secret-value",
            "source_path": Path("/home/alice/Documents/novel.txt"),
        },
    )

    for handler in logger.handlers:
        handler.flush()

    lines = log_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    entry = json.loads(lines[0])

    assert entry["job_id"] == "01JABCDEF1234567890ABCDEFG"
    assert entry["engine_id"] == "edge"
    assert entry["chunk_index"] == 3
    assert entry["chunk_text"] == REDACTED_TEXT
    assert entry["api_key"] == REDACTED_SECRET
    assert "/home/alice" not in entry["message"]
    assert REDACTED_HOME in entry["message"]
    assert "tok_12345" not in entry["message"]
    assert "hunter2" not in entry["message"]
    assert "/home/alice" not in entry["source_path"]
    assert REDACTED_HOME in entry["source_path"]
    assert "Private unpublished manuscript" not in lines[0]


def test_jsonl_logger_rotates_on_max_bytes(tmp_path: Path) -> None:
    log_path = tmp_path / "logs" / "app.jsonl"
    logger = configure_jsonl_logger(
        log_path,
        logger_name="read_aloud.test.rotation",
        max_bytes=256,
        backup_count=2,
    )

    for i in range(15):
        logger.info("Processing synthesis chunk %d", i, extra={"chunk_index": i})

    for handler in logger.handlers:
        handler.flush()

    rotated = tmp_path / "logs" / "app.jsonl.1"
    assert log_path.exists()
    assert rotated.exists()
