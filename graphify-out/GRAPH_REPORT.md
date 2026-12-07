# Graph Report - Read-Aloud-v-2  (2026-12-07)

## Corpus Check
- 108 files · ~48,127 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 5, .toml 1, .qss 1)

## Summary
- 1485 nodes · 3628 edges · 77 communities (41 shown, 36 thin omitted)
- Extraction: 84% EXTRACTED · 16% INFERRED · 0% AMBIGUOUS · INFERRED: 581 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `38df71dd`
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
- TtsEnginePlugin
- ADDED Requirements
- RuntimeMetrics
- Chunk
- Proposal
- EngineSnapshot
- JobOrchestrator
- main.py
- pytest
- 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager
- edge/pipeline.py
- _FakeRepo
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
- build_container
- test_tts_adapter_contract.py
- _FourthMockPipeline
- EngineSettingsPanel
- ChatterboxPlugin
- subprocess
- ModelDownloaderPort
- update.sh
- test_widgets_and_theme.py
- SingleGpuSlotLock
- _RecordingPlugin
- OomBanner
- ChatterboxSettingsPanel
- ExportConfig
- 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager
- test_architecture_boundaries.py
- uninstall.sh
- TextChunker
- test_main_window_layout_geometry_no_clipping_and_visual_regression
- Decisions
- ImportTxtUseCase
- models.py
- test_engine_panels.py

## God Nodes (most connected - your core abstractions)
1. `Job` - 67 edges
2. `Chunk` - 59 edges
3. `ValidationError` - 45 edges
4. `MainWindow` - 43 edges
5. `AppPresenter` - 42 edges
6. `JobStatus` - 42 edges
7. `JobOrchestrator` - 37 edges
8. `RuntimeMetrics` - 35 edges
9. `SqliteJobRepository` - 33 edges
10. `FatalError` - 33 edges

## Surprising Connections (you probably didn't know these)
- `Risks / Trade-offs` --references--> `RecoveryService`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/application/recovery_service.py
- `9. Verification & Testing Architecture` --references--> `TextChunker`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/domain/chunker.py
- `2. Domain Layer, Validation & Fixed TextChunker` --references--> `RuntimeMetrics`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/domain/models.py
- `Hexagonal Architecture Overview` --references--> `RuntimeMetrics`  [INFERRED]
  README.md → src/read_aloud/domain/models.py
- `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager` --references--> `ModelStatusPill`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/ui/widgets/model_status_pill.py

## Import Cycles
- None detected.

## Communities (77 total, 36 thin omitted)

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
Cohesion: 0.09
Nodes (9): 6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export, Hexagonal Architecture Overview, EventBus, _chunk_file_is_valid(), RecoveryService, WorkspacePort, EnqueueJobUseCase, Chunk (+1 more)

### Community 6 - "EngineSettingsRegistry"
Cohesion: 0.14
Nodes (3): create_default_registry(), EngineSettingsRegistry, RegisteredEnginePanel

### Community 7 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): ADDED Requirements, Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 8 - "TtsEnginePlugin"
Cohesion: 0.23
Nodes (3): _engine_binding_key(), _resolve_device_label(), TtsEnginePlugin

### Community 9 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Scenario: Launching a second application instance (+5 more)

### Community 11 - "Chunk"
Cohesion: 0.06
Nodes (22): 1. Project Scaffold, Dependencies & XDG Foundations, 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export, 6. Ubuntu XDG Lifecycle Scripts & Documentation, 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification, Tasks, StorageError, _row_to_job(), SqliteJobRepository (+14 more)

### Community 12 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 13 - "EngineSnapshot"
Cohesion: 0.24
Nodes (9): _ffprobe_info(), _make_stack(), test_e2e_chatterbox_cuda_oom_clean_kill_and_one_click_cpu_fallback(), test_e2e_edge_429_recovery_and_403_fail_fast_with_upgrade_hint(), create_pipeline(), test_e2e_pause_resume_reorder_and_confirmed_cancel_deletes_workspace(), test_e2e_sigkill_crash_recovery_reuses_completed_chunks_only(), test_e2e_utf8_and_cp1251_export_mp3_wav_and_collision_suffix() (+1 more)

### Community 16 - "pytest"
Cohesion: 0.07
Nodes (23): TransientError, _append_silence_wav_atomic(), _compute_pcm_rms(), FfmpegAudioProcessor, _fsync_file(), _resolve_collision_safe_path(), _sanitize_stem(), _decode_utf8_or_cp1251() (+15 more)

