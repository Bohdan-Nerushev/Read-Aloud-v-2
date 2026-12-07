# Graph Report - Read-Aloud-v-2  (2026-12-07)

## Corpus Check
- 108 files · ~47,951 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 5, .toml 1, .qss 1)

## Summary
- 1479 nodes · 3635 edges · 81 communities (41 shown, 40 thin omitted)
- Extraction: 84% EXTRACTED · 16% INFERRED · 0% AMBIGUOUS · INFERRED: 590 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ce008440`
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
- 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager
- ADDED Requirements
- RuntimeMetrics
- Chunk
- Proposal
- OomError
- JobOrchestrator
- pytest
- ffmpeg_processor.py
- edge/pipeline.py
- _FakeRepo
- ffmpeg_processor.py
- AppPresenter
- ValidationError
- SubprocessWorkerHost
- MainWindow
- downloader.py
- PiperPlugin
- EngineRegistry
- FatalError
- TtsEnginePlugin
- test_e2e_workflows.py
- HybridWeightsWidget
- TtsPipeline
- ChatterboxPipeline
- install.sh
- XdgPaths
- _FourthMockPlugin
- _FourthMockPipeline
- EngineSettingsPanel
- ChatterboxPlugin
- _make_orchestrator
- build_container
- update.sh
- test_widgets_and_theme.py
- test_tts_adapter_contract
- SingleInstanceLock
- Job
- OomBanner
- SingleGpuSlotLock
- ExportConfig
- 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager
- test_architecture_boundaries.py
- uninstall.sh
- redact_value
- TextChunker
- test_main_window_layout_geometry_no_clipping_and_visual_regression
- _FourthMockPipeline
- AppContainer
- TtsPipeline
- ElidedLabel
- EngineSnapshot
- main.py

## God Nodes (most connected - your core abstractions)
1. `Job` - 67 edges
2. `Chunk` - 59 edges
3. `ValidationError` - 45 edges
4. `MainWindow` - 45 edges
5. `JobStatus` - 43 edges
6. `AppPresenter` - 42 edges
7. `JobOrchestrator` - 37 edges
8. `RuntimeMetrics` - 36 edges
9. `SqliteJobRepository` - 33 edges
10. `FatalError` - 33 edges

## Surprising Connections (you probably didn't know these)
- `Risks / Trade-offs` --references--> `RecoveryService`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/application/recovery_service.py
- `4. Engine-Specific Pipelines` --references--> `OomError`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/domain/errors.py
- `9. Verification & Testing Architecture` --references--> `TextChunker`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/design.md → src/read_aloud/domain/chunker.py
- `2. Domain Layer, Validation & Fixed TextChunker` --references--> `StorageError`  [INFERRED]
  openspec/changes/read-aloud-v2-core-app/tasks.md → src/read_aloud/domain/errors.py
- `Hexagonal Architecture Overview` --references--> `SqliteJobRepository`  [INFERRED]
  README.md → src/read_aloud/infrastructure/persistence/sqlite_repo.py

## Import Cycles
- None detected.

## Communities (81 total, 40 thin omitted)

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
Nodes (6): Hexagonal Architecture Overview, EventBus, _chunk_file_is_valid(), RecoveryService, WorkspacePort, JobRepositoryPort

### Community 6 - "EngineSettingsRegistry"
Cohesion: 0.05
Nodes (22): Architecture Boundaries (Strict), Core Invariants, Python Runtime Split (Verified on PyPI 2026-12-07), Ubuntu Lifecycle Scripts & Hybrid Weights, Verification Commands, 1. Python Runtime Split (Verified 2026-12-07), 2. Hexagonal Architecture & Package Layout, 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration (+14 more)

### Community 7 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): ADDED Requirements, Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 8 - "5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager"
Cohesion: 0.12
Nodes (4): 7. UI Design Contract: Dark Audio Workstation, 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager, CancelJobDialog, LocalModelMetricsDialog

### Community 9 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Scenario: Launching a second application instance (+5 more)

### Community 10 - "RuntimeMetrics"
Cohesion: 0.16
Nodes (4): RuntimeMetrics, ModelStatusPill, test_ui_event_loop_jitter_under_50ms_during_background_queued_updates(), background_emitter()

### Community 11 - "Chunk"
Cohesion: 0.06
Nodes (23): 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export, ImportedText, ExportFormat, StorageError, Chunk, ChunkStatus, _row_to_chunk(), _row_to_job() (+15 more)

### Community 12 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 13 - "OomError"
Cohesion: 0.20
Nodes (7): 1. Project Scaffold, Dependencies & XDG Foundations, 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines, 6. Ubuntu XDG Lifecycle Scripts & Documentation, 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification, Tasks, OomError, ReadAloudError

### Community 16 - "pytest"
Cohesion: 0.13
Nodes (15): _decode_utf8_or_cp1251(), _reject_binary_bytes(), validate_and_read_txt(), ValidatedText, _assert_no_chunk_override(), test_chatterbox_panel_23_languages_no_uk_and_no_chunk_override(), test_edge_panel_concurrency_1_to_5_default_3_and_no_chunk_override(), test_piper_panel_bounds_validation_and_no_chunk_override() (+7 more)

### Community 25 - "ffmpeg_processor.py"
Cohesion: 0.10
Nodes (14): TransientError, _append_silence_wav_atomic(), _compute_pcm_rms(), FfmpegAudioProcessor, _fsync_file(), _resolve_collision_safe_path(), _sanitize_stem(), _generate_sine_wav_bytes() (+6 more)

### Community 26 - "edge/pipeline.py"
Cohesion: 0.07
Nodes (8): classify_edge_error(), EdgePipeline, _run_all(), _task(), _extract_http_status(), _extract_retry_after(), EdgePlugin, create_pipeline()

### Community 28 - "_FakeRepo"
Cohesion: 0.07
Nodes (12): _FakeAudioProcessor, _FakeEventBus, _FakeMonitor, _FakeRepo, _make_job(), _RecordingPipeline, _RecordingPlugin, test_manual_unload_and_oom_pause_event() (+4 more)

### Community 32 - "ffmpeg_processor.py"
Cohesion: 0.09
Nodes (28): _emit(), _ensure_perth_watermarker(), _is_cuda_oom(), main(), _save_wav_atomic(), _compute_onnx_threads(), _emit(), _init_pool_worker() (+20 more)

### Community 35 - "ValidationError"
Cohesion: 0.14
Nodes (5): QueueService, ControlJobUseCase, ValidationError, JobStatus, test_control_job_pause_resume_retry_cancel_and_global_pause()

### Community 42 - "SubprocessWorkerHost"
Cohesion: 0.15
Nodes (5): _any_pid_alive(), _is_pid_alive(), SubprocessWorkerHost, test_worker_host_graceful_shutdown_and_resource_monitor(), test_worker_host_sigkill_kills_stubborn_process_group_within_3s()

### Community 43 - "MainWindow"
Cohesion: 0.09
Nodes (3): MainWindow, test_dynamic_panel_switching_and_ocp_fourth_mock_engine_registration(), __init__()

### Community 44 - "downloader.py"
Cohesion: 0.06
Nodes (20): build_chatterbox_manifest(), build_piper_manifest(), _DownloadCancelled, DownloadFileSpec, _extract_sha256_header(), _safe_target_path(), _TrustedHttpsRedirectHandler, TrustedModelDownloader (+12 more)

### Community 46 - "EngineRegistry"
Cohesion: 0.17
Nodes (3): EngineRegistry, create_engine_registry(), test_engine_registry_register_and_entry_points_discovery()

### Community 49 - "test_e2e_workflows.py"
Cohesion: 0.10
Nodes (9): ExportConfig, _ffprobe_info(), _make_stack(), test_e2e_chatterbox_cuda_oom_clean_kill_and_one_click_cpu_fallback(), test_e2e_edge_429_recovery_and_403_fail_fast_with_upgrade_hint(), test_e2e_pause_resume_reorder_and_confirmed_cancel_deletes_workspace(), test_e2e_sigkill_crash_recovery_reuses_completed_chunks_only(), test_e2e_utf8_and_cp1251_export_mp3_wav_and_collision_suffix() (+1 more)

### Community 50 - "HybridWeightsWidget"
Cohesion: 0.06
Nodes (6): ChatterboxSettingsPanel, _validate_chatterbox_weights(), PiperSettingsPanel, _validate_piper_weights(), _default_validator(), HybridWeightsWidget

### Community 53 - "install.sh"
Cohesion: 0.23
Nodes (23): check_dependencies(), check_python_minor(), ensure_python_runtime(), err(), find_python312(), find_python314(), find_python315(), install_launcher_and_desktop() (+15 more)

### Community 59 - "_make_orchestrator"
Cohesion: 0.18
Nodes (4): ImportTxtUseCase, _query_vram_pynvml(), ResourceMonitor, _make_orchestrator()

### Community 60 - "build_container"
Cohesion: 0.27
Nodes (5): _env_path(), build_container(), main(), get_app_icon(), test_e2e_main_bootstrap_container_and_duplicate_instance_exit()

### Community 61 - "update.sh"
Cohesion: 0.33
Nodes (15): acquire_lock(), atomic_swap_current(), err(), find_python315(), log(), main(), normalize_tag(), prune_old_releases() (+7 more)

### Community 62 - "test_widgets_and_theme.py"
Cohesion: 0.17
Nodes (5): load_dark_workstation_qss(), test_dark_workstation_qss_tokens_fonts_spinbox_and_focus_ring(), test_hybrid_weights_widget_download_and_local_dir_validation(), test_metrics_dialog_escaped_ampersand_and_live_unload(), test_model_status_pill_reflects_active_and_inactive_metrics()

### Community 63 - "test_tts_adapter_contract"
Cohesion: 0.17
Nodes (5): test_edge_403_fatal_fails_fast_with_upgrade_hint(), test_edge_429_backoff_and_semaphore_concurrency(), test_edge_429_exhausted_raises_transient_error(), test_tts_adapter_contract(), _write_mock_subprocess_worker()

### Community 64 - "SingleInstanceLock"
Cohesion: 0.15
Nodes (6): InstanceAlreadyRunningError, SingleInstanceLock, test_jsonl_logger_redacts_book_text_secrets_and_home_paths(), test_jsonl_logger_rotates_on_max_bytes(), test_single_instance_lock_rejects_duplicate_and_releases(), test_xdg_paths_default_and_custom_env()

### Community 65 - "Job"
Cohesion: 0.14
Nodes (4): EnqueueJobUseCase, ReorderQueueUseCase, Job, test_import_enqueue_snapshot_immutability_and_reorder()

### Community 67 - "SingleGpuSlotLock"
Cohesion: 0.42
Nodes (3): SingleGpuSlotLock, test_chatterbox_languages_and_cuda_oom_clean_kill(), test_single_gpu_slot_lock_enforces_exclusivity()

### Community 68 - "ExportConfig"
Cohesion: 0.11
Nodes (7): _collect_alive_tree_pids(), _query_vram_nvidia_smi(), _assert_no_surviving_children(), test_gpu_vram_zero_mib_after_worker_shutdown(), test_sequential_chatterbox_gpu_to_piper_cpu_to_edge_switching_and_rss_delta(), test_zero_surviving_children_across_completion_pause_cancel_and_manual_unload(), _write_worker_with_memory_alloc()

### Community 70 - "test_architecture_boundaries.py"
Cohesion: 0.24
Nodes (5): AppConfig, _iter_imported_modules(), test_domain_and_application_have_zero_ui_or_tts_sdk_imports(), test_domain_configs_lock_chunk_bounds_without_override(), test_job_status_contains_all_required_states()

### Community 71 - "uninstall.sh"
Cohesion: 0.50
Nodes (7): check_not_running(), confirm_purge(), err(), log(), main(), uninstall.sh script, usage()

### Community 73 - "TextChunker"
Cohesion: 0.08
Nodes (14): ValidatedTextLike, _extract_preceding_token(), _find_clause_split(), _find_word_split(), _next_non_space_index(), _should_keep_together(), _split_oversized_sentence(), _split_sentences() (+6 more)

### Community 74 - "test_main_window_layout_geometry_no_clipping_and_visual_regression"
Cohesion: 0.38
Nodes (4): _assert_siblings_non_overlapping(), _image_diff_percent(), test_dialogs_render_cleanly_without_overlap(), test_main_window_layout_geometry_no_clipping_and_visual_regression()

### Community 86 - "EngineSnapshot"
Cohesion: 0.12
Nodes (9): 2. Domain Layer, Validation & Fixed TextChunker, _engine_binding_key(), EngineRegistryPort, EventBusPort, EngineSnapshot, MonitorPort, _populate_demo_state(), _sample_job() (+1 more)

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 542 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **40 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Chunk` connect `Chunk` to `Job`, `edge/pipeline.py`, `SingleGpuSlotLock`, `JobRepositoryPort`, `TextChunker`, `_FourthMockPipeline`, `pathlib`, `TtsPipeline`, `FatalError`, `ChatterboxPipeline`, `EngineSnapshot`, `_FourthMockPipeline`, `ChatterboxPlugin`, `_FakeRepo`, `test_tts_adapter_contract`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `Job` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Job` has 14 INFERRED edges - model-reasoned connections that need verification._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `Hexagonal Architecture Overview` connect `JobRepositoryPort` to `Job`, `AppPresenter`, `ValidationError`, `SingleGpuSlotLock`, `Read-Aloud v2`, `EngineSettingsRegistry`, `TextChunker`, `RuntimeMetrics`, `Chunk`, `SubprocessWorkerHost`, `JobOrchestrator`, `TtsPipeline`, `TtsEnginePlugin`, `EngineRegistry`, `TtsPipeline`, `EngineSnapshot`, `ffmpeg_processor.py`, `_make_orchestrator`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `Chunk` (e.g. with `2. Domain Layer, Validation & Fixed TextChunker` and `Hexagonal Architecture Overview`) actually correct?**
  _`Chunk` has 24 INFERRED edges - model-reasoned connections that need verification._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._