# Graph Report - Read-Aloud-v-2  (2026-12-07)

## Corpus Check
- 108 files · ~48,212 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 5, .toml 1, .qss 1)

## Summary
- 1487 nodes · 3631 edges · 87 communities (46 shown, 41 thin omitted)
- Extraction: 84% EXTRACTED · 16% INFERRED · 0% AMBIGUOUS · INFERRED: 577 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `91ba6cfe`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- read-aloud-v-2
- ADDED Requirements
- Read-Aloud v2
- ADDED Requirements
- ADDED Requirements
- JobRepositoryPort
- EngineSettingsRegistry
- Requirement: Fixed Sentence-Preserving Text Chunking
- JobStatus
- ADDED Requirements
- RuntimeMetrics
- SqliteJobRepository
- Proposal
- EngineSnapshot
- JobOrchestrator
- jsonl_logger.py
- FatalError
- pathlib
- EdgePipeline
- _FakeRepo
- main_window.py
- ffmpeg_processor.py
- AppPresenter
- Job
- SubprocessWorkerHost
- MainWindow
- downloader.py
- PiperPlugin
- EngineRegistry
- FatalError
- ElidedLabel
- test_e2e_workflows.py
- HybridWeightsWidget
- TtsPipeline
- ChatterboxPipeline
- install.sh
- XdgPaths
- test_tts_adapter_contract.py
- _FourthMockPipeline
- EngineSettingsPanel
- ChatterboxPlugin
- ResourceMonitor
- pytest
- update.sh
- SingleInstanceLock
- SingleGpuSlotLock
- QueueListWidget
- _RecordingPlugin
- OomBanner
- ChatterboxSettingsPanel
- ExportConfig
- 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager
- test_architecture_boundaries.py
- uninstall.sh
- worker_host.py
- TextChunker
- test_main_window_layout_geometry_no_clipping_and_visual_regression
- AppContainer
- edge/pipeline.py
- EdgeSettingsPanel
- test_import_enqueue_snapshot_immutability_and_reorder
- EventBus
- redact_value
- Chunk
- test_engine_panels.py
- EdgePlugin
- get_app_icon
- .__init__
- test_ffmpeg_processor.py

## God Nodes (most connected - your core abstractions)
1. `Job` - 67 edges
2. `Chunk` - 59 edges
3. `ValidationError` - 45 edges
4. `MainWindow` - 43 edges
5. `JobStatus` - 42 edges
6. `AppPresenter` - 41 edges
7. `JobOrchestrator` - 37 edges
8. `RuntimeMetrics` - 35 edges
9. `EngineSnapshot` - 33 edges
10. `FatalError` - 33 edges

## Surprising Connections (you probably didn't know these)
- `Risks / Trade-offs` --references--> `RecoveryService`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/application/recovery_service.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `ChatterboxSettingsPanel`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/engine_panels/chatterbox_panel.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `EdgeSettingsPanel`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/engine_panels/edge_panel.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `PiperSettingsPanel`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/engine_panels/piper_panel.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `MainWindow`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/main_window.py

## Import Cycles
- None detected.

## Communities (87 total, 41 thin omitted)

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
Cohesion: 0.12
Nodes (7): Hexagonal Architecture Overview, EventBus, QueueService, RecoveryService, ReorderQueueUseCase, JobRepositoryPort, build_container()

### Community 6 - "EngineSettingsRegistry"
Cohesion: 0.14
Nodes (3): create_default_registry(), EngineSettingsRegistry, RegisteredEnginePanel

### Community 7 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): ADDED Requirements, Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 8 - "JobStatus"
Cohesion: 0.21
Nodes (5): 6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export, ChunkStatus, JobStatus, _row_to_chunk(), test_recovery_service_reconciles_mid_job_crash_and_tmp_files()

### Community 9 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Scenario: Launching a second application instance (+5 more)

### Community 11 - "SqliteJobRepository"
Cohesion: 0.06
Nodes (21): 1. Project Scaffold, Dependencies & XDG Foundations, 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export, 6. Ubuntu XDG Lifecycle Scripts & Documentation, 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification, Tasks, ExportFormat, StorageError, SqliteJobRepository (+13 more)

### Community 12 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 13 - "EngineSnapshot"
Cohesion: 0.19
Nodes (9): EngineSnapshot, _ffprobe_info(), _make_stack(), test_e2e_chatterbox_cuda_oom_clean_kill_and_one_click_cpu_fallback(), test_e2e_edge_429_recovery_and_403_fail_fast_with_upgrade_hint(), test_e2e_pause_resume_reorder_and_confirmed_cancel_deletes_workspace(), test_e2e_sigkill_crash_recovery_reuses_completed_chunks_only(), test_e2e_utf8_and_cp1251_export_mp3_wav_and_collision_suffix() (+1 more)

### Community 14 - "JobOrchestrator"
Cohesion: 0.15
Nodes (3): _engine_binding_key(), JobOrchestrator, _handler()

