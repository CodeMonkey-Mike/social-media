"""step_record.py: records what a node did, its step (cut from batch_graph.py, order D3-1).

Every node of batch_graph.py's batch graph and Lane 3 graph ends in it, also those cut into modules of their own. In
batch_graph.py its name is `_step`.
"""
from __future__ import annotations

from batch_state import BatchState, Lane3State
from intake_graph import now_iso


def record_step(state: BatchState | Lane3State, node: str, status: str, detail: str = "") -> dict[str, dict[str, str]]:
    """Prints the step, and gives back the run's steps with it in: the node returns them as its `steps`."""
    steps = dict(state.get("steps") or {})
    steps[node] = {"status": status, "detail": detail, "at": now_iso()}
    print(f"[batch] {node}: {status}{(' — ' + detail) if detail else ''}", flush=True)
    return steps
