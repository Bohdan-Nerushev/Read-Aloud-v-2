# Graph Report - Read-Aloud-v-2  (2026-12-07)

## Corpus Check
- 49 files · ~12,054 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 5, .toml 1)

## Summary
- 360 nodes · 518 edges · 42 communities (16 shown, 26 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 52 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `af2ad6d5`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- read-aloud-v-2
- ADDED Requirements
- README.md
- ADDED Requirements
- ADDED Requirements
- 2. Domain Layer, Validation & Fixed TextChunker
- Decisions
- Requirement: Fixed Sentence-Preserving Text Chunking
- validate_and_read_txt
- ADDED Requirements
- chunker.py
- Tasks
- Proposal
- jsonl_logger.py
- TtsEnginePlugin
- xdg.py
- XdgPaths

## God Nodes (most connected - your core abstractions)
1. `JobRepositoryPort` - 19 edges
2. `2. Domain Layer, Validation & Fixed TextChunker` - 19 edges
3. `validate_and_read_txt()` - 14 edges
4. `TextChunker` - 12 edges
5. `ValidationError` - 12 edges
6. `Chunk` - 12 edges
7. `XdgPaths` - 12 edges
8. `TtsPipeline` - 11 edges
9. `TtsEnginePlugin` - 11 edges
10. `SingleInstanceLock` - 11 edges

## Surprising Connections (you probably didn't know these)
- `2. Domain Layer, Validation & Fixed TextChunker` --references--> `TextChunker`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/domain/chunker.py
- `2. Domain Layer, Validation & Fixed TextChunker` --references--> `ValidationError`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/domain/errors.py
- `2. Domain Layer, Validation & Fixed TextChunker` --references--> `TransientError`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/domain/errors.py
- `2. Domain Layer, Validation & Fixed TextChunker` --references--> `FatalError`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/domain/errors.py
- `2. Domain Layer, Validation & Fixed TextChunker` --references--> `OomError`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/domain/errors.py

## Import Cycles
- None detected.

## Communities (42 total, 26 thin omitted)

### Community 0 - "read-aloud-v-2"
Cohesion: 0.50
Nodes (5): poetry-core (>=2.0.0,<3.0.0), PySide6 (>=6.12.1,<7.0.0), E-book Loading & TTS Text Extraction, OpenSpec Config (spec-driven), read-aloud-v-2

### Community 1 - "ADDED Requirements"
Cohesion: 0.09
Nodes (21): ADDED Requirements, Purpose, Requirement: Chatterbox CUDA Out-Of-Memory Handling and Fallback, Requirement: Chatterbox TTS Single GPU Worker and 23 Supported Languages, Requirement: Edge TTS Asyncio Pipeline with Configurable Concurrency, Requirement: Guaranteed Zero RAM and VRAM Retention on Stop, Requirement: Isolated Per-Engine Python Runtimes, Requirement: Open/Closed TTS Engine Extensibility (+13 more)

### Community 3 - "ADDED Requirements"
Cohesion: 0.11
Nodes (17): ADDED Requirements, Purpose, Requirement: Audio Export to MP3 or WAV with Output Renaming, Requirement: Crash Recovery on Application Restart, Requirement: Durable State Persistence in SQLite WAL, Requirement: Job Cancellation with Confirmation and Safe Cleanup, Requirement: Queue Ordering, Pause, Resume, and Global Control, Requirement: Unique ULID Job Identity and Isolated Workspace (+9 more)

### Community 4 - "ADDED Requirements"
Cohesion: 0.12
Nodes (15): ADDED Requirements, Purpose, Requirement: File Display, Output Directory Selection, and Queue Controls, Requirement: Headless PySide6 Visual and Geometry Verification, Requirement: Hybrid Local Model Weights Management in UI, Requirement: Local Model Status Indicator and Detailed Metrics Dialog, Requirement: Pluggable Engine Selector and Engine-Specific Settings Panels, Requirement: Single Dark Audio Workstation Visual Theme (+7 more)

### Community 5 - "2. Domain Layer, Validation & Fixed TextChunker"
Cohesion: 0.06
Nodes (16): 2. Domain Layer, Validation & Fixed TextChunker, AppConfig, ExportConfig, ExportFormat, Chunk, ChunkStatus, EngineSnapshot, Job (+8 more)

### Community 6 - "Decisions"
Cohesion: 0.13
Nodes (14): 1. Python Runtime Split (Verified 2026-12-07), 2. Hexagonal Architecture & Package Layout, 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration, 4. Engine-Specific Pipelines, 5. Ephemeral OS Processes & Guaranteed Zero RAM/VRAM Release, 6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export, 7. UI Design Contract: Dark Audio Workstation, 8. Ubuntu XDG Packaging & Hybrid Weight Management (+6 more)

### Community 7 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): ADDED Requirements, Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 8 - "validate_and_read_txt"
Cohesion: 0.11
Nodes (16): FatalError, ReadAloudError, StorageError, TransientError, ValidationError, _decode_utf8_or_cp1251(), _reject_binary_bytes(), validate_and_read_txt() (+8 more)

### Community 9 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Scenario: Launching a second application instance (+5 more)

### Community 10 - "chunker.py"
Cohesion: 0.11
Nodes (13): _extract_preceding_token(), _find_clause_split(), _find_word_split(), _next_non_space_index(), _should_keep_together(), _split_oversized_sentence(), _split_sentences(), TextChunker (+5 more)

### Community 11 - "Tasks"
Cohesion: 0.20
Nodes (8): 1. Project Scaffold, Dependencies & XDG Foundations, 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export, 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines, 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager, 6. Ubuntu XDG Lifecycle Scripts & Documentation, 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification, Tasks, OomError

### Community 12 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 13 - "jsonl_logger.py"
Cohesion: 0.11
Nodes (6): configure_jsonl_logger(), redact_string(), redact_value(), RedactingJsonlFormatter, test_jsonl_logger_redacts_book_text_secrets_and_home_paths(), test_jsonl_logger_rotates_on_max_bytes()

### Community 14 - "TtsEnginePlugin"
Cohesion: 0.10
Nodes (3): AudioProcessorPort, TtsEnginePlugin, TtsPipeline

### Community 15 - "xdg.py"
Cohesion: 0.15
Nodes (3): InstanceAlreadyRunningError, SingleInstanceLock, test_single_instance_lock_rejects_duplicate_and_releases()

### Community 16 - "XdgPaths"
Cohesion: 0.28
Nodes (3): _env_path(), XdgPaths, test_xdg_paths_default_and_custom_env()

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 183 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **26 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `2. Domain Layer, Validation & Fixed TextChunker` connect `2. Domain Layer, Validation & Fixed TextChunker` to `validate_and_read_txt`, `chunker.py`, `Tasks`, `TtsEnginePlugin`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `JobRepositoryPort` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Chunk`) actually correct?**
  _`JobRepositoryPort` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `JobRepositoryPort` connect `2. Domain Layer, Validation & Fixed TextChunker` to `TtsEnginePlugin`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `2. Domain Layer, Validation & Fixed TextChunker` (e.g. with `TextChunker` and `AppConfig`) actually correct?**
  _`2. Domain Layer, Validation & Fixed TextChunker` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._