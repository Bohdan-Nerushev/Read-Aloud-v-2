# Graph Report - Read-Aloud-v-2  (2026-12-07)

## Corpus Check
- 117 files · ~59,667 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 5, .toml 1, .qss 1)

## Summary
- 1741 nodes · 4347 edges · 110 communities (53 shown, 57 thin omitted)
- Extraction: 84% EXTRACTED · 16% INFERRED · 0% AMBIGUOUS · INFERRED: 707 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ef67342e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- read-aloud-v-2
- ADDED Requirements
- Read-Aloud v2
- ADDED Requirements
- ADDED Requirements
- ChatterboxSettingsPanel
- typing
- Requirement: Fixed Sentence-Preserving Text Chunking
- FfmpegAudioProcessor
- ADDED Requirements
- test_architecture_boundaries.py
- Job
- Proposal
- EngineSnapshot
- JobOrchestrator
- SqliteJobRepository
- JobStatus
- test_memory_and_vram.py
- test_model_downloader.py
- EdgePipeline
- test_orchestrator.py
- main_window.py
- test_lifecycle_scripts.py
- AppPresenter
- Job
- SubprocessWorkerHost
- MainWindow
- PiperSettingsPanel
- redact_value
- EngineRegistry
- FatalError
- SystemResources
- ValidationError
- HybridWeightsWidget
- Hexagonal Architecture Overview
- ChatterboxPipeline
- install.sh
- pytest
- test_tts_adapter_contract.py
- _FourthMockPipeline
- downloader.py
- ResourceMonitor
- test_startup_failure_marks_job_failed_without_spinning
- QueueListWidget
- update.sh
- TrustedModelDownloader
- XdgPaths
- RuntimeMetrics
- _RecordingPlugin
- OomBanner
- Chunk
- _FakeRepo
- JobWorkspaceManager
- PiperPlugin
- uninstall.sh
- test_main_window_headless.py
- TextChunker
- test_widgets_and_theme.py
- JobCardWidget
- chunker.py
- EdgeSettingsPanel
- SingleGpuSlotLock
- main.py
- Decisions
- LogsDialog
- EngineSettingsRegistry
- ImportTxtUseCase
- _FourthMockPlugin
- .__init__
- ElidedLabel
- _TrustedHttpsRedirectHandler
- eta.py
- .__init__
- validate_trusted_url
- test_engine_panels.py
- errors.py
- AGENT.md
- EngineRequirementsDialog
- logs.sh
- .current_engine_panel
- ._download_single_file
- ChunkStatus
- _FakeResponse

## God Nodes (most connected - your core abstractions)
1. `Job` - 76 edges
2. `MainWindow` - 58 edges
3. `Chunk` - 57 edges
4. `JobOrchestrator` - 56 edges
5. `AppPresenter` - 54 edges
6. `JobStatus` - 51 edges
7. `ValidationError` - 43 edges
8. `EngineSnapshot` - 40 edges
9. `SqliteJobRepository` - 39 edges
10. `RuntimeMetrics` - 35 edges

## Surprising Connections (you probably didn't know these)
- `Risks / Trade-offs` --references--> `RecoveryService`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/application/recovery_service.py
- `9. Verification & Testing Architecture` --references--> `TextChunker`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/domain/chunker.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `QueueListWidget`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/widgets/queue_list.py
- `2. Domain Layer, Validation & Fixed TextChunker` --references--> `AppConfig`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/domain/configs.py
- `2. Domain Layer, Validation & Fixed TextChunker` --references--> `ValidationError`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/domain/errors.py

## Import Cycles
- None detected.

## Communities (110 total, 57 thin omitted)

### Community 0 - "read-aloud-v-2"
Cohesion: 0.50
Nodes (5): poetry-core (>=2.0.0,<3.0.0), PySide6 (>=6.12.1,<7.0.0), E-book Loading & TTS Text Extraction, OpenSpec Config (spec-driven), read-aloud-v-2

### Community 1 - "ADDED Requirements"
Cohesion: 0.09
Nodes (21): ADDED Requirements, Purpose, Requirement: Chatterbox CUDA Out-Of-Memory Handling and Fallback, Requirement: Chatterbox TTS Single GPU Worker and 23 Supported Languages, Requirement: Edge TTS Asyncio Pipeline with Configurable Concurrency, Requirement: Guaranteed Zero RAM and VRAM Retention on Stop, Requirement: Isolated Per-Engine Python Runtimes, Requirement: Open/Closed TTS Engine Extensibility (+13 more)

