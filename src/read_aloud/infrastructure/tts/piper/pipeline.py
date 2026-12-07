"""Piper TTS isolated subprocess pipeline with parallel CPU post-processing."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from read_aloud.domain.errors import FatalError
from read_aloud.domain.models import Chunk
from read_aloud.infrastructure.tts.gpu_lock import GLOBAL_GPU_LOCK, SingleGpuSlotLock
from read_aloud.infrastructure.tts.worker_host import SubprocessWorkerHost

WORKER_SCRIPT = Path(__file__).with_name("worker.py")


class PiperPipeline:
    """TtsPipeline host managing the isolated Python 3.14 Piper worker pool."""

    def __init__(
        self,
        *,
        config: dict[str, Any],
        workspace: Path,
        python_executable: Path,
        gpu_lock: SingleGpuSlotLock = GLOBAL_GPU_LOCK,
    ) -> None:
        self._config = dict(config)
        self._workspace = workspace
        self._python_executable = python_executable
        self._gpu_lock = gpu_lock
        self._use_cuda = bool(self._config.get("use_cuda", False))
        self._workers = max(2, min(4, int(self._config.get("workers", 2))))
        self._holds_gpu_lock = False
        self._host: SubprocessWorkerHost | None = None
        self._post_pool: ThreadPoolExecutor | None = None

    @property
    def engine_id(self) -> str:
        return "piper"

    def start(self) -> None:
        if self._host is not None and self._host.is_alive():
            return

        if self._use_cuda:
            if not self._gpu_lock.acquire("piper-cuda", blocking=False):
                raise FatalError(
                    f"GPU slot is already held by '{self._gpu_lock.current_owner}'; "
                    "cannot start Piper CUDA worker."
                )
            self._holds_gpu_lock = True

        command = self._build_command()
        host = SubprocessWorkerHost(command, cwd=self._workspace)
        try:
            host.start()
            resp = host.send_request(
                {
                    "cmd": "INIT",
                    "model_path": str(self._config["model_path"]),
                    "workers": self._workers,
                    "use_cuda": self._use_cuda,
                    "length_scale": float(self._config.get("length_scale", 1.0)),
                    "noise_scale": float(self._config.get("noise_scale", 0.667)),
                    "noise_w_scale": float(self._config.get("noise_w_scale", 0.8)),
                    "volume": float(self._config.get("volume", 1.0)),
                    "normalize_audio": bool(self._config.get("normalize_audio", True)),
                    "speaker_id": self._config.get("speaker_id"),
                },
                timeout=60.0,
            )
            if resp.get("status") != "ok":
                raise FatalError(f"Piper worker INIT failed: {resp.get('error', resp)}")
            self._host = host
            self._post_pool = ThreadPoolExecutor(
                max_workers=self._workers, thread_name_prefix="piper-post"
            )
        except Exception:
            host.stop(timeout_sec=3.0)
            self._release_gpu_lock()
            raise

    def synthesize_chunk(self, chunk: Chunk, output_path: Path) -> Path:
        if self._host is None:
            raise FatalError("Piper pipeline is not started.")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        resp = self._host.send_request(
            {
                "cmd": "SYNTHESIZE",
                "text": chunk.text,
                "output_path": str(output_path),
            },
            timeout=120.0,
        )
        if resp.get("status") != "ok":
            raise FatalError(f"Piper synthesis failed: {resp.get('error', resp)}")
        return Path(resp["output_path"])

    def synthesize_batch(
        self,
        items: Sequence[tuple[Chunk, Path]],
        post_processor: Callable[[Chunk, Path], Any] | None = None,
    ) -> list[Path]:
        """Synthesize chunks in parallel in the worker pool and post-process on CPU threads."""
        if self._host is None:
            raise FatalError("Piper pipeline is not started.")
        payload_items = []
        for chunk, out_path in items:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            payload_items.append({"text": chunk.text, "output_path": str(out_path)})

        resp = self._host.send_request(
            {"cmd": "SYNTHESIZE_BATCH", "items": payload_items},
            timeout=300.0,
        )
        if resp.get("status") != "ok":
            raise FatalError(f"Piper batch synthesis failed: {resp.get('error', resp)}")

        paths = [Path(p) for p in resp["output_paths"]]
        if post_processor is not None and self._post_pool is not None:
            futures = [
                self._post_pool.submit(post_processor, chunk, path)
                for (chunk, _), path in zip(items, paths, strict=True)
            ]
            for fut in futures:
                fut.result()
        return paths

    def stop(self, timeout_sec: float = 3.0) -> None:
        if self._post_pool is not None:
            self._post_pool.shutdown(wait=False, cancel_futures=True)
            self._post_pool = None
        if self._host is not None:
            try:
                self._host.stop(timeout_sec=timeout_sec)
            finally:
                self._host = None
        self._release_gpu_lock()

    def get_worker_pids(self) -> list[int]:
        if self._host is None:
            return []
        return self._host.get_pids()

    def _build_command(self) -> list[str]:
        custom = self._config.get("worker_command")
        if custom:
            return [str(part) for part in custom]
        return [str(self._python_executable), str(WORKER_SCRIPT)]

    def _release_gpu_lock(self) -> None:
        if self._holds_gpu_lock:
            self._holds_gpu_lock = False
            self._gpu_lock.release("piper-cuda")
