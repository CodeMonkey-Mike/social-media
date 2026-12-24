"""Pins how the shorts of a batch take turns in batch_graph.py's build step (Mike's order D3-1, roadmap D3), the same
before and after that code is cut into modules: the two limits on shorts at once (`max_prep` for plan, images and
image_check, `max_builders` for build), the turn order for the ChatGPT browser, and the way through the four nodes.

The limits are kept per batch for as long as the process runs, so each test has a batch of its own (fake_clip_build.py).
A node that has to wait runs in a thread of its own; every wait here has an end. scripts/check-lane2-build.py pins the
same limits with six shorts in the whole batch graph. Nothing live runs.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_clip_build_limits.py
"""
from __future__ import annotations

import json
import threading
import time
from collections.abc import Callable, Generator, Mapping
from pathlib import Path
from typing import Any, cast

import pytest

import batch_graph as bg
from fake_clip_build import FakeShort, fake_short

ENDS_S = 10.0       # a call that may go on ends well within this
WAITS_S = 0.15      # a call still running after this is one that waits


@pytest.fixture(name="short")
def made_up_short(tmp_path: Path) -> Generator[FakeShort]:
    with fake_short(tmp_path) as short:
        yield short


class Running:
    """A call in a thread of its own."""

    def __init__(self, call: Callable[[], object]) -> None:
        self._ended = threading.Event()
        self.out: object = None

        def run() -> None:
            self.out = call()
            self._ended.set()
        threading.Thread(target=run, daemon=True).start()

    def ends(self) -> bool:
        return self._ended.wait(ENDS_S)

    def waits(self) -> bool:
        return not self._ended.wait(WAITS_S)


def planned(short: FakeShort, n: int) -> FakeShort:
    """Short `n` of the same batch, with a plan on disk that asks for no images."""
    other = short if n == 1 else FakeShort(short.root, batch=short.batch, n=n, slug=f"clip-{n}")
    other.plan.write_text("| beat | image |", encoding="utf-8")
    other.put("[]")
    return other


def plan(short: FakeShort, **numbers: object) -> Running:
    """The short's plan step, which ends at once when there is a slot for it. `numbers`: the limits in its state."""
    return Running(lambda: bg.clip_plan(short.state(**numbers)))


# ── max_prep: shorts in plan, images and image_check at once ────────────────────────────────────────────────────────
PLAN, IMAGES, CHECK = bg.clip_plan, bg.clip_images, bg.clip_image_check


@pytest.mark.parametrize("steps", [[PLAN], [IMAGES], [CHECK], [PLAN, IMAGES, CHECK, IMAGES]])
def test_a_short_holds_one_slot_from_whichever_step_it_starts_at_until_its_build(
        short: FakeShort, steps: list[Callable[[bg.ClipBuildState], Mapping[str, object]]]) -> None:
    planned(short, 1).put(short.items(), "ab")
    state = short.state(max_prep=1)
    for step in steps:
        assert Running(lambda step=step: step(state)).ends()        # it never waits for a second slot
    two = plan(planned(short, 2), max_prep=1)
    assert two.waits()
    bg.clip_build_short(state)
    assert two.ends()


def test_a_build_gives_back_nothing_when_its_short_holds_no_slot(short: FakeShort) -> None:
    assert plan(planned(short, 1), max_prep=1).ends()
    bg.clip_build_short(planned(short, 2).state(max_prep=1))        # a run resumed at its build
    assert plan(planned(short, 3), max_prep=1).waits()              # short 1 still has the one slot


@pytest.mark.parametrize("step", [PLAN, IMAGES, CHECK])
def test_a_failed_short_gives_its_slot_back(
        short: FakeShort, step: Callable[[bg.ClipBuildState], Mapping[str, object]]) -> None:
    assert step(short.state(max_prep=1, round=1, remake=True, items=short.items())).get("error")
    assert plan(planned(short, 2), max_prep=1).ends()


@pytest.mark.parametrize(("numbers", "at_once"), [
    ({}, 4), ({"max_prep": None}, 4), ({"max_prep": 0}, 4), ({"max_prep": 2}, 2), ({"max_prep": -1}, 1)])
def test_a_run_resumed_without_a_fan_out_takes_the_limit_from_its_state(
        short: FakeShort, numbers: dict[str, object], at_once: int) -> None:
    for n in range(1, at_once + 1):
        assert plan(planned(short, n), **numbers).ends()
    last = plan(planned(short, 9), max_prep=9)      # the first short's numbers are the batch's
    assert last.waits()
    bg.clip_build_short(short.state())
    assert last.ends()


# ── max_builders: builds at once ────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("numbers", "at_once"), [({}, 2), ({"max_builders": 1}, 1), ({"max_builders": 3}, 3)])
def test_a_short_waits_for_a_builder_without_its_prep_slot(
        short: FakeShort, numbers: dict[str, object], at_once: int) -> None:
    release = threading.Event()

    def build() -> tuple[int, str]:
        assert release.wait(ENDS_S)
        return 0, "built"
    short.agent = build
    builds: list[Running] = []
    for n in range(1, at_once + 2):                 # one more than may build at once, all through one prep slot
        one = planned(short, n)
        assert plan(one, max_prep=1, **numbers).ends()
        builds.append(Running(lambda one=one: bg.clip_build_short(one.state(max_prep=1, **numbers))))
    assert plan(planned(short, 9), max_prep=1).ends()
    assert builds[-1].waits() and len(short.asked) == at_once
    release.set()
    assert all(b.ends() for b in builds) and len(short.asked) == at_once + 1