### Community 2 - "Read-Aloud v2"
Cohesion: 0.18
Nodes (10): Development & Testing, Hybrid Local Model Weights Setup, Installation (User-Local Ubuntu XDG), Publishing a New Release Tag, Python 3.15.2 / 3.14 / 3.12 Runtime Split, Read-Aloud v2, System Requirements (Ubuntu), Uninstalling (+2 more)

### Community 3 - "ADDED Requirements"
Cohesion: 0.11
Nodes (17): ADDED Requirements, Purpose, Requirement: Audio Export to MP3 or WAV with Output Renaming, Requirement: Crash Recovery on Application Restart, Requirement: Durable State Persistence in SQLite WAL, Requirement: Job Cancellation with Confirmation and Safe Cleanup, Requirement: Queue Ordering, Pause, Resume, and Global Control, Requirement: Unique ULID Job Identity and Isolated Workspace (+9 more)

### Community 4 - "ADDED Requirements"
Cohesion: 0.12
Nodes (15): ADDED Requirements, Purpose, Requirement: File Display, Output Directory Selection, and Queue Controls, Requirement: Headless PySide6 Visual and Geometry Verification, Requirement: Hybrid Local Model Weights Management in UI, Requirement: Local Model Status Indicator and Detailed Metrics Dialog, Requirement: Pluggable Engine Selector and Engine-Specific Settings Panels, Requirement: Single Dark Audio Workstation Visual Theme (+7 more)

### Community 6 - "typing"
Cohesion: 0.10
Nodes (5): language_for_edge_voice(), language_for_piper_voice(), configure_combo_box(), EngineRequirementsInfo, EngineSettingsPanel

### Community 7 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): ADDED Requirements, Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 8 - "FfmpegAudioProcessor"
Cohesion: 0.07
Nodes (23): TransientError, _append_silence_wav_atomic(), _compute_pcm_rms(), FfmpegAudioProcessor, _fsync_file(), _resolve_collision_safe_path(), _sanitize_stem(), _emit() (+15 more)

### Community 9 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Scenario: Launching a second application instance (+5 more)

### Community 10 - "test_architecture_boundaries.py"
Cohesion: 0.13
Nodes (7): AppConfig, ExportFormat, _iter_imported_modules(), test_domain_and_application_have_zero_ui_or_tts_sdk_imports(), test_domain_configs_lock_chunk_bounds_without_override(), test_job_status_contains_all_required_states(), _make_job()

### Community 12 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 13 - "EngineSnapshot"
Cohesion: 0.21
Nodes (10): _ffprobe_info(), _generate_sine_wav_bytes(), _make_stack(), test_e2e_chatterbox_cuda_oom_clean_kill_and_one_click_cpu_fallback(), test_e2e_edge_429_recovery_and_403_fail_fast_with_upgrade_hint(), test_e2e_main_bootstrap_container_and_duplicate_instance_exit(), test_e2e_pause_resume_reorder_and_confirmed_cancel_deletes_workspace(), test_e2e_sigkill_crash_recovery_reuses_completed_chunks_only() (+2 more)

### Community 15 - "SqliteJobRepository"
Cohesion: 0.13
Nodes (6): StorageError, SqliteJobRepository, _utc_now_iso(), test_job_and_chunk_crud_snapshot_and_cascade_delete(), test_queue_ordering_and_app_state_persist_across_reopen(), test_sqlite_repo_implements_port_and_enables_wal_pragmas()

### Community 16 - "JobStatus"
Cohesion: 0.15
Nodes (10): Hexagonal Architecture Overview, RecoveryService, EnqueueJobUseCase, EngineSnapshot, JobStatus, JobRepositoryPort, _row_to_job(), _sample_job() (+2 more)

### Community 23 - "test_memory_and_vram.py"
Cohesion: 0.09
Nodes (6): _assert_no_surviving_children(), _generate_sine_wav_bytes(), _make_orchestrator(), test_sequential_chatterbox_gpu_to_piper_cpu_to_edge_switching_and_rss_delta(), test_zero_surviving_children_across_completion_pause_cancel_and_manual_unload(), _write_worker_with_memory_alloc()

