# Design

## Context

See `proposal.md` for motivation and scope. `Read-Aloud-v-2` is a greenfield Linux/Ubuntu desktop application targeting Python `3.15.2` (Poetry), `PySide6 6.12.1`, system `ffmpeg`/`ffprobe`, and consumer NVIDIA GPUs with 6 GB VRAM (verified target hardware: NVIDIA RTX A1000 6GB Laptop GPU, 6144 MiB VRAM).

PyPI dependency verification performed on **2026-12-07** established hard runtime constraints:
- `piper-tts` latest release is **`1.9.0`** (`requires-python >= 3.9`, `cp39-abi3` wheel), which depends on **`onnxruntime 1.32.0`**. `onnxruntime 1.32.0` publishes Linux `x86_64` wheels for `cp311`–`cp314` only (**no `cp315` wheel**), making **Python 3.14** the maximum supported runtime for Piper.
- `chatterbox-tts` latest release is **`0.1.7`** (`requires-python >= 3.10`), whose pinned transitive dependencies (`safetensors==0.5.3`, `diffusers==0.29.0`, `librosa==0.11.0`, `spacy-pkuseg`, `resemble-perth`) require **Python 3.12** for stable wheel installation.
- `edge-tts` latest release is **`7.4.2`** (`requires-python >= 3.9`, pure Python `py3`), fully compatible with **Python 3.15.2**.
- `pydub` is incompatible with Python 3.13+ due to the removal of `audioop`.

## Goals / Non-Goals

**Goals:**
- Strict Hexagonal / SOLID separation (`ui -> application -> domain <- infrastructure`) with zero PySide6 or TTS SDK imports in `domain/` and `application/`.
- Open/Closed extensibility: adding a 4th TTS engine requires registering one plugin + one settings panel widget and zero edits to core or existing engines.
- Deterministic **0 B RAM / 0 MiB VRAM** idle retention for all local models via ephemeral child OS processes and a bounded `<= 3s` shutdown sequence.
- Crash-recoverable queue execution via SQLite WAL + per-job ULID isolated workspaces + atomic `.tmp -> fsync -> os.replace` writes.
- Single unambiguous **Dark Audio Workstation** PySide6 UI with automated headless (`QT_QPA_PLATFORM=offscreen`) geometry and screenshot verification.

**Non-Goals:**
- No `.deb`, AppImage, Flatpak, or Snap packaging in v1 (user-local Ubuntu XDG scripts only).
- No light theme or theme switcher in v1.
- No user-configurable chunk size override (fixed globally at 200–250 characters).
- No Ukrainian (`uk`) language support in Chatterbox TTS `0.1.7` (deliberately excluded; Ukrainian is served by Piper and Edge TTS).
- No multi-engine concurrent execution (strictly one active TTS engine at any time).

## Decisions

### 1. Python Runtime Split (Verified 2026-12-07)
- **Decision:** Keep the main application (`PySide6`, domain, orchestration, SQLite, Edge TTS `7.4.2`) on **Python 3.15.2** (Poetry). Run local ML engines in isolated subprocess virtual environments provisioned under `~/.local/share/read-aloud-v2/runtimes/`:
  - Piper worker venv: **Python 3.14** (`/usr/local/bin/python3.14`) with `piper-tts==1.9.0` and `onnxruntime==1.32.0`.
  - Chatterbox worker venv: **Python 3.12** (`/usr/bin/python3.12`) with `chatterbox-tts==0.1.7`.
- **Rationale:** Preserves Python 3.15.2 in `pyproject.toml`, avoids dependency conflicts between PySide6/Chatterbox/Piper, and naturally enforces OS-process isolation for memory release.

### 2. Hexagonal Architecture & Package Layout
Dependency direction: `ui -> application -> domain <- infrastructure`.

