"""Tests for template/scripts/check_commit_msg.py (the commit-msg hook)."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "template/scripts/check_commit_msg.py"


def run(subject: str) -> int:
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write(subject + "\n")
        path = f.name
    try:
        return subprocess.run(
            [sys.executable, str(SCRIPT), path], capture_output=True, text=True
        ).returncode
    finally:
        os.unlink(path)


ACCEPTED = [
    "feat: add retry logic",
    "fix(cli): handle empty stdin",
    "feat!: drop python 3.8 support",
    "chore(deps): bump ruff to 0.6",
    "refactor: simplify the parser",
    "feat: 2fa login support",  # digit start is fine
    "fix: correct v1.2 handling",  # internal dot, no trailing period
    "Merge branch main into feature",  # git-generated, skipped
    'Revert "feat: add retry logic"',  # git-generated, skipped
]

REJECTED = [
    "feat: Add retry logic",  # capitalized description
    "fix: handle empty stdin.",  # trailing period
    "feature: add x",  # unknown type
    "add retry logic",  # no type
    "feat add retry",  # no colon
    "feat:add retry",  # no space after colon
    "feat: ",  # empty description
    "feat: " + "x" * 200,  # over length
]


@pytest.mark.parametrize("subject", ACCEPTED)
def test_accepts(subject):
    assert run(subject) == 0


@pytest.mark.parametrize("subject", REJECTED)
def test_rejects(subject):
    assert run(subject) == 1
