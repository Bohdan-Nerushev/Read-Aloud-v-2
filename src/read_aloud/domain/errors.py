"""Domain error hierarchy for Read-Aloud v2."""

from __future__ import annotations


class ReadAloudError(Exception):
    """Base exception for all Read-Aloud domain and infrastructure errors."""


class ValidationError(ReadAloudError):
    """Raised when user input, TXT content, or engine configuration is invalid."""


class TransientError(ReadAloudError):
    """Raised on retryable failures (network timeouts, rate limits, 5xx responses)."""

    def __init__(self, message: str, *, retry_after_sec: float | None = None) -> None:
        super().__init__(message)
        self.retry_after_sec = retry_after_sec


class FatalError(ReadAloudError):
    """Raised on non-retryable synthesis or processing failures (e.g., HTTP 403)."""


class OomError(ReadAloudError):
    """Raised when a local GPU/CPU worker exhausts memory (e.g., CUDA OOM)."""


class StorageError(ReadAloudError):
    """Raised on persistence, workspace isolation, or filesystem failures."""


class InstanceAlreadyRunningError(ReadAloudError):
    """Raised when another application instance holds the XDG runtime lock."""
