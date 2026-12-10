"""Unit tests for intermediate artifact cleanup, orphan workspace removal, and logging."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from read_aloud.application.event_bus import EventBus
from read_aloud.application.orchestrator import JobOrchestrator
from read_aloud.application.queue_service import QueueService
from read_aloud.application.recovery_service import RecoveryService
from read_aloud.application.use_cases.enqueue_job import EnqueueJobUseCase
from read_aloud.domain.configs import ExportConfig
from read_aloud.domain.errors import FatalError, OomError, StorageError
from read_aloud.domain.models import Chunk, ChunkStatus, EngineSnapshot, JobStatus, RuntimeMetrics
from read_aloud.infrastructure.audio.ffmpeg_processor import FfmpegAudioProcessor
from read_aloud.infrastructure.logging.jsonl_logger import RedactingJsonlFormatter
from read_aloud.infrastructure.models.downloader import TrustedModelDownloader
from read_aloud.infrastructure.persistence.sqlite_repo import SqliteJobRepository
from read_aloud.infrastructure.persistence.workspace_manager import JobWorkspaceManager


class _FakeMonitor:
    def sample(self, pids, **kwargs) -> RuntimeMetrics:
        return RuntimeMetrics()


class _FakePipeline:
    def __init__(self, *, fail_on_chunk: int | None = None, exc_factory=None) -> None:
        self._fail_on_chunk = fail_on_chunk
        self._exc_factory = exc_factory

    def start(self) -> None:
        return None

    def synthesize_chunk(self, chunk: Chunk, output_wav_path: Path) -> Path:
        output_wav_path.parent.mkdir(parents=True, exist_ok=True)
        output_wav_path.write_bytes(b"RIFF_RAW")
        if self._fail_on_chunk == chunk.index and self._exc_factory is not None:
            raise self._exc_factory()
        return output_wav_path

    def get_worker_pids(self) -> list[int]:
        return []

    def stop(self, timeout_sec: float = 3.0) -> None:
        return None


class _FakePlugin:
    engine_id = "piper"
    display_name = "Piper"
    is_local = True

    def __init__(self, pipeline: _FakePipeline) -> None:
        self._pipeline = pipeline

    def validate_config(self, config: dict) -> list[str]:
        return []

    def requires_gpu(self, config: dict) -> bool:
        return False

    def create_pipeline(self, config: dict, workspace_dir: Path) -> _FakePipeline:
        return self._pipeline


class _FakeRegistry:
    def __init__(self, plugin: _FakePlugin) -> None:
        self._plugin = plugin

    def get(self, engine_id: str) -> _FakePlugin:
        return self._plugin


class _FakeAudioProcessor:
    def __init__(self, *, fail_on_name: str | None = None, exc_factory=None) -> None:
        self._fail_on_name = fail_on_name
        self._exc_factory = exc_factory

    def post_process_chunk(
        self, input_path: Path, output_path: Path, *, paragraph_end: bool = False
    ) -> float:
        if self._fail_on_name and self._fail_on_name in output_path.name and self._exc_factory:
            raise self._exc_factory()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(b"RIFF_FINAL")
        return 1.0

    def export_audiobook(
        self, chunk_paths: list[Path], export_config: ExportConfig, *, title: str | None = None
    ) -> Path:
        out = export_config.output_dir / f"{export_config.output_name}.mp3"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(b"MP3")
        return out


def test_orchestrator_removes_raw_wav_in_finally_on_oom_and_preserves_done_chunks_on_failure(
    tmp_path: Path,
) -> None:
    repo = SqliteJobRepository(tmp_path / "state.db")
    ws_mgr = JobWorkspaceManager(tmp_path / "jobs")
    queue_svc = QueueService(repo)
    enqueue_uc = EnqueueJobUseCase(repo, ws_mgr)

    try:
        # Case 1: OomError during post_process_chunk still deletes *.raw.wav.
        oom_job = enqueue_uc.execute(
            source_path=tmp_path / "oom.txt",
            text="First paragraph for OOM test.",
            engine_snapshot=EngineSnapshot(engine_id="piper", display_name="Piper"),
            export_config=ExportConfig(output_dir=tmp_path / "out"),
        )
        oom_proc = _FakeAudioProcessor(
            fail_on_name="chunk_00000.wav",
            exc_factory=lambda: OomError("CUDA OOM"),
        )
        orchestrator_oom = JobOrchestrator(
            repo=repo,
            audio_processor=oom_proc,
            monitor=_FakeMonitor(),
            registry=_FakeRegistry(_FakePlugin(_FakePipeline())),
        )
        status_oom = orchestrator_oom.run_job(oom_job.id)
        assert status_oom == JobStatus.PAUSED
        assert list(oom_job.workspace_dir.rglob("*.raw.wav")) == []

        # Case 2: FatalError on chunk 1 deletes raw.wav and keeps DONE chunk 0 for Retry.
        fail_job = enqueue_uc.execute(
            source_path=tmp_path / "fail.txt",
            text="Paragraph zero is valid.\n\nParagraph one will fail.",
            engine_snapshot=EngineSnapshot(engine_id="piper", display_name="Piper"),
            export_config=ExportConfig(output_dir=tmp_path / "out"),
        )
        fail_proc = _FakeAudioProcessor(
            fail_on_name="chunk_00001.wav",
            exc_factory=lambda: FatalError("Synthesis failed"),
        )
        orchestrator_fail = JobOrchestrator(
            repo=repo,
            audio_processor=fail_proc,
            monitor=_FakeMonitor(),
            registry=_FakeRegistry(_FakePlugin(_FakePipeline())),
        )
        status_fail = orchestrator_fail.run_job(fail_job.id)
        assert status_fail == JobStatus.FAILED
        assert list(fail_job.workspace_dir.rglob("*.raw.wav")) == []
        assert (fail_job.workspace_dir / "audio_chunks" / "chunk_00000.wav").is_file()
    finally:
        repo.close()


def test_workspace_manager_cleanup_stale_artifacts_and_orphaned_workspaces(
    tmp_path: Path,
) -> None:
    jobs_root = tmp_path / "jobs"
    mgr = JobWorkspaceManager(jobs_root)
    ws_active = mgr.create_workspace()
    ws_orphan = mgr.create_workspace()

    keep_wav = ws_active / "audio_chunks" / "chunk_00001.wav"
    keep_wav.write_bytes(b"valid")
    chunks_json = ws_active / "chunks.json"
    chunks_json.write_text("[]", encoding="utf-8")
    tmp_file = ws_active / "chunks.json.tmp"
    raw_file = ws_active / "audio_chunks" / "chunk_00002.raw.wav"
    tmp_file.write_text("partial", encoding="utf-8")
    raw_file.write_bytes(b"raw")

    removed = mgr.cleanup_stale_artifacts(ws_active)
    assert removed == 2
    assert keep_wav.exists()
    assert chunks_json.exists()
    assert not tmp_file.exists()
    assert not raw_file.exists()

    # Path confinement check.
    outside = tmp_path / "outside"
    outside.mkdir()
    with pytest.raises(StorageError):
        mgr.cleanup_stale_artifacts(outside)

    # Orphan workspace cleanup removes only unreferenced directories.
    orphan_count = mgr.cleanup_orphaned_workspaces({ws_active})
    assert orphan_count == 1
    assert ws_active.exists()
    assert not ws_orphan.exists()


def test_recovery_service_cleans_stale_artifacts_for_failed_and_removes_orphans(
    tmp_path: Path,
) -> None:
    repo = SqliteJobRepository(tmp_path / "state.db")
    ws_mgr = JobWorkspaceManager(tmp_path / "jobs")
    queue_svc = QueueService(repo)
    enqueue_uc = EnqueueJobUseCase(repo, ws_mgr)
    bus = EventBus()
    recovery = RecoveryService(repo, ws_mgr, event_bus=bus)

    try:
        job = enqueue_uc.execute(
            source_path=tmp_path / "failed_book.txt",
            text="Paragraph one.\n\nParagraph two.",
            engine_snapshot=EngineSnapshot(engine_id="piper", display_name="Piper"),
            export_config=ExportConfig(output_dir=tmp_path / "final"),
        )
        done_wav = ws_mgr.chunk_audio_path(job.workspace_dir, 0)
        done_wav.write_bytes(b"RIFF_DONE")
        repo.update_chunk_status(job.id, 0, ChunkStatus.DONE, audio_path=done_wav, duration_sec=1.0)
        queue_svc.transition_job(job.id, JobStatus.RUNNING)
        queue_svc.transition_job(job.id, JobStatus.FAILED, error_message="boom")

        (job.workspace_dir / "audio_chunks" / "chunk_00001.raw.wav").write_bytes(b"raw")
        (job.workspace_dir / "chunks.json.tmp").write_text("tmp", encoding="utf-8")

        orphan_ws = ws_mgr.create_workspace()
        (orphan_ws / "stale.txt").write_text("orphan", encoding="utf-8")

        report = recovery.reconcile()
        assert report.removed_tmp_files == 2
        assert report.removed_orphaned_workspaces == 1
        assert done_wav.is_file()
        assert not (job.workspace_dir / "audio_chunks" / "chunk_00001.raw.wav").exists()
        assert not orphan_ws.exists()
    finally:
        repo.close()


def test_recovery_service_falls_back_to_cleanup_tmp_files_for_legacy_mock(
    tmp_path: Path,
) -> None:
    ws_dir = tmp_path / "jobs" / "01TEST"
    ws_dir.mkdir(parents=True)
    fake_job = MagicMock()
    fake_job.id = "01TEST"
    fake_job.status = JobStatus.PAUSED
    fake_job.workspace_dir = ws_dir
    fake_job.completed_chunks = 0

    fake_repo = MagicMock()
    fake_repo.list_jobs.return_value = [fake_job]
    fake_repo.get_chunks.return_value = []

    class _LegacyWorkspaceManager:
        def __init__(self) -> None:
            self.called_tmp = False

        def create_workspace(self, job_id: str | None = None) -> Path:
            return ws_dir

        def save_chunks(self, workspace_dir: Path, chunks) -> Path:
            return ws_dir / "chunks.json"

        def delete_workspace(self, workspace_dir: Path) -> bool:
            return True

        def cleanup_tmp_files(self, workspace_dir: Path) -> int:
            self.called_tmp = True
            return 3

    legacy_ws = _LegacyWorkspaceManager()
    report = RecoveryService(fake_repo, legacy_ws).reconcile()
    assert legacy_ws.called_tmp is True
    assert report.removed_tmp_files == 3
    assert report.removed_orphaned_workspaces == 0


def test_logging_in_recovery_ffmpeg_and_downloader_uses_read_aloud_and_redacts_home(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.INFO, logger="read_aloud")
    fake_home = tmp_path / "home" / "alice"
    fake_home.mkdir(parents=True)
    formatter = RedactingJsonlFormatter(home_dir=str(fake_home))

    # 1. RecoveryService logging.
    repo = SqliteJobRepository(tmp_path / "state.db")
    ws_mgr = JobWorkspaceManager(tmp_path / "jobs")
    try:
        RecoveryService(repo, ws_mgr).reconcile()
    finally:
        repo.close()

    # 2. FfmpegAudioProcessor logging (error path with fake_home in path).
    proc = FfmpegAudioProcessor(ffmpeg_bin="nonexistent_ffmpeg_binary_xyz")
    in_wav = tmp_path / "in.wav"
    in_wav.write_bytes(b"RIFF")
    with pytest.raises(FatalError):
        proc.post_process_chunk(in_wav, fake_home / "out.wav")

    # 3. TrustedModelDownloader logging (invalid plan error path).
    downloader = TrustedModelDownloader(tmp_path / "models")
    errors: list[str] = []
    downloader.start_download(
        "unknown-engine",
        {},
        on_progress=lambda pct, msg: None,
        on_finished=lambda p: None,
        on_failed=errors.append,
    )
    assert errors

    records = [r for r in caplog.records if r.name == "read_aloud"]
    assert any("reconcile" in r.getMessage().lower() for r in records)
    assert any("post_process_chunk" in r.getMessage() or "ffmpeg" in r.getMessage().lower() for r in records)
    assert any("download" in r.getMessage().lower() for r in records)

    for record in records:
        formatted = formatter.format(record)
        payload = json.loads(formatted)
        assert str(fake_home) not in json.dumps(payload)
