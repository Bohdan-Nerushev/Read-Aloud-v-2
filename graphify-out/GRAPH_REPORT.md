# Graph Report - Read-Aloud-v-2  (2026-12-07)

## Corpus Check
- 117 files · ~58,640 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 5, .toml 1, .qss 1)

## Summary
- 1730 nodes · 4281 edges · 100 communities (51 shown, 49 thin omitted)
- Extraction: 85% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 663 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `20d7c5bd`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- read-aloud-v-2
- ADDED Requirements
- Read-Aloud v2
- ADDED Requirements
- ADDED Requirements
- ValidatedTextLike
- EngineSettingsPanel
- Requirement: Fixed Sentence-Preserving Text Chunking
- ffmpeg_processor.py
- ADDED Requirements
- test_architecture_boundaries.py
- StorageError
- Proposal
- EngineSnapshot
- JobOrchestrator
- SqliteJobRepository
- Chunk
- TrustedModelDownloader
- EdgePlugin
- test_orchestrator.py
- main_window.py
- ffmpeg_processor.py
- AppPresenter
- Job
- SubprocessWorkerHost
- MainWindow
- Path
- PiperPlugin
- EngineRegistry
- FatalError
- SystemResources
- test_e2e_workflows.py
- HybridWeightsWidget
- Path
- ChatterboxPipeline
- install.sh
- pytest
- test_tts_adapter_contract.py
- _FourthMockPipeline
- chatterbox_panel.py
- ChatterboxPlugin
- resource_monitor.py
- validate_and_read_txt
- update.sh
- build_chatterbox_manifest
- XdgPaths
- RuntimeMetrics
- _RecordingPlugin
- OomBanner
- downloader.py
- ExportConfig
- edge/pipeline.py
- test_startup_failure_marks_job_failed_without_spinning
- uninstall.sh
- test_widgets_and_theme.py
- TextChunker
- test_main_window_layout_geometry_no_clipping_and_visual_regression
- QueueListWidget
- _TrustedHttpsRedirectHandler
- EdgeSettingsPanel
- SingleGpuSlotLock
- main.py
- LogsDialog
- AGENT.md
- _FakeOpener
- validate_trusted_url
- .publish
- orchestrator.py
- 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager
- .current_engine_panel
- Decisions
- ResourceMonitor
- test_engine_panels.py
- pathlib
- EngineRequirementsDialog
- logs.sh
- .set_source_file
- test_red_x_cancel_flow_eta_display_and_orchestrator_wake

## God Nodes (most connected - your core abstractions)
1. `Job` - 73 edges
2. `MainWindow` - 68 edges
3. `JobOrchestrator` - 55 edges
4. `AppPresenter` - 53 edges
5. `Chunk` - 47 edges
6. `ValidationError` - 45 edges
7. `JobStatus` - 40 edges
8. `EngineSnapshot` - 36 edges
9. `HybridWeightsWidget` - 35 edges
10. `RuntimeMetrics` - 34 edges

## Surprising Connections (you probably didn't know these)
- `Risks / Trade-offs` --references--> `RecoveryService`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/application/recovery_service.py
- `9. Verification & Testing Architecture` --references--> `TextChunker`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/domain/chunker.py
- `4. Engine-Specific Pipelines` --references--> `OomError`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/domain/errors.py
- `2. Domain Layer, Validation & Fixed TextChunker` --references--> `AppConfig`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/domain/configs.py
- `3. Persistence, ULID Workspaces, Crash Recovery & Audio Export` --references--> `JobWorkspaceManager`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/infrastructure/persistence/workspace_manager.py

## Import Cycles
- None detected.

## Communities (100 total, 49 thin omitted)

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

### Community 7 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): ADDED Requirements, Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 8 - "ffmpeg_processor.py"
Cohesion: 0.06
Nodes (17): FatalError, TransientError, _append_silence_wav_atomic(), _compute_pcm_rms(), FfmpegAudioProcessor, _fsync_file(), _resolve_collision_safe_path(), _sanitize_stem() (+9 more)

### Community 9 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Scenario: Launching a second application instance (+5 more)

### Community 10 - "test_architecture_boundaries.py"
Cohesion: 0.24
Nodes (5): AppConfig, _iter_imported_modules(), test_domain_and_application_have_zero_ui_or_tts_sdk_imports(), test_domain_configs_lock_chunk_bounds_without_override(), test_job_status_contains_all_required_states()

### Community 11 - "StorageError"
Cohesion: 0.12
Nodes (9): ChunkStatus, atomic_write_bytes(), atomic_write_text(), JobWorkspaceManager, test_atomic_write_helpers_leave_no_tmp_files(), test_cleanup_tmp_files_removes_only_tmp_artifacts(), test_delete_workspace_removes_confined_dir_and_rejects_escapes(), test_duplicate_filename_imports_get_distinct_ulid_workspaces() (+1 more)

