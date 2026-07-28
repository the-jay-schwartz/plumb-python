"""Validate the commit message subject line against Conventional Commits.

Invoked by lefthook's commit-msg hook. Stdlib only — no `uv run` needed,
so this stays fast even on a commit-msg hook, which fires on every commit.
"""

from __future__ import annotations

import re
import sys

TYPES = (
    "feat",
    "fix",
    "docs",
    "style",
    "refactor",
    "perf",
    "test",
    "build",
    "ci",
    "chore",
    "revert",
)
HEADER = re.compile(r"^(?P<type>[a-z]+)(\([a-z0-9._-]+\))?!?: (?P<desc>.+)$")
MAX_SUBJECT = 100


def reject(subject: str, reason: str) -> int:
    print(
        f"Commit subject rejected — {reason}:\n\n  {subject}\n\n"
        "Expected: <type>[(scope)][!]: <description>\n"
        f"Types: {' '.join(TYPES)}\n"
        "See .claude/skills/conventional-commits/SKILL.md for the full rules."
    )
    return 1


def main() -> int:
    path = sys.argv[1]
    with open(path, encoding="utf-8") as f:
        subject = f.readline().strip()

    # git-generated merge/revert commits aren't authored by a human or agent
    if subject.startswith(("Merge ", 'Revert "')):
        return 0

    m = HEADER.match(subject)
    if not m or m.group("type") not in TYPES:
        return reject(
            subject, "not <type>[(scope)][!]: <description> with a known type"
        )

    desc = m.group("desc")
    if desc[0].isupper():
        return reject(subject, "description must start lowercase (imperative mood)")
    if desc.endswith("."):
        return reject(subject, "no period at the end of the subject line")
    if len(subject) > MAX_SUBJECT:
        return reject(subject, f"subject line must be under {MAX_SUBJECT} characters")
    return 0


if __name__ == "__main__":
    sys.exit(main())
