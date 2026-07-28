"""Check the stricter bar on files listed in HOTSPOTS.md: every public
function/class should have a docstring, and a corresponding test file should
exist.

Advisory, like the rest of `just insights`. This runs on the weekly schedule
(and on demand), not on every push/PR, so a finding flags drift to fix rather
than blocking a merge. Files below MIN_SCORE aren't real hotspots and are
skipped, so a small or new repo isn't held to this bar prematurely.
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

HOTSPOTS_FILE = Path("HOTSPOTS.md")
ROW_PATTERN = re.compile(r"^\|\s*`([^`]+)`\s*\|\s*(\d+)\s*\|")  # | `path` | score | ...
# Below this complexity x churn score a file isn't a real hotspot. Skip it, so a
# small or new repo doesn't hold trivial (score 0) files to the stricter bar.
MIN_SCORE = 1


def hotspot_files() -> list[Path]:
    if not HOTSPOTS_FILE.exists():
        return []
    files = []
    for line in HOTSPOTS_FILE.read_text().splitlines():
        m = ROW_PATTERN.match(line)
        if not m or int(m.group(2)) < MIN_SCORE:
            continue
        path = Path(m.group(1))
        if path.name == "__init__.py":
            continue  # package marker, not a logic hotspot; a test_ mirror is nonsensical
        files.append(path)
    return files


def missing_docstrings(path: Path) -> list[str]:
    try:
        tree = ast.parse(path.read_text(), filename=str(path))
    except SyntaxError:
        return []  # unparseable — ruff/pyright own that failure, not this check
    problems = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.name.startswith("_"):
                continue  # private/dunder — not held to the public-docstring bar
            if not ast.get_docstring(node):
                problems.append(f"{path}:{node.lineno}: `{node.name}` has no docstring")
    return problems


def missing_test_file(path: Path) -> str | None:
    # src/{package_name}/module.py     -> tests/test_module.py       (flat)
    # src/{package_name}/sub/module.py -> tests/sub/test_module.py   (mirrors subdirs under the package, not the package name itself)
    parts = list(path.parts)
    if len(parts) < 2 or parts[0] != "src":
        return None
    rel_parts = parts[2:]  # drop "src" and the package-name directory
    if not rel_parts:
        return None
    rel = Path(*rel_parts)
    sub = rel.parent if str(rel.parent) != "." else Path()
    test_path = Path("tests") / sub / f"test_{rel.stem}.py"
    if not test_path.exists():
        return f"{path}: no corresponding test file found (expected {test_path})"
    return None


def main() -> int:
    files = hotspot_files()
    if not files:
        print(
            "No HOTSPOTS.md found (or it's empty) — run `just hotspots` first. Skipping."
        )
        return 0

    problems: list[str] = []
    for path in files:
        if not path.exists():
            continue  # file moved or deleted since HOTSPOTS.md was generated
        problems.extend(missing_docstrings(path))
        missing_test = missing_test_file(path)
        if missing_test:
            problems.append(missing_test)

    for p in problems:
        print(p)
    if problems:
        print(
            f"\n{len(problems)} issue(s) on hotspot files (complexity x churn). "
            "These are held to a stricter bar than the rest of the codebase — see AGENTS.md."
        )
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
