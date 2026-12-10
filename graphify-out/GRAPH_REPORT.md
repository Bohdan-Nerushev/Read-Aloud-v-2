# Graph Report - Read-Aloud-v-2  (2026-12-10)

## Corpus Check
- 130 files · ~72,456 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 5, .toml 1, .qss 1)

## Summary
- 2049 nodes · 5218 edges · 123 communities (73 shown, 50 thin omitted)
- Extraction: 82% EXTRACTED · 18% INFERRED · 0% AMBIGUOUS · INFERRED: 919 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1ad170e0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- read-aloud-v-2
- Технічна специфікація TTS-модуля: Read-Aloud-v-2
- Read-Aloud v2
- Технічна специфікація TTS-модуля: Piper TTS для Read-Aloud-v-2
- json
- Job
- SqliteJobRepository
- 2. Вибір варіанта інтеграції та параметри синтезу
- FfmpegAudioProcessor
- 5. Пайплайн обробки тексту та сегментації
- test_chatterbox_stability.py
- pytest
- ADDED Requirements
- Requirements
- JobStatus
- test_cleanup_and_recovery.py
- JobCardWidget
- FatalError
- TrustedModelDownloader
- EdgePipeline
- Chunk
- test_lifecycle_scripts.py
- AppPresenter
- edge/pipeline.py
- resource_monitor.py
- MainWindow
- EngineSettingsPanel
- test_e2e_workflows.py
- jsonl_logger.py
- FatalError
- SystemResources
- EventBus
- HybridWeightsWidget
- TtsPipeline
- ChatterboxPipeline
- install.sh
- JobRepositoryPort
- _FourthMockPlugin
- _FourthMockPipeline
- build_piper_manifest
- LogsDialog
- Requirement: Fixed Sentence-Preserving Text Chunking
- main.py
- update.sh
- test_pause_all_and_resume_all_requeues_paused_jobs_and_completes
- test_e2e_full_real_piper_download_pause_resume_cancel_and_cleanup
- Requirement: Fixed Sentence-Preserving Text Chunking
- engine_panels/base.py
- OomBanner
- ValidationError
- 2. Domain Layer, Validation & Fixed TextChunker
- test_worker_save_wav_atomic_cleans_tmp_on_error
- uninstall.sh
- ADDED Requirements
- test_startup_failure_marks_job_failed_without_spinning
- RuntimeMetrics
- ChatterboxPlugin
- TextChunker
- test_model_downloader.py
- _RecordingPlugin
- Requirements
- .stop
- .refresh_jobs
- validate_and_read_book
- Design
- 2. Domain Layer, Validation & Fixed TextChunker
- EngineSettingsRegistry
- test_widgets_and_theme.py
- SingleGpuSlotLock
- EdgeSettingsPanel
- AppContainer
- test_engine_panels.py
- test_add_to_queue_multi_file_all_invalid_shows_warning
- test_ffmpeg_processor.py
- Proposal
- logs.sh
- test_single_click_pause_and_in_place_updates_during_rapid_progress
- redact_value
- TextChunker
- ChatterboxSettingsPanel
- EngineSnapshot
- QueueListWidget
- logging
- txt_validator.py
- test_main_window_headless.py
- validate_and_read_txt
- _make_orchestrator
- test_architecture_boundaries.py
- EngineRegistry
- RoundedDialog
- _EpubHtmlTextExtractor
- piper/worker.py
- downloader.py
- AGENT.md
- ElidedLabel
- LocalModelMetricsDialog
- test_red_x_cancel_flow_eta_display_and_orchestrator_wake
- PiperSettingsPanel
- .execute

## God Nodes (most connected - your core abstractions)
1. `Job` - 85 edges
2. `MainWindow` - 76 edges
3. `JobStatus` - 71 edges
4. `Chunk` - 67 edges
5. `AppPresenter` - 65 edges
6. `ValidationError` - 62 edges
7. `JobOrchestrator` - 61 edges
8. `EngineSnapshot` - 46 edges
9. `SqliteJobRepository` - 42 edges
10. `FatalError` - 39 edges