### Community 12 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 13 - "EngineSnapshot"
Cohesion: 0.18
Nodes (10): ExportConfig, EngineSnapshot, _ffprobe_info(), _make_stack(), test_e2e_chatterbox_cuda_oom_clean_kill_and_one_click_cpu_fallback(), test_e2e_edge_429_recovery_and_403_fail_fast_with_upgrade_hint(), test_e2e_pause_resume_reorder_and_confirmed_cancel_deletes_workspace(), test_e2e_sigkill_crash_recovery_reuses_completed_chunks_only() (+2 more)

### Community 15 - "SqliteJobRepository"
Cohesion: 0.12
Nodes (10): StorageError, _row_to_chunk(), _row_to_job(), SqliteJobRepository, _utc_now_iso(), test_recovery_service_reconciles_mid_job_crash_and_tmp_files(), _make_job(), test_job_and_chunk_crud_snapshot_and_cascade_delete() (+2 more)

### Community 16 - "Chunk"
Cohesion: 0.08
Nodes (15): 6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export, 2. Domain Layer, Validation & Fixed TextChunker, 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export, Hexagonal Architecture Overview, _chunk_file_is_valid(), RecoveryReport, RecoveryService, WorkspacePort (+7 more)

### Community 25 - "TrustedModelDownloader"
Cohesion: 0.19
Nodes (10): build_piper_manifest(), TrustedModelDownloader, _FakeOpener, test_chatterbox_partial_download_fetches_only_missing_files(), test_downloader_cancel_stops_transfer_and_cleans_tmp(), test_downloader_rejects_sha256_mismatch_and_cleans_tmp(), test_downloader_skips_already_downloaded_weights_with_zero_http_requests(), test_downloader_verifies_sha256_and_writes_atomically() (+2 more)

### Community 28 - "test_orchestrator.py"
Cohesion: 0.12
Nodes (15): _FakeAudioProcessor, _FakeEventBus, _FakeMonitor, _FakeRepo, _make_job(), test_background_runner_auto_starts_on_enqueue_and_wake(), test_background_runner_pause_unloads_and_resume_reloads_keeping_progress(), test_cancel_queued_job_while_another_is_active_keeps_active_engine() (+7 more)

### Community 32 - "ffmpeg_processor.py"
Cohesion: 0.09
Nodes (28): _emit(), _ensure_perth_watermarker(), _is_cuda_oom(), main(), _save_wav_atomic(), _compute_onnx_threads(), _emit(), _init_pool_worker() (+20 more)

### Community 35 - "Job"
Cohesion: 0.09
Nodes (4): ControlJobUseCase, ValidationError, Job, test_control_job_pause_resume_retry_cancel_and_global_pause()

### Community 42 - "SubprocessWorkerHost"
Cohesion: 0.13
Nodes (5): _any_pid_alive(), _is_pid_alive(), SubprocessWorkerHost, test_worker_host_graceful_shutdown_and_resource_monitor(), test_worker_host_sigkill_kills_stubborn_process_group_within_3s()

### Community 44 - "Path"
Cohesion: 0.20
Nodes (3): _DownloadCancelled, DownloadFileSpec, _safe_target_path()

### Community 46 - "EngineRegistry"
Cohesion: 0.12
Nodes (8): 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration, 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines, _engine_binding_key(), _resolve_device_label(), TtsEnginePlugin, EngineRegistry, create_engine_registry(), test_engine_registry_register_and_entry_points_discovery()

### Community 48 - "SystemResources"
Cohesion: 0.19
Nodes (9): SystemResources, _format_cpu(), _format_disk(), _format_gpu(), _format_gpu_vram(), _format_ram(), _format_swap(), _format_temps() (+1 more)

### Community 50 - "HybridWeightsWidget"
Cohesion: 0.05
Nodes (7): format_piper_voice_label(), EngineRequirementsInfo, ChatterboxSettingsPanel, PiperSettingsPanel, _validate_piper_weights(), _default_validator(), HybridWeightsWidget

### Community 53 - "install.sh"
Cohesion: 0.23
Nodes (23): check_dependencies(), check_python_minor(), ensure_python_runtime(), err(), find_python312(), find_python314(), find_python315(), install_launcher_and_desktop() (+15 more)

### Community 54 - "pytest"
Cohesion: 0.14
Nodes (10): _default_rate_for(), EtaEstimator, _normalize_device_bucket(), resolve_job_device_bucket(), _make_job(), test_default_rates_and_terminal_statuses(), test_estimate_queue_eta_sums_non_terminal_jobs(), test_mark_paused_prevents_pause_duration_from_skewing_eta() (+2 more)

