# Novel TBM (`novel-tbm`)

**A deterministic, O(1)-memory, cross-vendor multi-agent production pipeline for 500k-1M character/word long-form fiction.**

Novel TBM (Tunnel Boring Machine) is an open-source engineering architecture and zero-dependency Python 3.10+ toolchain for **agents authors** building serious long-form fiction pipelines in Claude Code, Antigravity, Cursor, or custom multi-agent orchestrators.

Its single governing constraint is simple: **maximize narrative quality ceiling at equal or lower token cost**—rejecting token-stuffing shortcuts (full-manuscript stuffing, Best-of-N sampling, vector RAG dumps, multi-judge roundtables) in favor of upfront rule contracts, Event-Sourcing state, 0-token deterministic guards, Prompt-Cache-friendly micro-arc windows, cross-vendor adversarial review, and safe semi-auto pause/resume.

> **Disclosure on Scope**: This repository publishes **the complete engineering methodology, contracts, templates, and runnable Python tools only**. No private novel text, scenes, characters, or story details are included; all bundled examples use neutral synthetic placeholders.

---

## 1. Empirical Benchmarks Up Front

> **Measurement Note**: All token, character, and cost-ratio figures below are **author-measured empirical benchmarks** derived from a Chinese-language long-form web-novel production run (2,800 chars/chapter baseline, 4.5x output-to-input weighting, 0.1x Prompt Cache read rate, 0.08x L1 extraction rate). Exact billing varies by language, tokenizer density, and provider pricing.

### Production & Rework Baseline (Aggregate Metrics)

| Benchmark Metric | Observed Result | Engineering Takeaway |
| :--- | :--- | :--- |
| **v2.0 Pilot Volume Completion** | **99,962 characters** drafted across **4 writer sub-agent generations** | Proved short-lived writer rotation sustains voice over 100k chars |
| **Hidden Post-Draft Rework (Vol 1)** | Finalized at **100,893 chars** after **3 revision rounds totaling 238 atomic fixes** | Exposed the hidden TCO of post-hoc rules and same-vendor self-review |
| **Expanded Two-Volume Baseline** | **68 chapters / 196,550 effective characters** (Vol 2 under SOP v2.0: **95,657 chars**) | Vol 2 post-volume fixes dropped from **238 -> 5 (across 3 files)** |
| **Completed Four-Volume Run (2026-12-26)** | **136 pieces (128 chapters + 8 extras) / 387,651 effective characters**, all four volumes final-locked with SHA-256 backups, full-book check **0/136 pending warnings** | End-to-end proof at ~390k chars: overnight unattended run finished Vols 3-4 with per-unit audit and compaction, no manual rescue |
| **Measured Context Bloat at 200k** | Folded summary **5,425 chars** (mid-vol peak **~16,600**), outline **14,583**, cast **7,819**, canon **7,894** | Linear Markdown scaling collapses by Volumes 4-6; drove v3.x O(1) redesign |
| **Net Token Cost (v3.2 vs. v2.0)** | **-55% to -70%** per-chapter context; **-85%+** rework TCO; **-20% to -40% net total token reduction** | Higher quality ceiling for strictly fewer tokens |

### Cross-Vendor Adversarial Review Cost Ledger (100k-Char Volume, Author Benchmark)

Swapping same-vendor cold review (Model A reviewing Model A) for **cross-vendor cold review** (Model B from a different vendor auditing Model A every 5 chapters + non-overlapping high-risk chapters = **8-9 calls/volume**, ~136k writer-equivalent input chars, ~14%-16% of volume spend) incurs **~0% extra cache penalty** because ~82% of each audit payload is newly drafted prose and unit gaps exceed standard cache TTLs.

