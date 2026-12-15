#!/usr/bin/env python
"""check-edited-types.py: an old file a change edits gets its old type errors fixed (Mike, 2026-12-15).

The type baseline (.claude/basedpyright-baseline.json) lets old code keep the type errors it had on 2026-12-12; only
new errors fail. Mike, 2026-12-15: when a change edits an old file, it fixes that file's old type errors too, so the
list shrinks with the everyday work:
  - a file with 50 or fewer old errors (181 of the 225 files that day): all of them. This check fails until it's done.
  - a bigger file (17 had over 100): the ones in the parts the change touches. Not checked; the PR says what was done.
Types only, the rules of a typing order: the behaviour stays the same, no `# type: ignore`, no config change, `Any`
and `cast` named in the PR, and a bug the types reveal is reported, not fixed. Put the type fixes in a commit of
their own so the review can tell them apart. basedpyright drops the fixed errors from the baseline by itself the next
time it runs; commit the baseline with the fix.

What counts as edited: the Python files the change adds, changes or renames, against master. On this machine that is
everything since the branch left origin/master, uncommitted edits included. On GitHub it is the commit being checked
against its first parent (the workflow fetches two commits). With file names (what the Stop hook passes through
`scripts/check.py --files`), only those files. A file's old-error count is what master's baseline lists for it; its
errors now are counted by basedpyright with an empty baseline.

    python scripts/check-edited-types.py              the change against master
    python scripts/check-edited-types.py a.py b.py    only these files
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BASELINE = ".claude/basedpyright-baseline.json"
LIMIT = 50


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO_ROOT, capture_output=True, text=True, encoding="utf-8",
                          check=True).stdout


def base_commit() -> str | None:
    """The master commit the change is measured against, or None when git can't tell."""
    ref = ["rev-parse", "HEAD^1"] if os.environ.get("GITHUB_ACTIONS") == "true" else ["merge-base", "HEAD",
                                                                                         "origin/master"]
    try:
        return git(*ref).strip()
    except subprocess.CalledProcessError:
        return None


def parse_name_status(out: str) -> dict[str, str]:
    """`git diff --name-status -z` output -> {path now: path at the base}. A rename keeps its old name."""
    parts = [p for p in out.split("\0") if p]
    files: dict[str, str] = {}
    i = 0
    while i < len(parts):
        status = parts[i]
        if status.startswith(("R", "C")):
            files[parts[i + 2]] = parts[i + 1]
            i += 3
        else:
            files[parts[i + 1]] = parts[i + 1]
            i += 2
    return files


def edited_files(base: str) -> dict[str, str]:
    """The Python files added, changed or renamed since the base, uncommitted edits included."""
    return parse_name_status(git("diff", "--name-status", "-z", "-M", "--diff-filter=AMR", base, "--", "*.py"))


def named_files(names: list[str]) -> dict[str, str]:
    """The files given on the command line, as repo paths (a file outside the repo is left out)."""
    root = REPO_ROOT.resolve()
    files: dict[str, str] = {}
    for name in names:
        path = Path(name) if Path(name).is_absolute() else REPO_ROOT / name
        try:
            rel = path.resolve().relative_to(root).as_posix()
        except ValueError:
            continue
        files[rel] = rel
    return files


def baseline_counts(text: str) -> dict[str, int]:
    """{repo path: number of old errors} from a baseline file's text."""
    data: dict[str, dict[str, list[object]]] = json.loads(text)
    return {path.removeprefix("./"): len(errors) for path, errors in data["files"].items()}


def to_clean_up(files: dict[str, str], old: dict[str, int]) -> dict[str, int]:
    """{path now: old errors at the base} for the edited files that had 1 to LIMIT old errors and still exist."""
    return {now: old[was] for now, was in files.items()
            if 0 < old.get(was, 0) <= LIMIT and (REPO_ROOT / now).is_file()}


def count_errors(report: str) -> Counter[str]:
    """basedpyright's --outputjson report -> errors and warnings per repo path."""
    root = REPO_ROOT.resolve()
    counts: Counter[str] = Counter()
    for diag in json.loads(report)["generalDiagnostics"]:
        if diag["severity"] in ("error", "warning"):
            counts[Path(diag["file"]).resolve().relative_to(root).as_posix()] += 1
    return counts


def errors_now(paths: list[str]) -> Counter[str]:
    """Each file's type errors with an empty baseline. The config can't be overridden on the command line (its
    baselineFile wins over --baselinefile), so a temporary config extends the real one with a baseline that
    doesn't exist."""
    with tempfile.TemporaryDirectory() as tmp:
        config = Path(tmp) / "pyrightconfig.json"
        config.write_text(json.dumps({"extends": (REPO_ROOT / "pyrightconfig.json").as_posix(),
                                      "baselineFile": (Path(tmp) / "none.json").as_posix()}), encoding="utf-8")
        p = subprocess.run([sys.executable, "-m", "basedpyright", "-p", str(config), "--outputjson",
                            *[str(REPO_ROOT / f) for f in paths]], cwd=REPO_ROOT, capture_output=True, text=True,
                           encoding="utf-8")
    return count_errors(p.stdout)


def main(argv: list[str]) -> int:
    base = base_commit()
    if base is None:
        if os.environ.get("GITHUB_ACTIONS") == "true":
            print("EDITED-TYPES FAIL: no parent commit to compare with; the check workflow must fetch two commits.")
            return 1
        print("EDITED-TYPES SKIPPED: no origin/master here to compare with (git fetch first).")
        return 0
    files = named_files(argv) if argv else edited_files(base)
    old = to_clean_up(files, baseline_counts(git("show", f"{base}:{BASELINE}")))
    if not old:
        print(f"EDITED-TYPES PASS: no edited file with 1 to {LIMIT} old type errors.")
        return 0
    now = errors_now(sorted(old))
    left = {path: now[path] for path in sorted(old) if now[path]}
    if not left:
        print(f"EDITED-TYPES PASS: {len(old)} edited file(s) cleaned of their old type errors.")
        return 0
    print(f"EDITED-TYPES FAIL: an edited file with {LIMIT} or fewer old type errors gets all of them fixed "
          "(Mike, 2026-12-15). Types only; the rules are in scripts/check-edited-types.py.")
    for path, count in left.items():
        print(f"  {path}: {count} type errors left (master's baseline: {old[path]})")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
