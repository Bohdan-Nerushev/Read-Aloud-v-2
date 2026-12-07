# Graph Report - Read-Aloud-v-2  (2026-12-07)

## Corpus Check
- 113 files · ~54,160 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 5, .toml 1, .qss 1)

## Summary
- 1624 nodes · 3966 edges · 100 communities (49 shown, 51 thin omitted)
- Extraction: 85% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 607 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5a9791db`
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
- models.py
- StorageError
- Proposal
- EngineSnapshot
- JobOrchestrator
- SqliteJobRepository
- Chunk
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
- pytest
- update.sh
- build_chatterbox_manifest
- XdgPaths
- RuntimeMetrics
- _RecordingPlugin
- OomBanner
- downloader.py
- ExportConfig
- edge/pipeline.py
- JobStatus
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
- validate_trusted_url
- .publish
- EngineRegistryPort
- Tasks
- .current_engine_panel
- piper/worker.py
- EngineSnapshot
- test_worker_host_and_registry.py
- EngineRequirementsDialog
- DeleteWeightsDialog
- .set_source_file

## God Nodes (most connected - your core abstractions)
1. `Job` - 70 edges
2. `MainWindow` - 59 edges
3. `AppPresenter` - 55 edges
4. `Chunk` - 52 edges
5. `ValidationError` - 45 edges
6. `JobStatus` - 43 edges
7. `JobOrchestrator` - 37 edges
8. `RuntimeMetrics` - 36 edges
9. `EngineSnapshot` - 35 edges
10. `HybridWeightsWidget` - 34 edges

## Surprising Connections (you probably didn't know these)
- `Risks / Trade-offs` --references--> `RecoveryService`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/application/recovery_service.py
- `4. Engine-Specific Pipelines` --references--> `OomError`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/domain/errors.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `MainWindow`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/main_window.py
- `2. Domain Layer, Validation & Fixed TextChunker` --references--> `EngineSnapshot`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/domain/models.py
- `Hexagonal Architecture Overview` --references--> `EngineSnapshot`  [INFERRED]
  README.md → src/read_aloud/domain/models.py

## Import Cycles
- None detected.

## Communities (100 total, 51 thin omitted)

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
Cohesion: 0.13
Nodes (11): _append_silence_wav_atomic(), _compute_pcm_rms(), FfmpegAudioProcessor, _fsync_file(), _resolve_collision_safe_path(), _sanitize_stem(), _ffprobe_json(), test_export_audiobook_mp3_and_wav_with_collision_safe_suffixes() (+3 more)

### Community 9 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Scenario: Launching a second application instance (+5 more)

### Community 10 - "models.py"
Cohesion: 0.08
Nodes (10): RecoveryReport, ExportConfig, ExportFormat, ChunkStatus, _row_to_chunk(), _row_to_job(), _iter_imported_modules(), test_domain_and_application_have_zero_ui_or_tts_sdk_imports() (+2 more)

### Community 11 - "StorageError"
Cohesion: 0.15
Nodes (8): atomic_write_bytes(), atomic_write_text(), JobWorkspaceManager, test_atomic_write_helpers_leave_no_tmp_files(), test_cleanup_tmp_files_removes_only_tmp_artifacts(), test_delete_workspace_removes_confined_dir_and_rejects_escapes(), test_duplicate_filename_imports_get_distinct_ulid_workspaces(), test_save_and_load_chunks_is_atomic_and_round_trips()

### Community 12 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 13 - "EngineSnapshot"
Cohesion: 0.24
Nodes (9): _ffprobe_info(), _make_stack(), test_e2e_chatterbox_cuda_oom_clean_kill_and_one_click_cpu_fallback(), test_e2e_edge_429_recovery_and_403_fail_fast_with_upgrade_hint(), create_pipeline(), test_e2e_pause_resume_reorder_and_confirmed_cancel_deletes_workspace(), test_e2e_sigkill_crash_recovery_reuses_completed_chunks_only(), test_e2e_utf8_and_cp1251_export_mp3_wav_and_collision_suffix() (+1 more)

### Community 15 - "SqliteJobRepository"
Cohesion: 0.14
Nodes (9): StorageError, SqliteJobRepository, _utc_now_iso(), test_import_enqueue_snapshot_immutability_and_reorder(), test_recovery_service_reconciles_mid_job_crash_and_tmp_files(), _make_job(), test_job_and_chunk_crud_snapshot_and_cascade_delete(), test_queue_ordering_and_app_state_persist_across_reopen() (+1 more)

### Community 16 - "Chunk"
Cohesion: 0.07
Nodes (12): 6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export, Hexagonal Architecture Overview, EventBus, _chunk_file_is_valid(), RecoveryService, WorkspacePort, EnqueueJobUseCase, Chunk (+4 more)

### Community 25 - "TrustedModelDownloader"
Cohesion: 0.19
Nodes (10): build_piper_manifest(), TrustedModelDownloader, _FakeOpener, test_chatterbox_partial_download_fetches_only_missing_files(), test_downloader_cancel_stops_transfer_and_cleans_tmp(), test_downloader_rejects_sha256_mismatch_and_cleans_tmp(), test_downloader_skips_already_downloaded_weights_with_zero_http_requests(), test_downloader_verifies_sha256_and_writes_atomically() (+2 more)

### Community 26 - "edge/pipeline.py"
Cohesion: 0.09
Nodes (4): EdgePipeline, _run_all(), _task(), EdgePlugin

### Community 28 - "_FakeRepo"
Cohesion: 0.23
Nodes (9): _FakeAudioProcessor, _FakeEventBus, _FakeMonitor, _make_job(), test_manual_unload_and_oom_pause_event(), _raise_oom(), test_pause_resume_reuses_completed_chunks_and_cancel_cleans_workspace(), _on_chunk() (+1 more)

### Community 32 - "ffmpeg_processor.py"
Cohesion: 0.12
Nodes (22): _emit(), _ensure_perth_watermarker(), _is_cuda_oom(), main(), _save_wav_atomic(), _create_fake_github_release_tarball(), _create_fake_python_tarball(), _make_mock_python() (+14 more)

### Community 35 - "Job"
Cohesion: 0.10
Nodes (6): QueueService, ControlJobUseCase, ReorderQueueUseCase, ValidationError, Job, test_control_job_pause_resume_retry_cancel_and_global_pause()

### Community 42 - "SubprocessWorkerHost"
Cohesion: 0.15
Nodes (5): _any_pid_alive(), _is_pid_alive(), SubprocessWorkerHost, test_worker_host_graceful_shutdown_and_resource_monitor(), test_worker_host_sigkill_kills_stubborn_process_group_within_3s()

### Community 44 - "Path"
Cohesion: 0.20
Nodes (3): _DownloadCancelled, DownloadFileSpec, _safe_target_path()

### Community 46 - "EngineRegistry"
Cohesion: 0.11
Nodes (6): _engine_binding_key(), _resolve_device_label(), TtsEnginePlugin, EngineRegistry, create_engine_registry(), test_engine_registry_register_and_entry_points_discovery()

### Community 48 - "SystemResources"
Cohesion: 0.22
Nodes (9): SystemResources, _format_cpu(), _format_disk(), _format_gpu(), _format_gpu_vram(), _format_ram(), _format_swap(), _format_temps() (+1 more)

### Community 51 - "TtsPipeline"
Cohesion: 0.09
Nodes (6): 2. Domain Layer, Validation & Fixed TextChunker, AppConfig, AudioProcessorPort, ModelDownloaderPort, MonitorPort, TtsPipeline

### Community 53 - "install.sh"
Cohesion: 0.23
Nodes (23): check_dependencies(), check_python_minor(), ensure_python_runtime(), err(), find_python312(), find_python314(), find_python315(), install_launcher_and_desktop() (+15 more)

### Community 54 - "ChatterboxSettingsPanel"
Cohesion: 0.13
Nodes (3): EngineRequirementsInfo, ChatterboxSettingsPanel, _validate_chatterbox_weights()

### Community 55 - "test_tts_adapter_contract.py"
Cohesion: 0.11
Nodes (6): test_chatterbox_languages_and_cuda_oom_clean_kill(), test_edge_403_fatal_fails_fast_with_upgrade_hint(), test_edge_429_backoff_and_semaphore_concurrency(), test_edge_429_exhausted_raises_transient_error(), test_tts_adapter_contract(), _write_mock_subprocess_worker()

### Community 57 - "EngineSettingsRegistry"
Cohesion: 0.14
Nodes (3): create_default_registry(), EngineSettingsRegistry, RegisteredEnginePanel

### Community 59 - "resource_monitor.py"
Cohesion: 0.17
Nodes (11): _collect_alive_tree_pids(), _query_gpu_summary_nvidia_smi(), _query_gpu_summary_pynvml(), _query_vram_nvidia_smi(), _query_vram_pynvml(), _sample_cpu_metrics(), _sample_cpu_temp_c(), _sample_disk_metrics() (+3 more)

### Community 60 - "pytest"
Cohesion: 0.07
Nodes (19): _decode_utf8_or_cp1251(), _reject_binary_bytes(), validate_and_read_txt(), ValidatedText, _assert_no_chunk_override(), test_chatterbox_panel_target_languages_no_uk_and_no_chunk_override(), test_edge_panel_concurrency_1_to_5_default_3_and_no_chunk_override(), test_piper_panel_bounds_validation_and_no_chunk_override() (+11 more)

### Community 61 - "update.sh"
Cohesion: 0.31
Nodes (16): acquire_lock(), atomic_swap_current(), err(), find_python315(), log(), main(), normalize_tag(), prune_old_releases() (+8 more)

### Community 63 - "XdgPaths"
Cohesion: 0.06
Nodes (14): configure_jsonl_logger(), redact_string(), redact_value(), RedactingJsonlFormatter, _env_path(), SingleInstanceLock, XdgPaths, main() (+6 more)

### Community 64 - "RuntimeMetrics"
Cohesion: 0.16
Nodes (3): RuntimeMetrics, ModelStatusPill, test_metrics_dialog_escaped_ampersand_and_live_unload()

### Community 68 - "ExportConfig"
Cohesion: 0.16
Nodes (6): _assert_no_surviving_children(), _make_orchestrator(), test_gpu_vram_zero_mib_after_worker_shutdown(), test_sequential_chatterbox_gpu_to_piper_cpu_to_edge_switching_and_rss_delta(), test_zero_surviving_children_across_completion_pause_cancel_and_manual_unload(), _write_worker_with_memory_alloc()

### Community 69 - "edge/pipeline.py"
Cohesion: 0.18
Nodes (4): TransientError, classify_edge_error(), _extract_http_status(), _extract_retry_after()

### Community 71 - "uninstall.sh"
Cohesion: 0.50
Nodes (7): check_not_running(), confirm_purge(), err(), log(), main(), uninstall.sh script, usage()

### Community 72 - "PiperSettingsPanel"
Cohesion: 0.16
Nodes (4): format_piper_voice_label(), language_for_piper_voice(), PiperSettingsPanel, _validate_piper_weights()

### Community 73 - "TextChunker"
Cohesion: 0.07
Nodes (25): 1. Python Runtime Split (Verified 2026-12-07), 2. Hexagonal Architecture & Package Layout, 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration, 4. Engine-Specific Pipelines, 5. Ephemeral OS Processes & Guaranteed Zero RAM/VRAM Release, 8. Ubuntu XDG Packaging & Hybrid Weight Management, 9. Verification & Testing Architecture, Context (+17 more)

### Community 74 - "test_main_window_layout_geometry_no_clipping_and_visual_regression"
Cohesion: 0.18
Nodes (9): _assert_siblings_non_overlapping(), _image_diff_percent(), test_dialogs_render_cleanly_without_overlap(), test_main_entrypoint_bootstraps_window_cleanly(), test_main_window_layout_geometry_no_clipping_and_visual_regression(), test_pause_all_visibility_tracks_active_jobs(), test_ui_event_loop_jitter_under_50ms_during_background_queued_updates(), background_emitter() (+1 more)

### Community 75 - "ElidedLabel"
Cohesion: 0.08
Nodes (6): 7. UI Design Contract: Dark Audio Workstation, 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager, CancelJobDialog, ElidedLabel, JobCardWidget, QueueListWidget

### Community 76 - "_TrustedHttpsRedirectHandler"
Cohesion: 0.16
Nodes (4): _extract_sha256_header(), _TrustedHttpsRedirectHandler, test_redirect_handler_blocks_untrusted_redirect_target(), test_redirect_handler_captures_x_linked_etag_and_ignores_cdn_etag()

### Community 77 - "EdgeSettingsPanel"
Cohesion: 0.19
Nodes (3): format_edge_voice_label(), language_for_edge_voice(), EdgeSettingsPanel

### Community 79 - "models.py"
Cohesion: 0.12
Nodes (4): ImportTxtUseCase, InstanceAlreadyRunningError, OomError, ReadAloudError

### Community 80 - "_FourthMockPlugin"
Cohesion: 0.12
Nodes (3): _FourthMockPipeline, _FourthMockPlugin, _MockEdgeCommunicate

### Community 82 - "AGENT.md"
Cohesion: 0.29
Nodes (5): Architecture Boundaries (Strict), Core Invariants, Python Runtime Split (Verified on PyPI 2026-12-07), Ubuntu Lifecycle Scripts & Hybrid Weights, Verification Commands

### Community 84 - "validate_trusted_url"
Cohesion: 0.27
Nodes (4): UntrustedSourceError, validate_trusted_url(), test_validate_trusted_url_accepts_official_hf_https(), test_validate_trusted_url_rejects_untrusted_or_insecure_urls()

### Community 87 - "Tasks"
Cohesion: 0.29
Nodes (6): 1. Project Scaffold, Dependencies & XDG Foundations, 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export, 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines, 6. Ubuntu XDG Lifecycle Scripts & Documentation, 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification, Tasks

### Community 89 - ".current_engine_panel"
Cohesion: 0.17
Nodes (4): test_dynamic_panel_switching_and_ocp_fourth_mock_engine_registration(), __init__(), test_local_model_pill_and_info_button_visibility_per_engine(), test_popup_dialogs_are_single_instance_and_raised_on_repeat_click()

### Community 90 - "piper/worker.py"
Cohesion: 0.31
Nodes (6): _compute_onnx_threads(), _emit(), _init_pool_worker(), main(), _synthesize_one(), test_piper_onnx_thread_calculation_is_bounded()

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 589 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **51 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `EngineRequirementsDialog`, `DeleteWeightsDialog`, `RuntimeMetrics`, `Job`, `.set_source_file`, `EngineSettingsPanel`, `test_main_window_layout_geometry_no_clipping_and_visual_regression`, `ElidedLabel`, `models.py`, `TrustedModelDownloader`, `._build_inspector_pane`, `.current_engine_panel`, `.show_crash_recovered_banner`, `XdgPaths`, `.show_oom`, `main_window.py`?**
  _High betweenness centrality (0.062) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `Job` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Job` has 15 INFERRED edges - model-reasoned connections that need verification._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `Job` connect `Job` to `AppPresenter`, `.set_source_file`, `JobStatus`, `models.py`, `ElidedLabel`, `test_main_window_layout_geometry_no_clipping_and_visual_regression`, `_FakeRepo`, `JobOrchestrator`, `models.py`, `Chunk`, `SqliteJobRepository`, `TtsPipeline`, `pytest`, `main_window.py`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `MainWindow` (e.g. with `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` and `DeleteWeightsDialog`) actually correct?**
  _`MainWindow` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._