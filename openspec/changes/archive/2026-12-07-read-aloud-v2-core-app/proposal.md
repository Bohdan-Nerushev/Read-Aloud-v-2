# Proposal

## Why

`Read-Aloud-v-2` is currently an empty Poetry/PySide6 scaffold with no domain logic, TTS execution pipelines, queue persistence, or user interface. We need a reliable, crash-recoverable desktop audiobook generator for Linux/Ubuntu that supports multiple heterogeneous TTS engines (Piper, Chatterbox, Edge TTS) under strict 6 GB GPU VRAM and RAM constraints, guarantees zero idle memory retention after synthesis stops, and allows adding future TTS engines without modifying core code.

## What Changes

- Introduce a Hexagonal/SOLID desktop application (`src/read_aloud/`) built on **Python 3.15.2** (Poetry) and **PySide6**, strictly separating `domain`, `application`, `infrastructure`, and `ui` layers.
- Implement deterministic TXT import, validation, and sentence-preserving text chunking locked to a fixed **200–250 character** global window (no user override).
- Implement an Open/Closed TTS plugin registry supporting three initial engines with isolated execution pipelines:
  - **Piper TTS** (`piper-tts==1.9.0`, `onnxruntime==1.32.0`) running in an isolated **Python 3.14** subprocess `ProcessPoolExecutor` (2–4 workers with ONNX thread caps).
  - **Chatterbox TTS** (`chatterbox-tts==0.1.7`) running in an isolated **Python 3.12** single GPU subprocess worker (`Single-GPU-Slot` lock, `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`, `torch.inference_mode()`, 23 supported languages, CUDA OOM clean kill -> `PAUSED` + 1-click CPU/engine fallback).
  - **Edge TTS** (`edge-tts==7.4.2`) running directly in the main **Python 3.15.2** runtime via a dedicated `asyncio` daemon event loop with `asyncio.Semaphore` (configurable `1..5`, default `3`) and `run_in_executor` CPU post-processing.
- Enforce a **single active TTS engine** policy: each queued job binds its selected engine and settings snapshot at creation time; when a job starts, any previously active engine shuts down cleanly (`<= 3s` shutdown budget: graceful IPC -> `SIGTERM` -> `SIGKILL` process group) before starting the next engine, guaranteeing **0 B RAM / 0 MiB VRAM** idle retention.
- Implement ULID-isolated per-job workspaces, SQLite WAL state persistence, crash recovery (`RUNNING`/`POST_PROCESSING` jobs transition to `PAUSED` on restart with `*.tmp` cleanup and completed chunk reuse), queue reordering, per-job/global Pause/Resume, Cancel with confirmation and intermediate file deletion, and atomic MP3 (default) / WAV export using `ffmpeg`/`ffprobe` + stdlib `wave` (no `pydub`).
- Deliver a **Dark Audio Workstation** PySide6 UI with pluggable engine settings panels, local model `active`/`not active` status indicator and detailed metrics popup, hybrid local model weight management (UI downloader with progress + local directory picker), and headless PySide6 screenshot/geometry verification.
- Provide user-local Ubuntu XDG lifecycle scripts (`scripts/install.sh`, `scripts/update.sh`, `scripts/uninstall.sh`) with isolated worker venv provisioning, redacted JSONL logging, and automated unit, contract, E2E, RAM/VRAM release, and headless UI test suites.

## Capabilities

### New Capabilities
- `text-import-chunking`: TXT file import, encoding and content validation, and deterministic sentence-preserving chunking fixed to 200–250 characters.
- `tts-engine-pipelines`: Open/Closed TTS plugin contract, single-active-engine orchestration, isolated subprocess runtimes (Piper Py 3.14, Chatterbox Py 3.12, Edge Py 3.15.2), Single-GPU-Slot lock, CUDA OOM pause/fallback, and guaranteed zero RAM/VRAM retention.
- `job-queue-persistence`: Job state machine, ULID workspace isolation, SQLite WAL persistence, queue reordering, pause/resume/cancel lifecycle, crash recovery, and atomic `ffmpeg`/`ffprobe`/`wave` export to MP3/WAV.
- `desktop-ui-studio`: Dark Audio Workstation PySide6 interface, pluggable engine panels, local model status indicator and metrics dialog, queue management UI, hybrid model weight manager, and headless UI verification.
- `linux-packaging-operations`: Ubuntu XDG directory structure, user-local install/update/uninstall scripts with runtime venv provisioning, resource monitoring, and redacted JSONL logging.

### Modified Capabilities
<!-- None: this project has no existing capabilities in openspec/specs/. -->

## Impact

- **Repository layout**: Creates `src/read_aloud/` (`domain`, `application`, `infrastructure`, `ui`), `scripts/` (`install.sh`, `update.sh`, `uninstall.sh`), and `tests/` (`unit`, `contract`, `e2e`, `memory`, `ui`).
- **Python & Dependencies**: Main app stays on Python `3.15.2` (`pyproject.toml`, Poetry) with `PySide6`, `edge-tts`, `psutil`, `python-ulid`, `pynvml` (optional fallback to `nvidia-smi`), and test dependencies (`pytest`, `pytest-asyncio`, `pytest-qt`, `pytest-timeout`, `Pillow`). Local ML runtimes live outside the main venv in `~/.local/share/read-aloud-v2/runtimes/{piper,chatterbox}/venv` (Python 3.14 and Python 3.12 respectively) because `onnxruntime 1.32.0` caps at `cp314` and `chatterbox-tts 0.1.7` requires Python 3.12-compatible transitive wheels.
- **System dependencies (Ubuntu)**: `ffmpeg` (includes `ffprobe`), `libespeak-ng1`, Qt/XCB runtime libraries (`libxcb-cursor0`, `libegl1`, `libgl1`, `libxkbcommon-x11-0`, `libdbus-1-3`), system Python 3.14 (`/usr/local/bin/python3.14`) and Python 3.12 (`/usr/bin/python3.12`).
