# Graph Report - Read-Aloud-v-2  (2026-12-07)

## Corpus Check
- 113 files · ~53,860 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 5, .toml 1, .qss 1)

## Summary
- 1615 nodes · 3966 edges · 97 communities (51 shown, 46 thin omitted)
- Extraction: 84% EXTRACTED · 16% INFERRED · 0% AMBIGUOUS · INFERRED: 620 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1d9b4b64`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- read-aloud-v-2
- ADDED Requirements
- Read-Aloud v2
- ADDED Requirements
- ADDED Requirements
- build_container
- EngineSettingsPanel
- Requirement: Fixed Sentence-Preserving Text Chunking
- Job
- ADDED Requirements
- Job
- StorageError
- Proposal
- EngineSnapshot
- JobOrchestrator
- SqliteJobRepository
- JobRepositoryPort
- TrustedModelDownloader
- edge/pipeline.py
- _FakeRepo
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
- TtsPipeline
- ChatterboxPipeline
- install.sh
- ChatterboxSettingsPanel
- test_tts_adapter_contract.py
- _FourthMockPipeline
- EngineSettingsRegistry
- ChatterboxPlugin
- resource_monitor.py
- test_widgets_and_theme.py
- update.sh
- build_piper_manifest
- XdgPaths
- RuntimeMetrics
- _RecordingPlugin
- OomBanner
- downloader.py
- ExportConfig
- Decisions
- test_architecture_boundaries.py
- uninstall.sh
- PiperSettingsPanel
- TextChunker
- test_main_window_layout_geometry_no_clipping_and_visual_regression
- ElidedLabel
- _TrustedHttpsRedirectHandler
- EdgeSettingsPanel
- SingleGpuSlotLock
- models.py
- _FourthMockPlugin
- LocalModelMetricsDialog
- AGENT.md
- _FakeOpener
- test_engine_panels.py
- .publish
- ExportConfig
- Tasks
- .current_engine_panel
- _any_pid_alive
- test_worker_host_and_registry.py

## God Nodes (most connected - your core abstractions)
1. `Job` - 71 edges
2. `MainWindow` - 65 edges
3. `AppPresenter` - 56 edges
4. `Chunk` - 52 edges
5. `JobStatus` - 46 edges
6. `ValidationError` - 45 edges
7. `RuntimeMetrics` - 38 edges
8. `JobOrchestrator` - 37 edges
9. `EngineSnapshot` - 36 edges
10. `HybridWeightsWidget` - 35 edges

## Surprising Connections (you probably didn't know these)
- `Risks / Trade-offs` --references--> `RecoveryService`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/application/recovery_service.py
- `9. Verification & Testing Architecture` --references--> `TextChunker`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/domain/chunker.py
- `6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export` --references--> `JobStatus`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/domain/models.py
- `2. Domain Layer, Validation & Fixed TextChunker` --references--> `Chunk`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/domain/models.py
- `Hexagonal Architecture Overview` --references--> `Chunk`  [INFERRED]
  README.md → src/read_aloud/domain/models.py

## Import Cycles
- None detected.

## Communities (97 total, 46 thin omitted)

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

### Community 5 - "build_container"
Cohesion: 0.07
Nodes (12): 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export, EnqueueJobUseCase, ImportedText, ImportTxtUseCase, ValidatedTextLike, TextChunker, FfmpegAudioProcessor, ResourceMonitor (+4 more)

### Community 7 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): ADDED Requirements, Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 8 - "Job"
Cohesion: 0.14
Nodes (3): QueueService, ReorderQueueUseCase, test_import_enqueue_snapshot_immutability_and_reorder()

### Community 9 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Scenario: Launching a second application instance (+5 more)

### Community 10 - "Job"
Cohesion: 0.15
Nodes (12): 2. Domain Layer, Validation & Fixed TextChunker, Hexagonal Architecture Overview, ExportFormat, EngineSnapshot, Job, JobStatus, _row_to_job(), _populate_demo_state() (+4 more)

### Community 11 - "StorageError"
Cohesion: 0.15
Nodes (9): StorageError, atomic_write_bytes(), atomic_write_text(), JobWorkspaceManager, test_atomic_write_helpers_leave_no_tmp_files(), test_cleanup_tmp_files_removes_only_tmp_artifacts(), test_delete_workspace_removes_confined_dir_and_rejects_escapes(), test_duplicate_filename_imports_get_distinct_ulid_workspaces() (+1 more)

### Community 12 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 13 - "EngineSnapshot"
Cohesion: 0.21
Nodes (8): _ffprobe_info(), test_e2e_chatterbox_cuda_oom_clean_kill_and_one_click_cpu_fallback(), test_e2e_edge_429_recovery_and_403_fail_fast_with_upgrade_hint(), create_pipeline(), test_e2e_pause_resume_reorder_and_confirmed_cancel_deletes_workspace(), test_e2e_sigkill_crash_recovery_reuses_completed_chunks_only(), test_e2e_utf8_and_cp1251_export_mp3_wav_and_collision_suffix(), _write_tone_subprocess_worker()

### Community 15 - "SqliteJobRepository"
Cohesion: 0.11
Nodes (9): Chunk, ChunkStatus, _row_to_chunk(), SqliteJobRepository, _utc_now_iso(), test_recovery_service_reconciles_mid_job_crash_and_tmp_files(), test_job_and_chunk_crud_snapshot_and_cascade_delete(), test_queue_ordering_and_app_state_persist_across_reopen() (+1 more)

### Community 16 - "JobRepositoryPort"
Cohesion: 0.13
Nodes (5): 6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export, _chunk_file_is_valid(), RecoveryService, WorkspacePort, JobRepositoryPort

### Community 25 - "TrustedModelDownloader"
Cohesion: 0.17
Nodes (6): TrustedModelDownloader, test_chatterbox_partial_download_fetches_only_missing_files(), test_downloader_cancel_stops_transfer_and_cleans_tmp(), test_downloader_rejects_sha256_mismatch_and_cleans_tmp(), test_downloader_skips_already_downloaded_weights_with_zero_http_requests(), test_downloader_verifies_sha256_and_writes_atomically()

### Community 26 - "edge/pipeline.py"
Cohesion: 0.06
Nodes (8): TransientError, classify_edge_error(), EdgePipeline, _run_all(), _task(), _extract_http_status(), _extract_retry_after(), EdgePlugin

### Community 28 - "_FakeRepo"
Cohesion: 0.13
Nodes (9): _FakeAudioProcessor, _FakeEventBus, _FakeMonitor, _FakeRepo, _make_job(), test_manual_unload_and_oom_pause_event(), test_pause_resume_reuses_completed_chunks_and_cancel_cleans_workspace(), _on_chunk() (+1 more)

### Community 31 - "main_window.py"
Cohesion: 0.08
Nodes (3): DeleteWeightsDialog, EngineRequirementsDialog, create_default_registry()

### Community 32 - "ffmpeg_processor.py"
Cohesion: 0.06
Nodes (38): _append_silence_wav_atomic(), _compute_pcm_rms(), _fsync_file(), _resolve_collision_safe_path(), _sanitize_stem(), _emit(), _ensure_perth_watermarker(), _is_cuda_oom() (+30 more)

### Community 35 - "Job"
Cohesion: 0.14
Nodes (3): ControlJobUseCase, ValidationError, test_control_job_pause_resume_retry_cancel_and_global_pause()

### Community 42 - "SubprocessWorkerHost"
Cohesion: 0.14
Nodes (4): FatalError, SubprocessWorkerHost, test_worker_host_graceful_shutdown_and_resource_monitor(), test_worker_host_sigkill_kills_stubborn_process_group_within_3s()

### Community 44 - "Path"
Cohesion: 0.17
Nodes (6): _DownloadCancelled, _safe_target_path(), UntrustedSourceError, validate_trusted_url(), test_validate_trusted_url_accepts_official_hf_https(), test_validate_trusted_url_rejects_untrusted_or_insecure_urls()

### Community 46 - "EngineRegistry"
Cohesion: 0.11
Nodes (7): 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration, _engine_binding_key(), _resolve_device_label(), TtsEnginePlugin, EngineRegistry, create_engine_registry(), test_engine_registry_register_and_entry_points_discovery()

### Community 48 - "SystemResources"
Cohesion: 0.18
Nodes (9): SystemResources, _format_cpu(), _format_disk(), _format_gpu(), _format_gpu_vram(), _format_ram(), _format_swap(), _format_temps() (+1 more)

### Community 53 - "install.sh"
Cohesion: 0.23
Nodes (23): check_dependencies(), check_python_minor(), ensure_python_runtime(), err(), find_python312(), find_python314(), find_python315(), install_launcher_and_desktop() (+15 more)

### Community 54 - "ChatterboxSettingsPanel"
Cohesion: 0.16
Nodes (3): missing_chatterbox_files(), ChatterboxSettingsPanel, _validate_chatterbox_weights()

### Community 55 - "test_tts_adapter_contract.py"
Cohesion: 0.11
Nodes (6): test_chatterbox_languages_and_cuda_oom_clean_kill(), test_edge_403_fatal_fails_fast_with_upgrade_hint(), test_edge_429_backoff_and_semaphore_concurrency(), test_edge_429_exhausted_raises_transient_error(), test_tts_adapter_contract(), _write_mock_subprocess_worker()

### Community 59 - "resource_monitor.py"
Cohesion: 0.17
Nodes (11): _collect_alive_tree_pids(), _query_gpu_summary_nvidia_smi(), _query_gpu_summary_pynvml(), _query_vram_nvidia_smi(), _query_vram_pynvml(), _sample_cpu_metrics(), _sample_cpu_temp_c(), _sample_disk_metrics() (+3 more)

### Community 60 - "test_widgets_and_theme.py"
Cohesion: 0.13
Nodes (5): load_dark_workstation_qss(), test_dark_workstation_qss_tokens_fonts_spinbox_and_focus_ring(), test_hybrid_weights_widget_download_and_local_dir_validation(), test_metrics_dialog_escaped_ampersand_and_live_unload(), test_model_status_pill_reflects_active_and_inactive_metrics()

### Community 61 - "update.sh"
Cohesion: 0.31
Nodes (16): acquire_lock(), atomic_swap_current(), err(), find_python315(), log(), main(), normalize_tag(), prune_old_releases() (+8 more)

### Community 62 - "build_piper_manifest"
Cohesion: 0.22
Nodes (6): build_chatterbox_manifest(), build_piper_manifest(), DownloadFileSpec, test_build_manifests_and_reject_invalid_piper_voice(), test_main_window_download_and_delete_weights_flow_for_piper_and_chatterbox(), test_main_window_download_button_wires_to_trusted_downloader()

### Community 63 - "XdgPaths"
Cohesion: 0.06
Nodes (14): configure_jsonl_logger(), redact_string(), redact_value(), RedactingJsonlFormatter, _env_path(), SingleInstanceLock, XdgPaths, main() (+6 more)

### Community 64 - "RuntimeMetrics"
Cohesion: 0.21
Nodes (3): RuntimeMetrics, test_ui_event_loop_jitter_under_50ms_during_background_queued_updates(), background_emitter()

### Community 68 - "ExportConfig"
Cohesion: 0.20
Nodes (5): _assert_no_surviving_children(), test_gpu_vram_zero_mib_after_worker_shutdown(), test_sequential_chatterbox_gpu_to_piper_cpu_to_edge_switching_and_rss_delta(), test_zero_surviving_children_across_completion_pause_cancel_and_manual_unload(), _write_worker_with_memory_alloc()

### Community 69 - "Decisions"
Cohesion: 0.18
Nodes (10): 1. Python Runtime Split (Verified 2026-12-07), 2. Hexagonal Architecture & Package Layout, 5. Ephemeral OS Processes & Guaranteed Zero RAM/VRAM Release, 8. Ubuntu XDG Packaging & Hybrid Weight Management, 9. Verification & Testing Architecture, Context, Decisions, Design (+2 more)

### Community 70 - "test_architecture_boundaries.py"
Cohesion: 0.24
Nodes (5): AppConfig, _iter_imported_modules(), test_domain_and_application_have_zero_ui_or_tts_sdk_imports(), test_domain_configs_lock_chunk_bounds_without_override(), test_job_status_contains_all_required_states()

### Community 71 - "uninstall.sh"
Cohesion: 0.50
Nodes (7): check_not_running(), confirm_purge(), err(), log(), main(), uninstall.sh script, usage()

### Community 72 - "PiperSettingsPanel"
Cohesion: 0.12
Nodes (5): format_piper_voice_label(), language_for_piper_voice(), EngineRequirementsInfo, PiperSettingsPanel, _validate_piper_weights()

### Community 73 - "TextChunker"
Cohesion: 0.07
Nodes (23): _extract_preceding_token(), _find_clause_split(), _find_word_split(), _next_non_space_index(), _should_keep_together(), _split_oversized_sentence(), _split_sentences(), _decode_utf8_or_cp1251() (+15 more)

### Community 74 - "test_main_window_layout_geometry_no_clipping_and_visual_regression"
Cohesion: 0.27
Nodes (6): _assert_siblings_non_overlapping(), _image_diff_percent(), test_dialogs_render_cleanly_without_overlap(), test_main_entrypoint_bootstraps_window_cleanly(), test_main_window_layout_geometry_no_clipping_and_visual_regression(), test_weights_download_layout_no_overlap_or_clipping()

### Community 75 - "ElidedLabel"
Cohesion: 0.07
Nodes (7): 7. UI Design Contract: Dark Audio Workstation, 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager, CancelJobDialog, ElidedLabel, JobCardWidget, ModelStatusPill, QueueListWidget

### Community 76 - "_TrustedHttpsRedirectHandler"
Cohesion: 0.20
Nodes (4): _extract_sha256_header(), _TrustedHttpsRedirectHandler, test_redirect_handler_blocks_untrusted_redirect_target(), test_redirect_handler_captures_x_linked_etag_and_ignores_cdn_etag()

### Community 77 - "EdgeSettingsPanel"
Cohesion: 0.19
Nodes (3): format_edge_voice_label(), language_for_edge_voice(), EdgeSettingsPanel

### Community 79 - "models.py"
Cohesion: 0.12
Nodes (3): RecoveryReport, InstanceAlreadyRunningError, ReadAloudError

### Community 80 - "_FourthMockPlugin"
Cohesion: 0.12
Nodes (3): _FourthMockPipeline, _FourthMockPlugin, _MockEdgeCommunicate

### Community 82 - "AGENT.md"
Cohesion: 0.29
Nodes (5): Architecture Boundaries (Strict), Core Invariants, Python Runtime Split (Verified on PyPI 2026-12-07), Ubuntu Lifecycle Scripts & Hybrid Weights, Verification Commands

### Community 84 - "test_engine_panels.py"
Cohesion: 0.39
Nodes (4): _assert_no_chunk_override(), test_chatterbox_panel_target_languages_no_uk_and_no_chunk_override(), test_edge_panel_concurrency_1_to_5_default_3_and_no_chunk_override(), test_piper_panel_bounds_validation_and_no_chunk_override()

### Community 86 - "ExportConfig"
Cohesion: 0.14
Nodes (5): EngineRegistryPort, EventBusPort, ExportConfig, AudioProcessorPort, MonitorPort

### Community 87 - "Tasks"
Cohesion: 0.20
Nodes (8): 4. Engine-Specific Pipelines, 1. Project Scaffold, Dependencies & XDG Foundations, 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines, 6. Ubuntu XDG Lifecycle Scripts & Documentation, 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification, Tasks, OomError, _raise_oom()

### Community 89 - ".current_engine_panel"
Cohesion: 0.24
Nodes (3): test_dynamic_panel_switching_and_ocp_fourth_mock_engine_registration(), __init__(), test_local_model_pill_and_info_button_visibility_per_engine()

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 585 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **46 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `EngineSettingsPanel`, `Job`, `main_window.py`, `AppPresenter`, `SystemResources`, `HybridWeightsWidget`, `build_piper_manifest`, `XdgPaths`, `RuntimeMetrics`, `test_main_window_layout_geometry_no_clipping_and_visual_regression`, `ElidedLabel`, `models.py`, `LocalModelMetricsDialog`, `._build_inspector_pane`, `.current_engine_panel`, `.set_jobs`, `.show_crash_recovered_banner`, `.show_oom`, `.set_source_file`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Are the 17 inferred relationships involving `Job` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Job` has 17 INFERRED edges - model-reasoned connections that need verification._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `Job` connect `Job` to `AppPresenter`, `Job`, `build_container`, `Job`, `MainWindow`, `ElidedLabel`, `JobOrchestrator`, `models.py`, `JobRepositoryPort`, `SqliteJobRepository`, `.set_jobs`, `_FakeRepo`, `pathlib`, `main_window.py`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `MainWindow` (e.g. with `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` and `ExportFormat`) actually correct?**
  _`MainWindow` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._