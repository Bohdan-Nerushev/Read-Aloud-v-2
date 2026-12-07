# tts-engine-pipelines Specification

## Purpose

Defines the Open/Closed TTS plugin architecture, single-active-engine orchestration, isolated per-engine execution pipelines, GPU memory protection, and guaranteed zero RAM/VRAM retention.

## Requirements

### Requirement: Open/Closed TTS Engine Extensibility
The system MUST discover and integrate TTS engines through a uniform plugin contract and registry so that adding a new TTS engine requires zero modifications to domain models, queue orchestration, or existing engine implementations.

#### Scenario: Registering a fourth TTS engine plugin
- **WHEN** a new TTS engine plugin and its settings panel are registered through the engine registry
- **THEN** the engine appears in the engine selector, validates its configuration, and executes jobs through the existing queue orchestrator without editing core or existing engine modules

### Requirement: Single Active TTS Engine and Per-Job Binding
The system MUST bind the selected TTS engine and its immutable settings snapshot to each job at enqueue time, and MUST ensure that at most one TTS engine is active at any moment by shutting down the previous engine before starting a job that uses a different engine.

#### Scenario: Switching engines between consecutive queued jobs
- **WHEN** Job A (bound to Chatterbox) completes or pauses and Job B (bound to Piper) becomes next in the queue
- **THEN** the system fully terminates the Chatterbox worker process and verifies zero retained RAM/VRAM before starting the Piper worker pool for Job B

### Requirement: Isolated Per-Engine Python Runtimes
The system MUST run the main application and Edge TTS on Python 3.15.2, Piper TTS (`piper-tts 1.9.0` with `onnxruntime 1.32.0`) inside an isolated Python 3.14 subprocess virtual environment, and Chatterbox TTS (`chatterbox-tts 0.1.7`) inside an isolated Python 3.12 subprocess virtual environment.

#### Scenario: Launching a local TTS engine from the Python 3.15.2 host
- **WHEN** a Piper or Chatterbox job begins execution
- **THEN** the host launches the engine's dedicated child OS process using that engine's isolated virtual environment interpreter and communicates over structured IPC

### Requirement: Piper TTS Parallel Synthesis Pipeline
The system MUST execute Piper TTS synthesis inside a `ProcessPoolExecutor` of 2 to 4 worker processes with bounded ONNX thread counts per worker, performing parallel chunk synthesis and parallel CPU audio post-processing.

#### Scenario: Synthesizing chunks with Piper TTS
- **WHEN** a Piper job with multiple chunks starts with configured worker count between 2 and 4
- **THEN** each worker loads the selected ONNX voice once for the job, enforces ONNX intra/inter-op thread limits, generates WAV chunks in parallel, and passes completed chunks to parallel CPU post-processing

### Requirement: Chatterbox TTS Single GPU Worker and 23 Supported Languages
The system MUST execute Chatterbox TTS in a single isolated GPU worker process protected by a Single-GPU-Slot lock, configuring expandable CUDA segments and inference-only execution, supporting all 23 Chatterbox Multilingual languages (`ar`, `da`, `de`, `el`, `en`, `es`, `fi`, `fr`, `he`, `hi`, `it`, `ja`, `ko`, `ms`, `nl`, `no`, `pl`, `pt`, `ru`, `sv`, `sw`, `tr`, `zh`), while running CPU post-processing and FFmpeg in parallel with synthesis.

#### Scenario: Preventing concurrent GPU model allocation
- **WHEN** Chatterbox GPU synthesis is active
- **THEN** the Single-GPU-Slot lock MUST prevent any other GPU-backed worker (including Piper CUDA) from starting until the GPU worker exits and releases VRAM

#### Scenario: Sequential GPU synthesis with parallel CPU post-processing
- **WHEN** the Chatterbox GPU worker finishes synthesizing a chunk
- **THEN** the worker immediately begins synthesizing the next chunk while a parallel CPU worker validates, pads, and processes the completed chunk

### Requirement: Chatterbox CUDA Out-Of-Memory Handling and Fallback
The system MUST catch CUDA Out-Of-Memory failures in the Chatterbox worker, immediately terminate the GPU worker to release all VRAM, transition the job to `PAUSED`, and present a 1-click fallback to Chatterbox CPU or engine switching.

#### Scenario: Recovering cleanly from CUDA OOM
- **WHEN** Chatterbox encounters a CUDA Out-Of-Memory error during chunk synthesis
- **THEN** the system terminates the GPU worker process, verifies 0 MiB VRAM remains allocated, sets the job status to `PAUSED` with an OOM notice, and offers 1-click actions to resume on Chatterbox CPU or switch to another engine

### Requirement: Edge TTS Asyncio Pipeline with Configurable Concurrency
The system MUST execute Edge TTS inside a dedicated background `asyncio` event loop gated by an `asyncio.Semaphore` configurable from 1 to 5 (default 3) with request jitter, fatal vs transient error classification, exponential backoff on rate limits, and CPU post-processing via `run_in_executor`.

#### Scenario: Running Edge TTS with default and custom concurrency
- **WHEN** the user configures Edge TTS concurrency to any integer from 1 to 5 (default 3) and starts a job
- **THEN** at most that many concurrent synthesis coroutines run simultaneously, completed chunks are post-processed via `run_in_executor`, and transient `429`/timeout errors trigger backoff without crashing the job

#### Scenario: Failing fast on Edge TTS 403 authentication error
- **WHEN** Edge TTS receives an HTTP 403 error from the service
- **THEN** the system classifies the error as fatal, stops retrying, transitions the job to `FAILED`, and informs the user to update `edge-tts`

### Requirement: Guaranteed Zero RAM and VRAM Retention on Stop
The system MUST run every local TTS model exclusively in ephemeral child OS processes and terminate the entire worker process group within a 3-second shutdown budget (graceful IPC -> `SIGTERM` -> `SIGKILL` process group -> `waitpid`) upon job completion, pause, cancellation, engine switch, manual unload, or application exit, returning 100% of worker RAM and GPU VRAM to the OS.

#### Scenario: Releasing all resources after job completion or pause
- **WHEN** a local Piper or Chatterbox job completes, is paused, is cancelled, or the user triggers manual model unload
- **THEN** all child TTS and FFmpeg worker PIDs exit within 3 seconds, the local model status transitions to `not active`, and reported worker RAM and VRAM return to 0.0 MB and 0 MiB
