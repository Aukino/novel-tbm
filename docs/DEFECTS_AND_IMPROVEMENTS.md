# Adversarial Defect Audit & Improvement Ledger (v2.0 -> v3.2)

> **Scope of Audit**: Evolution from an early single-volume SOP (`v2.0`) through two internal adversarial/red-team cycles (`v3.0` -> `v3.1`) and an external cross-agent adversarial audit + fourth red-team hardening cycle (`v3.2`).  
> **Empirical Baseline (Aggregate Metrics Only)**: Measured on a real two-volume long-form production run totaling **68 chapters / 196,550 effective Chinese characters** (Volume 1 initial draft: **99,962 characters** across **4 writer sub-agent generations**, finalized to **100,893 characters** after **3 post-draft revision rounds totaling 238 atomic fixes**; Volume 2 under SOP v2.0: **95,657 characters**, with post-volume atomic fixes reduced to **5 across 3 files**). All token/cost figures below follow the **author's empirical measurement methodology**; no manuscript prose, plot events, or character details are disclosed.  
> **Core Constraint**: **Maximize quality ceiling at equal or lower token cost** across **500k (standard)** to **1M (expansion)** character scale; reject all token-stuffing shortcuts.

---

## 1. Empirical Context: Why v2.0 Worked at 100k Yet Breaks at 500k-1M

Early single-volume write-ups often capture only the polished end-state while hiding the post-draft Total Cost of Ownership (TCO) and scale cliffs:

- **Volume 1 Hidden Rework TCO (99,962 initial -> 100,893 final characters)**: Completing Volume 1 without upfront machine-enforced contracts required **3 post-draft revision rounds** (**21 + 45 + 172 = 238 atomic fixes** across all chapters). The root cause was structural, not model stupidity: missing upfront rule contracts, surface-only scripts blind to hard logic, and same-vendor self-review blind spots.
- **Volume 2 Partial Relief Under SOP v2.0 (95,657 characters)**: Adding anchor cards and sub-agent rotation slashed post-volume atomic fixes from **238 down to 5 (across 3 files)**, validating the core loop. However, mid-volume execution still hit calendar mental-math errors, spatial-attribute slips, item-chronology collisions, and cross-POV witness-boundary leaks—and final closeout relied on ad-hoc one-off audit scripts rather than native pipeline tooling.
- **Measured Context Bloat at Just 200k Characters (2 Volumes)**: Even at Volume 2, the folded summary already reached **5,425 characters** (peaking at **~16,600** mid-volume before folding), the single-volume chapter outline hit **14,583 characters**, cast/NPC profiles reached **7,819 characters**, and canon tables totaled **7,894 characters**. Extrapolated linearly to 500k-1M characters, v2.0 suffers simultaneous **cost explosion and memory collapse** by Volumes 4-6.

---

## 2. Explicitly Rejected Token-Heavy Anti-Patterns (V1-V7)

Before listing improvements, seven common "throw more tokens at it" approaches are explicitly banned for violating the equal-or-lower cost law:

| ID | Rejected Token-Heavy Approach | Why Rejected (Cost & Side Effects) | Equal / Negative-Cost Replacement in v3.2 |
| :---: | :--- | :--- | :--- |
| **V1** | Feeding the last 5-10 full chapters before drafting every chapter | 3x-5x input bloat; long self-generated context triggers severe phrase echoing and Lost-in-the-Middle | **Static cached prefix + micro-arc window (3-5 ch) + last 600-800 chars + auto-compiled anchor card** |
| **V2** | Parallel Best-of-N writer sampling or multi-judge roundtable voting | 3x-5x generation cost; committee averaging flattens distinct prose voice | **Single writer + 0-token deterministic gates + single unit-level cross-vendor cold review** |
| **V3** | Heavy vector-embedding RAG retrieving 15-20 chunks per chapter | Semantic similarity frequently retrieves outdated superseded states (causing canon drift) while adding 3k-6k noisy tokens/chapter | **Event-Sourcing state machine + SQLite FTS5 exact entity/thread/motif retrieval (0 tokens)** |
| **V4** | Full-volume flagship pass reading 100k chars at volume end for global polish | 150k-250k tokens per pass; frequently introduces new plot drifts and flattens original draft cadence | **0-token 4-axis volume scan + targeted high-risk fixes + `atomic_patch.py --dry-run` + protected lines** |
| **V5** | Flagship orchestrator hand-editing 5-6 Markdown canon files every chapter | 15k-20k extra tokens/chapter and guaranteed multi-file synchronization drift | **Append-only `events.jsonl` + `ledger_engine.py replay` (0 tokens) rebuilding read-only views** |
| **V6** | Unbounded per-chapter rewrite loops until the model self-scores "10/10" | Beyond round 2, prose turns stiff and slick; failed drafts poison the next 10+ turns | **Hard 2-round cap + Fork/Discard branch reset**; 2nd failure triggers safe pause to fix outline/rules |
| **V7** | Multi-vendor review chains, Model A vs. Model B multi-turn debates, or reviewer-written rewrites | 2x-4x audit cost; competing vendor styles cause severe tonal whiplash | **Single cross-vendor call + diagnose-only (`<= 500` JSON) + Style Constitution First + orchestrator arbitration** |