```text
src/read_aloud/
|-- main.py                          # Bootstrap, DI wiring, XDG PID lock, RecoveryService
|-- domain/
|   |-- models.py                    # Job, Chunk, JobStatus, RuntimeMetrics, EngineSnapshot
|   |-- configs.py                   # AppConfig, ExportConfig (no chunk-size override)
|   |-- errors.py                    # ValidationError, TransientError, FatalError, OomError, StorageError
|   |-- chunker.py                   # Pure deterministic TextChunker (fixed 200-250 chars)
|   `-- ports.py                     # TtsEnginePlugin, TtsPipeline, JobRepositoryPort, AudioProcessorPort, MonitorPort
|-- application/
|   |-- event_bus.py                 # Thread-safe pub/sub event bus
|   |-- orchestrator.py              # Single-active-engine coordinator, pause/resume/cancel, unload
|   |-- queue_service.py             # Queue ordering, valid state transitions
|   |-- recovery_service.py          # Startup reconcile -> PAUSED, *.tmp cleanup, chunk integrity check
|   `-- use_cases/                   # ImportTxt, EnqueueJob, ControlJob, ReorderQueue, ManageWeights
|-- infrastructure/
|   |-- tts/
|   |   |-- registry.py              # EngineRegistry (supports entry_points group read_aloud.tts_engines)
|   |   |-- gpu_lock.py              # Single-GPU-Slot lock (forbids concurrent GPU workers)
|   |   |-- worker_host.py           # SubprocessWorkerHost (JSON-lines IPC, <=3s shutdown, pgid kill)
|   |   |-- piper/                   # PiperPlugin + Py 3.14 ProcessPoolExecutor(2..4) worker
|   |   |-- chatterbox/              # ChatterboxPlugin + Py 3.12 single GPU worker
|   |   `-- edge/                    # EdgePlugin + daemon asyncio loop with Semaphore(1..5, default 3)
|   |-- audio/
|   |   `-- ffmpeg_processor.py      # RMS/duration check, silence pad, concat, MP3/WAV encode via ffmpeg/ffprobe/wave
|   |-- persistence/
|   |   |-- sqlite_repo.py           # SQLite WAL (jobs, job_chunks, app_state)
|   |   `-- workspace_manager.py     # ULID job directories, path-confined rmtree
|   |-- validation/                  # TXT encoding (UTF-8/CP1251), binary rejection, engine config validation
|   |-- monitoring/                  # psutil RSS + pynvml/nvidia-smi VRAM polling (no torch import in UI)
|   `-- logging/                     # Rotating JSONL logger with text/PII redaction
`-- ui/
    |-- main_window.py               # Thin View (Dark Audio Workstation)
    |-- presenter.py                 # AppPresenter + Qt.QueuedConnection bridge
    |-- engine_panels/               # EngineSettingsRegistry + Piper/Chatterbox/Edge panels + HybridWeightsWidget
    |-- widgets/                     # QueueListWidget, JobCardWidget, ModelStatusPill, ElidedLabel, OomBanner
    |-- dialogs/                     # LocalModelMetricsDialog, CancelJobDialog
    `-- styles/                      # dark_workstation.qss
```

### 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration
- **Plugin Contract (`TtsEnginePlugin`):** Exposes `engine_id`, `display_name`, `is_local`, `requires_gpu(config)`, `supported_languages()`, `validate_config(config)`, `create_pipeline(config, workspace)`. Registered in `EngineRegistry` (built-ins + Python `entry_points` group `read_aloud.tts_engines`). UI panels register independently in `EngineSettingsRegistry` keyed by `engine_id`.
- **Per-Job Snapshot Binding:** Enqueueing a job freezes `(engine_id, engine_config_snapshot, export_config)` in SQLite. Editing UI settings afterward never mutates already-queued jobs.
- **Single Active Engine Rule:** `JobOrchestrator` holds at most one active pipeline instance. Before starting a job whose `engine_id` or local model/device configuration differs from the currently active engine, `JobOrchestrator` executes the full unload sequence and verifies `not_active` (`0 MB` RAM, `0 MiB` VRAM) before launching the next engine.

### 4. Engine-Specific Pipelines
1. **Piper TTS (Isolated Python 3.14 Subprocess):**
   - `ProcessPoolExecutor` with **2–4** worker processes; each worker pins `onnxruntime.SessionOptions` (`intra_op_num_threads` and `inter_op_num_threads` bounded by `floor(cpu_count / workers)`) and loads `PiperVoice.load(...)` once per job.
   - Parallel WAV chunk generation + parallel CPU post-processing (RMS/duration check, pause insertion, normalization).
