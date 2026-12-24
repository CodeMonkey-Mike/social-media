"""Pins the batch's side of batch_graph.py's build step: the fan-out (lane2_build), what it sends (_send_clips) and the
fan-in (lane2_build_join), Mike's order D3-1, roadmap D3: the same before and after that code is cut into modules.

Each test runs a node on a made-up batch, and compares all it returns and the whole text it prints, stand-ins included
(fake_batch.py). A step's time ("at") is the one value not compared. scripts/check-lane2-build.py runs the same nodes in
the whole graph: that a built short is skipped, an outside builder waited for, a stale marker cleared, `--clips` obeyed,
and that a re-drive starts with no old rows. Here are the exact values, messages and orders. Nothing live runs.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_batch_build_fan.py
"""
from __future__ import annotations

import threading
from collections.abc import Generator
from pathlib import Path
from typing import Any

import pytest
from langgraph.types import Overwrite, Send

import batch_graph as bg
import build_slots
from fake_batch import NAME, FakeBatch, Row, built, fake_batch, failure, one_step, short, untimed

NODE = "lane2_build"
send_clips = getattr(bg, "_send_clips")
NOT_BUILT = "clips not 7-built PASS after the builders: "


@pytest.fixture(name="batch")
def made_up_batch(tmp_path: Path) -> Generator[FakeBatch]:
    with fake_batch(tmp_path) as batch:
        yield batch


def said(capsys: pytest.CaptureFixture[str]) -> list[str]:
    return capsys.readouterr().out.splitlines()


def plan(todo: list[Row], surviving: list[int], external: list[Row] | None = None, scoped: bool = False,
         max_prep: int = 4, max_builders: int = 2, **more: object) -> dict[str, Any]:
    return {"todo": todo, "external": external or [], "scoped": scoped,
            "surviving": [{"n": n, "slug": f"clip-{n}"} for n in surviving],
            "max_prep": max_prep, "max_builders": max_builders, **more}


# ── lane2_build, the fan-out ────────────────────────────────────────────────────────────────────────────────────────
def fan_out(batch: FakeBatch, **extras: object) -> dict[str, Any]:
    """The build plan the node hands to the join. Whatever it is, the rows of an earlier fan-out are cleared."""
    state = batch.state(**extras)
    out = dict(bg.lane2_build(state))
    build_plan = out.pop("build_plan")
    assert out == {"clip_results": Overwrite([])}
    assert all(given is state for given in batch.given)
    assert isinstance(build_plan, dict)
    return build_plan


