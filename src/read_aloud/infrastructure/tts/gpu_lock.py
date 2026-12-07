"""Thread-safe Single-GPU-Slot lock preventing concurrent GPU workers."""

from __future__ import annotations

import threading
from collections.abc import Iterator
from contextlib import contextmanager


class SingleGpuSlotLock:
    """Exclusive GPU execution slot forbidding concurrent GPU-backed workers."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._state_lock = threading.Lock()
        self._owner: str | None = None

    @property
    def is_locked(self) -> bool:
        return self._lock.locked()

    @property
    def current_owner(self) -> str | None:
        with self._state_lock:
            return self._owner

    def acquire(self, owner: str, *, blocking: bool = False, timeout: float = -1.0) -> bool:
        if not owner.strip():
            raise ValueError("GPU lock owner must be a non-empty string.")
        acquired = (
            self._lock.acquire(blocking=True, timeout=timeout)
            if blocking and timeout >= 0.0
            else self._lock.acquire(blocking=blocking)
        )
        if acquired:
            with self._state_lock:
                self._owner = owner
        return acquired

    def release(self, owner: str | None = None) -> None:
        with self._state_lock:
            if not self._lock.locked():
                self._owner = None
                return
            if owner is not None and self._owner != owner:
                raise RuntimeError(
                    f"Cannot release GPU slot owned by '{self._owner}' as '{owner}'."
                )
            self._owner = None
            self._lock.release()

    @contextmanager
    def slot(self, owner: str, *, blocking: bool = False, timeout: float = -1.0) -> Iterator[None]:
        if not self.acquire(owner, blocking=blocking, timeout=timeout):
            raise RuntimeError(
                f"GPU slot is already held by '{self.current_owner}'; cannot start '{owner}'."
            )
        try:
            yield
        finally:
            self.release(owner)


GLOBAL_GPU_LOCK = SingleGpuSlotLock()