| Writer (A) -> Reviewer (B) Pairing | Effective Multiplier `k` | Net Volume Budget Delta vs. Same-Vendor Cold Review | ROI Break-Even |
| :--- | :---: | :---: | :--- |
| **Symmetric cross-vendor** (e.g., Gemini Pro <-> GPT/Codex) | `0.9x - 1.15x` | **`-1.5% to +2.5%`** | Near-zero cost for orthogonal blind-spot coverage |
| **Higher-cost writer + lower-cost reviewer** | `0.5x - 0.7x` | **`-4% to -7%`** | Cheaper than same-vendor review |
| **Lower-cost writer + pricier/denser-token reviewer** | `1.4x - 1.8x` | **`+6% to +11%`** (+55k-110k eq. chars/vol) | Catching **1** mid-volume drift (120k-220k eq. chars rework) every 1-2 volumes makes net TCO negative |
| **Single-vendor fallback** (creative + same-vendor reasoning) | `~1.0x - 1.2x` | **`0% to +3%`** | Degraded mode: recovers ~40%-50% blind-spot isolation |

---

## 2. Architecture in 60 Seconds

1. **Stage 0 Rule Contracts (`canon/world_rules.json` + `genesis.json` + `rules.json` + `pipeline_config.json`)**: Lock world mechanics, calendar epoch, starting ledger, spoiler firewall, and cross-vendor routing before Chapter 1.
2. **O(1) Three-Tier Memory**: Hot packet (`<= 3k`) + Warm rolling spine (`<= 4k`, rewritten in place) + Cold disk layer (`events.jsonl` + SQLite FTS5 `canon_query.py`, 0 resident tokens). Context stays flat from 100k to 1M.
3. **Cache-Friendly Micro-Arc Loop**: Assemble `[STATIC-L1 / STATIC-L2 / DYNAMIC-L3]` prefixes, rotate writers every 3-5 chapters (shared-cache API) or 5-8 chapters (host sub-agent), use Fork/Discard on failed rewrites, and gate every chapter with 0-token `check_prose.py` + `canon_lint.py`.
4. **Event-Sourcing SSOT**: A cheap L1 model extracts a flat 10-field (+ optional `motifs`) `event_delta` line into `canon/events.jsonl`; `ledger_engine.py replay` deterministically rebuilds `state.json` with zero split-brain drift.
5. **Cross-Vendor Cold Review & Tiered Safe Semi-Auto**: Model B audits every 5 chapters (diagnose-only, style-constitution-first, `<= 500` JSON). `pipeline_gate.py` enforces Tier A hard stops, Tier B conditional away-mode delegation, `STAGED_VOL_END` `--dry-run` diffs, and SHA-256 atomic pause/resume.

---

## 3. Scope & Honest Boundaries

### Who This Is For / Not For
- **Use Novel TBM** if you are an agents author engineering a **200k-1M+** multi-volume fiction pipeline and are willing to invest **1-2 hours upfront** in rule contracts to avoid 10x-20x late-stage rework.
- **Skip Novel TBM** if you only want a short story, a single-prompt creative draft, or zero-setup brainstorming.

### Four Honest Remaining Boundaries (No False Perfection)
1. **Breakthrough literary originality** still depends on human creative direction and base model capability (the pipeline stabilizes the industrial floor around 82-90/100, not literary genius).
2. **Ultra-dense networked epics (`>= 5` tightly-coupled concurrent POV timelines)** exceed flat `pov_thread` sharding and need an external DAG dependency layer.
3. **Cross-vendor orchestration dependency & shared LLM biases**: full strength requires `>= 2` model vendors, and distinct models still share minor universal LLM habits requiring orchestrator arbitration.
4. **Subjective creative taste inside one semi-auto volume**: cross-vendor auditing catches hard bugs and outline drift while the editor is away, not personal taste preferences—capped by `max_unreviewed_chars = 100,000` and mandatory `STAGED_VOL_END` sign-off.

---

## 4. Quick Start (5 Minutes, Zero Dependencies)

Requires **Python 3.10+** (standard library only; no `pip install`).

