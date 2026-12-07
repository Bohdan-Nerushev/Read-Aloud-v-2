# Graph Report - Read-Aloud-v-2  (2026-12-07)

## Corpus Check
- 119 files · ~61,864 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 5, .toml 1, .qss 1)

## Summary
- 1796 nodes · 4512 edges · 106 communities (62 shown, 44 thin omitted)
- Extraction: 84% EXTRACTED · 16% INFERRED · 0% AMBIGUOUS · INFERRED: 736 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5454cec6`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- read-aloud-v-2
- ADDED Requirements
- Read-Aloud v2
- ADDED Requirements
- ADDED Requirements
- JobRepositoryPort
- EngineSettingsPanel
- Requirement: Fixed Sentence-Preserving Text Chunking
- test_memory_and_vram.py
- ADDED Requirements
- edge/pipeline.py
- ValidationError
- Proposal
- resource_monitor.py
- JobOrchestrator
- test_architecture_boundaries.py
- QueueListWidget
- _make_orchestrator
- test_model_downloader.py
- EdgePipeline
- test_orchestrator.py
- main_window.py
- test_lifecycle_scripts.py
- AppPresenter
- JobCardWidget
- SubprocessWorkerHost
- MainWindow
- Job
- test_e2e_workflows.py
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
- ResourceMonitor
- test_startup_failure_marks_job_failed_without_spinning
- update.sh
- TrustedModelDownloader
- XdgPaths
- RuntimeMetrics
- _RecordingPlugin
- OomBanner
- test_pause_all_and_resume_all_requeues_paused_jobs_and_completes
- Job
- SqliteJobRepository
- PiperPlugin
- uninstall.sh
- SingleGpuSlotLock
- TextChunker
- test_tts_adapter_contract.py
- os
- chunker.py
- EdgeSettingsPanel
- test_full_workflow_e2e.py
- main.py
- Decisions
- RoundedDialog
- ImportTxtUseCase
- .__init__
- _TrustedHttpsRedirectHandler
- test_main_window_headless.py
- _FakeRepo
- validate_trusted_url
- test_engine_panels.py
- test_xdg_and_logging.py
- SingleInstanceLock
- AGENT.md
- get_app_icon
- logs.sh
- test_single_click_pause_and_in_place_updates_during_rapid_progress
- redact_value
- ._download_single_file
- .current_engine_panel
- _FakeResponse
- Chunk
- build_container
- _extract_logs_subcommand_args

## God Nodes (most connected - your core abstractions)
1. `Job` - 78 edges
2. `MainWindow` - 68 edges
3. `AppPresenter` - 58 edges
4. `JobOrchestrator` - 57 edges
5. `Chunk` - 57 edges
6. `JobStatus` - 51 edges
7. `ValidationError` - 43 edges
8. `EngineSnapshot` - 41 edges
9. `SqliteJobRepository` - 39 edges
10. `JobRepositoryPort` - 34 edges

## Surprising Connections (you probably didn't know these)
- `Risks / Trade-offs` --references--> `RecoveryService`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/application/recovery_service.py
- `4. Engine-Specific Pipelines` --references--> `OomError`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/domain/errors.py
- `9. Verification & Testing Architecture` --references--> `TextChunker`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/domain/chunker.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `MainWindow`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/main_window.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `JobCardWidget`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/widgets/job_card.py

## Import Cycles
- None detected.

## Communities (106 total, 44 thin omitted)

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

### Community 5 - "JobRepositoryPort"
Cohesion: 0.10
Nodes (6): 6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export, _chunk_file_is_valid(), RecoveryService, WorkspacePort, EnqueueJobUseCase, JobRepositoryPort

### Community 6 - "EngineSettingsPanel"
Cohesion: 0.09
Nodes (7): configure_combo_box(), disable_wheel_change(), disable_wheel_for_settings(), EngineRequirementsInfo, EngineSettingsPanel, _get_no_wheel_filter(), _validate_chatterbox_weights()

### Community 7 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): ADDED Requirements, Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 8 - "test_memory_and_vram.py"
Cohesion: 0.10
Nodes (14): TransientError, _append_silence_wav_atomic(), _compute_pcm_rms(), FfmpegAudioProcessor, _fsync_file(), _resolve_collision_safe_path(), _sanitize_stem(), _generate_sine_wav_bytes() (+6 more)

### Community 9 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Scenario: Launching a second application instance (+5 more)

### Community 10 - "edge/pipeline.py"
Cohesion: 0.18
Nodes (3): classify_edge_error(), _extract_http_status(), _extract_retry_after()

### Community 11 - "ValidationError"
Cohesion: 0.08
Nodes (23): _default_rate_for(), EtaEstimator, format_eta(), _normalize_device_bucket(), resolve_job_device_bucket(), _decode_utf8_or_cp1251(), _reject_binary_bytes(), validate_and_read_txt() (+15 more)

### Community 12 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 13 - "resource_monitor.py"
Cohesion: 0.13
Nodes (13): _collect_alive_tree_pids(), _query_gpu_summary_nvidia_smi(), _query_gpu_summary_pynvml(), _query_vram_nvidia_smi(), _query_vram_pynvml(), _sample_cpu_metrics(), _sample_cpu_temp_c(), _sample_disk_metrics() (+5 more)

### Community 14 - "JobOrchestrator"
Cohesion: 0.11
Nodes (4): _engine_binding_key(), JobOrchestrator, _resolve_device_label(), JobStatus

### Community 15 - "test_architecture_boundaries.py"
Cohesion: 0.24
Nodes (5): AppConfig, _iter_imported_modules(), test_domain_and_application_have_zero_ui_or_tts_sdk_imports(), test_domain_configs_lock_chunk_bounds_without_override(), test_job_status_contains_all_required_states()

### Community 23 - "_make_orchestrator"
Cohesion: 0.18
Nodes (5): _assert_no_surviving_children(), _make_orchestrator(), test_sequential_chatterbox_gpu_to_piper_cpu_to_edge_switching_and_rss_delta(), test_zero_surviving_children_across_completion_pause_cancel_and_manual_unload(), _write_worker_with_memory_alloc()

### Community 25 - "test_model_downloader.py"
Cohesion: 0.15
Nodes (10): build_chatterbox_manifest(), build_piper_manifest(), _FakeOpener, test_build_manifests_and_reject_invalid_piper_voice(), test_chatterbox_partial_download_fetches_only_missing_files(), test_downloader_rejects_sha256_mismatch_and_cleans_tmp(), test_downloader_skips_already_downloaded_weights_with_zero_http_requests(), test_downloader_verifies_sha256_and_writes_atomically() (+2 more)

### Community 26 - "EdgePipeline"
Cohesion: 0.09
Nodes (4): EdgePipeline, _run_all(), _task(), EdgePlugin

### Community 28 - "test_orchestrator.py"
Cohesion: 0.22
Nodes (12): _FakeAudioProcessor, _FakeEventBus, _FakeMonitor, _make_job(), test_background_runner_auto_starts_on_enqueue_and_wake(), test_cancel_queued_job_while_another_is_active_keeps_active_engine(), test_cancel_with_delete_record_removes_job_and_workspace(), test_manual_unload_and_oom_pause_event() (+4 more)

### Community 31 - "main_window.py"
Cohesion: 0.10
Nodes (4): DeleteWeightsDialog, EngineRequirementsDialog, load_dark_workstation_qss(), ElidedLabel

### Community 32 - "test_lifecycle_scripts.py"
Cohesion: 0.17
Nodes (17): _create_fake_github_release_tarball(), _create_fake_python_tarball(), _make_mock_python(), _run_script(), _sandbox_env(), test_install_and_update_from_github_tags_and_already_up_to_date(), test_install_downloads_missing_python_locally_without_touching_system_bin(), test_install_dry_run_makes_no_filesystem_changes() (+9 more)

### Community 42 - "SubprocessWorkerHost"
Cohesion: 0.16
Nodes (3): _any_pid_alive(), _is_pid_alive(), SubprocessWorkerHost

### Community 44 - "Job"
Cohesion: 0.16
Nodes (5): QueueService, ReorderQueueUseCase, Job, test_import_enqueue_snapshot_immutability_and_reorder(), test_recovery_service_reconciles_mid_job_crash_and_tmp_files()

### Community 45 - "test_e2e_workflows.py"
Cohesion: 0.24
Nodes (10): EngineSnapshot, _ffprobe_info(), _make_stack(), test_e2e_chatterbox_cuda_oom_clean_kill_and_one_click_cpu_fallback(), test_e2e_edge_429_recovery_and_403_fail_fast_with_upgrade_hint(), create_pipeline(), test_e2e_pause_resume_reorder_and_confirmed_cancel_deletes_workspace(), test_e2e_sigkill_crash_recovery_reuses_completed_chunks_only() (+2 more)

### Community 46 - "EngineRegistry"
Cohesion: 0.14
Nodes (6): 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration, TtsEnginePlugin, EngineRegistry, create_engine_registry(), test_tts_adapter_contract(), test_engine_registry_register_and_entry_points_discovery()

### Community 48 - "SystemResources"
Cohesion: 0.15
Nodes (9): SystemResources, _format_cpu(), _format_disk(), _format_gpu(), _format_gpu_vram(), _format_ram(), _format_swap(), _format_temps() (+1 more)

### Community 49 - "test_widgets_and_theme.py"
Cohesion: 0.07
Nodes (7): _sample_job(), test_dark_workstation_qss_tokens_fonts_spinbox_and_focus_ring(), test_hybrid_weights_widget_download_and_local_dir_validation(), test_logs_dialog_empty_live_refresh_selectable_and_copyable(), test_metrics_dialog_escaped_ampersand_and_live_unload(), test_queue_list_and_job_card_states(), test_event_bus_subscribe_wildcard_and_unsubscribe()

### Community 50 - "HybridWeightsWidget"
Cohesion: 0.05
Nodes (8): format_piper_voice_label(), language_for_piper_voice(), ChatterboxSettingsPanel, PiperSettingsPanel, _validate_piper_weights(), _default_validator(), HybridWeightsWidget, test_voice_labels_have_no_redundant_language_prefix()

### Community 51 - "TtsPipeline"
Cohesion: 0.07
Nodes (12): 1. Project Scaffold, Dependencies & XDG Foundations, 2. Domain Layer, Validation & Fixed TextChunker, 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export, 6. Ubuntu XDG Lifecycle Scripts & Documentation, 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification, Tasks, Hexagonal Architecture Overview, ExportConfig (+4 more)

### Community 52 - "ChatterboxPipeline"
Cohesion: 0.14
Nodes (4): FatalError, OomError, ReadAloudError, ChatterboxPipeline

### Community 53 - "install.sh"
Cohesion: 0.23
Nodes (23): check_dependencies(), check_python_minor(), ensure_python_runtime(), err(), find_python312(), find_python314(), find_python315(), install_launcher_and_desktop() (+15 more)

### Community 58 - "ResourceMonitor"
Cohesion: 0.22
Nodes (5): 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines, ResourceMonitor, test_gpu_vram_zero_mib_after_worker_shutdown(), test_worker_host_graceful_shutdown_and_resource_monitor(), test_worker_host_sigkill_kills_stubborn_process_group_within_3s()

### Community 61 - "update.sh"
Cohesion: 0.31
Nodes (16): acquire_lock(), atomic_swap_current(), err(), find_python315(), log(), main(), normalize_tag(), prune_old_releases() (+8 more)

### Community 62 - "TrustedModelDownloader"
Cohesion: 0.19
Nodes (3): _safe_target_path(), TrustedModelDownloader, test_downloader_cancel_stops_transfer_and_cleans_tmp()

### Community 63 - "XdgPaths"
Cohesion: 0.19
Nodes (7): _env_path(), _expand_xdg_user_dir_value(), resolve_user_desktop_dir(), XdgPaths, main(), _run_logs_cli(), test_logs_cli_runs_while_single_instance_lock_is_held()

### Community 64 - "RuntimeMetrics"
Cohesion: 0.18
Nodes (3): RuntimeMetrics, ModelStatusPill, test_model_status_pill_reflects_active_and_inactive_metrics()

### Community 66 - "OomBanner"
Cohesion: 0.17
Nodes (4): 7. UI Design Contract: Dark Audio Workstation, 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager, CancelJobDialog, OomBanner

### Community 67 - "test_pause_all_and_resume_all_requeues_paused_jobs_and_completes"
Cohesion: 0.22
Nodes (5): _on_completed(), test_background_runner_pause_unloads_and_resume_reloads_keeping_progress(), _on_status(), test_pause_all_and_resume_all_requeues_paused_jobs_and_completes(), _on_chunk()

### Community 68 - "Job"
Cohesion: 0.16
Nodes (3): ControlJobUseCase, ValidationError, test_control_job_pause_resume_retry_cancel_and_global_pause()

### Community 69 - "SqliteJobRepository"
Cohesion: 0.06
Nodes (18): ExportFormat, StorageError, _row_to_chunk(), _row_to_job(), SqliteJobRepository, _utc_now_iso(), atomic_write_bytes(), atomic_write_text() (+10 more)

### Community 71 - "uninstall.sh"
Cohesion: 0.50
Nodes (7): check_not_running(), confirm_purge(), err(), log(), main(), uninstall.sh script, usage()

### Community 72 - "SingleGpuSlotLock"
Cohesion: 0.42
Nodes (3): SingleGpuSlotLock, test_chatterbox_languages_and_cuda_oom_clean_kill(), test_single_gpu_slot_lock_enforces_exclusivity()

### Community 73 - "TextChunker"
Cohesion: 0.23
Nodes (6): TextChunker, test_chunker_bounds_are_locked_without_override(), test_multilingual_prose_preserves_sentences_and_window(), test_oversized_sentence_splits_on_clause_then_word_boundary(), test_paragraph_end_metadata_marks_each_paragraph_boundary(), test_preserves_abbreviations_decimals_dates_and_quoted_dialogue()

### Community 74 - "test_tts_adapter_contract.py"
Cohesion: 0.14
Nodes (6): _compute_onnx_threads(), _emit(), _init_pool_worker(), main(), _synthesize_one(), test_piper_onnx_thread_calculation_is_bounded()

### Community 75 - "os"
Cohesion: 0.18
Nodes (5): _emit(), _ensure_perth_watermarker(), _is_cuda_oom(), main(), _save_wav_atomic()

### Community 76 - "chunker.py"
Cohesion: 0.19
Nodes (7): _extract_preceding_token(), _find_clause_split(), _find_word_split(), _next_non_space_index(), _should_keep_together(), _split_oversized_sentence(), _split_sentences()

### Community 77 - "EdgeSettingsPanel"
Cohesion: 0.10
Nodes (6): format_edge_voice_label(), language_for_edge_voice(), EdgeSettingsPanel, create_default_registry(), EngineSettingsRegistry, RegisteredEnginePanel

### Community 78 - "test_full_workflow_e2e.py"
Cohesion: 0.24
Nodes (3): _ffprobe_info(), test_e2e_full_real_piper_download_pause_resume_cancel_and_cleanup(), _wait_until()

### Community 79 - "main.py"
Cohesion: 0.09
Nodes (4): EventBus, RecoveryReport, InstanceAlreadyRunningError, ChunkStatus

### Community 80 - "Decisions"
Cohesion: 0.17
Nodes (11): 1. Python Runtime Split (Verified 2026-12-07), 2. Hexagonal Architecture & Package Layout, 4. Engine-Specific Pipelines, 5. Ephemeral OS Processes & Guaranteed Zero RAM/VRAM Release, 8. Ubuntu XDG Packaging & Hybrid Weight Management, 9. Verification & Testing Architecture, Context, Decisions (+3 more)

### Community 83 - "ImportTxtUseCase"
Cohesion: 0.18
Nodes (3): ImportedText, ImportTxtUseCase, ValidatedTextLike

### Community 88 - "_TrustedHttpsRedirectHandler"
Cohesion: 0.20
Nodes (4): _extract_sha256_header(), _TrustedHttpsRedirectHandler, test_redirect_handler_blocks_untrusted_redirect_target(), test_redirect_handler_captures_x_linked_etag_and_ignores_cdn_etag()

### Community 89 - "test_main_window_headless.py"
Cohesion: 0.11
Nodes (10): _assert_siblings_non_overlapping(), _image_diff_percent(), test_dialogs_render_cleanly_without_overlap(), test_main_entrypoint_bootstraps_window_cleanly(), test_main_window_layout_geometry_no_clipping_and_visual_regression(), test_pause_all_visibility_tracks_active_jobs(), test_red_x_cancel_flow_eta_display_and_orchestrator_wake(), test_ui_event_loop_jitter_under_50ms_during_background_queued_updates() (+2 more)

### Community 91 - "validate_trusted_url"
Cohesion: 0.27
Nodes (4): UntrustedSourceError, validate_trusted_url(), test_validate_trusted_url_accepts_official_hf_https(), test_validate_trusted_url_rejects_untrusted_or_insecure_urls()

### Community 92 - "test_engine_panels.py"
Cohesion: 0.48
Nodes (4): _assert_no_chunk_override(), test_chatterbox_panel_target_languages_no_uk_and_no_chunk_override(), test_edge_panel_concurrency_1_to_5_default_3_and_no_chunk_override(), test_piper_panel_bounds_validation_and_no_chunk_override()

### Community 93 - "test_xdg_and_logging.py"
Cohesion: 0.21
Nodes (4): configure_jsonl_logger(), test_jsonl_logger_redacts_book_text_secrets_and_home_paths(), test_jsonl_logger_rotates_on_max_bytes(), test_xdg_paths_default_and_custom_env()

### Community 95 - "AGENT.md"
Cohesion: 0.29
Nodes (5): Architecture Boundaries (Strict), Core Invariants, Python Runtime Split (Verified on PyPI 2026-12-07), Ubuntu Lifecycle Scripts & Hybrid Weights, Verification Commands

### Community 99 - "redact_value"
Cohesion: 0.22
Nodes (3): redact_string(), redact_value(), RedactingJsonlFormatter

### Community 101 - ".current_engine_panel"
Cohesion: 0.13
Nodes (6): test_dynamic_panel_switching_and_ocp_fourth_mock_engine_registration(), __init__(), test_local_model_pill_and_info_button_visibility_per_engine(), test_mouse_wheel_never_changes_settings_but_dropdown_click_works(), test_popup_dialogs_are_single_instance_and_raised_on_repeat_click(), test_select_labels_default_desktop_dir_and_splitter_no_clipping()

### Community 107 - "Chunk"
Cohesion: 0.12
Nodes (6): Chunk, _FourthMockPipeline, test_edge_403_fatal_fails_fast_with_upgrade_hint(), test_edge_429_backoff_and_semaphore_concurrency(), test_edge_429_exhausted_raises_transient_error(), _write_mock_subprocess_worker()

### Community 109 - "build_container"
Cohesion: 0.18
Nodes (4): _handler(), AppContainer, build_container(), test_e2e_main_bootstrap_container_and_duplicate_instance_exit()

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 667 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `RuntimeMetrics`, `OomBanner`, `test_single_click_pause_and_in_place_updates_during_rapid_progress`, `.current_engine_panel`, `EngineSettingsPanel`, `._build_inspector_pane`, `test_full_workflow_e2e.py`, `main.py`, `QueueListWidget`, `SystemResources`, `HybridWeightsWidget`, `test_main_window_headless.py`, `XdgPaths`, `test_model_downloader.py`, `main_window.py`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 17 inferred relationships involving `Job` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Job` has 17 INFERRED edges - model-reasoned connections that need verification._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `Job` connect `Job` to `JobRepositoryPort`, `ValidationError`, `JobOrchestrator`, `QueueListWidget`, `test_orchestrator.py`, `main_window.py`, `AppPresenter`, `JobCardWidget`, `MainWindow`, `test_widgets_and_theme.py`, `TtsPipeline`, `Job`, `SqliteJobRepository`, `test_full_workflow_e2e.py`, `main.py`, `test_main_window_headless.py`, `_FakeRepo`, `test_single_click_pause_and_in_place_updates_during_rapid_progress`, `.current_engine_panel`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Are the 17 inferred relationships involving `MainWindow` (e.g. with `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` and `EngineSettingsPanel`) actually correct?**
  _`MainWindow` has 17 INFERRED edges - model-reasoned connections that need verification._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._