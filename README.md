# Read-Aloud v2

Crash-recoverable Linux/Ubuntu desktop audiobook generator built on **Python 3.15.2**, **Poetry**, and **PySide6** with a Dark Audio Workstation UI and strict Hexagonal architecture.

Supports **Piper TTS** (CPU/ONNX), **Chatterbox Multilingual TTS** (GPU/CPU, 23 languages), and **Edge TTS** (online) under a 6 GB VRAM ceiling with guaranteed **0 B RAM / 0 MiB VRAM** idle retention after synthesis stops.

## System Requirements (Ubuntu)

Install required system packages before running the installer:

```bash
sudo apt update
sudo apt install -y \
  ffmpeg libespeak-ng1 \
  libxcb-cursor0 libegl1 libgl1 libxkbcommon-x11-0 libdbus-1-3
```

### Python 3.15.2 / 3.14 / 3.12 Runtime Split

PyPI wheel verification on **2026-12-07** established hard compatibility boundaries across engines:

| Component | Python | Packages | Rationale |
| :--- | :---: | :--- | :--- |
| Main App & Edge TTS | **3.15.2** | `PySide6 >=6.12.1`, `edge-tts==7.4.2` | `edge-tts==7.4.2` is pure Python (`py3`) and runs directly in the main Poetry runtime. |
| Piper TTS Worker | **3.14** (`/usr/local/bin/python3.14`) | `piper-tts==1.9.0`, `onnxruntime==1.32.0` | `onnxruntime==1.32.0` publishes Linux `x86_64` wheels up to `cp314` max (no `cp315` wheel). |
| Chatterbox TTS Worker | **3.12** (`/usr/bin/python3.12`) | `chatterbox-tts==0.1.7` | Pinned transitive wheels (`safetensors==0.5.3`, `diffusers==0.29.0`, `librosa==0.11.0`, `spacy-pkuseg`, `resemble-perth`) require Python 3.12. |

Running local ML engines in isolated subprocess virtualenvs also guarantees clean OS-process memory release (`0 B` RAM / `0 MiB` VRAM) within `<= 3s` of stopping synthesis.

## Installation (User-Local Ubuntu XDG)

```bash
./scripts/install.sh
```

Useful options:
- `./scripts/install.sh --dry-run` — verify system dependencies and preview install steps without modifying files.
- `./scripts/install.sh --skip-venvs` — install release files, launcher, and `.desktop` entry without provisioning worker virtualenvs (for offline/sandbox verification).
- `./scripts/install.sh --version <X.Y.Z>` — override the release version from `pyproject.toml`.

`scripts/install.sh` verifies Ubuntu dependencies and Python runtimes, installs the versioned release under `~/.local/opt/read-aloud-v2/releases/v<VERSION>` with an atomic `current` symlink, provisions isolated worker venvs under `~/.local/share/read-aloud-v2/runtimes/{piper,chatterbox}/venv`, installs `~/.local/bin/read-aloud-v2` and `~/.local/share/applications/read-aloud-v2.desktop`, and runs a startup smoke check.

## Updating

```bash
./scripts/update.sh
```

`scripts/update.sh`:
1. Acquires `$XDG_RUNTIME_DIR/read-aloud-v2.lock` via `flock -n` (refuses to run while the app is open).
2. Backs up `~/.local/state/read-aloud-v2/state.db`.
3. Stages the new release and atomically swaps `~/.local/opt/read-aloud-v2/current`.
4. Runs a smoke check; if it fails, automatically restores the previous `current` symlink and `state.db` backup.
5. Preserves all downloaded models, queue state, and `final/` audiobooks.

Options: `--skip-venvs`, `--version <X.Y.Z>`. Set `SMOKE_TEST_CMD` to customize the post-swap smoke test.

## Uninstalling

Keep config, queue state, models, and runtimes (default):

```bash
./scripts/uninstall.sh --keep-data
```

Remove all app config, state, models, runtimes, and cache (requires typing `yes`, or pass `--yes`):

```bash
./scripts/uninstall.sh --purge
```

> **Safety guarantee:** Neither `--keep-data` nor `--purge` ever deletes your `final/` audiobook output directory.

## Hybrid Local Model Weights Setup

`scripts/install.sh` provisions only the Python worker virtual environments. Local voice/model weights are managed from the application UI via two supported workflows:
- **In-app download:** Download Piper `.onnx`/`.onnx.json` voices or Chatterbox weights directly with live progress and cancel support into `~/.local/share/read-aloud-v2/models/`.
- **Existing local directory:** Point the engine panel's directory picker to an existing folder containing pre-downloaded weights.

## XDG Directory Layout (`read-aloud-v2`)

| Path | Purpose |
| :--- | :--- |
| `~/.local/opt/read-aloud-v2/releases/v<VERSION>` | Versioned application releases (`current` symlink points to active release) |
| `~/.local/bin/read-aloud-v2` | Executable CLI/GUI launcher |
| `~/.local/share/applications/read-aloud-v2.desktop` | Desktop menu entry |
| `~/.config/read-aloud-v2/settings.json` | User settings |
| `~/.local/state/read-aloud-v2/{state.db,jobs/,logs/app.jsonl}` | SQLite WAL queue DB, ULID job workspaces, redacted rotating JSONL logs |
| `~/.local/share/read-aloud-v2/{models/,runtimes/}` | Local TTS weights and isolated Piper (3.14) / Chatterbox (3.12) venvs |
| `~/.cache/read-aloud-v2/` | Transient cache |
| `$XDG_RUNTIME_DIR/read-aloud-v2.lock` | Single-instance POSIX `flock` lockfile |
| `final/` | Default audiobook output directory (never removed by uninstall) |

## Hexagonal Architecture Overview

Dependency direction: `ui -> application -> domain <- infrastructure`.

- `src/read_aloud/domain/` — Pure entities (`Job`, `Chunk`, `JobStatus`, `RuntimeMetrics`, `EngineSnapshot`), configs, errors, fixed `200–250` char `TextChunker`, and ports (`TtsEnginePlugin`, `TtsPipeline`, `JobRepositoryPort`, `AudioProcessorPort`, `MonitorPort`). Zero PySide6 or TTS SDK imports.
- `src/read_aloud/application/` — `EventBus`, `JobOrchestrator` (single active TTS engine, `<= 3s` unload), `QueueService`, `RecoveryService`, and use cases.
- `src/read_aloud/infrastructure/` — `EngineRegistry` (`read_aloud.tts_engines` entry points), `SingleGpuSlotLock`, `SubprocessWorkerHost`, Piper/Chatterbox/Edge adapters, `FfmpegAudioProcessor` (`ffmpeg`/`ffprobe` + stdlib `wave`, no `pydub`), `SqliteJobRepository` (WAL), `JobWorkspaceManager` (ULID), `ResourceMonitor`, XDG paths/lock, and redacted JSONL logger.
- `src/read_aloud/ui/` — Thin PySide6 Dark Audio Workstation view, `AppPresenter` (`Qt.QueuedConnection`), `EngineSettingsRegistry`, engine panels, queue widgets, and metrics/cancel dialogs.

## Development & Testing

```bash
poetry install
poetry run pytest
```
