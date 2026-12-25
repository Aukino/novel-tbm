#!/usr/bin/env python3
"""Safe atomic batch patcher for volume-end and multi-chapter revisions.

Features:
  - Full pre-flight validation (unique substring assertion, H1 title guard, protected lines guard)
  - --dry-run staging mode that writes staged.diff with zero edits to chapter files
  - SHA-256 verified backups (prefixed with parent directory name to avoid cross-volume collisions)
  - Atomic os.replace commits and unified applied.diff output
"""

import argparse
import difflib
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def apply_plan(plan_path: Path, backup_dir: Path, rules_path: Path, dry_run: bool = False) -> int:
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    rules = json.loads(rules_path.read_text(encoding="utf-8"))
    protected = rules.get("protected_lines", [])

    # 1. Group operations by file and run full pre-flight checks (abort with zero writes on any failure)
    by_file: dict[Path, list[tuple[str, str]]] = {}
    for item in plan:
        by_file.setdefault(Path(item["file"]), []).append((item["old"], item["new"]))

    staged: dict[Path, tuple[str, str]] = {}
    for fp, ops in by_file.items():
        orig = fp.read_text(encoding="utf-8")
        cur = orig
        for old, new in ops:
            cnt = cur.count(old)
            if cnt != 1:
                print(
                    f"[ABORT] {fp.as_posix()} unique-match assertion failed: "
                    f"matches={cnt}, target={old[:48]!r}"
                )
                return 2
            cur = cur.replace(old, new, 1)

        orig_h = [l for l in orig.splitlines() if l.startswith("# ")]
        new_h = [l for l in cur.splitlines() if l.startswith("# ")]
        if orig_h != new_h:
            print(f"[ABORT] {fp.as_posix()} H1 chapter heading was unexpectedly modified")
            return 2

        for pl in protected:
            if pl in orig and pl not in cur:
                print(f"[ABORT] {fp.as_posix()} protected line violated: {pl[:48]!r}")
                return 2

        staged[fp] = (orig, cur)

    diffs: list[str] = []
    for fp, (orig, cur) in staged.items():
        diffs.extend(
            difflib.unified_diff(
                orig.splitlines(),
                cur.splitlines(),
                fromfile=f"before/{fp.name}",
                tofile=f"after/{fp.name}",
                lineterm="",
            )
        )

    backup_dir.mkdir(parents=True, exist_ok=True)
    if dry_run:
        staged_diff_path = backup_dir / "staged.diff"
        staged_diff_path.write_text("\n".join(diffs) + "\n", encoding="utf-8")
        print(
            f"[DRY-RUN OK] Pre-flight passed for {len(staged)} file(s) "
            f"({len(plan)} edit(s)); zero prose modified; diff saved to {staged_diff_path.as_posix()}"
        )
        return 0

    # 2. Independent SHA-256 verified backups (parent folder prefix avoids cross-volume filename clashes)
    sums: list[str] = []
    for fp in staged:
        bname = f"{fp.parent.name}_{fp.name}"
        dst = backup_dir / bname
        shutil.copy2(fp, dst)
        h1, h2 = sha256_file(fp), sha256_file(dst)
        if h1 != h2:
            print(f"[ABORT] Backup SHA-256 mismatch for {fp.as_posix()}")
            return 2
        sums.append(f"{h1}  {bname}")
    (backup_dir / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")

    # 3. Atomic write-and-replace and unified diff output
    for fp, (_, cur) in staged.items():
        tmp = fp.with_suffix(fp.suffix + ".tmp")
        tmp.write_text(cur, encoding="utf-8")
        os.replace(tmp, fp)
    (backup_dir / "applied.diff").write_text("\n".join(diffs) + "\n", encoding="utf-8")
    print(
        f"[OK] Atomically patched {len(staged)} file(s) ({len(plan)} edit(s)); "
        f"backups and applied.diff saved to {backup_dir.as_posix()}"
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Safe atomic batch patcher for novel chapters.")
    ap.add_argument("plan", type=Path, help="Path to JSON patch plan list")
    ap.add_argument("--backup-dir", type=Path, required=True, help="Directory for backups and diffs")
    ap.add_argument("--rules", type=Path, default=Path("canon/rules.json"), help="Path to rules.json")
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and emit staged.diff without modifying prose files (for Gate #4 soft pause)",
    )
    args = ap.parse_args()
    return apply_plan(args.plan, args.backup_dir, args.rules, args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