```bash
git clone https://github.com/Aukino/novel-tbm.git
cd novel-tbm

# 1. Replay Event-Sourcing state from the minimal synthetic example
python tools/ledger_engine.py --canon-dir examples/minimal-project/canon replay

# 2. Compile a zero-hallucination continuity anchor card for Chapter 3
python tools/ledger_engine.py --canon-dir examples/minimal-project/canon compile-anchor \
  --vol 1 --ch 3 --date 2028-10-06 --cast char_elena char_marcus

# 3. Run 0-token prose lint & canon/spoiler lint on example chapters
python tools/check_prose.py examples/minimal-project/chapters/vol01 \
  --rules examples/minimal-project/canon/rules.json
python tools/canon_lint.py examples/minimal-project/chapters/vol01 \
  --vol 1 --cast char_elena char_marcus --gap-days 3 \
  --rules examples/minimal-project/canon/rules.json

# 4. Build and query the 0-token SQLite FTS5 cold-layer index (incl. motifs)
python tools/canon_query.py --db examples/minimal-project/canon/fts_index.sqlite build \
  --events examples/minimal-project/canon/events.jsonl \
  --chapters examples/minimal-project/chapters
python tools/canon_query.py --db examples/minimal-project/canon/fts_index.sqlite search "copper salt"

# 5. Dry-run an atomic patch (zero prose modified; generates staged.diff)
python tools/atomic_patch.py examples/minimal-project/sample_patch_plan.json \
  --backup-dir examples/minimal-project/backups/dry_run_demo \
  --rules examples/minimal-project/canon/rules.json --dry-run

# 6. Test the tiered gate evaluator, atomic pause card, and SHA-256 resume
python tools/pipeline_gate.py \
  --runtime-dir examples/minimal-project/runtime \
  --canon-dir examples/minimal-project/canon \
  eval --config examples/minimal-project/canon/pipeline_config.json \
  --gate G2B_RULE_DEBUT --vol 1 --ch 2 --added-chars 2200 \
  --reviewer-vendor openai --cross-verdict PASS --confidence high \
  --summary "First mechanism debut verified against all 6 contract fields"
```

See [`examples/minimal-project/README.md`](examples/minimal-project/README.md) for the complete interactive walkthrough (including pause/resume tamper detection and `threads-gc`).

---

## 5. Repository Navigation

| Path | Description |
| :--- | :--- |
| [`docs/ARCHITECTURE_v3.2.md`](docs/ARCHITECTURE_v3.2.md) | Complete Novel TBM v3.2 engineering architecture, 4-stage lifecycle, O(1) memory, cross-vendor review ledger, and semi-auto state machine |
| [`docs/DEFECTS_AND_IMPROVEMENTS.md`](docs/DEFECTS_AND_IMPROVEMENTS.md) | Full 4-round adversarial audit ledger: 7 rejected anti-patterns (V1-V7), 24 defects (D1-D24), 9 red-team hardenings (R1-R9), ROI table, and 4 honest boundaries |
| [`tools/`](tools/) | 6 zero-dependency Python 3.10+ stdlib tools (`check_prose.py`, `canon_lint.py`, `ledger_engine.py`, `canon_query.py`, `atomic_patch.py`, `pipeline_gate.py`) |
| [`templates/`](templates/) | Ready-to-copy JSON contracts, multi-genre rule presets (slice-of-life, mystery, ensemble), event schema, patch plan, and cross-vendor review prompt |
| [`examples/minimal-project/`](examples/minimal-project/) | Self-contained runnable synthetic workspace exercising every tool end-to-end |
| [`CHANGELOG.md`](CHANGELOG.md) | Release history (v3.2.0 initial open-source release) |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Contribution rules, design guardrails, and verification commands |
| [`LICENSE`](LICENSE) | MIT License |

---

## License

MIT License. Copyright (c) 2026 Auren. See [`LICENSE`](LICENSE).