## Surprising Connections (you probably didn't know these)
- `4. Engine-Specific Pipelines` --references--> `OomError`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/design.md → src/read_aloud/domain/errors.py
- `Risks / Trade-offs` --references--> `RecoveryService`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/design.md → src/read_aloud/application/recovery_service.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `MainWindow`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/main_window.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `QueueListWidget`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/widgets/queue_list.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `JobCardWidget`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/widgets/job_card.py

## Import Cycles
- None detected.

## Communities (123 total, 50 thin omitted)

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

### Community 4 - "json"
Cohesion: 0.13
Nodes (6): _format_timestamp(), LogsDialog, test_clear_log_files_and_dialog_clear_button_keep_handler_working(), test_logs_dialog_formats_jsonl_and_handles_invalid_lines(), test_logs_dialog_level_filter(), test_logs_dialog_respects_max_read_bytes()

### Community 5 - "Job"
Cohesion: 0.09
Nodes (3): QueueService, ReorderQueueUseCase, Job

### Community 6 - "SqliteJobRepository"
Cohesion: 0.13
Nodes (12): StorageError, ChunkStatus, _row_to_chunk(), SqliteJobRepository, _utc_now_iso(), test_control_job_pause_resume_retry_cancel_and_global_pause(), test_import_enqueue_snapshot_immutability_and_reorder(), test_recovery_service_reconciles_mid_job_crash_and_tmp_files() (+4 more)

### Community 7 - "2. Вибір варіанта інтеграції та параметри синтезу"
Cohesion: 0.11
Nodes (17): ADDED Requirements, Purpose, Requirement: Audio Export to MP3 or WAV with Output Renaming, Requirement: Crash Recovery on Application Restart, Requirement: Durable State Persistence in SQLite WAL, Requirement: Job Cancellation with Confirmation and Safe Cleanup, Requirement: Queue Ordering, Pause, Resume, and Global Control, Requirement: Unique ULID Job Identity and Isolated Workspace (+9 more)

### Community 8 - "FfmpegAudioProcessor"
Cohesion: 0.18
Nodes (5): FfmpegAudioProcessor, _fsync_file(), _resolve_collision_safe_path(), _sanitize_stem(), test_logging_in_recovery_ffmpeg_and_downloader_uses_read_aloud_and_redacts_home()

### Community 9 - "5. Пайплайн обробки тексту та сегментації"
Cohesion: 0.11
Nodes (17): job-queue-persistence Specification, Purpose, Requirement: Audio Export to MP3 or WAV with Output Renaming, Requirement: Crash Recovery on Application Restart, Requirement: Durable State Persistence in SQLite WAL, Requirement: Job Cancellation with Confirmation and Safe Cleanup, Requirement: Queue Ordering, Pause, Resume, and Global Control, Requirement: Unique ULID Job Identity and Isolated Workspace (+9 more)

### Community 10 - "test_chatterbox_stability.py"
Cohesion: 0.12
Nodes (10): atomic_write_bytes(), atomic_write_text(), JobWorkspaceManager, test_recovery_service_cleans_stale_artifacts_for_failed_and_removes_orphans(), test_workspace_manager_cleanup_stale_artifacts_and_orphaned_workspaces(), test_atomic_write_helpers_leave_no_tmp_files(), test_cleanup_tmp_files_removes_only_tmp_artifacts(), test_delete_workspace_removes_confined_dir_and_rejects_escapes() (+2 more)

### Community 11 - "pytest"
Cohesion: 0.13
Nodes (12): _default_rate_for(), EtaEstimator, format_eta(), _normalize_device_bucket(), resolve_job_device_bucket(), _make_job(), test_default_rates_and_terminal_statuses(), test_estimate_queue_eta_sums_non_terminal_jobs() (+4 more)

### Community 12 - "ADDED Requirements"
Cohesion: 0.12
Nodes (15): ADDED Requirements, Purpose, Requirement: File Display, Output Directory Selection, and Queue Controls, Requirement: Headless PySide6 Visual and Geometry Verification, Requirement: Hybrid Local Model Weights Management in UI, Requirement: Local Model Status Indicator and Detailed Metrics Dialog, Requirement: Pluggable Engine Selector and Engine-Specific Settings Panels, Requirement: Single Dark Audio Workstation Visual Theme (+7 more)

