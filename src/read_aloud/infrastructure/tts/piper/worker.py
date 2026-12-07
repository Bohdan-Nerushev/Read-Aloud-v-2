"""Isolated Python 3.14 Piper TTS worker using ProcessPoolExecutor and bounded ONNX threads.

Standalone script (zero read_aloud package imports) so it runs inside the
dedicated ~/.local/share/read-aloud-v2/runtimes/piper/venv Python 3.14 runtime.
"""

from __future__ import annotations

import json
import os
import sys
import wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

_WORKER_VOICE: Any = None
_WORKER_SYN_CONFIG: Any = None


def _compute_onnx_threads(workers: int) -> int:
    cpu_count = os.cpu_count() or 2
    return max(1, cpu_count // max(1, workers))


def _init_pool_worker(
    model_path: str,
    use_cuda: bool,
    onnx_threads: int,
    syn_params: dict[str, Any],
) -> None:
    global _WORKER_VOICE, _WORKER_SYN_CONFIG

    import onnxruntime as ort  # type: ignore[import-not-found]
    from piper import PiperVoice, SynthesisConfig  # type: ignore[import-not-found]

    # Bind ONNX thread counts for any SessionOptions created inside PiperVoice.load().
    orig_session_options = ort.SessionOptions

    def _bounded_session_options(*args: Any, **kwargs: Any) -> Any:
        opts = orig_session_options(*args, **kwargs)
        opts.intra_op_num_threads = onnx_threads
        opts.inter_op_num_threads = onnx_threads
        return opts

    ort.SessionOptions = _bounded_session_options  # type: ignore[misc]
    try:
        _WORKER_VOICE = PiperVoice.load(model_path, use_cuda=use_cuda)
    finally:
        ort.SessionOptions = orig_session_options  # type: ignore[misc]

    _WORKER_SYN_CONFIG = SynthesisConfig(
        speaker_id=syn_params.get("speaker_id"),
        length_scale=float(syn_params.get("length_scale", 1.0)),
        noise_scale=float(syn_params.get("noise_scale", 0.667)),
        noise_w_scale=float(syn_params.get("noise_w_scale", 0.8)),
        normalize_audio=bool(syn_params.get("normalize_audio", True)),
        volume=float(syn_params.get("volume", 1.0)),
    )


def _synthesize_one(text: str, output_path: str) -> str:
    if _WORKER_VOICE is None:
        raise RuntimeError("Piper worker voice is not initialized.")
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target.with_suffix(target.suffix + ".tmp")
    with wave.open(str(tmp_path), "wb") as wav_file:
        _WORKER_VOICE.synthesize_wav(text, wav_file, syn_config=_WORKER_SYN_CONFIG)
    os.replace(tmp_path, target)
    return str(target)


def _emit(payload: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main() -> int:
    pool: ProcessPoolExecutor | None = None
    try:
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
                    workers = max(2, min(4, int(req.get("workers", 2))))
                    onnx_threads = _compute_onnx_threads(workers)
                    syn_params = {
                        "speaker_id": req.get("speaker_id"),
                        "length_scale": req.get("length_scale", 1.0),
                        "noise_scale": req.get("noise_scale", 0.667),
                        "noise_w_scale": req.get("noise_w_scale", 0.8),
                        "normalize_audio": req.get("normalize_audio", True),
                        "volume": req.get("volume", 1.0),
                    }
                    pool = ProcessPoolExecutor(
                        max_workers=workers,
                        initializer=_init_pool_worker,
                        initargs=(
                            str(req["model_path"]),
                            bool(req.get("use_cuda", False)),
                            onnx_threads,
                            syn_params,
                        ),
                    )
                    # Force pool warmup so model load errors surface during INIT.
                    pool.submit(int, 1).result()
                    _emit({"status": "ok", "workers": workers, "onnx_threads": onnx_threads})
                except Exception as exc:
                    _emit({"status": "error", "error": str(exc)})
                continue

            if cmd == "SYNTHESIZE":
                if pool is None:
                    _emit({"status": "error", "error": "Worker pool not initialized."})
                    continue
                try:
                    out = pool.submit(
                        _synthesize_one, str(req["text"]), str(req["output_path"])
                    ).result()
                    _emit({"status": "ok", "output_path": out})
                except Exception as exc:
                    _emit({"status": "error", "error": str(exc)})
                continue

            if cmd == "SYNTHESIZE_BATCH":
                if pool is None:
                    _emit({"status": "error", "error": "Worker pool not initialized."})
                    continue
                try:
                    items = req.get("items", [])
                    futures = [
                        pool.submit(_synthesize_one, str(item["text"]), str(item["output_path"]))
                        for item in items
                    ]
                    outputs = [fut.result() for fut in futures]
                    _emit({"status": "ok", "output_paths": outputs})
                except Exception as exc:
                    _emit({"status": "error", "error": str(exc)})
                continue

            _emit({"status": "error", "error": f"Unknown command: {cmd}"})
    finally:
        if pool is not None:
            pool.shutdown(wait=False, cancel_futures=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
