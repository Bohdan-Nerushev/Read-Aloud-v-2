"""Edge TTS daemon asyncio pipeline with semaphore concurrency, jitter, and retry policy."""

from __future__ import annotations

import asyncio
import os
import random
import re
import threading
import time
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Final

import edge_tts
from edge_tts import exceptions as edge_exceptions

from read_aloud.domain.errors import FatalError, TransientError
from read_aloud.domain.models import Chunk

FATAL_HTTP_CODES: Final[frozenset[int]] = frozenset({400, 401, 403, 404, 422})
TRANSIENT_HTTP_CODES: Final[frozenset[int]] = frozenset({408, 429, 500, 502, 503, 504})
_HTTP_STATUS_RE = re.compile(r"\b(400|401|403|404|408|422|429|500|502|503|504)\b")


def classify_edge_error(exc: BaseException) -> FatalError | TransientError:
    """Classify an Edge TTS / HTTP / WebSocket exception as fatal or transient."""
    status = _extract_http_status(exc)
    if status in FATAL_HTTP_CODES:
        if status == 403:
            return FatalError(
                "HTTP 403 from Microsoft Edge TTS service. "
                "Please update edge-tts to the latest version (e.g., poetry update edge-tts)."
            )
        return FatalError(f"Fatal Edge TTS HTTP {status} error: {exc}")

    if status in TRANSIENT_HTTP_CODES:
        retry_after = _extract_retry_after(exc)
        return TransientError(
            f"Transient Edge TTS HTTP {status} error: {exc}",
            retry_after_sec=retry_after,
        )

    transient_types = (
        TimeoutError,
        asyncio.TimeoutError,
        ConnectionError,
        OSError,
        edge_exceptions.WebSocketError,
        edge_exceptions.NoAudioReceived,
        edge_exceptions.ConnectionClosedBeforeAudio,
        edge_exceptions.IncompleteAudio,
    )
    if isinstance(exc, transient_types):
        return TransientError(f"Transient Edge TTS error: {exc}")

    return FatalError(f"Fatal Edge TTS error: {exc}")


