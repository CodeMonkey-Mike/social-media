"""Pins the batch graph of batch_graph.py as a whole (Mike's order D3-1, roadmap D3): its shape as a table, and a batch
that goes from its recording to its end over both of Mike's gates: the same before and after that code is cut into
modules.

The run is made up from end to end (fake_batch.py): no agent, no segment and no process starts, and the validators of the
cutter and the tightener and the evals record are stand-ins. It compares the whole text the run prints, stand-ins
included, so the order of everything is pinned, also inside a node. What goes on inside the build step is left out, its
shorts are built already: scripts/check-lane2-build.py proves it.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_batch_whole_run.py
"""
from __future__ import annotations

import json
import sqlite3
import sys
from collections.abc import Generator
from contextlib import closing
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START
from langgraph.types import Command

import batch_graph as bg
from fake_batch import Answer, FakeBatch, built, fake_batch, says, short

# node -> (the condition after it, the node it goes on to, the --until that ends lane 2 there).
AFTER: dict[str, tuple[str, str, str | None]] = {
    "intake": ("route", "register", None),
    "register": ("route", "launch_lane3", None),
    "launch_lane3": ("_after_launch_lane3", "lane2_select", None),
    "lane2_select": ("route", "lane2_cut", None),
    "lane2_cut": ("route", "gate_4b", "4b"),
    "gate_4b": ("route", "lane2_tighten_plan", None),
    "lane2_tighten_plan": ("route", "lane2_tighten", None),
    "lane2_tighten": ("route", "gate_2nd", "2nd"),
    "gate_2nd": ("route", "lane2_finish", None),
    "lane2_finish": ("route", "lane2_build", "finish"),
    "lane2_build": ("_send_clips", "lane2_build_join", None),       # with no short to build: else one Send for each
    "lane2_build_join": ("route", "lane2_publish", "build"),
    "lane2_publish": ("route", "join_lane3", None),
    "join_lane3": ("route", "verify_batch", None),
}
ALWAYS = {(START, "intake"), ("clip_build", "lane2_build_join"), ("verify_batch", END)}
STEPS = ["intake", "register", "launch_lane3", "lane2_select", "lane2_cut", "gate_4b", "lane2_tighten_plan",
         "lane2_tighten", "gate_2nd", "lane2_finish", "lane2_build", "lane2_publish", "join_lane3", "verify_batch"]


@pytest.fixture(name="batch")
def made_up_batch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[FakeBatch]:
    """The batch `kaspa`, with stand-ins for the modules the nodes import when they run as well."""
    def validate_plan(plan: dict[str, Any], master: str) -> float:
        print(f"<cutter checks {len(plan['clips'])} clips of {Path(master).name}>")
        return 2700.4

    def validate_tighten_plan(plan: dict[str, Any], clip_plan: dict[str, Any], length: float, words: str) -> None:
        there = (tmp_path / "shorts" / "kaspa" / "tighten-plan.json").exists()
        print(f"<tightener checks {len(plan['clips'])} of {len(clip_plan['clips'])} clips, {length}, {words}, "
              f"on disk: {there}>")

    def fell_back(log: Path, offset: int, limit_re: object) -> bool:
        print(f"<evals reads {log.name} from {offset}>")
        return False

    def stamp_selection(*args: object, **kwargs: object) -> str:
        return "abc123"

    def record_gate(name: str, gate: str, plan: dict[str, Any], missed: str | None = None) -> dict[str, int]:
        print(f"<evals records {gate}: {[c['clip_id'] for c in plan['clips']]} kept, missed {missed}>")
        return {"kept": len(plan["clips"]), "killed": 0, "missed": 0, "already": 0}

    def dur(video: str) -> float:
        return 2700.4

    def load_words(file: str) -> str:
        return Path(file).name
    stand_ins: dict[str, dict[str, object]] = {
        "cut_topics": {"validate_plan": validate_plan},
        "tighten_clips": {"dur": dur, "load_words": load_words, "validate_tighten_plan": validate_tighten_plan},
        "clip_evals": {"fell_back": fell_back, "stamp_selection": stamp_selection, "record_gate": record_gate}}
    for name, functions in stand_ins.items():
        module = ModuleType(name)
        vars(module).update(functions)
        monkeypatch.setitem(sys.modules, name, module)
    with fake_batch(tmp_path) as batch:
        yield batch


