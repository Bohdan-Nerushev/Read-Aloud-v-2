"""Unit tests for JobOrchestrator single-active-engine switching, controls, and OOM handling."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Any

from read_aloud.application.orchestrator import JobOrchestrator
from read_aloud.domain.configs import ExportConfig, ExportFormat
from read_aloud.domain.errors import OomError
from read_aloud.domain.models import Chunk, ChunkStatus, EngineSnapshot, Job, JobStatus, RuntimeMetrics
from read_aloud.infrastructure.tts.registry import EngineRegistry


class _FakeEventBus:
    def __init__(self) -> None:
        self.events: list[tuple[str, Any]] = []

    def publish(self, topic: str, payload: Any = None) -> None:
        self.events.append((topic, payload))


class _FakeRepo:
    def __init__(self) -> None:
        self.jobs: dict[str, Job] = {}
        self.chunks: dict[str, list[Chunk]] = {}
        self.state: dict[str, str] = {}

    def create_job(self, job: Job, chunks: Sequence[Chunk]) -> None:
        self.jobs[job.id] = job
        self.chunks[job.id] = list(chunks)

    def get_job(self, job_id: str) -> Job | None:
        return self.jobs.get(job_id)

    def list_jobs(self) -> list[Job]:
        return list(self.jobs.values())

    def update_job_status(
        self,
        job_id: str,
        status: JobStatus,
        *,
        error_message: str | None = None,
        output_path: Path | None = None,
    ) -> None:
        job = self.jobs[job_id]
        job.status = status
        job.error_message = error_message
        if output_path is not None:
            job.output_path = output_path

    def update_job_progress(self, job_id: str, completed_chunks: int) -> None:
        self.jobs[job_id].completed_chunks = completed_chunks

    def update_queue_order(self, ordered_job_ids: Sequence[str]) -> None:
        for idx, jid in enumerate(ordered_job_ids):
            self.jobs[jid].queue_order = idx

    def delete_job(self, job_id: str) -> None:
        self.jobs.pop(job_id, None)
        self.chunks.pop(job_id, None)

    def get_chunks(self, job_id: str) -> list[Chunk]:
        return list(self.chunks.get(job_id, []))

    def update_chunk_status(
        self,
        job_id: str,
        chunk_index: int,
        status: ChunkStatus,
        *,
        audio_path: Path | None = None,
        duration_sec: float | None = None,
        error: str | None = None,
    ) -> None:
        for chunk in self.chunks[job_id]:
            if chunk.index == chunk_index:
                chunk.status = status
                if audio_path is not None:
                    chunk.audio_path = audio_path
                if duration_sec is not None:
                    chunk.duration_sec = duration_sec
                chunk.error = error
                return

    def get_app_state(self, key: str) -> str | None:
        return self.state.get(key)

    def set_app_state(self, key: str, value: str) -> None:
        self.state[key] = value


class _FakeAudioProcessor:
    def validate_chunk_audio(self, wav_path: Path) -> float:
        return 1.0

    def post_process_chunk(
        self,
        input_path: Path,
        output_path: Path,
        *,
        paragraph_end: bool = False,
    ) -> float:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(input_path.read_bytes())
        return 1.25

    def export_audiobook(
        self,
        chunk_paths: Sequence[Path],
        export_config: ExportConfig,
        *,
        title: str | None = None,
    ) -> Path:
        export_config.output_dir.mkdir(parents=True, exist_ok=True)
        out = export_config.output_dir / f"{export_config.output_name}.{export_config.format.value}"
        out.write_bytes(b"".join(p.read_bytes() for p in chunk_paths))
        return out


class _FakeMonitor:
    def sample(
        self,
        pids: Sequence[int],
        *,
        engine_id: str | None = None,
        device: str | None = None,
        uptime_sec: float = 0.0,
    ) -> RuntimeMetrics:
        if not pids:
            return RuntimeMetrics(
                status="not_active",
                ram_rss_mb=0.0,
                vram_used_mb=0.0,
                active_workers=0,
            )
        return RuntimeMetrics(
            status="active",
            engine_id=engine_id,
            device=device,
            ram_rss_mb=128.0,
            vram_used_mb=1024.0 if device == "cuda" else 0.0,
            active_workers=len(pids),
            uptime_sec=uptime_sec,
        )

    def get_gpu_vram_used_mb(self) -> float:
        return 0.0


class _RecordingPipeline:
    def __init__(
        self,
        engine_id: str,
        lifecycle_log: list[str],
        *,
        on_chunk: Any = None,
    ) -> None:
        self._engine_id = engine_id
        self._log = lifecycle_log
        self._on_chunk = on_chunk
        self._running = False

    @property
    def engine_id(self) -> str:
        return self._engine_id

    def start(self) -> None:
        self._running = True
        self._log.append(f"start:{self._engine_id}")

    def synthesize_chunk(self, chunk: Chunk, output_path: Path) -> Path:
        if self._on_chunk is not None:
            self._on_chunk(chunk)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(f"{self._engine_id}:{chunk.index}".encode())
        return output_path

    def stop(self, timeout_sec: float = 3.0) -> None:
        if self._running:
            self._running = False
            self._log.append(f"stop:{self._engine_id}")

    def get_worker_pids(self) -> list[int]:
        return [4242] if self._running else []


class _RecordingPlugin:
    def __init__(
        self,
        engine_id: str,
        lifecycle_log: list[str],
        *,
        is_local: bool = True,
        on_chunk: Any = None,
    ) -> None:
        self._engine_id = engine_id
        self._log = lifecycle_log
        self._is_local = is_local
        self._on_chunk = on_chunk

    @property
    def engine_id(self) -> str:
        return self._engine_id

    @property
    def display_name(self) -> str:
        return self._engine_id.title()

    @property
    def is_local(self) -> bool:
        return self._is_local

    def requires_gpu(self, config: dict[str, Any]) -> bool:
        return str(config.get("device", "")).startswith("cuda")

    def supported_languages(self) -> tuple[str, ...]:
        return ("en", "uk")

    def validate_config(self, config: dict[str, Any]) -> list[str]:
        return []

    def create_pipeline(self, config: dict[str, Any], workspace: Path) -> _RecordingPipeline:
        return _RecordingPipeline(self._engine_id, self._log, on_chunk=self._on_chunk)


def _make_job(tmp_path: Path, job_id: str, engine_id: str, order: int, **cfg: Any) -> Job:
    ws = tmp_path / "jobs" / job_id
    ws.mkdir(parents=True, exist_ok=True)
    return Job(
        id=job_id,
        source_path=tmp_path / f"{job_id}.txt",
        source_name=f"{job_id}.txt",
        output_name=job_id,
        output_dir=tmp_path / "final",
        export_format=ExportFormat.MP3,
        engine_snapshot=EngineSnapshot(engine_id=engine_id, display_name=engine_id, config=cfg),
        queue_order=order,
        total_chunks=2,
        workspace_dir=ws,
    )


def test_single_active_engine_switches_cleanly_between_jobs(tmp_path: Path) -> None:
    lifecycle: list[str] = []
    repo = _FakeRepo()
    bus = _FakeEventBus()
    registry = EngineRegistry()
    registry.register(_RecordingPlugin("chatterbox", lifecycle))
    registry.register(_RecordingPlugin("piper", lifecycle))

    job_a = _make_job(tmp_path, "job-a", "chatterbox", 0, device="cuda")
    job_b = _make_job(tmp_path, "job-b", "piper", 1, device="cpu")
    repo.create_job(job_a, [Chunk(0, "Hello A0."), Chunk(1, "Hello A1.")])
    repo.create_job(job_b, [Chunk(0, "Hello B0."), Chunk(1, "Hello B1.")])

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_FakeAudioProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
        event_bus=bus,
    )
    results = orch.run_queue()

    assert results == [("job-a", JobStatus.COMPLETED), ("job-b", JobStatus.COMPLETED)]
    # Chatterbox MUST be stopped before Piper starts, and Piper MUST be stopped when queue finishes.
    assert lifecycle == ["start:chatterbox", "stop:chatterbox", "start:piper", "stop:piper"]
    assert orch.active_engine_id is None
    assert orch.get_metrics().status == "not_active"


def test_pause_resume_reuses_completed_chunks_and_cancel_cleans_workspace(tmp_path: Path) -> None:
    lifecycle: list[str] = []
    repo = _FakeRepo()
    bus = _FakeEventBus()
    cleaned: list[Path] = []
    synthesized_indices: list[int] = []

    orch_ref: list[JobOrchestrator] = []

    def _on_chunk(chunk: Chunk) -> None:
        synthesized_indices.append(chunk.index)
        if chunk.index == 0 and len(synthesized_indices) == 1:
            orch_ref[0].pause_job("job-p")

    registry = EngineRegistry()
    registry.register(_RecordingPlugin("piper", lifecycle, on_chunk=_on_chunk))
    job = _make_job(tmp_path, "job-p", "piper", 0, device="cpu")
    repo.create_job(job, [Chunk(0, "First."), Chunk(1, "Second.")])

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_FakeAudioProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
        event_bus=bus,
        workspace_cleaner=cleaned.append,
    )
    orch_ref.append(orch)

    assert orch.run_job("job-p") == JobStatus.PAUSED
    assert repo.get_job("job-p").status == JobStatus.PAUSED  # type: ignore[union-attr]
    assert orch.active_engine_id is None

    # Resume and finish: chunk 0 is already DONE and must not be re-synthesized.
    orch.resume_job("job-p")
    assert orch.run_job("job-p") == JobStatus.COMPLETED
    assert synthesized_indices == [0, 1]

    # Cancel a queued job and confirm workspace_cleaner is called.
    job_c = _make_job(tmp_path, "job-c", "piper", 1, device="cpu")
    repo.create_job(job_c, [Chunk(0, "Cancel me.")])
    orch.cancel_job("job-c")
    assert repo.get_job("job-c").status == JobStatus.CANCELLED  # type: ignore[union-attr]
    assert cleaned == [job_c.workspace_dir]


def test_manual_unload_and_oom_pause_event(tmp_path: Path) -> None:
    lifecycle: list[str] = []
    repo = _FakeRepo()
    bus = _FakeEventBus()

    def _raise_oom(chunk: Chunk) -> None:
        raise OomError("CUDA out of memory while synthesizing chunk 0")

    registry = EngineRegistry()
    registry.register(_RecordingPlugin("chatterbox", lifecycle, on_chunk=_raise_oom))
    job = _make_job(tmp_path, "job-oom", "chatterbox", 0, device="cuda")
    repo.create_job(job, [Chunk(0, "Heavy chunk.")])

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_FakeAudioProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
        event_bus=bus,
    )
    status = orch.run_job("job-oom")
    assert status == JobStatus.PAUSED
    assert repo.get_job("job-oom").status == JobStatus.PAUSED  # type: ignore[union-attr]
    assert repo.get_chunks("job-oom")[0].status == ChunkStatus.PENDING
    assert orch.active_engine_id is None
    assert lifecycle == ["start:chatterbox", "stop:chatterbox"]

    oom_events = [payload for topic, payload in bus.events if topic == "oom_detected"]
    assert len(oom_events) == 1
    assert oom_events[0]["job_id"] == "job-oom"
    assert oom_events[0]["engine_id"] == "chatterbox"

    # Manual unload on idle is idempotent and returns verified zero-retention metrics.
    metrics = orch.unload_active_engine()
    assert metrics.status == "not_active"
    assert metrics.ram_rss_mb == 0.0
    assert metrics.vram_used_mb == 0.0


def test_background_runner_auto_starts_on_enqueue_and_wake(tmp_path: Path) -> None:
    import threading
    import time

    from read_aloud.application.event_bus import EventBus

    lifecycle: list[str] = []
    repo = _FakeRepo()
    bus = EventBus()
    done_event = threading.Event()

    def _on_completed(_topic: str, payload: Any) -> None:
        if payload.get("job_id") == "job-bg":
            done_event.set()

    bus.subscribe("job_completed", _on_completed)

    registry = EngineRegistry()
    registry.register(_RecordingPlugin("piper", lifecycle))

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_FakeAudioProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
        event_bus=bus,
    )
    orch.start_background_runner()
    # Idempotent second start
    orch.start_background_runner()
    try:
        job = _make_job(tmp_path, "job-bg", "piper", 0, device="cpu")
        repo.create_job(job, [Chunk(0, "Chunk 0."), Chunk(1, "Chunk 1.")])
        # Publishing job.enqueued automatically wakes the background runner
        bus.publish("job.enqueued", {"job_id": "job-bg"})

        assert done_event.wait(timeout=3.0), "Background runner did not complete enqueued job"
        # Wait briefly for queue runner to unload engine after draining queue
        deadline = time.monotonic() + 2.0
        while orch.active_engine_id is not None and time.monotonic() < deadline:
            time.sleep(0.02)

        assert repo.get_job("job-bg").status == JobStatus.COMPLETED  # type: ignore[union-attr]
        assert orch.active_engine_id is None
        assert lifecycle == ["start:piper", "stop:piper"]
    finally:
        orch.stop_background_runner(timeout_sec=2.0)


def test_background_runner_pause_unloads_and_resume_reloads_keeping_progress(
    tmp_path: Path,
) -> None:
    import threading

    from read_aloud.application.event_bus import EventBus

    lifecycle: list[str] = []
    repo = _FakeRepo()
    bus = EventBus()
    paused_event = threading.Event()
    completed_event = threading.Event()
    synthesized_indices: list[int] = []
    orch_ref: list[JobOrchestrator] = []

    def _on_status(_topic: str, payload: Any) -> None:
        if payload.get("job_id") == "job-pr":
            if payload.get("status") == JobStatus.PAUSED:
                paused_event.set()
            elif payload.get("status") == JobStatus.COMPLETED:
                completed_event.set()

    bus.subscribe("job_status_changed", _on_status)

    def _on_chunk(chunk: Chunk) -> None:
        synthesized_indices.append(chunk.index)
        if chunk.index == 0 and len(synthesized_indices) == 1:
            orch_ref[0].pause_job("job-pr")

    registry = EngineRegistry()
    registry.register(_RecordingPlugin("piper", lifecycle, on_chunk=_on_chunk))

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_FakeAudioProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
        event_bus=bus,
    )
    orch_ref.append(orch)
    orch.start_background_runner()
    try:
        job = _make_job(tmp_path, "job-pr", "piper", 0, device="cpu")
        repo.create_job(job, [Chunk(0, "First."), Chunk(1, "Second.")])
        orch.wake()

        assert paused_event.wait(timeout=3.0), "Job did not pause"
        assert orch.active_engine_id is None
        assert orch.get_metrics().ram_rss_mb == 0.0
        assert orch.get_metrics().vram_used_mb == 0.0

        # Resume wakes background runner, reloads engine, and finishes from chunk 1
        orch.resume_job("job-pr")
        assert completed_event.wait(timeout=3.0), "Job did not complete after resume"
        assert synthesized_indices == [0, 1]
        assert lifecycle == ["start:piper", "stop:piper", "start:piper", "stop:piper"]
    finally:
        orch.stop_background_runner(timeout_sec=2.0)


def test_cancel_with_delete_record_removes_job_and_workspace(tmp_path: Path) -> None:
    lifecycle: list[str] = []
    repo = _FakeRepo()
    bus = _FakeEventBus()
    cleaned: list[Path] = []
    orch_ref: list[JobOrchestrator] = []

    def _on_chunk(chunk: Chunk) -> None:
        if chunk.index == 0:
            orch_ref[0].cancel_job("job-del-active", delete_record=True)

    registry = EngineRegistry()
    registry.register(_RecordingPlugin("piper", lifecycle, on_chunk=_on_chunk))

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_FakeAudioProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
        event_bus=bus,
        workspace_cleaner=cleaned.append,
    )
    orch_ref.append(orch)

    # 1. Cancel queued job with delete_record=True
    job_q = _make_job(tmp_path, "job-del-q", "piper", 0, device="cpu")
    repo.create_job(job_q, [Chunk(0, "Queued.")])
    orch.cancel_job("job-del-q", delete_record=True)
    assert repo.get_job("job-del-q") is None
    assert job_q.workspace_dir in cleaned
    assert ("job.removed", {"job_id": "job-del-q"}) in bus.events

    # 2. Cancel active running job with delete_record=True
    job_a = _make_job(tmp_path, "job-del-active", "piper", 1, device="cpu")
    repo.create_job(job_a, [Chunk(0, "Chunk 0."), Chunk(1, "Chunk 1.")])
    status = orch.run_job("job-del-active")
    assert status == JobStatus.CANCELLED
    assert repo.get_job("job-del-active") is None
    assert job_a.workspace_dir in cleaned
    assert orch.active_engine_id is None
    assert ("job.removed", {"job_id": "job-del-active"}) in bus.events


def test_metrics_updated_emitted_after_each_chunk(tmp_path: Path) -> None:
    lifecycle: list[str] = []
    repo = _FakeRepo()
    bus = _FakeEventBus()
    registry = EngineRegistry()
    registry.register(_RecordingPlugin("piper", lifecycle))

    job = _make_job(tmp_path, "job-m", "piper", 0, device="cpu")
    repo.create_job(job, [Chunk(0, "One."), Chunk(1, "Two.")])

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_FakeAudioProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
        event_bus=bus,
    )
    assert orch.run_job("job-m") == JobStatus.COMPLETED

    active_metrics = [
        payload
        for topic, payload in bus.events
        if topic == "metrics_updated" and payload.status == "active"
    ]
    # 1 on engine load + 1 per synthesized chunk (2 chunks) = 3 active metrics snapshots
    assert len(active_metrics) == 3


def test_voice_labels_have_no_redundant_language_prefix() -> None:
    from read_aloud.infrastructure.tts.edge.catalog import format_edge_voice_label
    from read_aloud.infrastructure.tts.piper.catalog import format_piper_voice_label

    assert format_piper_voice_label("uk", " uk_UA-lada-medium ") == "uk_UA-lada-medium"
    assert format_edge_voice_label("en", " en-US-AriaNeural ") == "en-US-AriaNeural"


def test_logs_cli_runs_while_single_instance_lock_is_held(
    tmp_path: Path, monkeypatch: Any, capsys: Any
) -> None:
    from read_aloud.infrastructure.xdg import SingleInstanceLock, XdgPaths
    from read_aloud.main import main

    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp_path / "run"))
    paths = XdgPaths.resolve()
    paths.ensure_dirs()

    with SingleInstanceLock(paths.runtime_lock_file):
        # Missing log file exits gracefully
        assert main(["logs", "-n", "10"]) == 0
        out = capsys.readouterr().out
        assert str(paths.log_file) in out
        assert "does not exist yet" in out

        # Existing log file prints trailing lines
        paths.log_file.write_text('{"msg":"line1"}\n{"msg":"line2"}\n{"msg":"line3"}\n', encoding="utf-8")
        assert main(["logs", "-n", "2"]) == 0
        out2 = capsys.readouterr().out
        assert "line1" not in out2
        assert "line2" in out2
        assert "line3" in out2


def test_stop_background_runner_and_shutdown_are_idempotent(tmp_path: Path) -> None:
    lifecycle: list[str] = []
    repo = _FakeRepo()
    registry = EngineRegistry()
    registry.register(_RecordingPlugin("piper", lifecycle))

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_FakeAudioProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
    )
    # Calling stop/shutdown before start must not raise
    orch.stop_background_runner(timeout_sec=1.0)
    orch.shutdown(timeout_sec=1.0)

    # Fresh orchestrator: start -> double stop -> shutdown must all succeed cleanly
    orch2 = JobOrchestrator(
        repo=repo,
        audio_processor=_FakeAudioProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
    )
    orch2.start_background_runner()
    orch2.stop_background_runner(timeout_sec=2.0)
    orch2.stop_background_runner(timeout_sec=2.0)
    orch2.shutdown(timeout_sec=2.0)


def test_cancel_queued_job_while_another_is_active_keeps_active_engine(tmp_path: Path) -> None:
    lifecycle: list[str] = []
    repo = _FakeRepo()
    bus = _FakeEventBus()
    orch_ref: list[JobOrchestrator] = []
    cancelled_during_chunk: list[bool] = []

    def _failing_cleaner(path: Path) -> None:
        raise OSError("locked file")

    def _on_chunk(chunk: Chunk) -> None:
        if chunk.index == 0 and not cancelled_during_chunk:
            cancelled_during_chunk.append(True)
            orch_ref[0].cancel_job("job-queued", delete_record=True)

    registry = EngineRegistry()
    registry.register(_RecordingPlugin("piper", lifecycle, on_chunk=_on_chunk))

    job_active = _make_job(tmp_path, "job-active", "piper", 0, device="cpu")
    job_queued = _make_job(tmp_path, "job-queued", "piper", 1, device="cpu")
    repo.create_job(job_active, [Chunk(0, "Chunk 0."), Chunk(1, "Chunk 1.")])
    repo.create_job(job_queued, [Chunk(0, "Queued chunk.")])

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_FakeAudioProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
        event_bus=bus,
        workspace_cleaner=_failing_cleaner,
    )
    orch_ref.append(orch)

    status = orch.run_job("job-active")
    assert status == JobStatus.COMPLETED
    assert repo.get_job("job-active").status == JobStatus.COMPLETED  # type: ignore[union-attr]
    # Queued job was removed even though workspace cleaner raised OSError
    assert repo.get_job("job-queued") is None
    # Active engine stayed loaded throughout job-active and only stopped once at end
    assert lifecycle == ["start:piper", "stop:piper"]


def test_startup_failure_marks_job_failed_without_spinning(tmp_path: Path) -> None:
    import threading

    from read_aloud.application.event_bus import EventBus

    class _BrokenPipeline(_RecordingPipeline):
        def start(self) -> None:
            raise RuntimeError("weights file missing")

    class _BrokenPlugin(_RecordingPlugin):
        def create_pipeline(self, config: dict[str, Any], workspace: Path) -> _RecordingPipeline:
            return _BrokenPipeline(self._engine_id, self._log)

    lifecycle: list[str] = []
    repo = _FakeRepo()
    bus = EventBus()
    failed_event = threading.Event()
    fail_count = {"n": 0}

    def _on_failed(_topic: str, payload: Any) -> None:
        if payload.get("job_id") == "job-bad-start":
            fail_count["n"] += 1
            failed_event.set()

    bus.subscribe("job_failed", _on_failed)
    registry = EngineRegistry()
    registry.register(_BrokenPlugin("piper", lifecycle))

    job = _make_job(tmp_path, "job-bad-start", "piper", 0, device="cpu")
    repo.create_job(job, [Chunk(0, "Test.")])

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_FakeAudioProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
        event_bus=bus,
    )
    orch.start_background_runner()
    try:
        orch.wake()
        assert failed_event.wait(timeout=3.0), "Broken startup job was not marked FAILED"
        assert repo.get_job("job-bad-start").status == JobStatus.FAILED  # type: ignore[union-attr]
        assert "weights file missing" in (repo.get_job("job-bad-start").error_message or "")  # type: ignore[union-attr]
        assert fail_count["n"] == 1
    finally:
        orch.stop_background_runner(timeout_sec=2.0)


def test_pause_all_and_resume_all_requeues_paused_jobs_and_completes(tmp_path: Path) -> None:
    import threading

    from read_aloud.application.event_bus import EventBus

    lifecycle: list[str] = []
    repo = _FakeRepo()
    bus = EventBus()
    paused_event = threading.Event()
    completed_event = threading.Event()
    orch_ref: list[JobOrchestrator] = []
    did_pause = {"flag": False}

    def _on_status(_topic: str, payload: Any) -> None:
        if payload.get("job_id") == "job-pause-all" and payload.get("status") == JobStatus.PAUSED:
            paused_event.set()

    def _on_completed(_topic: str, payload: Any) -> None:
        if payload.get("job_id") == "job-pause-all":
            completed_event.set()

    def _on_chunk(chunk: Chunk) -> None:
        if chunk.index == 0 and not did_pause["flag"]:
            did_pause["flag"] = True
            orch_ref[0].pause_all()

    bus.subscribe("job_status_changed", _on_status)
    bus.subscribe("job_completed", _on_completed)

    registry = EngineRegistry()
    registry.register(_RecordingPlugin("piper", lifecycle, on_chunk=_on_chunk))

    job = _make_job(tmp_path, "job-pause-all", "piper", 0, device="cpu")
    repo.create_job(job, [Chunk(0, "Chunk zero."), Chunk(1, "Chunk one.")])

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_FakeAudioProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
        event_bus=bus,
    )
    orch_ref.append(orch)
    orch.start_background_runner()
    try:
        orch.wake()
        assert paused_event.wait(timeout=3.0), "Job did not pause after pause_all()"
        assert repo.get_job("job-pause-all").status == JobStatus.PAUSED  # type: ignore[union-attr]

        # Clicking Resume All must transition PAUSED jobs back to QUEUED and resume execution
        orch.resume_all()
        assert completed_event.wait(timeout=3.0), "Job did not resume and complete after resume_all()"
        final_job = repo.get_job("job-pause-all")
        assert final_job is not None
        assert final_job.status == JobStatus.COMPLETED
        assert final_job.completed_chunks == 2
        assert lifecycle == ["start:piper", "stop:piper", "start:piper", "stop:piper"]
    finally:
        orch.stop_background_runner(timeout_sec=2.0)


def test_engine_binding_key_distinguishes_chatterbox_generation_params() -> None:
    from read_aloud.application.orchestrator import _engine_binding_key

    plugin = _RecordingPlugin("chatterbox", [], is_local=True)
    base_cfg = {
        "device": "cpu",
        "language_id": "en",
        "exaggeration": 0.5,
        "cfg_weight": 0.4,
        "temperature": 0.7,
        "repetition_penalty": 2.0,
        "audio_prompt_path": "/tmp/ref_a.wav",
        "reference_audio": "/tmp/ref_a.wav",
    }
    base_key = _engine_binding_key(
        plugin,
        EngineSnapshot(engine_id="chatterbox", display_name="Chatterbox", config=dict(base_cfg)),
    )
    assert (
        _engine_binding_key(
            plugin,
            EngineSnapshot(engine_id="chatterbox", display_name="Chatterbox", config=dict(base_cfg)),
        )
        == base_key
    )

    for key, alt_val in (
        ("exaggeration", 0.9),
        ("cfg_weight", 0.8),
        ("temperature", 1.1),
        ("repetition_penalty", 1.5),
        ("audio_prompt_path", "/tmp/ref_b.wav"),
        ("reference_audio", "/tmp/ref_b.wav"),
    ):
        changed_cfg = dict(base_cfg)
        changed_cfg[key] = alt_val
        assert (
            _engine_binding_key(
                plugin,
                EngineSnapshot(engine_id="chatterbox", display_name="Chatterbox", config=changed_cfg),
            )
            != base_key
        )


def test_queued_chatterbox_jobs_with_different_audio_prompt_restart_worker(tmp_path: Path) -> None:
    lifecycle: list[str] = []
    repo = _FakeRepo()
    registry = EngineRegistry()
    registry.register(_RecordingPlugin("chatterbox", lifecycle))

    job1 = _make_job(
        tmp_path,
        "cb-1",
        "chatterbox",
        0,
        device="cpu",
        audio_prompt_path="/tmp/voice1.wav",
        cfg_weight=0.4,
    )
    job2 = _make_job(
        tmp_path,
        "cb-2",
        "chatterbox",
        1,
        device="cpu",
        audio_prompt_path="/tmp/voice2.wav",
        cfg_weight=0.4,
    )
    repo.create_job(job1, [Chunk(0, "One.")])
    repo.create_job(job2, [Chunk(0, "Two.")])

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_FakeAudioProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
    )
    assert orch.run_job("cb-1") == JobStatus.COMPLETED
    assert orch.run_job("cb-2") == JobStatus.COMPLETED
    assert lifecycle == ["start:chatterbox", "stop:chatterbox", "start:chatterbox", "stop:chatterbox"]


def test_execute_job_loop_pipelines_post_process_with_next_synthesis(tmp_path: Path) -> None:
    import threading

    main_thread_id = threading.get_ident()
    repo_thread_ids: list[int] = []

    class _ThreadCheckingRepo(_FakeRepo):
        def update_chunk_status(self, *args: Any, **kwargs: Any) -> None:
            repo_thread_ids.append(threading.get_ident())
            super().update_chunk_status(*args, **kwargs)

        def update_job_progress(self, *args: Any, **kwargs: Any) -> None:
            repo_thread_ids.append(threading.get_ident())
            super().update_job_progress(*args, **kwargs)

        def update_job_status(self, *args: Any, **kwargs: Any) -> None:
            repo_thread_ids.append(threading.get_ident())
            super().update_job_status(*args, **kwargs)

    post0_started = threading.Event()
    synth1_started = threading.Event()
    overlap_checks = {"post0_saw_synth1": False, "synth1_saw_post0": False}
    exported_order: list[str] = []

    class _OverlapAudioProcessor(_FakeAudioProcessor):
        def post_process_chunk(
            self,
            input_path: Path,
            output_path: Path,
            *,
            paragraph_end: bool = False,
        ) -> float:
            if "chunk_00000" in input_path.name:
                post0_started.set()
                overlap_checks["post0_saw_synth1"] = synth1_started.wait(timeout=0.5)
            return super().post_process_chunk(input_path, output_path, paragraph_end=paragraph_end)

        def export_audiobook(
            self,
            chunk_paths: Sequence[Path],
            export_config: ExportConfig,
            *,
            title: str | None = None,
        ) -> Path:
            exported_order.extend(p.name for p in chunk_paths)
            return super().export_audiobook(chunk_paths, export_config, title=title)

    def _on_chunk(chunk: Chunk) -> None:
        if chunk.index == 1:
            synth1_started.set()
            overlap_checks["synth1_saw_post0"] = post0_started.wait(timeout=0.5)

    lifecycle: list[str] = []
    repo = _ThreadCheckingRepo()
    bus = _FakeEventBus()
    registry = EngineRegistry()
    registry.register(_RecordingPlugin("piper", lifecycle, on_chunk=_on_chunk))

    job = _make_job(tmp_path, "job-pipe", "piper", 0, device="cpu")
    repo.create_job(job, [Chunk(0, "C0."), Chunk(1, "C1."), Chunk(2, "C2.")])

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_OverlapAudioProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
        event_bus=bus,
    )
    status = orch.run_job("job-pipe")
    assert status == JobStatus.COMPLETED
    assert overlap_checks == {"post0_saw_synth1": True, "synth1_saw_post0": True}
    assert exported_order == ["chunk_00000.wav", "chunk_00001.wav", "chunk_00002.wav"]
    assert all(tid == main_thread_id for tid in repo_thread_ids)

    progress_events = [p["completed_chunks"] for t, p in bus.events if t == "job_progress"]
    assert progress_events == [1, 2, 3]
    raw_files = list((job.workspace_dir / "audio_chunks").glob("*.raw.wav"))
    assert raw_files == []


def test_pipelining_oom_on_next_chunk_flushes_pending_post_before_pause(tmp_path: Path) -> None:
    import threading
    import time

    post0_finished = threading.Event()

    class _SlowPostProcessor(_FakeAudioProcessor):
        def post_process_chunk(
            self,
            input_path: Path,
            output_path: Path,
            *,
            paragraph_end: bool = False,
        ) -> float:
            if "chunk_00000" in input_path.name:
                time.sleep(0.05)
                res = super().post_process_chunk(input_path, output_path, paragraph_end=paragraph_end)
                post0_finished.set()
                return res
            return super().post_process_chunk(input_path, output_path, paragraph_end=paragraph_end)

    def _on_chunk(chunk: Chunk) -> None:
        if chunk.index == 1:
            raise OomError("CUDA out of memory")

    repo = _FakeRepo()
    bus = _FakeEventBus()
    registry = EngineRegistry()
    registry.register(_RecordingPlugin("chatterbox", [], on_chunk=_on_chunk))

    job = _make_job(tmp_path, "job-oom-pipe", "chatterbox", 0, device="cuda")
    repo.create_job(job, [Chunk(0, "C0."), Chunk(1, "C1.")])

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_SlowPostProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
        event_bus=bus,
    )
    status = orch.run_job("job-oom-pipe")
    assert status == JobStatus.PAUSED
    assert post0_finished.is_set()
    chunks = repo.get_chunks("job-oom-pipe")
    assert chunks[0].status == ChunkStatus.DONE
    assert chunks[1].status == ChunkStatus.PENDING
    assert repo.get_job("job-oom-pipe").completed_chunks == 1  # type: ignore[union-attr]
    assert list((job.workspace_dir / "audio_chunks").glob("*.raw.wav")) == []
    assert any(t == "oom_detected" for t, _ in bus.events)


def test_pipelining_post_process_error_fails_correct_chunk_and_cleans_raw_files(
    tmp_path: Path,
) -> None:
    class _FailingPostProcessor(_FakeAudioProcessor):
        def post_process_chunk(
            self,
            input_path: Path,
            output_path: Path,
            *,
            paragraph_end: bool = False,
        ) -> float:
            if "chunk_00000" in input_path.name:
                raise RuntimeError("ffmpeg boom")
            return super().post_process_chunk(input_path, output_path, paragraph_end=paragraph_end)

    repo = _FakeRepo()
    bus = _FakeEventBus()
    registry = EngineRegistry()
    registry.register(_RecordingPlugin("piper", []))

    job = _make_job(tmp_path, "job-post-err", "piper", 0, device="cpu")
    repo.create_job(job, [Chunk(0, "C0."), Chunk(1, "C1.")])

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_FailingPostProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
        event_bus=bus,
    )
    status = orch.run_job("job-post-err")
    assert status == JobStatus.FAILED
    chunks = repo.get_chunks("job-post-err")
    assert chunks[0].status == ChunkStatus.FAILED
    assert "ffmpeg boom" in (chunks[0].error or "")
    assert chunks[1].status == ChunkStatus.PENDING
    assert list((job.workspace_dir / "audio_chunks").glob("*.raw.wav")) == []


def test_pipelining_concurrent_synth_and_post_failure_logs_and_updates_both_chunks(
    tmp_path: Path,
    caplog: Any,
) -> None:
    import logging
    import time

    class _FailingPostProcessor(_FakeAudioProcessor):
        def post_process_chunk(
            self,
            input_path: Path,
            output_path: Path,
            *,
            paragraph_end: bool = False,
        ) -> float:
            if "chunk_00000" in input_path.name:
                time.sleep(0.02)
                raise RuntimeError("post boom")
            return super().post_process_chunk(input_path, output_path, paragraph_end=paragraph_end)

    def _on_chunk(chunk: Chunk) -> None:
        if chunk.index == 1:
            raise RuntimeError("synth boom")

    repo = _FakeRepo()
    registry = EngineRegistry()
    registry.register(_RecordingPlugin("piper", [], on_chunk=_on_chunk))

    job = _make_job(tmp_path, "job-both-err", "piper", 0, device="cpu")
    repo.create_job(job, [Chunk(0, "C0."), Chunk(1, "C1.")])

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_FailingPostProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
    )
    with caplog.at_level(logging.WARNING, logger="read_aloud"):
        status = orch.run_job("job-both-err")

    assert status == JobStatus.FAILED
    chunks = repo.get_chunks("job-both-err")
    assert chunks[0].status == ChunkStatus.FAILED
    assert "post boom" in (chunks[0].error or "")
    assert chunks[1].status == ChunkStatus.FAILED
    assert "synth boom" in (chunks[1].error or "")
    assert "Pending chunk post-processing failed during synthesis error" in caplog.text
    assert list((job.workspace_dir / "audio_chunks").glob("*.raw.wav")) == []


def test_pipelining_pause_and_cancel_flush_pending_post_cleanly(tmp_path: Path) -> None:
    import threading
    import time

    post0_finished = threading.Event()
    orch_ref: list[JobOrchestrator] = []

    class _SlowPostProcessor(_FakeAudioProcessor):
        def post_process_chunk(
            self,
            input_path: Path,
            output_path: Path,
            *,
            paragraph_end: bool = False,
        ) -> float:
            if "chunk_00000" in input_path.name:
                time.sleep(0.05)
                res = super().post_process_chunk(input_path, output_path, paragraph_end=paragraph_end)
                post0_finished.set()
                return res
            return super().post_process_chunk(input_path, output_path, paragraph_end=paragraph_end)

    def _on_chunk_pause(chunk: Chunk) -> None:
        if chunk.index == 0:
            orch_ref[0].pause_job("job-pause-pipe")

    repo = _FakeRepo()
    registry = EngineRegistry()
    registry.register(_RecordingPlugin("piper", [], on_chunk=_on_chunk_pause))

    job = _make_job(tmp_path, "job-pause-pipe", "piper", 0, device="cpu")
    repo.create_job(job, [Chunk(0, "C0."), Chunk(1, "C1.")])

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_SlowPostProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
    )
    orch_ref.append(orch)
    status = orch.run_job("job-pause-pipe")
    assert status == JobStatus.PAUSED
    assert post0_finished.is_set()
    assert repo.get_chunks("job-pause-pipe")[0].status == ChunkStatus.DONE
    assert repo.get_job("job-pause-pipe").completed_chunks == 1  # type: ignore[union-attr]
    assert list((job.workspace_dir / "audio_chunks").glob("*.raw.wav")) == []


def test_pipelining_cancel_flushes_pending_post_before_cleanup(tmp_path: Path) -> None:
    import threading
    import time

    post0_finished = threading.Event()
    cleanup_saw_post0_done = {"flag": False}
    orch_ref: list[JobOrchestrator] = []

    class _SlowPostProcessor(_FakeAudioProcessor):
        def post_process_chunk(
            self,
            input_path: Path,
            output_path: Path,
            *,
            paragraph_end: bool = False,
        ) -> float:
            if "chunk_00000" in input_path.name:
                time.sleep(0.05)
                res = super().post_process_chunk(input_path, output_path, paragraph_end=paragraph_end)
                post0_finished.set()
                return res
            return super().post_process_chunk(input_path, output_path, paragraph_end=paragraph_end)

    def _on_chunk_cancel(chunk: Chunk) -> None:
        if chunk.index == 0:
            orch_ref[0].cancel_job("job-cancel-pipe")

    def _cleaner(ws: Path) -> None:
        cleanup_saw_post0_done["flag"] = post0_finished.is_set()

    repo = _FakeRepo()
    registry = EngineRegistry()
    registry.register(_RecordingPlugin("piper", [], on_chunk=_on_chunk_cancel))

    job = _make_job(tmp_path, "job-cancel-pipe", "piper", 0, device="cpu")
    repo.create_job(job, [Chunk(0, "C0."), Chunk(1, "C1.")])

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_SlowPostProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
        workspace_cleaner=_cleaner,
    )
    orch_ref.append(orch)
    status = orch.run_job("job-cancel-pipe")
    assert status == JobStatus.CANCELLED
    assert cleanup_saw_post0_done["flag"] is True
    assert list((job.workspace_dir / "audio_chunks").glob("*.raw.wav")) == []


def test_nonspeakable_persisted_chunk_emits_silence_without_calling_tts(
    tmp_path: Path,
) -> None:
    import wave

    synthesized_indices: list[int] = []
    repo = _FakeRepo()
    registry = EngineRegistry()
    registry.register(
        _RecordingPlugin("piper", [], on_chunk=lambda c: synthesized_indices.append(c.index))
    )

    job = _make_job(tmp_path, "job-punct-fallback", "piper", 0, device="cpu")
    chunks = [
        Chunk(0, "— Ну ты даёшь, подруга!", paragraph_end=True),
        Chunk(1, "— …", paragraph_end=True),
        Chunk(2, "Я шла дальше.", paragraph_end=True),
    ]
    repo.create_job(job, chunks)

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_FakeAudioProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
    )
    status = orch.run_job("job-punct-fallback")

    assert status == JobStatus.COMPLETED
    assert synthesized_indices == [0, 2]
    persisted_chunks = repo.get_chunks("job-punct-fallback")
    assert all(c.status == ChunkStatus.DONE for c in persisted_chunks)
    assert persisted_chunks[1].audio_path is not None
    assert persisted_chunks[1].audio_path.is_file()
    with wave.open(str(persisted_chunks[1].audio_path), "rb") as wf:
        assert wf.getnchannels() == 1
        assert wf.getframerate() == 24000
        assert wf.getsampwidth() == 2
        assert wf.getnframes() > 0


def test_speakable_chunk_zero_duration_fails_with_chunk_context(tmp_path: Path) -> None:
    from read_aloud.domain.errors import ValidationError

    class _ZeroAudioProcessor(_FakeAudioProcessor):
        def post_process_chunk(
            self,
            input_path: Path,
            output_path: Path,
            *,
            paragraph_end: bool = False,
        ) -> float:
            raise ValidationError(f"Chunk audio has zero duration: '{input_path}'")

    repo = _FakeRepo()
    registry = EngineRegistry()
    registry.register(_RecordingPlugin("piper", []))

    job = _make_job(tmp_path, "job-real-zero", "piper", 0, device="cpu")
    repo.create_job(job, [Chunk(0, "Реальный текст который не синтезировался.", paragraph_end=True)])

    orch = JobOrchestrator(
        repo=repo,
        audio_processor=_ZeroAudioProcessor(),
        monitor=_FakeMonitor(),
        registry=registry,
    )
    status = orch.run_job("job-real-zero")

    assert status == JobStatus.FAILED
    failed_job = repo.get_job("job-real-zero")
    assert failed_job is not None and failed_job.error_message is not None
    assert "Chunk #0" in failed_job.error_message
    assert "piper" in failed_job.error_message
    assert "Реальный текст" in failed_job.error_message
    assert "zero duration" in failed_job.error_message