### Community 13 - "Requirements"
Cohesion: 0.12
Nodes (15): desktop-ui-studio Specification, Purpose, Requirement: File Display, Output Directory Selection, and Queue Controls, Requirement: Headless PySide6 Visual and Geometry Verification, Requirement: Hybrid Local Model Weights Management in UI, Requirement: Local Model Status Indicator and Detailed Metrics Dialog, Requirement: Pluggable Engine Selector and Engine-Specific Settings Panels, Requirement: Single Dark Audio Workstation Visual Theme (+7 more)

### Community 14 - "JobStatus"
Cohesion: 0.15
Nodes (3): _engine_binding_key(), JobOrchestrator, JobStatus

### Community 15 - "test_cleanup_and_recovery.py"
Cohesion: 0.08
Nodes (7): _FakeAudioProcessor, _FakeMonitor, _FakePipeline, _FakePlugin, _FakeRegistry, test_orchestrator_removes_raw_wav_in_finally_on_oom_and_preserves_done_chunks_on_failure(), test_recovery_service_falls_back_to_cleanup_tmp_files_for_legacy_mock()

### Community 23 - "FatalError"
Cohesion: 0.13
Nodes (10): FatalError, SubprocessWorkerHost, _assert_no_surviving_children(), test_gpu_vram_zero_mib_after_worker_shutdown(), test_zero_surviving_children_across_completion_pause_cancel_and_manual_unload(), test_worker_host_drains_large_stderr_without_deadlock_and_bounds_tail(), test_worker_host_accepts_heartbeats_until_final_response(), test_worker_host_enforces_max_timeout_even_with_heartbeats() (+2 more)

### Community 25 - "TrustedModelDownloader"
Cohesion: 0.22
Nodes (5): TrustedModelDownloader, test_chatterbox_partial_download_fetches_only_missing_files(), test_downloader_cancel_stops_transfer_and_cleans_tmp(), test_downloader_rejects_sha256_mismatch_and_cleans_tmp(), test_downloader_verifies_sha256_and_writes_atomically()

### Community 26 - "EdgePipeline"
Cohesion: 0.08
Nodes (5): EdgePipeline, _run_all(), _task(), EdgePlugin, create_pipeline()

### Community 28 - "Chunk"
Cohesion: 0.11
Nodes (20): Chunk, _FakeAudioProcessor, _FakeEventBus, _FakeMonitor, _FakeRepo, _make_job(), _RecordingPlugin, test_background_runner_auto_starts_on_enqueue_and_wake() (+12 more)

### Community 32 - "test_lifecycle_scripts.py"
Cohesion: 0.17
Nodes (17): _create_fake_github_release_tarball(), _create_fake_python_tarball(), _make_mock_python(), _run_script(), _sandbox_env(), test_install_and_update_from_github_tags_and_already_up_to_date(), test_install_downloads_missing_python_locally_without_touching_system_bin(), test_install_dry_run_makes_no_filesystem_changes() (+9 more)

### Community 35 - "edge/pipeline.py"
Cohesion: 0.15
Nodes (4): TransientError, classify_edge_error(), _extract_http_status(), _extract_retry_after()

### Community 42 - "resource_monitor.py"
Cohesion: 0.11
Nodes (15): _collect_alive_tree_pids(), _query_gpu_summary_nvidia_smi(), _query_gpu_summary_pynvml(), _query_vram_nvidia_smi(), _query_vram_pynvml(), ResourceMonitor, _sample_cpu_metrics(), _sample_cpu_temp_c() (+7 more)

### Community 43 - "MainWindow"
Cohesion: 0.09
Nodes (4): MainWindow, test_header_displays_app_logo_before_title(), test_local_model_pill_and_info_button_visibility_per_engine(), test_popup_dialogs_are_single_instance_and_raised_on_repeat_click()

