#!/usr/bin/env python
"""
logs_and_temp.py: the 30-day limit on run logs and temp files (target name: logs-and-temp). Mike, 2026-12-10: run logs
are kept 30 days, and each area has one temp folder git ignores. Before this target nothing ever cleared either.

Policy (KEEP_DAYS = 30, fixed: --age-days belongs to the video-creation target):
  - Each area's tmp/: every file older than KEEP_DAYS is recycled, and a subfolder left empty goes with it. The areas and
    the folder's name come from the temp-folder rule in .claude/file-placement.json. video-creation's temp folder is
    cache/, and it is NOT swept: some of it is kept on purpose (a saved Soundstripe sign-in, the face-tracking model,
    fonts that thumbnail builders read), so a plain age rule would break them.
  - Every pipeline's run-log folder, video-creation/<track>/graph/data/ (today livestream-repurpose and
    longform-edited): a log older than KEEP_DAYS is recycled, and so are the files beside it (<name>.log.err, .exit,
    .watcher, .prompt.md), unless its name holds the name of a livestream batch or a project still in progress, as a
    whole word. "In progress" is the cache-cleanup skill's definition, imported from
    video-creation/skills/cache-cleanup/cache_cleanup.py so the two never drift: a batch not `completed` in
    batches.json and not declared complete by Mike, or a project folder with files and no PROJECT-COMPLETE.json.
    When batches.json or the folders that hold the projects cannot be read, no log is recycled; a single project
    folder that cannot be read counts as in progress.
  - Never recycled: anything git tracks, and everything in the log folders that is not a log (the checkpoint
    databases, the run history in lane_runs.json, the heartbeats, and the .pid files a resume reads).

Nothing reads an old log (checked 2026-12-10): both pipelines resume from their checkpoint database, batches.json /
progress.json and the .pid files; a log is only written, and named in an error message for a person to read.

It skips the batch-status sync (NEEDS_BATCH_SYNC = False): a live sync rewrites batches.json, and the only effect of a
batch wrongly left active is that its logs are kept longer.
"""
import glob
import os
import re
import subprocess
import sys
from pathlib import Path
from .cleanup_types import Entry, Plan

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))   # cleanup/, for lib
from lib import age_days, entry_kind, read_json, scan, walk_files  # noqa: E402

# the cache-cleanup skill: the one definition of a batch or project in progress
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(HERE)), "video-creation", "skills", "cache-cleanup"))
import cache_cleanup  # noqa: E402

NAME = "logs-and-temp"
NEEDS_BATCH_SYNC = False
KEEP_DAYS = 30

RULES_FILE = os.path.join(".claude", "file-placement.json")
LOG_FOLDERS = os.path.join("video-creation", "*", "graph", "data")   # every pipeline's run-log folder

# a run log, and the files written beside it: <name>.log, <name>.log.err / .exit / .watcher / .prompt.md
LOG_RE = re.compile(r"\.log(?:\.err|\.exit|\.watcher|\.prompt\.md)?$", re.I)
WORD_EDGE = "-_.@ "   # what separates a batch or project name from the rest of a log's name


def temp_folders(repo_root: str) -> list[str]:
    """Each area's tmp/ that exists. An area whose temp folder has another name (video-creation's cache/) is left out."""
    rules = read_json(os.path.join(repo_root, RULES_FILE)) or {}
    temp = rules.get("temp") or {}
    folder = temp.get("folder")
    if not folder:
        return []
    out: list[str] = []
    for area in sorted((rules.get("areas") or {}).get("list") or {}):
        if (temp.get("per_area") or {}).get(area, folder) != folder:
            continue
        path = os.path.join(repo_root, area, folder)
        if os.path.isdir(path):
            out.append(path)
    return out


