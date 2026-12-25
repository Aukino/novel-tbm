# Novel TBM v3.2: Agent Production Pipeline Architecture Guide (500k-1M Scale)

> **Target Audience**: Agents authors designing, orchestrating, or upgrading multi-agent long-form fiction production pipelines (compatible with Claude Code, Antigravity, Cursor, or custom API orchestrators).  
> **Target Scale**: **Up to 500k characters** (standard full-strength zone); **500k-1M characters** (high-pressure expansion zone with scale-out protocols enabled).  
> **Core Engineering Law**: **Maximize quality ceiling at equal or lower token cost.** Any proposal that buys quality by feeding full prior manuscripts, Best-of-N sampling, multi-model roundtable debates, or unbounded rewrite loops is rejected outright. Instead, Novel TBM v3.2 breaks the four classic long-form failure modes (canon drift, prose fatigue, quadratic token explosion, and semi-auto pipeline deadlocks) through **upfront rule contracts + Event-Sourcing SSOT + 0-token deterministic gates + cache-friendly micro-arc windows + cross-vendor adversarial review + tiered editor-absent degradation and safe pause/resume**.  
> **Positioning (Who This Is For / Not For)**: Built for agents authors engineering serious 500k-1M long-form pipelines. Pre-production setup requires **1-2 hours** to author the mechanism contract and initial configuration. This is a core feature that amortizes 10x-20x of late-stage rework, not a defect. If you only need a short story or ad-hoc single-prompt drafting, do not adopt this heavy pipeline.  
> **Empirical Lineage (Aggregate Metrics Only)**: Distilled from a real two-volume production baseline (**68 chapters / 196,550 effective Chinese characters**; Volume 1 initially completed at **99,962 characters** across **4 writer sub-agent generations**, later finalized to **100,893 characters** after **3 post-draft revision rounds totaling 238 atomic fixes**; Volume 2 under SOP v2.0 completed at **95,657 characters** with post-volume atomic fixes cut to **5 across 3 files**). Refined through two internal red-team rounds (v3.1) and an external cross-agent adversarial audit (v3.2). All token and cost figures below follow the **author's empirical measurement methodology** (Chinese-character baseline; exact ratios vary by language, tokenizer, and provider pricing).

---

## 1. Architecture Overview: Why Spending Fewer Tokens Yields Higher Quality

Most AI novel pipelines suffer prose flattening by 50k characters, canon contradictions by 150k, and total collapse by 500k for four structural reasons:
1. **Post-hoc rule patching** triggers cascading multi-volume rewrites.
2. **Duplicated free-text canon files** cause split-brain facts and $O(N)$ context bloat.
3. **Same-vendor self-review** creates an echo chamber of overlapping training-distribution blind spots.
4. **Synchronous human gates without degradation rules** either deadlock overnight runs or let autonomous runs drift unchecked.

Novel TBM v3.2 replaces ad-hoc drafting with a closed-loop **Three-Tier Compute + Cross-Vendor Adversarial Review + Single-Source Event-Sourcing + O(1) Memory + Safe State Machine** architecture:

```mermaid
flowchart TD
    P0["Stage 0: Rule Contract & Engine Init [Tier A Hard Gate #1]\nworld_rules.json + genesis.json + rules.json + pipeline_config.json + Volume Skeleton + Unit 1 Outline"]
    P1["Stage 1: Pilot Calibration\nCh 1 Tone Lock [Tier A #2a] + First [RULE_DEBUT] Cluster [Tier B #2b]\nLock base_sample.md (800 chars) + 3 tone_slices (300 chars each)"]
    C1["Stage 2: O(1) Per-Chapter Loop\nPython compiles anchor card & pruned context -> Micro-Arc Writer (Model A) writes chapter"]
    C2["Deterministic 0-Token Gate\ncheck_prose.py + canon_lint.py\n(exit 0 pass / 1 review / 2 hard block)"]
    C3["Lightweight Extraction & Replay\nL1 cheap model extracts event_delta (+ optional motifs) -> ledger_engine.py replay -> state.json + FTS5"]
    G1["Stage 3: Unit Cross-Vendor Cold Review (Model B, different vendor)\nEvery 5 chapters or non-overlapping high-risk chapter [RULE_DEBUT/SECRET_SHIFT/CROSS_POV/CLIMAX]\nDiagnose-only, style-constitution-first: beats / voice / motivation / irreversible change"]
    G_GATE{"pipeline_gate.py\nTiered Gate Eval"}
    PAUSE["Atomic Safe Pause & 1-Page Decision Card\nCommit boundary aligned -> Writer terminated -> pipeline_state.json written\nHANDOFF_DECISION_CARD.md (<=500 words/chars) ready for human hot resume"]
    G2["Unlock Next Unit Outline + Rotate Micro-Arc Writer\n(Drop old chat history; static prefix keeps cache hit)"]
    V1["Stage 4: Volume-End Safe Closeout & Cross-Volume Regression [Tier B-Stage #4]\nFull-book replay -> atomic_patch.py --dry-run staged.diff + volume cross-vendor brief\n-> Plot-Thread GC + Warm-Layer O(1) Fold + (Every 2-3 vols) Macro Paradigm Leap Audit"]

    P0 --> P1 --> C1 --> C2
    C2 -->|"Hard block (exit 2) / Major rework: Fork & Discard (max 2 rounds)"| C1
    C2 -->|"Pass / Verified minor fix"| C3
    C3 -->|"High-risk chapter or unit complete (5 chapters)"| G1
    C3 -->|"Next chapter in unit"| C1
    G1 --> G_GATE
    G_GATE -->|"Tier A / Cross-vendor P0 / Skeleton drift / Unreviewed cap hit"| PAUSE
    PAUSE -->|"Human decision: pipeline_gate.py resume"| G2
    G_GATE -->|"Tier B/C pass (if editor absent, append async_review_queue.md)"| G2
    G2 -->|"Volume ongoing"| C1
    G2 -->|"Volume complete"| V1
    V1 -->|"STAGED_VOL_END awaits human sign-off -> Approve next volume"| P0
```