2. **Chatterbox TTS (Isolated Python 3.12 Single GPU Subprocess):**
   - Protected by `Single-GPU-Slot` lock (blocks Piper-CUDA or any second GPU worker).
   - Environment sets `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`; inference runs inside `torch.inference_mode()` with `perth.DummyWatermarker` fallback when `PerthImplicitWatermarker` is unavailable.
   - Sequential synthesis of `<= 250`-char chunks into 24 kHz WAV; completed chunks hand off immediately to a parallel CPU `ThreadPoolExecutor` for anomaly check, silence padding, crossfade, and FFmpeg processing.
   - **Supported Languages (23):** `ar`, `da`, `de`, `el`, `en`, `es`, `fi`, `fr`, `he`, `hi`, `it`, `ja`, `ko`, `ms`, `nl`, `no`, `pl`, `pt`, `ru`, `sv`, `sw`, `tr`, `zh`.
   - **CUDA OOM Policy:** Catch `torch.cuda.OutOfMemoryError`, emit `OomError` over IPC, kill the GPU worker process group (`0 MiB` VRAM verified), transition job to `PAUSED`, and display an inline OOM banner with 1-click `[Retry on Chatterbox CPU]` and `[Switch Engine]` actions.
3. **Edge TTS (Main Python 3.15.2 Daemon `asyncio` Thread):**
   - Dedicated daemon thread owning an `asyncio` event loop.
   - `asyncio.Semaphore(concurrency)` configurable **`1..5`**, default **`3`**, with per-request jitter (`0.1–0.3s`), isolated HTTP sessions (`connector=None`), atomic `.tmp -> os.replace` stream writes.
   - Error classification: Fatal (`400/401/403/404/422`; `403` instructs user to update `edge-tts`) fails fast; Transient (`408/429/5xx/Timeout/WS drop`) applies exponential backoff with shared cooldown.
   - Post-processing runs via `loop.run_in_executor(cpu_pool, ...)` using `ffmpeg`.

### 5. Ephemeral OS Processes & Guaranteed Zero RAM/VRAM Release
- Every local engine spawns its workers in a new POSIX process group (`start_new_session=True`).
- **Triggers:** Job completion (when queue is empty or next job uses another engine), per-job pause, global pause, job cancellation, CUDA OOM, manual `Unload Model & Free Memory`, and app exit (`aboutToQuit` + `atexit` + `SIGTERM`/`SIGINT`).
- **Bounded `<= 3s` Shutdown Sequence:**
  1. Send `SHUTDOWN` IPC command (wait up to `1.5s`).
  2. If any PID survives, send `SIGTERM` to process group (wait up to `1.5s`).
  3. If any PID survives, send `os.killpg(pgid, SIGKILL)` and reap via `waitpid()`.
  4. Verify `psutil.pid_exists(pid) == False` for all tracked PIDs and `pynvml`/`nvidia-smi` reports `0 MiB` VRAM -> emit `RuntimeMetrics(status="not_active", ram_rss_mb=0.0, vram_used_mb=0.0, active_workers=0)`.

### 6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export
- **TextChunker:** Fixed global target window **200–250 characters** (no override). Splits on sentence boundaries (`.`, `!`, `?`, `…`) with abbreviation/number/date/quote protection (`м.`, `т.д.`, `р.`, `Dr.`, `e.g.`, `3.14`, `10.05.2026`, `«...»`). Sentences exceeding 250 chars split on clause punctuation (`, ; : —`) and then word boundaries. Stores paragraph-end flag (`0.30s` sentence pause, `0.65s` paragraph pause).
- **Job States (`JobStatus`):** `QUEUED`, `RUNNING`, `PAUSED`, `POST_PROCESSING`, `CANCELLING`, `COMPLETED`, `CANCELLED`, `FAILED`.
- **Workspace Isolation:** `~/.local/state/read-aloud-v2/jobs/<ulid>/{chunks.json, audio_chunks/chunk_00001.wav}`.
- **Crash Recovery:** On startup, `RecoveryService.reconcile()` moves `RUNNING`/`POST_PROCESSING` jobs to `PAUSED`, resets `RUNNING` chunks to `PENDING`, deletes all `*.tmp` files, and re-verifies `DONE` chunk files exist with size `> 0`.
- **Cancel Cleanup:** Confirmation dialog -> worker shutdown -> verify `workspace_dir.resolve().is_relative_to(jobs_root.resolve())` -> `shutil.rmtree(workspace_dir)`.
- **Audio Export:** Pure `ffmpeg`/`ffprobe` + stdlib `wave`. Default **MP3** (`libmp3lame`, 128k mono, ID3 tags) or **WAV** (`pcm_s16le`). Output directory defaults to `final/`, custom rename supported, collision-safe `_1`/`_2` suffix, atomic `.tmp` + `ffprobe` validation + `os.replace`.

