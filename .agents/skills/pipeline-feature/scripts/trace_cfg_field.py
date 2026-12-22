#!/usr/bin/env python3
"""Trace a TaskCfg / pipeline config field across pyVideoTrans entrypoints."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]


def _collect_targets() -> list[Path]:
    targets: list[Path] = []
    fixed = [
        ROOT / "videotrans" / "task" / "taskcfg.py",
        ROOT / "videotrans" / "configure" / "_default_params.py",
        ROOT / "cli.py",
        ROOT / "webui.py",
    ]
    for path in fixed:
        if path.exists():
            targets.append(path)

    task_dir = ROOT / "videotrans" / "task"
    if task_dir.exists():
        for path in sorted(task_dir.glob("*.py")):
            if path.name != "taskcfg.py":
                targets.append(path)

    for folder in ("mainwin", "winform"):
        sub = ROOT / "videotrans" / folder
        if sub.exists():
            targets.extend(sorted(sub.rglob("*.py")))

    return targets


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Locate references to a config/pipeline field across TaskCfg, CLI, WebUI, and GUI."
    )
    parser.add_argument("field", help="Exact field or identifier name (e.g. voice_role)")
    parser.add_argument("--max-per-file", type=int, default=15, help="Max matches printed per file")
    args = parser.parse_args()

    pattern = re.compile(rf"\b{re.escape(args.field)}\b")
    total_files = 0
    total_matches = 0

    for path in _collect_targets():
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        hits: list[tuple[int, str]] = []
        for lineno, line in enumerate(lines, 1):
            if pattern.search(line):
                hits.append((lineno, line.strip()[:120]))

        if not hits:
            continue

        total_files += 1
        total_matches += len(hits)
        rel = str(path.relative_to(ROOT)).replace("\\", "/")
        print(f"=== {rel} ({len(hits)} match{'es' if len(hits) != 1 else ''}) ===")
        for lineno, text in hits[: args.max_per_file]:
            print(f"  {rel}:{lineno}: {text}")
        if len(hits) > args.max_per_file:
            print(f"  ... ({len(hits) - args.max_per_file} more matches omitted)")

    if total_files == 0:
        print(f"No matches found for '{args.field}' across TaskCfg/task/CLI/WebUI/GUI.")
    else:
        print(f"\nSummary: {total_matches} matches across {total_files} files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