# ── the graph's shape ───────────────────────────────────────────────────────────────────────────────────────────────
def test_the_graph_is_this_table() -> None:
    builder = bg.build_batch_graph().builder
    assert {node: list(branches) for node, branches in builder.branches.items()} == {
        node: [condition] for node, (condition, _, _) in AFTER.items()}
    assert builder.edges == ALWAYS
    assert set(builder.nodes) == {*AFTER, "clip_build", "verify_batch"}
    assert set(builder.channels) == set(bg.BatchState.__annotations__)


@pytest.mark.parametrize("node", AFTER)
def test_where_the_graph_goes_after_a_node(batch: FakeBatch, node: str) -> None:
    condition, onward, stops_at = AFTER[node]
    route = bg.build_batch_graph().builder.branches[node][condition].path.func
    for until in ("", *bg.UNTIL_STAGES):
        assert route(batch.state(until=until)) == ("join_lane3" if until == stops_at else onward)
    assert route(batch.state()) == route(batch.state(status="running")) == onward
    if node != "lane2_build":                       # it has no failure of its own: the join finds what went wrong
        assert route(batch.state(status="failed", until=stops_at, skip_shorts=True)) == END


@pytest.mark.parametrize(("entry", "extras", "onward"), [
    (None, {}, "lane2_select"), ({}, {"skip_shorts": False}, "lane2_select"),
    ({"pipelines": None}, {}, "lane2_select"), ({"pipelines": {"shorts": "active"}}, {}, "lane2_select"),
    (None, {"skip_shorts": True}, "join_lane3"), ({"pipelines": {"shorts": "active"}}, {"skip_shorts": True}, "join_lane3"),
    ({"pipelines": {"shorts": "skip"}}, {}, "join_lane3")])
def test_a_batch_without_shorts_goes_from_lane_threes_start_to_its_end(
        batch: FakeBatch, entry: dict[str, object] | None, extras: dict[str, object], onward: str) -> None:
    route = bg.build_batch_graph().builder.branches["launch_lane3"]["_after_launch_lane3"].path.func
    batch.put(batch.registry, {"batches": [] if entry is None else [{"batch": "kaspa", **entry}]})
    assert route(batch.state(**extras)) == onward


# ── whole runs ──────────────────────────────────────────────────────────────────────────────────────────────────────
def invoke(batch: FakeBatch, given: object, *answers: Answer) -> dict[str, Any]:
    """One `run.py batch`: a graph of its own on the checkpoints in the file."""
    batch.answers = [*answers]
    config = {"configurable": {"thread_id": "batch-kaspa"}, "recursion_limit": 200}
    with closing(sqlite3.connect(str(batch.root / "checkpoints.sqlite"), check_same_thread=False)) as db:
        final = bg.build_batch_graph(checkpointer=SqliteSaver(db)).invoke(given, config)
    assert batch.answers == []                      # every agent and segment that was planned did run
    return final


def statuses(final: dict[str, Any]) -> dict[str, str]:
    return {node: step["status"] for node, step in final["steps"].items()}


def begins(batch: FakeBatch, **extras: object) -> bg.BatchState:
    return batch.state(steps={}, status="running", **extras)


