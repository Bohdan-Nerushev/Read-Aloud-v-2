"""OS-level memory, child-process, and GPU VRAM release verification tests."""

from __future__ import annotations

import asyncio
import gc
import math
import shutil
import struct
import subprocess
import sys
import textwrap
import time
import wave
from pathlib import Path
from typing import Any

import psutil
import pytest

from read_aloud.application.event_bus import EventBus
from read_aloud.application.orchestrator import JobOrchestrator
from read_aloud.application.use_cases.enqueue_job import EnqueueJobUseCase
from read_aloud.application.use_cases.import_txt import ImportTxtUseCase
from read_aloud.domain.configs import ExportConfig, ExportFormat
from read_aloud.domain.models import EngineSnapshot, JobStatus
from read_aloud.infrastructure.audio.ffmpeg_processor import FfmpegAudioProcessor
from read_aloud.infrastructure.monitoring.resource_monitor import ResourceMonitor
from read_aloud.infrastructure.persistence.sqlite_repo import SqliteJobRepository
from read_aloud.infrastructure.persistence.workspace_manager import JobWorkspaceManager
from read_aloud.infrastructure.tts.chatterbox import ChatterboxPlugin
from read_aloud.infrastructure.tts.edge import EdgePipeline, EdgePlugin
from read_aloud.infrastructure.tts.gpu_lock import SingleGpuSlotLock
from read_aloud.infrastructure.tts.piper import PiperPlugin
from read_aloud.infrastructure.tts.registry import EngineRegistry
from read_aloud.infrastructure.tts.worker_host import SubprocessWorkerHost
from read_aloud.infrastructure.validation.txt_validator import validate_and_read_txt

pytestmark = pytest.mark.memory


def _generate_sine_wav_bytes(duration_sec: float = 0.2, sample_rate: int = 24000) -> bytes:
    import io

    n_samples = int(duration_sec * sample_rate)
    samples = [
        int(12000 * math.sin(2.0 * math.pi * 440.0 * i / sample_rate))
        for i in range(n_samples)
    ]
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack(f"<{n_samples}h", *samples))
    return buf.getvalue()


def _write_worker_with_memory_alloc(
    script_path: Path,
    *,
    alloc_mb: int = 12,
    delay_sec: float = 0.0,
) -> Path:
    """Create a real subprocess worker that allocates RAM and writes valid WAV chunks."""
    script_path.write_text(
        textwrap.dedent(
            f"""
            import json, math, struct, sys, time, wave
            from pathlib import Path

            # Retain an explicit buffer while active so psutil RSS is measurable
            _HOLD = bytearray({alloc_mb} * 1024 * 1024)

            def write_tone_wav(path_str: str) -> None:
                p = Path(path_str)
                p.parent.mkdir(parents=True, exist_ok=True)
                sr = 24000
                n = int(0.15 * sr)
                frames = struct.pack(
                    f"<{{n}}h",
                    *(int(12000 * math.sin(2.0 * math.pi * 440.0 * i / sr)) for i in range(n)),
                )
                with wave.open(str(p), "wb") as wf:
                    wf.setnchannels(1)
                    wf.setsampwidth(2)
                    wf.setframerate(sr)
                    wf.writeframes(frames)

            for raw in sys.stdin:
                req = json.loads(raw)
                cmd = req.get("cmd")
                if cmd == "SHUTDOWN":
                    sys.stdout.write(json.dumps({{"status": "ok"}}) + "\\n")
                    sys.stdout.flush()
                    break
                if cmd == "INIT":
                    sys.stdout.write(json.dumps({{"status": "ok"}}) + "\\n")
                    sys.stdout.flush()
                elif cmd == "SYNTHESIZE":
                    if {delay_sec!r} > 0:
                        time.sleep({delay_sec!r})
                    write_tone_wav(req["output_path"])
                    sys.stdout.write(
                        json.dumps({{"status": "ok", "output_path": req["output_path"]}}) + "\\n"
                    )
                    sys.stdout.flush()
            """
        ),
        encoding="utf-8",
    )
    return script_path