### Community 15 - "jsonl_logger.py"
Cohesion: 0.17
Nodes (4): configure_jsonl_logger(), RedactingJsonlFormatter, test_jsonl_logger_redacts_book_text_secrets_and_home_paths(), test_jsonl_logger_rotates_on_max_bytes()

### Community 16 - "FatalError"
Cohesion: 0.14
Nodes (7): FatalError, _append_silence_wav_atomic(), _compute_pcm_rms(), FfmpegAudioProcessor, _fsync_file(), _resolve_collision_safe_path(), _sanitize_stem()

### Community 26 - "EdgePipeline"
Cohesion: 0.13
Nodes (4): EdgePipeline, _run_all(), _task(), create_pipeline()

### Community 28 - "_FakeRepo"
Cohesion: 0.13
Nodes (9): _FakeAudioProcessor, _FakeEventBus, _FakeMonitor, _FakeRepo, _make_job(), test_manual_unload_and_oom_pause_event(), test_pause_resume_reuses_completed_chunks_and_cancel_cleans_workspace(), _on_chunk() (+1 more)

### Community 32 - "ffmpeg_processor.py"
Cohesion: 0.12
Nodes (22): _emit(), _ensure_perth_watermarker(), _is_cuda_oom(), main(), _save_wav_atomic(), _create_fake_github_release_tarball(), _create_fake_python_tarball(), _make_mock_python() (+14 more)

### Community 35 - "Job"
Cohesion: 0.10
Nodes (7): ControlJobUseCase, ValidationError, Job, _row_to_job(), _decode_utf8_or_cp1251(), _reject_binary_bytes(), test_control_job_pause_resume_retry_cancel_and_global_pause()

### Community 42 - "SubprocessWorkerHost"
Cohesion: 0.14
Nodes (3): SubprocessWorkerHost, test_worker_host_graceful_shutdown_and_resource_monitor(), test_worker_host_sigkill_kills_stubborn_process_group_within_3s()

### Community 43 - "MainWindow"
Cohesion: 0.09
Nodes (3): MainWindow, test_dynamic_panel_switching_and_ocp_fourth_mock_engine_registration(), __init__()

### Community 44 - "downloader.py"
Cohesion: 0.06
Nodes (20): build_chatterbox_manifest(), build_piper_manifest(), _DownloadCancelled, DownloadFileSpec, _extract_sha256_header(), _safe_target_path(), _TrustedHttpsRedirectHandler, TrustedModelDownloader (+12 more)

### Community 46 - "EngineRegistry"
Cohesion: 0.10
Nodes (10): Architecture Boundaries (Strict), Core Invariants, Python Runtime Split (Verified on PyPI 2026-12-07), Ubuntu Lifecycle Scripts & Hybrid Weights, Verification Commands, _resolve_device_label(), TtsEnginePlugin, EngineRegistry (+2 more)

### Community 50 - "HybridWeightsWidget"
Cohesion: 0.10
Nodes (3): PiperSettingsPanel, _default_validator(), HybridWeightsWidget

### Community 51 - "TtsPipeline"
Cohesion: 0.11
Nodes (3): AudioProcessorPort, ModelDownloaderPort, TtsPipeline

### Community 52 - "ChatterboxPipeline"
Cohesion: 0.18
Nodes (4): 4. Engine-Specific Pipelines, OomError, ChatterboxPipeline, _raise_oom()

### Community 53 - "install.sh"
Cohesion: 0.23
Nodes (23): check_dependencies(), check_python_minor(), ensure_python_runtime(), err(), find_python312(), find_python314(), find_python315(), install_launcher_and_desktop() (+15 more)

### Community 54 - "XdgPaths"
Cohesion: 0.23
Nodes (3): _env_path(), XdgPaths, test_xdg_paths_default_and_custom_env()

### Community 55 - "test_tts_adapter_contract.py"
Cohesion: 0.07
Nodes (15): _compute_onnx_threads(), _emit(), _init_pool_worker(), main(), _synthesize_one(), _FourthMockPipeline, _FourthMockPlugin, _MockEdgeCommunicate (+7 more)

### Community 59 - "ResourceMonitor"
Cohesion: 0.29
Nodes (4): 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines, _collect_alive_tree_pids(), _query_vram_pynvml(), ResourceMonitor

### Community 60 - "pytest"
Cohesion: 0.10
Nodes (16): validate_and_read_txt(), ValidatedText, load_dark_workstation_qss(), _sample_job(), test_dark_workstation_qss_tokens_fonts_spinbox_and_focus_ring(), test_hybrid_weights_widget_download_and_local_dir_validation(), test_metrics_dialog_escaped_ampersand_and_live_unload(), test_model_status_pill_reflects_active_and_inactive_metrics() (+8 more)

### Community 61 - "update.sh"
Cohesion: 0.31
Nodes (16): acquire_lock(), atomic_swap_current(), err(), find_python315(), log(), main(), normalize_tag(), prune_old_releases() (+8 more)

