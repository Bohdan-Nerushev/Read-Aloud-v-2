"""Isolated Python 3.12 Chatterbox Multilingual TTS GPU worker.

Standalone script (zero read_aloud package imports) so it runs inside the
dedicated ~/.local/share/read-aloud-v2/runtimes/chatterbox/venv Python 3.12 runtime.
"""

from __future__ import annotations

import contextlib
import json
import os
import sys
import threading
import wave
from collections.abc import Iterator
from pathlib import Path
from typing import Any

_HEARTBEAT_INTERVAL_SEC: float = 30.0
_EMIT_LOCK = threading.Lock()


def _ensure_perth_watermarker() -> None:
    """Fall back to perth.DummyWatermarker when PerthImplicitWatermarker is unavailable."""
    try:
        import perth  # type: ignore[import-not-found]
    except ImportError:
        return
    implicit = getattr(perth, "PerthImplicitWatermarker", None)
    dummy = getattr(perth, "DummyWatermarker", None)
    if dummy is None:
        return
    if implicit is None:
        perth.PerthImplicitWatermarker = dummy
        return
    try:
        implicit()
    except Exception:
        perth.PerthImplicitWatermarker = dummy


def _is_cuda_oom(exc: BaseException, torch_mod: Any) -> bool:
    oom_cls = getattr(getattr(torch_mod, "cuda", None), "OutOfMemoryError", None)
    if oom_cls is not None and isinstance(exc, oom_cls):
        return True
    msg = str(exc).lower()
    return "out of memory" in msg and ("cuda" in msg or "cublas" in msg or "gpu" in msg)


def _log_stderr(msg: str) -> None:
    sys.stderr.write(f"[chatterbox-worker] {msg}\n")
    sys.stderr.flush()


