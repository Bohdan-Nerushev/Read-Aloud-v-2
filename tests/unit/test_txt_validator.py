"""Unit tests for UTF-8/CP1251 TXT file validator."""

from __future__ import annotations

import codecs
from pathlib import Path
from unittest.mock import patch

import pytest

from read_aloud.domain.errors import ValidationError
from read_aloud.infrastructure.validation.txt_validator import validate_and_read_txt


def test_valid_utf8_txt(tmp_path: Path) -> None:
    path = tmp_path / "book_utf8.txt"
    content = "Привіт, світе!\r\nЦе тестовий абзац українською."
    path.write_text(content, encoding="utf-8")

    result = validate_and_read_txt(path)
    assert result.encoding == "utf-8"
    assert result.text == "Привіт, світе!\nЦе тестовий абзац українською."


def test_valid_utf8_bom_txt(tmp_path: Path) -> None:
    path = tmp_path / "book_bom.txt"
    path.write_bytes(codecs.BOM_UTF8 + "Hello BOM world.".encode("utf-8"))

    result = validate_and_read_txt(path)
    assert result.encoding == "utf-8-sig"
    assert result.text == "Hello BOM world."
    assert not result.text.startswith("\ufeff")


def test_valid_cp1251_txt(tmp_path: Path) -> None:
    path = tmp_path / "book_cp1251.txt"
    content = "Київ — столиця України. Привіт із CP1251!"
    path.write_bytes(content.encode("cp1251"))

    result = validate_and_read_txt(path)
    assert result.encoding == "cp1251"
    assert result.text == content


def test_rejects_missing_and_directory_paths(tmp_path: Path) -> None:
    with pytest.raises(ValidationError, match="not found"):
        validate_and_read_txt(tmp_path / "missing.txt")

    with pytest.raises(ValidationError, match="not a file"):
        validate_and_read_txt(tmp_path)


def test_rejects_unreadable_file(tmp_path: Path) -> None:
    path = tmp_path / "locked.txt"
    path.write_text("Readable?", encoding="utf-8")

    with patch.object(Path, "read_bytes", side_effect=PermissionError("Permission denied")):
        with pytest.raises(ValidationError, match="Cannot read file"):
            validate_and_read_txt(path)


def test_rejects_empty_and_whitespace_only_files(tmp_path: Path) -> None:
    empty = tmp_path / "empty.txt"
    empty.write_bytes(b"")
    with pytest.raises(ValidationError, match="no speakable text"):
        validate_and_read_txt(empty)

    ws = tmp_path / "whitespace.txt"
    ws.write_text("   \n\t\r\n  ", encoding="utf-8")
    with pytest.raises(ValidationError, match="no speakable text"):
        validate_and_read_txt(ws)


def test_rejects_binary_nul_control_and_undecodable_bytes(tmp_path: Path) -> None:
    nul_file = tmp_path / "nul.txt"
    nul_file.write_bytes(b"Hello\x00World")
    with pytest.raises(ValidationError, match="not valid plain text"):
        validate_and_read_txt(nul_file)

    ctrl_file = tmp_path / "ctrl.txt"
    ctrl_file.write_bytes(b"\x89PNG\r\n\x1a\nSomeData")
    with pytest.raises(ValidationError, match="not valid plain text"):
        validate_and_read_txt(ctrl_file)

    # 0x98 is invalid in both UTF-8 and CP1251.
    bad_enc = tmp_path / "bad_enc.txt"
    bad_enc.write_bytes(b"abc\x98def")
    with pytest.raises(ValidationError, match="not valid plain text"):
        validate_and_read_txt(bad_enc)
