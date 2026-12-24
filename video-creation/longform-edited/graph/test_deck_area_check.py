"""Pins what the longform graph says of the deck areas of a cover plan, while longform_graph.py is split into one module per
stage (Mike's order D3-1, roadmap D3): in a screen share the comp paints the deck area with the plan's `face_body` rows. Each
reason to refuse them, letter for letter, and which reason comes first, for a video of screen shares only (FACE MODE =
screenshare) and for one with both kinds of visible window (mixed).

Every plan goes through the check of the whole plan (`refusal` in test_cover_plan_check.py), as in the coverage node. The
plans are made up (cover_plan_samples.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_deck_area_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
from cover_plan_samples import CLEAN, GONE, Changes, bare, changed, gated, mixed, screenshare  # noqa: E402
from test_cover_plan_check import NOT_A_ROW, reasons, refusal, shown_in_order  # noqa: E402

WINDOWS = "[(0.0, 10.0), (58.0, 62.0), (100.0, 120.0)]"
ROW = {"id": "FB9", "tIn": 110.0, "tOut": 112.0, "cover_type": "container", "asset": "C1"}
CANVAS = "face_body {}: canvas is the deck area 1464x1080 (the comp scales the 1920x1080 stage into it)"
CLOCK = "face_body FB3: `from` must be 8.00 (its tIn minus the WB1 beat's tIn; the clip's clock runs with the spine)"
KIND = ("face_body FB1: cover_type {!r} is not one of container, card, diagram, timeline, animated-chart, real-chart, receipt, "
        "whiteboard (no Envato, no ChatGPT in a deck area)")
NO_ROW = "has no face_body row (every screen share needs its deck-area content)"

# ── the rows of a screen-share video: FB1 and FB2 are in the first window, FB3 in the second, FB4 in the third ───────
ROWS: list[tuple[Changes, str]] = [
    *(({"face_body": bad}, "face_body must be a list (FACE MODE = screenshare: one row per FACE window naming its deck-area "
                           "content)") for bad in (GONE, None, "")),
    ({"face_body/0/id": "B1"}, "face_body row with a bad id 'B1' (FB<n>)"),
    ({"face_body/0/id": GONE}, "face_body row with a bad id '' (FB<n>)"),
    ({"face_body/1/id": "FB1"}, "face_body id FB1 listed twice"),
    *(({"face_body/0/tIn": bad}, "face_body FB1: tIn / tOut must be numbers (final-spine seconds)") for bad in (GONE, None, "x")),
    ({"face_body/0/tIn": -1}, "face_body FB1: -1.0-6.0 is outside the spine (120.00s)"),
    ({"face_body/0/tOut": 0}, "face_body FB1: 0.0-0.0 is outside the spine (120.00s)"),
    ({"face_body/3/tOut": 120.61}, "face_body FB4: 100.0-120.61 is outside the spine (120.00s)"),
    ({"face_body/3/tOut": 120.6}, f"face_body FB4: 100.0-120.6 does not sit inside one FACE window {WINDOWS}"),
    ({"face_body/3/tOut": 120.06}, f"face_body FB4: 100.0-120.06 does not sit inside one FACE window {WINDOWS}"),
    ({"face_body/3/tIn": 99.94}, f"face_body FB4: 99.94-120.0 does not sit inside one FACE window {WINDOWS}"),
    ({"face_body/3/tIn": 60}, f"face_body FB4: 60.0-120.0 does not sit inside one FACE window {WINDOWS}"),
    ({"cover_beats/0/tIn": 9.0, "cover_beats/0/tOut": 9.5, "cover_beats/0/cover_type": "card"},
     "face_body FB2: 6.0-10.0 overlaps a cover_beats row 9.0-9.5 (a FACE window carries no cover)"),
    *(({"face_body/0/cover_type": bad}, KIND.format(bad)) for bad in ("envato-video", "title", "")),
    ({"face_body/0/cover_type": GONE}, KIND.format("")),
    *(({"face_body/0/asset": bad}, "face_body FB1 names no `asset` (a receipts[] / containers[] / whiteboards[] id)")
      for bad in (GONE, None, "")),
    ({"face_body/1/asset": "C1"}, "face_body FB2: receipt 'C1' has no receipts[] row"),
    ({"receipts": None}, "face_body FB2: receipt 'R1' has no receipts[] row"),
    ({"face_body/2/asset": "C1"}, "face_body FB3: whiteboard 'C1' has no whiteboards[] row"),
    ({"face_body/2/asset": "WB2"}, "face_body FB3: 58.0-62.0 runs outside the WB2 window 70.0-100.0"),
    ({"face_body/2/from": "8 s"}, "face_body FB3: `from` must be a number (seconds into the WB1 clip)"),
    ({"face_body/2/from": [8]}, "face_body FB3: `from` must be a number (seconds into the WB1 clip)"),
    *(({"face_body/2/from": bad}, CLOCK) for bad in (GONE, None, 0, 7.94, 8.06)),
    *(({"face_body/0/cover_type": kind, "face_body/0/asset": "R1"}, f"face_body FB1: {kind} 'R1' has no containers[] row")
      for kind in ("container", "card", "diagram", "timeline", "animated-chart", "real-chart")),
    ({"face_body/0/canvas": "1920x1080"}, CANVAS.format("FB1")), ({"face_body/2/canvas": "square"}, CANVAS.format("FB3")),
    ({"face_body/1/tIn": 5.9}, "face_body FB2: overlaps another face_body row in the same FACE window (0.0-6.0)"),
    ({"face_body/2": GONE}, f"FACE window 2 (58.00-62.00s) {NO_ROW}"),
    ({"face_body": []}, f"FACE window 1 (0.00-10.00s) {NO_ROW}"),
]


@pytest.mark.parametrize(("changes", "why"), ROWS)
def test_the_rows_of_a_screen_share(changes: Changes, why: str) -> None:
    assert refusal(changed(screenshare(), changes), "screenshare") == why


@pytest.mark.parametrize("changes", [
    {"face_body/0/cover_type": "Container"}, {"face_body/0/canvas": None}, {"face_body/0/canvas": "1464 X 1080"},
    {"face_body/2/from": 7.96}, {"face_body/2/from": "8.04"},
    {"cover_beats/13/tOut": 99.96, "face_body/3/tIn": 99.96, "face_body/3/tOut": 120.04},
    {"face_body/1": GONE},                                       # a window with a row for its first seconds only
    {"cover_beats/0/tIn": 9.0, "cover_beats/0/tOut": 9.0}])      # a pause covers nothing
def test_rows_that_pass(changes: Changes) -> None:
    assert refusal(changed(screenshare(), changes), "screenshare") is None


@pytest.mark.parametrize(("begins", "ends", "why"), [
    (42, 61.96, None), (42, 61.94, "face_body FB3: 58.0-62.0 runs outside the WB1 window 42.0-61.94"),
    (58.04, 74, None), (58.06, 74, "face_body FB3: 58.0-62.0 runs outside the WB1 window 58.06-74.0")])
def test_a_beat_that_ends_or_begins_in_the_screen_share(begins: float, ends: float, why: str | None) -> None:
    """WB1 is drawn before the screen share and into it, or from it on. Another cover has the rest of WB1's old window."""
    before: Changes = {**{f"cover_beats/{row}/cover_type": "whiteboard" for row in (9, 10)},
                       **{f"cover_beats/{row}/asset": "WB1" for row in (9, 10)}, "cover_beats/12/cover_type": "card"}
    after: Changes = {"cover_beats/11/cover_type": "card", "cover_beats/12/tOut": 74, "cover_beats/13/tIn": 74, "whiteboards/1/tIn": 74}
    window: Changes = {"whiteboards/0/tIn": begins, "whiteboards/0/tOut": ends, "face_body/2/from": max(0, 58 - begins)}
    plan = changed(screenshare(), {**(before if begins < 58 else after), **window})
    assert refusal(plan, "screenshare") == why


