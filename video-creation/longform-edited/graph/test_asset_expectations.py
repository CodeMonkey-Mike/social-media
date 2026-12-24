"""Pins what the longform graph says a cover plan commits to, while longform_graph.py is split into one module per stage (Mike's
order D3-1, roadmap D3): one row for every picture and film that must be made, in the plan's order, with its keys in their order
and its `spec` letter for letter. That text goes into the builders' prompts and into visual-qa's.

It also pins which chapter titles get a card of their own, and what an incomplete plan gives. Nothing is read or written.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_asset_expectations.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import longform_graph as G  # noqa: E402
from asset_samples import Plan, full_plan  # noqa: E402
from cover_plan_samples import GONE, Changes, changed  # noqa: E402

MID_DRAW = ("A video slot's .mid.png of a whiteboard beat is MID-DRAW: a partly drawn hand-drawn scene on paper is expected; judge "
            "legibility, the pen, nothing clipped or overlapping, numbers as planned")
TITLE_LOOK = "(chapter title slide, the locked title-slide style, the chapter accent per chapter_themes when present)"
WB1 = full_plan()["whiteboards"][0]

# full_plan()'s twelve, as they are today
EVERY_KIND: list[list[tuple[str, object]]] = [
    [("id", "BR-1"), ("kind", "envato"), ("folder", "vid"),
     ("spec", "Envato video, query: a slow clock; beat CH1@10.0; target 4.5s; LEADING continuous camera")],
    [("id", "BR-10"), ("kind", "envato"), ("folder", "vid"),
     ("spec", "Envato video, query: fog on a street; beat CH2@44.0; target 5s")],
    [("id", "IMG-1"), ("kind", "chatgpt"), ("folder", "img"),
     ("spec", "ChatGPT image: an empty desk; reference: none exists (generic approved); beat CH1@16.0")],
    [("id", "R1"), ("kind", "receipt"), ("folder", "receipts"),
     ("spec", "Receipt proving: the supply is capped; capture: the docs page; VERIFY the claim at capture")],
    [("id", "R2"), ("kind", "receipt"), ("folder", "receipts"), ("spec", "Receipt proving: fees fell; capture: the fee chart")],
    [("id", "CLIP-1"), ("kind", "clip-insert"), ("folder", "clip-inserts"),
     ("spec", "CLIP INSERT (own voice, audio KEPT, caption burned): a judge says it is not a security; source "
              "https://example.com/talk 1:02.0-1:10.5 (8.5s); caption: A judge, 2024; expect: not a security")],
    [("id", "A1"), ("kind", "chart"), ("folder", "charts"),
     ("spec", "animated-chart container: the price; beats CH1@20.0, CH1@24.0")],
    [("id", "D1"), ("kind", "diagram"), ("folder", "diagrams"), ("spec", "diagram container: two layers; beats CH2@50.0")],
    [("id", "title-ch2"), ("kind", "title"), ("folder", "title-slides"), ("spec", "title container: THE DUMP; beats CH2@40.0")],
    [("id", "C1"), ("kind", "card"), ("folder", "card-slides"), ("spec", "card container: three rules; beats ")],
    [("id", "WB1"), ("kind", "whiteboard"), ("folder", "whiteboard"), ("row", WB1),
     ("spec", "WHITEBOARD beat WB1 (paper-pastel pen, 1920x1080, 20.0s): a box, then an arrow. " + MID_DRAW)],
    [("id", "title-card-ch3"), ("kind", "title"), ("folder", "title-slides"),
     ("spec", f"THE END {TITLE_LOOK}; beat CH3@70.0")]]


def rows(plan: Plan) -> list[list[tuple[str, object]]]:
    """Each row as its keys and values, in their order."""
    return [list(e.items()) for e in G.asset_expectations(plan)]


def only(plan: Plan) -> dict[str, Any]:
    """The one row a plan with one thing in it gives."""
    (row,) = G.asset_expectations(plan)
    return row


def titles(*beats: dict[str, object], containers: object = None) -> list[tuple[str, str]]:
    """The id and the beat of each title the plan has to be given, for these cover beats."""
    plan = {"containers": containers, "cover_beats": [{"cover_type": "title", **beat} for beat in beats]}
    return [(e["id"], e["spec"].rpartition("beat ")[2]) for e in G.asset_expectations(plan) if "container: " not in e["spec"]]


# ── every kind ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_plan_with_every_kind_of_asset() -> None:
    assert rows(full_plan()) == EVERY_KIND


def test_the_order_is_by_kind_not_by_the_plans_own() -> None:
    plan = full_plan()
    assert rows({key: plan[key] for key in reversed(plan)}) == EVERY_KIND


def test_a_whiteboards_row_is_the_plans_own() -> None:
    """The same object, not a copy: the whiteboard lane reads the window and the scene from it."""
    plan = full_plan()
    (row,) = [e["row"] for e in G.asset_expectations(plan) if "row" in e]
    assert row is plan["whiteboards"][0]


def test_the_same_id_twice_is_two_rows() -> None:
    plan = {"envato_list": [{"n": 1}, {"n": 1}], "containers": [{"id": "C1"}, {"id": "C1"}]}
    assert [e["id"] for e in G.asset_expectations(plan)] == ["BR-1", "BR-1", "C1", "C1"]


@pytest.mark.parametrize("key", ["envato_list", "chatgpt_list", "receipts", "clip_inserts", "containers", "whiteboards", "cover_beats"])
def test_a_list_that_is_not_there_is_null_or_is_empty(key: str) -> None:
    left = [rows(changed(full_plan(), {key: value})) for value in (GONE, None, [])]
    assert left[0] == left[1] == left[2]
    assert len(left[0]) < len(EVERY_KIND)


@pytest.mark.parametrize("plan", [{}, {"containers": None, "cover_beats": None}, {"cover_beats": [{"cover_type": "card"}]}])
def test_a_plan_that_commits_to_nothing(plan: Plan) -> None:
    assert G.asset_expectations(plan) == []


# ── a row's text ────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("key", "ident", "spec"), [
    ("envato_list", "BR-None", "Envato video, query: None; beat None; target Nones"),
    ("chatgpt_list", "IMG-None", "ChatGPT image: None; reference: None; beat None"),
    ("receipts", "None", "Receipt proving: None; capture: None"),
    ("clip_inserts", "None", "CLIP INSERT (own voice, audio KEPT, caption burned):  says ; source None None-None (Nones); "
                             "caption: None"),
    ("containers", "None", "None container: None; beats "),
    ("whiteboards", "None", f"WHITEBOARD beat None (None pen, None, 0.0s): . {MID_DRAW}")])
def test_a_row_without_a_key(key: str, ident: str, spec: str) -> None:
    row = only({key: [{}]})
    assert (row["id"], row["spec"]) == (ident, spec)


@pytest.mark.parametrize(("key", "row", "end"), [
    ("envato_list", {"lead": 1}, "; LEADING continuous camera"), ("envato_list", {"lead": False}, "; target Nones"),
    ("receipts", {"verify": "yes"}, "; VERIFY the claim at capture"), ("receipts", {"verify": ""}, "; capture: None"),
    ("clip_inserts", {"expect": "a word"}, "; caption: None; expect: a word"), ("clip_inserts", {"expect": 7}, "; expect: 7"),
    ("clip_inserts", {"expect": ""}, "; caption: None")])
def test_the_parts_that_are_only_there_when_the_plan_says_so(key: str, row: dict[str, object], end: str) -> None:
    assert only({key: [row]})["spec"].endswith(end)


def test_long_texts_are_cut() -> None:
    assert f"judge says {'s' * 160}; source" in only({"clip_inserts": [{"who": "judge", "says": "s" * 161}]})["spec"]
    assert f"0.0s): {'s' * 300}. A video" in only({"whiteboards": [{"scene": "s" * 301}]})["spec"]


@pytest.mark.parametrize(("row", "length"), [
    ({"tIn": 50, "tOut": 70.26}, "20.3s"), ({"tIn": "50", "tOut": "65.5"}, "15.5s"), ({"tIn": None, "tOut": 9}, "9.0s"),
    ({"tIn": [], "tOut": 9}, "9.0s"), ({"tIn": 9}, "-9.0s")])
def test_a_whiteboards_length(row: dict[str, object], length: str) -> None:
    assert f"(None pen, None, {length})" in only({"whiteboards": [row]})["spec"]


# ── the containers ──────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("container", "kind", "folder"), [
    ({"kind": "animated-chart"}, "chart", "charts"), ({"kind": "chart"}, "chart", "charts"),
    ({"kind": "Animated-Chart"}, "chart", "charts"), ({"kind": "chart", "id": "title-card-1"}, "chart", "charts"),
    ({"kind": "diagram"}, "diagram", "diagrams"), ({"kind": "timeline"}, "diagram", "diagrams"),
    ({"kind": "TIMELINE", "id": "title-card-1"}, "diagram", "diagrams"),
    ({"kind": "title"}, "title", "title-slides"), ({"kind": "card", "id": "title-card-ch1"}, "title", "title-slides"),
    ({"id": "title-card"}, "title", "title-slides"), ({"kind": None, "id": "title-cards"}, "title", "title-slides"),
    ({"kind": "card"}, "card", "card-slides"), ({"kind": "card", "id": "title-ch1"}, "card", "card-slides"),
    ({"kind": "card", "id": "Title-card-1"}, "card", "card-slides"), ({"kind": "chart "}, "card", "card-slides"),
    ({"kind": "a hologram"}, "card", "card-slides"), ({"kind": ["chart"]}, "card", "card-slides"), ({}, "card", "card-slides")])
def test_the_kind_of_a_container(container: dict[str, object], kind: str, folder: str) -> None:
    row = only({"containers": [container]})
    assert (row["kind"], row["folder"]) == (kind, folder)
    assert row["spec"].startswith(f"{container.get('kind')} container: ")   # the plan's own word


# ── the chapter titles ──────────────────────────────────────────────────────────────────────────────────────────────
def test_a_title_beat_that_no_container_names() -> None:
    assert rows({"cover_beats": [{"cover_type": "TITLE", "chapter": "CH 3", "tIn": 70}]}) == [
        [("id", "title-CH3"), ("kind", "title"), ("folder", "title-slides"), ("spec", f"TITLE CARD {TITLE_LOOK}; beat CH3@70")]]


@pytest.mark.parametrize(("beat", "ident", "at"), [
    ({"asset": "T9", "chapter": "CH9", "tIn": 1.5}, "T9", "CH9@1.5"), ({"asset": "", "chapter": "CH9"}, "title-CH9", "CH9@None"),
    ({"asset": 9, "chapter": 9}, "9", "9@None"), ({}, "title-", "@None"), ({"chapter": None}, "title-None", "None@None")])
def test_a_title_beats_id(beat: dict[str, object], ident: str, at: str) -> None:
    assert titles(beat) == [(ident, at)]


def test_one_title_for_a_chapter_and_one_for_an_id() -> None:
    """Whichever comes first."""
    assert titles({"chapter": "CH1", "asset": "T1"}, {"chapter": "CH 1", "asset": "T2"}, {"chapter": "CH2", "asset": "T1"},
                  {"chapter": "CH2", "asset": "T3"}) == [("T1", "CH1@None"), ("T3", "CH2@None")]


@pytest.mark.parametrize(("container", "left"), [
    ({"id": "T1", "kind": "title", "beats": ["CH1@0.0"]}, []),                    # its id, and its chapter
    ({"id": "T7", "kind": "title", "beats": ["CH 1@0.0"]}, []),                   # its chapter only
    ({"id": "title-card-x", "beats": ["CH4@9.0", "CH1@0.0"]}, []),                # a title by its id, at two places
    ({"id": "T7", "kind": "title", "beats": ["CH1"]}, []),
    ({"id": "T1", "kind": "card", "beats": []}, []),                              # its id only, and no title
    ({"id": "T7", "kind": "card", "beats": ["CH1@0.0"]}, [("T1", "CH1@None")]),   # the chapter of a card doesn't count
    ({"id": "T7", "kind": "title", "beats": ["CH11@0.0"]}, [("T1", "CH1@None")]),
    ({"id": "T7", "kind": "title", "beats": ["ch1@0.0"]}, [("T1", "CH1@None")]),
    ({"id": "T7", "kind": "title", "beats": None}, [("T1", "CH1@None")])])
def test_a_container_that_is_the_title_already(container: dict[str, object], left: list[tuple[str, str]]) -> None:
    assert titles({"chapter": "CH1", "asset": "T1"}, containers=[container]) == left


def test_an_id_of_any_other_kind_counts_too() -> None:
    """As it is today: a title beat that names a picture gets no card."""
    plan = {"chatgpt_list": [{"n": 1}], "cover_beats": [{"cover_type": "title", "chapter": "CH1", "asset": "IMG-1"}]}
    assert [e["id"] for e in G.asset_expectations(plan)] == ["IMG-1"]


# ── plans that crash it, as they do today ───────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("changes", "error"), [
    ({"receipts/0": None}, AttributeError), ({"envato_list": 3}, TypeError), ({"containers/0/beats": [1]}, TypeError),
    ({"containers/0/beats": 5}, TypeError), ({"whiteboards/0/tOut": "late"}, ValueError), ({"whiteboards/0/tIn": [1]}, TypeError),
    ({"cover_beats/0": "CH1"}, AttributeError)])
def test_a_malformed_plan(changes: Changes, error: type[Exception]) -> None:
    with pytest.raises(error):
        G.asset_expectations(changed(full_plan(), changes))
