"""step_routes.py: decides where a graph goes after a node (cut from batch_graph.py, order D3-1).

batch_graph.py's batch graph and lane 3's graph (lane3_graph.py) both make their conditional edges with it. In
batch_graph.py its name is `_after`.
"""
from __future__ import annotations

from collections.abc import Callable

from langgraph.graph import END

from batch_state import BatchState


def after(node: str, next_node: str, until_key: str | None = None) -> Callable[[BatchState], str]:
    """The route from `node`: the end when a step failed, straight to lane 3's join when the run was scoped to stop at
    `until_key`, else `next_node`.

    `route` is typed with the batch graph's state in lane 3's graph as well, and that is part of what it does: LangGraph
    gives a graph the keys of every state class its routes name, so a checkpoint of lane 3 holds those keys too."""
    def route(state: BatchState) -> str:
        if state.get("status") == "failed":
            return END
        if until_key and state.get("until") == until_key:
            return "join_lane3"
        return next_node
    return route
