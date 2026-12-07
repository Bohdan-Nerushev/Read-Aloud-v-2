"""End-to-end integration tests for Read-Aloud v2 pipelines, controls, crash recovery, and fallbacks."""

from __future__ import annotations

import asyncio
import json
import math
import os
import signal
import struct
import subprocess
import sys
import textwrap
import time
import wave
from pathlib import Path
from typing import Any

import pytest

from read_aloud.application.event_bus import EventBus
from read_aloud.application.orchestrator import JobOrchestrator
from read_aloud.application.queue_service import QueueService
from read_aloud.application.recovery_service import RecoveryService
from read_aloud.application.use_cases.control_job import ControlJobUseCase
from read_aloud.application.use_cases.enqueue_job import EnqueueJobUseCase
from read_aloud.application.use_cases.import_txt import ImportTxtUseCase
from read_aloud.application.use_cases.reorder_queue import ReorderQueueUseCase
from read_aloud.domain.configs import ExportConfig, ExportFormat
from read_aloud.domain.models import ChunkStatus, EngineSnapshot, JobStatus
from read_aloud.infrastructure.audio.ffmpeg_processor import FfmpegAudioProcessor
from read_aloud.infrastructure.monitoring.resource_monitor import ResourceMonitor
from read_aloud.infrastructure.persistence.sqlite_repo import SqliteJobRepository
from read_aloud.infrastructure.persistence.workspace_manager import JobWorkspaceManager
from read_aloud.infrastructure.tts.chatterbox import ChatterboxPlugin
from read_aloud.infrastructure.tts.edge import EdgePlugin
from read_aloud.infrastructure.tts.gpu_lock import SingleGpuSlotLock
from read_aloud.infrastructure.tts.piper import PiperPlugin
from read_aloud.infrastructure.tts.registry import EngineRegistry
from read_aloud.infrastructure.validation.txt_validator import validate_and_read_txt

pytestmark = pytest.mark.e2e


def _generate_sine_wav_bytes(duration_sec: float = 0.25, sample_rate: int = 24000) -> bytes:
    """Return a valid non-silent 16-bit mono PCM WAV payload."""
    import io

    n_samples = int(duration_sec * sample_rate)
    samples = [
        int(12000 * math.sin(2.0 * math.pi * 440.0 * i / sample_rate))
        for i in range(n_samples)
    ]
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack(f"<{n_samples}h", *samples))
    return buf.getvalue()


def _write_tone_subprocess_worker(
    script_path: Path,
    *,
    oom_when_cuda: bool = False,
    log_file: Path | None = None,
) -> Path:
    """Create a deterministic JSON-lines subprocess worker writing real non-silent WAVs."""
    log_str = str(log_file) if log_file is not None else ""
    script_path.write_text(
        textwrap.dedent(
            f"""
            import json, math, struct, sys, wave
            from pathlib import Path

            DEVICE = "cpu"
            LOG_FILE = {log_str!r}

            def write_tone_wav(path_str: str) -> None:
                p = Path(path_str)
                p.parent.mkdir(parents=True, exist_ok=True)
                sr = 24000
                n = int(0.2 * sr)
                frames = struct.pack(
                    f"<{{n}}h",
                    *(int(12000 * math.sin(2.0 * math.pi * 440.0 * i / sr)) for i in range(n)),
                )
                with wave.open(str(p), "wb") as wf:
                    wf.setnchannels(1)
                    wf.setsampwidth(2)
                    wf.setframerate(sr)
                    wf.writeframes(frames)

            for raw in sys.stdin:
                req = json.loads(raw)
                cmd = req.get("cmd")
                if cmd == "SHUTDOWN":
                    sys.stdout.write(json.dumps({{"status": "ok"}}) + "\\n")
                    sys.stdout.flush()
                    break
                if cmd == "INIT":
                    DEVICE = str(req.get("device", req.get("config", {{}}).get("device", "cpu"))).lower()
                    sys.stdout.write(json.dumps({{"status": "ok"}}) + "\\n")
                    sys.stdout.flush()
                elif cmd == "SYNTHESIZE":
                    if {oom_when_cuda!r} and DEVICE.startswith("cuda"):
                        sys.stdout.write(
                            json.dumps({{"status": "oom", "error": "CUDA out of memory"}}) + "\\n"
                        )
                        sys.stdout.flush()
                        sys.exit(2)
                    if LOG_FILE:
                        with open(LOG_FILE, "a", encoding="utf-8") as lf:
                            lf.write(f"{{Path(req['output_path']).name}}\\n")
                    write_tone_wav(req["output_path"])
                    sys.stdout.write(
                        json.dumps({{"status": "ok", "output_path": req["output_path"]}}) + "\\n"
                    )
                    sys.stdout.flush()
            """
        ),
        encoding="utf-8",
    )
    return script_path