class EdgePipeline:
    """TtsPipeline running edge-tts on a dedicated daemon asyncio event loop thread."""

    def __init__(
        self,
        *,
        config: dict[str, Any],
        workspace: Path,
        communicate_factory: Callable[..., Any] | None = None,
    ) -> None:
        self._config = dict(config)
        self._workspace = workspace
        self._communicate_factory = (
            communicate_factory
            or self._config.get("communicate_factory")
            or edge_tts.Communicate
        )
        self._voice = str(self._config.get("voice", "en-US-EmmaMultilingualNeural"))
        self._rate = str(self._config.get("rate", "+0%"))
        self._volume = str(self._config.get("volume", "+0%"))
        self._pitch = str(self._config.get("pitch", "+0Hz"))
        self._concurrency = max(1, min(5, int(self._config.get("concurrency", 3))))
        self._jitter_min = float(self._config.get("jitter_min", 0.1))
        self._jitter_max = float(self._config.get("jitter_max", 0.3))
        self._max_retries = max(0, int(self._config.get("max_retries", 3)))
        self._base_backoff_sec = float(self._config.get("base_backoff_sec", 0.5))

        self._loop: asyncio.AbstractEventLoop | None = None
        self._thread: threading.Thread | None = None
        self._semaphore: asyncio.Semaphore | None = None
        self._cpu_pool: ThreadPoolExecutor | None = None
        self._cooldown_until: float = 0.0
        self._cooldown_lock = threading.Lock()
        self._ready = threading.Event()

    @property
    def engine_id(self) -> str:
        return "edge"

    @property
    def concurrency(self) -> int:
        return self._concurrency

    def start(self) -> None:
        if self._loop is not None and self._thread is not None and self._thread.is_alive():
            return
        self._ready.clear()
        self._cpu_pool = ThreadPoolExecutor(
            max_workers=self._concurrency, thread_name_prefix="edge-post"
        )
        self._thread = threading.Thread(
            target=self._run_loop, name="edge-tts-asyncio", daemon=True
        )
        self._thread.start()
        if not self._ready.wait(timeout=3.0):
            self.stop(timeout_sec=1.0)
            raise FatalError("Edge TTS daemon asyncio loop failed to start.")

    def synthesize_chunk(self, chunk: Chunk, output_path: Path) -> Path:
        loop = self._require_loop()
        future = asyncio.run_coroutine_threadsafe(
            self._synthesize_one_async(chunk, output_path), loop
        )
        return future.result()

    def synthesize_batch(
        self,
        items: Sequence[tuple[Chunk, Path]],
        post_processor: Callable[[Chunk, Path], Any] | None = None,
    ) -> list[Path]:
        """Synthesize chunks concurrently under asyncio.Semaphore and post-process via run_in_executor."""
        loop = self._require_loop()

        async def _run_all() -> list[Path]:
            async def _task(chunk: Chunk, out_path: Path) -> Path:
                path = await self._synthesize_one_async(chunk, out_path)
                if post_processor is not None:
                    await loop.run_in_executor(self._cpu_pool, post_processor, chunk, path)
                return path

            return list(await asyncio.gather(*(_task(c, p) for c, p in items)))

        future = asyncio.run_coroutine_threadsafe(_run_all(), loop)
        return future.result()

    def stop(self, timeout_sec: float = 3.0) -> None:
        loop = self._loop
        thread = self._thread
        self._loop = None
        self._thread = None
        self._semaphore = None

        if loop is not None and loop.is_running():
            async def _cancel_tasks() -> None:
                current = asyncio.current_task()
                tasks = [t for t in asyncio.all_tasks() if t is not current]
                for task in tasks:
                    task.cancel()
                if tasks:
                    await asyncio.gather(*tasks, return_exceptions=True)

            try:
                fut = asyncio.run_coroutine_threadsafe(_cancel_tasks(), loop)
                fut.result(timeout=min(1.0, max(0.1, timeout_sec / 2.0)))
            except Exception:
                pass
            loop.call_soon_threadsafe(loop.stop)

        if thread is not None and thread.is_alive():
            thread.join(timeout=max(0.2, timeout_sec))

        if self._cpu_pool is not None:
            self._cpu_pool.shutdown(wait=False, cancel_futures=True)
            self._cpu_pool = None

    def get_worker_pids(self) -> list[int]:
        return []

    def _run_loop(self) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        self._loop = loop
        self._semaphore = asyncio.Semaphore(self._concurrency)
        self._ready.set()
        try:
            loop.run_forever()
        finally:
            try:
                loop.close()
            except Exception:
                pass

    def _require_loop(self) -> asyncio.AbstractEventLoop:
        if self._loop is None or not self._loop.is_running():
            raise FatalError("Edge TTS pipeline is not started.")
        return self._loop

    async def _synthesize_one_async(self, chunk: Chunk, output_path: Path) -> Path:
        assert self._semaphore is not None
        output_path.parent.mkdir(parents=True, exist_ok=True)
        last_transient: TransientError | None = None

        for attempt in range(self._max_retries + 1):
            await self._wait_shared_cooldown()
            async with self._semaphore:
                jitter = (
                    random.uniform(self._jitter_min, self._jitter_max)
                    if self._jitter_max > 0
                    else 0.0
                )
                if jitter > 0:
                    await asyncio.sleep(jitter)
                try:
                    return await self._stream_to_atomic_file(chunk.text, output_path)
                except (FatalError, TransientError) as classified:
                    err: FatalError | TransientError = classified
                except Exception as exc:
                    err = classify_edge_error(exc)

            if isinstance(err, FatalError):
                raise err

            last_transient = err
            if attempt >= self._max_retries:
                break
            backoff = (
                err.retry_after_sec
                if err.retry_after_sec is not None
                else self._base_backoff_sec * (2**attempt)
            )
            self._extend_shared_cooldown(backoff)
            await asyncio.sleep(backoff)

        assert last_transient is not None
        raise last_transient

    async def _stream_to_atomic_file(self, text: str, output_path: Path) -> Path:
        # Isolated HTTP session per request (connector=None avoids shared TCPConnector races).
        communicate = self._communicate_factory(
            text=text,
            voice=self._voice,
            rate=self._rate,
            volume=self._volume,
            pitch=self._pitch,
            connector=None,
        )
        tmp_path = output_path.with_suffix(output_path.suffix + ".tmp")
        bytes_written = 0
        try:
            with tmp_path.open("wb") as fh:
                async for message in communicate.stream():
                    if message.get("type") == "audio":
                        data = message.get("data", b"")
                        if data:
                            fh.write(data)
                            bytes_written += len(data)
                fh.flush()
            if bytes_written <= 0:
                tmp_path.unlink(missing_ok=True)
                raise TransientError("Edge TTS stream returned zero audio bytes.")
            os.replace(tmp_path, output_path)
            return output_path
        except Exception:
            tmp_path.unlink(missing_ok=True)
            raise

    async def _wait_shared_cooldown(self) -> None:
        with self._cooldown_lock:
            remaining = self._cooldown_until - time.monotonic()
        if remaining > 0:
            await asyncio.sleep(remaining)

    def _extend_shared_cooldown(self, delay_sec: float) -> None:
        target = time.monotonic() + max(0.0, delay_sec)
        with self._cooldown_lock:
            if target > self._cooldown_until:
                self._cooldown_until = target


def _extract_http_status(exc: BaseException) -> int | None:
    for attr in ("status", "status_code", "code"):
        val = getattr(exc, attr, None)
        if isinstance(val, int) and 100 <= val <= 599:
            return val
    match = _HTTP_STATUS_RE.search(str(exc))
    if match:
        return int(match.group(1))
    return None


def _extract_retry_after(exc: BaseException) -> float | None:
    headers = getattr(exc, "headers", None)
    if headers and isinstance(headers, dict):
        raw = headers.get("Retry-After") or headers.get("retry-after")
        if raw is not None:
            try:
                return max(0.0, float(raw))
            except ValueError:
                return None
    return None