### Community 45 - "test_e2e_workflows.py"
Cohesion: 0.18
Nodes (8): ExportConfig, _ffprobe_info(), test_e2e_chatterbox_cuda_oom_clean_kill_and_one_click_cpu_fallback(), test_e2e_edge_429_recovery_and_403_fail_fast_with_upgrade_hint(), test_e2e_pause_resume_reorder_and_confirmed_cancel_deletes_workspace(), test_e2e_sigkill_crash_recovery_reuses_completed_chunks_only(), test_e2e_utf8_and_cp1251_export_mp3_wav_and_collision_suffix(), _write_tone_subprocess_worker()

### Community 46 - "jsonl_logger.py"
Cohesion: 0.17
Nodes (5): clear_log_files(), configure_jsonl_logger(), _close_logger_handlers(), test_clear_log_files_missing_file_and_no_handler_is_safe(), test_jsonl_logger_redacts_book_text_secrets_and_home_paths()

### Community 48 - "SystemResources"
Cohesion: 0.30
Nodes (8): SystemResources, _format_cpu(), _format_disk(), _format_gpu(), _format_gpu_vram(), _format_ram(), _format_swap(), _format_temps()

### Community 51 - "TtsPipeline"
Cohesion: 0.07
Nodes (6): EngineRegistryPort, EventBusPort, AudioProcessorPort, ModelDownloaderPort, MonitorPort, TtsPipeline

### Community 52 - "ChatterboxPipeline"
Cohesion: 0.17
Nodes (5): ChatterboxPipeline, test_chatterbox_pipeline_includes_stderr_tail_on_init_and_synthesize_failure(), test_chatterbox_pipeline_missing_python_raises_fatal_error(), test_chatterbox_plugin_validate_config_checks_audio_prompt_path(), test_chatterbox_pipeline_adaptive_ipc_timeout()

### Community 53 - "install.sh"
Cohesion: 0.23
Nodes (23): check_dependencies(), check_python_minor(), ensure_python_runtime(), err(), find_python312(), find_python314(), find_python315(), install_launcher_and_desktop() (+15 more)

### Community 54 - "JobRepositoryPort"
Cohesion: 0.08
Nodes (11): Hexagonal Architecture Overview, EventBus, _chunk_file_is_valid(), RecoveryService, WorkspacePort, ControlJobUseCase, EnqueueJobUseCase, ImportTxtUseCase (+3 more)

### Community 55 - "_FourthMockPlugin"
Cohesion: 0.12
Nodes (3): _FourthMockPipeline, _FourthMockPlugin, _MockEdgeCommunicate

### Community 57 - "build_piper_manifest"
Cohesion: 0.31
Nodes (4): build_chatterbox_manifest(), build_piper_manifest(), DownloadFileSpec, test_build_manifests_and_reject_invalid_piper_voice()

### Community 59 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): ADDED Requirements, Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 60 - "main.py"
Cohesion: 0.10
Nodes (3): RecoveryReport, InstanceAlreadyRunningError, ReadAloudError

### Community 61 - "update.sh"
Cohesion: 0.31
Nodes (16): acquire_lock(), atomic_swap_current(), err(), find_python315(), log(), main(), normalize_tag(), prune_old_releases() (+8 more)

### Community 63 - "test_e2e_full_real_piper_download_pause_resume_cancel_and_cleanup"
Cohesion: 0.05
Nodes (19): PiperPlugin, resolve_piper_model_path(), _env_path(), _expand_xdg_user_dir_value(), resolve_user_desktop_dir(), SingleInstanceLock, XdgPaths, _extract_logs_subcommand_args() (+11 more)

### Community 64 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Requirements, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 65 - "engine_panels/base.py"
Cohesion: 0.14
Nodes (5): disable_wheel_change(), disable_wheel_for_settings(), EngineRequirementsInfo, _get_no_wheel_filter(), _NoWheelChangeFilter

### Community 68 - "ValidationError"
Cohesion: 0.17
Nodes (17): ValidationError, clean_markdown(), _collect_fb2_blocks(), _decode_xml_or_html_bytes(), _extract_fb2_inline_text(), _extract_html_text(), _is_fb2_note_link(), _is_unsafe_zip_member() (+9 more)

