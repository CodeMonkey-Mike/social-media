"""Pins what the longform graph's transitions node says of a TRANSITION-PLAN.json, while longform_graph.py is split into one
module per stage (Mike's order D3-1, roadmap D3): each sentence it refuses a plan with, which of two faults it names, what
passes, and which plans crash it. What the face style asks of a plan comes after all this, in test_face_style_check.py.

Each plan is a clean one with one thing broken (transition_samples.clean, cover_plan_samples.changed). Nothing real runs, and
the made-up project is in pytest's temp folder: transition_samples.py has the stand-ins, and a library of ten ids.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_transition_plan_check.py
"""
from __future__ import annotations

import json
import re
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import longform_graph as G  # noqa: E402
from blueprint_samples import SPINE, Outside, files, halted, no_heartbeat, step  # noqa: E402
from cover_plan_samples import GONE, Changes, changed  # noqa: E402
from test_music_plan_node import run_state  # noqa: E402
from transition_samples import (  # noqa: E402
    IDS, LIBRARY_READ, MEASURED, PLAN, PROGRAMS, WRITTEN, clean, library_of, put_transitions, run, stand_in)

REFUSED = "TRANSITION-PLAN.json failed verification: {} (fix the plan and re-drive; --redo transitions re-runs the strategist)"
KEYS = ("card_pick", "face_glitch_pick", "transitions", "melt_spin_budget", "consistency_check")
EM_DASH = "em dash in the plan text (persona rule)"
CARD = "card_pick.id must be rmn:<presentation> or hand:<name> (e.g. hand:cube-3d), got "
FACE = "face_glitch_pick.id must be hand:<name>, a library id or a library family (lib:blocks-max), got "


@pytest.fixture
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Outside]:
    yield stand_in(monkeypatch, tmp_path)
    assert no_heartbeat(), "the node wrote the real dashboard heartbeat"


def refused(outside: Outside, changes: Changes) -> str:
    """Why the node halts a video with this plan. It asked for nothing after that."""
    why = halted(run(outside, changed(clean(), changes)), "transitions")
    before, after = REFUSED.split("{}")
    assert why.startswith(before) and why.endswith(after)
    assert set(outside.asked) <= {MEASURED, LIBRARY_READ}
    return why.removeprefix(before).removesuffix(after)


def test_a_clean_plan(outside: Outside) -> None:
    assert step(run(outside, clean()), "transitions") == WRITTEN
    assert outside.asked == [MEASURED, LIBRARY_READ, *PROGRAMS]


# ── the plan as a whole ─────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("key", KEYS)
def test_a_missing_key(outside: Outside, key: str) -> None:
    assert refused(outside, {key: GONE}) == f"missing key {key}"
    assert outside.asked == [MEASURED]


def test_the_first_missing_key_is_named(outside: Outside) -> None:
    put_transitions(outside.project, {"consistency_check": "\u2014"})
    assert halted(G.transitions(run_state(outside.project)), "transitions") == REFUSED.format("missing key card_pick")


@pytest.mark.parametrize("first", [1, 2, 3])
def test_the_order_of_the_missing_keys(outside: Outside, first: int) -> None:
    assert refused(outside, {key: GONE for key in KEYS[first:]}) == f"missing key {KEYS[first]}"


@pytest.mark.parametrize("path", ["consistency_check", "transitions/4/change", "a note", "card_pick/why"])
def test_an_em_dash_anywhere(outside: Outside, path: str) -> None:
    """Before the library is read."""
    assert refused(outside, {path: "one look \u2014 the whole video"}) == EM_DASH
    assert outside.asked == [MEASURED]


def test_an_em_dash_in_a_key(outside: Outside) -> None:
    assert refused(outside, {"a \u2014 b": 1}) == EM_DASH


# ── the two picks ───────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("pick", "said"), [
    ("cube", "'cube'"), ("lib:blocks-max-1", "'lib:blocks-max-1'"), ("rmn:", "'rmn:'"), ("rmn:Cube", "'rmn:Cube'"),
    ("rmn:cube 3d", "'rmn:cube 3d'"), (" rmn:cube", "' rmn:cube'"), (None, "'None'"), (7, "'7'")])
def test_a_card_pick(outside: Outside, pick: object, said: str) -> None:
    assert refused(outside, {"card_pick/id": pick}) == CARD + said


@pytest.mark.parametrize("pick", [None, {}, "", 0, [], {"why": "it turns"}])
def test_no_card_pick(outside: Outside, pick: object) -> None:
    assert refused(outside, {"card_pick": pick}) == CARD + "''"