def test_a_stub_run_goes_through_every_node_in_order(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    final = invoke(batch, begins(batch, stub="ok"), *[says(0)] * 5)
    assert statuses(final) == dict.fromkeys(STEPS, "stub")
    assert (final["status"], final["summary"]) == ("done", {"stub": True})
    printed = [line.split()[1].rstrip(":") for line in capsys.readouterr().out.splitlines() if line.startswith("[batch]")]
    assert printed == STEPS


def test_a_node_that_fails_ends_the_run(batch: FakeBatch) -> None:
    final = invoke(batch, begins(batch, stub="ok"), says(0), says(1, "STUB fail"))
    assert statuses(final) == {**dict.fromkeys(STEPS[:4], "stub"), "lane2_cut": "failed"}
    assert (final["status"], final["error"]) == ("failed", "STUB fail")


class Night:
    """The recording `Kaspa Night`, and the work on it."""
    def __init__(self, batch: FakeBatch) -> None:
        self.batch = batch
        self.folder = batch.root / "media" / "Kaspa Night"
        self.source = str(self.folder / "raw.mkv")
        self.stem = "Kaspa Night LOW BPS VERTICAL"
        self.log = batch.root / "data" / "agent-clip-strategist-kaspa.log"
        batch.put(batch.registry, {"batches": []})
        batch.put(self.log, "an older run")
        batch.pids, batch.polls = [777], {777: 1}

    def intake(self) -> tuple[int, str]:
        texts = self.batch.root / "transcripts" / self.stem
        for path in (self.folder / f"{self.stem}.mp4", texts / f"{self.stem}_plain.txt", texts / f"{self.stem}.json"):
            self.batch.put(path, "made by the intake")
        self.batch.put(self.batch.longs, {"longs": [{"id": "1-kaspa"}]})
        return 0, "ok"

    def select(self) -> tuple[int, str]:
        """The strategist's log grows while it works, as agent_run.py's does."""
        self.batch.put(self.log, "an older run, and this one")
        return 0, json.dumps({"clips": [{"clip_id": n, "slug": f"clip-{n}"} for n in (1, 2)]})

    def cut(self) -> tuple[int, str]:
        self.batch.put_shorts(short(1, "4-cut"), short(2, "4-cut"))
        return 0, "ok"

    def plan_tightening(self) -> tuple[int, str]:
        """It works past midnight."""
        self.batch.day = "2026-12-24"
        return 0, json.dumps([{"id": "clip-1", "n": 1, "removals": []}])

    def phase(self, phase: str, *rows: dict[str, Any]) -> Answer:
        def segment() -> tuple[int, str]:
            held = json.loads(self.batch.progress.read_text(encoding="utf-8"))
            self.batch.put(self.batch.progress, {**held, "phase": phase, "clips": [*rows] or held["clips"]})
            return 0, "ok"
        return segment

    def meta(self) -> tuple[int, str]:
        self.batch.put(self.batch.meta, {"clips": [{"slug": "clip-1"}]})
        return 0, "written"

    def publish(self) -> tuple[int, str]:
        self.batch.put_queue("clip-1", ident="short-20261224-1")
        self.batch.on_beat = self.lane3_ends        # the next heartbeat is the one of the wait for lane 3
        return 0, "ok"

    def lane3_ends(self) -> None:
        entry = json.loads(self.batch.registry.read_text(encoding="utf-8"))["batches"][0]
        self.batch.put(self.batch.registry, {"batches": [{**entry, "pipelines": {**entry["pipelines"],
                                                                                 "repurpose": "done"}}]})


def approves(gate: str, delete: list[int], missed: str | None) -> object:
    """`run.py batch --batch kaspa --resume --approve <gate> --delete ... --missed ...`"""
    return Command(resume={"approve": gate, "delete": delete, "missed": missed}, update={"max_builders": 2})


def test_a_batch_goes_from_its_recording_to_its_end_over_both_gates(batch: FakeBatch,
                                                                    capsys: pytest.CaptureFixture[str]) -> None:
    night = Night(batch)
    final = invoke(batch, begins(batch, source=night.source, approve=[]), night.intake, night.select, night.cut)
    assert statuses(final) == {**dict.fromkeys(STEPS[:5], "ran")}
    assert final["__interrupt__"][0].value["gate"] == "4b"
    chosen = "[batch] persisted agent-returned JSON -> "
    assert capsys.readouterr().out.splitlines() == [
        "<beat intake: checking intake artifacts>",
        f"<intake segment {['--source', night.source, '--min-sil', '0.5']}>", "[batch] intake: ran",
        "[batch] register: ran — batches.json entry created",
        "<process 777 started>", f"[batch] lane3 running concurrently: pid 777, log {batch.lane3_log}",
        "[batch] launch_lane3: ran — pid 777",
        "<beat lane2_select: clip-strategist selecting clips>",
        "<lane2_select agent clip-strategist, log agent-clip-strategist-kaspa.log, marker None>",
        chosen + str(batch.folder / "clip-plan.json"), f"<cutter checks 2 clips of {night.stem}.mp4>",
        "<evals reads agent-clip-strategist-kaspa.log from 12>",
        "[batch] lane2_select: ran — 2 clips planned; evals: prompt abc123",
        "<lane2_cut segment ['cut', '--batch', 'kaspa']>", "[batch] lane2_cut: ran — 2 clips cut",
        "<beat gate_4b: WAITING on Mike's 4b review>"]

    final = invoke(batch, approves("4b", [2], "none"), night.plan_tightening, night.phase("5B-desilenced"))
    assert statuses(final) == {**dict.fromkeys(STEPS[:8], "ran")}
    assert final["__interrupt__"][0].value["gate"] == "2nd"
    assert capsys.readouterr().out.splitlines() == [
        "<beat gate_4b: WAITING on Mike's 4b review>",          # LangGraph runs the node again from its first line
        "<evals records 4b: [1] kept, missed none>",
        "[batch] gate_4b: ran — approved on resume; deleted [2]; evals: 1 kept, 0 killed, 0 missed",
        "<beat lane2_tighten_plan: tighten-strategist group 1/1>",
        "<lane2_tighten_plan agent tighten-strategist, log agent-tighten-strategist-kaspa.log, marker None>",
        chosen + str(batch.folder / "tighten-plan.part1.json"),
        f"<tightener checks 1 of 1 clips, 2700.4, {night.stem}.json, on disk: False>",
        "[batch] lane2_tighten_plan: ran — 1 clips planned from 1 part(s)",
        "<lane2_tighten segment ['tighten', '--batch', 'kaspa', '--min-sil', '0.25']>",
        "[batch] lane2_tighten: ran — 5B-desilenced",
        "<beat gate_2nd: WAITING on Mike's 2nd review>"]
    tighten_plan = json.loads((batch.folder / "tighten-plan.json").read_text(encoding="utf-8"))
    assert tighten_plan["authored_by"].endswith("batch orchestrator 2026-12-24")

    final = invoke(batch, approves("2nd", [], None), night.phase("6-transcribed", built(1)), night.meta, night.publish)
    lanes = {"batch": "kaspa", "lane1_longform": "queued", "lane2_shorts": "published", "lane2_clips": 1,
             "lane3_repurpose": "done", "until": ""}
    assert (final["status"], {k: v for k, v in final["summary"].items() if k != "lane3_queued"}) == ("done", lanes)
    assert statuses(final) == {**dict.fromkeys(STEPS, "ran"), "lane2_build": "skipped"}
    assert capsys.readouterr().out.splitlines() == [
        "<beat gate_2nd: WAITING on Mike's 2nd review>", "<evals records 2nd: [1] kept, missed None>",
        "[batch] gate_2nd: ran — approved on resume; deleted []; evals: 1 kept, 0 killed",
        "<lane2_finish segment ['finish', '--batch', 'kaspa']>",
        "[batch] lane2_finish: ran — 6-transcribed, render-assets staged",
        "[batch] lane2_build: skipped — every surviving clip is 7-built PASS",
        "<beat lane2_publish: publish-meta-author drafting hooks/captions/tags>",
        "<lane2_publish agent publish-meta-author, log agent-publish-meta-kaspa.log, marker None>",
        "<lane2_publish segment ['publish', '--batch', 'kaspa', '--date', '2026-12-24']>",
        "[batch] lane2_publish: ran — staged 1 clip(s) under date 2026-12-24; 1 queued total",
        "<pid 777 running: True; markers []>", "<beat join_lane3: waiting on lane 3 (pid 777, 0 min)>", "<sleep 30>",
        "[batch] join_lane3: ran — lane 3 done (waited 0 min)", "[batch] verify_batch: ran"]
