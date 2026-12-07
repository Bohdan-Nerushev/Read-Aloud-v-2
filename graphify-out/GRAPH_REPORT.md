# Graph Report - Read-Aloud-v-2  (2026-12-07)

## Corpus Check
- 119 files · ~60,805 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 5, .toml 1, .qss 1)

## Summary
- 1761 nodes · 4463 edges · 103 communities (59 shown, 44 thin omitted)
- Extraction: 83% EXTRACTED · 17% INFERRED · 0% AMBIGUOUS · INFERRED: 739 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0301f97a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- read-aloud-v-2
- ADDED Requirements
- Read-Aloud v2
- ADDED Requirements
- ADDED Requirements
- JobWorkspaceManager
- EngineSettingsPanel
- Requirement: Fixed Sentence-Preserving Text Chunking
- test_e2e_workflows.py
- ADDED Requirements
- models.py
- ValidationError
- Proposal
- resource_monitor.py
- JobOrchestrator
- EngineSnapshot
- _make_orchestrator
- test_model_downloader.py
- EdgePipeline
- test_orchestrator.py
- main_window.py
- test_lifecycle_scripts.py
- AppPresenter
- QueueListWidget
- SubprocessWorkerHost
- MainWindow
- Chunk
- jsonl_logger.py
- EngineRegistry
- FatalError
- SystemResources
- test_widgets_and_theme.py
- HybridWeightsWidget
- TtsPipeline
- ChatterboxPipeline
- install.sh
- ChatterboxPlugin
- _FourthMockPlugin
- _FourthMockPipeline
- downloader.py
- _FakeRepo
- test_pause_all_and_resume_all_requeues_paused_jobs_and_completes
- ReadAloudError
- update.sh
- TrustedModelDownloader
- XdgPaths
- RuntimeMetrics
- _RecordingPlugin
- OomBanner
- 2. Domain Layer, Validation & Fixed TextChunker
- Job
- SqliteJobRepository
- PiperPlugin
- uninstall.sh
- test_main_window_headless.py
- TextChunker
- TtsEnginePlugin
- worker_host.py
- chunker.py
- EdgeSettingsPanel
- test_tts_adapter_contract.py
- Chunk
- Decisions
- RoundedDialog
- EngineSettingsRegistry
- ImportTxtUseCase
- ModelDownloaderPort
- SingleInstanceLock
- test_xdg_and_logging.py
- ElidedLabel
- _TrustedHttpsRedirectHandler
- xdg.py
- _FourthMockPipeline
- validate_trusted_url
- test_engine_panels.py
- pathlib
- AppContainer
- AGENT.md
- get_app_icon
- logs.sh
- .current_engine_panel
- ._download_single_file
- _FakeResponse

## God Nodes (most connected - your core abstractions)
1. `Job` - 76 edges
2. `MainWindow` - 74 edges
3. `Chunk` - 57 edges
4. `JobOrchestrator` - 56 edges
5. `AppPresenter` - 54 edges
6. `JobStatus` - 51 edges
7. `ValidationError` - 43 edges
8. `EngineSnapshot` - 40 edges
9. `SqliteJobRepository` - 39 edges
10. `RuntimeMetrics` - 34 edges

## Surprising Connections (you probably didn't know these)
- `9. Verification & Testing Architecture` --references--> `TextChunker`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/domain/chunker.py
- `Risks / Trade-offs` --references--> `RecoveryService`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/application/recovery_service.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `LocalModelMetricsDialog`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/dialogs/metrics_dialog.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `MainWindow`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/main_window.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `HybridWeightsWidget`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/widgets/hybrid_weights_widget.py

## Import Cycles
- None detected.

## Communities (103 total, 44 thin omitted)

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

### Community 5 - "JobWorkspaceManager"
Cohesion: 0.13
Nodes (8): atomic_write_bytes(), atomic_write_text(), JobWorkspaceManager, test_atomic_write_helpers_leave_no_tmp_files(), test_cleanup_tmp_files_removes_only_tmp_artifacts(), test_delete_workspace_removes_confined_dir_and_rejects_escapes(), test_duplicate_filename_imports_get_distinct_ulid_workspaces(), test_save_and_load_chunks_is_atomic_and_round_trips()

