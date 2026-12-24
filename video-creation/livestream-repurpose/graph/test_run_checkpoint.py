"""Pins what lets a stopped run of `run.py cut` and `run.py tighten` go on days later (Mike's order D3-1, roadmap D3): the
checkpoint's database file, its thread and the state in it, the same before and after their code is cut into modules. And
when run.py loads the two scripts with the plan checks: when the subcommand runs, not before.

The graphs are real LangGraph graphs with LangGraph's own SqliteSaver, but with two made-up nodes. Everything else is
fake_segments.py's.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_run_checkpoint.py
"""
from __future__ import annotations

import importlib
import json
import sqlite3
import sys
from collections.abc import Generator, Mapping
from contextlib import closing
from datetime import timedelta
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph

import run
from fake_segments import GRAPH, FakeSegments, fake_segments
from shorts_graph import CutState, TightenState

STATES: dict[str, type] = {"cut": CutState, "tighten": TightenState}
SCRIPTS = {"cut": "cut_topics", "tighten": "tighten_clips"}     # each subcommand's script with the plan checks
SEGMENTS = pytest.mark.parametrize("segment", ["cut", "tighten"])
CLIP_PLAN = {"source_vertical": "media/kaspa VERTICAL.mp4", "topics": [{"topic_id": "t1", "hook_summary": "why"}],
             "clips": [{"clip_id": 1, "slug": "halving", "title": "The halving", "topic_id": "t1",
                        "segments": [{"start": 10, "end": 30}]}]}
TIGHTEN_PLAN = {"clips": [{"n": 1, "id": "halving", "removals": []}]}
WORDS = {"segments": [{"start": 0, "end": 60, "words": [{"start": 11, "end": 29}]}]}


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
        return {"finalize_out": {"dashboard": "made by the first node"}}

    def second(self, state: Mapping[str, Any]) -> dict[str, object]:
        self.ran.append("second")
        if self.broken:
            raise RuntimeError("the PC went down")
        summary = {"batch": state["batch"], "clips": len(state["expected"]), **state["finalize_out"]}
        return {"status": "done", self.segment: summary}


@pytest.fixture(name="repo")
def made_up_repo(tmp_path: Path) -> Generator[FakeSegments]:
    with fake_segments(tmp_path) as repo:
        repo.put_file(repo.shorts / "clip-plan.json", CLIP_PLAN)
        repo.put_file(repo.shorts / "tighten-plan.json", TIGHTEN_PLAN)
        stem = repo.master.stem
        repo.put_file(repo.repo / "video-creation" / "livestream-repurpose" / "transcripts" / stem / f"{stem}.json", WORDS)
        yield repo


# ── going on from a checkpoint ──────────────────────────────────────────────────────────────────────────────────────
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
    assert record["summary"] == {"batch": "kaspa", "clips": 1, "dashboard": "made by the first node"}
    assert [file for file in repo.files(repo.root) if ".sqlite" in file and "-wal" not in file and "-shm" not in file] == [
        "graph-data/graph_checkpoints.sqlite"]


@SEGMENTS
def test_on_another_day_the_thread_must_be_named(repo: FakeSegments, segment: str) -> None:
    graph = TwoNodes(segment)
    repo.builders[segment] = graph.build
    repo.call(segment, "--batch", "kaspa")
    graph.broken = False
    repo.now += timedelta(days=2)
    unnamed = repo.call(segment, "--batch", "kaspa", "--resume")
    assert type(unnamed.crash).__name__ == "EmptyInputError"            # that day's thread has no checkpoint
    assert unnamed.said.endswith("! (--resume needs a thread that already has a checkpoint; run without --resume for a "
                                 "fresh batch.)\n")
    named = repo.call(segment, "--batch", "kaspa", "--resume", "--thread", f"{segment}-kaspa-20261224")
    assert named.code == 0
    assert graph.ran == ["first", "second", "second"]


