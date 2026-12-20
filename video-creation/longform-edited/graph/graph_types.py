"""graph_types.py: the types the longform-edited graphs share (order D1-6, 2026-12-19).

A node returns only the part of the state it changes, and LangGraph merges that part in. NodeUpdate is that part: the
keys a node of the longform, vertical, short or YT post graph really returns. common.py's fail_node, gate and
placeholder build one, and a node declared to return one has every key it returns checked, so a misspelled key fails
the type check.

common.py imports this module for real, never under TYPE_CHECKING: LangGraph reads each node's type hints when it
builds a graph, and a name it can't resolve makes it skip the node's input schema. So this module imports nothing from
the graphs.
"""
from typing import TypedDict


class NodeUpdate(TypedDict, total=False):
    steps: dict[str, dict[str, str]]   # common.record_step: {node: {"status", "detail", "at"}}
    status: str                        # "failed" (common.fail_node), or "done" from a lane's last node
    error: str                         # common.fail_node: "<node>: <why>", then the tail of the output
