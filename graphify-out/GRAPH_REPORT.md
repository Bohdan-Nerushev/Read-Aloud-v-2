# Graph Report - Read-Aloud-v-2  (2026-12-07)

## Corpus Check
- 13 files · ~10,309 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 5, .toml 1)

## Summary
- 168 nodes · 158 edges · 13 communities (12 shown, 1 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.55)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1cb3f5f8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- read-aloud-v-2
- ADDED Requirements
- README.md
- ADDED Requirements
- ADDED Requirements
- Технічна специфікація TTS-модуля: Read-Aloud-v-2
- Decisions
- Requirement: Fixed Sentence-Preserving Text Chunking
- Технічна специфікація TTS-модуля: Piper TTS для Read-Aloud-v-2
- ADDED Requirements
- Специфікація TTS-рушія: Edge TTS (`edge-tts`) для Read-Aloud-v-2
- Tasks
- Proposal

## God Nodes (most connected - your core abstractions)
1. `Decisions` - 10 edges
2. `ADDED Requirements` - 9 edges
3. `Технічна специфікація TTS-модуля: Piper TTS для Read-Aloud-v-2` - 8 edges
4. `Специфікація TTS-рушія: Edge TTS (`edge-tts`) для Read-Aloud-v-2` - 8 edges
5. `Tasks` - 8 edges
6. `Технічна специфікація TTS-модуля: Read-Aloud-v-2` - 7 edges
7. `ADDED Requirements` - 7 edges
8. `ADDED Requirements` - 7 edges
9. `3. Варіанти реалізації та вибір архітектури` - 6 edges
10. `ADDED Requirements` - 6 edges

## Surprising Connections (you probably didn't know these)
- `read-aloud-v-2` --implements--> `E-book Loading & TTS Text Extraction`  [INFERRED]
  pyproject.toml → openspec/config.yaml
- `OpenSpec Config (spec-driven)` --governs_specs_for--> `read-aloud-v-2`  [EXTRACTED]
  openspec/config.yaml → pyproject.toml

## Import Cycles
- None detected.

## Communities (13 total, 1 thin omitted)

### Community 0 - "read-aloud-v-2"
Cohesion: 0.50
Nodes (5): poetry-core (>=2.0.0,<3.0.0), PySide6 (>=6.12.1,<7.0.0), E-book Loading & TTS Text Extraction, OpenSpec Config (spec-driven), read-aloud-v-2

### Community 1 - "ADDED Requirements"
Cohesion: 0.09
Nodes (21): ADDED Requirements, Purpose, Requirement: Chatterbox CUDA Out-Of-Memory Handling and Fallback, Requirement: Chatterbox TTS Single GPU Worker and 23 Supported Languages, Requirement: Edge TTS Asyncio Pipeline with Configurable Concurrency, Requirement: Guaranteed Zero RAM and VRAM Retention on Stop, Requirement: Isolated Per-Engine Python Runtimes, Requirement: Open/Closed TTS Engine Extensibility (+13 more)

### Community 3 - "ADDED Requirements"
Cohesion: 0.11
Nodes (17): ADDED Requirements, Purpose, Requirement: Audio Export to MP3 or WAV with Output Renaming, Requirement: Crash Recovery on Application Restart, Requirement: Durable State Persistence in SQLite WAL, Requirement: Job Cancellation with Confirmation and Safe Cleanup, Requirement: Queue Ordering, Pause, Resume, and Global Control, Requirement: Unique ULID Job Identity and Isolated Workspace (+9 more)

### Community 4 - "ADDED Requirements"
Cohesion: 0.12
Nodes (15): ADDED Requirements, Purpose, Requirement: File Display, Output Directory Selection, and Queue Controls, Requirement: Headless PySide6 Visual and Geometry Verification, Requirement: Hybrid Local Model Weights Management in UI, Requirement: Local Model Status Indicator and Detailed Metrics Dialog, Requirement: Pluggable Engine Selector and Engine-Specific Settings Panels, Requirement: Single Dark Audio Workstation Visual Theme (+7 more)

### Community 5 - "Технічна специфікація TTS-модуля: Read-Aloud-v-2"
Cohesion: 0.12
Nodes (15): 1. Мета та стек застосунку, 2. Вибір TTS-моделі та параметри синтезу, 3. Мови та завантаження ваг, 4. Локальне розгортання на Linux (Deployment), 5. Пайплайн обробки тексту та сегментації, 6. Архітектура UI та багатопотоковість (PySide6), Варіант реалізації, Варіанти багатопотоковості (+7 more)