@SEGMENTS
def test_a_checkpoint_written_before_the_split_is_resumed(repo: FakeSegments, segment: str) -> None:
    """The checkpoint is written here as run.py wrote it before it was cut into modules: which file, which thread, the
    whole state, and nothing of today's code but the graph."""
    graph = TwoNodes(segment)
    repo.data.mkdir()
    before = {"batch": "kaspa", "plan_path": "p", "master": "m", "out_base": "o", "stub": "", "status": "running",
              "expected": [{"n": 1, "slug": "halving"}, {"n": 2, "slug": "etf"}, {"n": 3, "slug": "rates"}]}
    with closing(sqlite3.connect(str(repo.data / "graph_checkpoints.sqlite"), check_same_thread=False)) as conn:
        app = graph.build(checkpointer=SqliteSaver(conn))
        with pytest.raises(RuntimeError, match="the PC went down"):
            app.invoke(before, config={"configurable": {"thread_id": f"{segment}-kaspa-20261224"}})
    graph.broken = False
    repo.builders[segment] = graph.build
    resumed = repo.call(segment, "--batch", "kaspa", "--resume")
    assert (resumed.code, resumed.crash) == (0, None)
    assert graph.ran == ["first", "second", "second"]
    record, = repo.records()
    assert record["summary"] == {"batch": "kaspa", "clips": 3, "dashboard": "made by the first node"}


@SEGMENTS
def test_a_resumed_run_is_checked_like_a_new_one(repo: FakeSegments, segment: str) -> None:
    repo.builders[segment] = TwoNodes(segment).build
    repo.call(segment, "--batch", "kaspa")
    repo.master.unlink()
    call = repo.call(segment, "--batch", "kaspa", "--resume")
    assert call.code == 1
    assert call.said.endswith("! vertical master not found: <root>/repo/media/kaspa VERTICAL.mp4\n")


# ── the table, and when the scripts are loaded ──────────────────────────────────────────────────────────────────────
def test_the_table_of_subcommands() -> None:
    assert [*run.SEGMENTS] == ["cut", "tighten", "finish", "publish", "repurpose", "post", "batch", "lane3", "status"]


def test_run_py_comes_without_the_scripts(monkeypatch: pytest.MonkeyPatch) -> None:
    """`run.py status` never loads them: run.py and every module beside it, loaded anew, doesn't."""
    monkeypatch.setattr(sys, "path", [*sys.path])
    for name, module in [*sys.modules.items()]:
        if name in SCRIPTS.values() or Path(vars(module).get("__file__") or "").parent == GRAPH:
            monkeypatch.delitem(sys.modules, name)
    anew = importlib.import_module("run")
    assert anew is not run
    assert not sys.modules.keys() & {*SCRIPTS.values()}


@SEGMENTS
def test_a_subcommand_loads_its_script_before_it_reads_its_options(repo: FakeSegments, monkeypatch: pytest.MonkeyPatch,
                                                                  segment: str) -> None:
    monkeypatch.setitem(sys.modules, SCRIPTS[segment], ModuleType(SCRIPTS[segment]))    # one without the plan checks
    call = repo.call(segment, "--help")
    assert (call.said, type(call.crash)) == ("", ImportError)
    assert sys.path[0] == str(GRAPH.parent / "scripts")


@SEGMENTS
def test_the_plan_checks_are_the_scripts_own(repo: FakeSegments, monkeypatch: pytest.MonkeyPatch, segment: str) -> None:
    """What the subcommand asks its script, and with what."""
    asked: list[object] = []

    def validate_plan(*args: object) -> None:
        asked.append(["validate_plan", *args])

    def validate_tighten_plan(*args: object) -> dict[str, dict[str, float]]:
        asked.append(["validate_tighten_plan", *args])
        return {"halving": {"tight_s": 1.23456, "kept_voiced_s": 0.98765}}

    def dur(path: str) -> list[str]:
        return ["length of", path]

    def load_words(path: str) -> list[str]:
        return ["words of", path]
    script = ModuleType(SCRIPTS[segment])
    vars(script).update(validate_plan=validate_plan, validate_tighten_plan=validate_tighten_plan,
                        dur=dur, load_words=load_words)
    monkeypatch.setitem(sys.modules, SCRIPTS[segment], script)
    repo.final = {"status": "failed"}
    repo.call(segment, "--batch", "kaspa")
    master = str(repo.master)
    words = str(repo.repo / "video-creation" / "livestream-repurpose" / "transcripts" / "kaspa VERTICAL"
                / "kaspa VERTICAL.json")
    invoked, = repo.invoked
    assert json.loads(json.dumps(asked)) == (
        [["validate_plan", CLIP_PLAN, master]] if segment == "cut" else
        [["validate_tighten_plan", TIGHTEN_PLAN, CLIP_PLAN, ["length of", master], ["words of", words]]])
    assert invoked.given["expected"] == (
        [{"n": 1, "slug": "halving", "sum_s": 20.0}] if segment == "cut" else
        [{"n": 1, "slug": "halving", "tight_s": 1.235, "kept_voiced_s": 0.988}])
