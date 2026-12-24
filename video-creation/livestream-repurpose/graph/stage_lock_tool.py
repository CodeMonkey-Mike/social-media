"""stage_lock_tool.py: takes or gives back a cross-process stage lock through its tool, shorts/_tooling/stage_lock.py
(cut from batch_graph.py, order D3-1).

THE LOCK IS REAL: every live build waits for it. Only batch_graph._stage_lock may call this: the checks set their fakes on
that name, and a call from anywhere else goes past them (test_batch_graph_faked_names.py fails on one).
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

STAGE_LOCK = Path(__file__).resolve().parents[2] / "shorts" / "_tooling" / "stage_lock.py"


def _command(action: str, stage: str, owner: str) -> list[str]:
    extra = ["--holder-pid", str(os.getpid()), "--timeout-min", "720"] if action == "acquire" else []
    return [sys.executable, "-u", str(STAGE_LOCK), action, stage, "--owner", owner] + extra


def ask_tool(action: str, stage: str, owner: str, *, folder: Path) -> int:
    """Acquire records THIS process as the holder: the slot is then broken only if the batch
    process dies, never for its age (a clip waiting out a ChatGPT image cap holds it for hours).
    Every clip's prep now waits on this one lock, so a waiter may queue behind several clips'
    images: the wait timeout is 12 h, not the tool's 3 h default."""
    r = subprocess.run(_command(action, stage, owner),
                       cwd=str(folder), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(f"[batch] stage_lock {action} {stage} ({owner}) exit {r.returncode}: "
              f"{(r.stdout or '').strip()[-300:]}", flush=True)
    return r.returncode