@pytest.mark.parametrize(("pick", "said"), [
    ("blocks-max", "'blocks-max'"), ("rmn:cube", "'rmn:cube'"), ("lib:", "'lib:'"), ("lib:blocks-ma", "'lib:blocks-ma'"),
    ("lib:blocks-max-", "'lib:blocks-max-'"), ("lib:max", "'lib:max'"), (None, "'None'"), ("", "''"),
    ("rmn:blocks-max-1", "'rmn:blocks-max-1'")])   # the library has it, but by lib:
def test_a_face_pick(outside: Outside, pick: object, said: str) -> None:
    assert refused(outside, {"face_glitch_pick/id": pick}) == FACE + said


@pytest.mark.parametrize("pick", [None, {}, "", 0, [], {"why": "it tears"}])
def test_no_face_pick(outside: Outside, pick: object) -> None:
    assert refused(outside, {"face_glitch_pick": pick}) == FACE + "''"


@pytest.mark.parametrize("changes", [
    {"card_pick/id": "hand:cube-3d"}, {"card_pick/id": "rmn:cube\n"}, {"face_glitch_pick/id": "hand:film-burn"},
    {"face_glitch_pick/id": "hand:"}, {"face_glitch_pick/id": "lib:blocks"}, {"face_glitch_pick/id": "lib:blocks-max-2"}])
def test_picks_that_pass(outside: Outside, changes: Changes) -> None:
    assert step(run(outside, changed(clean(), changes)), "transitions") == WRITTEN


# ── the rows ────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("rows", [[], None, {}, "", 0])
def test_no_rows(outside: Outside, rows: object) -> None:
    assert refused(outside, {"transitions": rows}) == "transitions is empty"


@pytest.mark.parametrize(("changes", "why"), [
    ({"transitions/2/tc": None}, "row without a numeric tc: {'tc': None, 'role': 'face-cut', 'id': 'lib:blocks-max-2'}"),
    ({"transitions/2/tc": GONE}, "row without a numeric tc: {'role': 'face-cut', 'id': 'lib:blocks-max-2'}"),
    ({"transitions/2/tc": "0:26"}, "row without a numeric tc: {'tc': '0:26', 'role': 'face-cut', 'id': 'lib:blocks-max-2'}"),
    ({"transitions/2/tc": [26], "transitions/2/why": "x" * 70},   # the first 70 characters of the row
     "row without a numeric tc: {'tc': [26], 'role': 'face-cut', 'id': 'lib:blocks-max-2', 'why': 'xxx"),
    ({"transitions/2/tc": -0.01}, "row at -0.01s is outside the spine (70.04s)"),
    ({"transitions/2/tc": 70.65}, "row at 70.65s is outside the spine (70.04s)"),
    ({"transitions/2/tc": "1234.5678"}, "row at 1234.5678s is outside the spine (70.04s)"),
    ({"transitions/2/id": "blocks-max-2"}, "row at 26.00s has no source prefix on its id: 'blocks-max-2'"),
    ({"transitions/2/id": GONE}, "row at 26.00s has no source prefix on its id: ''"),
    ({"transitions/2/id": None}, "row at 26.00s has no source prefix on its id: 'None'"),
    ({"transitions/2/id": "Lib:blocks-max-2", "transitions/2/tc": "26.129"},
     "row at 26.13s has no source prefix on its id: 'Lib:blocks-max-2'"),
    ({"transitions/2/id": "lib:blocks-max"}, "row at 26.00s: lib:blocks-max does not resolve in the transition library"),
    ({"transitions/2/id": "lib:"}, "row at 26.00s: lib: does not resolve in the transition library"),
    ({"transitions/7/sfx_duck": GONE}, "MELT-transform at 62.00s must set sfx_duck true"),
    ({"transitions/8/sfx_duck": 0}, "SPIN-newfacet at 66.00s must set sfx_duck true"),
    ({"transitions/7/why": "it melts"}, "MELT-transform at 62.00s: why must justify TRANSFORM vs NEW FACET"),
    ({"transitions/8/why": GONE}, "SPIN-newfacet at 66.00s: why must justify TRANSFORM vs NEW FACET"),
    ({"transitions/8/why": "a new, facet"}, "SPIN-newfacet at 66.00s: why must justify TRANSFORM vs NEW FACET")])
def test_a_row(outside: Outside, changes: Changes, why: str) -> None:
    assert refused(outside, changes) == why
    assert outside.asked == [MEASURED, LIBRARY_READ]


