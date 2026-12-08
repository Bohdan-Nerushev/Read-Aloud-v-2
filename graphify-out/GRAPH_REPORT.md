# Graph Report - Read-Aloud-v-2  (2026-12-08)

## Corpus Check
- 124 files · ~65,102 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 5, .toml 1, .qss 1)

## Summary
- 1867 nodes · 4731 edges · 110 communities (61 shown, 49 thin omitted)
- Extraction: 81% EXTRACTED · 19% INFERRED · 0% AMBIGUOUS · INFERRED: 881 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0401f86e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- read-aloud-v-2
- Технічна специфікація TTS-модуля: Read-Aloud-v-2
- Read-Aloud v2
- Технічна специфікація TTS-модуля: Piper TTS для Read-Aloud-v-2
- Специфікація TTS-рушія: Edge TTS (`edge-tts`) для Read-Aloud-v-2
- 3. Варіанти реалізації та вибір архітектури
- 2. Вибір варіанта інтеграції та параметри синтезу
- 4. Локальне розгортання на Linux (Deployment)
- 5. Пайплайн обробки тексту та сегментації
- JobWorkspaceManager
- pytest
- ADDED Requirements
- Requirements
- JobStatus
- test_architecture_boundaries.py
- QueueListWidget
- _make_orchestrator
- TrustedModelDownloader
- EdgePipeline
- Chunk
- main_window.py
- test_lifecycle_scripts.py
- AppPresenter
- JobCardWidget
- SubprocessWorkerHost
- MainWindow
- QueueService
- test_e2e_workflows.py
- resource_monitor.py
- FatalError
- SystemResources
- EventBus
- HybridWeightsWidget
- TtsEnginePlugin
- ChatterboxPipeline
- install.sh
- ChatterboxPlugin
- _FourthMockPlugin
- _FourthMockPipeline
- downloader.py
- LogsDialog
- Requirement: Fixed Sentence-Preserving Text Chunking
- main.py
- update.sh
- test_pause_all_and_resume_all_requeues_paused_jobs_and_completes
- XdgPaths
- Requirement: Fixed Sentence-Preserving Text Chunking
- EngineSettingsPanel
- ChatterboxSettingsPanel
- ValidationError
- SqliteJobRepository
- PiperPlugin
- uninstall.sh
- ADDED Requirements
- piper_panel.py
- RuntimeMetrics
- chunker.py
- EdgeSettingsPanel
- test_e2e_full_real_piper_download_pause_resume_cancel_and_cleanup
- _RecordingPlugin
- Requirements
- .__init__
- .enqueue
- ValidatedTextLike
- .__init__
- Decisions
- EngineSnapshot
- ElidedLabel
- test_widgets_and_theme.py
- test_main_window_headless.py
- engine_panels/registry.py
- engine_panels/base.py
- test_engine_panels.py
- SingleInstanceLock
- ._bring_dialog_to_front
- Proposal
- logs.sh
- test_single_click_pause_and_in_place_updates_during_rapid_progress
- redact_value
- 2. Domain Layer, Validation & Fixed TextChunker
- .current_engine_panel
- configure_jsonl_logger
- test_red_x_cancel_flow_eta_display_and_orchestrator_wake
- SingleGpuSlotLock
- OomError
- EngineRegistry

## God Nodes (most connected - your core abstractions)
1. `Job` - 84 edges
2. `JobOrchestrator` - 72 edges
3. `JobStatus` - 69 edges
4. `Chunk` - 69 edges
5. `MainWindow` - 68 edges
6. `AppPresenter` - 68 edges
7. `ValidationError` - 46 edges
8. `EngineSnapshot` - 43 edges
9. `SqliteJobRepository` - 40 edges
10. `RuntimeMetrics` - 38 edges

## Surprising Connections (you probably didn't know these)
- `Risks / Trade-offs` --references--> `RecoveryService`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/design.md → src/read_aloud/application/recovery_service.py
- `9. Verification & Testing Architecture` --references--> `TextChunker`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/design.md → src/read_aloud/domain/chunker.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `MainWindow`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/main_window.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `JobCardWidget`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/widgets/job_card.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `LocalModelMetricsDialog`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/dialogs/metrics_dialog.py

