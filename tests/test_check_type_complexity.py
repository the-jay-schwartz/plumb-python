"""Tests for template/scripts/check_type_complexity.py.jinja (rendered first)."""

import subprocess
import sys
from pathlib import Path

JINJA = (
    Path(__file__).resolve().parents[1]
    / "template/scripts/check_type_complexity.py.jinja"
)


def _rendered(root: Path, max_depth: int = 2, max_length: int = 40) -> Path:
    text = JINJA.read_text()
    text = text.replace("{{ type_complexity_max_depth }}", str(max_depth))
    text = text.replace("{{ type_complexity_max_length }}", str(max_length))
    assert "{{" not in text, "unrendered jinja token remains"
    out = root / "check_type_complexity.py"
    out.write_text(text)
    return out


def _run(root: Path, annotation: str, **kw):
    script = _rendered(root, **kw)
    (root / "src").mkdir()
    (root / "src/mod.py").write_text(annotation + "\n")
    return subprocess.run(
        [sys.executable, str(script)], cwd=root, capture_output=True, text=True
    )


def test_accepts_simple_annotation(tmp_path):
    assert _run(tmp_path, "x: dict[str, int] = {}").returncode == 0


def test_rejects_deeply_nested(tmp_path):
    r = _run(tmp_path, "x: dict[str, list[dict[str, tuple[int, str, float]]]] = {}")
    assert r.returncode == 1


def test_rejects_too_long(tmp_path):
    # nesting depth ok (1) but the annotation string exceeds the length cap
    r = _run(tmp_path, "x: dict[str, ThisIsAVeryLongTypeNameThatExceedsFortyChars] = {}")
    assert r.returncode == 1