@pytest.mark.parametrize("changes", [
    {"transitions/2/tc": 0}, {"transitions/2/tc": -0.0}, {"transitions/2/tc": 70.64}, {"transitions/2/tc": True},
    {"transitions/2/tc": " 26 "}, {"transitions/2/tc": float("nan")}, {"transitions/2/tc": "nan"},   # NaN is nowhere
    {"transitions/2/id": "hand:"}, {"transitions/2/id": "rmn:no such thing"},   # only the library's ids are looked up
    {"transitions/7/why": "transformed"}, {"transitions/8/why": "newfacet"}, {"transitions/8/why": "New-Facet of it"},
    {"transitions/8/why": "TRANSFORM"}, {"transitions/7/sfx_duck": "no"},
    {"transitions/9/role": GONE}, {"transitions/9/role": "melt-transform"}])   # no row of the budget
def test_rows_that_pass(outside: Outside, changes: Changes) -> None:
    assert step(run(outside, changed(clean(), changes)), "transitions") == WRITTEN


@pytest.mark.parametrize(("changes", "why"), [
    ({"transitions/5/tc": None, "transitions/2/id": "a"}, "row at 26.00s has no source prefix on its id: 'a'"),
    ({"transitions/2/id": "a", "transitions/2/tc": 99}, "row at 99.0s is outside the spine (70.04s)"),
    ({"transitions/7/id": "lib:a", "transitions/7/sfx_duck": 0}, "row at 62.00s: lib:a does not resolve in the transition library"),
    ({"transitions/7/why": "", "transitions/7/sfx_duck": 0}, "MELT-transform at 62.00s must set sfx_duck true"),
    ({"face_glitch_pick": {}, "card_pick": {}}, CARD + "''"), ({"face_glitch_pick": {}, "transitions": []}, FACE + "''"),
    ({"face_glitch_pick": ["lib:blocks-max"], "card_pick": {}}, CARD + "''"),   # a list crashes the node once it is read: it isn't
    ({"transitions/9/tc": None, "melt_spin_budget": None}, "row without a numeric tc: {'tc': None, 'role': 'broll', 'id': 'hand:fade'}")])
def test_the_first_of_two_faults_is_named(outside: Outside, changes: Changes, why: str) -> None:
    assert refused(outside, changes) == why


@pytest.mark.parametrize(("answer", "tc", "why"), [
    ("", 0.6, None), ("", 0.61, "row at 0.61s is outside the spine (0.00s)"), ("N/A\n", -1, "row at -1.0s is outside the spine (0.00s)"),
    ("12.3456\n", 12.945, None), ("12.3456\n", 12.946, "row at 12.946s is outside the spine (12.35s)")])
def test_the_length_of_the_spine(outside: Outside, answer: str, tc: float, why: str | None) -> None:
    """A spine nobody can measure is 0 seconds long, as it is today: only a row at its very start fits on it."""
    outside.length = answer
    plan = changed(clean(), {"transitions": [{"tc": tc, "id": "hand:fade"}], "melt_spin_budget": {"melt_used": 0, "spin_used": 0}})
    if why:
        assert halted(run(outside, plan), "transitions") == REFUSED.format(why)
    else:
        assert step(run(outside, plan), "transitions") == WRITTEN


def test_a_video_without_its_final_spine(outside: Outside) -> None:
    (outside.project / SPINE).unlink()
    assert refused(outside, {}) == "row at 10.0s is outside the spine (0.00s)"
    assert outside.asked == [LIBRARY_READ]


# ── the budget ──────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("budget", "said"), [
    ({"melt_used": 2, "spin_used": 1}, "melt 2 / spin 1"), ({"melt_used": 1, "spin_used": 0}, "melt 1 / spin 0"),
    ({"melt_used": 1}, "melt 1 / spin None"), ({}, "melt None / spin None"), (None, "melt None / spin None"),
    ({"melt_used": "3", "spin_used": "x"}, "melt 3 / spin x")])   # the second is only read when the first is right
def test_a_budget(outside: Outside, budget: object, said: str) -> None:
    assert refused(outside, {"melt_spin_budget": budget}) == f"melt_spin_budget says {said} but the rows carry 1 / 1"


@pytest.mark.parametrize(("budget", "said"), [
    ({}, "melt None / spin None"), (None, "melt None / spin None"), ({"melt_used": 0}, "melt 0 / spin None"),
    ({"spin_used": 0}, "melt None / spin 0")])
def test_the_budget_of_a_plan_without_melts_and_spins(outside: Outside, budget: object, said: str) -> None:
    """It has to say 0 and 0: a number that isn't there is no 0."""
    changes: Changes = {"transitions": [{"tc": 1, "id": "hand:fade"}], "melt_spin_budget": budget}
    assert refused(outside, changes) == f"melt_spin_budget says {said} but the rows carry 0 / 0"


