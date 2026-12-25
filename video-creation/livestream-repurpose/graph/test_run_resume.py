"""Pins what lets a stopped run of `run.py finish` and `run.py publish` go on days later (Mike's order D3-1, roadmap D3):
the checkpoint's database file, its thread and the state in it, the same before and after their code is cut into modules.
test_run_checkpoint.py does the same for `cut` and `tighten`.

The graphs are real LangGraph graphs with LangGraph's own SqliteSaver, but with two made-up nodes. The batches are
test_run_finish.py's and test_run_publish.py's.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_run_resume.py
"""
from __future__ import annotations

import sqlite3
from collections.abc import Generator, Mapping
from contextlib import closing
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph

from fake_segments import FakeSegments
from shorts_graph import FinishState, PublishState
from test_run_finish import batch_to_finish
from test_run_publish import batch_to_publish

STATES: dict[str, type] = {"finish": FinishState, "publish": PublishState}
BATCHES = {"finish": batch_to_finish, "publish": batch_to_publish}
FIRST_OUT = {"finish": "fillers_out", "publish": "frontier_out"}       # the key the segment's first node writes
SEGMENTS = pytest.mark.parametrize("segment", ["finish", "publish"])
NEEDS_A_CHECKPOINT = ("! (--resume needs a thread that already has a checkpoint; run without --resume for a fresh batch.)\n")


class TwoNodes:
    """A graph of the segment's own state, whose second node breaks as long as `broken` is set."""
    def __init__(self, segment: str) -> None:
        self.segment = segment
        self.broken = True
        self.ran: list[str] = []

    def build(self, *, checkpointer: Any) -> Any:           # Any: LangGraph's saver and compiled graph
        graph = StateGraph(STATES[self.segment])
        graph.add_node("first", self.first)
        graph.add_node("second", self.second)
        graph.add_edge(START, "first")
        graph.add_edge("first", "second")
        graph.add_edge("second", END)
        return graph.compile(checkpointer=checkpointer)

    def first(self, state: Mapping[str, Any]) -> dict[str, object]:
        self.ran.append("first")
        return {FIRST_OUT[self.segment]: {"log": "written by the first node"}}

    def second(self, state: Mapping[str, Any]) -> dict[str, object]:
        self.ran.append("second")
        if self.broken:
            raise RuntimeError("the PC went down")
        return {"status": "done", self.segment: {"batch": state["batch"], "clips": [e["slug"] for e in state["expected"]],
                                                 **state[FIRST_OUT[self.segment]]}}


@pytest.fixture(name="repo")
def made_up_repo(tmp_path: Path, segment: str) -> Generator[FakeSegments]:
    with BATCHES[segment](tmp_path) as repo:
        yield repo


@SEGMENTS
def test_a_stopped_run_goes_on_where_it_stopped(repo: FakeSegments, segment: str) -> None:
    graph = TwoNodes(segment)
    repo.builders[segment] = graph.build
    stopped = repo.call(segment, "--batch", "kaspa")
    assert repr(stopped.crash) == "RuntimeError('the PC went down')"
    assert (graph.ran, repo.records()) == (["first", "second"], [])
    graph.broken = False
    repo.now += timedelta(hours=5)
    resumed = repo.call(segment, "--batch", "kaspa", "--resume")
    assert (resumed.code, resumed.crash) == (0, None)
    assert f"\nthread: {segment}-kaspa-20261224 | checkpoints: graph_checkpoints.sqlite | RESUME\n" in resumed.said
    assert graph.ran == ["first", "second", "second"]
    record, = repo.records()
    assert record["thread"] == f"{segment}-kaspa-20261224"
    assert record["summary"] == {"batch": "kaspa", "clips": ["halving", "etf"], "log": "written by the first node"}
    assert [file for file in repo.files(repo.root) if ".sqlite" in file and "-wal" not in file and "-shm" not in file] == [
        "graph-data/graph_checkpoints.sqlite"]


@SEGMENTS
def test_on_another_day_the_thread_or_the_date_must_be_named(repo: FakeSegments, segment: str) -> None:
    graph = TwoNodes(segment)
    repo.builders[segment] = graph.build
    repo.call(segment, "--batch", "kaspa")
    graph.broken = False
    repo.now += timedelta(days=2)
    unnamed = repo.call(segment, "--batch", "kaspa", "--resume")
    assert type(unnamed.crash).__name__ == "EmptyInputError"            # that day's thread has no checkpoint
    assert unnamed.said.endswith(NEEDS_A_CHECKPOINT)
    named = {"finish": ["--thread", "finish-kaspa-20261224"], "publish": ["--date", "2026-12-24"]}[segment]
    assert repo.call(segment, "--batch", "kaspa", "--resume", *named).code == 0
    assert graph.ran == ["first", "second", "second"]


@SEGMENTS
def test_a_checkpoint_written_before_the_split_is_resumed(repo: FakeSegments, segment: str) -> None:
    """The checkpoint is written here as run.py wrote it before it was cut into modules: which file, which thread, the
    whole state, and nothing of today's code but the graph."""
    graph = TwoNodes(segment)
    repo.data.mkdir()
    before = {"finish": {"plan_path": "", "out_base": "o", "assets_root": "", "model": "medium", "force": False},
              "publish": {"run_date": "2026-12-24", "meta_path": "m", "out_root": "o", "dest_root": "d", "shorts_json": "s",
                          "progress_path": "p", "id_prefix": "", "only_slugs": "rates"}}[segment]
    with closing(sqlite3.connect(str(repo.data / "graph_checkpoints.sqlite"), check_same_thread=False)) as conn:
        app = graph.build(checkpointer=SqliteSaver(conn))
        with pytest.raises(RuntimeError, match="the PC went down"):
            app.invoke({"batch": "kaspa", **before, "test_sandbox": "", "stub": "", "status": "running",
                        "expected": [{"n": 3, "slug": "rates"}]},
                       config={"configurable": {"thread_id": f"{segment}-kaspa-20261224"}})
    graph.broken = False
    repo.builders[segment] = graph.build
    resumed = repo.call(segment, "--batch", "kaspa", "--resume")
    assert (resumed.code, resumed.crash) == (0, None)
    assert graph.ran == ["first", "second", "second"]
    record, = repo.records()
    assert record["summary"] == {"batch": "kaspa", "clips": ["rates"], "log": "written by the first node"}


@SEGMENTS
def test_a_resumed_run_is_checked_like_a_new_one(repo: FakeSegments, segment: str) -> None:
    repo.builders[segment] = TwoNodes(segment).build
    repo.call(segment, "--batch", "kaspa")
    gone, said = {"finish": (repo.shorts / "etf" / "etf-tightened.mp4", "! FATAL: etf: no tightened spine found under "),
                  "publish": (repo.renders / "4-etf.mp4", "! render missing for clip 4 (etf): ")}[segment]
    gone.unlink()
    call = repo.call(segment, "--batch", "kaspa", "--resume")
    assert call.code != 0
    assert call.said.splitlines()[-1].startswith(said)
    assert "graph built" not in call.said
