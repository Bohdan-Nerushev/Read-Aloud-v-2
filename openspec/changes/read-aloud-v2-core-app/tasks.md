# Tasks

## 1. Project Scaffold, Dependencies & XDG Foundations

- [ ] 1.1 Create the Hexagonal package layout under `src/read_aloud/` (`domain/`, `application/`, `infrastructure/`, `ui/`) and test directories under `tests/` (`unit/`, `contract/`, `e2e/`, `memory/`, `ui/`), and verify `poetry run python -c "import read_aloud"` succeeds.
- [ ] 1.2 Add core runtime dependencies (`edge-tts==7.4.2`, `psutil`, `python-ulid`, `pynvml`) and dev test dependencies (`pytest`, `pytest-asyncio`, `pytest-qt`, `pytest-timeout`, `Pillow`) to `pyproject.toml` on Python 3.15.2, and verify `poetry install` and `poetry run pytest --version` pass.
- [ ] 1.3 Implement XDG path resolution (`read-aloud-v2` namespace), single-instance lock (`$XDG_RUNTIME_DIR/read-aloud-v2.lock`), and rotating redacted JSONL logger (`~/.local/state/read-aloud-v2/logs/app.jsonl`), and verify with unit tests covering duplicate-instance rejection and book-text/PII redaction.

## 2. Domain Layer, Validation & Fixed TextChunker

- [ ] 2.1 Implement pure domain entities (`Job`, `Chunk`, `JobStatus` including `CANCELLING`, `RuntimeMetrics`, `EngineSnapshot`), configs (`AppConfig`, `ExportConfig` with no chunk-size override), error hierarchy (`ValidationError`, `TransientError`, `FatalError`, `OomError`, `StorageError`), and ports (`TtsEnginePlugin`, `TtsPipeline`, `JobRepositoryPort`, `AudioProcessorPort`, `MonitorPort`), and verify zero `PySide6` or TTS SDK imports via an AST/import unit test.
- [ ] 2.2 Implement TXT file encoding/content validator (UTF-8 and CP1251 decoding; reject missing, unreadable, empty, whitespace-only, or binary files) and verify with unit tests covering valid UTF-8/CP1251 and every invalid input case.
- [ ] 2.3 Implement deterministic `TextChunker` locked to 200–250 characters with sentence-boundary preservation (`.`, `!`, `?`, `…`), abbreviation/decimal/date/quote protection, clause/word fallback for oversized sentences, and paragraph-end markers, and verify with unit tests across Ukrainian, Russian, English, and German fixtures.

## 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export

- [ ] 3.1 Implement `JobWorkspaceManager` creating isolated ULID directories (`~/.local/state/read-aloud-v2/jobs/<ulid>/`), atomic `.tmp -> fsync -> os.replace` writes, and path-confined `shutil.rmtree` cleanup, and verify with unit tests covering duplicate filename isolation and path-traversal rejection.
- [ ] 3.2 Implement `SqliteJobRepository` in SQLite WAL mode (`jobs`, `job_chunks`, `app_state` tables) storing immutable per-job engine snapshots and queue order, and verify CRUD, ordering, and WAL persistence with unit tests.
- [ ] 3.3 Implement `FfmpegAudioProcessor` using `ffmpeg`/`ffprobe` and stdlib `wave` (no `pydub`) for RMS/duration anomaly checks, sentence (`0.30s`) and paragraph (`0.65s`) silence padding, concatenation, MP3 (default, `libmp3lame` 128k mono) and WAV (`pcm_s16le`) encoding, custom renaming, `final/` default directory, and `_1`/`_2` collision-safe atomic output, and verify with `ffprobe` integration tests.
- [ ] 3.4 Implement `QueueService`, `RecoveryService.reconcile()`, and application use cases (`ImportTxt`, `EnqueueJob`, `ControlJob`, `ReorderQueue`) so interrupted `RUNNING`/`POST_PROCESSING` jobs transition to `PAUSED` on startup with `*.tmp` cleanup and completed chunk verification, and verify with unit tests simulating mid-job crashes.

## 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines

- [ ] 4.1 Implement `EngineRegistry` (supporting Python `entry_points` group `read_aloud.tts_engines`), `SingleGpuSlotLock`, `ResourceMonitor` (`psutil` + `pynvml`/`nvidia-smi` fallback), and `SubprocessWorkerHost` (POSIX process-group isolation `start_new_session=True`, JSON-lines IPC, bounded `<= 3s` shutdown: `1.5s` graceful IPC -> `1.5s` `SIGTERM` -> `os.killpg(pgid, SIGKILL)` -> `waitpid`), and verify with unit tests asserting zero surviving child PIDs and 0.0 MB RAM / 0 MiB VRAM after shutdown.
- [ ] 4.2 Implement `JobOrchestrator` enforcing a single active TTS engine at any time, shutting down the previous engine before starting a job with a different engine, handling per-job/global Pause, Resume, Cancel, manual Unload, and `aboutToQuit`/`atexit`/`SIGTERM`/`SIGINT` hooks, and verify engine-switching and shutdown behavior with unit tests.
- [ ] 4.3 Implement **Piper TTS** plugin and isolated **Python 3.14** `ProcessPoolExecutor` (2–4 workers with bounded ONNX `intra_op_num_threads`/`inter_op_num_threads`) worker + parallel CPU post-processing, and verify against `tests/contract/test_tts_adapter_contract.py`.
- [ ] 4.4 Implement **Chatterbox TTS** plugin and isolated **Python 3.12** single GPU worker (`SingleGpuSlotLock`, `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`, `torch.inference_mode()`, `perth.DummyWatermarker` fallback, 23 supported languages, parallel CPU post-processing, CUDA OOM clean kill -> `PAUSED` + `OomError` event), and verify against `tests/contract/test_tts_adapter_contract.py` plus OOM recovery unit tests.
- [ ] 4.5 Implement **Edge TTS** plugin (`edge-tts==7.4.2` on Python 3.15.2) with dedicated daemon `asyncio` loop, `asyncio.Semaphore` configurable `1..5` (default `3`), jitter (`0.1–0.3s`), isolated sessions (`connector=None`), fatal (`403` update hint) vs transient (`429`/timeout backoff) classification, and `loop.run_in_executor` post-processing, and verify against `tests/contract/test_tts_adapter_contract.py` and an OCP 4th-mock-engine registration test.

## 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager

- [ ] 5.1 Implement `dark_workstation.qss` and reusable widgets (`ElidedLabel`, `ModelStatusPill`, `OomBanner`, `HybridWeightsWidget` supporting in-app download with progress + local directory picker, styled `QSpinBox`/`QDoubleSpinBox` arrows, visible `#E5A00D` focus rings, escaped `&&` mnemonics), and verify under `QT_QPA_PLATFORM=offscreen` with `pytest-qt` geometry tests.
- [ ] 5.2 Implement `EngineSettingsRegistry` and the three engine panels (`PiperSettingsPanel`, `ChatterboxSettingsPanel` with 23-language selector and OOM fallback controls, `EdgeSettingsPanel` with concurrency `1..5` default `3`), omitting any chunk-size override control, and verify dynamic panel switching and config validation via `pytest-qt`.
- [ ] 5.3 Implement `MainWindow`, `AppPresenter` (`Qt.QueuedConnection` event bridge), `QueueListWidget`/`JobCardWidget` (bound engine badge, progress, per-job Pause/Resume/Cancel, reordering, global Pause/Resume, empty/recovered/error states), `LocalModelMetricsDialog` (live RAM/VRAM/device/workers + `Unload Model && Free Memory`), and `CancelJobDialog` (safe default focus on `Keep Job`), and verify responsiveness (`QTimer` jitter `< 50ms`) and visual screenshots via `widget.grab().save(...)` at `1280x800` and `900x650`.

## 6. Ubuntu XDG Lifecycle Scripts & Documentation

- [ ] 6.1 Implement `scripts/install.sh` (verifies `ffmpeg`, `libespeak-ng1`, Qt XCB libs, Python 3.15/3.14/3.12; installs release to `~/.local/opt/read-aloud-v2/releases/vX.Y.Z` + `current` symlink; provisions isolated Piper Py 3.14 and Chatterbox Py 3.12 worker venvs; installs `~/.local/bin/read-aloud-v2` and `.desktop` launcher) and verify with `bash -n` and a dry-run/sandboxed execution check.
- [ ] 6.2 Implement `scripts/update.sh` (lock check, `state.db` backup, smoke-test, atomic `current` symlink swap, automatic rollback on failure) and `scripts/uninstall.sh` (`--keep-data` default, confirmed `--purge`, strictly preserving `final/`), and verify with `bash -n` and rollback/preservation shell tests.
- [ ] 6.3 Update `README.md` and `AGENT.md` with Ubuntu installation, update, uninstallation, hybrid model weights setup, and the documented Python 3.15.2 / 3.14 / 3.12 runtime split rationale (PyPI 2026-12-07 verification), and verify all documented commands match implemented scripts.

## 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification

- [ ] 7.1 Run the full E2E test suite (`tests/e2e/`) covering UTF-8/CP1251 -> MP3/WAV + `ffprobe`, Pause/Resume/Reorder/Cancel with directory deletion, `SIGKILL` crash recovery reusing completed chunks, Edge 429/403 handling, and Chatterbox CUDA OOM fallback, and verify 100% pass.
- [ ] 7.2 Run the OS-level memory and VRAM release suite (`tests/memory/`, `@pytest.mark.memory`, `@pytest.mark.gpu`) verifying zero surviving child processes (`<= 3s` shutdown, `5s` hard assertion), `0 MiB` GPU VRAM via `nvidia-smi`, UI RSS delta `<= 15 MiB`, and sequential Chatterbox GPU -> Piper CPU -> Edge switching without OOM on 6 GB VRAM.
- [ ] 7.3 Run the headless PySide6 UI verification suite (`QT_QPA_PLATFORM=offscreen poetry run pytest tests/ui/`) verifying zero overlap/clipping at `1280x800` and `900x650`, `< 50ms` UI event-loop jitter, and `<= 0.5%` screenshot regression diff.