## Import Cycles
- None detected.

## Communities (110 total, 49 thin omitted)

### Community 0 - "read-aloud-v-2"
Cohesion: 0.50
Nodes (5): poetry-core (>=2.0.0,<3.0.0), PySide6 (>=6.12.1,<7.0.0), E-book Loading & TTS Text Extraction, OpenSpec Config (spec-driven), read-aloud-v-2

### Community 1 - "Технічна специфікація TTS-модуля: Read-Aloud-v-2"
Cohesion: 0.09
Nodes (21): ADDED Requirements, Purpose, Requirement: Chatterbox CUDA Out-Of-Memory Handling and Fallback, Requirement: Chatterbox TTS Single GPU Worker and 23 Supported Languages, Requirement: Edge TTS Asyncio Pipeline with Configurable Concurrency, Requirement: Guaranteed Zero RAM and VRAM Retention on Stop, Requirement: Isolated Per-Engine Python Runtimes, Requirement: Open/Closed TTS Engine Extensibility (+13 more)

### Community 2 - "Read-Aloud v2"
Cohesion: 0.18
Nodes (10): Development & Testing, Hybrid Local Model Weights Setup, Installation (User-Local Ubuntu XDG), Publishing a New Release Tag, Python 3.15.2 / 3.14 / 3.12 Runtime Split, Read-Aloud v2, System Requirements (Ubuntu), Uninstalling (+2 more)

### Community 3 - "Технічна специфікація TTS-модуля: Piper TTS для Read-Aloud-v-2"
Cohesion: 0.09
Nodes (21): Purpose, Requirement: Chatterbox CUDA Out-Of-Memory Handling and Fallback, Requirement: Chatterbox TTS Single GPU Worker and 23 Supported Languages, Requirement: Edge TTS Asyncio Pipeline with Configurable Concurrency, Requirement: Guaranteed Zero RAM and VRAM Retention on Stop, Requirement: Isolated Per-Engine Python Runtimes, Requirement: Open/Closed TTS Engine Extensibility, Requirement: Piper TTS Parallel Synthesis Pipeline (+13 more)

### Community 5 - "3. Варіанти реалізації та вибір архітектури"
Cohesion: 0.10
Nodes (9): EventBus, _chunk_file_is_valid(), RecoveryReport, RecoveryService, WorkspacePort, EnqueueJobUseCase, JobRepositoryPort, AppContainer (+1 more)

### Community 7 - "2. Вибір варіанта інтеграції та параметри синтезу"
Cohesion: 0.11
Nodes (17): ADDED Requirements, Purpose, Requirement: Audio Export to MP3 or WAV with Output Renaming, Requirement: Crash Recovery on Application Restart, Requirement: Durable State Persistence in SQLite WAL, Requirement: Job Cancellation with Confirmation and Safe Cleanup, Requirement: Queue Ordering, Pause, Resume, and Global Control, Requirement: Unique ULID Job Identity and Isolated Workspace (+9 more)

### Community 8 - "4. Локальне розгортання на Linux (Deployment)"
Cohesion: 0.08
Nodes (17): TransientError, _append_silence_wav_atomic(), _compute_pcm_rms(), FfmpegAudioProcessor, _fsync_file(), _resolve_collision_safe_path(), _sanitize_stem(), _emit() (+9 more)

### Community 9 - "5. Пайплайн обробки тексту та сегментації"
Cohesion: 0.11
Nodes (17): job-queue-persistence Specification, Purpose, Requirement: Audio Export to MP3 or WAV with Output Renaming, Requirement: Crash Recovery on Application Restart, Requirement: Durable State Persistence in SQLite WAL, Requirement: Job Cancellation with Confirmation and Safe Cleanup, Requirement: Queue Ordering, Pause, Resume, and Global Control, Requirement: Unique ULID Job Identity and Isolated Workspace (+9 more)

### Community 10 - "JobWorkspaceManager"
Cohesion: 0.15
Nodes (8): atomic_write_bytes(), atomic_write_text(), JobWorkspaceManager, test_atomic_write_helpers_leave_no_tmp_files(), test_cleanup_tmp_files_removes_only_tmp_artifacts(), test_delete_workspace_removes_confined_dir_and_rejects_escapes(), test_duplicate_filename_imports_get_distinct_ulid_workspaces(), test_save_and_load_chunks_is_atomic_and_round_trips()

