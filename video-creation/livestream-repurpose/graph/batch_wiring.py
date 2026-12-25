"""batch_wiring.py: wires the batch graph, which node runs after which (cut from batch_graph.py, order D3-1).

It gets the nodes from batch_graph.py, whose thin functions hand each one its tools, and has nothing of what a node does.
The story of the graph is told here: why it exists, its topology, and what each part of it is.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from langgraph.graph import END, START, StateGraph

from batch_state import BatchState
from step_routes import after

# Built 2026-09-10 after batch `kaspa`: the intake graph printed its LANE FRONTIER banner
# ("Lane 3's ONLY precondition is its plan file. Do not hold it for Lane 2.") and the
# human/Claude orchestrator still never invoked Lane 3. An advisory banner cannot stop a
# lane from being forgotten; only a graph that OWNS the DAG can. This is the "full batch
# orchestrator" the ORCHESTRATOR-PLAN's Phase 2 section deferred, built to the same rules
# as every segment: wrap, verify from disk, halt on failure, zero retries, SQLite
# checkpoints, stub mode, artifacts on disk are the contract.
#
# Topology (supervisor; peers never spawn peers):
#
#   START -> intake -> register -> launch_lane3 -> lane2_select -> lane2_cut
#         -> gate_4b (HITL: interrupt unless approved) -> lane2_tighten_plan -> lane2_tighten
#         -> gate_2nd (HITL) -> lane2_finish -> lane2_build =Send per short=> clip_build
#         -> lane2_build_join -> lane2_publish -> join_lane3 -> verify_batch -> END
#
#   * clip_build    = a SUBGRAPH, one run per short (map-reduce with Send): plan -> images ->
#                     image_check -> build, image_check looping back to images for a fix round.
#                     See "the per-short build SUBGRAPH" in clip_build.py.
#
#   * intake        = the Wave 1 intake graph, run as a subprocess (`run.py --source`).
#   * launch_lane3  = Lane 3 runs CONCURRENTLY as its own detached process
#                     (`run.py lane3 --batch <b>` = drafter agent -> repurpose graph ->
#                     visual-qa). It is fire-and-VERIFY: join_lane3 waits on it, re-launches
#                     it if it died, and verify_batch refuses DONE until
#                     batches.json pipelines.repurpose == "done". A lane can no longer be
#                     forgotten, and Lane 3 never waits behind a Lane 2 gate.
#   * Judgment steps spawn HEADLESS CLAUDE AGENTS (`claude -p --agent <name>`) the way
#     nodes spawn ffmpeg, then verify the agent's ARTIFACT from disk (never its chat text):
#     clip-strategist -> clip-plan.json · tighten-strategist -> tighten-plan.json ·
#     lane3-drafter -> <batch>-lane3-plan.json · remotion-builder -> 7-built PASS ·
#     publish-meta-author -> publish-meta.json · visual-qa -> report (non-fatal).
#   * The ONLY human gates are Mike's 4b review and 2nd review. They are literal LangGraph
#     interrupts: the run ends with exit code 2 and prints the resume command;
#     `run.py batch --batch <b> --resume --approve 4b [--delete 2,5]` continues.
#     Approvals are ALSO persisted in progress.json `gates`, so a fresh thread honours them.
#   * `--until 4b|2nd|finish|build|publish` scopes a run (e.g. "up to clip generation only"):
#     Lane 2 stops there, Lane 3 is still awaited, and the report says what was skipped.
#   * Every node is redo-safe: it derives "already done" from disk (phase strings written by
#     the segments themselves) and skips, so `--resume` and re-invocation are always safe.
#
# Known limitation: the dashboard heartbeat (lane_progress.json) is one file; while Lane 3
# runs concurrently its segments overwrite the supervisor's heartbeat and vice versa. The
# run LOG for each is authoritative (graph/data/batch-<b>.log, lane3-<b>.log).


def _after_launch(shorts_skipped: Callable[[BatchState], bool]) -> Callable[[BatchState], str]:
    """The route from launch_lane3. `shorts_skipped`: is this batch made without its shorts?"""
    def _after_launch_lane3(state: BatchState) -> str:
        if state.get("status") == "failed":
            return END
        return "join_lane3" if shorts_skipped(state) else "lane2_select"
    return _after_launch_lane3


def build_batch_graph(nodes: Mapping[str, Any], send_shorts: Callable[[BatchState], str | list[object]],
                      shorts_skipped: Callable[[BatchState], bool], checkpointer: Any) -> Any:
    """The graph around `nodes`: each node's name and its function, in the order they are added (Any: clip_build's is a
    compiled graph). `send_shorts` is the edge after lane2_build, one Send per short to build."""
    g = StateGraph(BatchState)
    for name, fn in nodes.items():
        g.add_node(name, fn)
    g.add_edge(START, "intake")
    g.add_conditional_edges("intake", after("intake", "register"))
    g.add_conditional_edges("register", after("register", "launch_lane3"))
    g.add_conditional_edges("launch_lane3", _after_launch(shorts_skipped))
    g.add_conditional_edges("lane2_select", after("lane2_select", "lane2_cut"))
    g.add_conditional_edges("lane2_cut", after("lane2_cut", "gate_4b", until_key="4b"))
    g.add_conditional_edges("gate_4b", after("gate_4b", "lane2_tighten_plan"))
    g.add_conditional_edges("lane2_tighten_plan", after("lane2_tighten_plan", "lane2_tighten"))
    g.add_conditional_edges("lane2_tighten", after("lane2_tighten", "gate_2nd", until_key="2nd"))
    g.add_conditional_edges("gate_2nd", after("gate_2nd", "lane2_finish"))
    g.add_conditional_edges("lane2_finish", after("lane2_finish", "lane2_build", until_key="finish"))
    # the build step: fan out one clip_build subgraph run per short (Send), fan back in at the join
    g.add_conditional_edges("lane2_build", send_shorts, ["clip_build", "lane2_build_join"])
    g.add_edge("clip_build", "lane2_build_join")
    g.add_conditional_edges("lane2_build_join", after("lane2_build_join", "lane2_publish", until_key="build"))
    g.add_conditional_edges("lane2_publish", after("lane2_publish", "join_lane3"))
    g.add_conditional_edges("join_lane3", after("join_lane3", "verify_batch"))
    g.add_edge("verify_batch", END)
    return g.compile(checkpointer=checkpointer)