### 7. UI Design Contract: Dark Audio Workstation
Grounded in desktop audio-workstation ergonomics (console split workspace, calibrated graphite surfaces, hardware-meter status semantics; note: Uizze MCP was not connected, so design is grounded locally without fabricated external references).

**Color Tokens (Single Fixed Theme):**

| Token | Hex | Role |
| :--- | :---: | :--- |
| `bg.canvas` | `#141619` | Main window & dialog backdrop (calibrated graphite) |
| `bg.surface` | `#1C1F24` | Docked panes (left inspector, right queue bay, header bar) |
| `bg.elevated` | `#252A32` | Inputs, combo boxes, queue rows, metric sub-panels |
| `border.subtle` | `#323843` | 1px structural dividers, control outlines, splitter handle |
| `ink.primary` | `#EDF0F5` | Primary labels, filenames, headings (15.6:1 contrast) |
| `ink.secondary` | `#98A2B3` | Secondary hints, inactive labels, chunk counters (7.1:1 contrast) |
| `accent.primary` | `#E5A00D` | Primary CTA (`Add to Queue`), active progress bar, focus ring |
| `status.active` | `#22C55E` | Local Model `Active` pill, completed bar, online Edge badge |
| `status.paused` | `#F59E0B` | `Paused` / `Crash-Recovered` pill, `Pause All` control |
| `status.danger` | `#EF4444` | `Cancel`, fatal error banner, CUDA OOM alert, `Unload Model` |
| `status.info` | `#38BDF8` | Model download progress bar, RAM/VRAM telemetry meters |

**Typography & Alignment:**
- Sans: `"Noto Sans", "Ubuntu", "DejaVu Sans", sans-serif` (`16px/700` header, `14px/600` pane headings, `13px/400–600` body/controls, `12px` secondary metadata).
- Monospace: `"DejaVu Sans Mono", "Noto Mono", monospace` (`12px`) strictly for paths, ULIDs, and tabular telemetry (`42/68`, `184 MB`, `RTF 0.08`).
- Sentence case everywhere; active-voice labels; zero all-caps eyebrows or drop-shadow card kits.
- Left-aligned `QFormLayout` labels, right-aligned status pills/actions, `40% / 60%` `QSplitter` at `1280x800` (min `880x620`), vertical scroll on left inspector with pinned footer (`Add to Queue`) outside `QScrollArea`.

**Required UI States & PySide6 Craft Rules:**
- **States:** Empty queue prompt, Active synthesis (`1.5px solid #E5A00D` accent), Paused (per-job & global), Crash-recovered inline banner, CUDA OOM banner (`[Retry on Chatterbox CPU]` / `[Switch Engine]`), Fatal error row (`[Retry]` / `[Remove]`), Hybrid model download progress (`[Download]` + `[Select Local Dir...]`).
- **PySide6 Craft:** All UI updates over `Qt.QueuedConnection`; explicit QSS styling for `QSpinBox`/`QDoubleSpinBox` arrows (`::up-button`, `::down-button`, painted/SVG chevrons); escape literal `&` as `&&` in `QPushButton`; `:focus { border: 2px solid #E5A00D; outline: none; }` and logical `setTabOrder`; `ElidedLabel` (`QSizePolicy.Ignored`) for dynamic paths/filenames; `QComboBox.AdjustToMinimumContentsLengthWithIcon`; `QListWidget` item hints `QSize(0, 98)` with horizontal scrollbar disabled; `CancelJobDialog` defaults focus to `Keep Job` with `QLayout.SetFixedSize` and `setWordWrap(True)`.

