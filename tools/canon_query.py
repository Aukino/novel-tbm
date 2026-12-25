#!/usr/bin/env python3
"""0-token SQLite FTS5 cold-layer retriever for 500k-1M+ word/character novels.

Indexes events.jsonl (including cast, quotes, motifs, and summaries) and all
chapter prose using SQLite FTS5 trigram tokenization, with automatic LIKE
fallback for short (<3 character) queries.
"""

import argparse
import json
import sqlite3
import sys
from pathlib import Path

DEFAULT_DB_PATH = Path("canon/fts_index.sqlite")


def build_index(events_path: Path, chapters_root: Path, db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    conn.execute(
        "CREATE VIRTUAL TABLE events_fts USING fts5("
        "ch UNINDEXED, vol UNINDEXED, date UNINDEXED, "
        "cast_str, quotes, motifs, threads_items, summary, raw_json UNINDEXED, "
        "tokenize='trigram')"
    )
    conn.execute(
        "CREATE VIRTUAL TABLE chapters_fts USING fts5("
        "file UNINDEXED, line_no UNINDEXED, content, "
        "tokenize='trigram')"
    )

    event_count = 0
    if events_path.exists():
        for raw in events_path.read_text(encoding="utf-8").splitlines():
            if not raw.strip():
                continue
            ev = json.loads(raw)
            ti_parts = [
                f"{t.get('id', '')} {t.get('status', '')} {t.get('note', '')}"
                for t in ev.get("threads_delta", [])
            ] + [
                f"{it.get('item', '')} {it.get('owner', '')} {it.get('note', '')}"
                for it in ev.get("items_delta", [])
            ]
            conn.execute(
                "INSERT INTO events_fts VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    ev["ch"],
                    ev["vol"],
                    ev["date"],
                    " ".join(ev.get("cast", [])),
                    " | ".join(ev.get("quotes", [])),
                    " ".join(ev.get("motifs", [])),
                    " | ".join(ti_parts),
                    ev.get("summary", ""),
                    raw,
                ),
            )
            event_count += 1

    line_count = 0
    if chapters_root.exists():
        for md in sorted(chapters_root.rglob("*.md")):
            for idx, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
                stripped = line.strip()
                if stripped and not stripped.startswith("#"):
                    conn.execute(
                        "INSERT INTO chapters_fts VALUES (?, ?, ?)",
                        (md.as_posix(), idx, stripped),
                    )
                    line_count += 1

    conn.commit()
    conn.close()
    print(f"Index built: {db_path.as_posix()} ({event_count} events, {line_count} prose lines)")


def query(q: str, limit: int, db_path: Path) -> None:
    conn = sqlite3.connect(db_path)
    # Trigram FTS5 requires >= 3 characters; shorter terms seamlessly fall back to LIKE
    if len(q) >= 3:
        safe_q = '"' + q.replace('"', '""') + '"'
        ev_rows = conn.execute(
            "SELECT ch, date, cast_str, quotes, motifs, threads_items, summary "
            "FROM events_fts WHERE events_fts MATCH ? LIMIT ?",
            (safe_q, limit),
        ).fetchall()
        ch_rows = conn.execute(
            "SELECT file, line_no, content "
            "FROM chapters_fts WHERE chapters_fts MATCH ? LIMIT ?",
            (safe_q, limit),
        ).fetchall()
    else:
        pat = f"%{q}%"
        ev_rows = conn.execute(
            "SELECT ch, date, cast_str, quotes, motifs, threads_items, summary FROM events_fts "
            "WHERE cast_str LIKE ? OR quotes LIKE ? OR motifs LIKE ? OR threads_items LIKE ? OR summary LIKE ? LIMIT ?",
            (pat, pat, pat, pat, pat, limit),
        ).fetchall()
        ch_rows = conn.execute(
            "SELECT file, line_no, content FROM chapters_fts WHERE content LIKE ? LIMIT ?",
            (pat, limit),
        ).fetchall()
    conn.close()

    print(
        json.dumps(
            {
                "query": q,
                "events": [
                    {
                        "ch": r[0],
                        "date": r[1],
                        "cast": r[2],
                        "quotes": r[3],
                        "motifs": r[4],
                        "threads_items": r[5],
                        "summary": r[6],
                    }
                    for r in ev_rows
                ],
                "chapter_lines": [
                    {"file": r[0], "line": r[1], "text": r[2][:120]} for r in ch_rows
                ],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="0-token SQLite FTS5 cold-layer retriever.")
    ap.add_argument("--db", type=Path, default=DEFAULT_DB_PATH, help="SQLite index file path")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_b = sub.add_parser("build", help="Rebuild FTS5 index from events.jsonl and chapters/")
    p_b.add_argument("--events", type=Path, default=Path("canon/events.jsonl"))
    p_b.add_argument("--chapters", type=Path, default=Path("chapters"))

    p_q = sub.add_parser("search", help="Search indexed events, motifs, and prose lines")
    p_q.add_argument("q", help="Keyword or phrase (>=3 chars uses FTS5 trigram; <3 falls back to LIKE)")
    p_q.add_argument("--limit", type=int, default=8)

    args = ap.parse_args()
    if args.cmd == "build":
        build_index(args.events, args.chapters, args.db)
    else:
        query(args.q, args.limit, args.db)
    return 0


if __name__ == "__main__":
    sys.exit(main())