### Community 25 - "test_model_downloader.py"
Cohesion: 0.15
Nodes (10): build_chatterbox_manifest(), build_piper_manifest(), _FakeOpener, test_build_manifests_and_reject_invalid_piper_voice(), test_chatterbox_partial_download_fetches_only_missing_files(), test_downloader_rejects_sha256_mismatch_and_cleans_tmp(), test_downloader_skips_already_downloaded_weights_with_zero_http_requests(), test_downloader_verifies_sha256_and_writes_atomically() (+2 more)

### Community 26 - "EdgePipeline"
Cohesion: 0.06
Nodes (8): classify_edge_error(), EdgePipeline, _run_all(), _task(), _extract_http_status(), _extract_retry_after(), EdgePlugin, create_pipeline()

### Community 28 - "test_orchestrator.py"
Cohesion: 0.13
Nodes (18): _FakeAudioProcessor, _FakeEventBus, _FakeMonitor, _make_job(), _RecordingPlugin, test_background_runner_auto_starts_on_enqueue_and_wake(), _on_completed(), test_background_runner_pause_unloads_and_resume_reloads_keeping_progress() (+10 more)

### Community 32 - "test_lifecycle_scripts.py"
Cohesion: 0.08
Nodes (30): _collect_alive_tree_pids(), _query_gpu_summary_nvidia_smi(), _query_gpu_summary_pynvml(), _query_vram_nvidia_smi(), _query_vram_pynvml(), _sample_cpu_metrics(), _sample_cpu_temp_c(), _sample_disk_metrics() (+22 more)

### Community 42 - "SubprocessWorkerHost"
Cohesion: 0.14
Nodes (3): _any_pid_alive(), _is_pid_alive(), SubprocessWorkerHost

### Community 44 - "PiperSettingsPanel"
Cohesion: 0.17
Nodes (3): format_piper_voice_label(), PiperSettingsPanel, _validate_piper_weights()

### Community 45 - "redact_value"
Cohesion: 0.13
Nodes (4): configure_jsonl_logger(), redact_string(), redact_value(), RedactingJsonlFormatter

### Community 46 - "EngineRegistry"
Cohesion: 0.13
Nodes (7): 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration, 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines, _resolve_device_label(), TtsEnginePlugin, EngineRegistry, test_tts_adapter_contract(), test_engine_registry_register_and_entry_points_discovery()

### Community 48 - "SystemResources"
Cohesion: 0.16
Nodes (9): SystemResources, _format_cpu(), _format_disk(), _format_gpu(), _format_gpu_vram(), _format_ram(), _format_swap(), _format_temps() (+1 more)

### Community 49 - "ValidationError"
Cohesion: 0.18
Nodes (12): ValidationError, _decode_utf8_or_cp1251(), _reject_binary_bytes(), validate_and_read_txt(), ValidatedText, test_rejects_binary_nul_control_and_undecodable_bytes(), test_rejects_empty_and_whitespace_only_files(), test_rejects_missing_and_directory_paths() (+4 more)

### Community 51 - "Hexagonal Architecture Overview"
Cohesion: 0.10
Nodes (7): 2. Domain Layer, Validation & Fixed TextChunker, _engine_binding_key(), ExportConfig, AudioProcessorPort, ModelDownloaderPort, MonitorPort, TtsPipeline

### Community 53 - "install.sh"
Cohesion: 0.23
Nodes (23): check_dependencies(), check_python_minor(), ensure_python_runtime(), err(), find_python312(), find_python314(), find_python315(), install_launcher_and_desktop() (+15 more)

### Community 54 - "pytest"
Cohesion: 0.19
Nodes (7): EtaEstimator, _make_job(), test_default_rates_and_terminal_statuses(), test_estimate_queue_eta_sums_non_terminal_jobs(), test_mark_paused_prevents_pause_duration_from_skewing_eta(), test_record_progress_preserves_timestamp_on_zero_chunk_calls(), test_record_progress_updates_ema_and_shares_engine_rate()

### Community 55 - "test_tts_adapter_contract.py"
Cohesion: 0.12
Nodes (5): _FourthMockPipeline, test_edge_403_fatal_fails_fast_with_upgrade_hint(), test_edge_429_backoff_and_semaphore_concurrency(), test_edge_429_exhausted_raises_transient_error(), _write_mock_subprocess_worker()

