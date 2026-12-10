"""TXT file encoding and content validator (UTF-8 and CP1251)."""

from __future__ import annotations

import codecs
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from read_aloud.domain.errors import ValidationError

# Whitespace control bytes allowed in plain text: \t, \n, \f, \r.
_ALLOWED_CONTROL_BYTES: Final[frozenset[int]] = frozenset({0x09, 0x0A, 0x0C, 0x0D})


@dataclass(frozen=True, slots=True)
class ValidatedText:
    """Result of validating and decoding a plain-text file."""

    path: Path
    encoding: str
    text: str


def validate_and_read_txt(path: Path) -> ValidatedText:
    """Validate that path is a readable non-empty UTF-8 or CP1251 plain-text file."""
    raw = read_file_bytes(path)
    return decode_plain_text_bytes(raw, path)


def read_file_bytes(path: Path) -> bytes:
    """Validate that path is a readable non-empty file and return its raw bytes."""
    if not path.exists():
        raise ValidationError(f"File not found: {path.name}")
    if not path.is_file():
        raise ValidationError(f"Selected path is not a file: {path.name}")

    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise ValidationError(f"Cannot read file '{path.name}': {exc.strerror or exc}") from exc

    if not raw:
        raise ValidationError(
            f"File '{path.name}' is empty and contains no speakable text."
        )
    return raw


def decode_plain_text_bytes(raw: bytes, path: Path) -> ValidatedText:
    """Validate text bytes (rejecting binary NUL/control bytes) and decode UTF-8 or CP1251."""
    _reject_binary_bytes(raw, path.name)
    text, encoding = _decode_utf8_or_cp1251(raw, path.name)

    if not text.strip():
        raise ValidationError(
            f"File '{path.name}' contains only whitespace and no speakable text."
        )

    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    return ValidatedText(path=path, encoding=encoding, text=normalized)


def _reject_binary_bytes(raw: bytes, filename: str) -> None:
    if b"\x00" in raw:
        raise ValidationError(
            f"File '{filename}' is not valid plain text (contains binary NUL bytes)."
        )

    for byte in raw:
        if (byte < 0x20 and byte not in _ALLOWED_CONTROL_BYTES) or byte == 0x7F:
            raise ValidationError(
                f"File '{filename}' is not valid plain text (contains binary control bytes)."
            )


def _decode_utf8_or_cp1251(raw: bytes, filename: str) -> tuple[str, str]:
    if raw.startswith(codecs.BOM_UTF8):
        try:
            return raw.decode("utf-8-sig", errors="strict"), "utf-8-sig"
        except UnicodeDecodeError:
            pass
    else:
        try:
            return raw.decode("utf-8", errors="strict"), "utf-8"
        except UnicodeDecodeError:
            pass

    try:
        decoded = raw.decode("cp1251", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValidationError(
            f"File '{filename}' is not valid plain text (expected UTF-8 or CP1251 encoding)."
        ) from exc

    if "\ufffd" in decoded:
        raise ValidationError(
            f"File '{filename}' contains undecodable characters."
        )
    return decoded, "cp1251"