def test_the_reasons_for_one_row_come_in_this_order() -> None:
    faults: list[tuple[Changes, str]] = [
        ({"face_body/2/id": "3"}, "face_body row with a bad id '3' (FB<n>)"),
        ({"face_body/2/id": "FB1"}, "face_body id FB1 listed twice"),
        ({"face_body/2/tIn": "x"}, "face_body FB3: tIn / tOut must be numbers (final-spine seconds)"),
        ({"face_body/2/tIn": 200}, "face_body FB3: 200.0-62.0 is outside the spine (120.00s)"),
        ({"face_body/2/tIn": 57}, f"face_body FB3: 57.0-62.0 does not sit inside one FACE window {WINDOWS}"),
        ({"cover_beats/0/tIn": 59, "cover_beats/0/tOut": 60, "cover_beats/0/cover_type": "card"},
         "face_body FB3: 58.0-62.0 overlaps a cover_beats row 59.0-60.0 (a FACE window carries no cover)"),
        ({"face_body/2/cover_type": "map"}, KIND.format("map").replace("FB1", "FB3")),
        ({"face_body/2/asset": ""}, "face_body FB3 names no `asset` (a receipts[] / containers[] / whiteboards[] id)"),
        ({"face_body/2/asset": "C1"}, "face_body FB3: whiteboard 'C1' has no whiteboards[] row"),
        ({"face_body/2/asset": "WB2"}, "face_body FB3: 58.0-62.0 runs outside the WB2 window 70.0-100.0"),
        ({"face_body/2/from": "x"}, "face_body FB3: `from` must be a number (seconds into the WB1 clip)"),
        ({"face_body/2/from": 1}, CLOCK), ({"face_body/2/canvas": "square"}, CANVAS.format("FB3")),
        ({"face_body/1": {**ROW, "id": "FB2", "tIn": 58.0, "tOut": 59.0}},
         "face_body FB3: overlaps another face_body row in the same FACE window (58.0-59.0)"),
        ({"face_body/3": GONE}, f"FACE window 3 (100.00-120.00s) {NO_ROW}")]
    assert shown_in_order(screenshare, faults, "screenshare") == reasons(faults)