### Community 69 - "2. Domain Layer, Validation & Fixed TextChunker"
Cohesion: 0.29
Nodes (6): 1. Project Scaffold, Dependencies & XDG Foundations, 2. Domain Layer, Validation & Fixed TextChunker, 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export, 6. Ubuntu XDG Lifecycle Scripts & Documentation, 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification, Tasks

### Community 71 - "uninstall.sh"
Cohesion: 0.50
Nodes (7): check_not_running(), confirm_purge(), err(), log(), main(), uninstall.sh script, usage()

### Community 72 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Scenario: Launching a second application instance (+5 more)

### Community 73 - "test_startup_failure_marks_job_failed_without_spinning"
Cohesion: 0.20
Nodes (4): _extract_sha256_header(), _TrustedHttpsRedirectHandler, test_redirect_handler_blocks_untrusted_redirect_target(), test_redirect_handler_captures_x_linked_etag_and_ignores_cdn_etag()

### Community 74 - "RuntimeMetrics"
Cohesion: 0.17
Nodes (4): RuntimeMetrics, ModelStatusPill, test_ui_event_loop_jitter_under_50ms_during_background_queued_updates(), background_emitter()

### Community 76 - "TextChunker"
Cohesion: 0.19
Nodes (7): _extract_preceding_token(), _find_clause_split(), _find_word_split(), _next_non_space_index(), _should_keep_together(), _split_oversized_sentence(), _split_sentences()

### Community 78 - "test_model_downloader.py"
Cohesion: 0.16
Nodes (5): UntrustedSourceError, validate_trusted_url(), test_downloader_skips_already_downloaded_weights_with_zero_http_requests(), test_validate_trusted_url_accepts_official_hf_https(), test_validate_trusted_url_rejects_untrusted_or_insecure_urls()

### Community 80 - "Requirements"
Cohesion: 0.14
Nodes (13): linux-packaging-operations Specification, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Requirements (+5 more)

### Community 84 - "validate_and_read_book"
Cohesion: 0.26
Nodes (11): validate_and_read_book(), test_epub_extracts_spine_order_strips_html_nav_and_noterefs(), test_epub_rejects_corrupt_missing_container_and_zip_slip(), test_fb2_extracts_body_ignores_metadata_binary_notes_and_markers(), test_fb2_rejects_xxe_and_malformed_xml(), test_import_use_case_chunks_fb2_epub_and_md_cleanly(), test_markdown_only_code_or_images_raises_validation_error(), test_markdown_strips_syntax_and_keeps_punctuation() (+3 more)

### Community 85 - "Design"
Cohesion: 0.15
Nodes (12): 1. Python Runtime Split (Verified 2026-12-07), 2. Hexagonal Architecture & Package Layout, 4. Engine-Specific Pipelines, 5. Ephemeral OS Processes & Guaranteed Zero RAM/VRAM Release, 6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export, 7. UI Design Contract: Dark Audio Workstation, 8. Ubuntu XDG Packaging & Hybrid Weight Management, Context (+4 more)

### Community 86 - "2. Domain Layer, Validation & Fixed TextChunker"
Cohesion: 0.15
Nodes (4): _FakeOpener, _FakeResponse, test_main_window_download_and_delete_weights_flow_for_piper_and_chatterbox(), test_main_window_download_button_wires_to_trusted_downloader()

### Community 87 - "EngineSettingsRegistry"
Cohesion: 0.13
Nodes (3): create_default_registry(), EngineSettingsRegistry, RegisteredEnginePanel

### Community 88 - "test_widgets_and_theme.py"
Cohesion: 0.18
Nodes (4): test_hybrid_weights_widget_download_and_local_dir_validation(), test_logs_dialog_empty_live_refresh_selectable_and_copyable(), test_metrics_dialog_escaped_ampersand_and_live_unload(), test_model_status_pill_reflects_active_and_inactive_metrics()

