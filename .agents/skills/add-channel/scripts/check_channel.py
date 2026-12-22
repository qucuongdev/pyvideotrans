#!/usr/bin/env python3
"""Check pyVideoTrans provider channel registration and wiring status."""

from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
MODULES = ("tts", "recognition", "translator")


def _extract_channel_ids(constants_path: Path) -> dict[str, int]:
    """Parse top-level integer constants and ID_NAME_DICT keys via AST."""
    source = constants_path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(constants_path))
    ids: dict[str, int] = {}

    for node in tree.body:
        if isinstance(node, ast.Assign):
            if (
                len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)
                and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, int)
                and not isinstance(node.value.value, bool)
            ):
                name = node.targets[0].id
                if not name.startswith("_"):
                    ids[name] = node.value.value
            elif (
                len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id == "ID_NAME_DICT"
                and isinstance(node.value, ast.Dict)
            ):
                for idx, key in enumerate(node.value.keys):
                    if isinstance(key, ast.Constant) and isinstance(key.value, int):
                        ids.setdefault(f"<literal:{key.value}:{idx}>", key.value)
            elif (
                len(node.targets) == 1
                and isinstance(node.targets[0], ast.Subscript)
                and isinstance(node.targets[0].value, ast.Name)
                and node.targets[0].value.id == "ID_NAME_DICT"
            ):
                slc = node.targets[0].slice
                if isinstance(slc, ast.Constant) and isinstance(slc.value, int):
                    ids.setdefault(f"<literal:{slc.value}>", slc.value)
    return ids


def _search_lines(path: Path, pattern: re.Pattern[str], limit: int = 5) -> list[str]:
    if not path.exists():
        return []
    matches: list[str] = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if pattern.search(line):
            matches.append(f"{lineno}: {line.strip()[:100]}")
            if len(matches) >= limit:
                break
    return matches


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Check channel IDs and wiring in pyVideoTrans.")
    parser.add_argument("--module", required=True, choices=MODULES, help="Provider module name")
    parser.add_argument("--name", help="Channel internal identifier (e.g. edgetts, vieneu)")
    parser.add_argument("--list-next", action="store_true", help="Only print max and next available ID")
    args = parser.parse_args()

    constants_path = ROOT / "videotrans" / args.module / "_constants.py"
    if not constants_path.exists():
        print(f"ERROR: Missing {constants_path}", file=sys.stderr)
        return 1

    ids = _extract_channel_ids(constants_path)
    max_id = max(ids.values()) if ids else -1
    next_id = max_id + 1

    print(f"Module: videotrans/{args.module}/")
    print(f"Max ID: {max_id} | Next available ID: {next_id}")

    if args.list_next and not args.name:
        return 0

    if not args.name:
        print("Tip: pass --name <channel> to check full channel wiring.")
        return 0

    name = args.name.strip()
    name_re = re.compile(rf"(?i)\b{re.escape(name)}(?:_[a-z0-9_]+)?\b")
    imp_re = re.compile(rf"""(?i)(?:\._{re.escape(name)}["']|win\s*=\s*["']{re.escape(name)}["'])""")
    const_re = re.compile(rf"(?i)^\s*{re.escape(name)}_[a-z0-9_]*\s*=")

    checks: list[tuple[str, str, list[str]]] = []

    impl_path = ROOT / "videotrans" / args.module / f"_{name}.py"
    checks.append(("Provider file", f"videotrans/{args.module}/_{name}.py", ["exists"] if impl_path.exists() else []))

    const_hits = _search_lines(constants_path, imp_re)
    checks.append(("ChannelProvider entry", f"videotrans/{args.module}/_constants.py", const_hits))

    default_params_path = ROOT / "videotrans" / "configure" / "_default_params.py"
    default_hits = _search_lines(default_params_path, re.compile(rf"""(?i)["']{re.escape(name)}(?:_[^"']*)?["']"""))
    checks.append(("Default params", "videotrans/configure/_default_params.py", default_hits))

    cfg_constants_path = ROOT / "videotrans" / "configure" / "constants.py"
    cfg_const_hits = _search_lines(cfg_constants_path, const_re)
    checks.append(("Model/voice constants", "videotrans/configure/constants.py", cfg_const_hits))

    ui_path = ROOT / "videotrans" / "ui" / f"{name}.py"
    checks.append(("UI layout (optional)", f"videotrans/ui/{name}.py", ["exists"] if ui_path.exists() else []))

    winform_path = ROOT / "videotrans" / "winform" / f"{name}.py"
    checks.append(("Winform controller (optional)", f"videotrans/winform/{name}.py", ["exists"] if winform_path.exists() else []))

    menu_path = ROOT / "videotrans" / "ui" / "menu_list.py"
    menu_hits = _search_lines(menu_path, name_re)
    checks.append(("Menu entry (optional)", "videotrans/ui/menu_list.py", menu_hits))

    test_files = sorted(
        str(p.relative_to(ROOT)).replace("\\", "/")
        for p in (ROOT / "tests").glob(f"test_*{name}*.py")
    )
    checks.append(("Unit tests", f"tests/test_*{name}*.py", test_files))

    print(f"\nWiring check for '{name}':")
    for label, target, hits in checks:
        status = "OK  " if hits else "MISS"
        detail = "; ".join(hits) if hits else "not found"
        print(f"  [{status}] {label:<30} ({target}) -> {detail}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
