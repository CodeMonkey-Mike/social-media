"""Pins what the longform graph says of a cover plan's whiteboard beats, while longform_graph.py is split into one module per
stage (Mike's order D3-1, roadmap D3): each reason to refuse one, letter for letter, which reason comes first, the share of
the runtime they must fill, and the pens a beat may name.

Every plan goes through the check of the whole plan (`refusal` in test_cover_plan_check.py), as in the coverage node. The
plans are made up (cover_plan_samples.py), and so is the Remotion repo's pen.ts.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_whiteboard_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
from cover_plan_samples import (  # noqa: E402
    GONE, ON_SCREEN, RUNTIME, WB1_FIRST, WB1_LAST, WB2_ROW, Changes, bare, changed, gated, screenshare)
from test_cover_plan_check import NOT_A_ROW, PENS, reasons, refusal, shown_in_order  # noqa: E402

SPINE = "(120.00s)"
OUT = "whiteboards {0}: out must be assets/whiteboard/{0}.mp4 (comp-build section 10)"
LENGTH = ("whiteboards WB2 runs {}s; a whiteboard beat is 15 to 30 s "
          "(video-creation/skills/whiteboard-beat/whiteboard-beat.md)")
NOT_ONE_CLIP = ("whiteboards {}: {} s of its window is neither its cover row nor a FACE window (a beat is one continuous clip; "
                "split it only around a FACE line)")
PAUSE = ("whiteboards WB2: a {} pause at {}s falls inside its window 70.0-100.0 (the drawing is cued to the spine; move the beat or "
         "the pause)")
CRAYON = "whiteboards WB2: pen 'crayon' is not a kit pen (neon-ink, paper-pastel; remotion/src/whiteboard/pen.ts)"
NOT_A_LIST = "whiteboards must be a list (one row per whiteboard beat)"
CANVAS = "whiteboards WB2: canvas must be 1920x1080 (longform-edited composites a beat over the full frame)"
NO_BEAT = "cover_beats whiteboard row at 70.0 names asset '', which has no whiteboards row"
TITLE_AT_90: Changes = {"cover_beats/+": {"tIn": 90, "tOut": 90, "cover_type": "title"}}

# ── the rows ────────────────────────────────────────────────────────────────────────────────────────────────────────
ROWS: list[tuple[Changes, str]] = [
    ({"whiteboards": {}}, NOT_A_LIST),
    ({"whiteboards/1/id": "B2"}, "whiteboards row with a bad id 'B2' (WB<n>)"),
    ({"whiteboards/1/id": GONE}, "whiteboards row with a bad id '' (WB<n>)"),
    ({"whiteboards/1/id": "WB1"}, "whiteboards id WB1 listed twice"),
    *(({f"whiteboards/1/{key}": bad}, f"whiteboards WB2 is missing `{key}`")
      for key in ("tIn", "tOut", "words", "scene", "pen", "canvas", "comp", "out") for bad in (GONE, None, "")),
    ({"whiteboards/1/tIn": "at 70"}, "whiteboards WB2: tIn / tOut must be numbers (final-spine seconds)"),
    ({"whiteboards/1/tOut": [100]}, "whiteboards WB2: tIn / tOut must be numbers (final-spine seconds)"),
    ({"whiteboards/1/tIn": -1}, f"whiteboards WB2: -1.0-100.0 is outside the spine {SPINE}"),
    ({"whiteboards/1/tOut": 70}, f"whiteboards WB2: 70.0-70.0 is outside the spine {SPINE}"),
    ({"whiteboards/1/tIn": 95, "whiteboards/1/tOut": 120.61}, f"whiteboards WB2: 95.0-120.61 is outside the spine {SPINE}"),
    ({"whiteboards/1/tOut": 84.94}, LENGTH.format("14.94")), ({"whiteboards/1/tOut": 100.06}, LENGTH.format("30.06")),
    ({"whiteboards/1/pen": "crayon"}, CRAYON),
    ({"whiteboards/1/canvas": "1464x1080"}, CANVAS),
    *(({"whiteboards/1/comp": bad}, f"whiteboards WB2: comp {bad!r} must be a PascalCase Remotion id (e.g. <Project>WB2)")
      for bad in ("sampleWB2", "Sample-WB2", "2WB")),
    ({"whiteboards/1/comp": "SampleWB1"}, "whiteboards WB2: comp id SampleWB1 is used by another beat"),
    ({"whiteboards/1/out": "assets/whiteboard/WB1.mp4"}, OUT.format("WB2")),
]


@pytest.mark.parametrize(("changes", "why"), ROWS)
def test_the_rows(changes: Changes, why: str) -> None:
    assert refusal(changed(gated(), changes)) == why


@pytest.mark.parametrize("changes", [
    {"whiteboards/1/tIn": 70.05, "whiteboards/1/tOut": "100.05"}, {"whiteboards/1/canvas": "1920 X 1080"},
    {"whiteboards/1/out": "assets\\whiteboard\\WB2.mp4"},
    {"whiteboards/1/tOut": 84.95, f"cover_beats/{WB2_ROW}/tOut": 84.95,    # the shortest beat
     "cover_beats/+": {"tIn": 85, "tOut": 100, "cover_type": "card"}}])
def test_rows_that_pass(changes: Changes) -> None:
    assert refusal(changed(gated(), changes)) is None


def test_the_reasons_for_one_beat_come_in_this_order() -> None:
    faults: list[tuple[Changes, str]] = [
        ({"whiteboards/1/id": "2"}, "whiteboards row with a bad id '2' (WB<n>)"),
        ({"whiteboards/1/id": "WB1"}, "whiteboards id WB1 listed twice"),
        *(({f"whiteboards/1/{key}": ""}, f"whiteboards WB2 is missing `{key}`") 
          for key in ("tIn", "tOut", "words", "scene", "pen", "canvas", "comp", "out")),
        ({"whiteboards/1/tIn": "at 70"}, "whiteboards WB2: tIn / tOut must be numbers (final-spine seconds)"),
        ({"whiteboards/1/tIn": 170}, f"whiteboards WB2: 170.0-100.0 is outside the spine {SPINE}"),
        ({"whiteboards/1/tIn": 90}, LENGTH.format("10.00")), ({"whiteboards/1/pen": "crayon"}, CRAYON),
        ({"whiteboards/1/canvas": "square"}, CANVAS),
        ({"whiteboards/1/comp": "a comp"}, "whiteboards WB2: comp 'a comp' must be a PascalCase Remotion id (e.g. <Project>WB2)"),
        ({"whiteboards/1/comp": "SampleWB1"}, "whiteboards WB2: comp id SampleWB1 is used by another beat"),
        ({"whiteboards/1/out": "WB2.mp4"}, OUT.format("WB2"))]
    assert shown_in_order(gated, faults) == reasons(faults)


def test_two_bad_beats_show_the_first_ones_reason() -> None:
    assert refusal(changed(gated(), {"whiteboards/0/out": "WB1.mp4", "whiteboards/1/id": "2"})) == OUT.format("WB1")


# ── the cover rows of a beat ────────────────────────────────────────────────────────────────────────────────────────
COVERS: list[tuple[Changes, str]] = [
    ({f"cover_beats/{WB2_ROW}/asset": "WB3"}, "cover_beats whiteboard row at 70.0 names asset 'WB3', which has no whiteboards row"),
    ({f"cover_beats/{WB2_ROW}/asset": GONE}, NO_BEAT),
    ({"whiteboards": None}, "cover_beats whiteboard row at 50.0 names asset 'WB1', which has no whiteboards row"),
    ({"whiteboards/1/tIn": 95, "whiteboards/1/tOut": 120.6},      # a window may end so much after the spine
     "cover_beats whiteboard row WB2 70.0-100.0 runs outside its beat window 95.0-120.6"),
    ({"whiteboards/1/tIn": 70.06}, "cover_beats whiteboard row WB2 70.0-100.0 runs outside its beat window 70.06-100.0"),
    ({"whiteboards/1/tOut": 99.94}, "cover_beats whiteboard row WB2 70.0-100.0 runs outside its beat window 70.0-99.94"),
    ({f"cover_beats/{WB2_ROW}/cover_type": "card"}, "whiteboards WB2 has no cover_beats row (cover_type whiteboard, asset WB2)"),
    ({f"cover_beats/{WB1_LAST}/cover_type": "card"}, NOT_ONE_CLIP.format("WB1", "58.00-70.00")),
    ({f"cover_beats/{WB1_FIRST}/cover_type": "card"}, NOT_ONE_CLIP.format("WB1", "50.00-62.00")),
    ({f"cover_beats/{WB1_FIRST}/tOut": 57.94, "cover_beats/+": {"tIn": 57.94, "tOut": 58, "cover_type": "card"}},
     NOT_ONE_CLIP.format("WB1", "57.94-62.00")),                   # the face covers only the end of this gap
    ({f"cover_beats/{WB1_LAST}/tIn": 62.06, "cover_beats/+": {"tIn": 62, "tOut": 62.06, "cover_type": "card"}},
     NOT_ONE_CLIP.format("WB1", "58.00-62.06")),
    ({f"cover_beats/{WB2_ROW}/tIn": 70.51, "cover_beats/+": {"tIn": 70, "tOut": 70.51, "cover_type": "card"}},
     NOT_ONE_CLIP.format("WB2", "70.00-70.51")),
    (TITLE_AT_90, PAUSE.format("title", "90.00")),
    ({"cover_beats/+": {"tIn": 70.06, "tOut": 70.06, "cover_type": "title"}}, PAUSE.format("title", "70.06")),
    ({"cover_beats/4/tIn": 99.94, "cover_beats/4/tOut": 99.94, "clip_inserts/0/splice_at": 99.94},
     PAUSE.format("clip-insert", "99.94")),
]


@pytest.mark.parametrize(("changes", "why"), COVERS)
def test_the_cover_rows_of_a_beat(changes: Changes, why: str) -> None:
    assert refusal(changed(gated(), changes)) == why


@pytest.mark.parametrize("changes", [
    {"whiteboards/1/tIn": 70.04, "whiteboards/1/tOut": 99.96},
    {f"cover_beats/{WB1_FIRST}/tOut": 57.96, f"cover_beats/{WB1_LAST}/tIn": 62.04},
    {f"cover_beats/{WB2_ROW}/tIn": 70.5}, {f"cover_beats/{WB1_LAST}/tOut": 69.5},   # half a second of the window without its cover
    *({"cover_beats/+": {"tIn": at, "tOut": at, "cover_type": "title"}} for at in (70.05, 99.95)),
    {"cover_beats/+": {"tIn": 90, "tOut": 90, "cover_type": "card"}}])            # not a pause
def test_cover_rows_that_pass(changes: Changes) -> None:
    assert refusal(changed(gated(), changes)) is None


def test_all_cover_rows_are_read_before_the_windows() -> None:
    """The first window has a hole and the second a pause, but a later cover row names no beat."""
    plan = changed(gated(), {f"cover_beats/{WB1_FIRST}/cover_type": "card", f"cover_beats/{WB2_ROW}/asset": GONE, **TITLE_AT_90})
    assert refusal(plan) == NO_BEAT
    assert refusal(changed(plan, {f"cover_beats/{WB2_ROW}/asset": "WB2"})) == NOT_ONE_CLIP.format("WB1", "50.00-62.00")
    assert refusal(changed(plan, {f"cover_beats/{WB1_FIRST}/cover_type": "whiteboard"})) == PAUSE.format("title", "90.00")


def test_a_hole_in_a_window_comes_before_a_pause_in_it() -> None:
    title: Changes = {"cover_beats/+": {"tIn": 60, "tOut": 60, "cover_type": "title"}}
    assert refusal(changed(gated(), {**title, f"cover_beats/{WB1_LAST}/cover_type": "card"})) == (
        NOT_ONE_CLIP.format("WB1", "58.00-70.00"))


def test_two_bad_windows_show_the_first_ones_reason() -> None:
    plan = changed(gated(), {f"cover_beats/{WB2_ROW}/cover_type": "card",
                             "cover_beats/+": {"tIn": 60, "tOut": 60, "cover_type": "title"}})
    assert refusal(plan) == PAUSE.format("title", "60.00").replace("WB2", "WB1").replace("70.0-100.0", "50.0-70.0")


# ── the share of the runtime ────────────────────────────────────────────────────────────────────────────────────────
IS = ON_SCREEN / RUNTIME   # 46 s of 130


@pytest.mark.parametrize(("share", "why"), [
    ((IS, IS), None), ((0.3, 0.4), None), (None, None),
    ((0.36, 0.4), "whiteboard beats fill 46.0s = 35.4% of the estimated runtime 130.0s (spine + clip inserts + title pauses); the "
                  "target is 36% to 40% = 47 to 52s"),
    ((0.22, 0.28), "whiteboard beats fill 46.0s = 35.4% of the estimated runtime 130.0s (spine + clip inserts + title pauses); the "
                   "target is 22% to 28% = 29 to 36s"),
    ((IS + 1e-8, 1.0), "whiteboard beats fill 46.0s = 35.4% of the estimated runtime 130.0s (spine + clip inserts + title pauses); "
                       "the target is 35% to 100% = 46 to 130s")])
def test_the_share_of_the_runtime(share: tuple[float, float] | None, why: str | None) -> None:
    assert refusal(gated(), share=share) == why


def test_a_beat_painted_in_a_deck_area_counts_for_the_share() -> None:
    assert refusal(screenshare(), "screenshare", share=(50 / RUNTIME, 50 / RUNTIME)) is None


def test_a_video_with_a_share_and_no_whiteboard() -> None:
    assert refusal(bare(), share=(0.22, 0.28), faces=[]) == (
        "the video's whiteboard target is 22% to 28% of the runtime (GRAPH-PROGRESS.json settings.whiteboard_share) and "
        "COVER-PLAN.json carries no whiteboards")


def test_the_share_comes_after_the_windows_and_before_the_deck_area() -> None:
    plan = changed(screenshare(), {"face_body/0/id": "1", **TITLE_AT_90})
    assert refusal(plan, "screenshare", (0.5, 0.6)) == PAUSE.format("title", "90.00")
    assert str(refusal(changed(plan, {"cover_beats/-1": GONE}), "screenshare", (0.5, 0.6))).startswith("whiteboard beats fill 50.0s")
    assert refusal(plan, "screenshare") == "face_body row with a bad id '1' (FB<n>)"


# ── the pens, from the Remotion repo's pen.ts ───────────────────────────────────────────────────────────────────────
NAMED = PENS.replace("'neon-ink'", '"mograph-black"')


@pytest.mark.parametrize(("pen_file", "kit"), [
    (PENS, "neon-ink, paper-pastel"), (NAMED, "mograph-black, paper-pastel"),
    ("export const PENS = {\n  'chalk': CHALK,\n};\nconst MORE = { 'felt': FELT };", "chalk"),
    ("export const CHALK = { 'chalk': 1 };", "neon-ink, paper-pastel"), ("const PENS = {};", "neon-ink, paper-pastel"),
    ("", "neon-ink, paper-pastel"), (FileNotFoundError(2, "gone"), "neon-ink, paper-pastel"),
    (PermissionError(13, "no"), "neon-ink, paper-pastel")])
def test_the_pens_of_the_kit(pen_file: str | Exception, kit: str) -> None:
    plan = changed(gated(), {"whiteboards/0/pen": kit.split(", ")[0], "whiteboards/1/pen": "crayon"})
    assert refusal(plan, pen_file=pen_file) == CRAYON.replace("neon-ink, paper-pastel", kit)


def test_a_pen_file_that_is_no_text_crashes_every_plan() -> None:
    no_text = UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid start byte")
    with pytest.raises(UnicodeDecodeError):
        refusal(bare(), pen_file=no_text, faces=[])
    assert refusal(changed(gated(), {"whiteboards": {}}), pen_file=no_text) == NOT_A_LIST


# ── plans that crash the check ──────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("changes", "error", "text"), [
    ({"whiteboards/+": "WB3"}, AttributeError, NOT_A_ROW),
    ({"whiteboards/1/tIn": 10 ** 400}, OverflowError, "int too large to convert to float"),
    ({"face_body": ["FB1"]}, AttributeError, NOT_A_ROW), ({"face_body": 5}, TypeError, "'int' object is not iterable"),
    ({"face_body": [{"cover_type": "whiteboard", "tIn": 1}]}, KeyError, "'tOut'")])
def test_a_plan_that_crashes_the_check(changes: Changes, error: type[Exception], text: str) -> None:
    """The deck areas' rows are read here, in a gated video too: a beat painted into one is on screen."""
    with pytest.raises(error) as crash:
        refusal(changed(gated(), {**changes, "chapter_themes": []}))
    assert str(crash.value) == text


def test_the_deck_rows_are_read_between_the_cover_rows_and_the_windows() -> None:
    plan = changed(gated(), {"face_body": ["FB1"], f"cover_beats/{WB2_ROW}/asset": GONE})
    assert refusal(plan) == NO_BEAT
    with pytest.raises(AttributeError):   # the second beat has no cover row now, but that is asked later
        refusal(changed(plan, {f"cover_beats/{WB2_ROW}/cover_type": "card"}))
