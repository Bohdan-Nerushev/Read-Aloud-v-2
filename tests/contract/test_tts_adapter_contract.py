"""Parameterized TTS adapter contract suite + Edge 403/429 & Chatterbox OOM tests."""

from __future__ import annotations

import asyncio
import sys
import textwrap
import time
from pathlib import Path
from typing import Any

import pytest

from read_aloud.domain.errors import FatalError, OomError, TransientError
from read_aloud.domain.models import Chunk
from read_aloud.domain.ports import TtsEnginePlugin, TtsPipeline
from read_aloud.infrastructure.tts.chatterbox import (
    CHATTERBOX_SUPPORTED_LANGUAGES,
    ChatterboxPlugin,
)
from read_aloud.infrastructure.tts.edge import EdgePipeline, EdgePlugin
from read_aloud.infrastructure.tts.gpu_lock import SingleGpuSlotLock
from read_aloud.infrastructure.tts.piper import PiperPlugin
from read_aloud.infrastructure.tts.piper.worker import _compute_onnx_threads
from read_aloud.infrastructure.tts.registry import EngineRegistry


def _write_mock_subprocess_worker(script_path: Path, *, oom_on_synth: bool = False) -> Path:
    script_path.write_text(
        textwrap.dedent(
            f"""
            import json, os, sys, wave
            from pathlib import Path

            def write_wav(path_str: str) -> None:
                p = Path(path_str)
                p.parent.mkdir(parents=True, exist_ok=True)
                with wave.open(str(p), "wb") as wf:
                    wf.setnchannels(1)
                    wf.setsampwidth(2)
                    wf.setframerate(24000)
                    wf.writeframes(b"\\x00\\x00" * 240)

            for raw in sys.stdin:
                req = json.loads(raw)
                cmd = req.get("cmd")
                if cmd == "SHUTDOWN":
                    sys.stdout.write(json.dumps({{"status": "ok"}}) + "\\n")
                    sys.stdout.flush()
                    break
                if cmd == "INIT":
                    sys.stdout.write(json.dumps({{"status": "ok", "env_alloc": os.environ.get("PYTORCH_CUDA_ALLOC_CONF", "")}}) + "\\n")
                    sys.stdout.flush()
                elif cmd == "SYNTHESIZE":
                    if {oom_on_synth!r}:
                        sys.stdout.write(json.dumps({{"status": "oom", "error": "CUDA out of memory"}}) + "\\n")
                        sys.stdout.flush()
                        sys.exit(2)
                    write_wav(req["output_path"])
                    sys.stdout.write(json.dumps({{"status": "ok", "output_path": req["output_path"]}}) + "\\n")
                    sys.stdout.flush()
                elif cmd == "SYNTHESIZE_BATCH":
                    outs = []
                    for item in req["items"]:
                        write_wav(item["output_path"])
                        outs.append(item["output_path"])
                    sys.stdout.write(json.dumps({{"status": "ok", "output_paths": outs}}) + "\\n")
                    sys.stdout.flush()
            """
        ),
        encoding="utf-8",
    )
    return script_path


class _MockEdgeCommunicate:
    def __init__(self, **kwargs: Any) -> None:
        self.kwargs = kwargs

    async def stream(self):  # type: ignore[no-untyped-def]
        assert self.kwargs.get("connector") is None
        await asyncio.sleep(0.01)
        yield {"type": "audio", "data": b"ID3mock-edge-audio"}


class _FourthMockPipeline:
    @property
    def engine_id(self) -> str:
        return "fourth_custom"

    def start(self) -> None:
        pass

    def synthesize_chunk(self, chunk: Chunk, output_path: Path) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(b"RIFFfourth")
        return output_path

    def stop(self, timeout_sec: float = 3.0) -> None:
        pass

    def get_worker_pids(self) -> list[int]:
        return []


class _FourthMockPlugin:
    @property
    def engine_id(self) -> str:
        return "fourth_custom"

    @property
    def display_name(self) -> str:
        return "Fourth Custom TTS"

    @property
    def is_local(self) -> bool:
        return False

    def requires_gpu(self, config: dict[str, Any]) -> bool:
        return False

    def supported_languages(self) -> tuple[str, ...]:
        return ("en", "uk")

    def validate_config(self, config: dict[str, Any]) -> list[str]:
        return [] if config.get("voice") else ["voice required"]

    def create_pipeline(self, config: dict[str, Any], workspace: Path) -> _FourthMockPipeline:
        return _FourthMockPipeline()


