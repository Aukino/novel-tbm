#!/usr/bin/env python3
"""0-token canon and spoiler firewall linter.

Exit codes:
  0 = pass
  1 = soft review hints (3-second human/orchestrator check)
  2 = hard canon block (near-zero false positive)
"""

import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_REL_TIME_PATTERN = (
    r"\b(?:yesterday|last night|two days ago|the other day|this morning|tonight|tomorrow)\b"
)
QUOTE_RE = re.compile(r'(?:"([^"]*)"|\u201c([^\u201d]*)\u201d)')


def lint_chapter(
    path: Path,
    rules: dict,
    vol: int,
    ch: int,
    cast: list[str],
    gap_days: int | None,
) -> dict:
    lines = path.read_text(encoding="utf-8").splitlines()
    hard_blocks: list[dict] = []
    soft_hints: list[dict] = []

    rel_time_re = re.compile(
        rules.get("relative_time_pattern", DEFAULT_REL_TIME_PATTERN),
        re.IGNORECASE,
    )

    active_spoilers = [
        s
        for s in rules.get("spoiler_firewall", [])
        if (vol, ch) < (s["unlock_vol"], s["unlock_ch"])
    ]

    for idx, line in enumerate(lines, 1):
        if line.startswith(("#", ">")):
            continue

        # 1. Spoiler firewall (hard block, near-zero false positive)
        for sp in active_spoilers:
            if re.search(re.escape(sp["term"]), line, re.IGNORECASE):
                hard_blocks.append(
                    {
                        "type": "SPOILER",
                        "line": idx,
                        "term": sp["term"],
                        "unlock": f"V{sp['unlock_vol']}C{sp['unlock_ch']}",
                        "snippet": line.strip()[:72],
                    }
                )

        # 2. Entity / location proximity bans (hard block)
        for pb in rules.get("proximity_bans", []):
            window = int(pb.get("window", 60))
            for am in re.finditer(pb["anchor"], line, re.IGNORECASE):
                lo = max(0, am.start() - window)
                hi = min(len(line), am.end() + window)
                seg = line[lo:hi]
                if re.search(pb["forbidden"], seg, re.IGNORECASE):
                    hard_blocks.append(
                        {
                            "type": "PROXIMITY_BAN",
                            "line": idx,
                            "forbidden": pb["forbidden"],
                            "canonical": pb["canonical"],
                            "snippet": seg.strip()[:72],
                        }
                    )

        # 3. Cast-scoped address-form watch (soft hint only to prevent alert fatigue)
        for aw in rules.get("address_watch", []):
            if not cast or aw["present_char"] in cast:
                for q1, q2 in QUOTE_RE.findall(line):
                    quote_text = q1 or q2
                    if re.search(aw["suspect_in_quote"], quote_text, re.IGNORECASE):
                        soft_hints.append(
                            {
                                "type": "ADDRESS_CHECK",
                                "line": idx,
                                "hint": aw["hint"],
                                "quote": quote_text[:64],
                            }
                        )

        # 4. Relative time marker paired with exact elapsed days (soft hint)
        for tm in rel_time_re.finditer(line):
            soft_hints.append(
                {
                    "type": "REL_TIME",
                    "line": idx,
                    "word": tm.group(0),
                    "gap_days_from_prev": gap_days,
                    "snippet": line.strip()[:64],
                }
            )

    return {
        "file": path.name,
        "vol": vol,
        "ch": ch,
        "hard_blocks": hard_blocks,
        "soft_hints": soft_hints,
    }


def main() -> int:
    ap = argparse.ArgumentParser(
        description="0-token canon consistency and spoiler firewall linter."
    )
    ap.add_argument("target", type=Path, help="Single chapter .md file or volume directory")
    ap.add_argument("--vol", type=int, required=True, help="Volume number")
    ap.add_argument(
        "--ch",
        type=int,
        default=0,
        help="Chapter number (auto-parsed from filename in directory mode when 0)",
    )
    ap.add_argument("--cast", nargs="*", default=[], help="Character IDs present in this chapter")
    ap.add_argument("--gap-days", type=int, default=None, help="Elapsed calendar days since prior chapter")
    ap.add_argument("--rules", type=Path, default=Path("canon/rules.json"), help="Path to rules.json")
    ap.add_argument("--json", action="store_true", dest="as_json", help="Emit structured JSON")
    args = ap.parse_args()

    rules = json.loads(args.rules.read_text(encoding="utf-8"))
    files = sorted(args.target.glob("*.md")) if args.target.is_dir() else [args.target]

    results = []
    for f in files:
        ch_num = args.ch
        if ch_num == 0:
            m = re.search(r"(?:ch|chapter)[_-]?(\d+)", f.name, re.IGNORECASE)
            ch_num = int(m.group(1)) if m else 9999
        results.append(lint_chapter(f, rules, args.vol, ch_num, args.cast, args.gap_days))

    has_hard = any(r["hard_blocks"] for r in results)
    has_soft = any(r["soft_hints"] for r in results)

    if args.as_json:
        print(json.dumps(results[0] if len(results) == 1 else results, ensure_ascii=False, indent=2))
    else:
        for res in results:
            if res["hard_blocks"] or res["soft_hints"] or len(results) == 1:
                print(
                    f"=== Canon Lint: {res['file']} "
                    f"(hard_blocks={len(res['hard_blocks'])}, soft_hints={len(res['soft_hints'])}) ==="
                )
                for h in res["hard_blocks"]:
                    print("  [BLOCK]", h)
                for s in res["soft_hints"][:12]:
                    print("  [HINT] ", s)

    return 2 if has_hard else (1 if has_soft else 0)


if __name__ == "__main__":
    sys.exit(main())
