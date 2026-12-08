# Graph Report - Read-Aloud-v-2  (2026-12-08)

## Corpus Check
- 124 files · ~65,459 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 5, .toml 1, .qss 1)

## Summary
- 1877 nodes · 4739 edges · 110 communities (66 shown, 44 thin omitted)
- Extraction: 82% EXTRACTED · 18% INFERRED · 0% AMBIGUOUS · INFERRED: 873 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5f7b5e97`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- read-aloud-v-2
- Технічна специфікація TTS-модуля: Read-Aloud-v-2
- Read-Aloud v2
- Технічна специфікація TTS-модуля: Piper TTS для Read-Aloud-v-2
- Специфікація TTS-рушія: Edge TTS (`edge-tts`) для Read-Aloud-v-2
- 3. Варіанти реалізації та вибір архітектури
- test_memory_and_vram.py
- 2. Вибір варіанта інтеграції та параметри синтезу
- FfmpegAudioProcessor
- 5. Пайплайн обробки тексту та сегментації
- JobWorkspaceManager
- pytest
- ADDED Requirements
- Requirements
- JobStatus
- test_tts_adapter_contract.py
- ElidedLabel
- _make_orchestrator
- build_piper_manifest
- EdgePipeline
- Chunk
- main_window.py
- test_lifecycle_scripts.py
- AppPresenter
- TextChunker
- SubprocessWorkerHost
- MainWindow
- build_container
- JobStatus
- resource_monitor.py
- FatalError
- SystemResources
- EventBus
- HybridWeightsWidget
- TtsEnginePlugin
- ChatterboxPipeline
- install.sh
- test_worker_host_and_registry.py
- _FourthMockPlugin
- _FourthMockPipeline
- downloader.py
- Path
- Requirement: Fixed Sentence-Preserving Text Chunking
- pathlib
- update.sh
- test_pause_all_and_resume_all_requeues_paused_jobs_and_completes
- XdgPaths
- Requirement: Fixed Sentence-Preserving Text Chunking
- EngineSettingsPanel
- OomBanner
- ChatterboxSettingsPanel
- Job
- SqliteJobRepository
- PiperPlugin
- uninstall.sh
- ADDED Requirements
- _TrustedHttpsRedirectHandler
- RuntimeMetrics
- .refresh_jobs
- chunker.py
- TrustedModelDownloader
- validate_trusted_url
- _RecordingPlugin
- Requirements
- .__init__
- ResourceMonitor
- ValidatedTextLike
- .__init__
- Decisions
- _FakeResponse
- AGENT.md
- test_widgets_and_theme.py
- test_main_window_headless.py
- engine_panels/registry.py
- _NoWheelChangeFilter
- test_engine_panels.py
- _populate_demo_state
- ._bring_dialog_to_front
- Proposal
- logs.sh
- test_single_click_pause_and_in_place_updates_during_rapid_progress
- redact_value
- ExportConfig
- .current_engine_panel
- json
- test_red_x_cancel_flow_eta_display_and_orchestrator_wake
- edge/pipeline.py
- SingleGpuSlotLock
- OomError
- EngineRegistry

## God Nodes (most connected - your core abstractions)
1. `Job` - 84 edges
2. `JobOrchestrator` - 72 edges
3. `JobStatus` - 69 edges
4. `AppPresenter` - 68 edges
5. `MainWindow` - 68 edges
6. `Chunk` - 66 edges
7. `ValidationError` - 46 edges
8. `EngineSnapshot` - 43 edges
9. `SqliteJobRepository` - 40 edges
10. `RuntimeMetrics` - 38 edges

## Surprising Connections (you probably didn't know these)
- `4. Engine-Specific Pipelines` --references--> `OomError`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/design.md → src/read_aloud/domain/errors.py
- `Risks / Trade-offs` --references--> `RecoveryService`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/design.md → src/read_aloud/application/recovery_service.py
- `9. Verification & Testing Architecture` --references--> `TextChunker`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/design.md → src/read_aloud/domain/chunker.py
- `4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines` --references--> `SubprocessWorkerHost`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/tasks.md → src/read_aloud/infrastructure/tts/worker_host.py
- `Hexagonal Architecture Overview` --references--> `SubprocessWorkerHost`  [INFERRED]
  README.md → src/read_aloud/infrastructure/tts/worker_host.py

## Import Cycles
- None detected.

## Communities (110 total, 44 thin omitted)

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

### Community 4 - "Специфікація TTS-рушія: Edge TTS (`edge-tts`) для Read-Aloud-v-2"
Cohesion: 0.12
Nodes (6): format_piper_voice_label(), language_for_piper_voice(), EngineRequirementsInfo, PiperSettingsPanel, _validate_piper_weights(), test_voice_labels_have_no_redundant_language_prefix()

### Community 5 - "3. Варіанти реалізації та вибір архітектури"
Cohesion: 0.08
Nodes (8): 6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export, _chunk_file_is_valid(), RecoveryReport, RecoveryService, WorkspacePort, EnqueueJobUseCase, ChunkStatus, JobRepositoryPort

### Community 6 - "test_memory_and_vram.py"
Cohesion: 0.17
Nodes (9): _append_silence_wav_atomic(), _compute_pcm_rms(), _generate_sine_wav_bytes(), _generate_sine_wav_bytes(), _ffprobe_json(), test_export_audiobook_mp3_and_wav_with_collision_safe_suffixes(), test_post_process_chunk_normalizes_and_appends_sentence_or_paragraph_silence(), test_validate_chunk_audio_accepts_valid_and_rejects_anomalies() (+1 more)

### Community 7 - "2. Вибір варіанта інтеграції та параметри синтезу"
Cohesion: 0.11
Nodes (17): ADDED Requirements, Purpose, Requirement: Audio Export to MP3 or WAV with Output Renaming, Requirement: Crash Recovery on Application Restart, Requirement: Durable State Persistence in SQLite WAL, Requirement: Job Cancellation with Confirmation and Safe Cleanup, Requirement: Queue Ordering, Pause, Resume, and Global Control, Requirement: Unique ULID Job Identity and Isolated Workspace (+9 more)

### Community 8 - "FfmpegAudioProcessor"
Cohesion: 0.18
Nodes (5): 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export, FfmpegAudioProcessor, _fsync_file(), _resolve_collision_safe_path(), _sanitize_stem()

### Community 9 - "5. Пайплайн обробки тексту та сегментації"
Cohesion: 0.11
Nodes (17): job-queue-persistence Specification, Purpose, Requirement: Audio Export to MP3 or WAV with Output Renaming, Requirement: Crash Recovery on Application Restart, Requirement: Durable State Persistence in SQLite WAL, Requirement: Job Cancellation with Confirmation and Safe Cleanup, Requirement: Queue Ordering, Pause, Resume, and Global Control, Requirement: Unique ULID Job Identity and Isolated Workspace (+9 more)

### Community 10 - "JobWorkspaceManager"
Cohesion: 0.15
Nodes (8): atomic_write_bytes(), atomic_write_text(), JobWorkspaceManager, test_atomic_write_helpers_leave_no_tmp_files(), test_cleanup_tmp_files_removes_only_tmp_artifacts(), test_delete_workspace_removes_confined_dir_and_rejects_escapes(), test_duplicate_filename_imports_get_distinct_ulid_workspaces(), test_save_and_load_chunks_is_atomic_and_round_trips()

### Community 11 - "pytest"
Cohesion: 0.09
Nodes (21): _default_rate_for(), EtaEstimator, _normalize_device_bucket(), resolve_job_device_bucket(), _decode_utf8_or_cp1251(), _reject_binary_bytes(), validate_and_read_txt(), ValidatedText (+13 more)

### Community 12 - "ADDED Requirements"
Cohesion: 0.12
Nodes (15): ADDED Requirements, Purpose, Requirement: File Display, Output Directory Selection, and Queue Controls, Requirement: Headless PySide6 Visual and Geometry Verification, Requirement: Hybrid Local Model Weights Management in UI, Requirement: Local Model Status Indicator and Detailed Metrics Dialog, Requirement: Pluggable Engine Selector and Engine-Specific Settings Panels, Requirement: Single Dark Audio Workstation Visual Theme (+7 more)

### Community 13 - "Requirements"
Cohesion: 0.12
Nodes (15): desktop-ui-studio Specification, Purpose, Requirement: File Display, Output Directory Selection, and Queue Controls, Requirement: Headless PySide6 Visual and Geometry Verification, Requirement: Hybrid Local Model Weights Management in UI, Requirement: Local Model Status Indicator and Detailed Metrics Dialog, Requirement: Pluggable Engine Selector and Engine-Specific Settings Panels, Requirement: Single Dark Audio Workstation Visual Theme (+7 more)

### Community 14 - "JobStatus"
Cohesion: 0.13
Nodes (3): _engine_binding_key(), JobOrchestrator, _handler()

### Community 15 - "test_tts_adapter_contract.py"
Cohesion: 0.17
Nodes (6): _compute_onnx_threads(), _emit(), _init_pool_worker(), main(), _synthesize_one(), test_piper_onnx_thread_calculation_is_bounded()

### Community 16 - "ElidedLabel"
Cohesion: 0.06
Nodes (7): 7. UI Design Contract: Dark Audio Workstation, 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager, CancelJobDialog, ElidedLabel, _build_media_icon(), JobCardWidget, QueueListWidget

### Community 23 - "_make_orchestrator"
Cohesion: 0.18
Nodes (5): _assert_no_surviving_children(), _make_orchestrator(), test_sequential_chatterbox_gpu_to_piper_cpu_to_edge_switching_and_rss_delta(), test_zero_surviving_children_across_completion_pause_cancel_and_manual_unload(), _write_worker_with_memory_alloc()

### Community 25 - "build_piper_manifest"
Cohesion: 0.20
Nodes (8): build_piper_manifest(), _FakeOpener, test_downloader_cancel_stops_transfer_and_cleans_tmp(), test_downloader_rejects_sha256_mismatch_and_cleans_tmp(), test_downloader_skips_already_downloaded_weights_with_zero_http_requests(), test_downloader_verifies_sha256_and_writes_atomically(), test_main_window_download_and_delete_weights_flow_for_piper_and_chatterbox(), test_main_window_download_button_wires_to_trusted_downloader()

### Community 26 - "EdgePipeline"
Cohesion: 0.08
Nodes (5): EdgePipeline, _run_all(), _task(), EdgePlugin, create_pipeline()

### Community 28 - "Chunk"
Cohesion: 0.12
Nodes (17): Chunk, _FakeAudioProcessor, _FakeEventBus, _FakeMonitor, _FakeRepo, _make_job(), _RecordingPlugin, test_background_runner_auto_starts_on_enqueue_and_wake() (+9 more)

### Community 31 - "main_window.py"
Cohesion: 0.10
Nodes (5): DeleteWeightsDialog, EngineRequirementsDialog, disable_wheel_for_settings(), load_dark_workstation_qss(), test_dark_workstation_qss_tokens_fonts_spinbox_and_focus_ring()

### Community 32 - "test_lifecycle_scripts.py"
Cohesion: 0.17
Nodes (17): _create_fake_github_release_tarball(), _create_fake_python_tarball(), _make_mock_python(), _run_script(), _sandbox_env(), test_install_and_update_from_github_tags_and_already_up_to_date(), test_install_downloads_missing_python_locally_without_touching_system_bin(), test_install_dry_run_makes_no_filesystem_changes() (+9 more)

### Community 35 - "TextChunker"
Cohesion: 0.23
Nodes (6): TextChunker, test_chunker_bounds_are_locked_without_override(), test_multilingual_prose_preserves_sentences_and_window(), test_oversized_sentence_splits_on_clause_then_word_boundary(), test_paragraph_end_metadata_marks_each_paragraph_boundary(), test_preserves_abbreviations_decimals_dates_and_quoted_dialogue()

### Community 42 - "SubprocessWorkerHost"
Cohesion: 0.14
Nodes (8): _any_pid_alive(), _is_pid_alive(), SubprocessWorkerHost, test_gpu_vram_zero_mib_after_worker_shutdown(), test_worker_host_accepts_heartbeats_until_final_response(), test_worker_host_enforces_max_timeout_even_with_heartbeats(), test_worker_host_graceful_shutdown_and_resource_monitor(), test_worker_host_sigkill_kills_stubborn_process_group_within_3s()

### Community 44 - "build_container"
Cohesion: 0.22
Nodes (4): ImportTxtUseCase, AppContainer, build_container(), test_import_enqueue_snapshot_immutability_and_reorder()

### Community 45 - "JobStatus"
Cohesion: 0.14
Nodes (16): Hexagonal Architecture Overview, ExportFormat, EngineSnapshot, JobStatus, _row_to_chunk(), _row_to_job(), _ffprobe_info(), _make_stack() (+8 more)

### Community 46 - "resource_monitor.py"
Cohesion: 0.14
Nodes (12): _collect_alive_tree_pids(), _query_gpu_summary_nvidia_smi(), _query_gpu_summary_pynvml(), _query_vram_nvidia_smi(), _sample_cpu_metrics(), _sample_cpu_temp_c(), _sample_disk_metrics(), _sample_gpu_metrics() (+4 more)

### Community 48 - "SystemResources"
Cohesion: 0.16
Nodes (9): SystemResources, _format_cpu(), _format_disk(), _format_gpu(), _format_gpu_vram(), _format_ram(), _format_swap(), _format_temps() (+1 more)

### Community 53 - "install.sh"
Cohesion: 0.23
Nodes (23): check_dependencies(), check_python_minor(), ensure_python_runtime(), err(), find_python312(), find_python314(), find_python315(), install_launcher_and_desktop() (+15 more)

### Community 54 - "test_worker_host_and_registry.py"
Cohesion: 0.15
Nodes (3): test_chatterbox_pipeline_adaptive_ipc_timeout(), test_engine_registry_register_and_entry_points_discovery(), test_single_gpu_slot_lock_enforces_exclusivity()

### Community 55 - "_FourthMockPlugin"
Cohesion: 0.08
Nodes (7): _FourthMockPipeline, _FourthMockPlugin, _MockEdgeCommunicate, test_edge_403_fatal_fails_fast_with_upgrade_hint(), test_edge_429_backoff_and_semaphore_concurrency(), test_edge_429_exhausted_raises_transient_error(), _write_mock_subprocess_worker()

### Community 57 - "downloader.py"
Cohesion: 0.15
Nodes (4): build_chatterbox_manifest(), missing_piper_voice_files(), test_build_manifests_and_reject_invalid_piper_voice(), test_chatterbox_partial_download_fetches_only_missing_files()

### Community 58 - "Path"
Cohesion: 0.26
Nodes (3): _DownloadCancelled, DownloadFileSpec, _safe_target_path()

### Community 59 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): ADDED Requirements, Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 60 - "pathlib"
Cohesion: 0.07
Nodes (6): ImportedText, AppConfig, _iter_imported_modules(), test_domain_and_application_have_zero_ui_or_tts_sdk_imports(), test_domain_configs_lock_chunk_bounds_without_override(), test_job_status_contains_all_required_states()

### Community 61 - "update.sh"
Cohesion: 0.31
Nodes (16): acquire_lock(), atomic_swap_current(), err(), find_python315(), log(), main(), normalize_tag(), prune_old_releases() (+8 more)

### Community 62 - "test_pause_all_and_resume_all_requeues_paused_jobs_and_completes"
Cohesion: 0.13
Nodes (4): _on_completed(), _on_status(), test_pause_all_and_resume_all_requeues_paused_jobs_and_completes(), test_startup_failure_marks_job_failed_without_spinning()

### Community 63 - "XdgPaths"
Cohesion: 0.05
Nodes (20): InstanceAlreadyRunningError, ChatterboxPlugin, _is_real_number(), _env_path(), _expand_xdg_user_dir_value(), resolve_user_desktop_dir(), SingleInstanceLock, XdgPaths (+12 more)

### Community 64 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Requirements, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 65 - "EngineSettingsPanel"
Cohesion: 0.09
Nodes (4): configure_combo_box(), disable_wheel_change(), EngineSettingsPanel, _get_no_wheel_filter()

### Community 67 - "ChatterboxSettingsPanel"
Cohesion: 0.15
Nodes (3): missing_chatterbox_files(), ChatterboxSettingsPanel, _validate_chatterbox_weights()

### Community 68 - "Job"
Cohesion: 0.10
Nodes (6): QueueService, ControlJobUseCase, ReorderQueueUseCase, ValidationError, Job, test_control_job_pause_resume_retry_cancel_and_global_pause()

### Community 69 - "SqliteJobRepository"
Cohesion: 0.14
Nodes (8): StorageError, SqliteJobRepository, _utc_now_iso(), test_recovery_service_reconciles_mid_job_crash_and_tmp_files(), _make_job(), test_job_and_chunk_crud_snapshot_and_cascade_delete(), test_queue_ordering_and_app_state_persist_across_reopen(), test_sqlite_repo_implements_port_and_enables_wal_pragmas()

### Community 71 - "uninstall.sh"
Cohesion: 0.50
Nodes (7): check_not_running(), confirm_purge(), err(), log(), main(), uninstall.sh script, usage()

### Community 72 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Scenario: Launching a second application instance (+5 more)

### Community 73 - "_TrustedHttpsRedirectHandler"
Cohesion: 0.20
Nodes (4): _extract_sha256_header(), _TrustedHttpsRedirectHandler, test_redirect_handler_blocks_untrusted_redirect_target(), test_redirect_handler_captures_x_linked_etag_and_ignores_cdn_etag()

### Community 74 - "RuntimeMetrics"
Cohesion: 0.17
Nodes (4): RuntimeMetrics, ModelStatusPill, test_ui_event_loop_jitter_under_50ms_during_background_queued_updates(), background_emitter()

### Community 76 - "chunker.py"
Cohesion: 0.19
Nodes (7): _extract_preceding_token(), _find_clause_split(), _find_word_split(), _next_non_space_index(), _should_keep_together(), _split_oversized_sentence(), _split_sentences()

### Community 78 - "validate_trusted_url"
Cohesion: 0.27
Nodes (4): UntrustedSourceError, validate_trusted_url(), test_validate_trusted_url_accepts_official_hf_https(), test_validate_trusted_url_rejects_untrusted_or_insecure_urls()

### Community 80 - "Requirements"
Cohesion: 0.14
Nodes (13): linux-packaging-operations Specification, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Requirements (+5 more)

### Community 82 - "ResourceMonitor"
Cohesion: 0.22
Nodes (3): _query_vram_pynvml(), ResourceMonitor, _worker()

### Community 85 - "Decisions"
Cohesion: 0.17
Nodes (11): 1. Python Runtime Split (Verified 2026-12-07), 2. Hexagonal Architecture & Package Layout, 4. Engine-Specific Pipelines, 5. Ephemeral OS Processes & Guaranteed Zero RAM/VRAM Release, 8. Ubuntu XDG Packaging & Hybrid Weight Management, 9. Verification & Testing Architecture, Context, Decisions (+3 more)

### Community 87 - "AGENT.md"
Cohesion: 0.29
Nodes (5): Architecture Boundaries (Strict), Core Invariants, Python Runtime Split (Verified on PyPI 2026-12-07), Ubuntu Lifecycle Scripts & Hybrid Weights, Verification Commands

### Community 88 - "test_widgets_and_theme.py"
Cohesion: 0.18
Nodes (4): test_hybrid_weights_widget_download_and_local_dir_validation(), test_logs_dialog_empty_live_refresh_selectable_and_copyable(), test_metrics_dialog_escaped_ampersand_and_live_unload(), test_model_status_pill_reflects_active_and_inactive_metrics()

### Community 89 - "test_main_window_headless.py"
Cohesion: 0.16
Nodes (8): _assert_siblings_non_overlapping(), _image_diff_percent(), test_dialogs_render_cleanly_without_overlap(), test_header_displays_app_logo_before_title(), test_main_entrypoint_bootstraps_window_cleanly(), test_main_window_layout_geometry_no_clipping_and_visual_regression(), test_pause_all_visibility_tracks_active_jobs(), test_weights_download_layout_no_overlap_or_clipping()

### Community 90 - "engine_panels/registry.py"
Cohesion: 0.09
Nodes (6): format_edge_voice_label(), language_for_edge_voice(), EdgeSettingsPanel, create_default_registry(), EngineSettingsRegistry, RegisteredEnginePanel

### Community 92 - "test_engine_panels.py"
Cohesion: 0.48
Nodes (4): _assert_no_chunk_override(), test_chatterbox_panel_target_languages_no_uk_and_no_chunk_override(), test_edge_panel_concurrency_1_to_5_default_3_and_no_chunk_override(), test_piper_panel_bounds_validation_and_no_chunk_override()

### Community 96 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 99 - "redact_value"
Cohesion: 0.13
Nodes (4): configure_jsonl_logger(), redact_string(), redact_value(), RedactingJsonlFormatter

### Community 100 - "ExportConfig"
Cohesion: 0.24
Nodes (4): 2. Domain Layer, Validation & Fixed TextChunker, ExportConfig, AudioProcessorPort, MonitorPort

### Community 101 - ".current_engine_panel"
Cohesion: 0.20
Nodes (4): test_dynamic_panel_switching_and_ocp_fourth_mock_engine_registration(), __init__(), test_mouse_wheel_never_changes_settings_but_dropdown_click_works(), test_select_labels_default_desktop_dir_and_splitter_no_clipping()

### Community 104 - "json"
Cohesion: 0.18
Nodes (8): _emit(), _ensure_perth_watermarker(), _heartbeat_loop(), _beat(), _is_cuda_oom(), main(), _save_wav_atomic(), test_jsonl_logger_redacts_book_text_secrets_and_home_paths()

### Community 106 - "edge/pipeline.py"
Cohesion: 0.16
Nodes (4): TransientError, classify_edge_error(), _extract_http_status(), _extract_retry_after()

### Community 108 - "OomError"
Cohesion: 0.17
Nodes (8): 1. Project Scaffold, Dependencies & XDG Foundations, 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines, 6. Ubuntu XDG Lifecycle Scripts & Documentation, 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification, Tasks, OomError, ReadAloudError, _raise_oom()

### Community 110 - "EngineRegistry"
Cohesion: 0.13
Nodes (6): 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration, _resolve_device_label(), TtsEnginePlugin, EngineRegistry, create_engine_registry(), test_tts_adapter_contract()

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 708 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AppPresenter` connect `AppPresenter` to `test_single_click_pause_and_in_place_updates_during_rapid_progress`, `ExportConfig`, `3. Варіанти реалізації та вибір архітектури`, `Job`, `test_red_x_cancel_flow_eta_display_and_orchestrator_wake`, `RuntimeMetrics`, `MainWindow`, `pytest`, `JobStatus`, `.refresh_jobs`, `ElidedLabel`, `SystemResources`, `ResourceMonitor`, `build_piper_manifest`, `pathlib`, `XdgPaths`, `main_window.py`?**
  _High betweenness centrality (0.068) - this node is a cross-community bridge._
- **Are the 25 inferred relationships involving `Job` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Job` has 25 INFERRED edges - model-reasoned connections that need verification._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Технічна специфікація TTS-модуля: Read-Aloud-v-2` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `Job` connect `Job` to `3. Варіанти реалізації та вибір архітектури`, `pytest`, `JobStatus`, `ElidedLabel`, `Chunk`, `main_window.py`, `AppPresenter`, `JobStatus`, `pathlib`, `XdgPaths`, `SqliteJobRepository`, `.refresh_jobs`, `test_main_window_headless.py`, `._on_jobs_updated`, `_populate_demo_state`, `test_single_click_pause_and_in_place_updates_during_rapid_progress`, `ExportConfig`, `.current_engine_panel`, `test_red_x_cancel_flow_eta_display_and_orchestrator_wake`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Are the 33 inferred relationships involving `JobOrchestrator` (e.g. with `Core Invariants` and `3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration`) actually correct?**
  _`JobOrchestrator` has 33 INFERRED edges - model-reasoned connections that need verification._
- **Should `Технічна специфікація TTS-модуля: Piper TTS для Read-Aloud-v-2` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._