@pytest.mark.parametrize("engine_kind", ["piper", "chatterbox", "edge", "fourth_custom"])
def test_tts_adapter_contract(engine_kind: str, tmp_path: Path) -> None:
    gpu_lock = SingleGpuSlotLock()
    worker_script = _write_mock_subprocess_worker(tmp_path / f"{engine_kind}_worker.py")

    if engine_kind == "piper":
        plugin: TtsEnginePlugin = PiperPlugin(gpu_lock=gpu_lock)
        valid_cfg: dict[str, Any] = {
            "model_path": str(tmp_path / "voice.onnx"),
            "workers": 2,
            "use_cuda": False,
            "worker_command": [sys.executable, str(worker_script)],
        }
        invalid_cfg: dict[str, Any] = {"model_path": "", "workers": 9}
    elif engine_kind == "chatterbox":
        plugin = ChatterboxPlugin(gpu_lock=gpu_lock)
        valid_cfg = {
            "language_id": "en",
            "device": "cuda",
            "worker_command": [sys.executable, str(worker_script)],
        }
        invalid_cfg = {"language_id": "uk", "device": "tpu"}
    elif engine_kind == "edge":
        plugin = EdgePlugin()
        valid_cfg = {
            "voice": "en-US-EmmaMultilingualNeural",
            "concurrency": 3,
            "jitter_min": 0.0,
            "jitter_max": 0.0,
            "communicate_factory": _MockEdgeCommunicate,
        }
        invalid_cfg = {"voice": "", "concurrency": 10}
    else:
        plugin = _FourthMockPlugin()
        valid_cfg = {"voice": "custom-1"}
        invalid_cfg = {"voice": ""}

    assert isinstance(plugin, TtsEnginePlugin)
    assert plugin.engine_id == engine_kind
    assert plugin.display_name
    assert len(plugin.supported_languages()) > 0
    assert plugin.validate_config(valid_cfg) == []
    assert len(plugin.validate_config(invalid_cfg)) >= 1

    registry = EngineRegistry()
    registry.register(plugin)
    assert registry.get(engine_kind) is plugin

    pipeline = plugin.create_pipeline(valid_cfg, tmp_path)
    assert isinstance(pipeline, TtsPipeline)
    assert pipeline.engine_id == engine_kind

    pipeline.start()
    try:
        if plugin.is_local:
            assert len(pipeline.get_worker_pids()) >= 1
        out_path = tmp_path / f"{engine_kind}_chunk_0.wav"
        result = pipeline.synthesize_chunk(Chunk(0, "Hello contract test."), out_path)
        assert result == out_path
        assert out_path.is_file()
        assert out_path.stat().st_size > 0
    finally:
        pipeline.stop(timeout_sec=3.0)

    assert pipeline.get_worker_pids() == []
    assert not gpu_lock.is_locked


def test_chatterbox_languages_and_cuda_oom_clean_kill(tmp_path: Path) -> None:
    expected_23 = (
        "ar", "da", "de", "el", "en", "es", "fi", "fr", "he", "hi", "it",
        "ja", "ko", "ms", "nl", "no", "pl", "pt", "ru", "sv", "sw", "tr", "zh",
    )
    assert CHATTERBOX_SUPPORTED_LANGUAGES == expected_23
    assert len(CHATTERBOX_SUPPORTED_LANGUAGES) == 23
    assert "uk" not in CHATTERBOX_SUPPORTED_LANGUAGES

    gpu_lock = SingleGpuSlotLock()
    oom_worker = _write_mock_subprocess_worker(tmp_path / "oom_worker.py", oom_on_synth=True)
    plugin = ChatterboxPlugin(gpu_lock=gpu_lock)
    pipeline = plugin.create_pipeline(
        {
            "language_id": "en",
            "device": "cuda",
            "worker_command": [sys.executable, str(oom_worker)],
        },
        tmp_path,
    )
    pipeline.start()
    assert gpu_lock.current_owner == "chatterbox-gpu"

    # Piper-CUDA must be blocked while Chatterbox GPU holds the lock.
    piper_cuda = PiperPlugin(gpu_lock=gpu_lock).create_pipeline(
        {
            "model_path": str(tmp_path / "voice.onnx"),
            "workers": 2,
            "use_cuda": True,
            "worker_command": [sys.executable, str(oom_worker)],
        },
        tmp_path,
    )
    with pytest.raises(FatalError, match="GPU slot is already held"):
        piper_cuda.start()

    with pytest.raises(OomError, match="CUDA out of memory"):
        pipeline.synthesize_chunk(Chunk(0, "Trigger OOM"), tmp_path / "out.wav")

    # OOM must immediately terminate worker and release GPU lock.
    assert pipeline.get_worker_pids() == []
    assert not gpu_lock.is_locked