def test_a_stub_fan_out_reads_nothing(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put_shorts(short(1))
    assert fan_out(batch, stub="ok") == {"stub": True}
    assert said(capsys) == []


def test_every_short_is_looked_at_in_order_and_goes_where_its_files_say(
        batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    rows = [built(1), short(2, gate="deleted-4b"), short(3), short(4), short(5, "7-built", gate="FAIL"), short(6),
            short(7), short(8), short(9, "5B-desilenced", gate="PASS")]
    batch.put_shorts(*rows)
    batch.marker(1, "1111 2026-12-23T00:00:00")     # built: whoever is at it is not looked for
    batch.marker(2, "2222 2026-12-23T00:00:00")     # deleted at the gate: the same
    batch.marker(3, "3333 2026-12-23T00:00:00")     # its builder is dead
    batch.marker(4, "4444 2026-12-23T00:00:00")     # its builder is at work
    batch.marker(5, "no pid")
    batch.marker(6, " \n")
    batch.marker(7, "0")
    batch.polls = {4444: 9}
    live = [{"n": 4, "slug": "clip-4", "pid": 4444}]
    assert fan_out(batch) == plan([rows[2], *rows[4:]], [1, 3, 4, 5, 6, 7, 8, 9], live)
    assert said(capsys) == [
        "<pid 3333 running: False; markers [clip-1 clip-2 clip-3 clip-4 clip-5 clip-6 clip-7]>",
        "<pid 4444 running: True; markers [clip-1 clip-2 clip-4 clip-5 clip-6 clip-7]>",
        "[batch] lane2_build: 6 to build (images for 4 at a time, builds 2 at a time); "
        "1 already building elsewhere: [(4, 4444)]",
        "<beat lane2_build: building 6 clip(s), 2 concurrent>"]
    assert batch.markers() == "clip-1 clip-2 clip-4"


def test_shorts_that_are_all_being_built_elsewhere_are_a_plan_to_wait(
        batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put_shorts(short(1), short(2))
    batch.marker(1, "11")
    batch.marker(2, "22")
    batch.polls = {11: 1, 22: 1}
    assert fan_out(batch) == plan([], [1, 2], [{"n": 1, "slug": "clip-1", "pid": 11},
                                               {"n": 2, "slug": "clip-2", "pid": 22}])
    assert said(capsys)[2:] == [
        "[batch] lane2_build: 0 to build (images for 4 at a time, builds 2 at a time); "
        "2 already building elsewhere: [(1, 11), (2, 22)]", "<beat lane2_build: building 0 clip(s), 2 concurrent>"]


@pytest.mark.parametrize(("env_prep", "env_builders", "numbers", "max_prep", "max_builders"), [
    (None, None, {}, 4, 2),
    (None, None, {"max_prep": None, "max_builders": 0}, 4, 2),
    (None, None, {"max_prep": 3, "max_builders": 5}, 3, 5),
    (None, None, {"max_prep": -3, "max_builders": -1}, 1, 1),
    ("6", None, {"max_prep": 3, "max_builders": 5}, 6, 5),
    (None, "7", {"max_prep": 3, "max_builders": 5}, 3, 7),
    ("", "", {"max_prep": 3, "max_builders": 5}, 3, 5),
    ("0", "0", {"max_prep": 3, "max_builders": 5}, 1, 1),
    (" 6 ", "-2", {}, 6, 1),
])
def test_the_limits_come_from_the_environment_then_the_state_then_the_default(
        batch: FakeBatch, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], env_prep: str | None,
        env_builders: str | None, numbers: dict[str, object], max_prep: int, max_builders: int) -> None:
    for name, value in (("BATCH_MAX_PREP", env_prep), ("BATCH_MAX_BUILDERS", env_builders)):
        if value is not None:
            monkeypatch.setenv(name, value)
    batch.put_shorts(short(1))
    assert fan_out(batch, **numbers) == plan([short(1)], [1], max_prep=max_prep, max_builders=max_builders)
    assert said(capsys) == [
        f"[batch] lane2_build: 1 to build (images for {max_prep} at a time, builds {max_builders} at a time)",
        f"<beat lane2_build: building 1 clip(s), {max_builders} concurrent>"]


def test_a_limit_that_is_no_number_stops_the_run(batch: FakeBatch, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BATCH_MAX_PREP", "four")
    with pytest.raises(ValueError, match="'four'"):
        bg.lane2_build(batch.state())


def test_clips_scopes_the_plan_and_says_what_is_held(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put_shorts(short(1), built(2), short(3), short(4, gate="deleted-2nd"), short(5))
    assert fan_out(batch, build_clips=["3", 2, 4, 9]) == plan([short(3)], [2, 3], scoped=True)
    assert said(capsys) == [
        "[batch] lane2_build: scoped by --clips to [3, 2, 4, 9]; held for later: [1, 5]",
        "[batch] lane2_build: 1 to build (images for 4 at a time, builds 2 at a time)",
        "<beat lane2_build: building 1 clip(s), 2 concurrent>"]


@pytest.mark.parametrize("scope", [None, []])
def test_an_empty_scope_is_every_short(batch: FakeBatch, scope: list[int] | None) -> None:
    batch.put_shorts(short(1), short(2))
    assert fan_out(batch, build_clips=scope) == plan([short(1), short(2)], [1, 2])


@pytest.mark.parametrize(("rows", "extras", "surviving", "lines"), [
    ([built(1), built(2)], {}, [1, 2], []),
    ([built(1), short(2, gate="deleted-4b")], {}, [1], []),
    ([], {}, [], []),
    ([built(1), short(2)], {"build_clips": [1]}, [1],
     ["[batch] lane2_build: scoped by --clips to [1]; held for later: [2]"]),
])
def test_with_nothing_to_build_the_plan_says_skip(batch: FakeBatch, capsys: pytest.CaptureFixture[str],
                                                  rows: list[Row], extras: dict[str, object], surviving: list[int],
                                                  lines: list[str]) -> None:
    if rows:
        batch.put_shorts(*rows)
    assert fan_out(batch, **extras) == plan([], surviving, scoped=bool(extras), skip=True)
    assert said(capsys) == lines


# ── the limits it makes ─────────────────────────────────────────────────────────────────────────────────────────────
def places(semaphore: threading.BoundedSemaphore) -> int:
    """How many may have it at once, and gives them all back."""
    taken = 0
    while semaphore.acquire(blocking=False):
        taken += 1
    for _ in range(taken):
        semaphore.release()
    return taken


def test_the_limits_are_made_fresh_after_the_heartbeat(batch: FakeBatch) -> None:
    build_slots.make_fresh(NAME, 1, 1)
    old = build_slots.slots_of(NAME, None, None)
    still_old: list[bool] = []
    batch.on_beat = lambda: still_old.append(build_slots.slots_of(NAME, None, None) is old)
    batch.put_shorts(short(1))
    fan_out(batch, max_prep=3, max_builders=5)
    new = build_slots.slots_of(NAME, None, None)
    assert still_old == [True] and new is not old
    assert (places(new["prep"]), places(new["build"]), new["held"]) == (3, 5, set())


def test_a_fan_out_with_nothing_to_build_leaves_the_limits_alone(batch: FakeBatch) -> None:
    build_slots.make_fresh(NAME, 1, 1)
    old = build_slots.slots_of(NAME, None, None)
    batch.put_shorts(built(1))
    fan_out(batch)
    assert build_slots.slots_of(NAME, None, None) is old


# ── _send_clips ─────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("build_plan", [
    None, {}, {"stub": True}, plan([], [1], skip=True), plan([], [1], [{"n": 1, "slug": "clip-1", "pid": 11}])])
def test_with_nothing_to_send_the_graph_goes_straight_to_the_join(batch: FakeBatch,
                                                                  build_plan: dict[str, Any] | None) -> None:
    assert send_clips(batch.state(build_plan=build_plan)) == "lane2_build_join"
    assert send_clips(batch.state()) == "lane2_build_join"


@pytest.mark.parametrize(("extras", "stub"), [({}, ""), ({"stub": None}, ""), ({"stub": "ok"}, "ok")])
def test_each_short_to_build_is_sent_with_its_row_and_the_limits(batch: FakeBatch, extras: dict[str, object],
                                                                 stub: str) -> None:
    rows = [short(3, note="x"), short(1)]
    sends = send_clips(batch.state(build_plan=plan(rows, [1, 2, 3], max_prep=3, max_builders=5), **extras))
    assert sends == [Send("clip_build", {"batch": NAME, "stub": stub, "clip": row, "max_prep": 3, "max_builders": 5})
                     for row in rows]


# ── lane2_build_join, the fan-in ────────────────────────────────────────────────────────────────────────────────────
def fan_in(batch: FakeBatch, **extras: object) -> dict[str, Any]:
    state = batch.state(**extras)
    out = untimed(bg.lane2_build_join(state))
    assert all(given is state for given in batch.given)
    return out


@pytest.mark.parametrize("extras", [{"stub": "ok"}, {"build_plan": {"stub": True}},
                                    {"stub": "fail", "build_plan": plan([], [1])}])
def test_a_stub_join_only_writes_its_step(batch: FakeBatch, capsys: pytest.CaptureFixture[str],
                                          extras: dict[str, object]) -> None:
    assert fan_in(batch, **extras) == one_step(NODE, "stub")
    assert said(capsys) == ["[batch] lane2_build: stub"]


@pytest.mark.parametrize(("scoped", "which"), [(False, "surviving"), (True, "scoped")])
def test_a_plan_that_says_skip_is_a_skipped_step(batch: FakeBatch, capsys: pytest.CaptureFixture[str], scoped: bool,
                                                 which: str) -> None:
    detail = f"every {which} clip is 7-built PASS"
    assert fan_in(batch, build_plan=plan([], [1], scoped=scoped, skip=True)) == one_step(NODE, "skipped", detail)
    assert said(capsys) == [f"[batch] lane2_build: skipped — {detail}"]


def test_the_steps_before_it_stay_and_its_own_older_step_goes(batch: FakeBatch) -> None:
    intake = {"status": "ran", "detail": "", "at": "2026-12-22T10:00:00"}
    steps = {"intake": intake, NODE: {"status": "failed", "detail": "boom", "at": "2026-12-22T11:00:00"}}
    out = bg.lane2_build_join(batch.state(steps=steps, build_plan=plan([], [], skip=True)))
    new = out.get("steps", {})
    assert list(new) == ["intake", NODE]
    assert (new["intake"], new[NODE]["status"]) == (intake, "skipped")
    assert steps[NODE]["status"] == "failed"        # the state's own steps are not touched


def test_outside_builders_are_waited_for_one_after_the_other(batch: FakeBatch,
                                                             capsys: pytest.CaptureFixture[str]) -> None:
    external = [{"n": 2, "slug": "clip-2", "pid": 22}, {"n": 3, "slug": "clip-3", "pid": 33},
                {"n": 4, "slug": "clip-4", "pid": 44}]
    batch.put_shorts(built(1), short(2), short(3), short(4))
    batch.marker(2, "22")
    batch.marker(4, "44")                           # short 3's builder took its marker away itself
    batch.polls = {22: 3, 33: 2}

    def shorts_built(pid: int) -> None:
        if pid == 44:                               # the last builder is found to have ended: now they are all built
            batch.put_shorts(built(1), built(2), built(3), built(4))
    batch.on_end = shorts_built
    detail = "1 built here, 3 awaited; all 4 7-built PASS"
    assert fan_in(batch, build_plan=plan([short(1)], [1, 2, 3, 4], external)) == one_step(NODE, "ran", detail)
    two, three = "waiting on external builder pid 22 (clip 2, ", "waiting on external builder pid 33 (clip 3, "
    assert said(capsys) == [
        "<pid 22 running: True; markers [clip-2 clip-4]>", f"<beat lane2_build: {two}0 min)>", "<sleep 30>",
        "<pid 22 running: True; markers [clip-2 clip-4]>", f"<beat lane2_build: {two}0 min)>", "<sleep 30>",
        "<pid 22 running: True; markers [clip-2 clip-4]>", f"<beat lane2_build: {two}1 min)>", "<sleep 30>",
        "<pid 22 running: False; markers [clip-2 clip-4]>",
        "<pid 33 running: True; markers [clip-4]>", f"<beat lane2_build: {three}1 min)>", "<sleep 30>",
        "<pid 33 running: True; markers [clip-4]>", f"<beat lane2_build: {three}2 min)>", "<sleep 30>",
        "<pid 33 running: False; markers [clip-4]>",
        "<pid 44 running: False; markers [clip-4]>",
        f"[batch] lane2_build: ran — {detail}"]
    assert batch.markers() == ""


@pytest.mark.parametrize(("row", "is_built"), [
    (built(1), True),
    (short(1, "7-built", gate="PASS"), True),
    (short(1, "7-built", gate="FAIL"), False),
    (short(1, "7-built"), False),
    (short(1, "7-built", gate=None), False),
    (short(1, "7-builds", gate="PASS"), False),
    (short(1, "6-transcribed", gate="PASS"), False),
    ({"n": 1, "slug": "clip-1", "gate": "PASS"}, False),
    ({**built(1), "n": 2}, False),                  # the short has no row any more
])
def test_a_short_counts_as_built_by_its_row_in_progress_json(batch: FakeBatch, row: Row, is_built: bool) -> None:
    batch.put_shorts(row)
    assert fan_in(batch, build_plan=plan([short(1)], [1])) == (
        one_step(NODE, "ran", "1 built here, 0 awaited; all 1 7-built PASS") if is_built
        else failure(NODE, NOT_BUILT + "['clip-1']"))


def test_shorts_that_did_not_come_back_built_fail_the_step(batch: FakeBatch,
                                                           capsys: pytest.CaptureFixture[str]) -> None:
    batch.put_shorts(short(1), built(2), short(3), short(4))        # 4 is held by --clips: not in the plan
    build_plan = plan([short(1), short(2), short(3)], [1, 2, 3], scoped=True)
    error = NOT_BUILT + "['clip-1', 'clip-3']"
    assert fan_in(batch, build_plan=build_plan, clip_results=[{"n": 1, "slug": "clip-1", "error": None}]) == failure(
        NODE, error)
    assert said(capsys) == [f"[batch] lane2_build: failed — {error}"]
    results = [{"n": 3, "slug": "clip-3", "error": "clip 3: late"}, {"n": 2, "slug": "clip-2", "error": None},
               {"slug": "clip-0", "error": "no number"}, {"n": 1, "slug": "clip-1", "error": "clip 1: early"}]
    error += "; no number; clip 1: early; clip 3: late"
    assert fan_in(batch, build_plan=build_plan, clip_results=results) == failure(NODE, error)
    assert said(capsys) == ["[batch] lane2_build: no number", "[batch] lane2_build: clip 1: early",
                            "[batch] lane2_build: clip 3: late", f"[batch] lane2_build: failed — {error}"]


def test_an_error_of_a_short_that_is_built_all_the_same_is_only_printed(batch: FakeBatch,
                                                                        capsys: pytest.CaptureFixture[str]) -> None:
    batch.put_shorts(built(1))
    detail = "1 built here, 0 awaited; all 1 7-built PASS"
    results = [{"n": 1, "slug": "clip-1", "error": "clip 1: OSError: gone"}]
    assert fan_in(batch, build_plan=plan([short(1)], [1]), clip_results=results) == one_step(NODE, "ran", detail)
    assert said(capsys) == ["[batch] lane2_build: clip 1: OSError: gone", f"[batch] lane2_build: ran — {detail}"]


def test_a_join_without_a_plan_has_nothing_to_look_for(batch: FakeBatch) -> None:
    assert fan_in(batch) == one_step(NODE, "ran", "0 built here, 0 awaited; all 0 7-built PASS")
    assert fan_in(batch, build_plan=None, clip_results=None) == fan_in(batch)


# ── the batch graph around it ───────────────────────────────────────────────────────────────────────────────────────
def test_the_batch_graphs_nodes_and_the_edges_of_the_build_step() -> None:
    app = bg.build_batch_graph()
    nodes = ["intake", "register", "launch_lane3", "lane2_select", "lane2_cut", "gate_4b", "lane2_tighten_plan",
             "lane2_tighten", "gate_2nd", "lane2_finish", "lane2_build", "clip_build", "lane2_build_join",
             "lane2_publish", "join_lane3", "verify_batch"]
    assert list(app.builder.nodes) == nodes
    # LangGraph took each node's input from its type hint: an unresolved one falls back to another state
    assert {name: node.input_schema for name, node in app.builder.nodes.items() if name != "clip_build"} == (
        dict.fromkeys((n for n in nodes if n != "clip_build"), bg.BatchState))
    branch, = app.builder.branches["lane2_build"].items()
    assert (branch[0], branch[1].ends) == (
        "_send_clips", {"clip_build": "clip_build", "lane2_build_join": "lane2_build_join"})
    assert ("clip_build", "lane2_build_join") in app.builder.edges
