"""POSIX process-group isolated subprocess worker host with JSON-lines IPC."""

from __future__ import annotations

import json
import os
import selectors
import signal
import subprocess
import time
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import psutil

from read_aloud.domain.errors import FatalError


class SubprocessWorkerHost:
    """Manages an isolated child worker process group with bounded <=3s shutdown."""

    def __init__(
        self,
        command: Sequence[str],
        *,
        env: Mapping[str, str] | None = None,
        cwd: Path | None = None,
    ) -> None:
        self._command = list(command)
        self._env = dict(os.environ)
        if env:
            self._env.update(env)
        self._cwd = cwd
        self._proc: subprocess.Popen[str] | None = None
        self._pgid: int | None = None

    @property
    def pid(self) -> int | None:
        return self._proc.pid if self._proc is not None else None

    @property
    def pgid(self) -> int | None:
        return self._pgid

    def start(self) -> None:
        if self._proc is not None and self._proc.poll() is None:
            return
        self._proc = subprocess.Popen(
            self._command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            env=self._env,
            cwd=str(self._cwd) if self._cwd is not None else None,
            start_new_session=True,
        )
        try:
            self._pgid = os.getpgid(self._proc.pid)
        except ProcessLookupError:
            self._pgid = self._proc.pid

    def is_alive(self) -> bool:
        if self._proc is None:
            return False
        if self._proc.poll() is None:
            return True
        return bool(self.get_pids())

    def get_pids(self) -> list[int]:
        if self._proc is None:
            return []
        root_pid = self._proc.pid
        alive: set[int] = set()
        try:
            proc = psutil.Process(root_pid)
            if proc.is_running() and proc.status() != psutil.STATUS_ZOMBIE:
                alive.add(proc.pid)
                for child in proc.children(recursive=True):
                    try:
                        if child.is_running() and child.status() != psutil.STATUS_ZOMBIE:
                            alive.add(child.pid)
                    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                        continue
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
        return sorted(alive)

    def send_request(
        self,
        payload: dict[str, Any],
        *,
        timeout: float | None = None,
        max_timeout: float | None = None,
    ) -> dict[str, Any]:
        if self._proc is None or self._proc.stdin is None or self._proc.stdout is None:
            raise FatalError("Worker subprocess is not running.")
        if self._proc.poll() is not None:
            stderr_text = self._read_stderr_safe()
            raise FatalError(f"Worker subprocess exited unexpectedly: {stderr_text}")

        wire = json.dumps(payload, ensure_ascii=False) + "\n"
        try:
            self._proc.stdin.write(wire)
            self._proc.stdin.flush()
        except OSError as exc:
            stderr_text = self._read_stderr_safe()
            raise FatalError(f"Failed to send IPC request to worker: {exc} ({stderr_text})") from exc

        started = time.monotonic()
        while True:
            effective_timeout = timeout
            if max_timeout is not None:
                remaining = max_timeout - (time.monotonic() - started)
                if remaining <= 0.0:
                    raise FatalError(f"Worker IPC timed out after {max_timeout:.1f}s.")
                effective_timeout = (
                    remaining if effective_timeout is None else min(effective_timeout, remaining)
                )

            line = self._readline(timeout=effective_timeout)
            if not line:
                stderr_text = self._read_stderr_safe()
                raise FatalError(f"Worker closed stdout before responding: {stderr_text}")

            try:
                response = json.loads(line)
            except json.JSONDecodeError as exc:
                raise FatalError(f"Malformed JSON from worker: {line!r}") from exc
            if not isinstance(response, dict):
                raise FatalError(f"Expected JSON object from worker, got: {type(response).__name__}")
            if response.get("status") == "heartbeat":
                continue
            return response

    def stop(self, timeout_sec: float = 3.0) -> None:
        """Bounded <=3s shutdown: SHUTDOWN IPC (<=1.5s) -> SIGTERM pgid (<=1.5s) -> SIGKILL pgid -> waitpid."""
        proc = self._proc
        if proc is None:
            return

        total_budget = max(0.2, min(float(timeout_sec), 3.0))
        graceful_budget = min(1.5, total_budget / 2.0)
        sigterm_budget = min(1.5, total_budget - graceful_budget)

        tracked_pids = self._snapshot_tracked_pids(proc.pid)
        pgid = self._pgid if self._pgid is not None else proc.pid

        try:
            # Phase 1: Graceful JSON SHUTDOWN command (<=1.5s)
            if proc.poll() is None and proc.stdin is not None:
                try:
                    proc.stdin.write(json.dumps({"cmd": "SHUTDOWN"}) + "\n")
                    proc.stdin.flush()
                except OSError:
                    pass
                try:
                    proc.stdin.close()
                except OSError:
                    pass

            if not self._wait_all_exited(proc, tracked_pids, graceful_budget):
                # Phase 2: SIGTERM to process group and any tracked children (<=1.5s)
                tracked_pids |= self._snapshot_tracked_pids(proc.pid)
                self._signal_group_and_pids(pgid, tracked_pids, signal.SIGTERM)
                if not self._wait_all_exited(proc, tracked_pids, sigterm_budget):
                    # Phase 3: SIGKILL to process group and reap
                    tracked_pids |= self._snapshot_tracked_pids(proc.pid)
                    self._signal_group_and_pids(pgid, tracked_pids, signal.SIGKILL)
                    self._reap_all(proc, tracked_pids)

            self._reap_all(proc, tracked_pids)
            self._verify_no_survivors(tracked_pids)
        finally:
            self._close_pipes(proc)
            self._proc = None
            self._pgid = None

    def _readline(self, *, timeout: float | None) -> str:
        assert self._proc is not None and self._proc.stdout is not None
        if timeout is None:
            return self._proc.stdout.readline()

        selector = selectors.DefaultSelector()
        try:
            selector.register(self._proc.stdout, selectors.EVENT_READ)
            events = selector.select(timeout=timeout)
            if not events:
                raise FatalError(f"Worker IPC timed out after {timeout:.1f}s.")
            return self._proc.stdout.readline()
        finally:
            selector.close()

    def _read_stderr_safe(self) -> str:
        if self._proc is None or self._proc.stderr is None:
            return ""
        if self._proc.poll() is None:
            return ""
        try:
            return self._proc.stderr.read().strip()[-500:]
        except OSError:
            return ""

    def _snapshot_tracked_pids(self, root_pid: int) -> set[int]:
        pids: set[int] = {root_pid}
        try:
            parent = psutil.Process(root_pid)
            for child in parent.children(recursive=True):
                pids.add(child.pid)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
        return pids

    def _wait_all_exited(
        self,
        proc: subprocess.Popen[str],
        tracked_pids: set[int],
        budget_sec: float,
    ) -> bool:
        deadline = time.monotonic() + max(0.0, budget_sec)
        while True:
            proc.poll()
            if proc.returncode is not None and not _any_pid_alive(tracked_pids):
                return True
            if time.monotonic() >= deadline:
                return False
            time.sleep(0.02)

    def _signal_group_and_pids(
        self,
        pgid: int,
        tracked_pids: set[int],
        sig: signal.Signals,
    ) -> None:
        try:
            os.killpg(pgid, sig)
        except ProcessLookupError:
            pass
        except PermissionError:
            pass
        for pid in list(tracked_pids):
            try:
                os.kill(pid, sig)
            except (ProcessLookupError, PermissionError):
                continue

    def _reap_all(self, proc: subprocess.Popen[str], tracked_pids: set[int]) -> None:
        if proc.poll() is None:
            try:
                proc.wait(timeout=0.5)
            except subprocess.TimeoutExpired:
                pass
        for pid in list(tracked_pids):
            if pid == proc.pid:
                continue
            try:
                os.waitpid(pid, os.WNOHANG)
            except ChildProcessError:
                continue

    def _verify_no_survivors(self, tracked_pids: set[int]) -> None:
        deadline = time.monotonic() + 0.3
        while _any_pid_alive(tracked_pids) and time.monotonic() < deadline:
            time.sleep(0.01)
        survivors = [pid for pid in sorted(tracked_pids) if _is_pid_alive(pid)]
        if survivors:
            raise RuntimeError(f"Worker PIDs survived SIGKILL shutdown: {survivors}")

    def _close_pipes(self, proc: subprocess.Popen[str]) -> None:
        for pipe in (proc.stdin, proc.stdout, proc.stderr):
            if pipe is not None:
                try:
                    pipe.close()
                except OSError:
                    pass


def _is_pid_alive(pid: int) -> bool:
    if not psutil.pid_exists(pid):
        return False
    try:
        return psutil.Process(pid).status() != psutil.STATUS_ZOMBIE
    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
        return False


def _any_pid_alive(pids: set[int]) -> bool:
    return any(_is_pid_alive(pid) for pid in pids)
