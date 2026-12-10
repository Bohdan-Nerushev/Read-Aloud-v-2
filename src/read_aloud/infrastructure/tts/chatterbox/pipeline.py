"""Chatterbox TTS isolated Python 3.12 GPU pipeline with Single-GPU-Slot lock and OOM handling."""

from __future__ import annotations

import logging
from collections.abc import Callable, Sequence
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path
from typing import Any

from read_aloud.domain.errors import FatalError, OomError
from read_aloud.domain.models import Chunk
from read_aloud.infrastructure.tts.gpu_lock import GLOBAL_GPU_LOCK, SingleGpuSlotLock
from read_aloud.infrastructure.tts.worker_host import SubprocessWorkerHost

_logger = logging.getLogger("read_aloud")
WORKER_SCRIPT = Path(__file__).with_name("worker.py")
_CUDA_IPC_TIMEOUT_SEC: float = 300.0
_CPU_IPC_TIMEOUT_SEC: float = 600.0
_HEARTBEAT_MAX_MULTIPLIER: float = 3.0


class ChatterboxPipeline:
    """TtsPipeline host managing a single isolated Chatterbox worker process."""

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
        self._device = str(self._config.get("device", "cuda")).strip().lower()
        self._requires_gpu = self._device.startswith("cuda")
        self._ipc_timeout_sec = self._resolve_ipc_timeout_sec()
        self._ipc_max_timeout_sec = self._ipc_timeout_sec * _HEARTBEAT_MAX_MULTIPLIER
        self._holds_gpu_lock = False
        self._host: SubprocessWorkerHost | None = None
        self._post_pool: ThreadPoolExecutor | None = None

    def _resolve_ipc_timeout_sec(self) -> float:
        configured = self._config.get("ipc_timeout_sec")
        if configured is not None:
            value = float(configured)
            if value > 0.0:
                return value
        return _CUDA_IPC_TIMEOUT_SEC if self._requires_gpu else _CPU_IPC_TIMEOUT_SEC

    @property
    def engine_id(self) -> str:
        return "chatterbox"

    def start(self) -> None:
        if self._host is not None and self._host.is_alive():
            return

        if not self._config.get("worker_command") and not self._python_executable.is_file():
            raise FatalError(
                f"Chatterbox Python runtime not found at '{self._python_executable}'."
            )

        if self._requires_gpu:
            if not self._gpu_lock.acquire("chatterbox-gpu", blocking=False):
                raise FatalError(
                    f"GPU slot is already held by '{self._gpu_lock.current_owner}'; "
                    "cannot start Chatterbox GPU worker."
                )
            self._holds_gpu_lock = True

        env = {"PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}
        host = SubprocessWorkerHost(self._build_command(), env=env, cwd=self._workspace)
        try:
            _logger.info("Starting Chatterbox worker", extra={"device": self._device})
            host.start()
            raw_lang = self._config.get("language_id") or self._config.get("language") or "en"
            model_dir = self._config.get("model_dir") or self._config.get("weights_dir")
            audio_prompt = (
                self._config.get("audio_prompt_path") or self._config.get("reference_audio")
            )
            resp = host.send_request(
                {
                    "cmd": "INIT",
                    "device": self._device,
                    "language_id": str(raw_lang).strip().lower(),
                    "model_dir": str(model_dir) if model_dir else None,
                    "exaggeration": float(self._config.get("exaggeration", 0.5)),
                    "cfg_weight": float(self._config.get("cfg_weight", 0.4)),
                    "temperature": float(self._config.get("temperature", 0.7)),
                    "repetition_penalty": float(self._config.get("repetition_penalty", 2.0)),
                    "audio_prompt_path": str(audio_prompt) if audio_prompt else None,
                },
                timeout=self._ipc_timeout_sec,
                max_timeout=self._ipc_max_timeout_sec,
            )
            if resp.get("status") == "oom":
                raise OomError(str(resp.get("error", "CUDA Out of Memory during Chatterbox INIT.")))
            if resp.get("status") != "ok":
                tail = host.stderr_tail(settle_sec=0.05)
                detail = f" | stderr: {tail}" if tail else ""
                raise FatalError(f"Chatterbox worker INIT failed: {resp.get('error', resp)}{detail}")
            self._host = host
            self._post_pool = ThreadPoolExecutor(
                max_workers=2, thread_name_prefix="chatterbox-post"
            )
            _logger.info(
                "Chatterbox worker initialized",
                extra={"device": self._device, "sample_rate": resp.get("sample_rate")},
            )
        except Exception as exc:
            _logger.error(
                "Chatterbox pipeline start failed",
                extra={"error": str(exc), "stderr_tail": host.stderr_tail()[-500:]},
            )
            host.stop(timeout_sec=3.0)
            self._release_gpu_lock()
            raise

    def synthesize_chunk(self, chunk: Chunk, output_path: Path) -> Path:
        if self._host is None:
            raise FatalError("Chatterbox pipeline is not started.")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        resp = self._host.send_request(
            {
                "cmd": "SYNTHESIZE",
                "text": chunk.text,
                "output_path": str(output_path),
            },
            timeout=self._ipc_timeout_sec,
            max_timeout=self._ipc_max_timeout_sec,
        )
        status = resp.get("status")
        if status == "oom":
            err_msg = str(resp.get("error", "CUDA Out of Memory during Chatterbox synthesis."))
            self.stop(timeout_sec=3.0)
            raise OomError(err_msg)
        if status != "ok":
            tail = self._host.stderr_tail(settle_sec=0.05)
            detail = f" | stderr: {tail}" if tail else ""
            _logger.error(
                "Chatterbox synthesis failed",
                extra={"chunk_index": chunk.index, "error": str(resp.get("error", resp))},
            )
            raise FatalError(f"Chatterbox synthesis failed: {resp.get('error', resp)}{detail}")
        return Path(resp["output_path"])

    def synthesize_pipelined(
        self,
        items: Sequence[tuple[Chunk, Path]],
        post_processor: Callable[[Chunk, Path], Any],
    ) -> list[Any]:
        """Run sequential GPU synthesis while post-processing completed chunks in parallel on CPU."""
        if self._host is None or self._post_pool is None:
            raise FatalError("Chatterbox pipeline is not started.")
        futures: list[Future[Any]] = []
        for chunk, out_path in items:
            wav_path = self.synthesize_chunk(chunk, out_path)
            futures.append(self._post_pool.submit(post_processor, chunk, wav_path))
        return [fut.result() for fut in futures]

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
            self._gpu_lock.release("chatterbox-gpu")