def _save_wav_atomic(wav_tensor: Any, sample_rate: int, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = output_path.with_suffix(output_path.suffix + ".tmp")
    try:
        try:
            import torchaudio  # type: ignore[import-not-found]

            tensor = wav_tensor.detach().cpu()
            if tensor.ndim == 1:
                tensor = tensor.unsqueeze(0)
            try:
                torchaudio.save(
                    str(tmp_path),
                    tensor,
                    sample_rate,
                    format="wav",
                    encoding="PCM_S",
                    bits_per_sample=16,
                )
            except TypeError:
                torchaudio.save(str(tmp_path), tensor, sample_rate, format="wav")
        except Exception as exc:
            _log_stderr(f"torchaudio.save failed ({exc}); falling back to stdlib wave.")
            # Fallback to stdlib wave if torchaudio backend is unavailable.
            import numpy as np  # type: ignore[import-not-found]

            arr = wav_tensor.detach().cpu().numpy().squeeze()
            pcm16 = (np.clip(arr, -1.0, 1.0) * 32767.0).astype(np.int16)
            with wave.open(str(tmp_path), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                wf.writeframes(pcm16.tobytes())
        os.replace(tmp_path, output_path)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def _emit(payload: dict[str, Any]) -> None:
    with _EMIT_LOCK:
        sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
        sys.stdout.flush()


@contextlib.contextmanager
def _heartbeat_loop(interval_sec: float = _HEARTBEAT_INTERVAL_SEC) -> Iterator[None]:
    """Emit periodic heartbeat frames while a long-running operation is active."""
    stop_event = threading.Event()

    def _beat() -> None:
        while not stop_event.wait(interval_sec):
            _emit({"status": "heartbeat"})

    thread = threading.Thread(target=_beat, name="chatterbox-heartbeat", daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop_event.set()
        thread.join(timeout=1.0)


def _configure_cpu_threads(torch_mod: Any) -> None:
    """Limit PyTorch CPU thread contention when running without CUDA."""
    for fn_name, count in (
        ("set_num_threads", max(1, (os.cpu_count() or 2) // 2)),
        ("set_num_interop_threads", 1),
    ):
        fn = getattr(torch_mod, fn_name, None)
        if callable(fn):
            try:
                fn(count)
            except RuntimeError:
                pass


def main() -> int:
    os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
    model: Any = None
    torch_mod: Any = None
    active_device: str = "cuda"
    prepared_prompt: str | None = None
    gen_params: dict[str, Any] = {}

    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError as exc:
            _emit({"status": "error", "error": f"Invalid JSON: {exc}"})
            continue

        cmd = req.get("cmd")
        if cmd == "SHUTDOWN":
            _emit({"status": "ok"})
            return 0

        if cmd == "INIT":
            try:
                import torch  # type: ignore[import-not-found]

                torch_mod = torch
                _ensure_perth_watermarker()
                from chatterbox.mtl_tts import (  # type: ignore[import-not-found]
                    ChatterboxMultilingualTTS,
                )

                device = str(req.get("device", "cuda"))
                if not device.startswith("cuda"):
                    _configure_cpu_threads(torch_mod)
                model_dir = req.get("model_dir")
                _log_stderr(
                    f"INIT started (device={device}, lang={req.get('language_id', 'en')}, "
                    f"local={bool(model_dir)})"
                )
                with _heartbeat_loop():
                    if model_dir:
                        model = ChatterboxMultilingualTTS.from_local(str(model_dir), device=device)
                    else:
                        model = ChatterboxMultilingualTTS.from_pretrained(device=device)

                active_device = device
                prepared_prompt = None
                gen_params = {
                    "language_id": str(req.get("language_id", "en")),
                    "exaggeration": float(req.get("exaggeration", 0.5)),
                    "cfg_weight": float(req.get("cfg_weight", 0.4)),
                    "temperature": float(req.get("temperature", 0.7)),
                    "repetition_penalty": float(req.get("repetition_penalty", 2.0)),
                    "audio_prompt_path": req.get("audio_prompt_path"),
                }
                sr = int(getattr(model, "sr", 24000))
                _log_stderr(f"INIT completed (sample_rate={sr})")
                _emit({"status": "ok", "sample_rate": sr})
            except Exception as exc:
                _log_stderr(f"INIT failed: {exc}")
                if torch_mod is not None and _is_cuda_oom(exc, torch_mod):
                    _emit({"status": "oom", "error": str(exc)})
                    return 2
                _emit({"status": "error", "error": str(exc)})
            continue

        if cmd == "SYNTHESIZE":
            if model is None or torch_mod is None:
                _emit({"status": "error", "error": "Chatterbox model is not initialized."})
                continue
            try:
                audio_prompt = gen_params.get("audio_prompt_path")
                if audio_prompt and not Path(str(audio_prompt)).expanduser().is_file():
                    msg = f"Reference audio file not found: {audio_prompt}"
                    _log_stderr(f"SYNTHESIZE failed: {msg}")
                    _emit({"status": "error", "error": msg})
                    continue

                kwargs: dict[str, Any] = {
                    "language_id": gen_params["language_id"],
                    "exaggeration": gen_params["exaggeration"],
                    "cfg_weight": gen_params["cfg_weight"],
                    "temperature": gen_params["temperature"],
                    "repetition_penalty": gen_params["repetition_penalty"],
                }

                with _heartbeat_loop():
                    with torch_mod.inference_mode():
                        if audio_prompt and prepared_prompt != audio_prompt:
                            prepare_fn = getattr(model, "prepare_conditionals", None)
                            if callable(prepare_fn):
                                prepare_fn(
                                    str(Path(str(audio_prompt)).expanduser()),
                                    exaggeration=gen_params["exaggeration"],
                                )
                                prepared_prompt = audio_prompt
                            else:
                                kwargs["audio_prompt_path"] = audio_prompt
                        wav = model.generate(str(req["text"]), **kwargs)

                    sample_rate = int(getattr(model, "sr", 24000))
                    out_path = Path(str(req["output_path"]))
                    _save_wav_atomic(wav, sample_rate, out_path)
                cuda_mod = getattr(torch_mod, "cuda", None)
                if active_device.startswith("cuda") and cuda_mod is not None and cuda_mod.is_available():
                    cuda_mod.empty_cache()
                _emit({"status": "ok", "output_path": str(out_path)})
            except Exception as exc:
                _log_stderr(f"SYNTHESIZE failed: {exc}")
                if _is_cuda_oom(exc, torch_mod):
                    _emit({"status": "oom", "error": str(exc)})
                    return 2
                _emit({"status": "error", "error": str(exc)})
            continue

        _emit({"status": "error", "error": f"Unknown command: {cmd}"})

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
