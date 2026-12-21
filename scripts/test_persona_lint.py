"""Tests for persona-lint.py: the em dash rule, seen going red once and green once.

The rule, from the grader's own docstring: "em dash (—) / en dash (–)        BANNED everywhere", and the
root CLAUDE.md: "No em dashes in anything written to a queue file". An em dash is an AI tell in Mike's copy, and this
grader is the pre-post gate that keeps it out of a pending post.

The grader's file name has a hyphen, so it is run as a subprocess the way its docstring says, always with `--file` on a
JSON written to tmp_path (without it the grader lints the real schedule-tweets/data/*.json) and never with `--fix`
(that rewrites the file in place). The entry is `pending`: a posted entry is skipped, never linted.
Run: python -m pytest -q -p no:cacheprovider scripts/test_persona_lint.py"""

import json
import subprocess
import sys
from pathlib import Path

GRADER = Path(__file__).resolve().parent / "persona-lint.py"
EM_DASH = "—"


def queue_file(tmp_path: Path, dash: bool):
    """A tweets.json with one pending entry; the only difference between the two inputs is the dash in its text."""
    sep = EM_DASH if dash else "-"
    data = {"tweets": [{"id": "t1", "status": "pending", "text": f"Kaspa is fast {sep} really fast"}]}
    fp = tmp_path / "tweets.json"
    fp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return fp


def lint(fp: Path):
    p = subprocess.run([sys.executable, str(GRADER), "--file", str(fp)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=60)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def test_em_dash_in_a_pending_entry_fails_the_lint(tmp_path: Path):
    code, out = lint(queue_file(tmp_path, dash=True))
    assert code == 1, out
    assert "[em/en dash] tweets.json[0].text" in out, out
    assert f"fast {EM_DASH} really" in out, out


def test_the_same_entry_with_a_hyphen_passes(tmp_path: Path):
    code, out = lint(queue_file(tmp_path, dash=False))
    assert code == 0, out
    assert "=== tweets.json ===" in out, out
    assert "clean" in out, out
    assert "[em/en dash]" not in out, out