### 1.1 Three-Tier Compute & Cross-Vendor Adversarial Routing

| Compute Tier | Execution Carrier | Relative Unit Cost (Author Baseline) | Strict Responsibilities |
| :--- | :--- | :---: | :--- |
| **L0 Deterministic Layer** | Local Python 3.10+ stdlib **6-tool suite** | **0 tokens** | Length/punctuation/multi-paragraph quote FSM, dynamic n-gram tic mining, spoiler firewall, proximity alias bans, ISO calendar weekday & day-gap arithmetic, ledger/inventory replay, age calculation, cross-volume checks, anchor-card compilation, SQLite FTS5 cold retrieval, SHA-256 backup + `--dry-run` atomic patching, tiered gate evaluation & checkpoint state machine |
| **L1 Lightweight Extraction** | Fast low-cost model (Flash / Haiku / Mini class) | **~0.05x-0.10x** | Independently reads each newly committed chapter to extract flat 10-field `event_delta.json` (plus 0-2 optional recurring `motifs`), diffs draft claims against prose facts, drafts routine unit fold summaries |
| **L2-Write Flagship Author** | Primary creative flagship **Model A** (e.g., Gemini Pro / Claude / GPT) | **1.0x** | Rule contract and rolling unit outline design, micro-arc chapter drafting, orchestrator macro adjudication, targeted climax polishing |
| **L2-Audit Cross-Vendor Reviewer** | **Different-vendor / different-family** flagship **Model B** (e.g., GPT/Codex auditing Gemini, or Gemini auditing Claude) | **~0.5x-1.8x** (only ~14%-16% of volume spend) | Unit-end (every 5 chapters) and high-risk chapter **cross-vendor cold review**, plus conditional Tier B verification when the human editor is away; **diagnose-only**, breaking same-vendor training blind spots |

### 1.2 Four-Role Separation & Anti-Blind-Spot Isolation