### 8. Ubuntu XDG Packaging & Hybrid Weight Management
- **XDG Namespace (`read-aloud-v2`):** `~/.config/read-aloud-v2/settings.json`, `~/.local/state/read-aloud-v2/{state.db, jobs/<ulid>/, logs/app.jsonl}`, `~/.local/share/read-aloud-v2/{models/, runtimes/{piper,chatterbox}/venv}`, `~/.cache/read-aloud-v2/`, `$XDG_RUNTIME_DIR/read-aloud-v2.lock`.
- **Scripts:** `scripts/install.sh` (checks `ffmpeg`, `libespeak-ng1`, Qt XCB libs, Py 3.15/3.14/3.12; installs release to `~/.local/opt/read-aloud-v2/releases/vX.Y.Z` + `current` symlink + `~/.local/bin/read-aloud-v2` + `.desktop`), `scripts/update.sh` (lock check -> `state.db` backup -> smoke-test -> atomic symlink swap -> auto-rollback on failure), `scripts/uninstall.sh` (`--keep-data` default; `--purge` with confirmation; never deletes `final/`).
- **Hybrid Weights:** `scripts/install.sh` provisions the isolated Python venvs; voice/model weights are managed from the UI via either in-app download (with progress + cancel) or selecting an existing local weights directory.

### 9. Verification & Testing Architecture
- Stack: `pytest`, `pytest-asyncio`, `pytest-qt` (`PYTEST_QT_API=pyside6`), `pytest-timeout`, `psutil`, `Pillow`, `ffprobe`.
- **Tiers:**
  1. Unit tests (`TextChunker`, validation, SQLite WAL, ULID path confinement).
  2. Shared parameterized TTS adapter contract suite (`tests/contract/test_tts_adapter_contract.py`) run against Piper, Chatterbox, Edge, and any future 4th plugin.
  3. E2E functional & crash-recovery suite (UTF-8/CP1251 -> MP3/WAV + `ffprobe`, Pause/Resume/Reorder/Cancel, `SIGKILL` recovery reusing completed chunks, Edge 429/403, CUDA OOM fallback).
  4. OS-level memory & VRAM release suite (`@pytest.mark.memory`, `@pytest.mark.gpu`): asserts `psutil.Process().children(recursive=True) == []` within `<= 3s` (hard test timeout `5s`), `nvidia-smi` reports `0 MiB` VRAM, and UI process RSS delta `<= 15 MiB`.
  5. Headless PySide6 UI suite (`QT_QPA_PLATFORM=offscreen`): `1280x800` and `900x650` geometry/non-overlap/elision checks, `QTimer` jitter `< 50ms` during synthesis, and `widget.grab().save(...)` visual regression (`<= 0.5%` diff).

## Risks / Trade-offs

- **6 GB VRAM Ceiling on Chatterbox Multilingual (500M)** → Mitigated by mandatory `Single-GPU-Slot` lock, `expandable_segments:True`, `torch.inference_mode()`, fixed `<= 250`-char chunks, and deterministic CUDA OOM kill -> `PAUSED` + 1-click CPU/engine fallback.
- **Multi-Python Runtime Maintenance (3.15.2 host + 3.14 Piper + 3.12 Chatterbox)** → Mitigated by automated provisioning and smoke-testing in `scripts/install.sh` and `scripts/update.sh`, with explicit interpreter path checks on startup.
- **Microsoft Edge TTS Protocol Changes (`HTTP 403`)** → Mitigated by fail-fast fatal error classification that surfaces an actionable `edge-tts` upgrade prompt instead of infinite retries.
- **Orphaned Subprocesses on Crash** → Mitigated by POSIX process-group isolation (`start_new_session=True`), `os.killpg(..., SIGKILL)` on shutdown, and `RecoveryService` cleanup of stale `.tmp` files on restart.