def test_two_bad_rows_show_the_first_ones_reason() -> None:
    plan = changed(screenshare(), {"face_body/0/canvas": "square", "face_body/1/id": "2", "face_body/2/id": "3"})
    assert refusal(plan, "screenshare") == CANVAS.format("FB1")


def test_a_row_is_compared_with_the_earlier_rows_of_its_window() -> None:
    row = {**ROW, "tIn": 1.0, "tOut": 9.0}   # over both rows of the first window
    assert refusal(changed(screenshare(), {"face_body/+": row}), "screenshare") == (
        "face_body FB9: overlaps another face_body row in the same FACE window (0.0-6.0)")


def test_a_screen_share_video_without_a_face_window() -> None:
    assert refusal(changed(bare(), {"face_body": []}), "screenshare", faces=[]) is None
    assert refusal(changed(bare(), {"face_body": [ROW]}), "screenshare", faces=[]) == (
        "face_body rows exist but the spine has no FACE window")


# ── the visible windows of a mixed video ────────────────────────────────────────────────────────────────────────────
STAMP = ("FACE MODE = mixed but COVER-PLAN.json carries no `visible_windows` (the coverage node stamps it from "
         "scripts/window_kinds.py; re-drive coverage)")


@pytest.mark.parametrize(("changes", "why"), [
    *(({"visible_windows": bad}, STAMP) for bad in (GONE, None, [], {"1": "face"})),
    ({"visible_windows/2": GONE}, "visible_windows lists 2 window(s), AS-RECORDED.md 3"),
    *(({"visible_windows/1/tIn": bad}, "visible_windows row 2 needs numeric tIn / tOut") for bad in (GONE, None, "x")),
    ({"visible_windows/1": "face"}, "visible_windows row 2 needs numeric tIn / tOut"),
    ({"visible_windows/1/tIn": 58.06}, "visible_windows row 2 58.06-62.0 is not AS-RECORDED window 2 58.0-62.0"),
    ({"visible_windows/1/tOut": 61.94}, "visible_windows row 2 58.0-61.94 is not AS-RECORDED window 2 58.0-62.0"),
    ({"visible_windows/1/kind": "Face"}, "visible_windows row 2 kind 'Face' is not face | screenshare"),
    ({"visible_windows/1/kind": GONE}, "visible_windows row 2 kind None is not face | screenshare"),
    ({"visible_windows/0/kind": "both", "visible_windows/1/tIn": "x"},      # the first row's reason, not the first rule's
     "visible_windows row 1 kind 'both' is not face | screenshare"),
    ({"visible_windows/2": GONE, "visible_windows/0/kind": "both"}, "visible_windows lists 2 window(s), AS-RECORDED.md 3"),
    ({"visible_windows/1": {"tIn": 59, "tOut": "x", "kind": "both"}}, "visible_windows row 2 needs numeric tIn / tOut"),
    ({"visible_windows/1": {"tIn": 59, "tOut": 62, "kind": "both"}},
     "visible_windows row 2 59.0-62.0 is not AS-RECORDED window 2 58.0-62.0"),
    ({"visible_windows/1/tIn": 58.04, "visible_windows/1/tOut": "61.96"}, None)])
def test_the_visible_windows(changes: Changes, why: str | None) -> None:
    assert refusal(changed(mixed(), changes), "mixed") == why