- **Human Editor (Tiered Gate Authority with Away-Mode Cruise)**: Signs off Stage 0 rule contracts and volume skeleton (#1) plus Chapter 1 tone calibration (#2a). During a volume, if online, approves #2b/#3/#4 directly; if away, `semi_auto` mode cruises safely within the signed skeleton and stops only on Tier A hard red lines, cross-vendor `P0` blocks, cap limits, or `STAGED_VOL_END`, requiring only a 1-page `<= 500`-word/char `HANDOFF_DECISION_CARD.md` to resume.
- **Orchestrator**: Controls pacing, approves high-risk tags and event anomalies, adjudicates L0 soft hints and cross-vendor findings (filtering aesthetic overreach while enforcing real defects), manages unit handoffs and pause/resume. **Hard rule**: never swallows 10+ full chapters to write prose directly; direct inline typo fixes are capped at `<= 3` spots/chapter and must re-run L0 scripts immediately.
- **Micro-Arc Writer Sub-Agent (Model A, short-lived)**: Writes only the assigned chapter and saves it to `chapters/`. **Hard rule**: strictly forbidden from reading or modifying `canon/` truth files; outputs only a 1-line high-risk change declaration after drafting; terminated immediately on any pipeline pause so stale caches are never paid for twice.
- **Cross-Vendor Reviewer (Model B, zero shared history)**: Must belong to a different vendor than Model A, starts with an empty conversation on every invocation, obeys "Style Constitution First + Diagnose-Only", emits structured JSON (`<= 500` words/chars), and is destroyed immediately after returning its verdict.

---

## 2. Core Data Foundation: Event-Sourcing SSOT & O(1) Three-Tier Memory

Classic pipelines break because the same fact is copied into 5-6 Markdown files that drift apart while growing linearly with book length. Novel TBM v3.2 enforces strict separation between **machine truth (append-only data)** and **compiled views (derived snapshots)**.

### 2.1 Recommended Project Layout

```text
novel_project/
├── canon/                           # Single machine source of truth (writer read/write forbidden)
│   ├── world_rules.json             # Stage 0: mechanism state-machine contract
│   ├── genesis.json                 # Initial state (calendar epoch, birth years, starting ledger/items)
│   ├── rules.json                   # Genre rule pack (prose thresholds, proximity bans, spoiler firewall)
│   ├── pipeline_config.json         # Cross-vendor model routing, autonomy mode, unattended safety caps
│   ├── events.jsonl                 # Append-only chapter event log (1 flat JSON line/chapter; ~160KB per 350 chapters)
│   ├── state.json                   # [Derived, read-only] Rebuilt deterministically by ledger_engine.py replay
│   └── fts_index.sqlite             # [Derived, read-only] Local 0-token SQLite FTS5 index built by canon_query.py
├── planning/                        # Creative planning layer
│   ├── master_outline.md            # Series premise, 4-axis style calibration, multi-volume skeleton
│   ├── vol01_units.md               # Rolling outline (current unit detailed; future units 2-3 sentences only)
│   └── characters_scenes/           # Modular per-entity character and location cards (for pruned injection)
├── style/                           # Multi-tone tuning palette
│   ├── base_sample.md               # ~800-char/word series voice anchor (pinned in static prefix cache)
│   └── tone_slices/                 # ~300-char/word mood slices (warmth.md / tension.md / comedy.md; attach 1 per chapter)
├── chapters/                        # Manuscript prose organized by volume (one file per chapter)
│   └── vol01/
│       └── ch001_chapter_slug.md
├── runtime/                         # Auto-compiled lightweight runtime views & checkpoints
│   ├── rolling_summary.md           # O(1) warm-layer summary (hard-capped <= 4,000 chars/words)
│   ├── pipeline_state.json          # Atomic checkpoint (status, blocked gate, canon SHA-256 hashes, unreviewed count)
│   ├── HANDOFF_DECISION_CARD.md     # Single-page human resume card generated on pause (<= 500 words/chars)
│   ├── async_review_queue.md        # Asynchronous digest of Tier B passes while editor was away
│   ├── decision_log.jsonl           # Append-only audit log of human gate decisions
│   ├── aborted/                     # Quarantine for uncommitted drafts moved out of chapters/ on pause
│   └── current_packet/              # Auto-compiled anchor card and pruned entity bundle for current chapter
├── tools/                           # Zero-dependency Python 3.10+ stdlib 6-tool suite
│   ├── check_prose.py
│   ├── canon_lint.py
│   ├── ledger_engine.py
│   ├── canon_query.py
│   ├── atomic_patch.py
│   └── pipeline_gate.py
└── backups/                         # SHA-256 verified patch backups and staged/applied unified diffs
```

### 2.2 Four Flat Data Contracts (Preventing Schema Maintenance Hell)

All four contracts are intentionally flat and ship as ready-to-copy templates in [`../templates/`](../templates/):

1. **Mechanism State-Machine Contract (`canon/world_rules.json`)**: Every core supernatural, sci-fi, legal, or physical rule must declare six mandatory fields before Chapter 1 begins: `id`/`name`, `strict_separate_from`, `trigger`, `causal_chain`, `cost_tiers`, `hard_limits`, and `anti_deus_ex_machina`. See [`world_rules.template.json`](../templates/world_rules.template.json).
2. **Flat Chapter Event Log (`canon/events.jsonl`)**: Exactly 1 JSON line per committed chapter with 10 core top-level fields (`ch`, `vol`, `pov_thread`, `date`, `loc`, `cast`, `ledger_delta`, `items_delta`, `quotes`, `threads_delta`, `ending_hook`, `summary`) plus optional `motifs`. See [`event_delta.schema.json`](../templates/event_delta.schema.json).
   - **Why Event-Sourcing wins**: `state.json` is never hand-edited. `ledger_engine.py replay` deterministically recomputes `state.json` from `genesis.json + events.jsonl` in under 0.05 seconds. Fixing an overlooked ledger entry or item transfer from Chapter 15 while writing Chapter 280 requires editing 1 line in `events.jsonl` and re-running `replay`: all 265 downstream chapters immediately reconcile balances, item ownership, character ages, and plot threads with zero split-brain drift.
   - **Practice Note on Cross-Volume Motif Callbacks**: Long-range atmospheric or symbolic callbacks across 5+ volumes are not an architectural limitation—they are a low-cost tagging habit. Have the L1 extractor attach 0-2 recurring sensory/symbolic tags to the optional `"motifs": [...]` field (~15 bytes/chapter). `canon_query.py` indexes `motifs` into SQLite FTS5 automatically, delivering 0-token exact recall across a million-character book without noisy global vector scans.
3. **Genre-Decoupled Rule Pack (`canon/rules.json`)**: Externalizes target length, punctuation ceilings, cliche regexes, repeat adverbs, static habit caps, dynamic n-gram mining parameters, spoiler firewall unlock coordinates, proximity alias bans, cast-scoped address-form hints, and `protected_lines`. Switching genres requires editing JSON only, never code. See [`rules.template.json`](../templates/rules.template.json), [`rules.mystery.template.json`](../templates/rules.mystery.template.json), and [`rules.ensemble.template.json`](../templates/rules.ensemble.template.json).
4. **Cross-Vendor Routing & Autonomy Policy (`canon/pipeline_config.json`)**: Configures `writer_model`, `reviewer_model` (must differ in `vendor`), `fallback_reviewer_model`, `extractor_model`, `autonomy_mode` (`supervised` or `semi_auto`), `max_unreviewed_chars` (default `100000`), `max_unverified_cross_units` (default `1`), and `allow_auto_open_next_vol` (`false`). See [`pipeline_config.template.json`](../templates/pipeline_config.template.json).

### 2.3 O(1) Three-Tier Memory Architecture (500k -> 1M Characters)

Whether drafting Chapter 30 (100k), Chapter 170 (500k), or Chapter 350 (1M), the prompt context injected into the writer remains strictly bounded at $O(1)$:

| Memory Tier | Residence | Hard Size Cap | Contents | How It Survives 1M Scale |
| :--- | :--- | :---: | :--- | :--- |
| **Hot Layer** | Per-chapter dynamic packet | **<= 3,000 chars** | Auto-compiled 5-8 line anchor card + recent 3-5 chapter summaries in current unit + last 600-800 chars of previous chapter + current chapter beat sheet | Scoped to active unit only; cleared on unit rotation |
| **Warm Layer** | Unit static cache | **<= 4,000 chars** | Completed unit summaries of current volume (<= 2,000) + **Series Spine Summary (hard-capped <= 2,000)** + pruned character/location cards for active cast only | Series spine is **rewritten in place** ("world status + active conflict + open arcs"), never linearly appended per volume |
| **Cold Layer** | Local disk (0 resident tokens) | **Unbounded** | Full `events.jsonl` + all past chapter prose + archives; queried in milliseconds by `canon_query.py` (SQLite FTS5) | On-demand retrieval of 3-5 verbatim facts/quotes for callbacks, cross-POV scenes, or reviews; **0 tokens** during normal drafting |

---

## 3. Four-Stage Full-Lifecycle Execution Specification

### Stage 0: Rule Contracts & Engine Initialization (Pre-Production, ~1-2 hours, ~3k-5k tokens)

1. **Lock Four-Axis Style Calibration**: Narrative POV & epistemic boundary, tonal warmth & pacing density, metaphor vocabulary domain, and maximum spectacle/conflict ceiling.
2. **Sign the Mechanism State-Machine Contract (`world_rules.json`)**: Every major rule must specify causal chains, cost tiers, hard limits, separation boundaries, and anti-deus-ex-machina constraints. **Human editor signs off (Tier A Gate #1)**.
3. **Initialize `genesis.json`, `rules.json`, and `pipeline_config.json`**: Lock starting calendar epoch, character birth years, initial ledger/inventory, genre thresholds, cross-volume spoiler firewall, cross-vendor review pair (`writer_model.vendor != reviewer_model.vendor`), and autonomy guardrails (`semi_auto`, `max_unreviewed_chars = 100000`).
4. **Two-Level Rolling Outline**: Lock the high-level volume skeleton (5-6 unit synopses marking irreversible turns and high-risk chapter tags: `[RULE_DEBUT]`, `[SECRET_SHIFT]`, `[CROSS_POV]`, `[CLIMAX]`), then expand **only Unit 1 (5-8 chapters)** into beat sheets with explicit beat-type tags (banning 3 consecutive chapters with the same structural template).

### Stage 1: Pilot Calibration & Multi-Tone Tuning Palette

1. Draft and polish Chapter 1 under **Human Editor sign-off (Tier A Gate #2a — triggered once per series in Volume 1)**. Extract a representative ~800-char/word passage into `style/base_sample.md` to lock series voice in the static prefix cache.
2. When the first full in-story demonstration of core mechanics lands (`[RULE_DEBUT]`), immediately trigger **cross-vendor cold review + Gate #2b**: if the editor is online, they spot-check directly; if absent, Section 3.5's Tier B delegation requires the cross-vendor reviewer to verify all 6 contract fields of `world_rules.json` at `high` confidence and `0 P0` before proceeding (any doubt escalates to Tier A pause).
3. Across the first ~10 chapters, harvest 2-3 short **~300-char/word tone slices** (`style/tone_slices/`: e.g., light comedy, high tension, quiet warmth). Attach one matching slice per chapter—smaller in total than one oversized 1,500-char sample, while supporting wide emotional range across a million-character arc.

### Stage 2: O(1) Per-Chapter Production Loop (Prompt-Cache Friendly)

#### Step 1: 0-Token Context Compilation & Cache-Ordered Prefix Layout
Before drafting, run `python tools/ledger_engine.py compile-anchor --vol V --ch N --date YYYY-MM-DD --cast ...` to compile the exact calendar weekday, day gap from the prior chapter, active cast possessions/knowledge boundaries, and active spoiler bans. For `[CROSS_POV]` or flashback chapters, also run `canon_query.py search` to inject an `[Event Truth Card]` listing exact timestamps, witness whitelist, and verbatim quotes.

Assemble the writer prompt strictly in three cache-stability bands (putting dynamic values at the top breaks Prompt Caching and inflates costs 3x-5x):

```text
[STATIC-L1 | Constant across entire volume -> maximum Prompt Cache hit]
  Core writing directives + 4-axis style calibration + base_sample.md (~800) + world_rules.json digest

[STATIC-L2 | Constant across current 3-8 chapter unit -> stable unit cache hit]
  Warm-layer summary (<= 4,000) + pruned cast/location cards for this unit + prior unit cross-vendor Rx (3-5 bullets)

[DYNAMIC-L3 | Changes every chapter -> smallest payload]
  Chapter beat sheet (with beat type) + 1 tone_slice (~300) + auto-compiled anchor card + last 600-800 of prev chapter + optional [Event Truth Card]
```

#### Step 2: Adaptive Micro-Arc Writer & Fork/Discard Stop-Loss
- **Runtime-adaptive rotation window** (balancing cache amortization against self-echo fatigue):
  - **API orchestrators with cross-request Prefix Cache sharing**: reset writer context every **3-5 chapters** (~10k-15k chars).
  - **Host chat-based sub-agents without cross-session prefix cache sharing**: rotate writer sub-agent every **5-8 chapters** (1 complete unit, ~15k-25k chars).
- After saving the chapter file, the writer emits only a **1-line high-risk declaration** (`High-Risk Tag: none | knowledge_shift | thread_update | key_item_transfer`).
- **Fork/Discard Stop-Loss**: When a chapter requires major rework, never leave "failed draft + critique + rewrite" permanently in the active multi-turn history to poison the next 10 chapters. In API pipelines, discard the failed branch and regenerate from a clean fork with targeted revision notes. In chat sub-agents, enforce a hard **2-round rewrite ceiling**; if round 2 still fails, pause and diagnose the outline or rule contract rather than grinding round 3.

#### Step 3: 0-Token Dual-Script Deterministic Gate (< 0.1s)
Run `check_prose.py` and `canon_lint.py` (both support `--json`):
- **`exit 2` (Hard Block, near-zero false positives)**: Active spoiler firewall hit, proximity alias/spatial violation, or broken triple-blank formatting -> must fix and re-verify.
- **`exit 1` (Soft Review Hint, signal-only)**: Cliche patterns, exclamation threshold, emerging dynamic n-gram tics, cast-scoped address watch, or relative time markers paired with exact `gap_days` -> 3-second human/orchestrator judgment; never auto-mangle strong prose.
- **Inline Edit Red Line**: Orchestrator direct edits are restricted to `<= 3` typo/punctuation fixes per chapter and must re-run both L0 scripts afterward.

#### Step 4: Tri-Source Cross-Extraction & Event-Sourcing Commit
1. **L1 Lightweight Model** independently reads the committed chapter and emits flat 10-field `event_delta.json` (plus 0-2 optional `motifs`).
2. **`ledger_engine.py replay`** enforces hard invariants (valid ISO date, monotonic main timeline, non-negative ledger, no deceased/departed cast appearances, no re-transfer of consumed items) and cross-checks against the writer's 1-line high-risk tag.
3. **Routing**: Clean delta with no conflict or high-risk tag -> append to `events.jsonl`, rebuild `state.json` and `fts_index.sqlite` automatically (saving the orchestrator from reading every chapter line-by-line). Any discrepancy or high-risk tag -> wake L2 Orchestrator to inspect the prose before committing.

### Stage 3: Unit-Level Cross-Vendor Adversarial Review

**Why clearing chat history is not enough**: Same-vendor models share heavily overlapping pretraining distributions, RLHF preferences, and narrative comfort zones. Subtle character convergence, pacing homogenization, or soft logical shortcuts that Model A writes naturally will often pass a clean-context Model A audit. **Cross-vendor review** requires `writer_model.vendor != reviewer_model.vendor` (e.g., Gemini writing + GPT/Codex or Claude auditing, or vice versa).

#### 3.3.1 Strict Frequency & Deduplication
- **Routine unit cadence**: Trigger 1 cross-vendor unit review every **5 chapters** (~14k-15k chars).
- **Event-driven high-risk trigger**: Immediately run a single-chapter cross-vendor audit on `[RULE_DEBUT]`, `[SECRET_SHIFT]`, `[CROSS_POV]`, or `[CLIMAX]`. **If a high-risk chapter falls on chapter 4 or 5 of a unit, fold it into the unit review—never double-call.**
- **Volume cadence**: Stabilizes at **8-9 calls per 100k-char volume** (~42 calls at 500k, ~85 calls at 1M).
- **Rejected Anti-Pattern (V7)**: Multi-vendor roundtable debates, ping-pong critiques, or letting the reviewer rewrite chapters are forbidden.

#### 3.3.2 Lean Surgical Input Packet
Because cross-vendor calls do not share the writer's static prefix cache, keep the audit payload lean (template in [`review_prompt.template.md`](../templates/review_prompt.template.md)):

| Payload Module | Target Size (5-Ch Unit / Single High-Risk Ch) | Exact Contents |
| :--- | :---: | :--- |
| 1. Style Constitution & Rule Slice | ~700 / ~700 chars | 4-axis style calibration + **only** `world_rules.json` entries active in this unit |
| 2. Active Cast Voice Cards | ~600 / ~400 chars | 3-line cards (baseline, cadence, red lines) for appearing characters only |
| 3. Unit Anchor & L0 Linter Digest | ~1,400 / ~1,100 chars | Prior unit closing state + unit outline goals + `check_prose.py`/`canon_lint.py` JSON summary + optional `[Event Truth Card]` |
| 4. Prose Under Audit | **~14,000** / **~2,800** chars | The 5 new chapters (~82% of total input) or single high-risk chapter |
| **Total Input / Hard Output Cap** | **~16.7k input / <= 500 JSON output** | Structured JSON only (`verdict`, `confidence`, `skeleton_drift`, `p0_blocks[]`, `p1_rx[3..5]`) |

**Four-Axis Audit Rubric**: (1) Beat diversity; (2) Dialogue voice blind-test (strip speaker tags—do voices merge?); (3) Subtle motivation & rule-contract drift; (4) Irreversible state progression.

#### 3.3.3 Cross-Vendor Cost Ledger & ROI (Author-Measured Benchmark Methodology)

> **Methodology Disclosure**: Figures below reflect the **author's empirical benchmark model** on a 100k-char volume (34 chapters x ~2,800 Chinese chars/ch, output weighted at 4.5x input, writer prompt-cache read at 0.1x, L1 extraction at 0.08x). Units are expressed in "writer-flagship equivalent input characters." Actual costs vary by provider pricing, language, and tokenizer density.

- **Volume review throughput**: `6.5 unit reviews x (16.7k in + 0.45k x 4.5 out) + 2 high-risk reviews x (5.0k in + 0.35k x 4.5 out) ~= 136k equivalent input chars/volume`, roughly **14%-16%** of total volume spend (~780k-850k equivalent chars).
- **Why cache penalty vs. same-vendor cold review is ~0%**: ~82% of the review packet is newly written prose that cannot be pre-cached, and consecutive unit reviews occur > 15-30 minutes apart (past standard 5-minute TTLs).
- **Net cost delta depends solely on `k = (reviewer price x tokenizer multiplier) / writer baseline`**:

| Writer (A) -> Reviewer (B) Pairing | Effective Cost Multiplier `k` | Net Volume Budget Delta vs. Same-Vendor Cold Review | Per-Chapter Impact | Rework Payback ROI |
| :--- | :---: | :---: | :---: | :--- |
| **Symmetric cross-vendor** (e.g., Gemini Pro <-> GPT/Codex) | `0.9x - 1.15x` | **`-1.5% to +2.5%`** (near-zero delta) | -0.3k to +0.6k eq. chars | Immediate positive ROI: breaks same-family blind spots at virtually identical cost |
| **Higher-cost writer + lower-cost reviewer** (e.g., Claude -> Gemini/GPT) | `0.5x - 0.7x` | **`-4% to -7%`** (cheaper than same-vendor) | -1.0k to -1.8k eq. chars | Negative-cost quality upgrade |
| **Lower-cost writer + higher-cost/tokenizer reviewer** (e.g., Gemini -> Claude flagship) | `1.4x - 1.8x` | **`+6% to +11%`** (+55k-110k eq. chars/vol) | +1.6k to +3.2k eq. chars (< 15% of chapter write cost) | High-leverage insurance: catching 1 undetected 10-15 chapter drift saves **120k-220k** eq. chars of rework; preventing 1 drift every 1-2 volumes makes net TCO negative |
| **Single-vendor fallback** (creative model + same-vendor reasoning model) | `~1.0x - 1.2x` | **`0% to +3%`** | ~0 | Restores only **~40%-50%** of blind-spot isolation; document clearly as degraded mode |

#### 3.3.4 Anti-Aesthetic-Clash & API-Outage Guardrails
1. **Style Constitution First**: Reviewer system prompt explicitly forbids rewriting genre tone to match the reviewer's native taste.
2. **Diagnose-Only & Orchestrator Final Arbitration**: Reviewer never generates replacement prose; orchestrator filters cross-genre nitpicks and translates verified `P1` issues into 3-5 forward-looking prescriptions in `[STATIC-L2]` for the next unit (no rework of already-passed chapters unless `P0`).
3. **Outage Circuit Breaker**: If Model B times out or hits quota, fail over to `fallback_reviewer_model`. If all cross-vendor models fail, **never silently mark the unit passed**: `pipeline_gate.py` records `UNVERIFIED_CROSS_REVIEW`, permits at most `max_unverified_cross_units = 1` grace unit, and triggers `PAUSE_ERROR` if still unreachable on the next unit.

### 3.5 Cross-Cutting Protocol: Editor-Absent Degradation & Safe Pause/Resume

Synchronous human gates deadlock overnight or away-from-keyboard runs, while unbounded autonomy risks burning 200k+ tokens off-course. Novel TBM v3.2 enforces a **Tiered Gate Matrix + Bounded Safe State Machine** implemented in [`tools/pipeline_gate.py`](../tools/pipeline_gate.py).

#### 3.5.1 Tiered Gate Authority Matrix

| Tier | Gate / Runtime Event | Editor Online | Editor Absent (`semi_auto` default) | Rationale |
| :---: | :--- | :--- | :--- | :--- |
| **Tier A (Hard Stop)** | **Gate #1**: Stage 0 rule contract & volume skeleton<br>**Gate #2a**: Series Chapter 1 tone lock (Vol 1 only)<br>**Runtime trips**: Cross-vendor `P0` / skeleton drift / 2-round rewrite failure / `unreviewed_chars > max_unreviewed_chars` (default 100k) / opening next volume | Pause for decision | **Mandatory hard stop (`PAUSED_WAIT_HUMAN`)**; AI delegation strictly forbidden | Direction, voice calibration, and irreversible failures govern the next 100k characters and happen rarely |
| **Tier B (Conditional Delegation)** | **Gate #2b**: First `[RULE_DEBUT]` cluster<br>**Gate #3**: Mid-volume (~50%) check-in | Spot-check / approve | **Delegated to Cross-Vendor Model B + L0 scripts ONLY IF**: genuine cross-vendor (`reviewer != writer`) + `verdict=PASS` + `confidence=high` + `0 P0` + no skeleton drift -> logs digest to `runtime/async_review_queue.md` and proceeds; **any failure escalates immediately to Tier A pause** | Unblocks mid-volume unattended cruising while keeping cross-vendor verification as a hard floor |
| **Tier B-Stage (Soft Pause)** | **Gate #4**: Volume-end revision & sign-off | Review diff & approve | **Runs 95% of closeout automatically then soft-pauses (`STAGED_VOL_END`)**: full-book replay, L0 volume scan, `patch_plan.json`, `atomic_patch.py --dry-run` -> `staged.diff` + 1-page volume cross-vendor brief; **zero edits to final prose and zero auto-opening of next volume** | Editor returns to a 3-minute diff review rather than hours of waiting |
| **Tier C (Silent Auto)** | Single-chapter `exit 1` routine adjudication, conflict-free L1 event commits, `0 P0` writer rotation | Silent auto | Silent auto | High-frequency, low-risk operational steps |

> **Autonomy Profiles**: `supervised` (stops at all 4 gates; recommended for Volume 1 pilot) and `semi_auto` (default for Volume 2+, bounded by `max_unreviewed_chars = 100000` and `allow_auto_open_next_vol = false`).

#### 3.5.2 Four-Step Atomic Safe Pause & Three-Step Deterministic Resume

```mermaid
stateDiagram-v2
    [*] --> RUNNING: Stage 0 signed / resume
    RUNNING --> PAUSED_WAIT_HUMAN: Tier A / Cross-vendor P0 / Skeleton drift / 100k cap
    RUNNING --> PAUSED_ERROR: 2-round fail / Cross-vendor outage > grace / Budget trip
    RUNNING --> STAGED_VOL_END: Volume closeout dry-run staged.diff ready
    PAUSED_WAIT_HUMAN --> RUNNING: Human choice + pipeline_gate.py resume (SHA-256 check)
    PAUSED_ERROR --> RUNNING: Fix + pipeline_gate.py resume
    STAGED_VOL_END --> RUNNING: Approve patch & sign next volume contract
```

**4-Step Atomic Safe Pause (`pipeline_gate.py pause`, 0 LLM tokens)**:
1. **Commit-Boundary Alignment**: Move any uncommitted/failing draft out of `chapters/` into `runtime/aborted/` (via `--abort-draft`); if the current chapter passed L0 gates, commit `events.jsonl` + `replay` + `fts_index` before checkpointing.
2. **Immediate Writer Termination (Saves Money)**: Terminate the active micro-arc writer session rather than holding an idle session across hours/days (stale caches expire anyway; starting fresh from the static prefix on resume is cleaner and cheaper).
3. **Atomic Checkpoint Write**: Write `runtime/pipeline_state.json` via temp file + `os.replace`, recording `status`, `blocked_gate`, `last_committed_vol/ch`, `events_sha256`, `world_rules_sha256`, `unreviewed_chars_since_human`, and options.
4. **1-Page Handoff Decision Card (`runtime/HANDOFF_DECISION_CARD.md`)**: Hard-capped summary containing (a) pause reason & gate, (b) `<= 3` short evidence citations, (c) Options A/B/C with tradeoffs, and (d) a copy-pasteable one-line `resume` command.

**3-Step Deterministic Resume (`pipeline_gate.py resume`, 0 LLM tokens)**:
1. **Tamper / Manual-Edit Detection**: Re-hashes `canon/events.jsonl` and `canon/world_rules.json` against the checkpoint. If the editor manually edited files during the pause, resume aborts (`exit 2`) until `ledger_engine.py replay` reconciles state and `--ack-manual-edit` is explicitly passed.
2. **Audit Log & Counter Reset**: Appends the human decision to `runtime/decision_log.jsonl`, resets `unreviewed_chars_since_human` and `unverified_cross_units` to `0`, and injects the human note into the next unit's `[STATIC-L2]` directives.
3. **Lossless Hot Continuation**: Compiles the anchor card for `last_committed_ch + 1` and spawns a fresh micro-arc writer with zero duplicate generation and zero state drift.

### Stage 4: Volume-End Safe Closeout & 500k -> 1M Expansion Protocol

Never burn 150k-250k tokens asking a flagship model to "read and polish the whole volume." Execute four deterministic closeout steps instead:

1. **Full-Book Cross-Volume Regression (0 tokens)**: Run `ledger_engine.py replay` across Volume 1..N (catching cross-volume item ownership violations, deceased/departed character appearances, year-rollover age drift, and ledger imbalances), followed by volume-wide `check_prose.py` + `canon_lint.py` to surface emerging volume-level n-gram tics.
2. **Dry-Run Staging & SHA-256 Atomic Patching**: Lock flagship lines into `rules.json` `protected_lines`, compile `patch_plan.json`, stage with `atomic_patch.py --dry-run` for `STAGED_VOL_END` review, and commit post-approval with SHA-256 backups + atomic `os.replace` + unified `applied.diff`.
3. **O(1) Warm-Layer Refold**: All granular details and `motifs` are permanently indexed in the cold layer (`events.jsonl` + `fts_index.sqlite`). Rewrite `runtime/rolling_summary.md` in place so the cross-volume spine stays `<= 2,000` chars/words.
4. **500k -> 1M Scale-Out Checks (Volume-End & Every 2-3 Volumes)**:
   - **Plot-Thread Garbage Collection**: Run `ledger_engine.py threads-gc --current-vol V` to surface every unresolved plot thread untouched for `>= 2` volumes; force orchestrator assignment to `scheduled` (target payoff volume) or `retired` (graceful in-story closure).
   - **Macro Paradigm Leap Audit (Every 2-3 Volumes / 250k-300k chars)**: Run one cross-vendor macro audit checking whether stakes, setting scope, and core relationships have undergone irreversible escalation—preventing repetitive filler loops or power creep.
   - **Multi-POV Thread Synchronization**: Compare `thread_dates` per `pov_thread` in `state.json` so parallel storylines never converge across mismatched seasons.

---

## 4. Zero-Dependency 6-Tool Python Suite Reference

All six scripts live in [`../tools/`](../tools/), require only Python 3.10+ standard library, accept external JSON configs, support `--json` where applicable, and follow standard exit codes (`0` pass, `1` soft review/async queue, `2` hard block/pause):

| Script | Purpose | Key Subcommands / Flags | Exit Codes |
| :--- | :--- | :--- | :---: |
| [`tools/check_prose.py`](../tools/check_prose.py) | Prose quality linter, multi-paragraph quote FSM, dynamic n-gram tic miner | `<chapter_or_dir> --rules canon/rules.json [--json]` | `0` / `1` / `2` |
| [`tools/canon_lint.py`](../tools/canon_lint.py) | Spoiler firewall, proximity alias bans, cast-scoped address hints, relative time alerts | `<chapter_or_dir> --vol V [--ch N] [--cast ...] [--gap-days D] [--json]` | `0` / `1` / `2` |
| [`tools/ledger_engine.py`](../tools/ledger_engine.py) | Event-Sourcing replay, calendar math, thread GC, pre-chapter anchor compiler | `replay` / `threads-gc --current-vol V` / `compile-anchor --vol V --ch N --date YYYY-MM-DD --cast ...` | `0` / `1` / `2` |
| [`tools/canon_query.py`](../tools/canon_query.py) | 0-token SQLite FTS5 `trigram` + `<3`-char `LIKE` cold retriever (events, motifs, prose) | `build --events ... --chapters ...` / `search "<query>" --limit 8` | `0` |
| [`tools/atomic_patch.py`](../tools/atomic_patch.py) | Pre-flight unique-match & protected-line guard, `--dry-run` `staged.diff`, SHA-256 atomic patcher | `<plan.json> --backup-dir backups/run1 --rules canon/rules.json [--dry-run]` | `0` / `2` |
| [`tools/pipeline_gate.py`](../tools/pipeline_gate.py) | Tiered gate evaluator, cross-vendor verification, atomic pause/resume & decision card generator | `eval --gate ...` / `pause --status ... [--abort-draft ...]` / `resume --choice A [--ack-manual-edit]` | `0` / `1` / `2` |

See [`../examples/minimal-project/README.md`](../examples/minimal-project/README.md) for runnable end-to-end commands exercising all six scripts.

---

## 5. Multi-Genre & Scale Parameterization Guide

| Genre / Scale Profile | Key Engine Capabilities Emphasized | Key `rules.json` Adjustments | Writer Window & Review Cadence |
| :--- | :--- | :--- | :--- |
| **Urban / Slice-of-Life / Comedy (200k-500k)** | Numeric ledger, dynamic n-gram tic miner, cast-scoped address watch, multi-tone slices | Tight exclamation caps (total `<= 10-12`, narration `<= 2-3`); enable `auto_habit_ngram` | 3-5 ch (API) / 5-8 ch (host sub-agent); unit cross-vendor audit focuses on beat diversity |
| **Mystery / Procedural / Locked-Room (200k-500k)** | Strict calendar + optional time-of-day, clue/knowledge state tracking, witness-whitelist `[Event Truth Card]` | Relax tense-scene exclamation caps; strict `spoiler_firewall` for culprit/method terms | 3-4 ch micro-arc; tag all reveal/retrospective chapters `[CROSS_POV]` for instant cross-vendor audit |
| **Multi-POV Ensemble / Sci-Fi / Epic (500k-1M)** | `pov_thread` sharding, SQLite FTS5 cold retrieval, cross-volume age/status checks, `threads-gc`, macro leap audits | Raise `target_range` (2,500-3,800 words/ch); add resource/power caps in `world_rules.json` | Compile context per `pov_thread`; never dump unrelated faction cards; run `threads-gc` every volume |

---

## 6. Pre-Launch Checklist for Agents Authors (8 Hard Baselines)

1. **Verify Prefix Cache Hit Order**: Inspect API usage logs to confirm `[STATIC-L1]` hits Prompt Cache across consecutive chapters; never inject dynamic timestamps or chapter numbers above `[STATIC-L1]`.
2. **Wire Exit Codes Properly**: Treat `exit 2` from `check_prose.py` / `canon_lint.py` as mandatory hard blocks, and route `exit 1` to judgment rather than blind find-and-replace.
3. **Enforce Writer Filesystem Isolation**: Restrict the writer sub-agent to read compiled packets and write only under `chapters/`; deny write access to `canon/` and `planning/`.
4. **Keep Failed Drafts Out of History & Manuscript**: Confirm major rewrites use Fork/Discard and paused drafts are quarantined into `runtime/aborted/`.
5. **Verify Cross-Vendor Orthogonality & Constitution Guard**: Confirm `writer_model.vendor != reviewer_model.vendor` in `pipeline_config.json` and that the reviewer prompt enforces Style Constitution First + Diagnose-Only.
6. **Dry-Run the Full 6-Tool Chain Before Chapter 1**: Execute `ledger_engine.py replay`, `canon_query.py build/search`, `atomic_patch.py --dry-run` (including a deliberate `count != 1` zero-write abort test), and `pipeline_gate.py eval / pause / resume` (including verifying SHA-256 tamper rejection).
7. **Verify Unattended Safety Valves**: Confirm `max_unreviewed_chars <= 100000` and `allow_auto_open_next_vol == false` before enabling `semi_auto`.
8. **Respect the Four Honest Boundaries**: This architecture reliably lifts the industrial floor to ~82-90/100 at equal or lower token cost, but (a) breakthrough literary originality, (b) ultra-dense `>= 5` tightly-coupled concurrent POV timelines, (c) cross-vendor orchestration dependency & residual shared LLM biases, and (d) subjective creative taste risk within a single semi-auto volume remain inherent Pareto-frontier boundaries. See [`DEFECTS_AND_IMPROVEMENTS.md`](DEFECTS_AND_IMPROVEMENTS.md) for the full adversarial audit.
