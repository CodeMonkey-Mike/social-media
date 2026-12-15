"""Tests of scripts/check-edited-types.py: an old file a change edits gets its old type errors fixed.

Run: python -m pytest -p no:cacheprovider scripts/test_check_edited_types.py
(-p no:cacheprovider: without it pytest leaves a .pytest_cache folder in the repo root, which the root rule flags.)
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import ModuleType

HERE = Path(__file__).resolve().parent


def load_check() -> ModuleType:
    spec = importlib.util.spec_from_file_location("check_edited_types", HERE / "check-edited-types.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CHECK = load_check()


def test_name_status_keeps_a_renamed_files_old_name() -> None:
    out = "M\0a/one.py\0R087\0a/old.py\0b/new.py\0A\0c/added.py\0"
    assert CHECK.parse_name_status(out) == {"a/one.py": "a/one.py", "b/new.py": "a/old.py",
                                            "c/added.py": "c/added.py"}


def test_baseline_counts_strip_the_leading_dot() -> None:
    text = json.dumps({"files": {"./scripts/a.py": [{}, {}], "./b.py": [{}]}})
    assert CHECK.baseline_counts(text) == {"scripts/a.py": 2, "b.py": 1}


def test_only_files_with_one_to_fifty_old_errors_are_picked() -> None:
    here = "scripts/check.py"  # any file that exists
    files = {here: here, "scripts/pr_stats.py": "scripts/pr_stats.py", "scripts/sibling_repos.py": "old/name.py"}
    old = {here: 50, "scripts/pr_stats.py": 51, "old/name.py": 3}
    assert CHECK.to_clean_up(files, old) == {here: 50, "scripts/sibling_repos.py": 3}


def test_a_clean_file_or_a_deleted_one_is_not_picked() -> None:
    files = {"scripts/check.py": "scripts/check.py", "gone/file.py": "gone/file.py"}
    assert CHECK.to_clean_up(files, {"gone/file.py": 4}) == {}


def test_named_files_become_repo_paths() -> None:
    names = [str(HERE / "check.py"), "scripts/pr_stats.py", str(HERE.parent.parent / "elsewhere.py")]
    assert CHECK.named_files(names) == {"scripts/check.py": "scripts/check.py",
                                        "scripts/pr_stats.py": "scripts/pr_stats.py"}


def test_errors_and_warnings_count_per_file() -> None:
    root = HERE.parent
    diags = [{"file": str(root / "a.py"), "severity": "error"}, {"file": str(root / "a.py"), "severity": "warning"},
             {"file": str(root / "a.py"), "severity": "information"}, {"file": str(root / "b" / "c.py"),
                                                                      "severity": "error"}]
    counts = CHECK.count_errors(json.dumps({"generalDiagnostics": diags}))
    assert counts == {"a.py": 2, "b/c.py": 1}


def test_old_errors_are_counted_without_the_baseline() -> None:
    """A file the baseline lists shows all its listed errors again when they are counted (the smallest listed file
    that exists, to keep it quick). When the baseline is empty there is nothing left to prove."""
    text = (HERE.parent / ".claude" / "basedpyright-baseline.json").read_text(encoding="utf-8")
    listed = {p: n for p, n in CHECK.baseline_counts(text).items() if (HERE.parent / p).is_file()}
    if listed:
        path = min(listed, key=lambda p: (listed[p], p))
        assert CHECK.errors_now([path])[path] == listed[path]