### Community 89 - "SingleGpuSlotLock"
Cohesion: 0.14
Nodes (8): SingleGpuSlotLock, test_chatterbox_languages_and_cuda_oom_clean_kill(), test_edge_403_fatal_fails_fast_with_upgrade_hint(), test_edge_429_backoff_and_semaphore_concurrency(), test_edge_429_exhausted_raises_transient_error(), test_tts_adapter_contract(), _write_mock_subprocess_worker(), test_single_gpu_slot_lock_enforces_exclusivity()

### Community 90 - "EdgeSettingsPanel"
Cohesion: 0.20
Nodes (3): format_edge_voice_label(), language_for_edge_voice(), EdgeSettingsPanel

### Community 92 - "test_engine_panels.py"
Cohesion: 0.25
Nodes (6): _assert_no_chunk_override(), test_chatterbox_panel_target_languages_no_uk_and_no_chunk_override(), test_dynamic_panel_switching_and_ocp_fourth_mock_engine_registration(), __init__(), test_edge_panel_concurrency_1_to_5_default_3_and_no_chunk_override(), test_piper_panel_bounds_validation_and_no_chunk_override()

### Community 94 - "test_add_to_queue_multi_file_all_invalid_shows_warning"
Cohesion: 0.11
Nodes (9): _make_snapshot(), test_chatterbox_panel_defaults_and_sampling_controls(), test_enqueue_batch_adds_valid_skips_invalid_and_wakes_once(), execute(), test_multi_format_batch_enqueue_txt_fb2_epub_md(), execute(), test_output_name_updates_on_reselect_unless_manually_edited(), test_select_dialog_filter_includes_all_supported_book_formats() (+1 more)

### Community 95 - "test_ffmpeg_processor.py"
Cohesion: 0.15
Nodes (9): _append_silence_wav_atomic(), _compute_pcm_rms(), _generate_sine_wav_bytes(), _generate_sine_wav_bytes(), _ffprobe_json(), test_export_audiobook_mp3_and_wav_with_collision_safe_suffixes(), test_post_process_chunk_normalizes_and_appends_sentence_or_paragraph_silence(), test_validate_chunk_audio_accepts_valid_and_rejects_anomalies() (+1 more)

### Community 96 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 99 - "redact_value"
Cohesion: 0.22
Nodes (3): redact_string(), redact_value(), RedactingJsonlFormatter

### Community 100 - "TextChunker"
Cohesion: 0.21
Nodes (7): 9. Verification & Testing Architecture, TextChunker, test_chunker_bounds_are_locked_without_override(), test_multilingual_prose_preserves_sentences_and_window(), test_oversized_sentence_splits_on_clause_then_word_boundary(), test_paragraph_end_metadata_marks_each_paragraph_boundary(), test_preserves_abbreviations_decimals_dates_and_quoted_dialogue()

### Community 102 - "EngineSnapshot"
Cohesion: 0.18
Nodes (6): ExportFormat, EngineSnapshot, _row_to_job(), test_pause_all_visibility_tracks_active_jobs(), _sample_job(), test_queue_list_and_job_card_states()

### Community 104 - "logging"
Cohesion: 0.18
Nodes (9): _emit(), _ensure_perth_watermarker(), _heartbeat_loop(), _beat(), _is_cuda_oom(), _log_stderr(), main(), _save_wav_atomic() (+1 more)

### Community 105 - "txt_validator.py"
Cohesion: 0.23
Nodes (6): _read_markdown(), decode_plain_text_bytes(), _decode_utf8_or_cp1251(), read_file_bytes(), _reject_binary_bytes(), ValidatedText

### Community 106 - "test_main_window_headless.py"
Cohesion: 0.15
Nodes (10): _assert_siblings_non_overlapping(), _image_diff_percent(), _populate_demo_state(), test_dialogs_render_cleanly_without_overlap(), test_main_entrypoint_bootstraps_window_cleanly(), test_main_window_layout_geometry_no_clipping_and_visual_regression(), test_mouse_wheel_never_changes_settings_but_dropdown_click_works(), test_select_labels_default_desktop_dir_and_splitter_no_clipping() (+2 more)

