"""Unit tests for Chatterbox stability, stderr draining, path validation, and CUDA cache cleanup."""

from __future__ import annotations

import json
import sys
import textwrap
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from read_aloud.domain.errors import FatalError
from read_aloud.domain.models import Chunk
from read_aloud.infrastructure.tts.chatterbox import worker as cb_worker
from read_aloud.infrastructure.tts.chatterbox.pipeline import ChatterboxPipeline
from read_aloud.infrastructure.tts.chatterbox.plugin import ChatterboxPlugin
from read_aloud.infrastructure.tts.gpu_lock import SingleGpuSlotLock
from read_aloud.infrastructure.tts.worker_host import SubprocessWorkerHost


def test_worker_host_drains_large_stderr_without_deadlock_and_bounds_tail(tmp_path: Path) -> None:
    """Writing >64 KB to stderr during active IPC must not deadlock and must keep last 200 lines."""
    worker_script = tmp_path / "noisy_worker.py"
    worker_script.write_text(
        textwrap.dedent(
            """
            import json, sys
            for raw in sys.stdin:
                req = json.loads(raw)
                cmd = req.get("cmd")
                if cmd == "SHUTDOWN":
                    sys.stdout.write(json.dumps({"status": "ok"}) + "\\n")
                    sys.stdout.flush()
                    break
                if cmd == "BURST":
                    # Write >128 KB (250 lines * ~600 bytes) to stderr before replying on stdout.
                    for i in range(250):
                        sys.stderr.write(f"diag-line-{i:03d} " + ("x" * 600) + "\\n")
                    sys.stderr.flush()
                    sys.stdout.write(json.dumps({"status": "ok"}) + "\\n")
                    sys.stdout.flush()
            """
        ),
        encoding="utf-8",
    )

    host = SubprocessWorkerHost([sys.executable, str(worker_script)])
    host.start()
    try:
        resp = host.send_request({"cmd": "BURST"}, timeout=5.0)
        assert resp == {"status": "ok"}

        live_tail = host.stderr_tail()
        lines = live_tail.splitlines()
        assert len(lines) == 200
        assert "diag-line-050" in lines[0]
        assert "diag-line-249" in lines[-1]
    finally:
        host.stop(timeout_sec=3.0)

    # Tail remains accessible after stop() and drain thread is cleaned up.
    assert "diag-line-249" in host.stderr_tail()
    assert getattr(host, "_stderr_thread", None) is None


def test_chatterbox_plugin_validate_config_checks_audio_prompt_path(tmp_path: Path) -> None:
    plugin = ChatterboxPlugin(python_executable=tmp_path / "nonexistent-python")

    # Missing venv must NOT fail validate_config (contract compatibility).
    assert plugin.validate_config({"language_id": "en", "device": "cuda"}) == []

    # Non-existent audio_prompt_path / reference_audio must be rejected.
    missing_file = tmp_path / "missing.wav"
    errs1 = plugin.validate_config({"language_id": "en", "audio_prompt_path": str(missing_file)})
    assert any("audio" in e.lower() or "not found" in e.lower() for e in errs1)

    errs2 = plugin.validate_config({"language_id": "en", "reference_audio": str(missing_file)})
    assert any("audio" in e.lower() or "not found" in e.lower() for e in errs2)

    # Existing reference audio file is accepted.
    existing_file = tmp_path / "ref.wav"
    existing_file.write_bytes(b"RIFF")
    assert plugin.validate_config({"language_id": "en", "audio_prompt_path": str(existing_file)}) == []


def test_chatterbox_pipeline_missing_python_raises_fatal_error(tmp_path: Path) -> None:
    missing_py = tmp_path / "missing" / "python"
    pipeline = ChatterboxPipeline(
        config={"language_id": "en", "device": "cpu"},
        workspace=tmp_path,
        python_executable=missing_py,
        gpu_lock=SingleGpuSlotLock(),
    )

    with pytest.raises(FatalError, match="runtime|python|not found"):
        pipeline.start()


