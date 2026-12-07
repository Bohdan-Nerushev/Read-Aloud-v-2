"""Unit tests for pure-Python EtaEstimator and format_eta."""

from __future__ import annotations

from pathlib import Path

import pytest

from read_aloud.application.eta import EtaEstimator, format_eta, resolve_job_device_bucket
from read_aloud.domain.configs import ExportFormat
from read_aloud.domain.models import EngineSnapshot, Job, JobStatus


def _make_job(
    job_id: str,
    engine_id: str,
    *,
    status: JobStatus = JobStatus.QUEUED,
    total_chunks: int = 10,
    completed_chunks: int = 0,
    config: dict | None = None,
) -> Job:
    return Job(
        id=job_id,
        source_path=Path(f"{job_id}.txt"),
        source_name=f"{job_id}.txt",
        output_name=job_id,
        output_dir=Path("final"),
        export_format=ExportFormat.MP3,
        engine_snapshot=EngineSnapshot(
            engine_id=engine_id,
            display_name=engine_id,
            config=dict(config or {}),
        ),
        status=status,
        total_chunks=total_chunks,
        completed_chunks=completed_chunks,
        workspace_dir=Path(f"ws/{job_id}"),
    )


def test_default_rates_and_terminal_statuses() -> None:
    est = EtaEstimator()

    assert est.estimate_job_eta_sec(_make_job("p", "piper", total_chunks=10)) == pytest.approx(4.0)
    assert est.estimate_job_eta_sec(_make_job("e", "edge", total_chunks=10)) == pytest.approx(8.0)
    assert est.estimate_job_eta_sec(
        _make_job("cc", "chatterbox", total_chunks=10, config={"device": "cpu"})
    ) == pytest.approx(100.0)
    assert est.estimate_job_eta_sec(
        _make_job("cg", "chatterbox", total_chunks=10, config={"device": "cuda:0"})
    ) == pytest.approx(25.0)
    assert est.estimate_job_eta_sec(_make_job("u", "custom", total_chunks=10)) == pytest.approx(
        10.0
    )

    for terminal in (JobStatus.COMPLETED, JobStatus.CANCELLED, JobStatus.FAILED):
        assert est.estimate_job_eta_sec(_make_job("t", "piper", status=terminal)) is None

    assert est.estimate_job_eta_sec(_make_job("z", "piper", total_chunks=0)) is None
    assert (
        est.estimate_job_eta_sec(_make_job("d", "piper", total_chunks=5, completed_chunks=5))
        == 0.0
    )


def test_record_progress_updates_ema_and_shares_engine_rate() -> None:
    est = EtaEstimator()

    # Initial anchor at t=100, completed=0
    est.record_progress("j1", "piper", "cpu", 0, 10, now=100.0)
    # 2 chunks in 4.0s -> 2.0s/chunk
    est.record_progress("j1", "piper", "cpu", 2, 10, now=104.0)
    # 2 more chunks in 2.0s -> 1.0s/chunk -> EMA = 0.3*1.0 + 0.7*2.0 = 1.7s/chunk
    est.record_progress("j1", "piper", "cpu", 4, 10, now=106.0)

    j1 = _make_job("j1", "piper", status=JobStatus.RUNNING, total_chunks=10, completed_chunks=4)
    assert est.estimate_job_eta_sec(j1) == pytest.approx(6 * 1.7)

    # New job with same engine/device inherits learned engine rate (1.7s/chunk)
    j2 = _make_job("j2", "piper", status=JobStatus.QUEUED, total_chunks=5, completed_chunks=0)
    assert est.estimate_job_eta_sec(j2) == pytest.approx(5 * 1.7)

    # clear_job drops per-job state but keeps learned engine rate
    est.clear_job("j1")
    assert est.estimate_job_eta_sec(j2) == pytest.approx(5 * 1.7)


def test_mark_paused_prevents_pause_duration_from_skewing_eta() -> None:
    est = EtaEstimator()
    est.record_progress("j1", "piper", "cpu", 0, 10, now=10.0)
    est.record_progress("j1", "piper", "cpu", 1, 10, now=12.0)  # 2.0s/chunk

    # Pause for 1 hour
    est.mark_paused("j1")
    # Resume anchor at t=3612.0 (should NOT count 3600s pause as chunk time)
    est.record_progress("j1", "piper", "cpu", 2, 10, now=3612.0)

    job = _make_job("j1", "piper", status=JobStatus.RUNNING, total_chunks=10, completed_chunks=2)
    assert est.estimate_job_eta_sec(job) == pytest.approx(8 * 2.0)


def test_estimate_queue_eta_sums_non_terminal_jobs() -> None:
    est = EtaEstimator()
    jobs = [
        _make_job("j1", "piper", status=JobStatus.RUNNING, total_chunks=10, completed_chunks=5),
        _make_job("j2", "edge", status=JobStatus.QUEUED, total_chunks=10, completed_chunks=0),
        _make_job("j3", "piper", status=JobStatus.PAUSED, total_chunks=5, completed_chunks=0),
        _make_job("j4", "piper", status=JobStatus.COMPLETED, total_chunks=10, completed_chunks=10),
        _make_job("j5", "piper", status=JobStatus.FAILED, total_chunks=10, completed_chunks=2),
    ]
    # j1: 5 * 0.4 = 2.0; j2: 10 * 0.8 = 8.0; j3: 5 * 0.4 = 2.0 -> total 12.0
    assert est.estimate_queue_eta_sec(jobs) == pytest.approx(12.0)
    assert est.estimate_queue_eta_sec([jobs[3], jobs[4]]) is None
    assert est.estimate_queue_eta_sec([]) is None


def test_format_eta() -> None:
    assert format_eta(None) == ""
    assert format_eta(0.0) == "<1s"
    assert format_eta(-2.0) == "<1s"
    assert format_eta(0.2) == "<1s"
    assert format_eta(5.4) == "~5s"
    assert format_eta(59.4) == "~59s"
    assert format_eta(60.0) == "~1m 00s"
    assert format_eta(125.0) == "~2m 05s"
    assert format_eta(3600.0) == "~1h 00m"
    assert format_eta(3665.0) == "~1h 01m"


def test_record_progress_preserves_timestamp_on_zero_chunk_calls() -> None:
    est = EtaEstimator()
    edge_job = _make_job("e1", "edge", status=JobStatus.RUNNING, total_chunks=10, completed_chunks=0)
    bucket = resolve_job_device_bucket(edge_job)
    assert bucket == "cloud"

    # Initial anchor at t=100.0 with 0 chunks
    est.record_progress("e1", "edge", bucket, 0, 10, now=100.0)
    # Repeated zero-delta progress calls (e.g., unrelated queue events) must NOT reset anchor timestamp
    est.record_progress("e1", "edge", bucket, 0, 10, now=103.5)
    est.record_progress("e1", "edge", bucket, 0, 10, now=104.0)
    # Chunk 1 completes at t=105.0 -> true elapsed time is 5.0s (not 1.0s)
    est.record_progress("e1", "edge", bucket, 1, 10, now=105.0)

    running = _make_job("e1", "edge", status=JobStatus.RUNNING, total_chunks=10, completed_chunks=1)
    assert est.estimate_job_eta_sec(running) == pytest.approx(9 * 5.0)

    # Next edge job inherits learned ("edge", "cloud") rate of 5.0s/chunk
    queued = _make_job("e2", "edge", status=JobStatus.QUEUED, total_chunks=4, completed_chunks=0)
    assert est.estimate_job_eta_sec(queued) == pytest.approx(4 * 5.0)