### Community 11 - "pytest"
Cohesion: 0.08
Nodes (23): _default_rate_for(), EtaEstimator, format_eta(), _normalize_device_bucket(), resolve_job_device_bucket(), _decode_utf8_or_cp1251(), _reject_binary_bytes(), validate_and_read_txt() (+15 more)

### Community 12 - "ADDED Requirements"
Cohesion: 0.12
Nodes (15): ADDED Requirements, Purpose, Requirement: File Display, Output Directory Selection, and Queue Controls, Requirement: Headless PySide6 Visual and Geometry Verification, Requirement: Hybrid Local Model Weights Management in UI, Requirement: Local Model Status Indicator and Detailed Metrics Dialog, Requirement: Pluggable Engine Selector and Engine-Specific Settings Panels, Requirement: Single Dark Audio Workstation Visual Theme (+7 more)

### Community 13 - "Requirements"
Cohesion: 0.12
Nodes (15): desktop-ui-studio Specification, Purpose, Requirement: File Display, Output Directory Selection, and Queue Controls, Requirement: Headless PySide6 Visual and Geometry Verification, Requirement: Hybrid Local Model Weights Management in UI, Requirement: Local Model Status Indicator and Detailed Metrics Dialog, Requirement: Pluggable Engine Selector and Engine-Specific Settings Panels, Requirement: Single Dark Audio Workstation Visual Theme (+7 more)

### Community 14 - "JobStatus"
Cohesion: 0.13
Nodes (4): _engine_binding_key(), JobOrchestrator, _handler(), JobStatus

### Community 15 - "test_architecture_boundaries.py"
Cohesion: 0.24
Nodes (5): AppConfig, _iter_imported_modules(), test_domain_and_application_have_zero_ui_or_tts_sdk_imports(), test_domain_configs_lock_chunk_bounds_without_override(), test_job_status_contains_all_required_states()

### Community 23 - "_make_orchestrator"
Cohesion: 0.18
Nodes (5): _assert_no_surviving_children(), _make_orchestrator(), test_sequential_chatterbox_gpu_to_piper_cpu_to_edge_switching_and_rss_delta(), test_zero_surviving_children_across_completion_pause_cancel_and_manual_unload(), _write_worker_with_memory_alloc()

### Community 25 - "TrustedModelDownloader"
Cohesion: 0.05
Nodes (24): build_chatterbox_manifest(), build_piper_manifest(), _DownloadCancelled, DownloadFileSpec, _extract_sha256_header(), _safe_target_path(), _TrustedHttpsRedirectHandler, TrustedModelDownloader (+16 more)

### Community 26 - "EdgePipeline"
Cohesion: 0.07
Nodes (8): classify_edge_error(), EdgePipeline, _run_all(), _task(), _extract_http_status(), _extract_retry_after(), EdgePlugin, create_pipeline()

### Community 28 - "Chunk"
Cohesion: 0.13
Nodes (17): _FakeAudioProcessor, _FakeEventBus, _FakeMonitor, _FakeRepo, _make_job(), _RecordingPlugin, test_background_runner_auto_starts_on_enqueue_and_wake(), test_background_runner_pause_unloads_and_resume_reloads_keeping_progress() (+9 more)

### Community 32 - "test_lifecycle_scripts.py"
Cohesion: 0.12
Nodes (23): _compute_onnx_threads(), _emit(), _init_pool_worker(), main(), _synthesize_one(), test_piper_onnx_thread_calculation_is_bounded(), _create_fake_github_release_tarball(), _create_fake_python_tarball() (+15 more)

### Community 42 - "SubprocessWorkerHost"
Cohesion: 0.12
Nodes (6): FatalError, _any_pid_alive(), _is_pid_alive(), SubprocessWorkerHost, test_worker_host_graceful_shutdown_and_resource_monitor(), test_worker_host_sigkill_kills_stubborn_process_group_within_3s()

### Community 44 - "QueueService"
Cohesion: 0.13
Nodes (4): QueueService, ReorderQueueUseCase, Job, test_import_enqueue_snapshot_immutability_and_reorder()