### Community 25 - "5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager"
Cohesion: 0.17
Nodes (4): 7. UI Design Contract: Dark Audio Workstation, 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager, CancelJobDialog, LocalModelMetricsDialog

### Community 26 - "edge/pipeline.py"
Cohesion: 0.07
Nodes (7): classify_edge_error(), EdgePipeline, _run_all(), _task(), _extract_http_status(), _extract_retry_after(), EdgePlugin

### Community 28 - "_FakeRepo"
Cohesion: 0.12
Nodes (9): _FakeAudioProcessor, _FakeEventBus, _FakeMonitor, _FakeRepo, _make_job(), test_manual_unload_and_oom_pause_event(), test_pause_resume_reuses_completed_chunks_and_cancel_cleans_workspace(), _on_chunk() (+1 more)

### Community 32 - "ffmpeg_processor.py"
Cohesion: 0.12
Nodes (22): _emit(), _ensure_perth_watermarker(), _is_cuda_oom(), main(), _save_wav_atomic(), _create_fake_github_release_tarball(), _create_fake_python_tarball(), _make_mock_python() (+14 more)

### Community 35 - "Job"
Cohesion: 0.11
Nodes (7): QueueService, ControlJobUseCase, ReorderQueueUseCase, ValidationError, Job, test_control_job_pause_resume_retry_cancel_and_global_pause(), test_import_enqueue_snapshot_immutability_and_reorder()

### Community 42 - "SubprocessWorkerHost"
Cohesion: 0.15
Nodes (5): _any_pid_alive(), _is_pid_alive(), SubprocessWorkerHost, test_worker_host_graceful_shutdown_and_resource_monitor(), test_worker_host_sigkill_kills_stubborn_process_group_within_3s()

### Community 43 - "MainWindow"
Cohesion: 0.08
Nodes (4): get_app_icon(), MainWindow, test_dynamic_panel_switching_and_ocp_fourth_mock_engine_registration(), __init__()

### Community 44 - "downloader.py"
Cohesion: 0.06
Nodes (20): build_chatterbox_manifest(), build_piper_manifest(), _DownloadCancelled, DownloadFileSpec, _extract_sha256_header(), _safe_target_path(), _TrustedHttpsRedirectHandler, TrustedModelDownloader (+12 more)

### Community 46 - "EngineRegistry"
Cohesion: 0.18
Nodes (3): EngineRegistry, create_engine_registry(), test_engine_registry_register_and_entry_points_discovery()

### Community 51 - "TtsPipeline"
Cohesion: 0.09
Nodes (7): 2. Domain Layer, Validation & Fixed TextChunker, EngineRegistryPort, EventBusPort, AppConfig, AudioProcessorPort, MonitorPort, TtsPipeline

### Community 52 - "ChatterboxPipeline"
Cohesion: 0.18
Nodes (4): 4. Engine-Specific Pipelines, OomError, ChatterboxPipeline, _raise_oom()

### Community 53 - "install.sh"
Cohesion: 0.23
Nodes (23): check_dependencies(), check_python_minor(), ensure_python_runtime(), err(), find_python312(), find_python314(), find_python315(), install_launcher_and_desktop() (+15 more)

### Community 54 - "build_container"
Cohesion: 0.06
Nodes (15): configure_jsonl_logger(), redact_string(), redact_value(), RedactingJsonlFormatter, _env_path(), SingleInstanceLock, XdgPaths, AppContainer (+7 more)

### Community 55 - "test_tts_adapter_contract.py"
Cohesion: 0.07
Nodes (15): _compute_onnx_threads(), _emit(), _init_pool_worker(), main(), _synthesize_one(), _FourthMockPipeline, _FourthMockPlugin, _MockEdgeCommunicate (+7 more)

### Community 57 - "EngineSettingsPanel"
Cohesion: 0.10
Nodes (3): EngineSettingsPanel, EdgeSettingsPanel, _validate_piper_weights()

### Community 59 - "subprocess"
Cohesion: 0.13
Nodes (5): 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines, _collect_alive_tree_pids(), _query_vram_nvidia_smi(), _query_vram_pynvml(), ResourceMonitor

### Community 61 - "update.sh"
Cohesion: 0.31
Nodes (16): acquire_lock(), atomic_swap_current(), err(), find_python315(), log(), main(), normalize_tag(), prune_old_releases() (+8 more)

