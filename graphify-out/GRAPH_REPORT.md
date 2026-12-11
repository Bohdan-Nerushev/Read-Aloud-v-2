# Graph Report - Read-Aloud-v-2  (2026-12-11)

## Corpus Check
- 130 files · ~75,804 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 5, .toml 1, .qss 1)

## Summary
- 2140 nodes · 5415 edges · 121 communities (80 shown, 41 thin omitted)
- Extraction: 83% EXTRACTED · 17% INFERRED · 0% AMBIGUOUS · INFERRED: 909 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c43dd3e2`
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
- EngineSnapshot
- ResourceMonitor
- TrustedModelDownloader
- EdgePipeline
- Chunk
- main_window.py
- test_lifecycle_scripts.py
- AppPresenter
- ValidationError
- resource_monitor.py
- MainWindow
- EngineSettingsPanel
- test_e2e_workflows.py
- os
- FatalError
- SystemResources
- EventBus
- HybridWeightsWidget
- TtsPipeline
- ChatterboxPipeline
- install.sh
- Hexagonal Architecture Overview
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
- validate_and_read_book
- .__init__
- typing
- book_reader.py
- 2. Domain Layer, Validation & Fixed TextChunker
- test_worker_save_wav_atomic_cleans_tmp_on_error
- uninstall.sh
- ADDED Requirements
- test_startup_failure_marks_job_failed_without_spinning
- RuntimeMetrics
- ChatterboxPlugin
- chunker.py
- test_logging_in_recovery_ffmpeg_and_downloader_uses_read_aloud_and_redacts_home
- test_model_downloader.py
- _RecordingPlugin
- Requirements
- .stop
- .refresh_jobs
- test_chatterbox_stability.py
- Design
- 2. Domain Layer, Validation & Fixed TextChunker
- AGENT.md
- .send_request
- validate_and_read_txt
- EdgeSettingsPanel
- test_single_click_pause_and_in_place_updates_during_rapid_progress
- EngineSettingsPanel
- json
- test_add_to_queue_multi_file_all_invalid_shows_warning
- _EpubHtmlTextExtractor
- Proposal
- logs.sh
- test_main_window_download_and_delete_weights_flow_for_piper_and_chatterbox
- test_worker_caches_prepare_conditionals_and_resets_on_init
- TextChunker
- ChatterboxSettingsPanel
- main.py
- ElidedLabel
- logging
- test_main_window_headless.py
- test_worker_cpu_sets_threads_and_skips_cuda_empty_cache
- .chunk
- _split_oversized_sentence
- EngineRegistry
- test_dynamic_panel_switching_and_ocp_fourth_mock_engine_registration
- test_worker_missing_audio_prompt_cuda_empty_cache_and_stderr_only
- piper/worker.py
- Design
- atomic_write_bytes
- format_eta
- test_worker_save_wav_atomic_uses_pcm_s16_and_handles_type_error_fallback
- PiperSettingsPanel

## God Nodes (most connected - your core abstractions)
1. `Job` - 87 edges
2. `MainWindow` - 76 edges
3. `JobOrchestrator` - 73 edges
4. `AppPresenter` - 65 edges
5. `JobStatus` - 63 edges
6. `ValidationError` - 60 edges
7. `Chunk` - 58 edges
8. `EngineSnapshot` - 47 edges
9. `SqliteJobRepository` - 42 edges
10. `EngineRegistry` - 41 edges

## Surprising Connections (you probably didn't know these)
- `9. Verification & Testing Architecture` --references--> `TextChunker`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/design.md → src/read_aloud/domain/chunker.py
- `4. Engine-Specific Pipelines` --references--> `OomError`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/design.md → src/read_aloud/domain/errors.py
- `Risks / Trade-offs` --references--> `RecoveryService`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/design.md → src/read_aloud/application/recovery_service.py
- `Core Invariants` --references--> `JobOrchestrator`  [INFERRED]
  AGENT.md → src/read_aloud/application/orchestrator.py
- `4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines` --references--> `JobOrchestrator`  [INFERRED]
  openspec/changes/archive/2026-12-07-read-aloud-v2-core-app/tasks.md → src/read_aloud/application/orchestrator.py

## Import Cycles
- None detected.

## Communities (121 total, 41 thin omitted)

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
Cohesion: 0.14
Nodes (3): _format_extra_value(), _format_timestamp(), LogsDialog

### Community 5 - "Job"
Cohesion: 0.06
Nodes (15): EventBus, QueueService, _chunk_file_is_valid(), RecoveryService, WorkspacePort, ControlJobUseCase, EnqueueJobUseCase, ImportTxtUseCase (+7 more)

### Community 6 - "SqliteJobRepository"
Cohesion: 0.12
Nodes (8): StorageError, _row_to_job(), SqliteJobRepository, _utc_now_iso(), _make_job(), test_job_and_chunk_crud_snapshot_and_cascade_delete(), test_queue_ordering_and_app_state_persist_across_reopen(), test_sqlite_repo_implements_port_and_enables_wal_pragmas()

### Community 7 - "2. Вибір варіанта інтеграції та параметри синтезу"
Cohesion: 0.11
Nodes (17): ADDED Requirements, Purpose, Requirement: Audio Export to MP3 or WAV with Output Renaming, Requirement: Crash Recovery on Application Restart, Requirement: Durable State Persistence in SQLite WAL, Requirement: Job Cancellation with Confirmation and Safe Cleanup, Requirement: Queue Ordering, Pause, Resume, and Global Control, Requirement: Unique ULID Job Identity and Isolated Workspace (+9 more)

### Community 8 - "FfmpegAudioProcessor"
Cohesion: 0.11
Nodes (17): _append_silence_wav_atomic(), _compute_pcm_rms(), FfmpegAudioProcessor, _fsync_file(), _matches_target_pcm_wav(), _resolve_collision_safe_path(), _sanitize_stem(), _ffprobe_json() (+9 more)

### Community 9 - "5. Пайплайн обробки тексту та сегментації"
Cohesion: 0.11
Nodes (17): job-queue-persistence Specification, Purpose, Requirement: Audio Export to MP3 or WAV with Output Renaming, Requirement: Crash Recovery on Application Restart, Requirement: Durable State Persistence in SQLite WAL, Requirement: Job Cancellation with Confirmation and Safe Cleanup, Requirement: Queue Ordering, Pause, Resume, and Global Control, Requirement: Unique ULID Job Identity and Isolated Workspace (+9 more)

### Community 10 - "test_chatterbox_stability.py"
Cohesion: 0.15
Nodes (7): JobWorkspaceManager, test_recovery_service_cleans_stale_artifacts_for_failed_and_removes_orphans(), test_workspace_manager_cleanup_stale_artifacts_and_orphaned_workspaces(), test_cleanup_tmp_files_removes_only_tmp_artifacts(), test_delete_workspace_removes_confined_dir_and_rejects_escapes(), test_duplicate_filename_imports_get_distinct_ulid_workspaces(), test_save_and_load_chunks_is_atomic_and_round_trips()

### Community 11 - "pytest"
Cohesion: 0.18
Nodes (8): _default_rate_for(), EtaEstimator, _make_job(), test_default_rates_and_terminal_statuses(), test_estimate_queue_eta_sums_non_terminal_jobs(), test_mark_paused_prevents_pause_duration_from_skewing_eta(), test_record_progress_preserves_timestamp_on_zero_chunk_calls(), test_record_progress_updates_ema_and_shares_engine_rate()

### Community 12 - "ADDED Requirements"
Cohesion: 0.12
Nodes (15): ADDED Requirements, Purpose, Requirement: File Display, Output Directory Selection, and Queue Controls, Requirement: Headless PySide6 Visual and Geometry Verification, Requirement: Hybrid Local Model Weights Management in UI, Requirement: Local Model Status Indicator and Detailed Metrics Dialog, Requirement: Pluggable Engine Selector and Engine-Specific Settings Panels, Requirement: Single Dark Audio Workstation Visual Theme (+7 more)

### Community 13 - "Requirements"
Cohesion: 0.12
Nodes (15): desktop-ui-studio Specification, Purpose, Requirement: File Display, Output Directory Selection, and Queue Controls, Requirement: Headless PySide6 Visual and Geometry Verification, Requirement: Hybrid Local Model Weights Management in UI, Requirement: Local Model Status Indicator and Detailed Metrics Dialog, Requirement: Pluggable Engine Selector and Engine-Specific Settings Panels, Requirement: Single Dark Audio Workstation Visual Theme (+7 more)

### Community 14 - "JobStatus"
Cohesion: 0.10
Nodes (7): 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration, _format_chunk_error(), JobOrchestrator, _flush_pending(), _PendingPost, _write_silence_wav_atomic(), JobStatus

### Community 15 - "test_cleanup_and_recovery.py"
Cohesion: 0.08
Nodes (7): _FakeAudioProcessor, _FakeMonitor, _FakePipeline, _FakePlugin, _FakeRegistry, test_orchestrator_removes_raw_wav_in_finally_on_oom_and_preserves_done_chunks_on_failure(), test_recovery_service_falls_back_to_cleanup_tmp_files_for_legacy_mock()

### Community 16 - "EngineSnapshot"
Cohesion: 0.13
Nodes (7): ExportFormat, EngineSnapshot, test_pause_all_visibility_tracks_active_jobs(), test_red_x_cancel_flow_eta_display_and_orchestrator_wake(), test_select_labels_default_desktop_dir_and_splitter_no_clipping(), _sample_job(), test_queue_list_and_job_card_states()

### Community 23 - "ResourceMonitor"
Cohesion: 0.14
Nodes (7): _assert_no_surviving_children(), _make_orchestrator(), test_gpu_vram_zero_mib_after_worker_shutdown(), test_sequential_chatterbox_gpu_to_piper_cpu_to_edge_switching_and_rss_delta(), test_zero_surviving_children_across_completion_pause_cancel_and_manual_unload(), _write_worker_with_memory_alloc(), test_worker_host_sigkill_kills_stubborn_process_group_within_3s()

### Community 25 - "TrustedModelDownloader"
Cohesion: 0.19
Nodes (3): TrustedModelDownloader, test_chatterbox_partial_download_fetches_only_missing_files(), test_downloader_cancel_stops_transfer_and_cleans_tmp()

### Community 26 - "EdgePipeline"
Cohesion: 0.07
Nodes (9): TransientError, classify_edge_error(), EdgePipeline, _run_all(), _task(), _extract_http_status(), _extract_retry_after(), EdgePlugin (+1 more)

### Community 28 - "Chunk"
Cohesion: 0.08
Nodes (37): EngineRegistry, _FakeAudioProcessor, _FakeEventBus, _FakeMonitor, _FakeRepo, _make_job(), _RecordingPlugin, test_background_runner_auto_starts_on_enqueue_and_wake() (+29 more)

### Community 31 - "main_window.py"
Cohesion: 0.09
Nodes (5): RoundedDialog, DeleteWeightsDialog, EngineRequirementsDialog, load_dark_workstation_qss(), test_dark_workstation_qss_tokens_fonts_spinbox_and_focus_ring()

### Community 32 - "test_lifecycle_scripts.py"
Cohesion: 0.19
Nodes (16): _create_fake_github_release_tarball(), _create_fake_python_tarball(), _make_mock_python(), _run_script(), _sandbox_env(), test_install_and_update_from_github_tags_and_already_up_to_date(), test_install_downloads_missing_python_locally_without_touching_system_bin(), test_install_dry_run_makes_no_filesystem_changes() (+8 more)

### Community 35 - "ValidationError"
Cohesion: 0.20
Nodes (10): ValidationError, _read_fb2(), _read_markdown(), decode_plain_text_bytes(), _decode_utf8_or_cp1251(), read_file_bytes(), _reject_binary_bytes(), ValidatedText (+2 more)

### Community 42 - "resource_monitor.py"
Cohesion: 0.14
Nodes (12): _collect_alive_tree_pids(), _query_gpu_summary_nvidia_smi(), _query_gpu_summary_pynvml(), _query_vram_nvidia_smi(), _sample_cpu_metrics(), _sample_cpu_temp_c(), _sample_disk_metrics(), _sample_gpu_metrics() (+4 more)

### Community 43 - "MainWindow"
Cohesion: 0.07
Nodes (10): MainWindow, _populate_demo_state(), test_local_model_pill_and_info_button_visibility_per_engine(), test_popup_dialogs_are_single_instance_and_raised_on_repeat_click(), test_add_to_queue_multi_file_all_invalid_shows_warning(), test_multi_format_batch_enqueue_txt_fb2_epub_md(), execute(), test_output_name_updates_on_reselect_unless_manually_edited() (+2 more)

### Community 44 - "EngineSettingsPanel"
Cohesion: 0.12
Nodes (5): configure_combo_box(), disable_wheel_change(), disable_wheel_for_settings(), _get_no_wheel_filter(), _NoWheelChangeFilter

### Community 45 - "test_e2e_workflows.py"
Cohesion: 0.14
Nodes (13): ExportConfig, _is_zero_frame_wav(), _ffprobe_info(), _generate_sine_wav_bytes(), _make_stack(), test_e2e_chatterbox_cuda_oom_clean_kill_and_one_click_cpu_fallback(), test_e2e_edge_429_recovery_and_403_fail_fast_with_upgrade_hint(), test_e2e_pause_resume_reorder_and_confirmed_cancel_deletes_workspace() (+5 more)

### Community 46 - "os"
Cohesion: 0.17
Nodes (7): clear_log_files(), configure_jsonl_logger(), test_scripts_executable_and_valid_bash_syntax(), test_jsonl_logger_redacts_book_text_secrets_and_home_paths(), test_jsonl_logger_rotates_on_max_bytes(), test_single_instance_lock_rejects_duplicate_and_releases(), test_xdg_paths_default_and_custom_env()

### Community 47 - "FatalError"
Cohesion: 0.16
Nodes (4): SingleGpuSlotLock, PiperPipeline, test_chatterbox_languages_and_cuda_oom_clean_kill(), test_single_gpu_slot_lock_enforces_exclusivity()

### Community 48 - "SystemResources"
Cohesion: 0.13
Nodes (10): SystemResources, _format_cpu(), _format_disk(), _format_gpu(), _format_gpu_vram(), _format_ram(), _format_swap(), _format_temps() (+2 more)

### Community 51 - "TtsPipeline"
Cohesion: 0.09
Nodes (5): EngineRegistryPort, EventBusPort, AudioProcessorPort, ModelDownloaderPort, MonitorPort

### Community 52 - "ChatterboxPipeline"
Cohesion: 0.13
Nodes (7): 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines, FatalError, OomError, ReadAloudError, ChatterboxPipeline, _raise_oom(), _on_chunk()

### Community 53 - "install.sh"
Cohesion: 0.23
Nodes (23): check_dependencies(), check_python_minor(), ensure_python_runtime(), err(), find_python312(), find_python314(), find_python315(), install_launcher_and_desktop() (+15 more)

### Community 54 - "Hexagonal Architecture Overview"
Cohesion: 0.32
Nodes (4): Hexagonal Architecture Overview, _query_vram_pynvml(), ResourceMonitor, test_worker_host_graceful_shutdown_and_resource_monitor()

### Community 55 - "_FourthMockPlugin"
Cohesion: 0.08
Nodes (7): _FourthMockPipeline, _FourthMockPlugin, _MockEdgeCommunicate, test_edge_403_fatal_fails_fast_with_upgrade_hint(), test_edge_429_backoff_and_semaphore_concurrency(), test_edge_429_exhausted_raises_transient_error(), _write_mock_subprocess_worker()

### Community 57 - "build_piper_manifest"
Cohesion: 0.26
Nodes (5): build_chatterbox_manifest(), build_piper_manifest(), DownloadFileSpec, test_build_manifests_and_reject_invalid_piper_voice(), test_downloader_skips_already_downloaded_weights_with_zero_http_requests()

### Community 58 - "LogsDialog"
Cohesion: 0.21
Nodes (4): _DownloadCancelled, missing_chatterbox_files(), missing_piper_voice_files(), _safe_target_path()

### Community 59 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): ADDED Requirements, Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 60 - "main.py"
Cohesion: 0.11
Nodes (5): ImportedText, Chunk, ChunkStatus, _row_to_chunk(), test_job_status_contains_all_required_states()

### Community 61 - "update.sh"
Cohesion: 0.31
Nodes (16): acquire_lock(), atomic_swap_current(), err(), find_python315(), log(), main(), normalize_tag(), prune_old_releases() (+8 more)

### Community 62 - "test_pause_all_and_resume_all_requeues_paused_jobs_and_completes"
Cohesion: 0.12
Nodes (5): _handler(), _on_completed(), _on_status(), test_pause_all_and_resume_all_requeues_paused_jobs_and_completes(), test_startup_failure_marks_job_failed_without_spinning()

### Community 63 - "test_e2e_full_real_piper_download_pause_resume_cancel_and_cleanup"
Cohesion: 0.06
Nodes (14): PiperPlugin, resolve_piper_model_path(), _env_path(), _expand_xdg_user_dir_value(), resolve_user_desktop_dir(), SingleInstanceLock, XdgPaths, _extract_logs_subcommand_args() (+6 more)

### Community 64 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Requirements, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 65 - "validate_and_read_book"
Cohesion: 0.26
Nodes (11): validate_and_read_book(), test_epub_extracts_spine_order_strips_html_nav_and_noterefs(), test_epub_rejects_corrupt_missing_container_and_zip_slip(), test_fb2_extracts_body_ignores_metadata_binary_notes_and_markers(), test_fb2_rejects_xxe_and_malformed_xml(), test_import_use_case_chunks_fb2_epub_and_md_cleanly(), test_markdown_only_code_or_images_raises_validation_error(), test_markdown_strips_syntax_and_keeps_punctuation() (+3 more)

### Community 68 - "book_reader.py"
Cohesion: 0.19
Nodes (14): clean_markdown(), _collect_fb2_blocks(), _decode_xml_or_html_bytes(), _extract_fb2_inline_text(), _extract_html_text(), _is_fb2_note_link(), _is_unsafe_zip_member(), _local_tag() (+6 more)

### Community 69 - "2. Domain Layer, Validation & Fixed TextChunker"
Cohesion: 0.33
Nodes (5): 1. Project Scaffold, Dependencies & XDG Foundations, 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export, 6. Ubuntu XDG Lifecycle Scripts & Documentation, 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification, Tasks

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
Cohesion: 0.09
Nodes (8): RuntimeMetrics, ModelStatusPill, test_ui_event_loop_jitter_under_50ms_during_background_queued_updates(), background_emitter(), test_hybrid_weights_widget_download_and_local_dir_validation(), test_logs_dialog_empty_live_refresh_selectable_and_copyable(), test_metrics_dialog_escaped_ampersand_and_live_unload(), test_model_status_pill_reflects_active_and_inactive_metrics()

### Community 76 - "chunker.py"
Cohesion: 0.36
Nodes (4): _extract_preceding_token(), _next_non_space_index(), _should_keep_together(), _split_sentences()

### Community 77 - "test_logging_in_recovery_ffmpeg_and_downloader_uses_read_aloud_and_redacts_home"
Cohesion: 0.20
Nodes (4): redact_string(), redact_value(), RedactingJsonlFormatter, test_logging_in_recovery_ffmpeg_and_downloader_uses_read_aloud_and_redacts_home()

### Community 78 - "test_model_downloader.py"
Cohesion: 0.15
Nodes (4): UntrustedSourceError, validate_trusted_url(), test_validate_trusted_url_accepts_official_hf_https(), test_validate_trusted_url_rejects_untrusted_or_insecure_urls()

### Community 80 - "Requirements"
Cohesion: 0.14
Nodes (13): linux-packaging-operations Specification, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Requirements (+5 more)

### Community 82 - ".stop"
Cohesion: 0.18
Nodes (3): _any_pid_alive(), _is_pid_alive(), SubprocessWorkerHost

### Community 84 - "test_chatterbox_stability.py"
Cohesion: 0.18
Nodes (4): test_chatterbox_pipeline_includes_stderr_tail_on_init_and_synthesize_failure(), test_chatterbox_pipeline_missing_python_raises_fatal_error(), test_chatterbox_plugin_validate_config_checks_audio_prompt_path(), test_worker_host_drains_large_stderr_without_deadlock_and_bounds_tail()

### Community 85 - "Design"
Cohesion: 0.25
Nodes (8): 1. Python Runtime Split (Verified 2026-12-07), 2. Hexagonal Architecture & Package Layout, 4. Engine-Specific Pipelines, 5. Ephemeral OS Processes & Guaranteed Zero RAM/VRAM Release, 6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export, 8. Ubuntu XDG Packaging & Hybrid Weight Management, 9. Verification & Testing Architecture, Decisions

### Community 87 - "AGENT.md"
Cohesion: 0.29
Nodes (5): Architecture Boundaries (Strict), Core Invariants, Python Runtime Split (Verified on PyPI 2026-12-07), Ubuntu Lifecycle Scripts & Hybrid Weights, Verification Commands

### Community 88 - ".send_request"
Cohesion: 0.23
Nodes (3): test_chatterbox_pipeline_adaptive_ipc_timeout(), test_worker_host_accepts_heartbeats_until_final_response(), test_worker_host_enforces_max_timeout_even_with_heartbeats()

### Community 89 - "validate_and_read_txt"
Cohesion: 0.35
Nodes (8): validate_and_read_txt(), test_rejects_binary_nul_control_and_undecodable_bytes(), test_rejects_empty_and_whitespace_only_files(), test_rejects_missing_and_directory_paths(), test_rejects_unreadable_file(), test_valid_cp1251_txt(), test_valid_utf8_bom_txt(), test_valid_utf8_txt()

### Community 90 - "EdgeSettingsPanel"
Cohesion: 0.09
Nodes (6): format_edge_voice_label(), language_for_edge_voice(), EdgeSettingsPanel, create_default_registry(), EngineSettingsRegistry, RegisteredEnginePanel

### Community 92 - "EngineSettingsPanel"
Cohesion: 0.12
Nodes (5): EngineSettingsPanel, _assert_no_chunk_override(), test_chatterbox_panel_target_languages_no_uk_and_no_chunk_override(), test_edge_panel_concurrency_1_to_5_default_3_and_no_chunk_override(), test_piper_panel_bounds_validation_and_no_chunk_override()

### Community 93 - "json"
Cohesion: 0.38
Nodes (6): _close_logger_handlers(), test_clear_log_files_and_dialog_clear_button_keep_handler_working(), test_clear_log_files_missing_file_and_no_handler_is_safe(), test_logs_dialog_formats_jsonl_and_handles_invalid_lines(), test_logs_dialog_level_filter(), test_logs_dialog_respects_max_read_bytes()

### Community 94 - "test_add_to_queue_multi_file_all_invalid_shows_warning"
Cohesion: 0.17
Nodes (4): _make_snapshot(), test_chatterbox_panel_defaults_and_sampling_controls(), test_enqueue_batch_adds_valid_skips_invalid_and_wakes_once(), execute()

### Community 96 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 98 - "test_main_window_download_and_delete_weights_flow_for_piper_and_chatterbox"
Cohesion: 0.33
Nodes (5): _FakeOpener, test_downloader_rejects_sha256_mismatch_and_cleans_tmp(), test_downloader_verifies_sha256_and_writes_atomically(), test_main_window_download_and_delete_weights_flow_for_piper_and_chatterbox(), test_main_window_download_button_wires_to_trusted_downloader()

### Community 99 - "test_worker_caches_prepare_conditionals_and_resets_on_init"
Cohesion: 0.17
Nodes (3): test_worker_caches_prepare_conditionals_and_resets_on_init(), prepare_conditionals(), test_worker_falls_back_to_audio_prompt_path_when_no_prepare_conditionals()

### Community 100 - "TextChunker"
Cohesion: 0.21
Nodes (7): TextChunker, test_chunker_bounds_are_locked_without_override(), test_chunker_preserves_regular_sentence_punctuation_with_words(), test_chunker_returns_empty_for_only_punctuation_and_symbols(), test_multilingual_prose_preserves_sentences_and_window(), test_paragraph_end_metadata_marks_each_paragraph_boundary(), test_skips_punctuation_only_chunks_and_preserves_paragraph_end()

### Community 102 - "main.py"
Cohesion: 0.10
Nodes (5): RecoveryReport, InstanceAlreadyRunningError, AppContainer, _iter_imported_modules(), test_domain_and_application_have_zero_ui_or_tts_sdk_imports()

### Community 103 - "ElidedLabel"
Cohesion: 0.06
Nodes (7): 7. UI Design Contract: Dark Audio Workstation, 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager, CancelJobDialog, ElidedLabel, _build_media_icon(), JobCardWidget, QueueListWidget

### Community 104 - "logging"
Cohesion: 0.19
Nodes (9): _configure_cpu_threads(), _emit(), _ensure_perth_watermarker(), _heartbeat_loop(), _beat(), _is_cuda_oom(), _log_stderr(), main() (+1 more)

### Community 106 - "test_main_window_headless.py"
Cohesion: 0.18
Nodes (8): _assert_siblings_non_overlapping(), _image_diff_percent(), test_dialogs_render_cleanly_without_overlap(), test_header_displays_app_logo_before_title(), test_main_entrypoint_bootstraps_window_cleanly(), test_main_window_layout_geometry_no_clipping_and_visual_regression(), test_mouse_wheel_never_changes_settings_but_dropdown_click_works(), test_weights_download_layout_no_overlap_or_clipping()

### Community 108 - ".chunk"
Cohesion: 0.33
Nodes (3): has_speakable_text(), test_oversized_sentence_splits_on_clause_then_word_boundary(), test_preserves_abbreviations_decimals_dates_and_quoted_dialogue()

### Community 109 - "_split_oversized_sentence"
Cohesion: 0.33
Nodes (3): _find_clause_split(), _find_word_split(), _split_oversized_sentence()

### Community 110 - "EngineRegistry"
Cohesion: 0.08
Nodes (9): 2. Domain Layer, Validation & Fixed TextChunker, _engine_binding_key(), _resolve_device_label(), AppConfig, TtsEnginePlugin, TtsPipeline, create_engine_registry(), test_tts_adapter_contract() (+1 more)

### Community 113 - "piper/worker.py"
Cohesion: 0.31
Nodes (6): _compute_onnx_threads(), _emit(), _init_pool_worker(), main(), _synthesize_one(), test_piper_onnx_thread_calculation_is_bounded()

### Community 114 - "Design"
Cohesion: 0.40
Nodes (4): Context, Design, Goals / Non-Goals, Risks / Trade-offs

### Community 115 - "atomic_write_bytes"
Cohesion: 0.50
Nodes (3): atomic_write_bytes(), atomic_write_text(), test_atomic_write_helpers_leave_no_tmp_files()

### Community 120 - "PiperSettingsPanel"
Cohesion: 0.14
Nodes (6): format_piper_voice_label(), language_for_piper_voice(), EngineRequirementsInfo, PiperSettingsPanel, _validate_piper_weights(), test_voice_labels_have_no_redundant_language_prefix()

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 800 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **41 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Job` connect `Job` to `AppPresenter`, `typing`, `SqliteJobRepository`, `ElidedLabel`, `._on_jobs_updated`, `pytest`, `MainWindow`, `Chunk`, `EngineRegistry`, `JobStatus`, `EngineSnapshot`, `Hexagonal Architecture Overview`, `test_single_click_pause_and_in_place_updates_during_rapid_progress`, `main.py`, `test_e2e_full_real_piper_download_pause_resume_cancel_and_cleanup`, `test_add_to_queue_multi_file_all_invalid_shows_warning`, `main_window.py`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._
- **Are the 22 inferred relationships involving `Job` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Job` has 22 INFERRED edges - model-reasoned connections that need verification._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Технічна специфікація TTS-модуля: Read-Aloud-v-2` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `Chunk` connect `main.py` to `Job`, `SqliteJobRepository`, `test_chatterbox_stability.py`, `JobStatus`, `test_cleanup_and_recovery.py`, `EdgePipeline`, `Chunk`, `FatalError`, `TtsPipeline`, `ChatterboxPipeline`, `Hexagonal Architecture Overview`, `_FourthMockPlugin`, `_FourthMockPipeline`, `typing`, `chunker.py`, `_RecordingPlugin`, `test_chatterbox_stability.py`, `.chunk`, `EngineRegistry`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `MainWindow` (e.g. with `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` and `EngineSettingsPanel`) actually correct?**
  _`MainWindow` has 24 INFERRED edges - model-reasoned connections that need verification._
- **Should `Технічна специфікація TTS-модуля: Piper TTS для Read-Aloud-v-2` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._