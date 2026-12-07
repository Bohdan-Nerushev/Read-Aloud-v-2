# Graph Report - Read-Aloud-v-2  (2026-12-07)

## Corpus Check
- Corpus is ~219 words - fits in a single context window. You may not need a graph.

## Summary
- 5 nodes · 5 edges · 2 communities (1 shown, 1 thin omitted)
- Extraction: 80% EXTRACTED · 20% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Read-Aloud-v-2 Infrastructure
- Community 1

## God Nodes (most connected - your core abstractions)
1. `read-aloud-v-2` - 4 edges
2. `OpenSpec Config (spec-driven)` - 2 edges
3. `E-book Loading & TTS Text Extraction` - 2 edges
4. `PySide6 (>=6.12.1,<7.0.0)` - 1 edges
5. `poetry-core (>=2.0.0,<3.0.0)` - 1 edges

## Surprising Connections (you probably didn't know these)
- `read-aloud-v-2` --implements--> `E-book Loading & TTS Text Extraction`  [INFERRED]
  pyproject.toml → openspec/config.yaml
- `OpenSpec Config (spec-driven)` --governs_specs_for--> `read-aloud-v-2`  [EXTRACTED]
  openspec/config.yaml → pyproject.toml

## Import Cycles
- None detected.

## Communities (2 total, 1 thin omitted)

### Community 0 - "Read-Aloud-v-2 Infrastructure"
Cohesion: 0.67
Nodes (3): poetry-core (>=2.0.0,<3.0.0), PySide6 (>=6.12.1,<7.0.0), read-aloud-v-2

## Knowledge Gaps
- **2 isolated node(s):** `PySide6 (>=6.12.1,<7.0.0)`, `poetry-core (>=2.0.0,<3.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `read-aloud-v-2` connect `Read-Aloud-v-2 Infrastructure` to `Community 1`?**
  _High betweenness centrality (0.833) - this node is a cross-community bridge._
- **What connects `PySide6 (>=6.12.1,<7.0.0)`, `poetry-core (>=2.0.0,<3.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._