### Community 107 - "validate_and_read_txt"
Cohesion: 0.35
Nodes (8): validate_and_read_txt(), test_rejects_binary_nul_control_and_undecodable_bytes(), test_rejects_empty_and_whitespace_only_files(), test_rejects_missing_and_directory_paths(), test_rejects_unreadable_file(), test_valid_cp1251_txt(), test_valid_utf8_bom_txt(), test_valid_utf8_txt()

### Community 108 - "_make_orchestrator"
Cohesion: 0.24
Nodes (3): _make_orchestrator(), test_sequential_chatterbox_gpu_to_piper_cpu_to_edge_switching_and_rss_delta(), _write_worker_with_memory_alloc()

### Community 109 - "test_architecture_boundaries.py"
Cohesion: 0.24
Nodes (5): AppConfig, _iter_imported_modules(), test_domain_and_application_have_zero_ui_or_tts_sdk_imports(), test_domain_configs_lock_chunk_bounds_without_override(), test_job_status_contains_all_required_states()

### Community 110 - "EngineRegistry"
Cohesion: 0.10
Nodes (9): 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration, 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines, _resolve_device_label(), OomError, TtsEnginePlugin, EngineRegistry, create_engine_registry(), _raise_oom() (+1 more)

### Community 111 - "RoundedDialog"
Cohesion: 0.12
Nodes (6): RoundedDialog, CancelJobDialog, DeleteWeightsDialog, EngineRequirementsDialog, load_dark_workstation_qss(), test_dark_workstation_qss_tokens_fonts_spinbox_and_focus_ring()

### Community 113 - "piper/worker.py"
Cohesion: 0.16
Nodes (6): _compute_onnx_threads(), _emit(), _init_pool_worker(), main(), _synthesize_one(), test_piper_onnx_thread_calculation_is_bounded()

### Community 115 - "AGENT.md"
Cohesion: 0.29
Nodes (5): Architecture Boundaries (Strict), Core Invariants, Python Runtime Split (Verified on PyPI 2026-12-07), Ubuntu Lifecycle Scripts & Hybrid Weights, Verification Commands

### Community 120 - "PiperSettingsPanel"
Cohesion: 0.14
Nodes (6): missing_piper_voice_files(), format_piper_voice_label(), language_for_piper_voice(), PiperSettingsPanel, _validate_piper_weights(), test_voice_labels_have_no_redundant_language_prefix()

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 764 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **50 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Chunk` connect `Chunk` to `SqliteJobRepository`, `test_chatterbox_stability.py`, `test_cleanup_and_recovery.py`, `EdgePipeline`, `edge/pipeline.py`, `FatalError`, `TtsPipeline`, `ChatterboxPipeline`, `JobRepositoryPort`, `_FourthMockPlugin`, `_FourthMockPipeline`, `main.py`, `test_pause_all_and_resume_all_requeues_paused_jobs_and_completes`, `worker_host.py`, `2. Domain Layer, Validation & Fixed TextChunker`, `TextChunker`, `_RecordingPlugin`, `SingleGpuSlotLock`, `TextChunker`, `.execute`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `Job` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Job` has 24 INFERRED edges - model-reasoned connections that need verification._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Технічна специфікація TTS-модуля: Read-Aloud-v-2` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `OomBanner`, `test_single_click_pause_and_in_place_updates_during_rapid_progress`, `EngineSnapshot`, `QueueListWidget`, `RuntimeMetrics`, `test_main_window_headless.py`, `EngineSettingsPanel`, `test_engine_panels.py`, `ElidedLabel`, `2. Domain Layer, Validation & Fixed TextChunker`, `test_red_x_cancel_flow_eta_display_and_orchestrator_wake`, `.setText`, `main.py`, `test_e2e_full_real_piper_download_pause_resume_cancel_and_cleanup`, `test_add_to_queue_multi_file_all_invalid_shows_warning`, `main_window.py`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `MainWindow` (e.g. with `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` and `EngineSettingsPanel`) actually correct?**
  _`MainWindow` has 24 INFERRED edges - model-reasoned connections that need verification._
- **Should `Технічна специфікація TTS-модуля: Piper TTS для Read-Aloud-v-2` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._