### Community 6 - "EngineSettingsPanel"
Cohesion: 0.09
Nodes (3): EngineSettingsPanel, ChatterboxSettingsPanel, _validate_chatterbox_weights()

### Community 7 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): ADDED Requirements, Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 8 - "test_e2e_workflows.py"
Cohesion: 0.07
Nodes (23): TransientError, _append_silence_wav_atomic(), _compute_pcm_rms(), FfmpegAudioProcessor, _fsync_file(), _resolve_collision_safe_path(), _sanitize_stem(), _ffprobe_info() (+15 more)

### Community 9 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Scenario: Launching a second application instance (+5 more)

### Community 10 - "models.py"
Cohesion: 0.11
Nodes (6): AppConfig, ExportFormat, _iter_imported_modules(), test_domain_and_application_have_zero_ui_or_tts_sdk_imports(), test_domain_configs_lock_chunk_bounds_without_override(), test_job_status_contains_all_required_states()

### Community 11 - "ValidationError"
Cohesion: 0.08
Nodes (23): _default_rate_for(), EtaEstimator, format_eta(), _normalize_device_bucket(), resolve_job_device_bucket(), _decode_utf8_or_cp1251(), _reject_binary_bytes(), validate_and_read_txt() (+15 more)

### Community 12 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 13 - "resource_monitor.py"
Cohesion: 0.13
Nodes (13): _collect_alive_tree_pids(), _query_gpu_summary_nvidia_smi(), _query_gpu_summary_pynvml(), _query_vram_nvidia_smi(), _query_vram_pynvml(), _sample_cpu_metrics(), _sample_cpu_temp_c(), _sample_disk_metrics() (+5 more)

### Community 16 - "EngineSnapshot"
Cohesion: 0.15
Nodes (7): ImportedText, ImportTxtUseCase, EngineSnapshot, test_pause_all_visibility_tracks_active_jobs(), _sample_job(), test_queue_list_and_job_card_states(), test_import_enqueue_snapshot_immutability_and_reorder()

### Community 23 - "_make_orchestrator"
Cohesion: 0.19
Nodes (5): _assert_no_surviving_children(), _make_orchestrator(), test_sequential_chatterbox_gpu_to_piper_cpu_to_edge_switching_and_rss_delta(), test_zero_surviving_children_across_completion_pause_cancel_and_manual_unload(), _write_worker_with_memory_alloc()

### Community 25 - "test_model_downloader.py"
Cohesion: 0.15
Nodes (10): build_chatterbox_manifest(), build_piper_manifest(), _FakeOpener, test_build_manifests_and_reject_invalid_piper_voice(), test_chatterbox_partial_download_fetches_only_missing_files(), test_downloader_rejects_sha256_mismatch_and_cleans_tmp(), test_downloader_skips_already_downloaded_weights_with_zero_http_requests(), test_downloader_verifies_sha256_and_writes_atomically() (+2 more)

### Community 26 - "EdgePipeline"
Cohesion: 0.06
Nodes (8): classify_edge_error(), EdgePipeline, _run_all(), _task(), _extract_http_status(), _extract_retry_after(), EdgePlugin, create_pipeline()

### Community 28 - "test_orchestrator.py"
Cohesion: 0.21
Nodes (12): _FakeAudioProcessor, _FakeEventBus, _FakeMonitor, _make_job(), test_background_runner_auto_starts_on_enqueue_and_wake(), test_cancel_queued_job_while_another_is_active_keeps_active_engine(), test_cancel_with_delete_record_removes_job_and_workspace(), test_manual_unload_and_oom_pause_event() (+4 more)

### Community 31 - "main_window.py"
Cohesion: 0.11
Nodes (3): DeleteWeightsDialog, EngineRequirementsDialog, load_dark_workstation_qss()