def test_a_builder_that_breaks_lets_the_next_one_build(short: FakeShort) -> None:
    def breaks() -> tuple[int, str]:
        raise OSError("claude is not installed")
    short.agent = breaks
    for _ in range(3):
        assert Running(lambda: bg.clip_build_short(short.state(max_builders=1))).ends()


# ── the fan-out makes the limits fresh ──────────────────────────────────────────────────────────────────────────────
def fan_out(short: FakeShort, shorts: int, max_prep: int) -> None:
    rows = [{"n": n, "slug": f"clip-{n}", "phase": "6-transcribed"} for n in range(1, shorts + 1)]
    (short.project / "progress.json").write_text(json.dumps({"clips": rows}), encoding="utf-8")
    out = bg.lane2_build(cast(bg.BatchState, {"batch": short.batch, "source": None, "max_prep": max_prep}))
    assert cast(dict[str, Any], out.get("build_plan"))["max_prep"] == max_prep


def test_a_batch_driven_again_gets_its_new_limits(short: FakeShort, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("BATCH_MAX_PREP", raising=False)
    monkeypatch.delenv("BATCH_MAX_BUILDERS", raising=False)
    one, two, three, four = (planned(short, n) for n in (1, 2, 3, 4))
    fan_out(short, 3, max_prep=1)
    assert plan(one, max_prep=4).ends()
    assert plan(two, max_prep=4).waits()
    fan_out(short, 3, max_prep=2)                   # nobody holds a slot any more, and there are two
    assert plan(one).ends()
    assert plan(three).ends()
    assert plan(four).waits()


# ── the turn order for the ChatGPT browser ──────────────────────────────────────────────────────────────────────────
def test_a_remake_goes_first_then_first_come_first_served() -> None:
    turns = bg.ChatGPTTurns()
    order: list[str] = []

    def take(name: str, remake: bool) -> None:
        with turns.turn(remake=remake):
            order.append(name)

    waiting: list[Running] = []
    with turns.turn(remake=False):
        for name, remake in (("first round 1", False), ("first round 2", False), ("remake 1", True),
                             ("first round 3", False), ("remake 2", True)):
            waiting.append(Running(lambda name=name, remake=remake: take(name, remake)))
            until = time.monotonic() + ENDS_S
            while len(vars(turns)["_waiting"]) < len(waiting):      # it is in the queue: the next one comes after it
                assert time.monotonic() < until
                time.sleep(0.001)
        assert order == []
    assert all(w.ends() for w in waiting)
    assert order == ["remake 1", "remake 2", "first round 1", "first round 2", "first round 3"]


def test_a_turn_that_breaks_is_over() -> None:
    turns = bg.ChatGPTTurns()
    with pytest.raises(OSError), turns.turn(remake=True):
        raise OSError

    def one_more() -> None:
        with turns.turn(remake=False):
            pass
    assert Running(one_more).ends()


# ── the way through the four nodes ──────────────────────────────────────────────────────────────────────────────────
def test_the_subgraphs_nodes_and_edges() -> None:
    app = bg.build_clip_graph()
    drawn = app.get_graph()
    assert list(drawn.nodes) == ["__start__", "plan", "images", "image_check", "build", "__end__"]
    assert sorted((e.source, e.target, e.conditional) for e in drawn.edges) == [
        ("__start__", "plan", False), ("build", "__end__", False),
        ("image_check", "__end__", True), ("image_check", "build", True), ("image_check", "images", True),
        ("images", "__end__", True), ("images", "build", True), ("images", "image_check", True),
        ("plan", "__end__", True), ("plan", "images", True)]
    # LangGraph took each node's input from its type hint: an unresolved one falls back to the whole graph's state
    assert {name: node.input_schema for name, node in app.builder.nodes.items()} == dict.fromkeys(
        ("plan", "images", "image_check", "build"), bg.ClipBuildState)


@pytest.mark.parametrize(("breaks_at", "agents"), [
    (None, ["remotion-builder", "visual-qa", "image-gen", "visual-qa", "remotion-builder"]),
    (1, ["remotion-builder"]),
    (2, ["remotion-builder", "visual-qa"]),
    (3, ["remotion-builder", "visual-qa", "image-gen"]),
    (5, ["remotion-builder", "visual-qa", "image-gen", "visual-qa", "remotion-builder"]),
])
def test_a_short_goes_round_until_its_images_pass_and_stops_where_it_breaks(
        short: FakeShort, breaks_at: int | None, agents: list[str]) -> None:
    def write_plan() -> str:
        short.plan.write_text("| beat | image |", encoding="utf-8")
        short.put(short.items())
        return "planned"
    does: list[Callable[[], str]] = [
        write_plan, lambda: "FAIL: broll-b.png | pink ears | say white ears\nVERDICT: FAIL", lambda: "fixed",
        lambda: "VERDICT: PASS", lambda: "built"]

    def agent() -> tuple[int, str]:
        if len(short.asked) == breaks_at:
            raise OSError(f"call {breaks_at}")
        return 0, does[len(short.asked) - 1]()
    short.agent = agent
    error = None if breaks_at is None else f"clip 1: OSError: call {breaks_at}"
    assert bg.build_clip_graph().invoke(short.state()) == {
        "clip_results": [{"n": 1, "slug": "clip-1", "error": error}]}
    assert [asked.agent for asked in short.asked] == agents
    assert (short.rejected / "broll-b.rejected-2.png").is_file() is (breaks_at not in (1, 2))