def test_the_budget_is_counted_from_the_rows(outside: Outside) -> None:
    melts = {f"transitions/{n}/role": "MELT-transform" for n in (9, 10)}
    why = {f"transitions/{n}/{key}": value for n in (9, 10) for key, value in (("sfx_duck", True), ("why", "TRANSFORM"))}
    assert refused(outside, {**melts, **why}) == "melt_spin_budget says melt 1 / spin 1 but the rows carry 3 / 1"
    assert step(run(outside, changed(clean(), {**melts, **why, "melt_spin_budget/melt_used": 3})), "transitions") == WRITTEN


@pytest.mark.parametrize("budget", [{"melt_used": "1", "spin_used": 1.9}, {"melt_used": True, "spin_used": " 1 "}])
def test_budgets_that_pass(outside: Outside, budget: object) -> None:
    assert step(run(outside, changed(clean(), {"melt_spin_budget": budget})), "transitions") == WRITTEN


# ── the library ─────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("library", [
    [{"id": i} for i in IDS], {"rows": [{"id": i} for i in IDS], "transitions": []},
    {"rows": [], "transitions": [{"id": i} for i in IDS]}, {"rows": [{"id": i} for i in IDS], "transitions": [{"id": "not this one"}]},
    {"Blocks": [{"id": i} for i in IDS], "$doc": "by category"}])
def test_the_shapes_the_library_may_have(outside: Outside, library: object) -> None:
    library_of(outside).write_text(json.dumps(library), encoding="utf-8")
    assert step(run(outside, clean()), "transitions") == WRITTEN


def test_a_missing_library_crashes_the_node_when_it_is_needed(outside: Outside) -> None:
    """As it is today: not before the plan's keys and its text have passed."""
    library_of(outside).unlink()
    assert refused(outside, {"consistency_check": "\u2014"}) == EM_DASH
    with pytest.raises(FileNotFoundError):
        run(outside, changed(clean(), {"card_pick": None}))
    library_of(outside).write_text("not JSON", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        run(outside, clean())
    assert not set(outside.asked) & set(PROGRAMS)


# ── plans that crash the node ───────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("plan", "error", "said"), [
    ([], AttributeError, "'list' object has no attribute 'get'"), (None, AttributeError, "'NoneType' object has no attribute 'get'"),
    ("a plan", AttributeError, "'str' object has no attribute 'get'"), (7, AttributeError, "'int' object has no attribute 'get'"),
    ({"transitions": [7]}, AttributeError, "'int' object has no attribute 'get'"),
    ({"transitions": {"tc": 1}}, AttributeError, "'str' object has no attribute 'get'"),
    ({"transitions": 7}, TypeError, "'int' object is not iterable")])
def test_a_plan_of_another_shape(outside: Outside, plan: object, error: type[Exception], said: str) -> None:
    """As it is today: before the plan is judged, and the file stays as it was."""
    put_transitions(outside.project, plan)
    before = files(outside.project)
    with pytest.raises(error, match=f"^{re.escape(said)}$"):
        G.transitions(run_state(outside.project))
    assert outside.asked == [MEASURED]
    assert files(outside.project) == before


@pytest.mark.parametrize(("changes", "error", "said"), [
    ({"card_pick": "rmn:cube"}, AttributeError, "'str' object has no attribute 'get'"),
    ({"face_glitch_pick": ["lib:blocks-max"]}, AttributeError, "'list' object has no attribute 'get'"),
    ({"transitions/2/tc": 10 ** 400}, OverflowError, "int too large to convert to float"),
    ({"melt_spin_budget": [1, 1]}, AttributeError, "'list' object has no attribute 'get'"),
    ({"melt_spin_budget/melt_used": None}, TypeError,
     "int() argument must be a string, a bytes-like object or a real number, not 'NoneType'"),
    ({"melt_spin_budget/spin_used": "one"}, ValueError, "invalid literal for int() with base 10: 'one'"),
    ({"melt_spin_budget/spin_used": float("nan")}, ValueError, "cannot convert float NaN to integer")])
def test_a_value_that_crashes_the_check(outside: Outside, changes: Changes, error: type[Exception], said: str) -> None:
    """As it is today: with the ids that got their prefix written, and before any program."""
    plan = changed(clean(), {**changes, "transitions/0/id": "cube", "transitions/0/source": "rmn"})
    with pytest.raises(error, match=f"^{re.escape(said)}$"):
        run(outside, plan)
    assert outside.asked == [MEASURED, LIBRARY_READ]
    assert json.loads(files(outside.project)[PLAN])["transitions"][0]["id"] == "rmn:cube"