### Community 6 - "Decisions"
Cohesion: 0.13
Nodes (14): 1. Python Runtime Split (Verified 2026-12-07), 2. Hexagonal Architecture & Package Layout, 3. Open/Closed TTS Plugin Contract & Single-Active-Engine Orchestration, 4. Engine-Specific Pipelines, 5. Ephemeral OS Processes & Guaranteed Zero RAM/VRAM Release, 6. Fixed TextChunker, SQLite WAL, ULID Workspaces, and FFmpeg Export, 7. UI Design Contract: Dark Audio Workstation, 8. Ubuntu XDG Packaging & Hybrid Weight Management (+6 more)

### Community 7 - "Requirement: Fixed Sentence-Preserving Text Chunking"
Cohesion: 0.13
Nodes (14): ADDED Requirements, Purpose, Requirement: Fixed Sentence-Preserving Text Chunking, Requirement: Input File Validation, Requirement: TXT File Import via File Dialog, Scenario: Importing a valid CP1251 TXT file, Scenario: Importing a valid UTF-8 TXT file, Scenario: Preserving abbreviations, decimals, dates, and quotes (+6 more)

### Community 8 - "Технічна специфікація TTS-модуля: Piper TTS для Read-Aloud-v-2"
Cohesion: 0.13
Nodes (15): 1. Мета та статус рушія, 2. Вибір варіанта інтеграції та параметри синтезу, 3. Мови, голоси та завантаження моделей, 4. Локальне розгортання на Linux та ресурси, 5. Пайплайн обробки тексту та сегментації, 6. Архітектура UI та багатопотоковість (PySide6), Варіанти реалізації, Варіанти розгортання (+7 more)

### Community 9 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Atomic Update with Automatic Rollback, Requirement: Resource Monitoring and Redacted JSONL Logging, Requirement: Safe Uninstallation Preserving User Audiobooks, Requirement: Standard Ubuntu XDG Directory Layout, Requirement: User-Local Ubuntu Installation Script, Scenario: Launching a second application instance (+5 more)

### Community 10 - "Специфікація TTS-рушія: Edge TTS (`edge-tts`) для Read-Aloud-v-2"
Cohesion: 0.15
Nodes (13): 1. Загальна характеристика та ліцензійні вимоги, 2. Параметри генерації (`edge_tts.Communicate`), 3.1. Інтеграція з PySide6 та керування asyncio-циклом, 3.2. Керування HTTP/WebSocket-сесіями (`connector`), 3.3. Паралельність та обробка обмежень (Rate Limiting / Retry), 3.4. Отримання результату: `.save()` vs `.stream()`, 3.5. Отримання списку голосів, 3. Варіанти реалізації та вибір архітектури (+5 more)

### Community 11 - "Tasks"
Cohesion: 0.22
Nodes (8): 1. Project Scaffold, Dependencies & XDG Foundations, 2. Domain Layer, Validation & Fixed TextChunker, 3. Persistence, ULID Workspaces, Crash Recovery & Audio Export, 4. TTS Engine Registry, Subprocess Worker Host & Three Pipelines, 5. Dark Audio Workstation PySide6 UI & Hybrid Weights Manager, 6. Ubuntu XDG Lifecycle Scripts & Documentation, 7. End-to-End, RAM/VRAM Release & Headless UI Integration Verification, Tasks

### Community 12 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 109 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Технічна специфікація TTS-модуля: Piper TTS для Read-Aloud-v-2` connect `Технічна специфікація TTS-модуля: Piper TTS для Read-Aloud-v-2` to `Специфікація TTS-рушія: Edge TTS (`edge-tts`) для Read-Aloud-v-2`, `Технічна специфікація TTS-модуля: Read-Aloud-v-2`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `Специфікація TTS-рушія: Edge TTS (`edge-tts`) для Read-Aloud-v-2` connect `Специфікація TTS-рушія: Edge TTS (`edge-tts`) для Read-Aloud-v-2` to `Технічна специфікація TTS-модуля: Piper TTS для Read-Aloud-v-2`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._
- **Should `ADDED Requirements` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._
- **Should `Технічна специфікація TTS-модуля: Read-Aloud-v-2` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._