### Community 45 - "test_e2e_workflows.py"
Cohesion: 0.11
Nodes (11): _ffprobe_info(), _generate_sine_wav_bytes(), _make_stack(), test_e2e_chatterbox_cuda_oom_clean_kill_and_one_click_cpu_fallback(), test_e2e_edge_429_recovery_and_403_fail_fast_with_upgrade_hint(), test_e2e_main_bootstrap_container_and_duplicate_instance_exit(), test_e2e_pause_resume_reorder_and_confirmed_cancel_deletes_workspace(), test_e2e_sigkill_crash_recovery_reuses_completed_chunks_only() (+3 more)

### Community 46 - "resource_monitor.py"
Cohesion: 0.11
Nodes (16): Hexagonal Architecture Overview, _collect_alive_tree_pids(), _query_gpu_summary_nvidia_smi(), _query_gpu_summary_pynvml(), _query_vram_nvidia_smi(), _query_vram_pynvml(), ResourceMonitor, _sample_cpu_metrics() (+8 more)

### Community 48 - "SystemResources"
Cohesion: 0.17
Nodes (9): SystemResources, _format_cpu(), _format_disk(), _format_gpu(), _format_gpu_vram(), _format_ram(), _format_swap(), _format_temps() (+1 more)

### Community 51 - "TtsEnginePlugin"
Cohesion: 0.10
Nodes (4): AudioProcessorPort, ModelDownloaderPort, MonitorPort, TtsPipeline

### Community 53 - "install.sh"
Cohesion: 0.23
Nodes (23): check_dependencies(), check_python_minor(), ensure_python_runtime(), err(), find_python312(), find_python314(), find_python315(), install_launcher_and_desktop() (+15 more)

### Community 55 - "_FourthMockPlugin"
Cohesion: 0.12
Nodes (3): _FourthMockPipeline, _FourthMockPlugin, _MockEdgeCommunicate

### Community 59 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): ADDED Requirements, Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 60 - "main.py"
Cohesion: 0.10
Nodes (5): ExportConfig, InstanceAlreadyRunningError, Chunk, ChunkStatus, _row_to_chunk()

### Community 61 - "update.sh"
Cohesion: 0.31
Nodes (16): acquire_lock(), atomic_swap_current(), err(), find_python315(), log(), main(), normalize_tag(), prune_old_releases() (+8 more)

### Community 62 - "test_pause_all_and_resume_all_requeues_paused_jobs_and_completes"
Cohesion: 0.13
Nodes (4): _on_completed(), _on_status(), test_pause_all_and_resume_all_requeues_paused_jobs_and_completes(), test_startup_failure_marks_job_failed_without_spinning()

### Community 63 - "XdgPaths"
Cohesion: 0.18
Nodes (5): _env_path(), _expand_xdg_user_dir_value(), resolve_user_desktop_dir(), XdgPaths, _run_logs_cli()

### Community 64 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Requirements, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 68 - "ValidationError"
Cohesion: 0.14
Nodes (3): ControlJobUseCase, ValidationError, test_control_job_pause_resume_retry_cancel_and_global_pause()

### Community 69 - "SqliteJobRepository"
Cohesion: 0.15
Nodes (8): StorageError, SqliteJobRepository, _utc_now_iso(), test_recovery_service_reconciles_mid_job_crash_and_tmp_files(), _make_job(), test_job_and_chunk_crud_snapshot_and_cascade_delete(), test_queue_ordering_and_app_state_persist_across_reopen(), test_sqlite_repo_implements_port_and_enables_wal_pragmas()

### Community 71 - "uninstall.sh"
Cohesion: 0.50
Nodes (7): check_not_running(), confirm_purge(), err(), log(), main(), uninstall.sh script, usage()

### Community 72 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Scenario: Launching a second application instance (+5 more)

### Community 73 - "piper_panel.py"
Cohesion: 0.14
Nodes (4): missing_piper_voice_files(), language_for_piper_voice(), EngineRequirementsInfo, _validate_piper_weights()