### Community 32 - "test_lifecycle_scripts.py"
Cohesion: 0.09
Nodes (28): _emit(), _ensure_perth_watermarker(), _is_cuda_oom(), main(), _save_wav_atomic(), _compute_onnx_threads(), _emit(), _init_pool_worker() (+20 more)

### Community 34 - "AppPresenter"
Cohesion: 0.06
Nodes (6): AppPresenter, _worker(), _ffprobe_info(), test_e2e_full_real_piper_download_pause_resume_cancel_and_cleanup(), _wait_until(), test_red_x_cancel_flow_eta_display_and_orchestrator_wake()

### Community 42 - "SubprocessWorkerHost"
Cohesion: 0.13
Nodes (6): 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines, ResourceMonitor, SubprocessWorkerHost, test_gpu_vram_zero_mib_after_worker_shutdown(), test_worker_host_graceful_shutdown_and_resource_monitor(), test_worker_host_sigkill_kills_stubborn_process_group_within_3s()

### Community 44 - "Chunk"
Cohesion: 0.13
Nodes (5): 6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export, 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export, _chunk_file_is_valid(), RecoveryReport, Chunk

### Community 45 - "jsonl_logger.py"
Cohesion: 0.14
Nodes (4): configure_jsonl_logger(), redact_string(), redact_value(), RedactingJsonlFormatter

### Community 46 - "EngineRegistry"
Cohesion: 0.20
Nodes (3): EngineRegistry, create_engine_registry(), test_engine_registry_register_and_entry_points_discovery()

### Community 48 - "SystemResources"
Cohesion: 0.16
Nodes (9): SystemResources, _format_cpu(), _format_disk(), _format_gpu(), _format_gpu_vram(), _format_ram(), _format_swap(), _format_temps() (+1 more)

### Community 49 - "test_widgets_and_theme.py"
Cohesion: 0.07
Nodes (6): test_dark_workstation_qss_tokens_fonts_spinbox_and_focus_ring(), test_hybrid_weights_widget_download_and_local_dir_validation(), test_logs_dialog_empty_live_refresh_selectable_and_copyable(), test_metrics_dialog_escaped_ampersand_and_live_unload(), test_model_status_pill_reflects_active_and_inactive_metrics(), test_event_bus_subscribe_wildcard_and_unsubscribe()

### Community 50 - "HybridWeightsWidget"
Cohesion: 0.06
Nodes (5): format_piper_voice_label(), PiperSettingsPanel, _validate_piper_weights(), _default_validator(), HybridWeightsWidget

### Community 51 - "TtsPipeline"
Cohesion: 0.09
Nodes (7): 2. Domain Layer, Validation & Fixed TextChunker, EngineRegistryPort, EventBusPort, ExportConfig, AudioProcessorPort, MonitorPort, TtsPipeline

### Community 52 - "ChatterboxPipeline"
Cohesion: 0.14
Nodes (6): 4. Engine-Specific Pipelines, OomError, ChatterboxPipeline, SingleGpuSlotLock, _raise_oom(), test_single_gpu_slot_lock_enforces_exclusivity()

### Community 53 - "install.sh"
Cohesion: 0.23
Nodes (23): check_dependencies(), check_python_minor(), ensure_python_runtime(), err(), find_python312(), find_python314(), find_python315(), install_launcher_and_desktop() (+15 more)

### Community 59 - "test_pause_all_and_resume_all_requeues_paused_jobs_and_completes"
Cohesion: 0.10
Nodes (7): _handler(), _on_completed(), test_background_runner_pause_unloads_and_resume_reloads_keeping_progress(), _on_status(), test_pause_all_and_resume_all_requeues_paused_jobs_and_completes(), test_startup_failure_marks_job_failed_without_spinning(), test_stop_background_runner_and_shutdown_are_idempotent()

### Community 61 - "update.sh"
Cohesion: 0.31
Nodes (16): acquire_lock(), atomic_swap_current(), err(), find_python315(), log(), main(), normalize_tag(), prune_old_releases() (+8 more)