### Community 55 - "test_tts_adapter_contract.py"
Cohesion: 0.07
Nodes (9): _FourthMockPipeline, _FourthMockPlugin, _MockEdgeCommunicate, test_chatterbox_languages_and_cuda_oom_clean_kill(), test_edge_403_fatal_fails_fast_with_upgrade_hint(), test_edge_429_backoff_and_semaphore_concurrency(), test_edge_429_exhausted_raises_transient_error(), test_tts_adapter_contract() (+1 more)

### Community 57 - "chatterbox_panel.py"
Cohesion: 0.08
Nodes (6): language_for_edge_voice(), language_for_piper_voice(), configure_combo_box(), create_default_registry(), EngineSettingsRegistry, RegisteredEnginePanel

### Community 59 - "resource_monitor.py"
Cohesion: 0.09
Nodes (12): _collect_alive_tree_pids(), _query_gpu_summary_nvidia_smi(), _query_gpu_summary_pynvml(), _query_vram_nvidia_smi(), _sample_cpu_metrics(), _sample_cpu_temp_c(), _sample_disk_metrics(), _sample_gpu_metrics() (+4 more)

### Community 60 - "validate_and_read_txt"
Cohesion: 0.18
Nodes (11): _decode_utf8_or_cp1251(), _reject_binary_bytes(), validate_and_read_txt(), ValidatedText, test_rejects_binary_nul_control_and_undecodable_bytes(), test_rejects_empty_and_whitespace_only_files(), test_rejects_missing_and_directory_paths(), test_rejects_unreadable_file() (+3 more)

### Community 61 - "update.sh"
Cohesion: 0.31
Nodes (16): acquire_lock(), atomic_swap_current(), err(), find_python315(), log(), main(), normalize_tag(), prune_old_releases() (+8 more)

### Community 63 - "XdgPaths"
Cohesion: 0.05
Nodes (17): configure_jsonl_logger(), redact_string(), redact_value(), RedactingJsonlFormatter, _env_path(), SingleInstanceLock, XdgPaths, _extract_logs_subcommand_args() (+9 more)

### Community 64 - "RuntimeMetrics"
Cohesion: 0.15
Nodes (5): RuntimeMetrics, ModelStatusPill, test_ui_event_loop_jitter_under_50ms_during_background_queued_updates(), background_emitter(), test_metrics_dialog_escaped_ampersand_and_live_unload()

### Community 68 - "ExportConfig"
Cohesion: 0.16
Nodes (6): _assert_no_surviving_children(), _make_orchestrator(), test_gpu_vram_zero_mib_after_worker_shutdown(), test_sequential_chatterbox_gpu_to_piper_cpu_to_edge_switching_and_rss_delta(), test_zero_surviving_children_across_completion_pause_cancel_and_manual_unload(), _write_worker_with_memory_alloc()

### Community 69 - "edge/pipeline.py"
Cohesion: 0.22
Nodes (3): classify_edge_error(), _extract_http_status(), _extract_retry_after()

### Community 70 - "test_startup_failure_marks_job_failed_without_spinning"
Cohesion: 0.13
Nodes (3): _handler(), test_startup_failure_marks_job_failed_without_spinning(), test_stop_background_runner_and_shutdown_are_idempotent()

### Community 71 - "uninstall.sh"
Cohesion: 0.50
Nodes (7): check_not_running(), confirm_purge(), err(), log(), main(), uninstall.sh script, usage()

### Community 72 - "test_widgets_and_theme.py"
Cohesion: 0.12
Nodes (7): load_dark_workstation_qss(), _sample_job(), test_dark_workstation_qss_tokens_fonts_spinbox_and_focus_ring(), test_hybrid_weights_widget_download_and_local_dir_validation(), test_logs_dialog_empty_live_refresh_selectable_and_copyable(), test_model_status_pill_reflects_active_and_inactive_metrics(), test_queue_list_and_job_card_states()

### Community 73 - "TextChunker"
Cohesion: 0.11
Nodes (12): _extract_preceding_token(), _find_clause_split(), _find_word_split(), _next_non_space_index(), _should_keep_together(), _split_oversized_sentence(), _split_sentences(), test_chunker_bounds_are_locked_without_override() (+4 more)

### Community 74 - "test_main_window_layout_geometry_no_clipping_and_visual_regression"
Cohesion: 0.27
Nodes (6): _assert_siblings_non_overlapping(), _image_diff_percent(), test_dialogs_render_cleanly_without_overlap(), test_main_entrypoint_bootstraps_window_cleanly(), test_main_window_layout_geometry_no_clipping_and_visual_regression(), test_weights_download_layout_no_overlap_or_clipping()