# ── the rows of a mixed video: the first window is a face, the other two are screen shares ──────────────────────────
MIXED: list[tuple[Changes, str]] = [
    *(({"face_body": bad}, "face_body must be a list (FACE MODE = mixed: one row per SCREENSHARE window naming its deck-area "
                           "content)") for bad in (GONE, None, {})),
    ({"face_body/+": {**ROW, "tIn": 2.0, "tOut": 4.0}},
     "face_body FB9: 2.0-4.0 lands in FACE window F1 (0.00-10.00s), a GATED face scene (kind face): face_body rows go on "
     "SCREENSHARE windows only (house rule #1c)"),
    ({"face_body/0": {"tIn": 9.99, "tOut": 12}},
     "face_body None: 9.99-12.0 lands in FACE window F1 (0.00-10.00s), a GATED face scene (kind face): face_body rows go on "
     "SCREENSHARE windows only (house rule #1c)"),
    ({"face_body/1/tIn": GONE}, "face_body FB4: tIn / tOut must be numbers (final-spine seconds)"),
    ({"face_body/0/tIn": 10, "face_body/0/tOut": 12},
     "face_body FB3: 10.0-12.0 does not sit inside one FACE window [(58.0, 62.0), (100.0, 120.0)]"),
    ({"face_body/1": GONE}, f"SCREENSHARE window 100.00-120.00s {NO_ROW}"),
    ({"face_body": []}, f"SCREENSHARE window 58.00-62.00s {NO_ROW}"),
    ({"visible_windows/1/kind": "face", "visible_windows/2/kind": "face"},
     "face_body FB3: 58.0-62.0 lands in FACE window F2 (58.00-62.00s), a GATED face scene (kind face): face_body rows go on "
     "SCREENSHARE windows only (house rule #1c)"),
]


@pytest.mark.parametrize(("changes", "why"), MIXED)
def test_the_rows_of_a_mixed_video(changes: Changes, why: str) -> None:
    assert refusal(changed(mixed(), changes), "mixed") == why


def test_a_row_on_a_face_window_is_named_before_any_other_fault_of_the_rows() -> None:
    faults: Changes = {"face_body/0/id": "3", "face_body/1/tIn": 9.0, "receipts": ["R1"]}
    assert str(refusal(changed(mixed(), faults), "mixed")).startswith("face_body FB4: 9.0-120.0 lands in FACE window F1")


def test_a_mixed_video_without_a_screen_share() -> None:
    faces_only = {f"visible_windows/{i}/kind": "face" for i in range(3)}
    assert refusal(changed(mixed(), {**faces_only, "face_body": []}), "mixed") is None
    assert refusal(changed(mixed(), {**faces_only, "face_body": [{"id": "FB1", "tIn": "x"}]}), "mixed") == (
        "face_body rows exist but the spine has no SCREENSHARE window (FACE MODE = mixed)")


def test_the_windows_come_before_the_rows() -> None:
    assert refusal(changed(mixed(), {"visible_windows": [], "face_body": None}), "mixed") == STAMP


# ── a gated video has no deck area ──────────────────────────────────────────────────────────────────────────────────
def test_a_gated_video_has_no_rows() -> None:
    assert refusal(changed(gated(), {"face_body": [ROW]})) == (
        "face_body rows are only for FACE MODE = screenshare (this video is gated-face)")
    assert refusal(changed(gated(), {"face_body": [], "visible_windows": "none"})) is None


# ── plans that crash the check ──────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("changes", "error", "text"), [
    ({"receipts/+": "R2"}, AttributeError, NOT_A_ROW), ({"containers": [7]}, AttributeError, "'int' object has no attribute 'get'"),
    ({"receipts": 7}, TypeError, "'int' object is not iterable"),
    ({"receipts": ["R1"], "containers": [7]}, AttributeError, NOT_A_ROW),   # the receipts are read first
    ({"face_body/+": "FB5"}, AttributeError, NOT_A_ROW), ({"face_body/-2/tIn": GONE}, KeyError, "'tIn'"),   # FB3, a whiteboard
    ({"face_body/-1/tIn": -(10 ** 400)}, OverflowError, "int too large to convert to float")])
@pytest.mark.parametrize("face_mode", ["screenshare", "mixed"])
def test_a_plan_that_crashes_the_check(face_mode: str, changes: Changes, error: type[Exception], text: str) -> None:
    with pytest.raises(error) as crash:
        refusal(changed(CLEAN[face_mode](), changes), face_mode)
    assert str(crash.value) == text


@pytest.mark.parametrize("face_mode", ["screenshare", "mixed"])
def test_the_lists_the_rows_name_are_read_before_the_first_row_is_judged(face_mode: str) -> None:
    """And only when there are rows to judge: a gated video never reads them."""
    changes: Changes = {"receipts": ["R1"], "containers": [7]}
    with pytest.raises(AttributeError):
        refusal(changed(CLEAN[face_mode](), {**changes, "face_body/0/id": "1", "face_body/1/id": "1"}), face_mode)
    assert str(refusal(changed(CLEAN[face_mode](), {**changes, "face_body": None}), face_mode)).startswith("face_body must be a list")
    assert refusal(changed(gated(), changes)) is None
