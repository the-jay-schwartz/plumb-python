"""Generate HOTSPOTS.md: files ranked by complexity x change frequency.

A file that is both complex and frequently changed is the highest-risk place
in the codebase — more so than a complex file that never changes, or a simple
file that changes constantly. This is the "hotspots" methodology (Adam
Tornhill, Your Code as a Crime Scene), computed here directly from radon and
git log rather than a separate service.

Advisory only. This does not gate CI; it tells you where to look harder.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from radon.complexity import cc_visit

TOP_N = 15


def churn(path: Path) -> int:
    result = subprocess.run(
        ["git", "log", "--follow", "--oneline", "--", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return len(result.stdout.splitlines())


def complexity(path: Path) -> int:
    try:
        return sum(block.complexity for block in cc_visit(path.read_text()))
    except SyntaxError:
        return 0


def main() -> None:
    rows = []
    for path in Path("src").rglob("*.py"):
        c = complexity(path)
        ch = churn(path)
        rows.append((c * ch, path, c, ch))
    rows.sort(reverse=True)

    lines = [
        "# Hotspots",
        "",
        "Files ranked by complexity x change frequency. High scorers are the",
        "highest-risk places in the codebase — read this before editing one,",
        "and hold it to a stricter bar: mandatory types, docstrings, tests.",
        "",
        "Regenerate with `just hotspots` after structural changes.",
        "",
        "| File | Score | Complexity | Commits |",
        "|---|---|---|---|",
    ]
    for score, path, c, ch in rows[:TOP_N]:
        lines.append(f"| `{path}` | {score} | {c} | {ch} |")

    Path("HOTSPOTS.md").write_text("\n".join(lines) + "\n")
    print(f"Wrote HOTSPOTS.md with {min(TOP_N, len(rows))} entries.")


if __name__ == "__main__":
    main()