def _assert_no_surviving_children(timeout_sec: float = 5.0) -> None:
    """Assert current process has zero surviving recursive child processes within budget."""
    proc = psutil.Process()
    deadline = time.monotonic() + timeout_sec
    while time.monotonic() < deadline:
        alive = [
            c
            for c in proc.children(recursive=True)
            if c.is_running() and c.status() != psutil.STATUS_ZOMBIE
        ]
        if not alive:
            return
        time.sleep(0.05)
    remaining = [(c.pid, c.name(), c.status()) for c in proc.children(recursive=True)]
    pytest.fail(f"Surviving child processes after shutdown: {remaining}")


def _make_orchestrator(tmp_path: Path, edge_wav: bytes | None = None):
    gpu_lock = SingleGpuSlotLock()
    bus = EventBus()
    ws_mgr = JobWorkspaceManager(tmp_path / "jobs")
    repo = SqliteJobRepository(tmp_path / "state.db")
    audio = FfmpegAudioProcessor()
    monitor = ResourceMonitor()
    registry = EngineRegistry()
    registry.register(PiperPlugin(python_executable=Path(sys.executable), gpu_lock=gpu_lock))
    registry.register(ChatterboxPlugin(python_executable=Path(sys.executable), gpu_lock=gpu_lock))

    if edge_wav is not None:

        class _MockCommunicate:
            def __init__(self, **kwargs: Any) -> None:
                self.kwargs = kwargs

            async def stream(self):  # type: ignore[no-untyped-def]
                await asyncio.sleep(0.005)
                yield {"type": "audio", "data": edge_wav}

        class _TestEdgePlugin(EdgePlugin):
            def create_pipeline(self, config: dict[str, Any], workspace: Path) -> EdgePipeline:
                return EdgePipeline(
                    config=config,
                    workspace=workspace,
                    communicate_factory=_MockCommunicate,
                )

        registry.register(_TestEdgePlugin())
    else:
        registry.register(EdgePlugin())

    orchestrator = JobOrchestrator(
        repo=repo,
        audio_processor=audio,
        monitor=monitor,
        registry=registry,
        event_bus=bus,
        workspace_cleaner=ws_mgr.delete_workspace,
    )
    return (
        repo,
        ws_mgr,
        bus,
        monitor,
        orchestrator,
        ImportTxtUseCase(validate_and_read_txt),
        EnqueueJobUseCase(repo, ws_mgr, event_bus=bus),
    )


