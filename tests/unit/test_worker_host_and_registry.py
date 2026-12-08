"""Unit tests for SubprocessWorkerHost, ResourceMonitor, SingleGpuSlotLock, and EngineRegistry."""

from __future__ import annotations

import ast
import sys
import textwrap
import time
from importlib import metadata
from pathlib import Path
from typing import Any

import psutil
import pytest

from read_aloud.domain.models import Chunk
from read_aloud.infrastructure.monitoring.resource_monitor import ResourceMonitor
from read_aloud.infrastructure.tts.gpu_lock import SingleGpuSlotLock
from read_aloud.infrastructure.tts.registry import ENTRY_POINT_GROUP, EngineRegistry
from read_aloud.infrastructure.tts.worker_host import SubprocessWorkerHost


def test_resource_monitor_has_no_ml_framework_imports() -> None:
    monitor_path = (
        Path(__file__).resolve().parents[2]
        / "src"
        / "read_aloud"
        / "infrastructure"
        / "monitoring"
        / "resource_monitor.py"
    )
    tree = ast.parse(monitor_path.read_text(encoding="utf-8"))
    forbidden = {"torch", "torchaudio", "onnxruntime", "piper", "chatterbox"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                assert alias.name.split(".")[0] not in forbidden
        elif isinstance(node, ast.ImportFrom) and node.module:
            assert node.module.split(".")[0] not in forbidden


def test_worker_host_graceful_shutdown_and_resource_monitor(tmp_path: Path) -> None:
    worker_script = tmp_path / "echo_worker.py"
    worker_script.write_text(
        textwrap.dedent(
            """
            import json, sys
            for line in sys.stdin:
                req = json.loads(line)
                if req.get("cmd") == "SHUTDOWN":
                    sys.stdout.write(json.dumps({"status": "ok"}) + "\\n")
                    sys.stdout.flush()
                    break
                sys.stdout.write(json.dumps({"status": "ok", "echo": req.get("msg")}) + "\\n")
                sys.stdout.flush()
            """
        ),
        encoding="utf-8",
    )

    monitor = ResourceMonitor()
    host = SubprocessWorkerHost([sys.executable, str(worker_script)])
    host.start()
    try:
        resp = host.send_request({"cmd": "PING", "msg": "hello"}, timeout=5.0)
        assert resp == {"status": "ok", "echo": "hello"}

        pids = host.get_pids()
        assert len(pids) == 1
        active_metrics = monitor.sample(pids, engine_id="test", device="cpu", uptime_sec=1.2)
        assert active_metrics.status == "active"
        assert active_metrics.ram_rss_mb > 0.0
        assert active_metrics.active_workers == 1
    finally:
        started = time.monotonic()
        host.stop(timeout_sec=3.0)
        elapsed = time.monotonic() - started

    assert elapsed <= 3.0
    assert host.get_pids() == []
    for pid in pids:
        assert not psutil.pid_exists(pid)

    idle_metrics = monitor.sample(pids)
    assert idle_metrics.status == "not_active"
    assert idle_metrics.ram_rss_mb == 0.0
    assert idle_metrics.vram_used_mb == 0.0
    assert idle_metrics.active_workers == 0


def test_worker_host_sigkill_kills_stubborn_process_group_within_3s(tmp_path: Path) -> None:
    stubborn_script = tmp_path / "stubborn_worker.py"
    stubborn_script.write_text(
        textwrap.dedent(
            """
            import json, signal, subprocess, sys, time
            signal.signal(signal.SIGTERM, signal.SIG_IGN)
            child = subprocess.Popen(
                [sys.executable, "-c", "import signal, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(60)"]
            )
            sys.stdout.write(json.dumps({"status": "ready", "child_pid": child.pid}) + "\\n")
            sys.stdout.flush()
            while True:
                time.sleep(1.0)
            """
        ),
        encoding="utf-8",
    )

    host = SubprocessWorkerHost([sys.executable, str(stubborn_script)])
    host.start()
    # Read initial ready line directly by sending a dummy ping or waiting for child to appear.
    deadline = time.monotonic() + 3.0
    tracked_pids: list[int] = []
    while time.monotonic() < deadline:
        tracked_pids = host.get_pids()
        if len(tracked_pids) >= 2:
            break
        time.sleep(0.05)
    assert len(tracked_pids) >= 2

    started = time.monotonic()
    host.stop(timeout_sec=1.0)
    elapsed = time.monotonic() - started

    assert elapsed <= 3.0
    assert host.get_pids() == []
    for pid in tracked_pids:
        assert not psutil.pid_exists(pid)


def test_single_gpu_slot_lock_enforces_exclusivity() -> None:
    lock = SingleGpuSlotLock()
    assert not lock.is_locked

    assert lock.acquire("chatterbox-gpu", blocking=False) is True
    assert lock.is_locked
    assert lock.current_owner == "chatterbox-gpu"

    # Second GPU worker (e.g., Piper-CUDA) must be blocked while Chatterbox holds the slot.
    assert lock.acquire("piper-cuda", blocking=False) is False
    with pytest.raises(RuntimeError, match="chatterbox-gpu"):
        with lock.slot("piper-cuda", blocking=False):
            pass

    # Wrong owner cannot release.
    with pytest.raises(RuntimeError, match="Cannot release"):
        lock.release("piper-cuda")

    lock.release("chatterbox-gpu")
    assert not lock.is_locked
    assert lock.current_owner is None

    with lock.slot("piper-cuda", blocking=False):
        assert lock.current_owner == "piper-cuda"
    assert not lock.is_locked


class _FourthMockPipeline:
    @property
    def engine_id(self) -> str:
        return "mock_fourth"

    def start(self) -> None:
        pass

    def synthesize_chunk(self, chunk: Chunk, output_path: Path) -> Path:
        output_path.write_bytes(b"RIFFmock")
        return output_path

    def stop(self, timeout_sec: float = 3.0) -> None:
        pass

    def get_worker_pids(self) -> list[int]:
        return []


class _FourthMockPlugin:
    @property
    def engine_id(self) -> str:
        return "mock_fourth"

    @property
    def display_name(self) -> str:
        return "Fourth Mock Engine"

    @property
    def is_local(self) -> bool:
        return False

    def requires_gpu(self, config: dict[str, Any]) -> bool:
        return False

    def supported_languages(self) -> tuple[str, ...]:
        return ("en", "uk")

    def validate_config(self, config: dict[str, Any]) -> list[str]:
        return []

    def create_pipeline(self, config: dict[str, Any], workspace: Path) -> _FourthMockPipeline:
        return _FourthMockPipeline()


def test_engine_registry_register_and_entry_points_discovery(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class _FakeEntryPoint:
        name = "mock_fourth"
        group = ENTRY_POINT_GROUP

        def load(self) -> type[_FourthMockPlugin]:
            return _FourthMockPlugin

    monkeypatch.setattr(
        metadata,
        "entry_points",
        lambda *, group=None: [_FakeEntryPoint()] if group == ENTRY_POINT_GROUP else [],
    )

    registry = EngineRegistry()
    discovered = registry.discover_entry_points()
    assert len(discovered) == 1
    assert registry.has("mock_fourth")
    plugin = registry.get("mock_fourth")
    assert plugin.display_name == "Fourth Mock Engine"
    assert registry.list_engine_ids() == ["mock_fourth"]

    with pytest.raises(KeyError):
        registry.get("nonexistent")


def test_worker_host_accepts_heartbeats_until_final_response(tmp_path: Path) -> None:
    worker = tmp_path / "heartbeat_worker.py"
    worker.write_text(
        textwrap.dedent(
            """
            import json, sys, time
            for raw in sys.stdin:
                req = json.loads(raw)
                if req.get("cmd") == "SHUTDOWN":
                    sys.stdout.write(json.dumps({"status": "ok"}) + "\\n")
                    sys.stdout.flush()
                    break
                for _ in range(3):
                    time.sleep(0.08)
                    sys.stdout.write(json.dumps({"status": "heartbeat"}) + "\\n")
                    sys.stdout.flush()
                time.sleep(0.05)
                sys.stdout.write(json.dumps({"status": "ok", "value": 42}) + "\\n")
                sys.stdout.flush()
            """
        ),
        encoding="utf-8",
    )
    host = SubprocessWorkerHost([sys.executable, str(worker)])
    host.start()
    try:
        resp = host.send_request({"cmd": "WORK"}, timeout=0.15, max_timeout=1.0)
        assert resp == {"status": "ok", "value": 42}
    finally:
        host.stop(timeout_sec=1.0)


def test_worker_host_enforces_max_timeout_even_with_heartbeats(tmp_path: Path) -> None:
    from read_aloud.domain.errors import FatalError

    worker = tmp_path / "infinite_heartbeat_worker.py"
    worker.write_text(
        textwrap.dedent(
            """
            import json, sys, time
            for raw in sys.stdin:
                req = json.loads(raw)
                if req.get("cmd") == "SHUTDOWN":
                    sys.stdout.write(json.dumps({"status": "ok"}) + "\\n")
                    sys.stdout.flush()
                    break
                while True:
                    time.sleep(0.05)
                    sys.stdout.write(json.dumps({"status": "heartbeat"}) + "\\n")
                    sys.stdout.flush()
            """
        ),
        encoding="utf-8",
    )
    host = SubprocessWorkerHost([sys.executable, str(worker)])
    host.start()
    try:
        with pytest.raises(FatalError, match="Worker IPC timed out"):
            host.send_request({"cmd": "WORK"}, timeout=0.12, max_timeout=0.25)
    finally:
        host.stop(timeout_sec=1.0)


def test_chatterbox_pipeline_adaptive_ipc_timeout(tmp_path: Path) -> None:
    from read_aloud.infrastructure.tts.chatterbox.pipeline import ChatterboxPipeline
    from read_aloud.infrastructure.tts.gpu_lock import SingleGpuSlotLock

    gpu_pipeline = ChatterboxPipeline(
        config={"device": "cuda"},
        workspace=tmp_path,
        python_executable=Path(sys.executable),
        gpu_lock=SingleGpuSlotLock(),
    )
    cpu_pipeline = ChatterboxPipeline(
        config={"device": "cpu"},
        workspace=tmp_path,
        python_executable=Path(sys.executable),
        gpu_lock=SingleGpuSlotLock(),
    )
    assert gpu_pipeline._ipc_timeout_sec == 300.0
    assert gpu_pipeline._ipc_max_timeout_sec == 900.0
    assert cpu_pipeline._ipc_timeout_sec == 600.0
    assert cpu_pipeline._ipc_max_timeout_sec == 1800.0
