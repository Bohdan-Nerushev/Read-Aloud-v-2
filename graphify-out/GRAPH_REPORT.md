# Graph Report - Read-Aloud-v-2  (2026-12-07)

## Corpus Check
- 105 files · ~43,318 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 5, .toml 1, .qss 1)

## Summary
- 1365 nodes · 3383 edges · 86 communities (48 shown, 38 thin omitted)
- Extraction: 82% EXTRACTED · 18% INFERRED · 0% AMBIGUOUS · INFERRED: 600 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c463ce14`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- read-aloud-v-2
- ADDED Requirements
- Read-Aloud v2
- ADDED Requirements
- ADDED Requirements
- ValidationError
- Decisions
- Requirement: Fixed Sentence-Preserving Text Chunking
- validate_and_read_txt
- ADDED Requirements
- chunker.py
- SqliteJobRepository
- Proposal
- jsonl_logger.py
- JobOrchestrator
- xdg.py
- XdgPaths
- edge/pipeline.py
- PiperPlugin
- main_window.py
- ffmpeg_processor.py
- AppPresenter
- JobStatus
- SubprocessWorkerHost
- MainWindow
- EngineSnapshot
- EngineSettingsRegistry
- test_worker_host_and_registry.py
- FatalError
- test_orchestrator.py
- test_e2e_workflows.py
- HybridWeightsWidget
- _RecordingPlugin
- ChatterboxPipeline
- install.sh
- test_tts_adapter_contract.py
- test_main_window_headless.py
- _FourthMockPipeline
- EngineSettingsPanel
- ChatterboxPlugin
- resource_monitor.py
- update.sh
- test_widgets_and_theme.py
- _FourthMockPlugin
- ChatterboxSettingsPanel
- JobCardWidget
- OomBanner
- test_architecture_boundaries.py
- ExportConfig
- 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager
- main.py
- uninstall.sh
- 2. Domain Layer, Validation & Fixed TextChunker
- Job
- redact_value
- test_engine_panels.py
- test_lifecycle_scripts.py
- TtsEnginePlugin
- TextChunker
- TtsPipeline
- piper/worker.py
- .__init__
- ValidatedTextLike
- AGENT.md
- ExportFormat
- test_edge_403_fatal_fails_fast_with_upgrade_hint

## God Nodes (most connected - your core abstractions)
1. `Job` - 69 edges
2. `Chunk` - 61 edges
3. `MainWindow` - 52 edges
4. `ValidationError` - 45 edges
5. `JobStatus` - 44 edges
6. `AppPresenter` - 39 edges
7. `JobOrchestrator` - 38 edges
8. `RuntimeMetrics` - 38 edges
9. `JobRepositoryPort` - 35 edges
10. `SqliteJobRepository` - 34 edges

## Surprising Connections (you probably didn't know these)
- `9. Verification & Testing Architecture` --references--> `TextChunker`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/domain/chunker.py
- `Risks / Trade-offs` --references--> `RecoveryService`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/application/recovery_service.py
- `4. Engine-Specific Pipelines` --references--> `OomError`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/domain/errors.py
- `Core Invariants` --references--> `JobOrchestrator`  [INFERRED]
  AGENT.md → src/read_aloud/application/orchestrator.py
- `3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration` --references--> `JobOrchestrator`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/application/orchestrator.py

## Import Cycles
- None detected.

## Communities (86 total, 38 thin omitted)

### Community 0 - "read-aloud-v-2"
Cohesion: 0.50
Nodes (5): poetry-core (>=2.0.0,<3.0.0), PySide6 (>=6.12.1,<7.0.0), E-book Loading & TTS Text Extraction, OpenSpec Config (spec-driven), read-aloud-v-2

### Community 1 - "ADDED Requirements"
Cohesion: 0.09
Nodes (21): ADDED Requirements, Purpose, Requirement: Chatterbox CUDA Out-Of-Memory Handling and Fallback, Requirement: Chatterbox TTS Single GPU Worker and 23 Supported Languages, Requirement: Edge TTS Asyncio Pipeline with Configurable Concurrency, Requirement: Guaranteed Zero RAM and VRAM Retention on Stop, Requirement: Isolated Per-Engine Python Runtimes, Requirement: Open/Closed TTS Engine Extensibility (+13 more)

### Community 2 - "Read-Aloud v2"
Cohesion: 0.20
Nodes (9): Development & Testing, Hybrid Local Model Weights Setup, Installation (User-Local Ubuntu XDG), Python 3.15.2 / 3.14 / 3.12 Runtime Split, Read-Aloud v2, System Requirements (Ubuntu), Uninstalling, Updating (+1 more)

### Community 3 - "ADDED Requirements"
Cohesion: 0.11
Nodes (17): ADDED Requirements, Purpose, Requirement: Audio Export to MP3 or WAV with Output Renaming, Requirement: Crash Recovery on Application Restart, Requirement: Durable State Persistence in SQLite WAL, Requirement: Job Cancellation with Confirmation and Safe Cleanup, Requirement: Queue Ordering, Pause, Resume, and Global Control, Requirement: Unique ULID Job Identity and Isolated Workspace (+9 more)

### Community 4 - "ADDED Requirements"
Cohesion: 0.12
Nodes (15): ADDED Requirements, Purpose, Requirement: File Display, Output Directory Selection, and Queue Controls, Requirement: Headless PySide6 Visual and Geometry Verification, Requirement: Hybrid Local Model Weights Management in UI, Requirement: Local Model Status Indicator and Detailed Metrics Dialog, Requirement: Pluggable Engine Selector and Engine-Specific Settings Panels, Requirement: Single Dark Audio Workstation Visual Theme (+7 more)

### Community 5 - "ValidationError"
Cohesion: 0.16
Nodes (3): ControlJobUseCase, ValidationError, test_control_job_pause_resume_retry_cancel_and_global_pause()

### Community 6 - "Decisions"
Cohesion: 0.17
Nodes (11): 1. Python Runtime Split (Verified 2026-12-07), 2. Hexagonal Architecture & Package Layout, 4. Engine-Specific Pipelines, 5. Ephemeral OS Processes & Guaranteed Zero RAM/VRAM Release, 8. Ubuntu XDG Packaging & Hybrid Weight Management, 9. Verification & Testing Architecture, Context, Decisions (+3 more)

### Community 7 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): ADDED Requirements, Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 8 - "validate_and_read_txt"
Cohesion: 0.18
Nodes (11): _decode_utf8_or_cp1251(), _reject_binary_bytes(), validate_and_read_txt(), ValidatedText, test_rejects_binary_nul_control_and_undecodable_bytes(), test_rejects_empty_and_whitespace_only_files(), test_rejects_missing_and_directory_paths(), test_rejects_unreadable_file() (+3 more)

### Community 9 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Scenario: Launching a second application instance (+5 more)

### Community 10 - "chunker.py"
Cohesion: 0.19
Nodes (7): _extract_preceding_token(), _find_clause_split(), _find_word_split(), _next_non_space_index(), _should_keep_together(), _split_oversized_sentence(), _split_sentences()

### Community 11 - "SqliteJobRepository"
Cohesion: 0.07
Nodes (18): StorageError, Chunk, ChunkStatus, _row_to_chunk(), SqliteJobRepository, _utc_now_iso(), atomic_write_bytes(), atomic_write_text() (+10 more)

### Community 12 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 13 - "jsonl_logger.py"
Cohesion: 0.17
Nodes (4): configure_jsonl_logger(), RedactingJsonlFormatter, test_jsonl_logger_redacts_book_text_secrets_and_home_paths(), test_jsonl_logger_rotates_on_max_bytes()

### Community 15 - "xdg.py"
Cohesion: 0.20
Nodes (6): InstanceAlreadyRunningError, _env_path(), SingleInstanceLock, main(), test_e2e_main_bootstrap_container_and_duplicate_instance_exit(), test_single_instance_lock_rejects_duplicate_and_releases()

### Community 26 - "edge/pipeline.py"
Cohesion: 0.07
Nodes (9): TransientError, classify_edge_error(), EdgePipeline, _run_all(), _task(), _extract_http_status(), _extract_retry_after(), EdgePlugin (+1 more)

### Community 32 - "ffmpeg_processor.py"
Cohesion: 0.09
Nodes (16): _append_silence_wav_atomic(), _compute_pcm_rms(), FfmpegAudioProcessor, _fsync_file(), _resolve_collision_safe_path(), _sanitize_stem(), _emit(), _ensure_perth_watermarker() (+8 more)

### Community 34 - "AppPresenter"
Cohesion: 0.06
Nodes (6): RuntimeMetrics, AppPresenter, ModelStatusPill, test_ui_event_loop_jitter_under_50ms_during_background_queued_updates(), background_emitter(), test_event_bus_subscribe_wildcard_and_unsubscribe()

### Community 35 - "JobStatus"
Cohesion: 0.12
Nodes (9): Hexagonal Architecture Overview, EventBus, RecoveryService, WorkspacePort, EnqueueJobUseCase, JobStatus, JobRepositoryPort, _sample_job() (+1 more)

### Community 42 - "SubprocessWorkerHost"
Cohesion: 0.13
Nodes (6): FatalError, _any_pid_alive(), _is_pid_alive(), SubprocessWorkerHost, test_worker_host_graceful_shutdown_and_resource_monitor(), test_worker_host_sigkill_kills_stubborn_process_group_within_3s()

### Community 43 - "MainWindow"
Cohesion: 0.10
Nodes (4): MainWindow, test_dynamic_panel_switching_and_ocp_fourth_mock_engine_registration(), __init__(), _populate_demo_state()

### Community 44 - "EngineSnapshot"
Cohesion: 0.15
Nodes (5): ImportedText, EngineSnapshot, _row_to_job(), test_import_enqueue_snapshot_immutability_and_reorder(), test_recovery_service_reconciles_mid_job_crash_and_tmp_files()

### Community 45 - "EngineSettingsRegistry"
Cohesion: 0.14
Nodes (3): create_default_registry(), EngineSettingsRegistry, RegisteredEnginePanel

### Community 46 - "test_worker_host_and_registry.py"
Cohesion: 0.17
Nodes (5): 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration, 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines, EngineRegistry, create_engine_registry(), test_engine_registry_register_and_entry_points_discovery()

### Community 48 - "test_orchestrator.py"
Cohesion: 0.12
Nodes (9): _FakeAudioProcessor, _FakeEventBus, _FakeMonitor, _FakeRepo, _make_job(), test_manual_unload_and_oom_pause_event(), test_pause_resume_reuses_completed_chunks_and_cancel_cleans_workspace(), _on_chunk() (+1 more)

### Community 49 - "test_e2e_workflows.py"
Cohesion: 0.10
Nodes (9): _ffprobe_info(), _generate_sine_wav_bytes(), _make_stack(), test_e2e_chatterbox_cuda_oom_clean_kill_and_one_click_cpu_fallback(), test_e2e_edge_429_recovery_and_403_fail_fast_with_upgrade_hint(), test_e2e_pause_resume_reorder_and_confirmed_cancel_deletes_workspace(), test_e2e_sigkill_crash_recovery_reuses_completed_chunks_only(), test_e2e_utf8_and_cp1251_export_mp3_wav_and_collision_suffix() (+1 more)

### Community 50 - "HybridWeightsWidget"
Cohesion: 0.10
Nodes (3): PiperSettingsPanel, _default_validator(), HybridWeightsWidget

### Community 52 - "ChatterboxPipeline"
Cohesion: 0.15
Nodes (4): OomError, ReadAloudError, ChatterboxPipeline, _raise_oom()

### Community 53 - "install.sh"
Cohesion: 0.29
Nodes (17): check_dependencies(), check_python_minor(), err(), find_python312(), find_python314(), find_python315(), install_launcher_and_desktop(), install_release_files() (+9 more)

### Community 54 - "test_tts_adapter_contract.py"
Cohesion: 0.17
Nodes (7): SingleGpuSlotLock, test_chatterbox_languages_and_cuda_oom_clean_kill(), test_edge_429_backoff_and_semaphore_concurrency(), test_edge_429_exhausted_raises_transient_error(), test_tts_adapter_contract(), _write_mock_subprocess_worker(), test_single_gpu_slot_lock_enforces_exclusivity()

### Community 55 - "test_main_window_headless.py"
Cohesion: 0.31
Nodes (4): _assert_siblings_non_overlapping(), _image_diff_percent(), test_dialogs_render_cleanly_without_overlap(), test_main_window_layout_geometry_no_clipping_and_visual_regression()

### Community 57 - "EngineSettingsPanel"
Cohesion: 0.10
Nodes (3): EngineSettingsPanel, EdgeSettingsPanel, _validate_piper_weights()

### Community 59 - "resource_monitor.py"
Cohesion: 0.27
Nodes (3): _collect_alive_tree_pids(), _query_vram_nvidia_smi(), _query_vram_pynvml()

### Community 61 - "update.sh"
Cohesion: 0.42
Nodes (11): acquire_lock(), atomic_swap_current(), err(), find_python315(), log(), main(), read_version(), rollback() (+3 more)

### Community 62 - "test_widgets_and_theme.py"
Cohesion: 0.17
Nodes (5): load_dark_workstation_qss(), test_dark_workstation_qss_tokens_fonts_spinbox_and_focus_ring(), test_hybrid_weights_widget_download_and_local_dir_validation(), test_metrics_dialog_escaped_ampersand_and_live_unload(), test_model_status_pill_reflects_active_and_inactive_metrics()

### Community 63 - "_FourthMockPlugin"
Cohesion: 0.12
Nodes (3): _FourthMockPipeline, _FourthMockPlugin, _MockEdgeCommunicate

### Community 67 - "test_architecture_boundaries.py"
Cohesion: 0.24
Nodes (5): AppConfig, _iter_imported_modules(), test_domain_and_application_have_zero_ui_or_tts_sdk_imports(), test_domain_configs_lock_chunk_bounds_without_override(), test_job_status_contains_all_required_states()

### Community 68 - "ExportConfig"
Cohesion: 0.12
Nodes (9): ExportConfig, AudioProcessorPort, _assert_no_surviving_children(), _generate_sine_wav_bytes(), _make_orchestrator(), test_gpu_vram_zero_mib_after_worker_shutdown(), test_sequential_chatterbox_gpu_to_piper_cpu_to_edge_switching_and_rss_delta(), test_zero_surviving_children_across_completion_pause_cancel_and_manual_unload() (+1 more)

### Community 69 - "5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager"
Cohesion: 0.15
Nodes (4): 7. UI Design Contract: Dark Audio Workstation, 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager, CancelJobDialog, LocalModelMetricsDialog

### Community 70 - "main.py"
Cohesion: 0.15
Nodes (6): QueueService, ImportTxtUseCase, ReorderQueueUseCase, ResourceMonitor, AppContainer, build_container()

### Community 71 - "uninstall.sh"
Cohesion: 0.50
Nodes (7): check_not_running(), confirm_purge(), err(), log(), main(), uninstall.sh script, usage()

### Community 72 - "2. Domain Layer, Validation & Fixed TextChunker"
Cohesion: 0.11
Nodes (9): 6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export, 1. Project Scaffold, Dependencies & XDG Foundations, 2. Domain Layer, Validation & Fixed TextChunker, 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export, 6. Ubuntu XDG Lifecycle Scripts & Documentation, 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification, Tasks, _chunk_file_is_valid() (+1 more)

### Community 75 - "test_engine_panels.py"
Cohesion: 0.48
Nodes (4): _assert_no_chunk_override(), test_chatterbox_panel_23_languages_no_uk_and_no_chunk_override(), test_edge_panel_concurrency_1_to_5_default_3_and_no_chunk_override(), test_piper_panel_bounds_validation_and_no_chunk_override()

### Community 76 - "test_lifecycle_scripts.py"
Cohesion: 0.30
Nodes (9): _run_script(), _sandbox_env(), test_install_dry_run_makes_no_filesystem_changes(), test_install_sandboxed_skip_venvs(), test_scripts_executable_and_valid_bash_syntax(), test_uninstall_keep_data_and_purge_preserve_final_outputs(), test_update_refuses_while_instance_lock_is_held(), test_update_rolls_back_symlink_and_state_db_on_failed_smoke_test() (+1 more)

### Community 77 - "TtsEnginePlugin"
Cohesion: 0.19
Nodes (3): _engine_binding_key(), _resolve_device_label(), TtsEnginePlugin

### Community 78 - "TextChunker"
Cohesion: 0.23
Nodes (6): TextChunker, test_chunker_bounds_are_locked_without_override(), test_multilingual_prose_preserves_sentences_and_window(), test_oversized_sentence_splits_on_clause_then_word_boundary(), test_paragraph_end_metadata_marks_each_paragraph_boundary(), test_preserves_abbreviations_decimals_dates_and_quoted_dialogue()

### Community 80 - "piper/worker.py"
Cohesion: 0.27
Nodes (6): _compute_onnx_threads(), _emit(), _init_pool_worker(), main(), _synthesize_one(), test_piper_onnx_thread_calculation_is_bounded()

### Community 83 - "AGENT.md"
Cohesion: 0.29
Nodes (5): Architecture Boundaries (Strict), Core Invariants, Python Runtime Split (Verified on PyPI 2026-12-07), Ubuntu Lifecycle Scripts & Hybrid Weights, Verification Commands

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 508 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **38 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Chunk` connect `SqliteJobRepository` to `JobStatus`, `2. Domain Layer, Validation & Fixed TextChunker`, `chunker.py`, `EngineSnapshot`, `TextChunker`, `TtsPipeline`, `FatalError`, `test_orchestrator.py`, `_RecordingPlugin`, `ChatterboxPipeline`, `test_edge_403_fatal_fails_fast_with_upgrade_hint`, `test_tts_adapter_contract.py`, `_FourthMockPipeline`, `pathlib`, `edge/pipeline.py`, `_FourthMockPlugin`?**
  _High betweenness centrality (0.081) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `Job` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Job` has 16 INFERRED edges - model-reasoned connections that need verification._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `JobCardWidget`, `AppPresenter`, `OomBanner`, `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager`, `main.py`, `Job`, `EngineSnapshot`, `EngineSettingsRegistry`, `xdg.py`, `ExportFormat`, `test_main_window_headless.py`, `EngineSettingsPanel`, `main_window.py`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Are the 26 inferred relationships involving `Chunk` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Chunk` has 26 INFERRED edges - model-reasoned connections that need verification._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._