---

## 3. Round 1 Adversarial Audit: 22 Core Defects & Equal-Cost Fixes (D1-D22)

> Cost delta convention: benchmarked at ~2,800 Chinese characters per chapter (~2,000 effective output tokens). Net cost includes both new per-chapter spend and saved context/rework spend.

### Category A: Pre-Production & Rule-Contract Gaps

| ID | Defect Type & Mechanism | v3.x Engineering Fix | Estimated Cost Impact | Quality ROI |
| :---: | :--- | :--- | :--- | :--- |
| **D1** | **Style calibration without an executable world-rule contract**: Starting drafting without modeling core world mechanics as explicit state machines causes conflated abilities, inconsistent cost chains, and deus-ex-machina loopholes that trigger massive post-volume rework (observed as 238 fixes across 3 rounds in Vol 1). | Add **Stage 0 Mechanism State-Machine Contract (`canon/world_rules.json`)** requiring 6 mandatory fields per mechanic (distinct ID, strict separation list, trigger, causal chain, cost tiers, hard limits, anti-deus-ex-machina clause). Block Chapter 1 until signed. | One-time **+2k-3k tokens** upfront; eliminates **-60k to -120k tokens** of post-volume patch rework (**strongly negative net cost**) | Prevents structural retcons and clumsy mid-prose patch explanations. |
| **D2** | **Missing calendar epoch, initial ledger state, and spoiler firewall**: Relying on LLMs for calendar weekday/interval arithmetic and cross-volume spoiler discipline produces recurring date-gap errors and premature reveals. | Initialize **`genesis.json`** (ISO epoch, birth years, starting ledger/items) and **`rules.json` spoiler firewall (`term -> unlock_vol/ch`)** in Stage 0; delegate all calendar math to Python `datetime`. | **+500 tokens** upfront; **0 tokens** at runtime | Eliminates calendar weekday drift, interval math slips, and cross-volume spoiler leaks. |
| **D3** | **Over-specifying an entire 30+ chapter volume outline upfront**: Locking late-volume beats before Chapter 1 forces painful mid-volume outline rewrites once character chemistry evolves organically—worse at 500k-1M scale. | Adopt **Two-Level Rolling Outlines**: lock only the volume skeleton (5-6 unit synopses + irreversible milestones), and expand **only the upcoming unit (5-8 chapters)** into detailed beat sheets. | **Neutral to slightly lower** (no wasted rewrites of discarded late-volume outlines) | Preserves macro direction while allowing organic character evolution mid-volume. |

### Category B: Workflow & Orchestration Bugs

