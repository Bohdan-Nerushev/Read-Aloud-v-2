"""Unit tests for EventBus, QueueService, RecoveryService, and application use cases."""

from __future__ import annotations

from pathlib import Path

import pytest

from read_aloud.application.event_bus import EventBus
from read_aloud.application.queue_service import QueueService
from read_aloud.application.recovery_service import RecoveryService
from read_aloud.application.use_cases.control_job import ControlJobUseCase
from read_aloud.application.use_cases.enqueue_job import EnqueueJobUseCase
from read_aloud.application.use_cases.import_txt import ImportTxtUseCase
from read_aloud.application.use_cases.reorder_queue import ReorderQueueUseCase
from read_aloud.domain.configs import ExportConfig, ExportFormat
from read_aloud.domain.errors import ValidationError
from read_aloud.domain.models import ChunkStatus, EngineSnapshot, JobStatus
from read_aloud.infrastructure.persistence.sqlite_repo import SqliteJobRepository
from read_aloud.infrastructure.persistence.workspace_manager import JobWorkspaceManager
from read_aloud.infrastructure.validation.txt_validator import validate_and_read_txt


def test_event_bus_subscribe_wildcard_and_unsubscribe() -> None:
    bus = EventBus()
    received: list[tuple[str, dict[str, object]]] = []
    all_events: list[str] = []

    def on_topic(topic: str, payload: dict[str, object]) -> None:
        received.append((topic, payload))

    def on_any(topic: str, _payload: dict[str, object]) -> None:
        all_events.append(topic)

    bus.subscribe("job.enqueued", on_topic)
    bus.subscribe_all(on_any)

    bus.publish("job.enqueued", {"job_id": "1"})
    bus.publish("queue.reordered", {"ordered_job_ids": ["1"]})

    assert received == [("job.enqueued", {"job_id": "1"})]
    assert all_events == ["job.enqueued", "queue.reordered"]

    bus.unsubscribe(on_topic, "job.enqueued")
    bus.unsubscribe(on_any)
    bus.publish("job.enqueued", {"job_id": "2"})
    assert len(received) == 1
    assert len(all_events) == 2


def test_import_enqueue_snapshot_immutability_and_reorder(tmp_path: Path) -> None:
    txt_file = tmp_path / "book.txt"
    txt_file.write_text(
        "Перше речення книги для тестування. Друге речення продовжує думку.\n\n"
        "Новий абзац із додатковим текстом для перевірки чанкінгу.",
        encoding="utf-8",
    )

    bus = EventBus()
    repo = SqliteJobRepository(tmp_path / "state.db")
    ws_mgr = JobWorkspaceManager(tmp_path / "jobs")
    queue_svc = QueueService(repo, event_bus=bus)
    import_uc = ImportTxtUseCase(validate_and_read_txt)
    enqueue_uc = EnqueueJobUseCase(repo, ws_mgr, event_bus=bus)
    reorder_uc = ReorderQueueUseCase(queue_svc)

    try:
        imported = import_uc.execute(txt_file)
        assert imported.source_name == "book.txt"
        assert len(imported.chunks) >= 2

        mutable_cfg = {"voice": "uk_UA-lada-x_low", "workers": 2}
        snap = EngineSnapshot(engine_id="piper", display_name="Piper", config=mutable_cfg)
        export_cfg = ExportConfig(format=ExportFormat.MP3, output_dir=tmp_path / "final")

        job1 = enqueue_uc.execute(
            source_path=imported.source_path,
            chunks=imported.chunks,
            engine_snapshot=snap,
            export_config=export_cfg,
        )
        # Mutate config dict after enqueueing job1: job1 snapshot must stay frozen.
        mutable_cfg["voice"] = "en_US-lessac-medium"
        job2 = enqueue_uc.execute(
            source_path=imported.source_path,
            chunks=imported.chunks,
            engine_snapshot=EngineSnapshot(
                engine_id="edge", display_name="Edge TTS", config={"voice": "uk-UA-PolinaNeural"}
            ),
            export_config=export_cfg,
        )

        assert job1.id != job2.id
        assert job1.workspace_dir != job2.workspace_dir
        assert (job1.workspace_dir / "chunks.json").is_file()
        assert repo.get_job(job1.id).engine_snapshot.config["voice"] == "uk_UA-lada-x_low"

        # Reorder job2 ahead of job1.
        reordered = reorder_uc.move_job(job2.id, 0)
        assert [j.id for j in reordered] == [job2.id, job1.id]
        assert queue_svc.get_next_runnable_job().id == job2.id
    finally:
        repo.close()


