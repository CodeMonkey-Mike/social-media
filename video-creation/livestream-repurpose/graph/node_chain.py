"""node_chain.py: builds a graph whose nodes run one after the other, each with a way out when it failed (cut from
shorts_graph.py, order D3-1).

The four segment graphs of Lane 2 (cut, tighten, finish, publish) all have this shape.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from itertools import pairwise
from typing import Any

from langgraph.graph import END, START, StateGraph


def chain_graph(state_class: type, nodes: Mapping[str, Callable[..., object]], checkpointer: Any) -> Any:
    """`nodes`: each node's function by its name, in the order they run. Any: LangGraph's saver and compiled graph."""
    g = StateGraph(state_class)
    for name, fn in nodes.items():
        g.add_node(name, fn)                 # default retry policy = none. Keep it.
    names = [*nodes]
    g.add_edge(START, names[0])
    for name, next_name in pairwise(names):
        g.add_conditional_edges(name, route_to(next_name), {next_name: next_name, "halt": END})
    g.add_edge(names[-1], END)
    return g.compile(checkpointer=checkpointer)


def route_to(next_name: str) -> Callable[[Mapping[str, object]], str]:
    """On to `next_name` while the run is running, out of the graph on any other status."""
    def route(state: Mapping[str, object]) -> str:  # not the state class: LangGraph would read it as the branch's input
        return next_name if state.get("status") == "running" else "halt"
    return route
