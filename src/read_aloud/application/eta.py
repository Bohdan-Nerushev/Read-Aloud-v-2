"""Pure-Python ETA estimation for synthesis jobs and queues."""

from __future__ import annotations

import threading
import time
from collections.abc import Sequence
from typing import Final

from read_aloud.domain.models import Job, JobStatus

_EMA_ALPHA: Final[float] = 0.3

_TERMINAL_STATUSES: Final[frozenset[JobStatus]] = frozenset(
    {JobStatus.COMPLETED, JobStatus.CANCELLED, JobStatus.FAILED}
)

_ACTIVE_QUEUE_STATUSES: Final[frozenset[JobStatus]] = frozenset(
    {
        JobStatus.QUEUED,
        JobStatus.RUNNING,
        JobStatus.PAUSED,
        JobStatus.POST_PROCESSING,
        JobStatus.CANCELLING,
    }
)

_DEFAULT_DEVICE_RATES: Final[dict[tuple[str, str], float]] = {
    ("chatterbox", "cpu"): 10.0,
    ("chatterbox", "cuda"): 2.5,
}

_DEFAULT_ENGINE_RATES: Final[dict[str, float]] = {
    "piper": 0.4,
    "edge": 0.8,
}

_FALLBACK_SEC_PER_CHUNK: Final[float] = 1.0


def _normalize_device_bucket(device: str | None) -> str:
    raw = (device or "").strip().lower()
    if raw.startswith("cuda"):
        return "cuda"
    if raw == "cpu":
        return "cpu"
    if raw in {"cloud", "online"}:
        return "cloud"
    return raw if raw else "default"


def resolve_job_device_bucket(job: Job) -> str:
    """Resolve the normalized device bucket key for a job's engine snapshot."""
    engine_id = job.engine_snapshot.engine_id.strip().lower()
    cfg = job.engine_snapshot.config
    raw_device = cfg.get("device")
    if raw_device is not None and str(raw_device).strip():
        return _normalize_device_bucket(str(raw_device))
    use_cuda = cfg.get("use_cuda")
    if isinstance(use_cuda, bool):
        return "cuda" if use_cuda else "cpu"
    if engine_id == "edge":
        return "cloud"
    if engine_id == "piper":
        return "cpu"
    return "default"


def _default_rate_for(engine_id: str, device_bucket: str) -> float:
    norm_engine = engine_id.strip().lower()
    if (norm_engine, device_bucket) in _DEFAULT_DEVICE_RATES:
        return _DEFAULT_DEVICE_RATES[(norm_engine, device_bucket)]
    if norm_engine in _DEFAULT_ENGINE_RATES:
        return _DEFAULT_ENGINE_RATES[norm_engine]
    return _FALLBACK_SEC_PER_CHUNK


class EtaEstimator:
    """Adaptive exponential-moving-average ETA estimator for synthesis jobs."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._job_last_ts: dict[str, float] = {}
        self._job_last_chunks: dict[str, int] = {}
        self._job_rates: dict[str, float] = {}
        self._engine_rates: dict[tuple[str, str], float] = {}

    def record_progress(
        self,
        job_id: str,
        engine_id: str,
        device: str | None,
        completed_chunks: int,
        total_chunks: int,
        now: float | None = None,
    ) -> None:
        """Record chunk completion progress and update per-job and per-engine EMAs."""
        current_ts = time.monotonic() if now is None else float(now)
        norm_engine = engine_id.strip().lower()
        device_bucket = _normalize_device_bucket(device)

        with self._lock:
            prev_ts = self._job_last_ts.get(job_id)
            prev_chunks = self._job_last_chunks.get(job_id)

            if prev_ts is None:
                self._job_last_ts[job_id] = current_ts
                self._job_last_chunks[job_id] = completed_chunks
                return

            delta_chunks = completed_chunks - (prev_chunks if prev_chunks is not None else 0)
            if delta_chunks <= 0:
                return

            delta_t = current_ts - prev_ts
            if delta_t > 0.0:
                observed_rate = delta_t / delta_chunks
                self._update_ema(self._job_rates, job_id, observed_rate)
                self._update_ema(
                    self._engine_rates, (norm_engine, device_bucket), observed_rate
                )

            self._job_last_ts[job_id] = current_ts
            self._job_last_chunks[job_id] = completed_chunks

    def mark_paused(self, job_id: str) -> None:
        """Clear active timestamp so pause duration never skews ETA calculations."""
        with self._lock:
            self._job_last_ts.pop(job_id, None)

    def clear_job(self, job_id: str) -> None:
        """Remove all per-job tracking state while retaining learned engine rates."""
        with self._lock:
            self._job_last_ts.pop(job_id, None)
            self._job_last_chunks.pop(job_id, None)
            self._job_rates.pop(job_id, None)

    def estimate_job_eta_sec(self, job: Job) -> float | None:
        """Estimate remaining synthesis seconds for a single job."""
        if job.status in _TERMINAL_STATUSES or job.total_chunks <= 0:
            return None

        remaining = max(0, job.total_chunks - job.completed_chunks)
        if remaining == 0:
            return 0.0

        engine_id = job.engine_snapshot.engine_id.strip().lower()
        device_bucket = resolve_job_device_bucket(job)

        with self._lock:
            rate = self._job_rates.get(job.id)
            if rate is None:
                rate = self._engine_rates.get((engine_id, device_bucket))
        if rate is None:
            rate = _default_rate_for(engine_id, device_bucket)

        return remaining * rate

    def estimate_queue_eta_sec(self, jobs: Sequence[Job]) -> float | None:
        """Sum ETA estimates across all non-terminal jobs in the queue."""
        total = 0.0
        has_estimate = False
        for job in jobs:
            if job.status not in _ACTIVE_QUEUE_STATUSES:
                continue
            estimate = self.estimate_job_eta_sec(job)
            if estimate is not None:
                total += estimate
                has_estimate = True
        return total if has_estimate else None

    @staticmethod
    def _update_ema(store: dict, key: object, observed: float) -> None:
        previous = store.get(key)
        if previous is None:
            store[key] = observed
        else:
            store[key] = (_EMA_ALPHA * observed) + ((1.0 - _EMA_ALPHA) * previous)


def format_eta(seconds: float | None) -> str:
    """Format an ETA duration in seconds into a concise human-readable string."""
    if seconds is None:
        return ""
    if seconds <= 0:
        return "<1s"

    rounded = int(round(seconds))
    if rounded <= 0:
        return "<1s"
    if seconds < 60 and rounded < 60:
        return f"~{rounded}s"
    if rounded < 3600:
        minutes, secs = divmod(rounded, 60)
        return f"~{minutes}m {secs:02d}s"
    hours, rem = divmod(rounded, 3600)
    minutes = rem // 60
    return f"~{hours}h {minutes:02d}m"