### Community 62 - "test_widgets_and_theme.py"
Cohesion: 0.17
Nodes (5): load_dark_workstation_qss(), test_dark_workstation_qss_tokens_fonts_spinbox_and_focus_ring(), test_hybrid_weights_widget_download_and_local_dir_validation(), test_metrics_dialog_escaped_ampersand_and_live_unload(), test_model_status_pill_reflects_active_and_inactive_metrics()

### Community 67 - "ChatterboxSettingsPanel"
Cohesion: 0.11
Nodes (3): ChatterboxSettingsPanel, _validate_chatterbox_weights(), PiperSettingsPanel

### Community 68 - "ExportConfig"
Cohesion: 0.16
Nodes (6): _assert_no_surviving_children(), _make_orchestrator(), test_gpu_vram_zero_mib_after_worker_shutdown(), test_sequential_chatterbox_gpu_to_piper_cpu_to_edge_switching_and_rss_delta(), test_zero_surviving_children_across_completion_pause_cancel_and_manual_unload(), _write_worker_with_memory_alloc()

### Community 70 - "test_architecture_boundaries.py"
Cohesion: 0.32
Nodes (4): _iter_imported_modules(), test_domain_and_application_have_zero_ui_or_tts_sdk_imports(), test_domain_configs_lock_chunk_bounds_without_override(), test_job_status_contains_all_required_states()

### Community 71 - "uninstall.sh"
Cohesion: 0.50
Nodes (7): check_not_running(), confirm_purge(), err(), log(), main(), uninstall.sh script, usage()

### Community 73 - "TextChunker"
Cohesion: 0.06
Nodes (19): Architecture Boundaries (Strict), Core Invariants, Python Runtime Split (Verified on PyPI 2026-12-07), Ubuntu Lifecycle Scripts & Hybrid Weights, Verification Commands, ValidatedTextLike, _extract_preceding_token(), _find_clause_split() (+11 more)

### Community 74 - "test_main_window_layout_geometry_no_clipping_and_visual_regression"
Cohesion: 0.16
Nodes (8): _assert_siblings_non_overlapping(), _image_diff_percent(), _populate_demo_state(), test_dialogs_render_cleanly_without_overlap(), test_main_entrypoint_bootstraps_window_cleanly(), test_main_window_layout_geometry_no_clipping_and_visual_regression(), test_ui_event_loop_jitter_under_50ms_during_background_queued_updates(), background_emitter()

### Community 75 - "Decisions"
Cohesion: 0.17
Nodes (11): 1. Python Runtime Split (Verified 2026-12-07), 2. Hexagonal Architecture & Package Layout, 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration, 5. Ephemeral OS Processes & Guaranteed Zero RAM/VRAM Release, 8. Ubuntu XDG Packaging & Hybrid Weight Management, 9. Verification & Testing Architecture, Context, Decisions (+3 more)

### Community 79 - "models.py"
Cohesion: 0.09
Nodes (9): RecoveryReport, ExportConfig, ExportFormat, ChunkStatus, EngineSnapshot, JobStatus, _row_to_chunk(), _sample_job() (+1 more)

### Community 82 - "test_engine_panels.py"
Cohesion: 0.48
Nodes (4): _assert_no_chunk_override(), test_chatterbox_panel_23_languages_no_uk_and_no_chunk_override(), test_edge_panel_concurrency_1_to_5_default_3_and_no_chunk_override(), test_piper_panel_bounds_validation_and_no_chunk_override()

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 546 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **36 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Chunk` connect `JobRepositoryPort` to `_RecordingPlugin`, `TextChunker`, `Chunk`, `ImportTxtUseCase`, `main.py`, `models.py`, `FatalError`, `TtsPipeline`, `ChatterboxPipeline`, `test_tts_adapter_contract.py`, `_FourthMockPipeline`, `edge/pipeline.py`, `_FakeRepo`?**
  _High betweenness centrality (0.097) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `Job` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Job` has 14 INFERRED edges - model-reasoned connections that need verification._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `OomBanner`, `AppPresenter`, `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager`, `RuntimeMetrics`, `test_main_window_layout_geometry_no_clipping_and_visual_regression`, `downloader.py`, `main.py`, `build_container`, `5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager`, `main_window.py`?**
  _High betweenness centrality (0.073) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `Chunk` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Chunk` has 24 INFERRED edges - model-reasoned connections that need verification._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._