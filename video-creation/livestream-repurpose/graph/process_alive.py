"""process_alive.py: says whether a process is alive (cut from batch_graph.py, order D3-1).

It looks at this machine's real processes. Only batch_graph.pid_alive may call it: the checks set their fakes on that
name, and a call from anywhere else goes past them (test_batch_graph_faked_names.py fails on one).
"""
from __future__ import annotations

import os
import subprocess


def is_alive(pid: int | None) -> bool:
    if not pid:
        return False
    if os.name == "nt":
        r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True)
        return str(pid) in r.stdout
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False
