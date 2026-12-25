#!/usr/bin/env python3
"""0-token prose quality linter and dynamic n-gram tic miner.

Designed as a signal-only guard (never auto-rewrites prose).
Supports single chapter .md files or volume directories, plus --json output.
Exit codes:
  0 = pass
  1 = review flags raised (human or orchestrator judgment)
  2 = hard formatting error (blocking)
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

DATE_OPEN_RE = re.compile(
    r"^\s*(?:(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2}\b"
    r"|(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b"
    r"|\d{4}-\d{2}-\d{2}\b)",
    re.IGNORECASE,
)
WORD_RE = re.compile(r"[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*")
NON_WS_RE = re.compile(r"\S")

DEFAULT_STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "if", "then", "that", "this",
    "these", "those", "in", "on", "at", "to", "for", "of", "with", "by",
    "from", "as", "into", "out", "up", "down", "over", "under", "about",
    "is", "are", "was", "were", "be", "been", "being", "have", "has", "had",
    "do", "does", "did", "not", "no", "so", "it", "its", "he", "him", "his",
    "she", "her", "hers", "they", "them", "their", "we", "us", "our", "you",
    "your", "i", "me", "my", "there", "here", "when", "where", "what", "who",
    "which", "just", "only", "very", "too", "than", "back", "still", "like",
    "said", "would", "could", "should", "all", "one", "two",
}


def split_dialogue_narration(lines: list[str]) -> tuple[str, str]:
    """State-machine splitter for dialogue vs. narration.

    Correctly handles multi-paragraph speeches where an opening quotation mark
    continues into the next paragraph without a closing quote on the prior line.
    Supports both straight double quotes (") and curly quotes (\u201c / \u201d).
    """
    dial: list[str] = []
    narr: list[str] = []
    in_quote = False
    open_chars = {'"', "\u201c"}
    close_chars = {'"', "\u201d"}

    for line in lines:
        s = line.strip()
        if not s or s.startswith(("#", ">")):
            continue
        if in_quote and s[0] not in open_chars:
            in_quote = False
        for ch in s:
            if ch == "\u201c":
                in_quote = True
            elif ch == "\u201d":
                in_quote = False
            elif ch == '"':
                in_quote = not in_quote
            else:
                (dial if in_quote else narr).append(ch)
        (dial if in_quote else narr).append("\n")

    return "".join(dial), "".join(narr)


def find_hits(
    lines: list[str],
    pat: re.Pattern[str],
    whitelist: set[str] | None = None,
) -> list[dict]:
    hits: list[dict] = []
    wl_lower = {w.lower() for w in whitelist} if whitelist else set()
    for idx, line in enumerate(lines, 1):
        if line.startswith(("#", ">")):
            continue
        for m in pat.finditer(line):
            w = m.group(0)
            if wl_lower and w.lower() in wl_lower:
                continue
            start = max(0, m.start() - 24)
            end = min(len(line), m.end() + 28)
            prefix = "..." if start else ""
            suffix = "..." if end < len(line) else ""
            snip = prefix + line[start:end].strip() + suffix
            hits.append({"line": idx, "match": w, "snippet": snip})
    return hits


def mine_word_ngrams(
    body: str,
    min_len: int,
    max_len: int,
    min_count: int,
    static_keys: set[str],
    stopwords: set[str],
) -> dict[str, int]:
    """0-token dynamic miner for recurring unregistered multi-word phrases."""
    counts: Counter[str] = Counter()
    static_lower = {k.lower() for k in static_keys}

    for para in body.splitlines():
        tokens = [t.lower() for t in WORD_RE.findall(para)]
        tlen = len(tokens)
        for n in range(min_len, min(max_len, tlen) + 1):
            for i in range(tlen - n + 1):
                span = tokens[i : i + n]
                if all(tok in stopwords for tok in span):
                    continue
                if span[0] in stopwords and span[-1] in stopwords:
                    continue
                gram = " ".join(span)
                if gram not in static_lower:
                    counts[gram] += 1

    candidates = [(g, c) for g, c in counts.items() if c >= min_count]
    candidates.sort(key=lambda x: (-len(x[0].split()), -x[1], x[0]))
    kept: dict[str, int] = {}
    for g, c in candidates:
        if any(g in longer and c <= kept[longer] + 1 for longer in kept):
            continue
        kept[g] = c
    return dict(sorted(kept.items(), key=lambda x: (-x[1], x[0]))[:12])


def mine_char_ngrams(
    body: str,
    min_len: int,
    max_len: int,
    min_count: int,
    static_keys: set[str],
    stopwords: set[str],
) -> dict[str, int]:
    """Optional character-level n-gram mode for non-space-delimited scripts."""
    counts: Counter[str] = Counter()
    for seg in re.findall(r"[^\W\d_]{2,}", body):
        slen = len(seg)
        for n in range(min_len, min(max_len, slen) + 1):
            for i in range(slen - n + 1):
                gram = seg[i : i + n]
                if gram not in stopwords and gram not in static_keys:
                    counts[gram] += 1
    candidates = [(g, c) for g, c in counts.items() if c >= min_count]
    candidates.sort(key=lambda x: (-len(x[0]), -x[1], x[0]))
    kept: dict[str, int] = {}
    for g, c in candidates:
        if any(g in longer and c <= kept[longer] + 1 for longer in kept):
            continue
        kept[g] = c
    return dict(sorted(kept.items(), key=lambda x: (-x[1], x[0]))[:12])


def mine_ngrams(
    body: str,
    ng_cfg: dict,
    min_count: int,
    static_keys: set[str],
    stopwords: set[str],
) -> dict[str, int]:
    mode = ng_cfg.get("mode", "word")
    min_len = int(ng_cfg.get("min_len", 2))
    max_len = int(ng_cfg.get("max_len", 4))
    if mode == "char":
        return mine_char_ngrams(body, min_len, max_len, min_count, static_keys, stopwords)
    return mine_word_ngrams(body, min_len, max_len, min_count, static_keys, stopwords)


def analyze_file(path: Path, rules: dict) -> dict:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    body_lines = [l for l in lines if not l.startswith(("#", ">"))]
    body = "\n".join(body_lines)
    first_para = next((l.strip() for l in body_lines if l.strip()), "")

    unit = rules.get("target_unit", "words")
    word_count = len(WORD_RE.findall(body))
    char_count = len(NON_WS_RE.findall(body))
    length_metric = word_count if unit == "words" else char_count

    prefix_hits: list[dict] = []
    prefix_pat = rules.get("banned_prefix_pattern")
    if prefix_pat:
        prefix_hits = find_hits(
            lines,
            re.compile(prefix_pat, re.IGNORECASE),
            set(rules.get("prefix_whitelist", [])),
        )

    cliche_hits: dict[str, list[dict]] = {}
    for label, pat_str in rules.get("cliche_patterns", {}).items():
        found = find_hits(lines, re.compile(pat_str, re.IGNORECASE))
        if found:
            cliche_hits[label] = found

    adverb_hits: dict[str, dict] = {}
    for adv in rules.get("repeat_adverbs", []):
        pat = re.compile(rf"\b{re.escape(adv)}\b", re.IGNORECASE)
        total = len(pat.findall(body))
        dups = [
            i
            for i, l in enumerate(lines, 1)
            if not l.startswith(("#", ">")) and len(pat.findall(l)) >= 2
        ]
        if total >= 4 or dups:
            adverb_hits[adv] = {"total": total, "dup_lines": dups}

    _, narr = split_dialogue_narration(lines)
    total_ex = body.count("!")
    narr_ex = narr.count("!")
    dbl_ex = len(re.findall(r"!{2,}", body))
    sentence_ends = len(re.findall(r"[.!?]+", body))
    ex_ratio = round(total_ex / max(1, sentence_ends) * 100, 1)
    ex_lim = rules.get(
        "exclamation_limits",
        {"total": 12, "narration": 3, "double": 1, "ratio_pct": 15.0},
    )
    ex_over = (
        total_ex > ex_lim["total"]
        or narr_ex > ex_lim["narration"]
        or dbl_ex > ex_lim["double"]
        or ex_ratio > ex_lim["ratio_pct"]
    )

    static_limits = rules.get("static_habit_limits", {})
    static_habits: dict[str, int] = {}
    body_lower = body.lower()
    for phrase, lim in static_limits.items():
        cnt = len(re.findall(rf"\b{re.escape(phrase.lower())}\b", body_lower))
        if cnt > lim:
            static_habits[phrase] = cnt

    ng_cfg = rules.get(
        "auto_habit_ngram",
        {"mode": "word", "min_len": 2, "max_len": 4, "chapter_warn_count": 4, "volume_warn_count": 15},
    )
    stopwords = DEFAULT_STOPWORDS | {w.lower() for w in rules.get("extra_stopwords", [])}
    auto_habits = mine_ngrams(
        body,
        ng_cfg,
        int(ng_cfg.get("chapter_warn_count", 4)),
        set(static_limits),
        stopwords,
    )

    triple_blank = text.count("\n\n\n")
    date_open = bool(DATE_OPEN_RE.match(first_para))
    lo, hi = rules.get("target_range", [1500, 2800])

    hard_errors = ["triple_blank_lines"] if triple_blank > 0 else []
    review_flags: list[str] = []
    if length_metric < lo or length_metric > hi:
        review_flags.append(f"length({length_metric} {unit}, target {lo}-{hi})")
    if prefix_hits:
        review_flags.append(f"prefix_pattern={len(prefix_hits)}")
    if cliche_hits:
        review_flags.append(f"cliches={sum(len(v) for v in cliche_hits.values())}")
    if adverb_hits:
        review_flags.append(f"adverb_clusters={len(adverb_hits)}")
    if ex_over:
        review_flags.append(
            f"exclamations_high(total={total_ex}/narr={narr_ex}/double={dbl_ex}/{ex_ratio}%)"
        )
    if static_habits:
        review_flags.append(f"static_habits={static_habits}")

    return {
        "file": path.name,
        "words": word_count,
        "chars": char_count,
        "unit": unit,
        "hard_errors": hard_errors,
        "review_flags": review_flags,
        "prefix_hits": prefix_hits,
        "cliches": cliche_hits,
        "adverbs": adverb_hits,
        "ex": {
            "total": total_ex,
            "narration": narr_ex,
            "double": dbl_ex,
            "ratio_pct": ex_ratio,
        },
        "static_habits": static_habits,
        "auto_habits": auto_habits,
        "date_open": date_open,
        "triple_blank": triple_blank,
        "_body": body,
    }


def main() -> int:
    ap = argparse.ArgumentParser(
        description="0-token prose quality linter and dynamic n-gram tic miner."
    )
    ap.add_argument("target", type=Path, help="Single chapter .md file or volume directory")
    ap.add_argument("--rules", type=Path, default=Path("canon/rules.json"), help="Path to rules.json")
    ap.add_argument("--json", action="store_true", dest="as_json", help="Emit structured JSON")
    args = ap.parse_args()

    rules = json.loads(args.rules.read_text(encoding="utf-8"))
    files = sorted(args.target.glob("*.md")) if args.target.is_dir() else [args.target]
    results = [analyze_file(f, rules) for f in files]

    vol_auto_habits: dict[str, int] = {}
    if len(results) > 1:
        merged_body = "\n".join(r["_body"] for r in results)
        ng_cfg = rules.get(
            "auto_habit_ngram",
            {"mode": "word", "min_len": 2, "max_len": 4, "volume_warn_count": 15},
        )
        stopwords = DEFAULT_STOPWORDS | {w.lower() for w in rules.get("extra_stopwords", [])}
        vol_auto_habits = mine_ngrams(
            merged_body,
            ng_cfg,
            int(ng_cfg.get("volume_warn_count", 15)),
            set(rules.get("static_habit_limits", {})),
            stopwords,
        )
    for r in results:
        r.pop("_body", None)

    has_hard = any(r["hard_errors"] for r in results)
    has_review = any(r["review_flags"] for r in results)
    payload = {
        "count": len(results),
        "total_words": sum(r["words"] for r in results),
        "total_chars": sum(r["chars"] for r in results),
        "vol_auto_habits": vol_auto_habits,
        "results": results,
    }

    if args.as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(
            f"=== Prose Lint ({payload['count']} file(s), "
            f"{payload['total_words']:,} words / {payload['total_chars']:,} chars) ==="
        )
        for r in results:
            if r["hard_errors"] or r["review_flags"] or len(results) == 1:
                print(
                    f"- {r['file']} [{r['words']}w] hard={r['hard_errors']} "
                    f"review={r['review_flags']}"
                )
                if r["auto_habits"]:
                    print(f"    dynamic n-gram tics: {r['auto_habits']}")
        if vol_auto_habits:
            print(f"[Volume-wide emerging n-gram tics] {vol_auto_habits}")

    return 2 if has_hard else (1 if has_review else 0)


if __name__ == "__main__":
    sys.exit(main())
