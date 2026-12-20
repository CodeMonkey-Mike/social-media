#!/usr/bin/env python
"""
claude_sessions.py: Claude Code sessions not used for 14 days (target name: claude-sessions). Mike, 2026-12-10:
"Anything inactive for more than 2 weeks, I always say delete." A session started long ago but used recently stays.

Claude Code keeps every session on disk under ~/.claude (or CLAUDE_CONFIG_DIR when that is set): the transcript
projects/<project>/<session-id>.jsonl, a folder beside it, projects/<project>/<session-id>/ (its helper agents'
transcripts and saved tool results), and file-history/<session-id>/ (the snapshots /rewind uses). A session's last use
is the newest write to any of them, so a session started 20 days ago and used yesterday is kept. A session not used
for more than KEEP_DAYS goes to the Recycle Bin whole: the transcript, its folder and its file history.

Why not Claude Code's own cleanupPeriodDays: it stays at 365 in ~/.claude/settings.json on purpose. Its docs say only
that files "older than" the period go, and in Mike's experience it cleared sessions he was still using. This target
decides by last use, and everything goes to the Recycle Bin, so a mistake can be undone.

Never touched: the memory notes (projects/<project>/memory/) and their git repo (~/.claude/.git), which cleanup.py
also guards (protected_roots), and every other file in ~/.claude (settings, credentials, history, plugins, skills).
A session whose files can't be read is kept.
"""
import glob
import os
import re
import sys
import time
from typing import cast

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))   # cleanup/, for lib
from lib import entry_kind, scan, walk_files  # noqa: E402
from .cleanup_types import Plan  # noqa: E402

NAME = "claude-sessions"
NEEDS_BATCH_SYNC = False
KEEP_DAYS = 14

SESSION_ID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")


def claude_dir() -> str:
    """Where Claude Code keeps its files: CLAUDE_CONFIG_DIR when set, else ~/.claude."""
    return os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")


def protected_roots(root: str | None = None) -> list[str]:
    """The memory notes of every project, and the git repo that versions them: never recycled."""
    root = root or claude_dir()
    return [os.path.join(root, ".git")] + sorted(glob.glob(os.path.join(glob.escape(root), "projects", "*", "memory")))


def last_write(paths: list[str]) -> float | None:
    """The newest modification time among these files and folders and everything under the folders, or None when
    one of them can't be read (then the session is kept)."""
    newest = 0.0
    try:
        for p in paths:
            newest = max(newest, os.path.getmtime(p))
            if os.path.isdir(p):
                for f in walk_files(p):
                    newest = max(newest, os.path.getmtime(f))
    except OSError:
        return None
    return newest


def sessions_in(project_dir: str) -> dict[str, list[str]]:
    """session id -> its transcript and/or folder in this project folder. Anything else there (memory/) is not a
    session and is left out."""
    found: dict[str, list[str]] = {}
    for e in scan(project_dir):
        kind = entry_kind(e)
        sid = e.name[:-len(".jsonl")] if kind == "file" and e.name.endswith(".jsonl") else e.name if kind == "dir" else ""
        if SESSION_ID.match(sid):
            found.setdefault(sid, []).append(os.path.join(project_dir, e.name))
    return found


def plan(repo_root: str, age_days_max: int = 30) -> Plan:
    """-> {"name", "recycle", "skipped", "prune_roots", "prune_skip_dirs"}. repo_root and age_days_max are not used:
    the sessions live outside the repo, and the 14 days are Mike's rule for sessions."""
    root = claude_dir()
    projects = os.path.join(root, "projects")
    out: Plan = {"name": NAME, "recycle": [], "skipped": [], "prune_roots": [], "prune_skip_dirs": []}
    if not os.path.isdir(projects):
        return out
    now = time.time()
    for entry in sorted(cast(list[os.DirEntry[str]], scan(projects)), key=lambda e: e.name):
        if entry_kind(entry) != "dir":
            continue
        for sid, paths in sorted(sessions_in(os.path.join(projects, entry.name)).items()):
            history = os.path.join(root, "file-history", sid)
            every = sorted(paths) + ([history] if os.path.isdir(history) else [])
            newest = last_write(every)
            if newest is None:
                out["skipped"].append({"path": paths[0], "reason": "Claude Code session that could not be read"})
                continue
            days = (now - newest) / 86400
            if days > KEEP_DAYS:
                why = f"Claude Code session not used for {days:.0f} days ({entry.name})"
                out["recycle"].extend([{"path": p, "reason": why} for p in every])
            else:
                out["skipped"].append({"path": paths[0], "reason": f"Claude Code session used {days:.0f} days ago"})
    # a project folder left with nothing in it goes too; the projects/ folder itself stays (a prune root is never
    # removed), and so does every memory folder, even an empty one, with the project folder that holds it
    out["prune_roots"] = [projects]
    out["prune_skip_dirs"] = [p for p in protected_roots(root) if os.path.isdir(p)]
    return out