def tracked(repo_root: str, folders: list[str]) -> set[str] | None:
    """Every file git tracks under `folders` (lowercased absolute paths), or None when git cannot say."""
    rels = [os.path.relpath(f, repo_root) for f in folders]
    if not rels:
        return set()
    try:
        r = subprocess.run(["git", "-C", repo_root, "ls-files", "-z", "--", *rels], capture_output=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    return {os.path.normpath(os.path.join(repo_root, p)).lower()
            for p in r.stdout.decode("utf-8", "replace").split("\0") if p}


def in_progress(repo_root: str) -> set[str] | None:
    """The names of the batches and projects still in progress, or None when that cannot be read."""
    root = Path(repo_root)
    cfg = cache_cleanup.Config(video=root / "video-creation", batches=root / "batches.json",
                               batch_marks=root / "video-creation" / "skills" / "cache-cleanup" / "completed-batches.json")
    try:
        names = {str(b) for b, _ in cache_cleanup.open_batches(cfg) if b}
        names |= {d.name for d, state in cache_cleanup.project_states(cfg) if state not in ("complete", "empty")}
    except Exception:  # noqa: BLE001 - fail closed: an unreadable state keeps every log
        return None
    return names


def held_by(log_name: str, names: set[str]) -> str | None:
    """The in-progress batch or project whose name this log's name holds as a whole word, or None."""
    stem = LOG_RE.sub("", log_name)
    edge = re.escape(WORD_EDGE)
    for n in sorted(names, key=len, reverse=True):
        if re.search(rf"(?:^|[{edge}]){re.escape(n)}(?:$|[{edge}])", stem, re.I):
            return n
    return None


def plan_temp_files(temps: list[str], git: set[str], recycle: list[Entry], skipped: list[Entry]) -> None:
    """Every file under the temp folders goes into one of the two lists. `git`: the files it tracks (see tracked)."""
    for root in temps:
        for f in walk_files(root):
            if f.lower() in git:
                skipped.append({"path": f, "reason": "git tracks it"})
            elif age_days(f) > KEEP_DAYS:
                recycle.append({"path": f, "reason": f"temp file, older than {KEEP_DAYS} days"})
            else:
                skipped.append({"path": f, "reason": f"temp file, newer than {KEEP_DAYS} days"})


def plan_run_logs(logs: list[str], git: set[str], names: set[str], recycle: list[Entry], skipped: list[Entry]) -> None:
    """Every run log directly in a log folder goes into one of the two lists. `names`: what is in progress."""
    for folder in logs:
        for entry in scan(folder):
            f = os.path.join(folder, entry.name)
            if entry_kind(entry) != "file" or not LOG_RE.search(entry.name):
                continue                                    # a database, run history, heartbeat or .pid: never
            owner = held_by(entry.name, names)
            if f.lower() in git:
                skipped.append({"path": f, "reason": "git tracks it"})
            elif owner:
                skipped.append({"path": f, "reason": f"run log of {owner}, still in progress"})
            elif age_days(f) > KEEP_DAYS:
                recycle.append({"path": f, "reason": f"run log, older than {KEEP_DAYS} days, nothing in progress"})
            else:
                skipped.append({"path": f, "reason": f"run log, newer than {KEEP_DAYS} days"})


def plan(repo_root: str, age_days_max: int = 30) -> Plan:
    """-> {"name", "recycle", "skipped", "prune_roots", "prune_skip_dirs"}. age_days_max is not used (see the top)."""
    empty: Plan = {"name": NAME, "recycle": [], "skipped": [], "prune_roots": [], "prune_skip_dirs": []}
    temps = temp_folders(repo_root)
    logs = sorted(p for p in glob.glob(os.path.join(glob.escape(repo_root), LOG_FOLDERS)) if os.path.isdir(p))
    git = tracked(repo_root, temps + logs)
    if git is None:
        print("  WARNING: git could not list its tracked files, so logs-and-temp recycles nothing.", file=sys.stderr)
        return empty

    recycle: list[Entry] = []
    skipped: list[Entry] = []
    plan_temp_files(temps, git, recycle, skipped)

    names = in_progress(repo_root)
    if names is None:
        print("  WARNING: the batches and projects in progress could not be read (batches.json, or a folder that holds the projects), so no run log is recycled.", file=sys.stderr)
    else:
        plan_run_logs(logs, git, names, recycle, skipped)

    # tmp/ subfolders emptied by the sweep go too; the tmp/ folders themselves stay (a prune root is never removed)
    return {"name": NAME, "recycle": recycle, "skipped": skipped, "prune_roots": temps, "prune_skip_dirs": []}
