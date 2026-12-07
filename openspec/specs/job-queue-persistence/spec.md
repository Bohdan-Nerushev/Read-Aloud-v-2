# job-queue-persistence Specification

## Purpose

Defines the synthesis job queue, isolated ULID workspaces, SQLite WAL state persistence, crash recovery, user lifecycle controls, and atomic MP3/WAV audio export.

## Requirements

### Requirement: Unique ULID Job Identity and Isolated Workspace
The system MUST assign every created job a globally unique ULID and store its chunked text, intermediate audio chunks, and metadata inside a dedicated directory under the XDG state jobs root (`~/.local/state/read-aloud-v2/jobs/<ulid>/`) so repeated imports of the same filename never collide.

#### Scenario: Importing the same TXT filename twice
- **WHEN** the user enqueues `book.txt` twice with the same or different TTS engines
- **THEN** the system creates two distinct ULID job identifiers and two separate workspace directories with independent chunk files and progress tracking

### Requirement: Durable State Persistence in SQLite WAL
The system MUST persist job metadata, bound engine settings, queue order, chunk completion states, and global pause state in an SQLite database configured in WAL mode, writing intermediate audio files atomically via `.tmp`, `fsync`, and rename.

#### Scenario: Persisting chunk progress during synthesis
- **WHEN** a chunk completes synthesis and post-processing
- **THEN** the system atomically renames the `.tmp` chunk audio to its final path and commits the chunk's `DONE` status in SQLite WAL before advancing

### Requirement: Queue Ordering, Pause, Resume, and Global Control
The system MUST support reordering pending jobs in the queue, pausing and resuming individual jobs, and globally pausing and resuming all queue processing without losing completed chunk progress.

#### Scenario: Reordering queued jobs before execution
- **WHEN** the user moves a `QUEUED` job ahead of another `QUEUED` job
- **THEN** the system persists the new order in SQLite and processes jobs in the updated sequence

#### Scenario: Global pause and resume
- **WHEN** the user activates global pause while a job is `RUNNING`
- **THEN** the active job pauses cleanly, local model workers terminate to free RAM/VRAM, no next job starts until global resume is triggered, and resuming continues from the first incomplete chunk

### Requirement: Job Cancellation with Confirmation and Safe Cleanup
The system MUST require explicit user confirmation before cancelling a job, stop active workers, verify the workspace path lies inside the managed jobs root, and delete all intermediate chunk files and the job workspace directory.

#### Scenario: Confirming job cancellation
- **WHEN** the user clicks Cancel on a job and confirms deletion in the confirmation dialog
- **THEN** the system transitions the job through `CANCELLING` to `CANCELLED`, terminates active workers, verifies path confinement within the jobs root, and deletes the job's workspace directory and intermediate files

#### Scenario: Aborting cancellation in the confirmation dialog
- **WHEN** the user clicks Cancel on a job and dismisses the confirmation dialog
- **THEN** the job retains its prior status and no intermediate files are deleted

### Requirement: Crash Recovery on Application Restart
The system MUST reconcile persisted jobs on startup by transitioning interrupted `RUNNING` or `POST_PROCESSING` jobs to `PAUSED`, resetting `RUNNING` chunks to `PENDING`, removing leftover `*.tmp` files, and verifying each `DONE` chunk exists with non-zero size on disk.

#### Scenario: Recovering after an abrupt process termination
- **WHEN** the application is terminated mid-job (e.g., `SIGKILL`) after 4 of 10 chunks are complete and then restarted
- **THEN** the job appears in the queue as `PAUSED` with 4 of 10 chunks preserved, leftover `.tmp` files are deleted, and clicking Resume synthesizes only chunks 5 through 10

### Requirement: Audio Export to MP3 or WAV with Output Renaming
The system MUST assemble completed chunks using `ffmpeg`/`ffprobe` and Python's standard `wave` module (without `pydub`), exporting to MP3 (default, `libmp3lame` 128k mono) or WAV (`pcm_s16le`), supporting custom output filenames and a selectable output directory defaulting to `final/`, with atomic writes and collision-safe `_1`/`_2` suffixes.

#### Scenario: Exporting completed audiobook with default settings
- **WHEN** all chunks of a job finish with default export settings
- **THEN** the system concatenates chunks with sentence and paragraph pauses via `ffmpeg`, validates the output with `ffprobe`, and atomically writes `<output_name>.mp3` into `final/` without silently overwriting existing files
