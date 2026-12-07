# linux-packaging-operations Specification

## Purpose

Defines the Ubuntu XDG directory standard, user-local installation, update, and uninstallation lifecycle scripts, resource monitoring, and privacy-preserving logging.

## Requirements

### Requirement: Standard Ubuntu XDG Directory Layout
The system MUST store all application files under the `read-aloud-v2` XDG namespace: configuration in `~/.config/read-aloud-v2/`, state/database/jobs/logs in `~/.local/state/read-aloud-v2/`, models and isolated worker virtual environments in `~/.local/share/read-aloud-v2/`, cache in `~/.cache/read-aloud-v2/`, and a single-instance lock in `$XDG_RUNTIME_DIR/read-aloud-v2.lock`.

#### Scenario: Launching a second application instance
- **WHEN** the user launches `read-aloud-v2` while another instance holds `$XDG_RUNTIME_DIR/read-aloud-v2.lock`
- **THEN** the second instance exits cleanly with a clear notice instead of corrupting the SQLite database or spawning competing TTS workers

### Requirement: User-Local Ubuntu Installation Script
The system MUST provide `scripts/install.sh` to verify required Ubuntu system packages (`ffmpeg`, `libespeak-ng1`, Qt XCB libraries, Python 3.15/3.14/3.12), install the release under `~/.local/opt/read-aloud-v2/releases/vX.Y.Z` with a `current` symlink, create isolated worker virtual environments for Piper (Python 3.14) and Chatterbox (Python 3.12), and register `~/.local/bin/read-aloud-v2` and a `.desktop` launcher.

#### Scenario: Running a fresh Ubuntu user-local installation
- **WHEN** the user executes `scripts/install.sh` on Ubuntu with required system packages present
- **THEN** the script creates the versioned release directory, provisions the main and isolated engine virtual environments, links `~/.local/bin/read-aloud-v2`, installs the `.desktop` entry, and passes a startup smoke check

### Requirement: Atomic Update with Automatic Rollback
The system MUST provide `scripts/update.sh` that checks the single-instance lock, backs up `state.db`, prepares and smoke-tests the new release, atomically swaps the `current` symlink, rolls back automatically if the smoke test fails, and preserves all user models, queue state, and `final/` outputs.

#### Scenario: Rolling back a failed update
- **WHEN** `scripts/update.sh` runs and the new release fails its smoke test
- **THEN** the script restores the previous `current` symlink and `state.db` backup, leaving existing models, queue state, and `final/` audiobooks intact

### Requirement: Safe Uninstallation Preserving User Audiobooks
The system MUST provide `scripts/uninstall.sh` supporting default removal (`--keep-data`, preserving configuration, models, and queue state) and explicit `--purge` (removing configuration, state, logs, runtimes, and downloaded models after confirmation), while NEVER deleting the user's `final/` output directory.

#### Scenario: Uninstalling with default and purge modes
- **WHEN** the user runs `scripts/uninstall.sh --purge` and confirms removal
- **THEN** the script removes binaries, `.desktop` files, runtimes, models, config, and state directories while leaving `final/` and all exported audiobooks untouched

### Requirement: Resource Monitoring and Redacted JSONL Logging
The system MUST monitor active worker CPU, RAM RSS, and GPU VRAM without importing ML frameworks in the UI process, and MUST write rotating structured JSONL logs (`~/.local/state/read-aloud-v2/logs/app.jsonl`) that redact book text content, credentials, and personal file paths.

#### Scenario: Logging synthesis errors without leaking book text
- **WHEN** a synthesis or validation error occurs during a job
- **THEN** the logger writes a structured JSONL entry containing job ULID, engine ID, chunk index, and error class while omitting raw book text and sensitive tokens
