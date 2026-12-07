# Graph Report - Read-Aloud-v-2  (2026-12-07)

## Corpus Check
- 3 files · ~238 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 5, .toml 1)

## Summary
- 7 nodes · 6 edges · 3 communities (1 shown, 2 thin omitted)
- Extraction: 83% EXTRACTED · 17% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.55)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ca40f08c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- read-aloud-v-2
- E-book Loading & TTS Text Extraction
- README.md

## God Nodes (most connected - your core abstractions)
1. `read-aloud-v-2` - 4 edges
2. `E-book Loading & TTS Text Extraction` - 2 edges
3. `OpenSpec Config (spec-driven)` - 2 edges
4. `Read-Aloud-v-2` - 1 edges
5. `poetry-core (>=2.0.0,<3.0.0)` - 1 edges
6. `PySide6 (>=6.12.1,<7.0.0)` - 1 edges

## Surprising Connections (you probably didn't know these)
- `read-aloud-v-2` --implements--> `E-book Loading & TTS Text Extraction`  [INFERRED]
  pyproject.toml → openspec/config.yaml
- `OpenSpec Config (spec-driven)` --governs_specs_for--> `read-aloud-v-2`  [EXTRACTED]
  openspec/config.yaml → pyproject.toml

## Import Cycles
- None detected.

## Communities (3 total, 2 thin omitted)

### Community 0 - "read-aloud-v-2"
Cohesion: 0.67
Nodes (3): poetry-core (>=2.0.0,<3.0.0), PySide6 (>=6.12.1,<7.0.0), read-aloud-v-2

## Knowledge Gaps
- **2 isolated node(s):** `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 4 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `read-aloud-v-2` connect `read-aloud-v-2` to `E-book Loading & TTS Text Extraction`?**
  _High betweenness centrality (0.333) - this node is a cross-community bridge._
- **What connects `poetry-core (>=2.0.0,<3.0.0)`, `PySide6 (>=6.12.1,<7.0.0)` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._