| ID | Defect Type & Mechanism | v3.x Engineering Fix | Estimated Cost Impact | Quality ROI |
| :---: | :--- | :--- | :--- | :--- |
| **D4** | **Split-brain SSOT across multiple Markdown canon files**: Storing overlapping facts in summaries, timelines, character cards, NPC files, and lore sheets guarantees sync drift and burns tokens rewriting prose summaries. | Enforce **Event-Sourcing SSOT**: `genesis.json` + append-only `events.jsonl` are the sole truth; `ledger_engine.py replay` deterministically generates `state.json` and compiled views at 0 tokens. | Saves **4k-8k tokens/chapter** previously spent reading/updating 4-6 Markdown files | Eliminates multi-document contradictions and builds an auditable data spine for 1M scale. |
| **D5** | **Overloaded orchestrator causing context decay and self-review blind spots**: One agent planning, drafting oversight, editing prose, and maintaining ledgers inherits its own blind spots and degrades over long sessions. | Split three duties: (1) L1 cheap model + L0 Python handle extraction and ledger assertions; (2) clean-context independent review (upgraded to cross-vendor in D23) audits every unit and high-risk chapter; (3) orchestrator handles macro pacing and final arbitration only. | ~1.5k-2.5k flagship-eq. tokens/ch added, fully offset by D4 + D9 savings (**net cost reduction**) | Catches deep structural/voice drift within 5 chapters instead of at volume closeout. |
| **D6** | **Unverified ad-hoc inline edits by the orchestrator**: Fixing one minor continuity slip inline without re-running linters frequently introduces secondary anachronisms or leaks editorial tone into narrative prose. | Cap orchestrator direct edits to **`<= 3` typo/punctuation spots/chapter**, with mandatory re-run of `check_prose.py` + `canon_lint.py`; any multi-sentence or continuity rewrite must update events or return to the writer. | **0 extra LLM tokens** (0.1s script re-run) | Stops "fix one bug, inject two regressions" secondary contamination. |
| **D7** | **Blind trust in writer self-reported handoff checklists**: Writers routinely omit incidental spending, wardrobe changes, or spatial assumptions from self-summaries due to generation bias. | Replace self-reporting with **independent L1 extraction** (`event_delta.json` read directly from saved prose) cross-checked against `ledger_engine.py` hard assertions and a 1-line writer high-risk tag. | L1 extraction costs **5%-10%** of flagship rate; removes orchestrator line-by-line bookkeeping | Separates "player" from "scorekeeper" before bad facts enter canon. |
| **D8** | **Missing epistemic / witness-whitelist gate for cross-POV and retrospective chapters**: Alternative POVs, diaries, and flashbacks routinely leak timestamps or facts the POV character never witnessed. | Require `canon_query.py` to compile an **`[Event Truth Card]`** (exact timestamp, witness ID whitelist, verbatim quotes) before drafting any `[CROSS_POV]` chapter, plus immediate post-draft cold review. | **0 tokens** retrieval; review applies only to 2-4 special chapters/volume | Eliminates omniscient-knowledge leaks in cross-POV and flashback chapters. |

### Category C: Hidden Token & Quota Waste

| ID | Defect Type & Mechanism | v3.x Engineering Fix | Estimated Cost Impact | Quality ROI |
| :---: | :--- | :--- | :--- | :--- |
| **D9** | **Long-lived writer sessions (10-15 chapters) causing quadratic token growth, voice echoing, and retry poisoning**: Accumulating 30k-50k self-generated chars swamps attention, inflates input quadratically, and re-pays for failed rewrite turns across all subsequent chapters. | Switch to **Cache-Friendly Micro-Arc Windows** (3-5 ch in shared-cache APIs / 5-8 ch in isolated host sub-agents) + strict `[STATIC-L1 / STATIC-L2 / DYNAMIC-L3]` prefix ordering + **Fork/Discard** on failed rewrites. | **-45% to -60%** raw input; **-25% to -40%** effective cost even with Prompt Caching enabled | Keeps the writer inside peak attention freshness and removes mid-volume prose dulling. |
| **D10** | **Coarse-grained full-dump context injection**: Feeding a 14k-char full-volume outline and 8k-char complete cast encyclopedia into every chapter wastes tokens and induces Lost-in-the-Middle. | Introduce **0-token context compilation & entity pruning** (`ledger_engine.py compile-anchor`): inject only the active unit outline, appearing cast cards, current location card, and relevant open threads. | Compresses per-chapter context by **50%-70%** (stays O(1) to 1M scale) | Higher adherence to active character voices and spatial constraints with far less noise. |
| **D11** | **Unaccounted post-volume rework TCO**: Treating volume-end mass revisions as "outside the drafting budget" hides 40%-60% of real token spend. | Apply **Shift-Left Quality**: intercept ~80% of issues at Stage 0 contracts and single-chapter 0-token gates; close volumes with deterministic scans and surgical atomic patches. | Cuts volume-end audit/rework cost by **70%-85%+** | Converts "draft fast, rebuild later" into near-final first-pass chapters. |
| **D12** | **Single flagship model across the entire pipeline**: Using top-tier creative reasoning models for JSON extraction, mechanical diffing, and routine summarization misallocates budget. | Enforce **Three-Tier Compute Routing**: L0 Python scripts (0 tokens) -> L1 cheap fast model (0.05x-0.10x) -> L2 flagship write/audit. | Reallocates **40%-60%** more effective budget to actual creative prose and deep auditing | Delivers higher quality ceiling under identical total spend. |