### Community 74 - "RuntimeMetrics"
Cohesion: 0.15
Nodes (5): RuntimeMetrics, ModelStatusPill, test_ui_event_loop_jitter_under_50ms_during_background_queued_updates(), background_emitter(), test_metrics_dialog_escaped_ampersand_and_live_unload()

### Community 76 - "chunker.py"
Cohesion: 0.11
Nodes (13): _extract_preceding_token(), _find_clause_split(), _find_word_split(), _next_non_space_index(), _should_keep_together(), _split_oversized_sentence(), _split_sentences(), TextChunker (+5 more)

### Community 77 - "EdgeSettingsPanel"
Cohesion: 0.24
Nodes (3): format_edge_voice_label(), EdgeSettingsPanel, test_voice_labels_have_no_redundant_language_prefix()

### Community 78 - "test_e2e_full_real_piper_download_pause_resume_cancel_and_cleanup"
Cohesion: 0.22
Nodes (3): _ffprobe_info(), test_e2e_full_real_piper_download_pause_resume_cancel_and_cleanup(), _wait_until()

### Community 80 - "Requirements"
Cohesion: 0.14
Nodes (13): linux-packaging-operations Specification, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Requirements (+5 more)

### Community 83 - "ValidatedTextLike"
Cohesion: 0.18
Nodes (3): ImportedText, ImportTxtUseCase, ValidatedTextLike

### Community 85 - "Decisions"
Cohesion: 0.17
Nodes (11): 1. Python Runtime Split (Verified 2026-12-07), 2. Hexagonal Architecture & Package Layout, 5. Ephemeral OS Processes & Guaranteed Zero RAM/VRAM Release, 6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export, 8. Ubuntu XDG Packaging & Hybrid Weight Management, 9. Verification & Testing Architecture, Context, Decisions (+3 more)

### Community 86 - "EngineSnapshot"
Cohesion: 0.16
Nodes (5): ExportFormat, EngineSnapshot, _row_to_job(), _sample_job(), test_queue_list_and_job_card_states()

### Community 87 - "ElidedLabel"
Cohesion: 0.16
Nodes (4): 7. UI Design Contract: Dark Audio Workstation, 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager, CancelJobDialog, ElidedLabel

### Community 88 - "test_widgets_and_theme.py"
Cohesion: 0.15
Nodes (5): load_dark_workstation_qss(), test_dark_workstation_qss_tokens_fonts_spinbox_and_focus_ring(), test_hybrid_weights_widget_download_and_local_dir_validation(), test_logs_dialog_empty_live_refresh_selectable_and_copyable(), test_model_status_pill_reflects_active_and_inactive_metrics()

### Community 89 - "test_main_window_headless.py"
Cohesion: 0.15
Nodes (8): _assert_siblings_non_overlapping(), _image_diff_percent(), test_dialogs_render_cleanly_without_overlap(), test_header_displays_app_logo_before_title(), test_main_entrypoint_bootstraps_window_cleanly(), test_main_window_layout_geometry_no_clipping_and_visual_regression(), test_pause_all_visibility_tracks_active_jobs(), test_weights_download_layout_no_overlap_or_clipping()

### Community 90 - "engine_panels/registry.py"
Cohesion: 0.08
Nodes (9): Architecture Boundaries (Strict), Core Invariants, Python Runtime Split (Verified on PyPI 2026-12-07), Ubuntu Lifecycle Scripts & Hybrid Weights, Verification Commands, language_for_edge_voice(), create_default_registry(), EngineSettingsRegistry (+1 more)

### Community 91 - "engine_panels/base.py"
Cohesion: 0.23
Nodes (4): disable_wheel_change(), disable_wheel_for_settings(), _get_no_wheel_filter(), _NoWheelChangeFilter

### Community 92 - "test_engine_panels.py"
Cohesion: 0.48
Nodes (4): _assert_no_chunk_override(), test_chatterbox_panel_target_languages_no_uk_and_no_chunk_override(), test_edge_panel_concurrency_1_to_5_default_3_and_no_chunk_override(), test_piper_panel_bounds_validation_and_no_chunk_override()

### Community 94 - "SingleInstanceLock"
Cohesion: 0.17
Nodes (5): SingleInstanceLock, _extract_logs_subcommand_args(), main(), get_app_icon(), test_single_instance_lock_rejects_duplicate_and_releases()