def test_chatterbox_pipeline_includes_stderr_tail_on_init_and_synthesize_failure(
    tmp_path: Path,
) -> None:
    failing_init_script = tmp_path / "fail_init_worker.py"
    failing_init_script.write_text(
        textwrap.dedent(
            """
            import json, sys
            for raw in sys.stdin:
                req = json.loads(raw)
                cmd = req.get("cmd")
                if cmd == "SHUTDOWN":
                    sys.stdout.write(json.dumps({"status": "ok"}) + "\\n")
                    sys.stdout.flush()
                    break
                if cmd == "INIT":
                    sys.stderr.write("init-boom-detail\\n")
                    sys.stderr.flush()
                    sys.stdout.write(json.dumps({"status": "error", "error": "init failed"}) + "\\n")
                    sys.stdout.flush()
            """
        ),
        encoding="utf-8",
    )

    pipeline_init = ChatterboxPipeline(
        config={
            "language_id": "en",
            "device": "cpu",
            "worker_command": [sys.executable, str(failing_init_script)],
        },
        workspace=tmp_path,
        python_executable=Path(sys.executable),
        gpu_lock=SingleGpuSlotLock(),
    )
    with pytest.raises(FatalError, match="init-boom-detail"):
        pipeline_init.start()

    failing_synth_script = tmp_path / "fail_synth_worker.py"
    failing_synth_script.write_text(
        textwrap.dedent(
            """
            import json, sys
            for raw in sys.stdin:
                req = json.loads(raw)
                cmd = req.get("cmd")
                if cmd == "SHUTDOWN":
                    sys.stdout.write(json.dumps({"status": "ok"}) + "\\n")
                    sys.stdout.flush()
                    break
                if cmd == "INIT":
                    sys.stdout.write(json.dumps({"status": "ok", "sample_rate": 24000}) + "\\n")
                    sys.stdout.flush()
                elif cmd == "SYNTHESIZE":
                    sys.stderr.write("synth-boom-detail\\n")
                    sys.stderr.flush()
                    sys.stdout.write(json.dumps({"status": "error", "error": "synth failed"}) + "\\n")
                    sys.stdout.flush()
            """
        ),
        encoding="utf-8",
    )

    pipeline_synth = ChatterboxPipeline(
        config={
            "language_id": "en",
            "device": "cpu",
            "worker_command": [sys.executable, str(failing_synth_script)],
        },
        workspace=tmp_path,
        python_executable=Path(sys.executable),
        gpu_lock=SingleGpuSlotLock(),
    )
    pipeline_synth.start()
    try:
        chunk = Chunk(index=0, text="Hello")
        with pytest.raises(FatalError, match="synth-boom-detail"):
            pipeline_synth.synthesize_chunk(chunk, tmp_path / "out.wav")
    finally:
        pipeline_synth.stop(timeout_sec=3.0)


def test_worker_save_wav_atomic_cleans_tmp_on_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    class _BrokenTensor:
        def detach(self) -> "_BrokenTensor":
            return self

        def cpu(self) -> "_BrokenTensor":
            return self

        def numpy(self) -> Any:
            raise RuntimeError("disk write exploded")

        @property
        def ndim(self) -> int:
            return 1

        def unsqueeze(self, _: int) -> "_BrokenTensor":
            return self

    out_path = tmp_path / "chunk_00001.wav"
    tmp_file = out_path.with_suffix(".wav.tmp")
    # Pre-create tmp_file or simulate failure after torchaudio/wave opens it.
    monkeypatch.setitem(sys.modules, "torchaudio", None)
    monkeypatch.setattr(cb_worker.os, "replace", lambda src, dst: (_ for _ in ()).throw(OSError("replace fail")))

    # Provide minimal numpy stub so wave path writes tmp_file and then os.replace fails.
    class _FakeArray:
        def __mul__(self, _: float) -> "_FakeArray":
            return self

        def astype(self, _: Any) -> "_FakeArray":
            return self

        def tobytes(self) -> bytes:
            return b"\x00\x00" * 10

    class _FakeTensor:
        def detach(self) -> "_FakeTensor":
            return self

        def cpu(self) -> "_FakeTensor":
            return self

        def numpy(self) -> "_FakeTensor":
            return self

        def squeeze(self) -> "_FakeTensor":
            return self

    fake_np = SimpleNamespace(
        int16="int16",
        clip=lambda arr, lo, hi: _FakeArray(),
    )
    monkeypatch.setitem(sys.modules, "numpy", fake_np)

    with pytest.raises(OSError, match="replace fail"):
        cb_worker._save_wav_atomic(_FakeTensor(), 24000, out_path)

    assert not tmp_file.exists()
    assert not out_path.exists()


