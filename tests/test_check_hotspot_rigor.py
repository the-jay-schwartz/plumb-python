"""Tests for template/scripts/check_hotspot_rigor.py (advisory hotspot check)."""

import subprocess
import sys
import textwrap
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "template/scripts/check_hotspot_rigor.py"


def _build(root: Path) -> None:
    (root / "src/pkg").mkdir(parents=True)
    (root / "tests").mkdir()
    # high score, undocumented public fn, no test -> flagged
    (root / "src/pkg/bad.py").write_text("def compute():\n    return 1\n")
    # score 0 -> skipped despite being undocumented/testless
    (root / "src/pkg/trivial.py").write_text("def helper():\n    return 2\n")
    # syntax error -> skipped gracefully (has a test so nothing else flags it)
    (root / "src/pkg/broken.py").write_text("def oops(:\n    pass\n")
    (root / "tests/test_broken.py").write_text("def test_ok():\n    assert True\n")
    # clean: documented + has test
    (root / "src/pkg/good.py").write_text('def go():\n    """Do it."""\n    return 3\n')
    (root / "tests/test_good.py").write_text("def test_ok():\n    assert True\n")
    # package marker, high score -> skipped (a test_ mirror is nonsensical)
    (root / "src/pkg/__init__.py").write_text("def reexport():\n    return 9\n")
    (root / "HOTSPOTS.md").write_text(
        textwrap.dedent("""\
        # Hotspots

        | File | Score | Complexity | Commits |
        |---|---|---|---|
        | `src/pkg/bad.py` | 50 | 25 | 2 |
        | `src/pkg/trivial.py` | 0 | 0 | 1 |
        | `src/pkg/broken.py` | 40 | 20 | 2 |
        | `src/pkg/good.py` | 30 | 15 | 2 |
        | `src/pkg/__init__.py` | 45 | 15 | 3 |
    """)
    )


def _run(root: Path):
    _build(root)
    return subprocess.run(
        [sys.executable, str(SCRIPT)], cwd=root, capture_output=True, text=True
    )


def test_flags_undocumented_testless_hotspot(tmp_path):
    r = _run(tmp_path)
    assert r.returncode == 1
    assert "bad.py" in r.stdout


def test_skips_score_zero(tmp_path):
    assert "trivial.py" not in _run(tmp_path).stdout


def test_skips_init(tmp_path):
    assert "__init__.py" not in _run(tmp_path).stdout


def test_syntax_error_does_not_crash(tmp_path):
    r = _run(tmp_path)
    assert "Traceback" not in r.stderr
    assert "broken.py" not in r.stdout


def test_clean_file_not_flagged(tmp_path):
    assert "good.py" not in _run(tmp_path).stdout
