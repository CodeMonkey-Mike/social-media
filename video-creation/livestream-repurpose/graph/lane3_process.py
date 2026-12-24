"""lane3_process.py: keeps lane 3 running beside a batch (cut from batch_graph.py, order D3-1).

Lane 3 runs in a process of its own, `run.py lane3 --batch <b>` (its graph: lane3_graph.py), so it never waits for a gate
of lane 2. launch_lane3 starts that process near the beginning of the batch, and join_lane3 waits for it at the end, and
starts it once more if it died.

WHAT start_process STARTS IS REAL: a real agent, real images in Mike's ChatGPT, real writes to his posting queues. It is
the only function here that starts anything, everything it needs comes in as values, and the two nodes reach it only as
`tools.launch`: a stand-in set on batch_graph for `_launch_lane3_process` is what both of them get.

Everything the nodes ask or wait for comes in as `tools`. batch_graph.py makes it new for each call of a node, from the
names on that module at that moment: the checks set fakes there, and a copy in here would go past them
(test_batch_graph_faked_names.py).
"""
from __future__ import annotations

import os
import subprocess
import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from batch_build import PidAlive
from batch_state import BatchState
from clip_build import Beat
from intake_graph import now_iso
from livestream_types import BatchUpdate
from step_record import record_step

# Windows creation flags so a detached child survives this process ending at a gate.
_detached = 0
if os.name == "nt":
    _detached = subprocess.CREATE_NEW_PROCESS_GROUP | getattr(subprocess, "DETACHED_PROCESS", 0x8)


@dataclass(frozen=True)
class ProcessTools:
    """What the two nodes use from outside, for one call of a node."""
    pipelines: Callable[[str], dict[str, Any]]      # batch -> each lane's marker in batches.json, read now
    pid_file: Callable[[str], Path]                 # batch -> the file that holds its lane 3 process's pid
    log_file: Callable[[str], Path]                 # batch -> that process's log
    pid_alive: PidAlive
    launch: Callable[[str], int]                    # batch -> starts its lane 3 process, gives back the pid
    beat: Beat
    sleep: Callable[[float], None]


def start_process(batch: str, *, run_py: Path, folder: Path, log: Path, pid_file: Path, env: Mapping[str, str]) -> int:
    """Starts the batch's lane 3 in `folder`, detached, and gives back its pid, which `pid_file` holds from then on.
    What it prints goes into `log`."""
    lf = open(log, "a", encoding="utf-8")
    lf.write(f"\n===== lane3 launched by batch orchestrator @ {now_iso()} =====\n")
    lf.flush()
    proc = subprocess.Popen(
        [sys.executable, "-u", str(run_py), "lane3", "--batch", batch, "--resume"],
        stdout=lf, stderr=subprocess.STDOUT, cwd=str(folder), env=env,
        creationflags=_detached, close_fds=True)
    pid_file.write_text(str(proc.pid), encoding="utf-8")
    print(f"[batch] lane3 running concurrently: pid {proc.pid}, log {log}", flush=True)
    return proc.pid


def _pid_in(pid_file: Path) -> int:
    """The pid the file holds, 0 when it is empty."""
    return int(pid_file.read_text().strip() or 0)


def launch_lane3(state: BatchState, tools: ProcessTools) -> BatchUpdate:
    node = "launch_lane3"
    batch = state["batch"]
    if state.get("stub"):
        return {"steps": record_step(state, node, "stub")}
    if tools.pipelines(batch).get("repurpose") == "done":
        return {"steps": record_step(state, node, "skipped", "lane 3 already done")}
    old = tools.pid_file(batch)
    if old.is_file():
        pid = _pid_in(old)
        if tools.pid_alive(pid):
            return {"lane3_pid": pid,
                    "steps": record_step(state, node, "skipped", f"lane 3 already running pid {pid}")}
    pid = tools.launch(batch)
    return {"lane3_pid": pid, "steps": record_step(state, node, "ran", f"pid {pid}")}


def join_lane3(state: BatchState, tools: ProcessTools) -> BatchUpdate:
    """Wait for the concurrent Lane 3 process; relaunch it ONCE per invocation if it died
    before finishing. Lane 3 can never be silently forgotten past this node."""
    node = "join_lane3"
    batch = state["batch"]
    if state.get("stub"):
        return {"steps": record_step(state, node, "stub")}
    relaunched = False
    pid = state.get("lane3_pid")
    if not pid and tools.pid_file(batch).is_file():
        pid = _pid_in(tools.pid_file(batch))
    waited = 0
    while True:
        if tools.pipelines(batch).get("repurpose") == "done":
            return {"steps": record_step(state, node, "ran" if waited else "skipped",
                                         f"lane 3 done (waited {waited // 60} min)")}
        if tools.pid_alive(pid):
            tools.beat(state, node, f"waiting on lane 3 (pid {pid}, {waited // 60} min)")
            tools.sleep(30)
            waited += 30
            continue
        if relaunched:
            err = (f"lane 3 process ended without pipelines.repurpose=done (twice). Read "
                   f"{tools.log_file(batch)} and re-run `run.py lane3 --batch {batch} --resume`.")
            return {"status": "failed", "error": err, "steps": record_step(state, node, "failed", err)}
        print(f"[batch] {node}: lane 3 not running and not done — relaunching once", flush=True)
        pid = tools.launch(batch)
        relaunched = True