### Community 96 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 99 - "redact_value"
Cohesion: 0.22
Nodes (3): redact_string(), redact_value(), RedactingJsonlFormatter

### Community 100 - "2. Domain Layer, Validation & Fixed TextChunker"
Cohesion: 0.29
Nodes (6): 1. Project Scaffold, Dependencies & XDG Foundations, 2. Domain Layer, Validation & Fixed TextChunker, 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export, 6. Ubuntu XDG Lifecycle Scripts & Documentation, 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification, Tasks

### Community 101 - ".current_engine_panel"
Cohesion: 0.16
Nodes (4): test_dynamic_panel_switching_and_ocp_fourth_mock_engine_registration(), __init__(), test_mouse_wheel_never_changes_settings_but_dropdown_click_works(), test_select_labels_default_desktop_dir_and_splitter_no_clipping()

### Community 104 - "configure_jsonl_logger"
Cohesion: 0.27
Nodes (4): configure_jsonl_logger(), test_jsonl_logger_redacts_book_text_secrets_and_home_paths(), test_jsonl_logger_rotates_on_max_bytes(), test_xdg_paths_default_and_custom_env()

### Community 107 - "SingleGpuSlotLock"
Cohesion: 0.14
Nodes (8): SingleGpuSlotLock, test_chatterbox_languages_and_cuda_oom_clean_kill(), test_edge_403_fatal_fails_fast_with_upgrade_hint(), test_edge_429_backoff_and_semaphore_concurrency(), test_edge_429_exhausted_raises_transient_error(), test_tts_adapter_contract(), _write_mock_subprocess_worker(), test_single_gpu_slot_lock_enforces_exclusivity()

### Community 108 - "OomError"
Cohesion: 0.25
Nodes (5): 4. Engine-Specific Pipelines, 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines, OomError, ReadAloudError, _raise_oom()

### Community 110 - "EngineRegistry"
Cohesion: 0.12
Nodes (6): 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration, _resolve_device_label(), TtsEnginePlugin, EngineRegistry, create_engine_registry(), test_engine_registry_register_and_entry_points_discovery()

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 704 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **49 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Job` connect `QueueService` to `3. Варіанти реалізації та вибір архітектури`, `pytest`, `JobStatus`, `QueueListWidget`, `Chunk`, `main_window.py`, `AppPresenter`, `JobCardWidget`, `MainWindow`, `resource_monitor.py`, `main.py`, `ValidationError`, `SqliteJobRepository`, `.refresh_jobs`, `test_e2e_full_real_piper_download_pause_resume_cancel_and_cleanup`, `.enqueue`, `EngineSnapshot`, `test_main_window_headless.py`, `._on_jobs_updated`, `test_single_click_pause_and_in_place_updates_during_rapid_progress`, `2. Domain Layer, Validation & Fixed TextChunker`, `.current_engine_panel`, `test_red_x_cancel_flow_eta_display_and_orchestrator_wake`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Are the 25 inferred relationships involving `Job` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Job` has 25 INFERRED edges - model-reasoned connections that need verification._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Технічна специфікація TTS-модуля: Read-Aloud-v-2` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `Chunk` connect `main.py` to `3. Варіанти реалізації та вибір архітектури`, `JobWorkspaceManager`, `EdgePipeline`, `Chunk`, `QueueService`, `resource_monitor.py`, `FatalError`, `TtsEnginePlugin`, `ChatterboxPipeline`, `_FourthMockPlugin`, `_FourthMockPipeline`, `test_pause_all_and_resume_all_requeues_paused_jobs_and_completes`, `SqliteJobRepository`, `chunker.py`, `_RecordingPlugin`, `ValidatedTextLike`, `2. Domain Layer, Validation & Fixed TextChunker`, `typing`, `SingleGpuSlotLock`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Are the 33 inferred relationships involving `JobOrchestrator` (e.g. with `Core Invariants` and `3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration`) actually correct?**
  _`JobOrchestrator` has 33 INFERRED edges - model-reasoned connections that need verification._
- **Should `Технічна специфікація TTS-модуля: Piper TTS для Read-Aloud-v-2` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._