def test_worker_missing_audio_prompt_cuda_empty_cache_and_stderr_only(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    empty_cache_calls = 0

    class _FakeNoGrad:
        def __enter__(self) -> None:
            return None

        def __exit__(self, *args: Any) -> None:
            return None

    class _FakeCuda:
        @staticmethod
        def is_available() -> bool:
            return True

        @staticmethod
        def empty_cache() -> None:
            nonlocal empty_cache_calls
            empty_cache_calls += 1

    fake_torch = SimpleNamespace(
        cuda=_FakeCuda(),
        inference_mode=lambda: _FakeNoGrad(),
    )

    class _FakeModel:
        sr = 24000

        def generate(self, text: str, **kwargs: Any) -> str:
            return "fake-wav"

    class _FakeChatterbox:
        @staticmethod
        def from_pretrained(device: str = "cuda") -> _FakeModel:
            return _FakeModel()

    monkeypatch.setitem(sys.modules, "torch", fake_torch)
    monkeypatch.setitem(sys.modules, "perth", SimpleNamespace())
    monkeypatch.setitem(
        sys.modules,
        "chatterbox",
        SimpleNamespace(),
    )
    monkeypatch.setitem(
        sys.modules,
        "chatterbox.mtl_tts",
        SimpleNamespace(ChatterboxMultilingualTTS=_FakeChatterbox),
    )
    monkeypatch.setattr(
        cb_worker,
        "_save_wav_atomic",
        lambda wav, sr, out: out.write_bytes(b"RIFF"),
    )

    # Case 1: Missing audio_prompt_path returns error without calling generate.
    missing_prompt = tmp_path / "missing_prompt.wav"
    out_wav = tmp_path / "out.wav"
    stdin_lines_1 = "\n".join(
        [
            json.dumps(
                {
                    "cmd": "INIT",
                    "device": "cuda",
                    "language_id": "en",
                    "audio_prompt_path": str(missing_prompt),
                }
            ),
            json.dumps({"cmd": "SYNTHESIZE", "text": "hello", "output_path": str(out_wav)}),
            json.dumps({"cmd": "SHUTDOWN"}),
        ]
    ) + "\n"
    monkeypatch.setattr(sys, "stdin", iter(stdin_lines_1.splitlines(keepends=True)))
    assert cb_worker.main() == 0

    captured_1 = capsys.readouterr()
    stdout_objs_1 = [json.loads(line) for line in captured_1.out.strip().splitlines()]
    assert stdout_objs_1[0]["status"] == "ok"
    assert stdout_objs_1[1]["status"] == "error"
    assert "not found" in stdout_objs_1[1]["error"].lower()
    assert stdout_objs_1[2]["status"] == "ok"
    assert empty_cache_calls == 0

    # Case 2: Valid synthesis calls torch.cuda.empty_cache() and logs only to stderr.
    stdin_lines_2 = "\n".join(
        [
            json.dumps({"cmd": "INIT", "device": "cuda", "language_id": "en"}),
            json.dumps({"cmd": "SYNTHESIZE", "text": "hello", "output_path": str(out_wav)}),
            json.dumps({"cmd": "SHUTDOWN"}),
        ]
    ) + "\n"
    monkeypatch.setattr(sys, "stdin", iter(stdin_lines_2.splitlines(keepends=True)))
    assert cb_worker.main() == 0

    captured_2 = capsys.readouterr()
    stdout_objs_2 = [json.loads(line) for line in captured_2.out.strip().splitlines()]
    assert [o["status"] for o in stdout_objs_2] == ["ok", "ok", "ok"]
    assert empty_cache_calls == 1
    assert captured_2.err.strip() != ""


def test_worker_caches_prepare_conditionals_and_resets_on_init(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    prepare_calls: list[tuple[str, float]] = []
    generate_calls: list[dict[str, Any]] = []

    class _FakeNoGrad:
        def __enter__(self) -> None:
            return None

        def __exit__(self, *args: Any) -> None:
            return None

    fake_torch = SimpleNamespace(
        cuda=SimpleNamespace(is_available=lambda: False, empty_cache=lambda: None),
        inference_mode=lambda: _FakeNoGrad(),
    )

    class _FakeModel:
        sr = 24000

        def prepare_conditionals(self, wav_fpath: str, exaggeration: float = 0.5) -> None:
            prepare_calls.append((wav_fpath, exaggeration))

        def generate(self, text: str, **kwargs: Any) -> str:
            generate_calls.append({"text": text, **kwargs})
            return "fake-wav"

    class _FakeChatterbox:
        @staticmethod
        def from_pretrained(device: str = "cpu") -> _FakeModel:
            return _FakeModel()

    monkeypatch.setitem(sys.modules, "torch", fake_torch)
    monkeypatch.setitem(sys.modules, "perth", SimpleNamespace())
    monkeypatch.setitem(sys.modules, "chatterbox", SimpleNamespace())
    monkeypatch.setitem(
        sys.modules,
        "chatterbox.mtl_tts",
        SimpleNamespace(ChatterboxMultilingualTTS=_FakeChatterbox),
    )
    monkeypatch.setattr(
        cb_worker,
        "_save_wav_atomic",
        lambda wav, sr, out: out.write_bytes(b"RIFF"),
    )

    prompt_wav = tmp_path / "ref.wav"
    prompt_wav.write_bytes(b"RIFF")
    out_1 = tmp_path / "c1.wav"
    out_2 = tmp_path / "c2.wav"
    out_3 = tmp_path / "c3.wav"

    stdin_lines = "\n".join(
        [
            json.dumps(
                {
                    "cmd": "INIT",
                    "device": "cpu",
                    "language_id": "en",
                    "exaggeration": 0.65,
                    "audio_prompt_path": str(prompt_wav),
                }
            ),
            json.dumps({"cmd": "SYNTHESIZE", "text": "chunk 1", "output_path": str(out_1)}),
            json.dumps({"cmd": "SYNTHESIZE", "text": "chunk 2", "output_path": str(out_2)}),
            json.dumps(
                {
                    "cmd": "INIT",
                    "device": "cpu",
                    "language_id": "en",
                    "exaggeration": 0.65,
                    "audio_prompt_path": str(prompt_wav),
                }
            ),
            json.dumps({"cmd": "SYNTHESIZE", "text": "chunk 3", "output_path": str(out_3)}),
            json.dumps({"cmd": "SHUTDOWN"}),
        ]
    ) + "\n"
    monkeypatch.setattr(sys, "stdin", iter(stdin_lines.splitlines(keepends=True)))
    assert cb_worker.main() == 0

    captured = capsys.readouterr()
    statuses = [json.loads(line)["status"] for line in captured.out.strip().splitlines()]
    assert statuses == ["ok", "ok", "ok", "ok", "ok", "ok"]
    assert prepare_calls == [(str(prompt_wav), 0.65), (str(prompt_wav), 0.65)]
    assert len(generate_calls) == 3
    for call in generate_calls:
        assert call.get("audio_prompt_path") is None


def test_worker_falls_back_to_audio_prompt_path_when_no_prepare_conditionals(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    generate_calls: list[dict[str, Any]] = []

    class _FakeNoGrad:
        def __enter__(self) -> None:
            return None

        def __exit__(self, *args: Any) -> None:
            return None

    fake_torch = SimpleNamespace(
        cuda=SimpleNamespace(is_available=lambda: False, empty_cache=lambda: None),
        inference_mode=lambda: _FakeNoGrad(),
    )

    class _LegacyFakeModel:
        sr = 24000

        def generate(self, text: str, **kwargs: Any) -> str:
            generate_calls.append({"text": text, **kwargs})
            return "fake-wav"

    class _FakeChatterbox:
        @staticmethod
        def from_pretrained(device: str = "cpu") -> _LegacyFakeModel:
            return _LegacyFakeModel()

    monkeypatch.setitem(sys.modules, "torch", fake_torch)
    monkeypatch.setitem(sys.modules, "perth", SimpleNamespace())
    monkeypatch.setitem(sys.modules, "chatterbox", SimpleNamespace())
    monkeypatch.setitem(
        sys.modules,
        "chatterbox.mtl_tts",
        SimpleNamespace(ChatterboxMultilingualTTS=_FakeChatterbox),
    )
    monkeypatch.setattr(
        cb_worker,
        "_save_wav_atomic",
        lambda wav, sr, out: out.write_bytes(b"RIFF"),
    )

    prompt_wav = tmp_path / "ref.wav"
    prompt_wav.write_bytes(b"RIFF")
    out_1 = tmp_path / "c1.wav"

    stdin_lines = "\n".join(
        [
            json.dumps(
                {
                    "cmd": "INIT",
                    "device": "cpu",
                    "language_id": "en",
                    "audio_prompt_path": str(prompt_wav),
                }
            ),
            json.dumps({"cmd": "SYNTHESIZE", "text": "chunk 1", "output_path": str(out_1)}),
            json.dumps({"cmd": "SHUTDOWN"}),
        ]
    ) + "\n"
    monkeypatch.setattr(sys, "stdin", iter(stdin_lines.splitlines(keepends=True)))
    assert cb_worker.main() == 0

    captured = capsys.readouterr()
    statuses = [json.loads(line)["status"] for line in captured.out.strip().splitlines()]
    assert statuses == ["ok", "ok", "ok"]
    assert generate_calls[0]["audio_prompt_path"] == str(prompt_wav)


def test_worker_save_wav_atomic_uses_pcm_s16_and_handles_type_error_fallback(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    save_calls: list[dict[str, Any]] = []

    class _FakeTensor:
        ndim = 1

        def detach(self) -> "_FakeTensor":
            return self

        def cpu(self) -> "_FakeTensor":
            return self

        def unsqueeze(self, _: int) -> "_FakeTensor":
            return self

    def _save_pcm(path: str, tensor: Any, sr: int, **kwargs: Any) -> None:
        save_calls.append({"path": path, "sr": sr, **kwargs})
        Path(path).write_bytes(b"RIFF")

    monkeypatch.setitem(sys.modules, "torchaudio", SimpleNamespace(save=_save_pcm))
    out_1 = tmp_path / "pcm16.wav"
    cb_worker._save_wav_atomic(_FakeTensor(), 24000, out_1)
    assert out_1.exists()
    assert save_calls[-1]["encoding"] == "PCM_S"
    assert save_calls[-1]["bits_per_sample"] == 16
    assert save_calls[-1]["format"] == "wav"

    # Legacy torchaudio.save signature without encoding/bits_per_sample raises TypeError.
    legacy_calls: list[dict[str, Any]] = []

    def _save_legacy(path: str, tensor: Any, sr: int, format: str = "wav") -> None:
        legacy_calls.append({"path": path, "sr": sr, "format": format})
        Path(path).write_bytes(b"RIFF")

    monkeypatch.setitem(sys.modules, "torchaudio", SimpleNamespace(save=_save_legacy))
    out_2 = tmp_path / "legacy.wav"
    cb_worker._save_wav_atomic(_FakeTensor(), 24000, out_2)
    assert out_2.exists()
    assert legacy_calls[-1]["format"] == "wav"


def test_worker_cpu_sets_threads_and_skips_cuda_empty_cache(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    empty_cache_calls = 0
    num_threads_calls: list[int] = []
    interop_calls: list[int] = []

    class _FakeNoGrad:
        def __enter__(self) -> None:
            return None

        def __exit__(self, *args: Any) -> None:
            return None

    class _FakeCuda:
        @staticmethod
        def is_available() -> bool:
            return True

        @staticmethod
        def empty_cache() -> None:
            nonlocal empty_cache_calls
            empty_cache_calls += 1

    def _set_num_threads(n: int) -> None:
        num_threads_calls.append(n)

    def _set_num_interop_threads(n: int) -> None:
        interop_calls.append(n)
        raise RuntimeError("already set")

    fake_torch = SimpleNamespace(
        cuda=_FakeCuda(),
        inference_mode=lambda: _FakeNoGrad(),
        set_num_threads=_set_num_threads,
        set_num_interop_threads=_set_num_interop_threads,
    )

    class _FakeModel:
        sr = 24000

        def generate(self, text: str, **kwargs: Any) -> str:
            return "fake-wav"

    class _FakeChatterbox:
        @staticmethod
        def from_pretrained(device: str = "cpu") -> _FakeModel:
            return _FakeModel()

    monkeypatch.setitem(sys.modules, "torch", fake_torch)
    monkeypatch.setitem(sys.modules, "perth", SimpleNamespace())
    monkeypatch.setitem(sys.modules, "chatterbox", SimpleNamespace())
    monkeypatch.setitem(
        sys.modules,
        "chatterbox.mtl_tts",
        SimpleNamespace(ChatterboxMultilingualTTS=_FakeChatterbox),
    )
    monkeypatch.setattr(
        cb_worker,
        "_save_wav_atomic",
        lambda wav, sr, out: out.write_bytes(b"RIFF"),
    )

    out_wav = tmp_path / "cpu_out.wav"
    stdin_lines = "\n".join(
        [
            json.dumps({"cmd": "INIT", "device": "cpu", "language_id": "en"}),
            json.dumps({"cmd": "SYNTHESIZE", "text": "hello", "output_path": str(out_wav)}),
            json.dumps({"cmd": "SHUTDOWN"}),
        ]
    ) + "\n"
    monkeypatch.setattr(sys, "stdin", iter(stdin_lines.splitlines(keepends=True)))
    assert cb_worker.main() == 0

    captured = capsys.readouterr()
    statuses = [json.loads(line)["status"] for line in captured.out.strip().splitlines()]
    assert statuses == ["ok", "ok", "ok"]
    assert len(num_threads_calls) == 1
    assert num_threads_calls[0] >= 1
    assert interop_calls == [1]
    assert empty_cache_calls == 0