### Community 62 - "SingleInstanceLock"
Cohesion: 0.23
Nodes (4): SingleInstanceLock, main(), test_e2e_main_bootstrap_container_and_duplicate_instance_exit(), test_single_instance_lock_rejects_duplicate_and_releases()

### Community 68 - "ExportConfig"
Cohesion: 0.15
Nodes (6): _assert_no_surviving_children(), _make_orchestrator(), test_gpu_vram_zero_mib_after_worker_shutdown(), test_sequential_chatterbox_gpu_to_piper_cpu_to_edge_switching_and_rss_delta(), test_zero_surviving_children_across_completion_pause_cancel_and_manual_unload(), _write_worker_with_memory_alloc()

### Community 69 - "5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager"
Cohesion: 0.13
Nodes (4): 7. UI Design Contract: Dark Audio Workstation, 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager, CancelJobDialog, LocalModelMetricsDialog

### Community 70 - "test_architecture_boundaries.py"
Cohesion: 0.16
Nodes (7): 2. Domain Layer, Validation & Fixed TextChunker, AppConfig, MonitorPort, _iter_imported_modules(), test_domain_and_application_have_zero_ui_or_tts_sdk_imports(), test_domain_configs_lock_chunk_bounds_without_override(), test_job_status_contains_all_required_states()

### Community 71 - "uninstall.sh"
Cohesion: 0.50
Nodes (7): check_not_running(), confirm_purge(), err(), log(), main(), uninstall.sh script, usage()

### Community 73 - "TextChunker"
Cohesion: 0.05
Nodes (25): 1. Python Runtime Split (Verified 2026-12-07), 2. Hexagonal Architecture & Package Layout, 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration, 5. Ephemeral OS Processes & Guaranteed Zero RAM/VRAM Release, 8. Ubuntu XDG Packaging & Hybrid Weight Management, 9. Verification & Testing Architecture, Context, Decisions (+17 more)

### Community 74 - "test_main_window_layout_geometry_no_clipping_and_visual_regression"
Cohesion: 0.13
Nodes (8): _assert_siblings_non_overlapping(), _image_diff_percent(), _populate_demo_state(), test_dialogs_render_cleanly_without_overlap(), test_main_entrypoint_bootstraps_window_cleanly(), test_main_window_layout_geometry_no_clipping_and_visual_regression(), test_ui_event_loop_jitter_under_50ms_during_background_queued_updates(), background_emitter()

### Community 76 - "edge/pipeline.py"
Cohesion: 0.18
Nodes (4): TransientError, classify_edge_error(), _extract_http_status(), _extract_retry_after()

### Community 78 - "test_import_enqueue_snapshot_immutability_and_reorder"
Cohesion: 0.33
Nodes (3): ImportedText, ImportTxtUseCase, test_import_enqueue_snapshot_immutability_and_reorder()

### Community 79 - "EventBus"
Cohesion: 0.12
Nodes (4): RecoveryReport, InstanceAlreadyRunningError, ReadAloudError, _query_vram_nvidia_smi()

### Community 81 - "Chunk"
Cohesion: 0.18
Nodes (4): _chunk_file_is_valid(), WorkspacePort, EnqueueJobUseCase, Chunk

### Community 82 - "test_engine_panels.py"
Cohesion: 0.48
Nodes (4): _assert_no_chunk_override(), test_chatterbox_panel_23_languages_no_uk_and_no_chunk_override(), test_edge_panel_concurrency_1_to_5_default_3_and_no_chunk_override(), test_piper_panel_bounds_validation_and_no_chunk_override()

### Community 87 - "test_ffmpeg_processor.py"
Cohesion: 0.54
Nodes (5): _ffprobe_json(), test_export_audiobook_mp3_and_wav_with_collision_safe_suffixes(), test_post_process_chunk_normalizes_and_appends_sentence_or_paragraph_silence(), test_validate_chunk_audio_accepts_valid_and_rejects_anomalies(), _write_tone_wav()

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 546 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **41 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Chunk` connect `Chunk` to `_RecordingPlugin`, `JobRepositoryPort`, `test_architecture_boundaries.py`, `JobStatus`, `TextChunker`, `SqliteJobRepository`, `edge/pipeline.py`, `test_import_enqueue_snapshot_immutability_and_reorder`, `EventBus`, `FatalError`, `TtsPipeline`, `ChatterboxPipeline`, `test_tts_adapter_contract.py`, `_FourthMockPipeline`, `pathlib`, `EdgePipeline`, `_FakeRepo`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `Job` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Job` has 14 INFERRED edges - model-reasoned connections that need verification._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `QueueListWidget`, `OomBanner`, `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager`, `RuntimeMetrics`, `test_main_window_layout_geometry_no_clipping_and_visual_regression`, `downloader.py`, `EventBus`, `EngineSettingsPanel`, `SingleInstanceLock`, `main_window.py`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `Chunk` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Chunk` has 24 INFERRED edges - model-reasoned connections that need verification._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._