#!/usr/bin/env python3
"""Event-Sourcing state engine for long-form fiction pipelines.

Subcommands:
  replay          Deterministically rebuild canon/state.json from genesis.json + events.jsonl
  threads-gc      List stale unresolved plot threads untouched for >= 2 volumes
  compile-anchor  Compile a zero-hallucination pre-chapter anchor card (calendar, ledger, cast, spoilers)
"""

import argparse
import copy
import datetime as dt
import json
import sys
from pathlib import Path

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def load_events(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def replay(genesis: dict, events: list[dict]) -> tuple[dict, list[str]]:
    state = copy.deepcopy(genesis)
    state.setdefault("ledger", {"cash": 0.0, "points": 0})
    state.setdefault("items", {})
    state.setdefault("threads", {})
    state.setdefault("characters", {})
    state.setdefault("thread_dates", {})

    errors: list[str] = []
    prev_main_date: dt.date | None = None

    for ev in events:
        ch, vol = ev["ch"], ev["vol"]
        pov = ev.get("pov_thread", "main")
        try:
            cur_date = dt.date.fromisoformat(ev["date"])
        except ValueError:
            errors.append(f"Ch{ch}: invalid ISO date {ev['date']!r}")
            continue

        # Monotonic date check per main timeline (non-main POV threads may run concurrently)
        if pov == "main":
            if prev_main_date and cur_date < prev_main_date:
                errors.append(f"Ch{ch}: main timeline moved backward ({ev['date']} < {prev_main_date.isoformat()})")
            prev_main_date = cur_date
        state["thread_dates"][pov] = ev["date"]

        # Exact numeric ledger accumulation (2-decimal rounding to prevent float drift)
        for k, delta in ev.get("ledger_delta", {}).items():
            state["ledger"][k] = round(state["ledger"].get(k, 0) + delta, 2)
            if k == "cash" and state["ledger"][k] < 0:
                errors.append(f"Ch{ch}: negative cash balance ({state['ledger'][k]})")

        # Departed / deceased character appearance check
        for cid in ev.get("cast", []):
            char_rec = state["characters"].get(cid)
            if char_rec and char_rec.get("status") in {"dead", "permanently_departed"}:
                errors.append(f"Ch{ch}: departed/deceased character {cid} appeared in cast")

        # Single-owner item lifecycle check
        for it in ev.get("items_delta", []):
            iid, op = it["item"], it["op"]
            if op in {"acquire", "transfer", "reveal"}:
                if iid in state["items"] and state["items"][iid].get("owner") == "consumed":
                    errors.append(f"Ch{ch}: consumed item {iid} cannot be re-transferred ({op})")
                state["items"][iid] = {
                    "owner": it["owner"],
                    "last_ch": ch,
                    "note": it.get("note", ""),
                }
            elif op == "consume":
                if iid not in state["items"]:
                    errors.append(f"Ch{ch}: attempted to consume unregistered item {iid}")
                else:
                    state["items"][iid]["owner"] = "consumed"
                    state["items"][iid]["last_ch"] = ch

        # Plot thread state machine
        for th in ev.get("threads_delta", []):
            tid = th["id"]
            rec = state["threads"].setdefault(tid, {"planted_vol": vol, "planted_ch": ch})
            rec.update(
                {
                    "status": th["status"],
                    "last_vol": vol,
                    "last_ch": ch,
                    "note": th.get("note", ""),
                }
            )

        state["last_ch"] = ch
        state["last_vol"] = vol
        state["last_date"] = ev["date"]
        state["last_ending_hook"] = ev.get("ending_hook", "")

    # Auto-compute character ages from latest calendar year
    if state.get("last_date"):
        cur_year = dt.date.fromisoformat(state["last_date"]).year
        for char_rec in state["characters"].values():
            if "birth_year" in char_rec:
                char_rec["computed_age"] = cur_year - char_rec["birth_year"]

    return state, errors


def compile_anchor_card(
    state: dict,
    rules: dict,
    next_vol: int,
    next_ch: int,
    next_date_str: str,
    cast: list[str],
    pov_thread: str = "main",
) -> str:
    d = dt.date.fromisoformat(next_date_str)
    wd = WEEKDAYS[d.weekday()]

    ref_date = state.get("thread_dates", {}).get(pov_thread) or state.get("last_date")
    gap_str = "Opening chapter"
    if ref_date:
        gap = (d - dt.date.fromisoformat(ref_date)).days
        gap_str = f"{gap} day(s) since previous chapter"
        if gap >= 2:
            gap_str += ' (WARNING: do NOT refer to prior chapter events as "yesterday")'

    active_spoilers = [
        s["term"]
        for s in rules.get("spoiler_firewall", [])
        if (next_vol, next_ch) < (s["unlock_vol"], s["unlock_ch"])
    ]

    cast_lines: list[str] = []
    for cid in cast:
        c = state["characters"].get(cid, {})
        owned = [
            f"{k} ({v.get('note', '')})" if v.get("note") else k
            for k, v in state["items"].items()
            if v.get("owner") == cid
        ]
        cast_lines.append(
            f"  - {c.get('name', cid)} (age={c.get('computed_age', '?')}, "
            f"knows={c.get('knows', 'unknown')}): items=[{', '.join(owned[:4]) or 'standard'}]"
        )

    return "\n".join(
        [
            f"[Chapter {next_ch} Auto-Compiled Continuity Anchor Card]",
            f"- Calendar: {next_date_str} ({wd}) | {gap_str} | pov_thread={pov_thread}",
            f"- Background Ledger: {json.dumps(state['ledger'], ensure_ascii=False)} (internal tracking only; avoid dumping raw accounting prose unless plot-relevant)",
            "- Active Cast Knowledge & Possessions:",
            *(cast_lines or ["  - (no cast IDs specified)"]),
            f"- Active Spoiler Bans: {', '.join(active_spoilers) or 'none'}",
            f"- Previous Chapter Hook: {state.get('last_ending_hook') or 'none'}",
        ]
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="Event-Sourcing state engine for Novel TBM.")
    ap.add_argument("--canon-dir", type=Path, default=Path("canon"), help="Directory containing genesis.json, events.jsonl, rules.json")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("replay", help="Replay genesis.json + events.jsonl into state.json")

    p_gc = sub.add_parser("threads-gc", help="Detect stale unresolved plot threads")
    p_gc.add_argument("--current-vol", type=int, required=True)
    p_gc.add_argument("--stale-gap", type=int, default=2, help="Volume gap threshold (default: 2)")

    p_ctx = sub.add_parser("compile-anchor", help="Compile next-chapter continuity anchor card")
    p_ctx.add_argument("--vol", type=int, required=True)
    p_ctx.add_argument("--ch", type=int, required=True)
    p_ctx.add_argument("--date", required=True, help="ISO date YYYY-MM-DD")
    p_ctx.add_argument("--cast", nargs="*", default=[])
    p_ctx.add_argument("--pov-thread", default="main")

    args = ap.parse_args()
    canon_dir: Path = args.canon_dir
    genesis = json.loads((canon_dir / "genesis.json").read_text(encoding="utf-8"))
    events = load_events(canon_dir / "events.jsonl")
    state, errors = replay(genesis, events)

    if args.cmd == "replay":
        (canon_dir / "state.json").write_text(
            json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"Replay complete: {len(events)} chapter(s), {len(errors)} hard error(s)")
        for e in errors:
            print("  [ERR]", e)
        return 2 if errors else 0

    if args.cmd == "threads-gc":
        stale = {
            k: v
            for k, v in state["threads"].items()
            if v["status"] not in {"resolved", "retired"}
            and args.current_vol - v["last_vol"] >= args.stale_gap
        }
        print(json.dumps({"stale_threads": stale}, ensure_ascii=False, indent=2))
        return 1 if stale else 0

    if args.cmd == "compile-anchor":
        rules = json.loads((canon_dir / "rules.json").read_text(encoding="utf-8"))
        print(
            compile_anchor_card(
                state,
                rules,
                args.vol,
                args.ch,
                args.date,
                args.cast,
                args.pov_thread,
            )
        )
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
