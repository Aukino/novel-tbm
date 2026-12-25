# Changelog

All notable changes to `novel-tbm` are documented in this file.

## [3.2.0] - 2026-12-25 (Initial Public Open-Source Release)

First public open-source release of the **Novel TBM v3.2** architecture, templates, runnable synthetic example, and zero-dependency Python 3.10+ toolchain.

### Added
- **Complete Architecture & Adversarial Audit Documentation**:
  - [`docs/ARCHITECTURE_v3.2.md`](docs/ARCHITECTURE_v3.2.md): Full 4-stage lifecycle, O(1) three-tier memory design (500k-1M scale), Prompt-Cache prefix ordering, cross-vendor adversarial review cost ledger, and editor-absent safe pause/resume protocol.
  - [`docs/DEFECTS_AND_IMPROVEMENTS.md`](docs/DEFECTS_AND_IMPROVEMENTS.md): Complete 4-round adversarial audit covering 7 rejected anti-patterns (V1-V7), 24 defects (D1-D24), 9 red-team hardenings (R1-R9), ROI table, and 4 honest remaining boundaries.
- **Zero-Dependency 6-Tool Python Suite (`tools/`)**:
  - `check_prose.py`: Multi-paragraph quote FSM, externalized rules, `--json` output, and 0-token dynamic n-gram tic miner.
  - `canon_lint.py`: Spoiler firewall, proximity alias bans, cast-scoped address hints, and relative time alerts paired with exact day gaps.
  - `ledger_engine.py`: Deterministic Event-Sourcing `replay`, `threads-gc`, and pre-chapter `compile-anchor`.
  - `canon_query.py`: 0-token SQLite FTS5 `trigram` cold-layer retriever (indexing cast, quotes, `motifs`, summaries, and prose) with `<3`-char `LIKE` fallback.
  - `atomic_patch.py`: Pre-flight unique-match and protected-line validation, `--dry-run` `staged.diff` generation, SHA-256 verified backups, and atomic `os.replace` writes.
  - `pipeline_gate.py`: Tiered gate evaluation (`supervised` / `semi_auto`), cross-vendor verification, `UNVERIFIED_CROSS_REVIEW` grace breaker, atomic checkpointing, 1-page `HANDOFF_DECISION_CARD.md`, and SHA-256 tamper-checked `resume`.
- **Contracts, Genre Presets & Runnable Example**:
  - 9 ready-to-copy templates under `templates/` (world rules, genesis, 3 genre rule packs, pipeline config, event delta schema, patch plan, cross-vendor review prompt).
  - Self-contained runnable workspace under `examples/minimal-project/`.

### Architecture Lineage (Pre-Release Internal Evolution)
- **v2.0**: Single-volume SOP baseline introducing anchor cards and 4-generation writer sub-agent rotation (99,962-char pilot completion; later finalized across two volumes to 68 chapters / 196,550 chars).
- **v3.0 -> v3.1**: Event-Sourcing SSOT, O(1) three-tier memory, three-tier compute routing, 5-tool Python suite, and 6 internal red-team hardenings (R1-R6).
- **v3.2**: External cross-agent audit redesign introducing cross-vendor cold review with full cost ledger (D23), tiered editor-absent degradation + `pipeline_gate.py` safe pause/resume + `atomic_patch.py --dry-run` (D24), lightweight `motifs` FTS5 indexing, and red-team hardenings (R7-R9).
