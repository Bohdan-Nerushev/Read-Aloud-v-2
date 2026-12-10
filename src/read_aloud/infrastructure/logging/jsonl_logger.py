"""Rotating structured JSONL logger with book-text, credential, and PII redaction."""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any, Final

REDACTED_TEXT: Final[str] = "[REDACTED_TEXT]"
REDACTED_SECRET: Final[str] = "[REDACTED_SECRET]"
REDACTED_HOME: Final[str] = "<HOME>"

_TEXT_FIELD_NAMES: Final[frozenset[str]] = frozenset(
    {
        "text",
        "chunk_text",
        "book_text",
        "raw_text",
        "content",
        "body",
        "prompt",
    }
)

_SECRET_SUBSTRINGS: Final[tuple[str, ...]] = (
    "token",
    "secret",
    "password",
    "passwd",
    "api_key",
    "apikey",
    "authorization",
    "cookie",
    "credential",
    "private_key",
)

_SECRET_VALUE_PATTERNS: Final[tuple[re.Pattern[str], ...]] = (
    re.compile(r"(?i)\b(bearer)\s+[A-Za-z0-9._\-~+/]+=*"),
    re.compile(
        r"(?i)\b(token|api[_-]?key|password|passwd|secret|authorization|cookie)\s*[:=]\s*[^\s,;\"']+"
    ),
)

_HOME_PATH_PATTERN: Final[re.Pattern[str]] = re.compile(r"/home/[^/\s\"']+")
_STANDARD_LOG_ATTRS: Final[frozenset[str]] = frozenset(
    logging.LogRecord("", 0, "", 0, "", (), None).__dict__.keys()
) | {"message", "asctime"}


def redact_string(value: str, *, home_dir: str | None = None) -> str:
    """Redact credentials, tokens, and personal home directory paths from a string."""
    result = value
    actual_home = home_dir if home_dir is not None else str(Path.home())
    if actual_home and actual_home != "/":
        result = result.replace(actual_home, REDACTED_HOME)
    result = _HOME_PATH_PATTERN.sub(REDACTED_HOME, result)

    for pattern in _SECRET_VALUE_PATTERNS:
        result = pattern.sub(
            lambda m: f"{m.group(1)}={REDACTED_SECRET}",
            result,
        )
    return result


def redact_value(key: str, value: Any, *, home_dir: str | None = None) -> Any:
    """Recursively redact sensitive keys and string values."""
    lower_key = key.lower()
    if lower_key in _TEXT_FIELD_NAMES:
        return REDACTED_TEXT
    if any(part in lower_key for part in _SECRET_SUBSTRINGS):
        return REDACTED_SECRET

    if isinstance(value, Path):
        return redact_string(str(value), home_dir=home_dir)
    if isinstance(value, str):
        return redact_string(value, home_dir=home_dir)
    if isinstance(value, dict):
        return {str(k): redact_value(str(k), v, home_dir=home_dir) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [redact_value(key, item, home_dir=home_dir) for item in value]
    return value


class RedactingJsonlFormatter(logging.Formatter):
    """Formats log records as single-line JSONL with automatic redaction."""

    def __init__(self, *, home_dir: str | None = None) -> None:
        super().__init__()
        self._home_dir = home_dir

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": redact_string(record.getMessage(), home_dir=self._home_dir),
        }

        for key, value in record.__dict__.items():
            if key in _STANDARD_LOG_ATTRS or key.startswith("_"):
                continue
            payload[key] = redact_value(key, value, home_dir=self._home_dir)

        if record.exc_info and record.exc_info[0] is not None:
            payload["error_class"] = record.exc_info[0].__name__
            if record.exc_info[1] is not None:
                payload["error_detail"] = redact_string(
                    str(record.exc_info[1]),
                    home_dir=self._home_dir,
                )

        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def configure_jsonl_logger(
    log_path: Path,
    *,
    logger_name: str = "read_aloud",
    level: int = logging.INFO,
    max_bytes: int = 5 * 1024 * 1024,
    backup_count: int = 5,
    home_dir: str | None = None,
) -> logging.Logger:
    """Create or reconfigure a rotating JSONL logger at log_path."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger(logger_name)
    logger.setLevel(level)
    logger.propagate = False

    for existing in list(logger.handlers):
        logger.removeHandler(existing)
        existing.close()

    handler = RotatingFileHandler(
        filename=log_path,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    handler.setFormatter(RedactingJsonlFormatter(home_dir=home_dir))
    logger.addHandler(handler)
    return logger


def clear_log_files(log_path: Path, *, logger_name: str = "read_aloud") -> None:
    """Truncate the active log file under its handler lock and remove numeric rotated backups."""
    target = Path(log_path)
    resolved_target = target.resolve()
    logger = logging.getLogger(logger_name)

    matched_handler = False
    for handler in list(logger.handlers):
        if not isinstance(handler, logging.FileHandler):
            continue
        base_filename = getattr(handler, "baseFilename", None)
        if not base_filename or Path(base_filename).resolve() != resolved_target:
            continue
        matched_handler = True
        handler.acquire()
        try:
            handler.flush()
            if handler.stream is not None:
                handler.stream.seek(0)
                handler.stream.truncate(0)
                handler.stream.flush()
            elif target.is_file():
                target.write_bytes(b"")
        finally:
            handler.release()

    if not matched_handler and target.is_file():
        with target.open("r+b") as handle:
            handle.truncate(0)

    if target.parent.is_dir():
        prefix_len = len(target.name) + 1
        for candidate in target.parent.glob(f"{target.name}.*"):
            if candidate.is_file() and candidate.name[prefix_len:].isdigit():
                candidate.unlink(missing_ok=True)