def test_zero_surviving_children_across_completion_pause_cancel_and_manual_unload(
    tmp_path: Path,
) -> None:
    worker = _write_worker_with_memory_alloc(tmp_path / "worker.py", alloc_mb=8)
    repo, _ws, bus, _monitor, orchestrator, import_uc, enqueue_uc = _make_orchestrator(tmp_path)

    try:
        txt = tmp_path / "sample.txt"
        txt.write_text(
            "First sentence of a memory verification test. "
            "Second sentence keeps the chunk realistic and clean.\n\n"
            "Second paragraph ensures multiple chunks for mid-job pause and cancel checks. "
            "Another sentence completes the second paragraph nicely.",
            encoding="utf-8",
        )
        imported = import_uc.execute(txt)
        final_dir = tmp_path / "final"
        snap = EngineSnapshot(
            engine_id="piper",
            display_name="Piper TTS",
            config={
                "model_path": str(tmp_path / "voice.onnx"),
                "workers": 2,
                "worker_command": [sys.executable, str(worker)],
            },
        )

        # 1. Job completion -> auto unload -> zero children within <= 5s
        j1 = enqueue_uc.execute(
            source_path=imported.source_path,
            chunks=imported.chunks,
            engine_snapshot=snap,
            export_config=ExportConfig(output_dir=final_dir, output_name="complete_mem"),
        )
        t0 = time.monotonic()
        assert orchestrator.run_job(j1.id) == JobStatus.COMPLETED
        assert (time.monotonic() - t0) < 10.0
        _assert_no_surviving_children(timeout_sec=5.0)
        assert orchestrator.get_metrics().status == "not_active"
        assert orchestrator.get_metrics().ram_rss_mb == 0.0

        # 2. Mid-job Pause -> worker unloaded within <= 5s
        j2 = enqueue_uc.execute(
            source_path=imported.source_path,
            chunks=imported.chunks,
            engine_snapshot=snap,
            export_config=ExportConfig(output_dir=final_dir, output_name="pause_mem"),
        )
        paused_once = {"done": False}

        def _pause_on_first_chunk(_topic: str, payload: dict[str, Any]) -> None:
            if not paused_once["done"] and payload.get("job_id") == j2.id:
                paused_once["done"] = True
                orchestrator.pause_job(j2.id)

        bus.subscribe("job_progress", _pause_on_first_chunk)
        assert orchestrator.run_job(j2.id) == JobStatus.PAUSED
        bus.unsubscribe(_pause_on_first_chunk, "job_progress")
        _assert_no_surviving_children(timeout_sec=5.0)
        assert orchestrator.get_metrics().status == "not_active"

        # 3. Mid-job Cancel -> worker unloaded & workspace deleted within <= 5s
        j3 = enqueue_uc.execute(
            source_path=imported.source_path,
            chunks=imported.chunks,
            engine_snapshot=snap,
            export_config=ExportConfig(output_dir=final_dir, output_name="cancel_mem"),
        )
        cancelled_once = {"done": False}

        def _cancel_on_first_chunk(_topic: str, payload: dict[str, Any]) -> None:
            if not cancelled_once["done"] and payload.get("job_id") == j3.id:
                cancelled_once["done"] = True
                orchestrator.cancel_job(j3.id)

        bus.subscribe("job_progress", _cancel_on_first_chunk)
        assert orchestrator.run_job(j3.id) == JobStatus.CANCELLED
        bus.unsubscribe(_cancel_on_first_chunk, "job_progress")
        assert not j3.workspace_dir.exists()
        _assert_no_surviving_children(timeout_sec=5.0)

        # 4. Manual unload of active worker host within <= 3.0s budget (hard assert <= 5.0s)
        host = SubprocessWorkerHost([sys.executable, str(worker)])
        host.start()
        assert host.send_request({"cmd": "INIT"})["status"] == "ok"
        assert len(host.get_pids()) >= 1
        t_stop = time.monotonic()
        host.stop(timeout_sec=3.0)
        elapsed = time.monotonic() - t_stop
        assert elapsed <= 5.0
        assert host.get_pids() == []
        _assert_no_surviving_children(timeout_sec=5.0)
    finally:
        orchestrator.shutdown()
        repo.close()