### Community 62 - "TrustedModelDownloader"
Cohesion: 0.19
Nodes (3): _safe_target_path(), TrustedModelDownloader, test_downloader_cancel_stops_transfer_and_cleans_tmp()

### Community 63 - "XdgPaths"
Cohesion: 0.17
Nodes (5): XdgPaths, _extract_logs_subcommand_args(), main(), _run_logs_cli(), test_logs_cli_runs_while_single_instance_lock_is_held()

### Community 64 - "RuntimeMetrics"
Cohesion: 0.17
Nodes (4): RuntimeMetrics, ModelStatusPill, test_ui_event_loop_jitter_under_50ms_during_background_queued_updates(), background_emitter()

### Community 67 - "2. Domain Layer, Validation & Fixed TextChunker"
Cohesion: 0.40
Nodes (4): 1. Project Scaffold, Dependencies & XDG Foundations, 6. Ubuntu XDG Lifecycle Scripts & Documentation, 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification, Tasks

### Community 68 - "Job"
Cohesion: 0.10
Nodes (5): ControlJobUseCase, ReorderQueueUseCase, ValidationError, Job, test_control_job_pause_resume_retry_cancel_and_global_pause()

### Community 69 - "SqliteJobRepository"
Cohesion: 0.12
Nodes (9): StorageError, _row_to_chunk(), _row_to_job(), SqliteJobRepository, _utc_now_iso(), _make_job(), test_job_and_chunk_crud_snapshot_and_cascade_delete(), test_queue_ordering_and_app_state_persist_across_reopen() (+1 more)

### Community 71 - "uninstall.sh"
Cohesion: 0.50
Nodes (7): check_not_running(), confirm_purge(), err(), log(), main(), uninstall.sh script, usage()

### Community 72 - "test_main_window_headless.py"
Cohesion: 0.20
Nodes (7): _assert_siblings_non_overlapping(), _image_diff_percent(), _populate_demo_state(), test_dialogs_render_cleanly_without_overlap(), test_main_entrypoint_bootstraps_window_cleanly(), test_main_window_layout_geometry_no_clipping_and_visual_regression(), test_weights_download_layout_no_overlap_or_clipping()

### Community 73 - "TextChunker"
Cohesion: 0.23
Nodes (6): TextChunker, test_chunker_bounds_are_locked_without_override(), test_multilingual_prose_preserves_sentences_and_window(), test_oversized_sentence_splits_on_clause_then_word_boundary(), test_paragraph_end_metadata_marks_each_paragraph_boundary(), test_preserves_abbreviations_decimals_dates_and_quoted_dialogue()

### Community 74 - "TtsEnginePlugin"
Cohesion: 0.24
Nodes (4): 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration, _engine_binding_key(), _resolve_device_label(), TtsEnginePlugin

### Community 76 - "chunker.py"
Cohesion: 0.19
Nodes (7): _extract_preceding_token(), _find_clause_split(), _find_word_split(), _next_non_space_index(), _should_keep_together(), _split_oversized_sentence(), _split_sentences()

### Community 77 - "EdgeSettingsPanel"
Cohesion: 0.24
Nodes (3): format_edge_voice_label(), EdgeSettingsPanel, test_voice_labels_have_no_redundant_language_prefix()

### Community 78 - "test_tts_adapter_contract.py"
Cohesion: 0.18
Nodes (6): test_chatterbox_languages_and_cuda_oom_clean_kill(), test_edge_403_fatal_fails_fast_with_upgrade_hint(), test_edge_429_backoff_and_semaphore_concurrency(), test_edge_429_exhausted_raises_transient_error(), test_tts_adapter_contract(), _write_mock_subprocess_worker()

### Community 79 - "Chunk"
Cohesion: 0.10
Nodes (11): Hexagonal Architecture Overview, EventBus, QueueService, RecoveryService, WorkspacePort, EnqueueJobUseCase, ChunkStatus, JobStatus (+3 more)