### Community 76 - "_TrustedHttpsRedirectHandler"
Cohesion: 0.16
Nodes (4): _extract_sha256_header(), _TrustedHttpsRedirectHandler, test_redirect_handler_blocks_untrusted_redirect_target(), test_redirect_handler_captures_x_linked_etag_and_ignores_cdn_etag()

### Community 77 - "EdgeSettingsPanel"
Cohesion: 0.24
Nodes (3): format_edge_voice_label(), EdgeSettingsPanel, test_voice_labels_have_no_redundant_language_prefix()

### Community 79 - "main.py"
Cohesion: 0.09
Nodes (9): EventBus, QueueService, ImportedText, ImportTxtUseCase, ReorderQueueUseCase, InstanceAlreadyRunningError, AppContainer, build_container() (+1 more)

### Community 82 - "AGENT.md"
Cohesion: 0.29
Nodes (5): Architecture Boundaries (Strict), Core Invariants, Python Runtime Split (Verified on PyPI 2026-12-07), Ubuntu Lifecycle Scripts & Hybrid Weights, Verification Commands

### Community 84 - "validate_trusted_url"
Cohesion: 0.27
Nodes (4): UntrustedSourceError, validate_trusted_url(), test_validate_trusted_url_accepts_official_hf_https(), test_validate_trusted_url_rejects_untrusted_or_insecure_urls()

### Community 86 - "orchestrator.py"
Cohesion: 0.12
Nodes (5): EngineRegistryPort, EventBusPort, OomError, ReadAloudError, TtsPipeline

### Community 87 - "5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager"
Cohesion: 0.18
Nodes (6): 1. Project Scaffold, Dependencies & XDG Foundations, 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager, 6. Ubuntu XDG Lifecycle Scripts & Documentation, 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification, Tasks, CancelJobDialog

### Community 89 - ".current_engine_panel"
Cohesion: 0.17
Nodes (4): test_dynamic_panel_switching_and_ocp_fourth_mock_engine_registration(), __init__(), test_local_model_pill_and_info_button_visibility_per_engine(), test_popup_dialogs_are_single_instance_and_raised_on_repeat_click()

### Community 90 - "Decisions"
Cohesion: 0.15
Nodes (12): 1. Python Runtime Split (Verified 2026-12-07), 2. Hexagonal Architecture & Package Layout, 4. Engine-Specific Pipelines, 5. Ephemeral OS Processes & Guaranteed Zero RAM/VRAM Release, 7. UI Design Contract: Dark Audio Workstation, 8. Ubuntu XDG Packaging & Hybrid Weight Management, 9. Verification & Testing Architecture, Context (+4 more)

### Community 91 - "ResourceMonitor"
Cohesion: 0.24
Nodes (3): _query_vram_pynvml(), ResourceMonitor, _worker()

### Community 92 - "test_engine_panels.py"
Cohesion: 0.33
Nodes (4): _assert_no_chunk_override(), test_chatterbox_panel_target_languages_no_uk_and_no_chunk_override(), test_edge_panel_concurrency_1_to_5_default_3_and_no_chunk_override(), test_piper_panel_bounds_validation_and_no_chunk_override()

### Community 93 - "pathlib"
Cohesion: 0.10
Nodes (3): format_eta(), ExportFormat, test_format_eta()

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 626 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **49 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `RuntimeMetrics`, `OomBanner`, `.set_source_file`, `AppPresenter`, `test_red_x_cancel_flow_eta_display_and_orchestrator_wake`, `EngineSettingsPanel`, `test_main_window_layout_geometry_no_clipping_and_visual_regression`, `QueueListWidget`, `main.py`, `LogsDialog`, `HybridWeightsWidget`, `TrustedModelDownloader`, `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager`, `._build_inspector_pane`, `.current_engine_panel`, `XdgPaths`, `._on_jobs_updated`, `main_window.py`?**
  _High betweenness centrality (0.062) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `Job` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Job` has 11 INFERRED edges - model-reasoned connections that need verification._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `Job` connect `Job` to `AppPresenter`, `.set_source_file`, `test_red_x_cancel_flow_eta_display_and_orchestrator_wake`, `test_widgets_and_theme.py`, `QueueListWidget`, `MainWindow`, `JobOrchestrator`, `main.py`, `Chunk`, `SqliteJobRepository`, `.emit_jobs_updated`, `orchestrator.py`, `pytest`, `test_orchestrator.py`, `pathlib`, `._on_jobs_updated`, `main_window.py`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `MainWindow` (e.g. with `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` and `CancelJobDialog`) actually correct?**
  _`MainWindow` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._