def _ffprobe_info(media_path: Path) -> dict[str, Any]:
    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration,format_name:stream=codec_name,channels,sample_rate",
            "-of",
            "json",
            str(media_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


def _make_stack(
    tmp_path: Path,
    *,
    gpu_lock: SingleGpuSlotLock | None = None,
) -> tuple[
    SqliteJobRepository,
    JobWorkspaceManager,
    EventBus,
    QueueService,
    RecoveryService,
    JobOrchestrator,
    ImportTxtUseCase,
    EnqueueJobUseCase,
    ControlJobUseCase,
    ReorderQueueUseCase,
]:
    lock = gpu_lock or SingleGpuSlotLock()
    bus = EventBus()
    ws_mgr = JobWorkspaceManager(tmp_path / "jobs")
    repo = SqliteJobRepository(tmp_path / "state.db")
    audio = FfmpegAudioProcessor()
    monitor = ResourceMonitor()
    registry = EngineRegistry()
    registry.register(PiperPlugin(python_executable=Path(sys.executable), gpu_lock=lock))
    registry.register(ChatterboxPlugin(python_executable=Path(sys.executable), gpu_lock=lock))
    registry.register(EdgePlugin())

    queue_svc = QueueService(repo, event_bus=bus)
    recovery_svc = RecoveryService(repo, ws_mgr, event_bus=bus)
    orchestrator = JobOrchestrator(
        repo=repo,
        audio_processor=audio,
        monitor=monitor,
        registry=registry,
        event_bus=bus,
        workspace_cleaner=ws_mgr.delete_workspace,
    )
    return (
        repo,
        ws_mgr,
        bus,
        queue_svc,
        recovery_svc,
        orchestrator,
        ImportTxtUseCase(validate_and_read_txt),
        EnqueueJobUseCase(repo, ws_mgr, event_bus=bus),
        ControlJobUseCase(queue_svc, repo, ws_mgr, event_bus=bus),
        ReorderQueueUseCase(queue_svc),
    )


def test_e2e_utf8_and_cp1251_export_mp3_wav_and_collision_suffix(tmp_path: Path) -> None:
    worker = _write_tone_subprocess_worker(tmp_path / "piper_worker.py")
    (
        repo,
        _ws_mgr,
        _bus,
        _queue_svc,
        _recovery_svc,
        orchestrator,
        import_uc,
        enqueue_uc,
        _control_uc,
        _reorder_uc,
    ) = _make_stack(tmp_path)

    try:
        utf8_txt = tmp_path / "novel_utf8.txt"
        utf8_txt.write_text(
            "Перше українське речення для перевірки повного конвеєра. "
            "Друге речення додає достатньо тексту для розділення.\n\n"
            "Новий абзац перевіряє паузу між абзацами у фінальному аудіофайлі.",
            encoding="utf-8",
        )
        cp1251_txt = tmp_path / "story_cp1251.txt"
        cp1251_txt.write_bytes(
            (
                "Первое предложение в кодировке Windows-1251 для проверки импорта. "
                "Второе предложение подтверждает корректное декодирование кириллицы."
            ).encode("cp1251")
        )

        final_dir = tmp_path / "final"
        piper_snap = EngineSnapshot(
            engine_id="piper",
            display_name="Piper TTS",
            config={
                "model_path": str(tmp_path / "voice.onnx"),
                "workers": 2,
                "worker_command": [sys.executable, str(worker)],
            },
        )

        # Job 1: UTF-8 -> default MP3
        imp1 = import_uc.execute(utf8_txt)
        assert imp1.encoding == "utf-8"
        job1 = enqueue_uc.execute(
            source_path=imp1.source_path,
            chunks=imp1.chunks,
            engine_snapshot=piper_snap,
            export_config=ExportConfig(
                format=ExportFormat.MP3,
                output_dir=final_dir,
                output_name="audiobook",
            ),
        )

        # Job 2: Duplicate output_name -> collision-safe _1.mp3
        job2 = enqueue_uc.execute(
            source_path=imp1.source_path,
            chunks=imp1.chunks,
            engine_snapshot=piper_snap,
            export_config=ExportConfig(
                format=ExportFormat.MP3,
                output_dir=final_dir,
                output_name="audiobook",
            ),
        )

        # Job 3: CP1251 -> WAV
        imp3 = import_uc.execute(cp1251_txt)
        assert imp3.encoding == "cp1251"
        job3 = enqueue_uc.execute(
            source_path=imp3.source_path,
            chunks=imp3.chunks,
            engine_snapshot=piper_snap,
            export_config=ExportConfig(
                format=ExportFormat.WAV,
                output_dir=final_dir,
                output_name="cp1251_book",
            ),
        )

        results = orchestrator.run_queue()
        assert results == [
            (job1.id, JobStatus.COMPLETED),
            (job2.id, JobStatus.COMPLETED),
            (job3.id, JobStatus.COMPLETED),
        ]

        out1 = repo.get_job(job1.id).output_path
        out2 = repo.get_job(job2.id).output_path
        out3 = repo.get_job(job3.id).output_path
        assert out1 == final_dir / "audiobook.mp3"
        assert out2 == final_dir / "audiobook_1.mp3"
        assert out3 == final_dir / "cp1251_book.wav"

        for mp3_path in (out1, out2):
            probe = _ffprobe_info(mp3_path)
            assert float(probe["format"]["duration"]) > 0.0
            assert probe["streams"][0]["codec_name"] == "mp3"

        wav_probe = _ffprobe_info(out3)
        assert float(wav_probe["format"]["duration"]) > 0.0
        assert wav_probe["streams"][0]["codec_name"] == "pcm_s16le"
    finally:
        orchestrator.shutdown()
        repo.close()


def test_e2e_pause_resume_reorder_and_confirmed_cancel_deletes_workspace(tmp_path: Path) -> None:
    worker = _write_tone_subprocess_worker(tmp_path / "piper_worker.py")
    (
        repo,
        _ws_mgr,
        _bus,
        queue_svc,
        _recovery_svc,
        orchestrator,
        import_uc,
        enqueue_uc,
        control_uc,
        reorder_uc,
    ) = _make_stack(tmp_path)

    try:
        txt = tmp_path / "chapters.txt"
        txt.write_text(
            "Chapter one sentence for queue control verification. "
            "Second sentence extends the chapter cleanly.",
            encoding="utf-8",
        )
        imported = import_uc.execute(txt)
        snap = EngineSnapshot(
            engine_id="piper",
            display_name="Piper TTS",
            config={
                "model_path": str(tmp_path / "voice.onnx"),
                "workers": 2,
                "worker_command": [sys.executable, str(worker)],
            },
        )
        final_dir = tmp_path / "final"

        j1 = enqueue_uc.execute(
            source_path=imported.source_path,
            chunks=imported.chunks,
            engine_snapshot=snap,
            export_config=ExportConfig(output_dir=final_dir, output_name="first"),
        )
        j2 = enqueue_uc.execute(
            source_path=imported.source_path,
            chunks=imported.chunks,
            engine_snapshot=snap,
            export_config=ExportConfig(output_dir=final_dir, output_name="second"),
        )
        j3 = enqueue_uc.execute(
            source_path=imported.source_path,
            chunks=imported.chunks,
            engine_snapshot=snap,
            export_config=ExportConfig(output_dir=final_dir, output_name="third"),
        )

        # Reorder: move j2 ahead of j1
        reordered = reorder_uc.move_job(j2.id, 0)
        assert [j.id for j in reordered] == [j2.id, j1.id, j3.id]
        assert queue_svc.get_next_runnable_job().id == j2.id

        # Pause j2, then resume j2
        orchestrator.pause_job(j2.id)
        assert repo.get_job(j2.id).status == JobStatus.PAUSED
        orchestrator.resume_job(j2.id)
        assert repo.get_job(j2.id).status == JobStatus.QUEUED

        # Cancel j3 requires explicit confirmation and deletes its workspace directory
        j3_ws = j3.workspace_dir
        assert j3_ws.is_dir()
        with pytest.raises(Exception):
            control_uc.cancel_job(j3.id, confirmed=False)
        assert j3_ws.is_dir()

        cancelled = control_uc.cancel_job(j3.id, confirmed=True)
        assert cancelled.status == JobStatus.CANCELLED
        assert not j3_ws.exists()

        # Run remaining queue -> j2 runs before j1, j3 is skipped
        results = orchestrator.run_queue()
        assert results == [
            (j2.id, JobStatus.COMPLETED),
            (j1.id, JobStatus.COMPLETED),
        ]
    finally:
        orchestrator.shutdown()
        repo.close()


def test_e2e_sigkill_crash_recovery_reuses_completed_chunks_only(tmp_path: Path) -> None:
    """Spawn a real child process running a multi-chunk job, SIGKILL it mid-job, reconcile, and resume."""
    db_path = tmp_path / "state.db"
    jobs_dir = tmp_path / "jobs"
    final_dir = tmp_path / "final"
    synth_log = tmp_path / "synth_log.txt"
    ready_flag = tmp_path / "ready_to_kill.flag"
    worker = _write_tone_subprocess_worker(tmp_path / "piper_worker.py", log_file=synth_log)

    # Create a text with at least 4 distinct chunks (each ~220 chars).
    long_text = "\n\n".join(
        f"Paragraph {i}: This is a realistic audiobook sentence designed to ensure deterministic chunking "
        f"produces multiple independent segments for crash recovery testing number {i}. "
        f"Additional narration text guarantees each paragraph becomes its own chunk."
        for i in range(1, 5)
    )
    txt_file = tmp_path / "crash_book.txt"
    txt_file.write_text(long_text, encoding="utf-8")

    # Child script that enqueues the job, synthesizes first 2 chunks via real JobOrchestrator/Piper,
    # leaves a *.tmp file + RUNNING chunk, signals ready, and stalls waiting to be SIGKILLed.
    child_script = tmp_path / "crash_runner.py"
    child_script.write_text(
        textwrap.dedent(
            f"""
            import sys, time
            from pathlib import Path
            from read_aloud.application.orchestrator import JobOrchestrator
            from read_aloud.application.use_cases.enqueue_job import EnqueueJobUseCase
            from read_aloud.application.use_cases.import_txt import ImportTxtUseCase
            from read_aloud.domain.configs import ExportConfig, ExportFormat
            from read_aloud.domain.models import ChunkStatus, EngineSnapshot, JobStatus
            from read_aloud.infrastructure.audio.ffmpeg_processor import FfmpegAudioProcessor
            from read_aloud.infrastructure.monitoring.resource_monitor import ResourceMonitor
            from read_aloud.infrastructure.persistence.sqlite_repo import SqliteJobRepository
            from read_aloud.infrastructure.persistence.workspace_manager import JobWorkspaceManager
            from read_aloud.infrastructure.tts.piper import PiperPlugin
            from read_aloud.infrastructure.tts.registry import EngineRegistry
            from read_aloud.infrastructure.validation.txt_validator import validate_and_read_txt

            repo = SqliteJobRepository(Path({str(db_path)!r}))
            ws_mgr = JobWorkspaceManager(Path({str(jobs_dir)!r}))
            audio = FfmpegAudioProcessor()
            import_uc = ImportTxtUseCase(validate_and_read_txt)
            enqueue_uc = EnqueueJobUseCase(repo, ws_mgr)

            imported = import_uc.execute(Path({str(txt_file)!r}))
            snap = EngineSnapshot(
                engine_id="piper",
                display_name="Piper TTS",
                config={{
                    "model_path": {str(tmp_path / "voice.onnx")!r},
                    "workers": 2,
                    "worker_command": [sys.executable, {str(worker)!r}],
                }},
            )
            job = enqueue_uc.execute(
                source_path=imported.source_path,
                chunks=imported.chunks,
                engine_snapshot=snap,
                export_config=ExportConfig(
                    format=ExportFormat.MP3,
                    output_dir=Path({str(final_dir)!r}),
                    output_name="recovered_book",
                ),
            )
            plugin = PiperPlugin(python_executable=Path(sys.executable))
            pipeline = plugin.create_pipeline(dict(snap.config), job.workspace_dir)
            pipeline.start()
            repo.update_job_status(job.id, JobStatus.RUNNING)

            chunks = repo.get_chunks(job.id)
            audio_dir = job.workspace_dir / "audio_chunks"
            for idx in range(2):
                ch = chunks[idx]
                repo.update_chunk_status(job.id, ch.index, ChunkStatus.RUNNING)
                raw_path = audio_dir / f"chunk_{{ch.index:05d}}.raw.wav"
                final_wav = audio_dir / f"chunk_{{ch.index:05d}}.wav"
                pipeline.synthesize_chunk(ch, raw_path)
                dur = audio.post_process_chunk(raw_path, final_wav, paragraph_end=ch.paragraph_end)
                raw_path.unlink(missing_ok=True)
                repo.update_chunk_status(job.id, ch.index, ChunkStatus.DONE, audio_path=final_wav, duration_sec=dur)
                repo.update_job_progress(job.id, idx + 1)

            # Simulate crash right in the middle of chunk 2 with a leftover .tmp file
            repo.update_chunk_status(job.id, chunks[2].index, ChunkStatus.RUNNING)
            (audio_dir / "chunk_00002.wav.tmp").write_bytes(b"partial-corrupt-bytes")
            Path({str(ready_flag)!r}).write_text(job.id, encoding="utf-8")

            while True:
                time.sleep(0.2)
            """
        ),
        encoding="utf-8",
    )

    child = subprocess.Popen(
        [sys.executable, str(child_script)],
        start_new_session=True,
    )
    try:
        deadline = time.monotonic() + 15.0
        while not ready_flag.exists():
            assert child.poll() is None, f"Child exited prematurely with code {child.returncode}"
            assert time.monotonic() < deadline, "Timed out waiting for child process to reach mid-job state"
            time.sleep(0.05)

        job_id = ready_flag.read_text(encoding="utf-8").strip()
        # Hard-kill the entire child process group with SIGKILL
        os.killpg(os.getpgid(child.pid), signal.SIGKILL)
        child.wait(timeout=5.0)
    finally:
        if child.poll() is None:
            try:
                os.killpg(os.getpgid(child.pid), signal.SIGKILL)
            except ProcessLookupError:
                pass
            child.wait(timeout=5.0)

    # Now start a fresh instance and run RecoveryService.reconcile()
    (
        repo,
        _ws_mgr,
        _bus,
        _queue_svc,
        recovery_svc,
        orchestrator,
        _import_uc,
        _enqueue_uc,
        _control_uc,
        _reorder_uc,
    ) = _make_stack(tmp_path)

    try:
        report = recovery_svc.reconcile()
        assert job_id in report.recovered_job_ids
        assert report.removed_tmp_files >= 1
        assert report.reset_chunks >= 1

        recovered_job = repo.get_job(job_id)
        assert recovered_job is not None
        assert recovered_job.status == JobStatus.PAUSED
        assert recovered_job.completed_chunks == 2
        assert not (recovered_job.workspace_dir / "audio_chunks" / "chunk_00002.wav.tmp").exists()

        # Clear synth log to prove resume synthesizes ONLY remaining chunks (index >= 2)
        synth_log.write_text("", encoding="utf-8")
        orchestrator.resume_job(job_id)
        status = orchestrator.run_job(job_id)
        assert status == JobStatus.COMPLETED

        synthesized_after_resume = [
            line.strip() for line in synth_log.read_text(encoding="utf-8").splitlines() if line.strip()
        ]
        total_chunks = recovered_job.total_chunks
        assert synthesized_after_resume == [f"chunk_{i:05d}.raw.wav" for i in range(2, total_chunks)]

        final_mp3 = repo.get_job(job_id).output_path
        assert final_mp3 is not None and final_mp3.is_file()
        probe = _ffprobe_info(final_mp3)
        assert float(probe["format"]["duration"]) > 0.0
    finally:
        orchestrator.shutdown()
        repo.close()


def test_e2e_edge_429_recovery_and_403_fail_fast_with_upgrade_hint(tmp_path: Path) -> None:
    from read_aloud.infrastructure.tts.edge.pipeline import EdgePipeline

    wav_bytes = _generate_sine_wav_bytes(duration_sec=0.2)
    factory_holder: dict[str, Any] = {"factory": None}

    class _InjectableEdgePlugin(EdgePlugin):
        def create_pipeline(self, config: dict[str, Any], workspace: Path) -> EdgePipeline:
            return EdgePipeline(
                config=config,
                workspace=workspace,
                communicate_factory=factory_holder["factory"],
            )

    (
        repo,
        _ws_mgr,
        _bus,
        _queue_svc,
        _recovery_svc,
        orchestrator,
        import_uc,
        enqueue_uc,
        _control_uc,
        _reorder_uc,
    ) = _make_stack(tmp_path)
    orchestrator._registry.register(_InjectableEdgePlugin())

    try:
        txt = tmp_path / "edge_test.txt"
        txt.write_text("Edge TTS synthesis test sentence with clear wording.", encoding="utf-8")
        imported = import_uc.execute(txt)
        final_dir = tmp_path / "final"

        # Case 1: 429 transient error twice -> backoff -> succeeds on 3rd attempt
        attempts_429 = {"count": 0}

        class _Flaky429Communicate:
            def __init__(self, **kwargs: Any) -> None:
                self.kwargs = kwargs

            async def stream(self):  # type: ignore[no-untyped-def]
                attempts_429["count"] += 1
                if attempts_429["count"] <= 2:
                    raise RuntimeError("HTTP 429 Too Many Requests")
                await asyncio.sleep(0.005)
                yield {"type": "audio", "data": wav_bytes}

        factory_holder["factory"] = _Flaky429Communicate
        job_429 = enqueue_uc.execute(
            source_path=imported.source_path,
            chunks=imported.chunks,
            engine_snapshot=EngineSnapshot(
                engine_id="edge",
                display_name="Microsoft Edge TTS",
                config={
                    "voice": "en-US-EmmaMultilingualNeural",
                    "concurrency": 3,
                    "jitter_min": 0.0,
                    "jitter_max": 0.0,
                    "base_backoff_sec": 0.01,
                    "max_retries": 3,
                },
            ),
            export_config=ExportConfig(
                format=ExportFormat.MP3,
                output_dir=final_dir,
                output_name="edge_429_ok",
            ),
        )
        assert orchestrator.run_job(job_429.id) == JobStatus.COMPLETED
        assert attempts_429["count"] == 3
        assert float(_ffprobe_info(repo.get_job(job_429.id).output_path)["format"]["duration"]) > 0.0

        # Case 2: 403 fatal error -> fails fast (1 attempt) with edge-tts upgrade hint
        attempts_403 = {"count": 0}

        class _Fatal403Communicate:
            def __init__(self, **kwargs: Any) -> None:
                self.kwargs = kwargs

            async def stream(self):  # type: ignore[no-untyped-def]
                attempts_403["count"] += 1
                raise RuntimeError("Invalid response status: 403 Forbidden")
                yield  # pragma: no cover

        orchestrator.unload_active_engine()
        factory_holder["factory"] = _Fatal403Communicate
        job_403 = enqueue_uc.execute(
            source_path=imported.source_path,
            chunks=imported.chunks,
            engine_snapshot=EngineSnapshot(
                engine_id="edge",
                display_name="Microsoft Edge TTS",
                config={
                    "voice": "en-US-EmmaMultilingualNeural",
                    "concurrency": 3,
                    "jitter_min": 0.0,
                    "jitter_max": 0.0,
                    "max_retries": 3,
                },
            ),
            export_config=ExportConfig(
                format=ExportFormat.MP3,
                output_dir=final_dir,
                output_name="edge_403_fail",
            ),
        )
        assert orchestrator.run_job(job_403.id) == JobStatus.FAILED
        assert attempts_403["count"] == 1
        failed_job = repo.get_job(job_403.id)
        assert failed_job is not None and failed_job.error_message is not None
        assert "403" in failed_job.error_message
        assert "edge-tts" in failed_job.error_message.lower()
    finally:
        orchestrator.shutdown()
        repo.close()


def test_e2e_chatterbox_cuda_oom_clean_kill_and_one_click_cpu_fallback(tmp_path: Path) -> None:
    worker = _write_tone_subprocess_worker(tmp_path / "chatterbox_worker.py", oom_when_cuda=True)
    (
        repo,
        _ws_mgr,
        bus,
        _queue_svc,
        _recovery_svc,
        orchestrator,
        import_uc,
        enqueue_uc,
        _control_uc,
        _reorder_uc,
    ) = _make_stack(tmp_path)

    oom_events: list[dict[str, Any]] = []
    bus.subscribe("oom_detected", lambda _t, payload: oom_events.append(payload))

    try:
        txt = tmp_path / "chatterbox_book.txt"
        txt.write_text(
            "Chatterbox GPU synthesis sentence that triggers OOM fallback to CPU.",
            encoding="utf-8",
        )
        imported = import_uc.execute(txt)
        final_dir = tmp_path / "final"

        job = enqueue_uc.execute(
            source_path=imported.source_path,
            chunks=imported.chunks,
            engine_snapshot=EngineSnapshot(
                engine_id="chatterbox",
                display_name="Chatterbox Multilingual TTS",
                config={
                    "language_id": "en",
                    "device": "cuda",
                    "worker_command": [sys.executable, str(worker)],
                },
            ),
            export_config=ExportConfig(
                format=ExportFormat.MP3,
                output_dir=final_dir,
                output_name="chatterbox_fallback",
            ),
        )

        # CUDA attempt hits OOM -> worker terminated cleanly -> job PAUSED + oom_detected emitted
        status = orchestrator.run_job(job.id)
        assert status == JobStatus.PAUSED
        assert orchestrator.active_engine_id is None
        metrics = orchestrator.get_metrics()
        assert metrics.status == "not_active"
        assert metrics.ram_rss_mb == 0.0
        assert metrics.vram_used_mb == 0.0
        assert len(oom_events) == 1
        assert oom_events[0]["job_id"] == job.id

        # 1-click fallback to CPU via orchestrator.retry_on_cpu -> completes cleanly
        rebound = orchestrator.retry_on_cpu(job.id)
        assert rebound.status == JobStatus.QUEUED
        assert rebound.engine_snapshot.config["device"] == "cpu"

        final_status = orchestrator.run_job(job.id)
        assert final_status == JobStatus.COMPLETED
        out_path = repo.get_job(job.id).output_path
        assert out_path is not None and out_path.is_file()
        assert float(_ffprobe_info(out_path)["format"]["duration"]) > 0.0
    finally:
        orchestrator.shutdown()
        repo.close()


def test_e2e_main_bootstrap_container_and_duplicate_instance_exit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from read_aloud.infrastructure.xdg import SingleInstanceLock, XdgPaths
    from read_aloud.main import build_container, main

    xdg_env = {
        "XDG_CONFIG_HOME": str(tmp_path / "config"),
        "XDG_STATE_HOME": str(tmp_path / "state"),
        "XDG_DATA_HOME": str(tmp_path / "data"),
        "XDG_CACHE_HOME": str(tmp_path / "cache"),
        "XDG_RUNTIME_DIR": str(tmp_path / "runtime"),
    }
    paths = XdgPaths.resolve(env=xdg_env)
    container = build_container(paths=paths, register_shutdown_hooks=False)
    try:
        assert set(container.engine_registry.list_engine_ids()) >= {"piper", "chatterbox", "edge"}
        assert paths.state_db.is_file()
        assert paths.log_file.is_file()
    finally:
        container.close()

    # Holding the runtime lock causes main() to exit cleanly with code 1
    for key, val in xdg_env.items():
        monkeypatch.setenv(key, val)
    with SingleInstanceLock(paths.runtime_lock_file):
        assert main([]) == 1