### Community 58 - "ResourceMonitor"
Cohesion: 0.24
Nodes (4): ResourceMonitor, test_gpu_vram_zero_mib_after_worker_shutdown(), test_worker_host_graceful_shutdown_and_resource_monitor(), test_worker_host_sigkill_kills_stubborn_process_group_within_3s()

### Community 61 - "update.sh"
Cohesion: 0.31
Nodes (16): acquire_lock(), atomic_swap_current(), err(), find_python315(), log(), main(), normalize_tag(), prune_old_releases() (+8 more)

### Community 62 - "TrustedModelDownloader"
Cohesion: 0.19
Nodes (3): _safe_target_path(), TrustedModelDownloader, test_downloader_cancel_stops_transfer_and_cleans_tmp()

### Community 63 - "XdgPaths"
Cohesion: 0.06
Nodes (17): InstanceAlreadyRunningError, ChatterboxPlugin, _is_real_number(), _env_path(), _expand_xdg_user_dir_value(), resolve_user_desktop_dir(), SingleInstanceLock, XdgPaths (+9 more)

### Community 64 - "RuntimeMetrics"
Cohesion: 0.20
Nodes (4): RuntimeMetrics, ModelStatusPill, test_metrics_dialog_escaped_ampersand_and_live_unload(), test_model_status_pill_reflects_active_and_inactive_metrics()

### Community 67 - "Chunk"
Cohesion: 0.12
Nodes (8): 1. Project Scaffold, Dependencies & XDG Foundations, 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export, 6. Ubuntu XDG Lifecycle Scripts & Documentation, 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification, Tasks, _chunk_file_is_valid(), WorkspacePort, Chunk

### Community 69 - "JobWorkspaceManager"
Cohesion: 0.13
Nodes (8): atomic_write_bytes(), atomic_write_text(), JobWorkspaceManager, test_atomic_write_helpers_leave_no_tmp_files(), test_cleanup_tmp_files_removes_only_tmp_artifacts(), test_delete_workspace_removes_confined_dir_and_rejects_escapes(), test_duplicate_filename_imports_get_distinct_ulid_workspaces(), test_save_and_load_chunks_is_atomic_and_round_trips()

### Community 71 - "uninstall.sh"
Cohesion: 0.50
Nodes (7): check_not_running(), confirm_purge(), err(), log(), main(), uninstall.sh script, usage()

### Community 72 - "test_main_window_headless.py"
Cohesion: 0.06
Nodes (13): _assert_siblings_non_overlapping(), _image_diff_percent(), _populate_demo_state(), test_dialogs_render_cleanly_without_overlap(), test_main_entrypoint_bootstraps_window_cleanly(), test_main_window_layout_geometry_no_clipping_and_visual_regression(), test_pause_all_visibility_tracks_active_jobs(), test_red_x_cancel_flow_eta_display_and_orchestrator_wake() (+5 more)

### Community 73 - "TextChunker"
Cohesion: 0.23
Nodes (6): TextChunker, test_chunker_bounds_are_locked_without_override(), test_multilingual_prose_preserves_sentences_and_window(), test_oversized_sentence_splits_on_clause_then_word_boundary(), test_paragraph_end_metadata_marks_each_paragraph_boundary(), test_preserves_abbreviations_decimals_dates_and_quoted_dialogue()

### Community 74 - "test_widgets_and_theme.py"
Cohesion: 0.12
Nodes (4): load_dark_workstation_qss(), test_dark_workstation_qss_tokens_fonts_spinbox_and_focus_ring(), test_hybrid_weights_widget_download_and_local_dir_validation(), test_logs_dialog_empty_live_refresh_selectable_and_copyable()

### Community 76 - "chunker.py"
Cohesion: 0.19
Nodes (7): _extract_preceding_token(), _find_clause_split(), _find_word_split(), _next_non_space_index(), _should_keep_together(), _split_oversized_sentence(), _split_sentences()

### Community 77 - "EdgeSettingsPanel"
Cohesion: 0.21
Nodes (3): format_edge_voice_label(), EdgeSettingsPanel, test_voice_labels_have_no_redundant_language_prefix()