def test_edge_403_fatal_fails_fast_with_upgrade_hint(tmp_path: Path) -> None:
    calls = 0

    class _Http403Error(Exception):
        status = 403

    class _Fail403Communicate:
        def __init__(self, **kwargs: Any) -> None:
            pass

        async def stream(self):  # type: ignore[no-untyped-def]
            nonlocal calls
            calls += 1
            raise _Http403Error("403 Invalid response status")
            yield  # pragma: no cover

    pipeline = EdgePipeline(
        config={
            "voice": "en-US-EmmaMultilingualNeural",
            "concurrency": 2,
            "jitter_min": 0.0,
            "jitter_max": 0.0,
            "max_retries": 3,
            "base_backoff_sec": 0.01,
        },
        workspace=tmp_path,
        communicate_factory=_Fail403Communicate,
    )
    pipeline.start()
    try:
        with pytest.raises(FatalError, match="edge-tts"):
            pipeline.synthesize_chunk(Chunk(0, "Test 403"), tmp_path / "chunk.mp3")
    finally:
        pipeline.stop()

    assert calls == 1  # Fail fast: zero retries on HTTP 403.


def test_edge_429_backoff_and_semaphore_concurrency(tmp_path: Path) -> None:
    attempts = 0
    active_now = 0
    peak_active = 0

    class _Http429Error(Exception):
        status = 429

    class _Flaky429Communicate:
        def __init__(self, **kwargs: Any) -> None:
            pass

        async def stream(self):  # type: ignore[no-untyped-def]
            nonlocal attempts, active_now, peak_active
            active_now += 1
            peak_active = max(peak_active, active_now)
            try:
                attempts += 1
                my_attempt = attempts
                await asyncio.sleep(0.02)
                if my_attempt == 1:
                    raise _Http429Error("429 Too Many Requests")
                yield {"type": "audio", "data": b"audio-bytes"}
            finally:
                active_now -= 1

    post_processed: list[int] = []
    pipeline = EdgePipeline(
        config={
            "voice": "en-US-EmmaMultilingualNeural",
            "concurrency": 2,
            "jitter_min": 0.0,
            "jitter_max": 0.0,
            "max_retries": 2,
            "base_backoff_sec": 0.02,
        },
        workspace=tmp_path,
        communicate_factory=_Flaky429Communicate,
    )
    pipeline.start()
    try:
        items = [(Chunk(i, f"Chunk {i}"), tmp_path / f"c{i}.mp3") for i in range(4)]
        paths = pipeline.synthesize_batch(
            items, post_processor=lambda c, _p: post_processed.append(c.index)
        )
        assert len(paths) == 4
        assert all(p.is_file() and p.read_bytes() == b"audio-bytes" for p in paths)
        assert sorted(post_processed) == [0, 1, 2, 3]
        assert peak_active <= 2
        assert attempts == 5  # 4 chunks + 1 retry after initial 429.
    finally:
        pipeline.stop()


def test_edge_429_exhausted_raises_transient_error(tmp_path: Path) -> None:
    class _Always429Communicate:
        def __init__(self, **kwargs: Any) -> None:
            pass

        async def stream(self):  # type: ignore[no-untyped-def]
            raise RuntimeError("HTTP 429 Too Many Requests")
            yield  # pragma: no cover

    pipeline = EdgePipeline(
        config={
            "voice": "en-US-EmmaMultilingualNeural",
            "concurrency": 1,
            "jitter_min": 0.0,
            "jitter_max": 0.0,
            "max_retries": 1,
            "base_backoff_sec": 0.01,
        },
        workspace=tmp_path,
        communicate_factory=_Always429Communicate,
    )
    pipeline.start()
    try:
        with pytest.raises(TransientError, match="429"):
            pipeline.synthesize_chunk(Chunk(0, "Always 429"), tmp_path / "fail.mp3")
    finally:
        pipeline.stop()


def test_piper_onnx_thread_calculation_is_bounded() -> None:
    assert _compute_onnx_threads(2) >= 1
    assert _compute_onnx_threads(4) >= 1
    assert _compute_onnx_threads(999) == 1
