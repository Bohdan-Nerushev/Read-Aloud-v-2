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
