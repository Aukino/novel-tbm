#!/usr/bin/env python3
"""0-token tiered gate evaluator and safe pause/resume state machine.

Subcommands:
  eval    Evaluate gate tier, cross-vendor verification, and unattended character cap
  pause   Persist atomic checkpoint (with canon SHA-256 hashes) and 1-page decision card
  resume  Verify canon integrity, log human decision, reset unattended counter, and resume

Exit codes for eval:
  0 = PROCEED silently
  1 = PROCEED_ASYNC_DIGEST (Tier B delegated or 1-unit cross-vendor grace; logged to async queue)
  2 = PAUSE required (Tier A, P0 block, skeleton drift, cap exceeded, or Gate #4 staged soft pause)
"""

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

HARD_STOP_GATES = {"G1_CONTRACT", "G2A_CH1_TONE", "RUNTIME_P0", "OPEN_NEXT_VOL"}


def sha256_opt(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else "MISSING"


def atomic_write(p: Path, text: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, p)


def load_state(state_path: Path) -> dict:
    if state_path.exists():
        return json.loads(state_path.read_text(encoding="utf-8"))
    return {
        "status": "RUNNING",
        "last_committed_vol": 1,
        "last_committed_ch": 0,
        "unreviewed_chars_since_human": 0,
        "unverified_cross_units": 0,
    }


def cmd_eval(args: argparse.Namespace) -> int:
    runtime_dir: Path = args.runtime_dir
    state_path = runtime_dir / "pipeline_state.json"
    async_queue_path = runtime_dir / "async_review_queue.md"

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    st = load_state(state_path)
    mode = cfg.get("autonomy_mode", "semi_auto")
    cap = int(cfg.get("max_unreviewed_chars", 100000))
    new_unrev = st.get("unreviewed_chars_since_human", 0) + args.added_chars
    writer_vendor = cfg.get("writer_model", {}).get("vendor", "")
    is_cross_vendor = bool(args.reviewer_vendor and args.reviewer_vendor != writer_vendor)

    decision, reason, exit_code = "PROCEED", "Routine pass", 0

    if mode == "supervised" and args.gate != "UNIT_ROUTINE":
        decision = "PAUSE_WAIT_HUMAN"
        reason = f"Supervised mode requires human approval at gate {args.gate}"
        exit_code = 2
    elif args.gate in HARD_STOP_GATES:
        decision = "PAUSE_WAIT_HUMAN"
        reason = f"Tier A hard-stop gate {args.gate} cannot be delegated to AI"
        exit_code = 2
    elif args.gate == "G4_VOL_END":
        decision = "STAGED_VOL_END"
        reason = "Volume-end staging complete; awaiting human sign-off on diff and next-volume authorization"
        exit_code = 2
    elif args.p0_count > 0 or args.cross_verdict == "PAUSE_ESCALATE" or args.skeleton_drift:
        decision = "PAUSE_WAIT_HUMAN"
        reason = "Cross-vendor P0 block or volume-skeleton drift escalated to Tier A pause"
        exit_code = 2
    elif new_unrev > cap:
        decision = "PAUSE_WAIT_HUMAN"
        reason = f"Unreviewed volume ({new_unrev:,}) exceeded safety cap ({cap:,})"
        exit_code = 2
    elif args.cross_verdict == "UNAVAILABLE":
        unver = st.get("unverified_cross_units", 0) + 1
        max_grace = int(cfg.get("max_unverified_cross_units", 1))
        if unver > max_grace:
            decision = "PAUSE_ERROR"
            reason = f"Cross-vendor reviewer unavailable beyond grace limit ({max_grace} unit)"
            exit_code = 2
        else:
            st["unverified_cross_units"] = unver
            decision = "PROCEED_ASYNC_DIGEST"
            reason = "Cross-vendor reviewer unavailable (grace unit 1); flagged UNVERIFIED_CROSS_REVIEW"
            exit_code = 1
    elif args.gate in {"G2B_RULE_DEBUT", "G3_MID_VOL"}:
        # Tier B conditional delegation requires genuine cross-vendor + PASS + high confidence
        if is_cross_vendor and args.cross_verdict == "PASS" and args.confidence == "high":
            st["unverified_cross_units"] = 0
            decision = "PROCEED_ASYNC_DIGEST"
            reason = (
                f"Cross-vendor ({args.reviewer_vendor}) high-confidence PASS; "
                "Tier B conditionally passed and queued for async review"
            )
            exit_code = 1
        else:
            decision = "PAUSE_WAIT_HUMAN"
            reason = (
                f"Tier B gate {args.gate} did not meet cross-vendor high-confidence PASS; "
                "escalated to human pause"
            )
            exit_code = 2
    else:
        st["unverified_cross_units"] = 0

    st["unreviewed_chars_since_human"] = new_unrev
    atomic_write(state_path, json.dumps(st, ensure_ascii=False, indent=2) + "\n")

    if exit_code == 1:
        async_queue_path.parent.mkdir(parents=True, exist_ok=True)
        stamp = dt.datetime.now().strftime("%m-%d %H:%M")
        with async_queue_path.open("a", encoding="utf-8") as f:
            f.write(f"- [{stamp}] `{args.gate}` V{args.vol}C{args.ch} ({reason}): {args.summary}\n")

    print(
        json.dumps(
            {
                "decision": decision,
                "reason": reason,
                "is_cross_vendor": is_cross_vendor,
                "unreviewed_chars": new_unrev,
                "cap": cap,
            },
            ensure_ascii=False,
        )
    )
    return exit_code


def cmd_pause(args: argparse.Namespace) -> int:
    runtime_dir: Path = args.runtime_dir
    canon_dir: Path = args.canon_dir
    state_path = runtime_dir / "pipeline_state.json"
    card_path = runtime_dir / "HANDOFF_DECISION_CARD.md"

    # Optionally quarantine an uncommitted draft out of chapters/ into runtime/aborted/
    quarantined = None
    if args.abort_draft and args.abort_draft.exists():
        aborted_dir = runtime_dir / "aborted"
        aborted_dir.mkdir(parents=True, exist_ok=True)
        dst = aborted_dir / args.abort_draft.name
        shutil.move(str(args.abort_draft), str(dst))
        quarantined = dst.as_posix()

    st = load_state(state_path)
    st.update(
        {
            "status": args.status,
            "paused_at": dt.datetime.now().isoformat(timespec="seconds"),
            "blocked_gate": args.gate,
            "reason": args.reason,
            "last_committed_vol": args.vol,
            "last_committed_ch": args.ch,
            "events_sha256": sha256_opt(canon_dir / "events.jsonl"),
            "world_rules_sha256": sha256_opt(canon_dir / "world_rules.json"),
            "options": args.option,
        }
    )
    if quarantined:
        st["quarantined_draft"] = quarantined

    atomic_write(state_path, json.dumps(st, ensure_ascii=False, indent=2) + "\n")

    opts_md = (
        "\n".join(f"- **{chr(65 + i)}**: {opt}" for i, opt in enumerate(args.option))
        or "- **A**: Approve and continue\n- **B**: Request targeted local revision"
    )
    fence = "`" * 3
    card = "\n".join(
        [
            f"# Handoff Decision Card ({args.status} | {args.gate})",
            (
                f"- **Checkpoint**: Volume {args.vol}, Chapter {args.ch} committed "
                f"(unreviewed volume: {st.get('unreviewed_chars_since_human', 0):,}; "
                "writer session terminated to avoid stale-cache waste)"
            ),
            f"- **Pause Reason**: {args.reason}",
            f"- **Key Evidence**: {args.evidence[:240]}",
            "## Options",
            opts_md,
            "## One-Line Resume Command",
            f"{fence}bash",
            'python tools/pipeline_gate.py resume --choice A --note "Your directive for the next unit"',
            fence,
        ]
    )
    atomic_write(card_path, card + "\n")
    print(f"[PAUSED] Checkpoint written: {state_path.as_posix()}; decision card: {card_path.as_posix()}")
    return 0


def cmd_resume(args: argparse.Namespace) -> int:
    runtime_dir: Path = args.runtime_dir
    canon_dir: Path = args.canon_dir
    state_path = runtime_dir / "pipeline_state.json"
    decision_log_path = runtime_dir / "decision_log.jsonl"

    if not state_path.exists():
        print(f"[ERR] State file not found: {state_path.as_posix()}")
        return 2

    st = load_state(state_path)
    cur_ev = sha256_opt(canon_dir / "events.jsonl")
    cur_wr = sha256_opt(canon_dir / "world_rules.json")
    tampered = (cur_ev != st.get("events_sha256")) or (cur_wr != st.get("world_rules_sha256"))
    if tampered and not args.ack_manual_edit:
        print(
            "[ABORT] Manual edit detected in events.jsonl or world_rules.json while paused. "
            "Run `python tools/ledger_engine.py replay` to reconcile state, then re-run resume with --ack-manual-edit."
        )
        return 2

    rec = {
        "ts": dt.datetime.now().isoformat(timespec="seconds"),
        "gate": st.get("blocked_gate"),
        "choice": args.choice,
        "note": args.note,
        "manual_edit_acked": tampered,
    }
    decision_log_path.parent.mkdir(parents=True, exist_ok=True)
    with decision_log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    st.update(
        {
            "status": "RUNNING",
            "unreviewed_chars_since_human": 0,
            "unverified_cross_units": 0,
            "last_human_decision": rec,
            "resumed_at": rec["ts"],
        }
    )
    atomic_write(state_path, json.dumps(st, ensure_ascii=False, indent=2) + "\n")
    print(
        json.dumps(
            {
                "status": "RUNNING",
                "next_vol": st["last_committed_vol"],
                "next_ch": st["last_committed_ch"] + 1,
                "injected_rx": args.note,
            },
            ensure_ascii=False,
        )
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="0-token tiered gate evaluator and pause/resume engine.")
    ap.add_argument("--runtime-dir", type=Path, default=Path("runtime"), help="Runtime state directory")
    ap.add_argument("--canon-dir", type=Path, default=Path("canon"), help="Canon directory for hash checks")
    sub = ap.add_subparsers(dest="cmd", required=True)

    pe = sub.add_parser("eval", help="Evaluate gate decision")
    pe.add_argument("--config", type=Path, default=Path("canon/pipeline_config.json"))
    pe.add_argument("--gate", required=True)
    pe.add_argument("--vol", type=int, required=True)
    pe.add_argument("--ch", type=int, required=True)
    pe.add_argument("--added-chars", type=int, default=0)
    pe.add_argument("--reviewer-vendor", default="")
    pe.add_argument(
        "--cross-verdict",
        default="PASS",
        choices=["PASS", "PATCH_LOCAL", "PAUSE_ESCALATE", "UNAVAILABLE"],
    )
    pe.add_argument("--confidence", default="high", choices=["high", "medium", "low"])
    pe.add_argument("--p0-count", type=int, default=0)
    pe.add_argument("--skeleton-drift", action="store_true")
    pe.add_argument("--summary", default="")

    pp = sub.add_parser("pause", help="Persist atomic pause checkpoint and decision card")
    pp.add_argument(
        "--status",
        default="PAUSED_WAIT_HUMAN",
        choices=["PAUSED_WAIT_HUMAN", "STAGED_VOL_END", "PAUSED_ERROR"],
    )
    pp.add_argument("--gate", required=True)
    pp.add_argument("--vol", type=int, required=True)
    pp.add_argument("--ch", type=int, required=True)
    pp.add_argument("--reason", required=True)
    pp.add_argument("--evidence", default="See cross-vendor review report")
    pp.add_argument("--option", action="append", default=[])
    pp.add_argument("--abort-draft", type=Path, default=None, help="Optional uncommitted draft to move into runtime/aborted/")

    pr = sub.add_parser("resume", help="Verify canon hashes and resume pipeline")
    pr.add_argument("--choice", required=True)
    pr.add_argument("--note", default="")
    pr.add_argument("--ack-manual-edit", action="store_true")

    args = ap.parse_args()
    return {"eval": cmd_eval, "pause": cmd_pause, "resume": cmd_resume}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
