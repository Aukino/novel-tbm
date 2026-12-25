# Minimal Runnable Example (`Port Halcyon` Synthetic Fixture)

This directory is a completely synthetic, neutral English fixture demonstrating how all six Novel TBM v3.2 tools work together with zero third-party dependencies.

Run all commands below from the **repository root** (`novel-tbm/`):

```bash
# 1. Event-Sourcing replay -> generates examples/minimal-project/canon/state.json
python tools/ledger_engine.py --canon-dir examples/minimal-project/canon replay

# 2. Check stale plot threads (simulate Volume 3 closeout; detects untouched Vol 1 threads)
python tools/ledger_engine.py --canon-dir examples/minimal-project/canon threads-gc --current-vol 3

# 3. Compile a continuity anchor card for Chapter 3
python tools/ledger_engine.py --canon-dir examples/minimal-project/canon compile-anchor \
  --vol 1 --ch 3 --date 2028-10-06 --cast char_elena char_marcus

# 4. Run 0-token prose lint (human-readable & JSON)
python tools/check_prose.py examples/minimal-project/chapters/vol01 \
  --rules examples/minimal-project/canon/rules.json

# 5. Run 0-token canon & spoiler firewall lint
# Note: ch002 intentionally contains a soft address hint and a proximity-ban test line
# so you can inspect both exit codes and dry-run patching.
python tools/canon_lint.py examples/minimal-project/chapters/vol01 \
  --vol 1 --cast char_elena char_marcus --gap-days 2 \
  --rules examples/minimal-project/canon/rules.json

# 6. Build and query the 0-token SQLite FTS5 cold-layer index (long motif + short <3 char fallback)
python tools/canon_query.py --db examples/minimal-project/canon/fts_index.sqlite build \
  --events examples/minimal-project/canon/events.jsonl \
  --chapters examples/minimal-project/chapters
python tools/canon_query.py --db examples/minimal-project/canon/fts_index.sqlite search "copper salt"
python tools/canon_query.py --db examples/minimal-project/canon/fts_index.sqlite search "T7"

# 7. Dry-run an atomic patch (zero edits to chapters; writes staged.diff)
python tools/atomic_patch.py examples/minimal-project/sample_patch_plan.json \
  --backup-dir examples/minimal-project/backups/dry_run_demo \
  --rules examples/minimal-project/canon/rules.json --dry-run

# 8. Evaluate a Tier B gate (cross-vendor PASS -> exit 1 async queue; same-vendor -> exit 2 pause)
python tools/pipeline_gate.py \
  --runtime-dir examples/minimal-project/runtime \
  --canon-dir examples/minimal-project/canon \
  eval --config examples/minimal-project/canon/pipeline_config.json \
  --gate G2B_RULE_DEBUT --vol 1 --ch 2 --added-chars 1800 \
  --reviewer-vendor openai --cross-verdict PASS --confidence high \
  --summary "Relay overclock thermal limits verified against world_rules.json"

# 9. Test atomic pause (writes checkpoint + 1-page HANDOFF_DECISION_CARD.md) and SHA-256 resume
python tools/pipeline_gate.py \
  --runtime-dir examples/minimal-project/runtime \
  --canon-dir examples/minimal-project/canon \
  pause --status STAGED_VOL_END --gate G4_VOL_END --vol 1 --ch 2 \
  --reason "Volume 1 dry-run staged.diff ready for human sign-off" \
  --evidence "1 proximity fix staged in backups/dry_run_demo/staged.diff" \
  --option "Approve staged.diff and apply atomic patch" \
  --option "Revise Chapter 2 beat before closing volume"

python tools/pipeline_gate.py \
  --runtime-dir examples/minimal-project/runtime \
  --canon-dir examples/minimal-project/canon \
  resume --choice A --note "Approved; proceed to next chapter"
```