### Community 80 - "Decisions"
Cohesion: 0.18
Nodes (10): 1. Python Runtime Split (Verified 2026-12-07), 2. Hexagonal Architecture & Package Layout, 5. Ephemeral OS Processes & Guaranteed Zero RAM/VRAM Release, 8. Ubuntu XDG Packaging & Hybrid Weight Management, 9. Verification & Testing Architecture, Context, Decisions, Design (+2 more)

### Community 82 - "EngineSettingsRegistry"
Cohesion: 0.14
Nodes (3): create_default_registry(), EngineSettingsRegistry, RegisteredEnginePanel

### Community 86 - "test_xdg_and_logging.py"
Cohesion: 0.32
Nodes (3): test_jsonl_logger_redacts_book_text_secrets_and_home_paths(), test_jsonl_logger_rotates_on_max_bytes(), test_xdg_paths_default_and_custom_env()

### Community 87 - "ElidedLabel"
Cohesion: 0.09
Nodes (6): 7. UI Design Contract: Dark Audio Workstation, 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager, CancelJobDialog, ElidedLabel, _build_media_icon(), JobCardWidget

### Community 88 - "_TrustedHttpsRedirectHandler"
Cohesion: 0.20
Nodes (4): _extract_sha256_header(), _TrustedHttpsRedirectHandler, test_redirect_handler_blocks_untrusted_redirect_target(), test_redirect_handler_captures_x_linked_etag_and_ignores_cdn_etag()

### Community 89 - "xdg.py"
Cohesion: 0.43
Nodes (3): _env_path(), _expand_xdg_user_dir_value(), resolve_user_desktop_dir()

### Community 91 - "validate_trusted_url"
Cohesion: 0.27
Nodes (4): UntrustedSourceError, validate_trusted_url(), test_validate_trusted_url_accepts_official_hf_https(), test_validate_trusted_url_rejects_untrusted_or_insecure_urls()

### Community 92 - "test_engine_panels.py"
Cohesion: 0.48
Nodes (4): _assert_no_chunk_override(), test_chatterbox_panel_target_languages_no_uk_and_no_chunk_override(), test_edge_panel_concurrency_1_to_5_default_3_and_no_chunk_override(), test_piper_panel_bounds_validation_and_no_chunk_override()

### Community 93 - "pathlib"
Cohesion: 0.08
Nodes (4): language_for_edge_voice(), language_for_piper_voice(), configure_combo_box(), EngineRequirementsInfo

### Community 95 - "AGENT.md"
Cohesion: 0.29
Nodes (5): Architecture Boundaries (Strict), Core Invariants, Python Runtime Split (Verified on PyPI 2026-12-07), Ubuntu Lifecycle Scripts & Hybrid Weights, Verification Commands

### Community 98 - ".current_engine_panel"
Cohesion: 0.16
Nodes (5): test_dynamic_panel_switching_and_ocp_fourth_mock_engine_registration(), __init__(), test_local_model_pill_and_info_button_visibility_per_engine(), test_popup_dialogs_are_single_instance_and_raised_on_repeat_click(), test_select_labels_default_desktop_dir_and_splitter_no_clipping()

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 647 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `RuntimeMetrics`, `.current_engine_panel`, `QueueListWidget`, `AppPresenter`, `OomBanner`, `EngineSettingsPanel`, `test_main_window_headless.py`, `._build_inspector_pane`, `.show_oom`, `Chunk`, `SystemResources`, `RoundedDialog`, `HybridWeightsWidget`, `EngineSnapshot`, `ElidedLabel`, `test_model_downloader.py`, `XdgPaths`, `main_window.py`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `Job` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Job` has 16 INFERRED edges - model-reasoned connections that need verification._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `HybridWeightsWidget` connect `HybridWeightsWidget` to `EngineSettingsPanel`, `MainWindow`, `ElidedLabel`, `pathlib`, `main_window.py`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Are the 23 inferred relationships involving `MainWindow` (e.g. with `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` and `CancelJobDialog`) actually correct?**
  _`MainWindow` has 23 INFERRED edges - model-reasoned connections that need verification._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._