### Community 78 - "SingleGpuSlotLock"
Cohesion: 0.42
Nodes (3): SingleGpuSlotLock, test_chatterbox_languages_and_cuda_oom_clean_kill(), test_single_gpu_slot_lock_enforces_exclusivity()

### Community 79 - "main.py"
Cohesion: 0.10
Nodes (9): EventBus, QueueService, RecoveryReport, ImportTxtUseCase, ReorderQueueUseCase, AppContainer, build_container(), create_engine_registry() (+1 more)

### Community 80 - "Decisions"
Cohesion: 0.17
Nodes (11): 1. Python Runtime Split (Verified 2026-12-07), 2. Hexagonal Architecture & Package Layout, 5. Ephemeral OS Processes & Guaranteed Zero RAM/VRAM Release, 6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export, 8. Ubuntu XDG Packaging & Hybrid Weight Management, 9. Verification & Testing Architecture, Context, Decisions (+3 more)

### Community 82 - "EngineSettingsRegistry"
Cohesion: 0.14
Nodes (3): create_default_registry(), EngineSettingsRegistry, RegisteredEnginePanel

### Community 87 - "ElidedLabel"
Cohesion: 0.13
Nodes (4): 7. UI Design Contract: Dark Audio Workstation, 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager, CancelJobDialog, ElidedLabel

### Community 88 - "_TrustedHttpsRedirectHandler"
Cohesion: 0.20
Nodes (4): _extract_sha256_header(), _TrustedHttpsRedirectHandler, test_redirect_handler_blocks_untrusted_redirect_target(), test_redirect_handler_captures_x_linked_etag_and_ignores_cdn_etag()

### Community 89 - "eta.py"
Cohesion: 0.25
Nodes (5): _default_rate_for(), format_eta(), _normalize_device_bucket(), resolve_job_device_bucket(), test_format_eta()

### Community 91 - "validate_trusted_url"
Cohesion: 0.27
Nodes (4): UntrustedSourceError, validate_trusted_url(), test_validate_trusted_url_accepts_official_hf_https(), test_validate_trusted_url_rejects_untrusted_or_insecure_urls()

### Community 92 - "test_engine_panels.py"
Cohesion: 0.48
Nodes (4): _assert_no_chunk_override(), test_chatterbox_panel_target_languages_no_uk_and_no_chunk_override(), test_edge_panel_concurrency_1_to_5_default_3_and_no_chunk_override(), test_piper_panel_bounds_validation_and_no_chunk_override()

### Community 93 - "errors.py"
Cohesion: 0.20
Nodes (4): 4. Engine-Specific Pipelines, OomError, ReadAloudError, _raise_oom()

### Community 95 - "AGENT.md"
Cohesion: 0.29
Nodes (5): Architecture Boundaries (Strict), Core Invariants, Python Runtime Split (Verified on PyPI 2026-12-07), Ubuntu Lifecycle Scripts & Hybrid Weights, Verification Commands

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 644 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **57 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `test_model_downloader.py`, `main_window.py`, `AppPresenter`, `Job`, `HybridWeightsWidget`, `QueueListWidget`, `XdgPaths`, `RuntimeMetrics`, `OomBanner`, `test_main_window_headless.py`, `main.py`, `ElidedLabel`, `._on_delete_weights_requested`, `.current_engine_panel`, `._on_etas_updated`, `._bring_dialog_to_front`, `_populate_demo_state`, `._build_inspector_pane`, `.show_crash_recovered_banner`, `.show_oom`, `.__init__`?**
  _High betweenness centrality (0.078) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `Job` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Job` has 16 INFERRED edges - model-reasoned connections that need verification._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `Chunk` connect `Chunk` to `test_architecture_boundaries.py`, `SqliteJobRepository`, `JobStatus`, `EdgePipeline`, `test_orchestrator.py`, `EngineRegistry`, `FatalError`, `Hexagonal Architecture Overview`, `ChatterboxPipeline`, `test_tts_adapter_contract.py`, `_FourthMockPipeline`, `_FakeRepo`, `JobWorkspaceManager`, `PiperPlugin`, `TextChunker`, `chunker.py`, `SingleGpuSlotLock`, `main.py`, `ImportTxtUseCase`, `Path`, `errors.py`, `ChunkStatus`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `MainWindow` (e.g. with `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` and `AppPresenter`) actually correct?**
  _`MainWindow` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._