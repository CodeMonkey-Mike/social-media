#!/usr/bin/env python
"""check.py: the one check command for social-media (roadmap K1, 2026-12-10). Exit 0 = every check passed.

    python scripts/check.py            # every test file and every repo-wide check, in parallel (about 2 minutes)
    python scripts/check.py --quick    # the same without the slow ones (SLOW below), about 40 s
    python scripts/check.py --only reply     # only the items whose name contains "reply"
    python scripts/check.py --list     # what it would run, and how

What it runs:
- **Every tracked test_*.py file,** the way its author runs it. A file with an `if __name__ == "__main__":` block, or with
  no `def test_` and no TestCase, is a script: `python <file>` from its own folder (the file's docstring says so). Any
  other file is a pytest file: `python -m pytest -q <file>`. Every test here keeps its state in a temp folder, so they
  run side by side.
- **The repo-wide checks** (CHECKS below): file placement (the full scan), the harness limits, the Fable fallback, the
  chunked-render rule and the queue-data persona lint.

A pull request runs it before it opens (playbooks/pull-requests.md, step 2). A new test file joins by itself; a new
repo-wide check is one line in CHECKS. It never fixes anything and never loosens a check: a red line is reported, and
whoever owns the change fixes the cause.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable
TIMEOUT_S = 600

# Repo-wide checks: (name, command, run from). Each exits 0 when clean.
CHECKS = [
    ("file placement (full scan)", [PY, "scripts/check-file-placement.py"], "."),
    ("harness limits", [PY, "scripts/check-harness.py"], "."),
    ("Fable fallback in every spawner", [PY, "scripts/check-fable-fallback.py"], "."),
    ("Remotion renders go through chunked-render", [PY, "scripts/check-remotion-render.py"], "."),
    ("queue data persona lint", [PY, "scripts/persona-lint.py"], "."),
]

# Left out by --quick: each takes over a minute (measured 2026-12-10).
SLOW = {"video-creation/skills/chunked-render/test_chunked_render.py"}

MAIN_BLOCK = re.compile(r"^if __name__ == [\"']__main__[\"']\s*:", re.M)
PYTEST_TEST = re.compile(r"^\s*(def test_\w+|class \w+\(.*TestCase.*\)\s*:)", re.M)


def test_files() -> list[str]:
    """Tracked test files, and new ones not committed yet (git-ignored files stay out)."""
    out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=REPO_ROOT,
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return sorted(p for p in out.split("\0") if p and re.fullmatch(r"test_\w*\.py", Path(p).name))


def how_to_run(rel: str) -> tuple[list[str], str, str]:
    """(command, run-from folder relative to the repo root, kind) for one test file."""
    text = (REPO_ROOT / rel).read_text(encoding="utf-8", errors="replace")
    if MAIN_BLOCK.search(text) or not PYTEST_TEST.search(text):
        return [PY, Path(rel).name], str(Path(rel).parent), "script"
    return [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", rel], ".", "pytest"


def plan(quick: bool, only: str | None) -> list[tuple[str, list[str], str]]:
    items = []
    for rel in test_files():
        if quick and rel in SLOW:
            continue
        cmd, cwd, kind = how_to_run(rel)
        items.append((f"{rel} ({kind})", cmd, cwd))
    items += CHECKS
    if only:
        items = [i for i in items if only.lower() in i[0].lower()]
    return items


def run_one(item: tuple[str, list[str], str]) -> tuple[str, int, float, str]:
    name, cmd, cwd = item
    start = time.monotonic()
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    try:
        p = subprocess.run(cmd, cwd=REPO_ROOT / cwd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=TIMEOUT_S, env=env)
        code, out = p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired as e:
        code = 124
        out = f"TIMED OUT after {TIMEOUT_S} s\n" + str(e.stdout or "")[-2000:]
    return name, code, time.monotonic() - start, out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="social-media's one check command (exit 0 = every check passed).")
    ap.add_argument("--quick", action="store_true", help="leave out the slow tests (over a minute each)")
    ap.add_argument("--only", help="run only the items whose name contains this text")
    ap.add_argument("--list", action="store_true", help="print what would run, and how, without running it")
    args = ap.parse_args(argv)

    items = plan(args.quick, args.only)
    if not items:
        print(f"CHECK: nothing matches --only {args.only!r}")
        return 1
    if args.list:
        for name, cmd, cwd in items:
            print(f"{name}\n    {' '.join(Path(c).name if c == PY else c for c in cmd)}   (from {cwd})")
        return 0

    start = time.monotonic()
    workers = max(2, min(8, (os.cpu_count() or 4) // 2))
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(run_one, items))
    failed = [r for r in results if r[1] != 0]
    for name, code, secs, _ in sorted(results, key=lambda r: (r[1] == 0, r[0])):
        print(f"{'PASS' if code == 0 else 'FAIL'}  {secs:5.1f}s  {name}" + ("" if code == 0 else f"  (exit {code})"))
    for name, code, _, out in failed:
        tail = "\n".join(out.strip().splitlines()[-20:])
        print(f"\n--- {name}: last lines\n{tail}")
    total = time.monotonic() - start
    if failed:
        print(f"\nCHECK FAIL: {len(failed)} of {len(results)} failed ({total:.0f} s)")
        return 1
    print(f"\nCHECK PASS: {len(results)} of {len(results)} ({total:.0f} s)" + (" [--quick]" if args.quick else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