def test_control_job_pause_resume_retry_cancel_and_global_pause(tmp_path: Path) -> None:
    repo = SqliteJobRepository(tmp_path / "state.db")
    ws_mgr = JobWorkspaceManager(tmp_path / "jobs")
    queue_svc = QueueService(repo)
    enqueue_uc = EnqueueJobUseCase(repo, ws_mgr)
    control_uc = ControlJobUseCase(queue_svc, repo, ws_mgr)

    try:
        job = enqueue_uc.execute(
            source_path=tmp_path / "story.txt",
            text="A short story sentence for lifecycle testing.",
            engine_snapshot=EngineSnapshot(engine_id="piper", display_name="Piper"),
            export_config=ExportConfig(output_dir=tmp_path / "final"),
        )

        # Running -> Pause -> Resume -> Queued.
        queue_svc.transition_job(job.id, JobStatus.RUNNING)
        paused = control_uc.pause_job(job.id)
        assert paused.status == JobStatus.PAUSED

        resumed = control_uc.resume_job(job.id)
        assert resumed.status == JobStatus.QUEUED

        # Global pause prevents next runnable job and pauses active RUNNING job.
        queue_svc.transition_job(job.id, JobStatus.RUNNING)
        control_uc.pause_all()
        assert queue_svc.is_globally_paused() is True
        assert repo.get_job(job.id).status == JobStatus.PAUSED
        assert queue_svc.get_next_runnable_job() is None

        control_uc.resume_all()
        assert queue_svc.is_globally_paused() is False
        assert repo.get_job(job.id).status == JobStatus.QUEUED
        assert queue_svc.get_next_runnable_job().id == job.id

        # Retry resets FAILED chunks to PENDING.
        repo.update_chunk_status(job.id, 0, ChunkStatus.FAILED, error="timeout")
        queue_svc.transition_job(job.id, JobStatus.FAILED, error_message="timeout")
        retried = control_uc.retry_job(job.id)
        assert retried.status == JobStatus.QUEUED
        assert repo.get_chunks(job.id)[0].status == ChunkStatus.PENDING

        # Cancel requires explicit confirmation.
        with pytest.raises(ValidationError):
            control_uc.cancel_job(job.id, confirmed=False)
        assert job.workspace_dir.exists()

        cancelled = control_uc.cancel_job(job.id, confirmed=True)
        assert cancelled.status == JobStatus.CANCELLED
        assert not job.workspace_dir.exists()

        # Invalid transition from terminal CANCELLED state.
        with pytest.raises(ValidationError):
            queue_svc.transition_job(job.id, JobStatus.QUEUED)
    finally:
        repo.close()


