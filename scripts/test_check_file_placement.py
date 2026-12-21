"""Tests of social-media's own file-placement rules (.claude/file-placement.json) and of the wrapper that runs the check.

The check itself and its tests are the file-placement plugin in the claude-toolkit repo since Phase H (2026-12-10):
python -m pytest -p no:cacheprovider plugins/file-placement/tests, from the toolkit's root (58 there).

Run: python -m pytest -p no:cacheprovider scripts/test_check_file_placement.py
(-p no:cacheprovider: without it pytest leaves a .pytest_cache folder in the repo root, which the root rule flags.)
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
RULES = HERE.parent / ".claude" / "file-placement.json"
sys.path.insert(0, str(HERE))
from sibling_repos import toolkit_dir  # noqa: E402

CHECK = toolkit_dir() / "plugins" / "file-placement" / "scripts" / "check_file_placement.py"
pytestmark = pytest.mark.skipif(not CHECK.is_file(), reason="the claude-toolkit repo is not beside this one")


def load_check():
    spec = importlib.util.spec_from_file_location("check_file_placement", CHECK)
    assert spec is not None and spec.loader is not None   # a .py path always has a spec and a loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_rules_file_loads_and_its_areas_exist():
    cfg = load_check().load_rules(RULES)
    for area in cfg["areas"]["list"]:
        assert (HERE.parent / area).is_dir(), area


def test_every_rule_is_enforced():
    modes = json.loads(RULES.read_text(encoding="utf-8"))["modes"]
    assert set(modes.values()) == {"enforce"}          # orphan-script was the last, in Phase G


def test_this_repo_keeps_its_own_wording_of_the_fixes():
    cfg = json.loads(RULES.read_text(encoding="utf-8"))
    assert "cleanup/cleanup.py --target logs-and-temp" in cfg["fix"]["log-place"]
    assert "video-creation/cache/<tool>/" in cfg["fix_footer"]


def test_the_wrapper_runs_the_plugin_on_this_repo():
    p = subprocess.run([sys.executable, str(HERE / "check-file-placement.py"), "--paths", "zz-stray-test-file.txt"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert p.returncode == 1, p.stdout + p.stderr
    assert "zz-stray-test-file.txt  (not allowed in the repo root)" in p.stdout + p.stderr
