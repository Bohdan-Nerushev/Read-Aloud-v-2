# desktop-ui-studio Specification

## Purpose

Defines the PySide6 Dark Audio Workstation desktop interface, pluggable engine settings panels, local model status and metrics dialog, queue controls, hybrid weight management, and headless UI verification.

## Requirements

### Requirement: Single Dark Audio Workstation Visual Theme
The system MUST present a single unified Dark Audio Workstation desktop theme built with deep graphite surfaces, high-contrast typography with tabular numerals for progress and memory metrics, semantic status colors, visible keyboard focus rings, and zero unescaped Qt button mnemonics.

#### Scenario: Rendering the main window at desktop and compact sizes
- **WHEN** the main window renders at `1280x800` and compact `900x650` viewports
- **THEN** all labels, combo boxes, queue cards, and pinned footer actions remain legible without horizontal clipping, text overlap, or unreadable spinbox arrows

### Requirement: Pluggable Engine Selector and Engine-Specific Settings Panels
The system MUST provide a dedicated TTS engine selector and separate engine-specific settings panels registered via an extensible panel registry, displaying each engine's validated parameters without exposing chunk-size overrides.

#### Scenario: Switching between Piper, Chatterbox, and Edge settings panels
- **WHEN** the user selects Piper, Chatterbox, or Edge TTS in the engine selector
- **THEN** the settings panel switches to that engine's controls (Piper: voice, worker count 2–4, ONNX threads, speed/noise; Chatterbox: 23-language selector, device, exaggeration/cfg/reference audio; Edge: voice, concurrency 1–5 defaulting to 3, rate/pitch/volume)

### Requirement: Local Model Status Indicator and Detailed Metrics Dialog
The system MUST display an `active` or `not active` status indicator for local TTS models and open a detailed metrics dialog showing live RAM usage, GPU VRAM usage, compute device, active worker count, uptime, idle policy, and a manual `Unload Model & Free Memory` action.

#### Scenario: Inspecting and manually unloading an active local model
- **WHEN** a local model is active and the user opens the metrics dialog and clicks `Unload Model & Free Memory`
- **THEN** the dialog displays live worker RAM/VRAM metrics before unload, terminates worker processes upon click, and updates both the dialog and status indicator to `not active` with `0.0 MB` RAM and `0 MiB` VRAM

### Requirement: Hybrid Local Model Weights Management in UI
The system MUST allow the user to either download local model weights/voices directly from the UI with live progress reporting or select an existing local directory containing pre-downloaded weights.

#### Scenario: Downloading a voice or selecting a local weights directory
- **WHEN** a required local voice or model checkpoint is missing
- **THEN** the engine settings panel provides both a Download action with progress feedback and a Browse Local Directory action, validating the resulting files before enabling job enqueueing

### Requirement: File Display, Output Directory Selection, and Queue Controls
The system MUST display the active imported file, allow renaming the output file and choosing the output directory (defaulting to `final/`), and render a job queue where each job card displays its bound engine badge, progress bar, per-job Pause/Resume and Cancel buttons, reorder controls, and global Pause/Resume controls.

#### Scenario: Controlling queue execution without blocking the UI thread
- **WHEN** synthesis is running in background workers and the user scrolls the queue, opens the metrics dialog, or clicks Pause
- **THEN** the UI remains responsive on the main Qt thread with event-loop timer jitter under 50 ms and receives state updates asynchronously via queued signals

### Requirement: Headless PySide6 Visual and Geometry Verification
The system MUST include automated headless UI verification using `QT_QPA_PLATFORM=offscreen` and `widget.grab().save(...)` to validate layout geometry, widget non-overlap, font-metrics text elision, responsive viewports, and visual screenshot regressions.

#### Scenario: Running headless UI verification suite
- **WHEN** the headless UI test suite runs under `QT_QPA_PLATFORM=offscreen`
- **THEN** it renders the main window and dialogs at `1280x800` and `900x650`, asserts zero clipping or overlap, captures PNG screenshots, and fails if visual diff exceeds the 0.5% threshold
