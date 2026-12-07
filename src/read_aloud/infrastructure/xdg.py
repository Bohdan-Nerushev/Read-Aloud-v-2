"""XDG Base Directory resolution and single-instance runtime lock."""

from __future__ import annotations

import fcntl
import os
import tempfile
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final, TextIO

from read_aloud.domain.errors import InstanceAlreadyRunningError

APP_NAMESPACE: Final[str] = "read-aloud-v2"


@dataclass(frozen=True, slots=True)
class XdgPaths:
    """Resolved XDG directory layout for the read-aloud-v2 namespace."""

    config_dir: Path
    state_dir: Path
    data_dir: Path
    cache_dir: Path
    runtime_lock_file: Path
    default_output_dir: Path

    @classmethod
    def resolve(
        cls,
        env: Mapping[str, str] | None = None,
        home: Path | None = None,
        default_output_dir: Path | None = None,
    ) -> XdgPaths:
        env_map = os.environ if env is None else env
        user_home = Path.home() if home is None else home

        config_base = _env_path(env_map, "XDG_CONFIG_HOME") or (user_home / ".config")
        state_base = _env_path(env_map, "XDG_STATE_HOME") or (user_home / ".local" / "state")
        data_base = _env_path(env_map, "XDG_DATA_HOME") or (user_home / ".local" / "share")
        cache_base = _env_path(env_map, "XDG_CACHE_HOME") or (user_home / ".cache")
        runtime_base = _env_path(env_map, "XDG_RUNTIME_DIR") or Path(tempfile.gettempdir())

        return cls(
            config_dir=config_base / APP_NAMESPACE,
            state_dir=state_base / APP_NAMESPACE,
            data_dir=data_base / APP_NAMESPACE,
            cache_dir=cache_base / APP_NAMESPACE,
            runtime_lock_file=runtime_base / f"{APP_NAMESPACE}.lock",
            default_output_dir=default_output_dir if default_output_dir is not None else Path("final"),
        )

    @property
    def settings_file(self) -> Path:
        return self.config_dir / "settings.json"

    @property
    def state_db(self) -> Path:
        return self.state_dir / "state.db"

    @property
    def jobs_dir(self) -> Path:
        return self.state_dir / "jobs"

    @property
    def logs_dir(self) -> Path:
        return self.state_dir / "logs"

    @property
    def log_file(self) -> Path:
        return self.logs_dir / "app.jsonl"

    @property
    def models_dir(self) -> Path:
        return self.data_dir / "models"

    @property
    def runtimes_dir(self) -> Path:
        return self.data_dir / "runtimes"

    def ensure_dirs(self) -> None:
        """Create all managed XDG directories if they do not exist."""
        for directory in (
            self.config_dir,
            self.state_dir,
            self.jobs_dir,
            self.logs_dir,
            self.data_dir,
            self.models_dir,
            self.runtimes_dir,
            self.cache_dir,
            self.runtime_lock_file.parent,
        ):
            directory.mkdir(parents=True, exist_ok=True)


def _env_path(env: Mapping[str, str], key: str) -> Path | None:
    raw = env.get(key, "").strip()
    if not raw:
        return None
    return Path(raw).expanduser()


class SingleInstanceLock:
    """Non-blocking exclusive POSIX file lock preventing duplicate app instances."""

    def __init__(self, lock_path: Path) -> None:
        self._lock_path = lock_path
        self._handle: TextIO | None = None

    @property
    def lock_path(self) -> Path:
        return self._lock_path

    @property
    def is_acquired(self) -> bool:
        return self._handle is not None

    def acquire(self, *, raise_on_conflict: bool = True) -> bool:
        """Acquire exclusive lock; raise InstanceAlreadyRunningError or return False if held."""
        if self._handle is not None:
            return True

        self._lock_path.parent.mkdir(parents=True, exist_ok=True)
        handle = self._lock_path.open("a+", encoding="utf-8")
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            handle.close()
            if raise_on_conflict:
                raise InstanceAlreadyRunningError(
                    f"Another {APP_NAMESPACE} instance is already running (lock: {self._lock_path})."
                ) from exc
            return False

        handle.seek(0)
        handle.truncate()
        handle.write(f"{os.getpid()}\n")
        handle.flush()
        self._handle = handle
        return True

    def release(self) -> None:
        """Release the file lock if held."""
        if self._handle is None:
            return
        try:
            fcntl.flock(self._handle.fileno(), fcntl.LOCK_UN)
        finally:
            self._handle.close()
            self._handle = None

    def __enter__(self) -> SingleInstanceLock:
        self.acquire(raise_on_conflict=True)
        return self

    def __exit__(self, exc_type: object, exc_val: object, exc_tb: object) -> None:
        self.release()
