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
  chunked-render rule, the queue-data persona lint and the livestream graph's build step (`check-lane2-build.py`, 69
  cases with every outside effect faked; Mike, 2026-12-22).
- **The code checks of roadmap K4 (2026-12-12):**
  - **Ruff** (`ruff.toml`): undefined names, unused imports and variables, pycodestyle's errors. What each file broke
    on 2026-12-12 is listed per file in `ruff.toml`; a file comes off that list when it is cleaned up.
  - **Types:** basedpyright in strict mode for our own code (`pyrightconfig.json`), against `.venv-check`, a bare
    Python environment this script makes with pytest alone in it (the test files type their fixtures, Mike,
    2026-12-22), so this machine and CI see the same libraries. The errors that
    existed on 2026-12-12 are recorded in `.claude/basedpyright-baseline.json`; only new ones fail.
  - **Code limits:** the toolkit's code-limits plugin with `.claude/code-limits.json`. What was over a limit on
    2026-12-12 is in `.claude/code-limits-baseline.json` at its size, and may not grow.
  - **Edited files (Mike, 2026-12-15):** an old file the change edits, with 50 or fewer old type errors, gets all of
    them fixed (`scripts/check-edited-types.py`, which also says what to do in a bigger file).
  The lists and baselines only shrink: never add to one, rewrite one or raise a limit to make a check pass.

`python scripts/check.py --files a.py b.py` runs only Ruff, types, code limits and the edited-files rule on those
files: what the Stop hook runs (`.claude/stop-check.json`, the toolkit's stop-check plugin) on the Python files an
agent edited. What it needs beyond Python: `python -m pip install --user -r scripts/requirements-check.txt` (CI
installs the same).

A pull request runs it before it opens (playbooks/pull-requests.md, step 2). A new test file joins by itself; a new
repo-wide check is one line in CHECKS. It never fixes anything and never loosens a check: a red line is reported, and
whoever owns the change fixes the cause.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable
TIMEOUT_S = 600
sys.path.insert(0, str(REPO_ROOT / "scripts"))
from sibling_repos import toolkit_dir  # noqa: E402

CODE_LIMITS = str(toolkit_dir() / "plugins" / "code-limits" / "scripts" / "code_limits.py")
TYPES_VENV = REPO_ROOT / ".venv-check"
# The only library the type checker sees: the test files type their fixtures with pytest's own types (Mike,
# 2026-12-22). Its version is the pin in requirements-check.txt, so the checker and the tests never differ.
TYPES_VENV_LIBS = ("pytest",)


def placement_args() -> list[str]:
    """On GitHub's runner the sibling repos aren't there, so the dead-pointer rule would call every name of theirs
    dead. CI runs the scan with that one rule off; on this machine it runs in full (here, at commit, at turn end)."""
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return []
    rules = json.loads((REPO_ROOT / ".claude" / "file-placement.json").read_text(encoding="utf-8"))
    rules["modes"]["dead-pointer"] = "off"
    copy = Path(tempfile.gettempdir()) / "file-placement-ci.json"
    copy.write_text(json.dumps(rules), encoding="utf-8")
    return ["--config", str(copy)]


def types_venv_pins() -> list[str]:
    """requirements-check.txt's pin lines for TYPES_VENV_LIBS, e.g. ["pytest==9.1.1"]."""
    lines = (REPO_ROOT / "scripts" / "requirements-check.txt").read_text(encoding="utf-8").splitlines()
    return [ln.strip() for ln in lines if ln.split("==")[0].strip() in TYPES_VENV_LIBS]


def ensure_types_venv() -> None:
    """The type checker reads libraries from .venv-check only (pyrightconfig.json): a bare environment with only
    TYPES_VENV_LIBS in it, made once. A stamp file names the pins installed, so a changed pin installs again."""
    if not (TYPES_VENV / "pyvenv.cfg").is_file():
        subprocess.run([PY, "-m", "venv", "--without-pip", str(TYPES_VENV)], check=True, capture_output=True)
    pins, stamp = types_venv_pins(), TYPES_VENV / "check-libs.txt"
    if stamp.is_file() and stamp.read_text(encoding="utf-8") == "\n".join(pins):
        return
    python = TYPES_VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    subprocess.run([PY, "-m", "pip", "--python", str(python), "install", "--quiet", "--disable-pip-version-check",
                    *pins], check=True, stdout=subprocess.DEVNULL)
    stamp.write_text("\n".join(pins), encoding="utf-8")

# Repo-wide checks: (name, command, run from). Each exits 0 when clean.
CHECKS = [
    ("file placement (full scan)", [PY, "scripts/check-file-placement.py", *placement_args()], "."),
    ("harness limits", [PY, "scripts/check-harness.py"], "."),
    ("Fable fallback in every spawner", [PY, "scripts/check-fable-fallback.py"], "."),
    ("Remotion renders go through chunked-render", [PY, "scripts/check-remotion-render.py"], "."),
    ("queue data persona lint", [PY, "scripts/persona-lint.py"], "."),
    ("livestream graph build step", [PY, "scripts/check-lane2-build.py"], "."),
    ("Ruff", [PY, "-m", "ruff", "check", "--no-cache", "--quiet", "."], "."),
    ("types (basedpyright, strict)", [PY, "-m", "basedpyright"], "."),
    ("code limits", [PY, CODE_LIMITS], "."),
    ("edited files: old type errors fixed", [PY, "scripts/check-edited-types.py"], "."),
]

# Left out by --quick: each takes over a minute (measured 2026-12-10).
SLOW = {"video-creation/skills/chunked-render/test_chunked_render.py"}

# Left out on GitHub's runner only, each with the reason. Everywhere else they run.
THIS_MACHINE_ONLY = {
    "video-creation/skills/chunked-render/test_chunked_render.py":
        "it renders with Remotion, which lives in the Remotion repo beside this one, with its Node packages",
}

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
    on_ci = os.environ.get("GITHUB_ACTIONS") == "true"
    for rel in test_files():
        if quick and rel in SLOW:
            continue
        if on_ci and rel in THIS_MACHINE_ONLY:
            print(f"SKIP on CI  {rel}: {THIS_MACHINE_ONLY[rel]}")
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


def check_files(files: list[str]) -> int:
    """The fast checks on a few Python files, one after another (what .claude/stop-check.json runs). Types run
    before the edited-files rule, so the baseline has already dropped what was fixed."""
    failed = 0
    for name, cmd in (("Ruff", [PY, "-m", "ruff", "check", "--no-cache", "--quiet", "--force-exclude", *files]),
                      ("types (basedpyright, strict)", [PY, "-m", "basedpyright", *files]),
                      ("code limits", [PY, CODE_LIMITS, *files]),
                      ("edited files: old type errors fixed", [PY, "scripts/check-edited-types.py", *files])):
        _, code, _, out = run_one((name, cmd, "."))
        if code != 0:
            failed += 1
            print(f"--- {name}\n{out.strip()}\n")
    return 1 if failed else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="social-media's one check command (exit 0 = every check passed).")
    ap.add_argument("--quick", action="store_true", help="leave out the slow tests (over a minute each)")
    ap.add_argument("--only", help="run only the items whose name contains this text")
    ap.add_argument("--list", action="store_true", help="print what would run, and how, without running it")
    ap.add_argument("--files", nargs="+", help="only Ruff, types, code limits and the edited-files rule, on these files (the Stop hook)")
    args = ap.parse_args(argv)
    ensure_types_venv()
    if args.files:
        return check_files(args.files)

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
