# AGENT.md

Operational guide for coding agents working in `Read-Aloud-v-2`.

## Architecture Boundaries (Strict)

Dependency direction is `ui -> application -> domain <- infrastructure`:
- `src/read_aloud/domain/` and `src/read_aloud/application/` MUST NOT import `PySide6` or any TTS SDK (`piper`, `chatterbox`, `torch`, `onnxruntime`, `edge_tts`). Enforced by `tests/unit/test_architecture_boundaries.py`.
- Open/Closed TTS plugins register via `EngineRegistry` (`read_aloud.tts_engines` entry points) and `EngineSettingsRegistry`; adding a new engine must not require modifying core orchestration or existing engines.
- Audio processing uses `ffmpeg`/`ffprobe` + stdlib `wave` only (never `pydub`, which breaks on Python 3.13+ due to `audioop` removal).

## Python Runtime Split (Verified on PyPI 2026-12-07)

- **Main app & Edge TTS — Python 3.15.2** (Poetry, `pyproject.toml`): `PySide6 >=6.12.1`, `edge-tts==7.4.2` (pure Python `py3`), `psutil`, `python-ulid`, `pynvml`.
- **Piper TTS worker — Python 3.14** (`/usr/local/bin/python3.14`, venv at `~/.local/share/read-aloud-v2/runtimes/piper/venv`): `piper-tts==1.9.0`, `onnxruntime==1.32.0` (`cp314` max Linux wheel; no `cp315` wheel).
- **Chatterbox TTS worker — Python 3.12** (`/usr/bin/python3.12`, venv at `~/.local/share/read-aloud-v2/runtimes/chatterbox/venv`): `chatterbox-tts==0.1.7` (pinned transitive wheels require Python 3.12).

## Core Invariants

- **Chunking:** Fixed global `200–250` char window in `TextChunker` (no user override).
- **Single Active Engine:** `JobOrchestrator` runs at most one TTS engine at a time and executes bounded `<= 3s` shutdown (`SHUTDOWN` IPC `1.5s` -> `SIGTERM` `1.5s` -> `os.killpg(pgid, SIGKILL)` -> `waitpid`) so idle local models hold `0 B` RAM / `0 MiB` VRAM.
- **Chatterbox GPU Safety:** Single-GPU-Slot lock, `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`, `torch.inference_mode()`, 23 supported languages (no `uk`), CUDA OOM -> clean kill -> `PAUSED` + fallback actions.
- **XDG & Single Instance:** Namespace `read-aloud-v2`; lockfile `$XDG_RUNTIME_DIR/read-aloud-v2.lock`.
- **Logging:** Redacted JSONL at `~/.local/state/read-aloud-v2/logs/app.jsonl` — never log raw book text, credentials, or personal paths.

## Ubuntu Lifecycle Scripts & Hybrid Weights

- `scripts/install.sh` (`--dry-run`, `--skip-venvs`, `--version <X.Y.Z>`): checks Ubuntu deps (`ffmpeg`, `ffprobe`, `libespeak-ng1`, Qt XCB libs, Py 3.15/3.14/3.12), installs `~/.local/opt/read-aloud-v2/releases/v<VERSION>` + `current` symlink, provisions Piper (3.14) and Chatterbox (3.12) venvs, installs `~/.local/bin/read-aloud-v2` and `.desktop`, runs smoke check.
- `scripts/update.sh` (`--skip-venvs`, `--version <X.Y.Z>`, `SMOKE_TEST_CMD`): checks `flock -n` on `$XDG_RUNTIME_DIR/read-aloud-v2.lock`, backs up `state.db`, swaps `current` atomically, auto-rolls back `current` + `state.db` if smoke test fails.
- `scripts/uninstall.sh` (`--keep-data` default, `--purge [--yes]`): removes binaries/releases (and XDG app dirs on `--purge`), **never** deletes `final/`.
- Model weights are not bundled by `install.sh`; users download them in-app into `~/.local/share/read-aloud-v2/models/` or select an existing local directory.

## Verification Commands

```bash
# Unit & lifecycle tests
poetry run pytest tests/unit/ -v

# Headless UI tests
QT_QPA_PLATFORM=offscreen poetry run pytest tests/ui/ -v

# Memory / GPU release tests
poetry run pytest -m memory -v
poetry run pytest -m gpu -v
```
