"""Pins the shape of the four Lane 2 segment graphs (cut, tighten, finish, publish; Mike's order D3-1, roadmap D3): their
nodes, edges, routes and channels, and what each node gets. A run that was stopped days ago goes on by these names, so
they are the same before and after each graph has a module of its own.

LangGraph takes a node's input from its type hints, and passes over a name it can't resolve in silence: the node would
then get the graph's whole state by default, and nothing would say so. So the hints are resolved here too.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_shorts_graph_shape.py
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from itertools import pairwise
from typing import Any, NamedTuple, get_type_hints

import pytest
from langgraph.channels.last_value import LastValue

from fake_shorts import node
from shorts_graph import (CutState, FinishState, PublishState, TightenState, build_cut_graph, build_finish_graph,
                          build_publish_graph, build_tighten_graph)


class Shape(NamedTuple):
    build: Callable[[], Any]
    state: type
    nodes: list[str]                            # in the order they run
    keys: str                                   # the state's keys: those every run has, then the rest


SHAPES = {
    "cut": Shape(build_cut_graph, CutState, ["cut", "verify_cut", "finalize", "verify_finalize"], """
        batch master out_base plan_path registry_root run_date stub
        cut cut_out error expected finalize_out force master_geometry no_register note status test_sandbox"""),
    "tighten": Shape(build_tighten_graph, TightenState, ["tighten", "verify_tighten", "finalize", "verify_finalize"], """
        batch clip_plan_path master min_sil out_base plan_path stub transcript
        error expected finalize_out force master_geometry status subtitle test_sandbox tighten tighten_out title"""),
    "finish": Shape(build_finish_graph, FinishState, [
        "fillers", "verify_fillers", "transcribe", "verify_transcribe", "assets", "verify_assets", "finalize",
        "verify_finalize"], """
        assets_root batch out_base plan_path stub
        assets_out error expected fillers_out finalize_out finish force model status subtitle test_sandbox title
        transcribe_out"""),
    "publish": Shape(build_publish_graph, PublishState, [
        "frontier", "verify_frontier", "publish", "verify_publish", "lint", "verify_lint"], """
        batch dest_root id_prefix meta_path out_root progress_path run_date shorts_json stub
        error expected frontier_out lint_out only_slugs publish publish_out status test_sandbox"""),
}
EACH = pytest.mark.parametrize("shape", SHAPES.values(), ids=SHAPES)


@EACH
def test_one_node_after_the_other(shape: Shape) -> None:
    app = shape.build()
    assert [*app.nodes] == ["__start__", *shape.nodes]
    assert app.builder.edges == {("__start__", shape.nodes[0]), (shape.nodes[-1], "__end__")}
    assert {name: {branch: route.ends for branch, route in routes.items()}
            for name, routes in app.builder.branches.items()} == {
        name: {"route": {after: after, "halt": "__end__"}} for name, after in pairwise(shape.nodes)}


@EACH
def test_only_a_running_run_goes_on(shape: Shape) -> None:
    branches: Mapping[str, Mapping[str, Any]] = shape.build().builder.branches
    for name, after in pairwise(shape.nodes):
        route = branches[name]["route"]
        assert route.input_schema is None       # the route's own hint adds nothing to the state
        went = [route.path.func(state) for state in (
            {"status": "running"}, {"status": "failed"}, {"status": "done"}, {"status": None}, {"status": ""}, {})]
        assert went == [after, "halt", "halt", "halt", "halt", "halt"]


@EACH
def test_the_state(shape: Shape) -> None:
    app = shape.build()
    every_run, others = (line.split() for line in shape.keys.strip().split("\n", 1))
    assert sorted(shape.state.__dict__["__required_keys__"]) == every_run
    assert sorted(shape.state.__dict__["__optional_keys__"]) == others
    assert {*app.channels} == {*every_run, *others, "__start__", "__pregel_tasks",
                               *(f"branch:to:{name}" for name in shape.nodes)}
    assert {type(app.channels[key]) for key in (*every_run, *others)} == {LastValue}


@EACH
def test_every_node_gets_the_state_and_is_tried_once(shape: Shape) -> None:
    app = shape.build()
    for name in shape.nodes:
        spec = app.builder.nodes[name]
        assert (spec.input_schema, spec.retry_policy, spec.cache_policy) == (shape.state, None, None)
        hints = get_type_hints(node(app, name))     # raises on a name that can't be resolved
        assert hints["state"] is shape.state
        assert "return" in hints