def test_recovery_service_reconciles_mid_job_crash_and_tmp_files(tmp_path: Path) -> None:
    repo = SqliteJobRepository(tmp_path / "state.db")
    ws_mgr = JobWorkspaceManager(tmp_path / "jobs")
    queue_svc = QueueService(repo)
    enqueue_uc = EnqueueJobUseCase(repo, ws_mgr)
    recovery = RecoveryService(repo, ws_mgr)

    try:
        # Build a 6-chunk job by separating 6 paragraphs.
        text = "\n\n".join(f"Paragraph {i} with enough text for a chunk." for i in range(6))
        job = enqueue_uc.execute(
            source_path=tmp_path / "novel.txt",
            text=text,
            engine_snapshot=EngineSnapshot(engine_id="piper", display_name="Piper"),
            export_config=ExportConfig(output_dir=tmp_path / "final"),
        )
        assert job.total_chunks == 6

        # Simulate crash mid-job:
        # - chunks 0, 1: valid DONE audio files on disk
        # - chunk 2: marked DONE but file missing
        # - chunk 3: marked DONE but 0-byte file
        # - chunk 4: marked RUNNING
        # - chunk 5: PENDING
        # - leftover *.tmp files in workspace
        for idx in (0, 1):
            wav = ws_mgr.chunk_audio_path(job.workspace_dir, idx)
            wav.write_bytes(b"RIFF_NON_EMPTY_WAV")
            repo.update_chunk_status(job.id, idx, ChunkStatus.DONE, audio_path=wav, duration_sec=1.0)

        missing_wav = ws_mgr.chunk_audio_path(job.workspace_dir, 2)
        repo.update_chunk_status(job.id, 2, ChunkStatus.DONE, audio_path=missing_wav, duration_sec=1.0)

        empty_wav = ws_mgr.chunk_audio_path(job.workspace_dir, 3)
        empty_wav.write_bytes(b"")
        repo.update_chunk_status(job.id, 3, ChunkStatus.DONE, audio_path=empty_wav, duration_sec=1.0)

        repo.update_chunk_status(job.id, 4, ChunkStatus.RUNNING)
        repo.update_job_progress(job.id, 4)
        queue_svc.transition_job(job.id, JobStatus.RUNNING)

        (job.workspace_dir / "audio_chunks" / "chunk_00005.wav.tmp").write_bytes(b"partial")
        (job.workspace_dir / "chunks.json.tmp").write_text("partial", encoding="utf-8")

        # Also add a POST_PROCESSING job that should transition to PAUSED.
        post_job = enqueue_uc.execute(
            source_path=tmp_path / "post.txt",
            text="Single paragraph finishing export.",
            engine_snapshot=EngineSnapshot(engine_id="edge", display_name="Edge"),
            export_config=ExportConfig(output_dir=tmp_path / "final"),
        )
        post_wav = ws_mgr.chunk_audio_path(post_job.workspace_dir, 0)
        post_wav.write_bytes(b"RIFF_VALID")
        repo.update_chunk_status(post_job.id, 0, ChunkStatus.DONE, audio_path=post_wav, duration_sec=1.0)
        repo.update_job_progress(post_job.id, 1)
        queue_svc.transition_job(post_job.id, JobStatus.RUNNING)
        queue_svc.transition_job(post_job.id, JobStatus.POST_PROCESSING)

        report = recovery.reconcile()

        assert set(report.recovered_job_ids) == {job.id, post_job.id}
        assert report.removed_tmp_files == 2
        assert report.reset_chunks == 3  # chunks 2 (missing), 3 (0-byte), 4 (RUNNING)

        recovered_job = repo.get_job(job.id)
        assert recovered_job is not None
        assert recovered_job.status == JobStatus.PAUSED
        assert recovered_job.completed_chunks == 2

        statuses = [c.status for c in repo.get_chunks(job.id)]
        assert statuses == [
            ChunkStatus.DONE,
            ChunkStatus.DONE,
            ChunkStatus.PENDING,
            ChunkStatus.PENDING,
            ChunkStatus.PENDING,
            ChunkStatus.PENDING,
        ]
        assert list(job.workspace_dir.rglob("*.tmp")) == []

        recovered_post = repo.get_job(post_job.id)
        assert recovered_post is not None
        assert recovered_post.status == JobStatus.PAUSED
        assert recovered_post.completed_chunks == 1
    finally:
        repo.close()