@pytest.mark.gpu
def test_gpu_vram_zero_mib_after_worker_shutdown(tmp_path: Path) -> None:
    """Verify ResourceMonitor and nvidia-smi report 0 MiB VRAM for our worker PIDs after shutdown."""
    worker = _write_worker_with_memory_alloc(tmp_path / "gpu_worker.py", alloc_mb=8)
    monitor = ResourceMonitor()
    host = SubprocessWorkerHost([sys.executable, str(worker)])
    host.start()
    try:
        resp = host.send_request({"cmd": "INIT"})
        assert resp["status"] == "ok"
        worker_pids = host.get_pids()
        assert len(worker_pids) >= 1

        active_metrics = monitor.sample(worker_pids, engine_id="chatterbox", device="cuda")
        assert active_metrics.status == "active"
        assert active_metrics.ram_rss_mb > 0.0

        t0 = time.monotonic()
        host.stop(timeout_sec=3.0)
        assert (time.monotonic() - t0) <= 5.0
    finally:
        if host.is_alive():
            host.stop(timeout_sec=3.0)

    _assert_no_surviving_children(timeout_sec=5.0)
    after_metrics = monitor.sample(worker_pids, engine_id="chatterbox", device="cuda")
    assert after_metrics.status == "not_active"
    assert after_metrics.ram_rss_mb == 0.0
    assert after_metrics.vram_used_mb == 0.0
    assert monitor.get_gpu_vram_used_mb(pids=worker_pids) == 0.0

    # Cross-check directly with nvidia-smi when GPU driver is present
    nvidia_smi = shutil.which("nvidia-smi")
    if nvidia_smi:
        proc = subprocess.run(
            [
                nvidia_smi,
                "--query-compute-apps=pid,used_memory",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0
        for line in proc.stdout.splitlines():
            parts = [p.strip() for p in line.split(",")]
            if len(parts) >= 2 and parts[0].isdigit():
                assert int(parts[0]) not in set(worker_pids)


def test_sequential_chatterbox_gpu_to_piper_cpu_to_edge_switching_and_rss_delta(
    tmp_path: Path,
) -> None:
    """Verify full unload between Chatterbox GPU -> Piper CPU -> Edge and <= 15 MiB host RSS delta."""
    cb_worker = _write_worker_with_memory_alloc(tmp_path / "cb_worker.py", alloc_mb=16)
    piper_worker = _write_worker_with_memory_alloc(tmp_path / "piper_worker.py", alloc_mb=16)
    edge_wav = _generate_sine_wav_bytes(duration_sec=0.2)

    repo, _ws, bus, _monitor, orchestrator, import_uc, enqueue_uc = _make_orchestrator(
        tmp_path, edge_wav=edge_wav
    )
    unloaded_events: list[dict[str, Any]] = []
    bus.subscribe("engine_unloaded", lambda _t, payload: unloaded_events.append(payload))

    try:
        txt = tmp_path / "switch.txt"
        txt.write_text(
            "Sequential engine switching test sentence for memory isolation.",
            encoding="utf-8",
        )
        imported = import_uc.execute(txt)
        final_dir = tmp_path / "final"

        # Warm up baseline before measuring RSS delta across cycles
        gc.collect()
        rss_before_mb = psutil.Process().memory_info().rss / (1024 * 1024)

        for cycle in range(2):
            j_cb = enqueue_uc.execute(
                source_path=imported.source_path,
                chunks=imported.chunks,
                engine_snapshot=EngineSnapshot(
                    engine_id="chatterbox",
                    display_name="Chatterbox Multilingual TTS",
                    config={
                        "language_id": "en",
                        "device": "cuda",
                        "worker_command": [sys.executable, str(cb_worker)],
                    },
                ),
                export_config=ExportConfig(
                    output_dir=final_dir, output_name=f"cb_{cycle}"
                ),
            )
            j_piper = enqueue_uc.execute(
                source_path=imported.source_path,
                chunks=imported.chunks,
                engine_snapshot=EngineSnapshot(
                    engine_id="piper",
                    display_name="Piper TTS",
                    config={
                        "model_path": str(tmp_path / "voice.onnx"),
                        "workers": 2,
                        "worker_command": [sys.executable, str(piper_worker)],
                    },
                ),
                export_config=ExportConfig(
                    output_dir=final_dir, output_name=f"piper_{cycle}"
                ),
            )
            j_edge = enqueue_uc.execute(
                source_path=imported.source_path,
                chunks=imported.chunks,
                engine_snapshot=EngineSnapshot(
                    engine_id="edge",
                    display_name="Microsoft Edge TTS",
                    config={
                        "voice": "en-US-EmmaMultilingualNeural",
                        "concurrency": 3,
                        "jitter_min": 0.0,
                        "jitter_max": 0.0,
                    },
                ),
                export_config=ExportConfig(
                    output_dir=final_dir, output_name=f"edge_{cycle}"
                ),
            )

            results = orchestrator.run_queue()
            assert results == [
                (j_cb.id, JobStatus.COMPLETED),
                (j_piper.id, JobStatus.COMPLETED),
                (j_edge.id, JobStatus.COMPLETED),
            ]
            _assert_no_surviving_children(timeout_sec=5.0)
            metrics = orchestrator.get_metrics()
            assert metrics.status == "not_active"
            assert metrics.ram_rss_mb == 0.0
            assert metrics.vram_used_mb == 0.0

        # Every engine switch emitted an engine_unloaded event with zero RAM/VRAM
        unloaded_engines = [ev["engine_id"] for ev in unloaded_events]
        assert "chatterbox" in unloaded_engines
        assert "piper" in unloaded_engines
        assert "edge" in unloaded_engines
        for ev in unloaded_events:
            m = ev["metrics"]
            assert m.status == "not_active"
            assert m.ram_rss_mb == 0.0
            assert m.vram_used_mb == 0.0

        gc.collect()
        rss_after_mb = psutil.Process().memory_info().rss / (1024 * 1024)
        rss_delta_mb = rss_after_mb - rss_before_mb
        assert rss_delta_mb <= 15.0, (
            f"Host process RSS grew by {rss_delta_mb:.2f} MiB (> 15.0 MiB budget)"
        )
    finally:
        orchestrator.shutdown()
        repo.close()