### Category D: Quality Ceiling Constraints

| ID | Defect Type & Mechanism | v3.x Engineering Fix | Estimated Cost Impact | Quality ROI |
| :---: | :--- | :--- | :--- | :--- |
| **D13** | **Surface banned-word lists stall quality at a ~75/100 ceiling**: Scrubbing obvious AI cliches does not prevent structural repetition (identical chapter conflict cadence), converging character dialogue voices, or stagnant slice-of-life drift. | Add **beat-type tagging** in unit outlines (no 3 adjacent chapters sharing a template) + **4-axis deep unit review** (beat diversity, dialogue voice blind-test, motivation/rule integrity, irreversible progression). | **0 tokens** for beat tags; review funded by D9/D10 savings | Pushes output from "clean but formulaic (75)" to "distinct voices and dramatic momentum (82-90)". |
| **D14** | **Pinning one oversized Chapter 1 style sample flattens wide emotional arcs**: Locking a single 1,500-char comic/light sample across 500k-1M characters causes tonal whiplash when writing suspense, grief, or climax scenes. | Replace with a **Base Sample (~800) + Tone Slice Palette (2-3 slices x ~300)**, mounting one matching tone slice per chapter. | **Lower token count** (~1,100 vs. ~1,550) | Preserves consistent narrative DNA while unlocking wide emotional dynamics. |
| **D15** | **Unstructured human editor involvement**: Either checking too late (discovering core rule flaws at volume end) or micromanaging every chapter until burnout. | Concentrate human leverage into **4 high-ROI gates** (#1 contract, #2a/#2b pilot & first rule debut, #3 mid-volume check, #4 volume-end diff)—further refined with away-mode delegation in D24. | Reduces both human fatigue and late-stage rework | 5% human effort governs 80% of narrative trajectory. |

### Category E: 500k / 1M Scale Cliffs

| ID | Defect Type & Mechanism | v3.x Engineering Fix | Estimated Cost Impact | Quality ROI |
| :---: | :--- | :--- | :--- | :--- |
| **D16** | **Linear per-volume summary folding loses detail at 500k and overflows memory at 1M**: Appending ~1.4k chars per volume grows past 14k-26k by Volume 10 while still erasing exact quotes and prop details needed for distant payoffs. | Upgrade to **O(1) Three-Tier Memory**: Hot (`<= 3k`) + Warm (`<= 4k`, series spine rewritten in place) + Cold (`events.jsonl` + full prose indexed in SQLite FTS5 for 0-token recall). | Saves **50%-70%** memory tokens at 500k-1M scale | Retrieves exact quotes/props from Chapter 12 while drafting Chapter 340 in < 50ms with zero prompt bloat. |
| **D17** | **Linear scanning of plain-text cast/location/thread docs collapses past 100+ entities**: Models silently drop attributes when scanning giant prose wikis. | Assign stable IDs and lifecycle states (`active / dormant / retired`) in `state.json`; inject only active-chapter entities and query dormant history via `canon_query.py`. | **0-token retrieval** + cuts 80%+ irrelevant entity tokens | Scales cleanly to 100+ named characters and multi-faction casts. |
| **D18** | **Single-volume closeout misses cross-volume canon regressions**: Consumed or transferred items reappear volumes later; deceased/departed characters cameo; ages stop incrementing across calendar years. | Add **Full-Book Cross-Volume State Replay (`ledger_engine.py replay`)** checking unique item lifecycles, departed-cast bans, and automatic year-rollover age computation across Volumes 1..N. | **0 LLM tokens** (< 0.2s for 350 chapters) | Brings single-volume rigor to multi-year, multi-volume epics. |
| **D19** | **Long-run sag, zombie plot threads, and single-genre overfitting**: Unresolved forgotten subplots pile up, conflict loops repeat, and hardcoded thresholds lock the workflow to one genre. | Add **Plot-Thread GC (`threads-gc`)** flagging threads stale `>= 2` volumes, **Macro Paradigm Leap Audits** every 2-3 volumes, `pov_thread` sharding, and externalized genre rule presets (`rules.json`). | ~3k tokens once every 2-3 volumes (negligible) | Keeps 500k-1M arcs escalating cleanly across genres. |

### Category F: Deterministic Script & Orchestration Gaps

| ID | Defect Type & Mechanism | v3.x Engineering Fix | Estimated Cost Impact | Quality ROI |
| :---: | :--- | :--- | :--- | :--- |
| **D20** | **Fragile static prose script**: Simple quote regexes break on multi-paragraph dialogue; hardcoded prefix regexes trigger false positives on valid words; no config file, no `--json`, repeated disk reads, and **zero discovery of newly emerging prose tics** (which reached 57x and 23x per volume in empirical runs). | Rebuild as **`tools/check_prose.py`**: multi-paragraph quote FSM, configurable whitelists & external `rules.json`, `--json` output, single-pass disk read, and **0-token dynamic n-gram tic miner** (chapter + volume level). | **0 tokens** (< 50ms/chapter, < 0.5s/volume) | Automatically surfaces emerging writer tics nobody thought to blacklist upfront. |
| **D21** | **Missing core deterministic tools**: Calendar math, ledger invariants, spoiler firewalls, cold-layer search, and safe atomic patching remained verbal recommendations rather than runnable code. | Ship a **zero-dependency Python 3.10+ stdlib 6-tool suite** (`check_prose.py`, `canon_lint.py`, `ledger_engine.py`, `canon_query.py`, `atomic_patch.py`, plus `pipeline_gate.py` in v3.2). | **0 LLM tokens**; reusable across projects | Turns conceptual advice into drop-in engineering infrastructure. |
| **D22** | **No agent orchestration wire protocol**: Omitting cache prefix ordering, exit-code semantics, and budget circuit breakers causes implementers to accidentally break Prompt Caching (3x-5x cost spike). | Specify explicit `[STATIC-L1 / STATIC-L2 / DYNAMIC-L3]` layout, `0 / 1 / 2` exit-code wiring, Fork/Discard retry rules, and unattended safety caps. | Directly prevents **3x-5x cache-miss waste** | Eliminates the most expensive silent footgun for agents authors. |

---

## 4. Round 2 Internal Red-Team Counter-Audit (v3.0 -> v3.1 Hardening, R1-R6)

Attacking v3.0 from an adversarial perspective exposed **6 self-inflicted over-engineering or edge-case risks**, all fixed in v3.1:

| ID | Red-Team Challenge Against v3.0 | Verdict | v3.1 Hardening Fix |
| :---: | :--- | :---: | :--- |
| **R1** | **JSON Schema Maintenance Hell**: Will deep nested schemas force LLMs to burn more tokens fixing JSON syntax and syncing `state.json` than editing Markdown? | **Valid (High)** | Flatten `events.jsonl` to **10 flat top-level fields**; forbid hand-editing `state.json` (always rebuilt deterministically by `ledger_engine.py replay`). |
| **R2** | **Cache Penalty of Short Windows on Host Sub-Agents**: In host IDEs that do not share prefix caches across sub-agent instances, resetting every 3 chapters wastes static-prefix input. | **Valid (Medium)** | Make window size **runtime-adaptive**: **3-5 chapters** for shared-cache API orchestrators; **5-8 chapters (1 full unit)** for isolated host sub-agents. |
| **R3** | **Cheap L1 Extractor Omissions (GIGO)**: What if the low-cost extraction model misses a subtle plot-thread shift or ledger delta? | **Valid (High)** | Enforce **tri-source cross-verification**: L1 extraction + `ledger_engine.py` hard assertions + writer's 1-line high-risk tag. Clean passes auto-commit; any mismatch or high-risk tag wakes the L2 Orchestrator. |
| **R4** | **Regex Dialogue-Address Alert Fatigue**: Elliptical dialogue without explicit speaker tags causes high false-positive rates on address-form regexes, training reviewers to ignore alerts. | **Valid (High)** | Split into **two-tier exit codes**: near-zero-FP hard blocks (`exit 2`: spoilers, proximity bans, calendar/ledger errors) vs. cast-scoped 3-second soft hints (`exit 1`: address hints, relative time markers with exact `gap_days`). |
| **R5** | **Late Detection Inside a 5-Chapter Unit**: If a core mechanic breaks in Chapter 2 of a unit, Chapters 3-5 are drafted on a broken foundation before the unit review runs. | **Valid (High)** | Add **event-driven early triggers**: chapters tagged `[RULE_DEBUT]`, `[SECRET_SHIFT]`, `[CROSS_POV]`, or `[CLIMAX]` trigger immediate single-chapter cold review upon commit. |
| **R6** | **Single-Protagonist / Single-Genre Overfitting**: How does the engine handle multi-POV epics or mystery procedurals? | **Valid (Medium)** | Add optional `pov_thread` field to `events.jsonl` for per-thread context compilation and timeline tracking; decouple all genre thresholds into swappable `rules.json` templates. |

---

## 5. Round 3 External Cross-Agent Adversarial Audit (v3.1 -> v3.2)

An external cross-agent audit uncovered **2 genuine architectural blind spots (D23, D24)** and corrected **2 misclassified items** in v3.1's residual-risk list.

### 5.1 Major Architectural Upgrades (D23-D24)

| ID | v3.1 Architectural Blind Spot | v3.2 Structural Redesign | Cost Ledger & Payback (Author-Measured Methodology) | Quality & Operational Payoff |
| :---: | :--- | :--- | :--- | :--- |
| **D23** | **Same-Vendor Blind-Spot Overlap**: Clearing chat history does not remove shared pretraining priors, RLHF preferences, or narrative comfort zones within the same model family; assuming Model A will reliably catch Model A's subtle semantic/voice drift within 15k chars was overly optimistic. | Upgrade to **Cross-Vendor Adversarial Review**:<br>(1) Require `writer_model.vendor != reviewer_model.vendor` in `pipeline_config.json`;<br>(2) Strict deduped cadence: every 5 chapters + non-overlapping high-risk chapters (**8-9 calls per 100k volume**; ~42 at 500k; ~85 at 1M), banning V7 debates;<br>(3) Lean surgical input (~2.7k context + ~14k prose) and hard `<= 500` JSON output;<br>(4) Explicit degraded fallback mode (same-vendor reasoning model, documented at ~40%-50% isolation). | **~0% cache penalty** (82% of audit input is fresh prose; unit cadence exceeds cache TTL).<br>**Net volume budget delta vs. same-vendor cold review** (factoring price x tokenizer multiplier `k`):<br>- Symmetric (`k=0.9-1.15x`): **`-1.5% to +2.5%`**;<br>- Cheaper reviewer (`k=0.5-0.7x`): **`-4% to -7%`**;<br>- Pricier reviewer (`k=1.4-1.8x`): **`+6% to +11%`** (+55k-110k eq. chars/vol).<br>**Payback**: Preventing a single 10-15 ch undetected drift saves **120k-220k** eq. chars; net TCO turns negative over 500k-1M runs. | Turns the `<= 15k` drift-containment radius from wishful thinking into distribution-orthogonal engineering reality; also provides trustworthy independent backing for Tier B delegation. |
| **D24** | **Human Editor Bottleneck**: Assuming 24/7 synchronous editor availability at all 4 gates deadlocks overnight/away-from-keyboard runs, while naive skipping invites catastrophic runaway drift. | Implement **Tiered Gate Degradation + Safe Pause/Resume Engine (`tools/pipeline_gate.py` + `atomic_patch.py --dry-run`)**:<br>(1) **Tier A (Hard Stop)**: #1 contract, #2a series Ch 1, runtime `P0`, skeleton drift, 2-round failure, `unreviewed_chars > 100,000`, next-volume opening;<br>(2) **Tier B (Conditional Delegation in `semi_auto`)**: #2b & #3 pass only on genuine cross-vendor `PASS` + `high` confidence + `0 P0` + no drift -> append `async_review_queue.md`; any failure escalates to Tier A;<br>(3) **Tier B-Stage (#4)**: auto-runs replay + `--dry-run` `staged.diff` + volume brief -> soft pauses at `STAGED_VOL_END`;<br>(4) **4-Step Atomic Pause** (quarantine uncommitted draft, terminate writer immediately, SHA-256 checkpoint, `<= 500` decision card) + **3-Step SHA-256 Resume**. | **0 LLM tokens** for state machine, hashing, and decision card.<br>Terminating the writer on pause **eliminates stale-cache waste** upon resume; the 1-page decision card cuts human resume ramp-up from ~20 min to ~2 min. | Unlocks safe unattended single-volume cruising (bounded to `<= 100k` chars inside a signed skeleton) without sacrificing editor control. |

### 5.2 Honest Reclassification of Two Former v3.1 "Defects"

| Former v3.1 Item | Audit Diagnosis | v3.2 Reclassification | Engineering Adjustment (0 Extra Cost) |
| :--- | :--- | :--- | :--- |
| **Former #3: Unindexed multi-volume sensory motifs** | Recording 1-2 motif tags costs near-zero; calling an operational habit an "unsolvable architectural flaw" was padding. | **Removed from residual boundaries** -> moved to Architecture Guide Section 2.2 as a **lightweight tagging practice note**. | Added optional `"motifs": []` field to `events.jsonl` (~15 bytes/chapter) and indexed it in `canon_query.py` FTS5 for 0-token cross-volume recall. |
| **Former #4: 1-2 hour pre-production setup threshold** | For serious 500k-1M agents authors, upfront contracts are a core selling point rather than a defect; listing it as a flaw was defensive self-deprecation. | **Removed from residual boundaries** -> elevated to Architecture Guide intro as **explicit Positioning & Scope Boundaries**. | Clearly distinguishes target users (500k-1M pipeline builders) from non-target uses (short ad-hoc stories). |

---

## 6. Round 4 Internal Red-Team Hardening of v3.2 (R7-R9)

Stress-testing the newly added v3.2 mechanisms immediately exposed **3 operational risks**, all closed before release:

| ID | Red-Team Challenge Against v3.2 | Verdict | v3.2 Hardening Fix |
| :---: | :--- | :---: | :--- |
| **R7** | **Cross-Vendor Aesthetic Clash & Style Hijacking**: A literary-leaning reviewer auditing a brisk comedy or procedural might demand heavier tone; blind compliance causes tonal schizophrenia. | **Valid (High)** | Enforce three rules: (1) **Style Constitution First** in reviewer system prompt; (2) **Diagnose-Only** (no rewritten paragraphs); (3) **Orchestrator Final Arbitration** filtering cross-genre taste nitpicks. |
| **R8** | **Cross-Vendor API Outage / Rate-Limit Deadlock**: If Reviewer Model B drops mid-night, the pipeline either hangs in retries or silently skips review ("fake cross-vendor"). | **Valid (High)** | Add `fallback_reviewer_model` (3rd vendor) in `pipeline_config.json`; if all fail, explicitly tag `UNVERIFIED_CROSS_REVIEW`, allow at most `max_unverified_cross_units = 1` grace unit, then trip `PAUSE_ERROR`. |
| **R9** | **Dirty Working Tree & Out-of-Band Manual Edits Across Pause/Resume**: Leaving failed drafts in `chapters/` or resuming blindly after the human manually edited canon files breaks state integrity. | **Valid (High)** | `pipeline_gate.py pause` quarantines uncommitted drafts into `runtime/aborted/` and hashes `events.jsonl` + `world_rules.json` (SHA-256); `resume` aborts (`exit 2`) on hash mismatch until `replay` + `--ack-manual-edit`. |

---

## 7. Comprehensive Cost & Quality ROI Comparison (v2.0 -> v3.1 -> v3.2)

> **Author-Measured Benchmark Basis**: 2,800 Chinese characters/chapter, 100k chars/volume (34 chapters), writer input = `1.0x`, Prompt Cache read = `0.1x`, L1 extraction = `0.08x`, output/input weighting = `4.5x`. Treat as directional engineering baselines rather than universal billing guarantees.

| Dimension / Scale | SOP v2.0 | v3.1 (Same-Vendor Cold Review) | v3.2 (Cross-Vendor + Safe Semi-Auto) | Net Shift vs. v2.0 / v3.1 |
| :--- | :--- | :--- | :--- | :--- |
| **Effective Per-Chapter Context (100k scale)** | 22k-55k chars | 8k-16k chars | 8k-16k chars (O(1) pruned + cached) | **-55% to -70%** vs. v2.0 |
| **Effective Per-Chapter Context (1M scale)** | 40k-85k+ chars (collapse) | 10k-18k chars | 10k-18k chars (+ 0-token FTS5 `motifs`) | **-70%+** and stable vs. v2.0 |
| **Review Share of Volume Budget (100k/vol)** | 0% (paid later in rework) | ~14%-16% (same-vendor) | Symmetric **~14%-16%**; pricier **~20%-25%**; cheaper **~8%-11%** | **`-7% to +11%`** vs. v3.1 (near `0%` symmetric) |
| **Same-Family Semantic Blind-Spot Penetration** | Very weak (self-review) | Moderate (clean chat, same priors) | **Strong (cross-vendor orthogonal + constitution)** | Realizes `<= 15k` drift-containment radius |
| **Post-Volume & Mid-Volume Rework TCO Share** | 40%-60% (Vol 1: 238 fixes) | < 5%-8% (residual same-vendor drift risk) | **< 3%-5%** (early cross-vendor intercept + `--dry-run`) | **-85%+** rework vs. v2.0; **-20% to -40%** net total token cost vs. v2.0 |
| **Editor-Absent Semi-Auto Continuity** | Unsafe / unsupported | Deadlocked at 4 synchronous human gates | **Bounded `<= 100k` single-volume cruise + 0-token resume + 1-page card** | Upgrades from deadlock to bounded autonomy |
| **500k / 1M Engineering Feasibility** | Strained at 500k / fails at 1M | 500k full / 1M viable (editor always-on) | **500k full / 1M viable with per-volume semi-auto staging** | Complete closed-loop production architecture |

---

## 8. Final Audit: Four Honest Remaining Boundaries

After stripping padded items and accounting for the real tradeoffs introduced in v3.2, **4 irreducible equal-cost boundaries** remain:

1. **Ceiling of Breakthrough Literary Originality**: Cross-vendor auditing reliably lifts the industrial floor to ~82-90/100 (zero hard canon bugs, non-repetitive pacing, distinct voices, clean multi-volume payoff), but paradigm-shifting originality and emotional genius remain bounded by human direction and frontier model capability.
2. **Ultra-Dense Concurrent Networked Epics (`>= 5` Tightly-Coupled Interacting POV Timelines)**: Flat `events.jsonl` + `pov_thread` handles ~95% of commercial long-form fiction (single-lead, dual/triple-POV, volume-sharded ensembles), whereas extreme web-like concurrent causality requires external DAG dependency modeling rather than bloating the default schema.
3. **Cross-Vendor Orchestration Dependency & Shared LLM Biases**: Full-strength isolation requires API access to `>= 2` model vendors (single-vendor reasoning fallback cuts isolation roughly in half). Even distinct vendors still share certain universal LLM tendencies (e.g., polite symmetry) and can trigger occasional aesthetic friction requiring orchestrator arbitration; stacking a 3rd judge in a debate loop would violate V7 cost constraints.
4. **Subjective Creative-Taste Risk Within One Semi-Auto Volume**: Under `semi_auto`, cross-vendor review blocks rule violations, logic breaks, and skeleton drift, but cannot guarantee that every compliant plot turn matches the human editor's personal aesthetic preference. Bounding unattended runs at `max_unreviewed_chars = 100,000`, forbidding automatic next-volume opening, and emitting `async_review_queue.md` every 5 chapters caps worst-case subjective rework to at most one signed volume skeleton.
