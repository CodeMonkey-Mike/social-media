"""Pins what the longform graph says of a cover plan, while longform_graph.py is split into one module per stage (Mike's
order D3-1, roadmap D3): each reason to refuse a COVER-PLAN.json, letter for letter, which reason comes first, and the
plans that crash the check. The coverage node halts a video on that one reason, and the plan is fixed by it.

Here: the clean plans, and every part of the plan but two. The whiteboard beats are in test_whiteboard_check.py and the
deck areas in test_deck_area_check.py. The plans are made up (cover_plan_samples.py), and no file is read: `Path.read_text`
gives the Remotion repo's pen.ts as a made-up text (`refusal` in this file does both, for the three test files).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_cover_plan_check.py
"""
from __future__ import annotations

import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from unittest import mock

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import longform_graph as G  # noqa: E402
from cover_plan_samples import (  # noqa: E402
    CARD_PAUSE, CLEAN, DURATION, FACES, GONE, WB1_FIRST, WB1_LAST, Changes, Plan, bare, changed, gated)

sys.path.append(str(GRAPH.parents[2] / "scripts"))
from sibling_repos import remotion_dir  # noqa: E402

PEN_FILE = remotion_dir() / "src" / "whiteboard" / "pen.ts"
PENS = "export const PENS: Record<string, Pen> = { 'paper-pastel': PAPER_PASTEL, 'neon-ink': NEON_INK };"
Share = tuple[float, float]


def refusal(plan: Plan, face_mode: str = "gated", share: Share | None = None, faces: Sequence[Share] = FACES,
            pen_file: str | Exception = PENS) -> str | None:
    """What the check says of the plan. The check is taken by the name the coverage node calls it, and pen.ts, where the
    kit's pens are read, holds `pen_file` or can't be read."""
    check: Callable[..., str | None] = getattr(G, "_cover_plan_check")

    def read_text(path: Path, *_args: object, **_kwargs: object) -> str:
        assert path == PEN_FILE, f"the check read {path}"
        if isinstance(pen_file, Exception):
            raise pen_file
        return pen_file

    with mock.patch.object(Path, "read_text", read_text):
        return check(plan, faces, DURATION, share, CARD_PAUSE, face_mode=face_mode)


def shown_in_order(plan: Callable[[], Plan], faults: Sequence[tuple[Changes, str]], face_mode: str = "gated",
                   share: Share | None = None) -> list[str | None]:
    """The reason for a plan with every fault at once, then for one without the first fault, and so on to the last."""
    shown: list[str | None] = []
    for first in range(len(faults)):
        broken = plan()
        for changes, _ in reversed(faults[first:]):
            changed(broken, changes)
        shown.append(refusal(broken, face_mode, share))
    return shown


def reasons(faults: Sequence[tuple[Changes, str]]) -> list[str]:
    return [why for _, why in faults]


# ── clean plans ─────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("face_mode", list(CLEAN))
def test_a_clean_plan_passes(face_mode: str) -> None:
    """With a clip insert, a chapter theme and two whiteboard beats, one of them interrupted by a face line."""
    assert refusal(CLEAN[face_mode](), face_mode) is None


@pytest.mark.parametrize("face_mode", list(CLEAN))
def test_a_plan_without_the_optional_parts_passes(face_mode: str) -> None:
    assert refusal(bare(), "gated", faces=[]) is None
    plan = changed(CLEAN[face_mode](), {
        "chapter_themes": GONE, "whiteboards": None, "clip_inserts": [], "clip_inserts_note": "none",
        f"cover_beats/{WB1_LAST}/cover_type": "card", f"cover_beats/{WB1_FIRST}/cover_type": "card",
        "cover_beats/13/cover_type": "card", "cover_beats/4": GONE})
    if face_mode != "gated":
        changed(plan, {"face_body/0/asset": "C1", "face_body/-2/cover_type": "card", "face_body/-2/asset": "C3"})
    assert refusal(plan, face_mode) is None


def test_the_order_of_the_cover_rows_does_not_matter() -> None:
    plan = gated()
    plan["cover_beats"].reverse()
    assert refusal(plan) is None


# ── the keys and the beats ──────────────────────────────────────────────────────────────────────────────────────────
KEYS = ["cover_beats", "receipts", "envato_list", "chatgpt_list", "containers", "budget", "budget_check"]


@pytest.mark.parametrize("first", range(len(KEYS)))
def test_a_plan_without_some_of_its_keys(first: int) -> None:
    assert refusal(changed(gated(), dict.fromkeys([*KEYS[first:], "clip_inserts"], GONE))) == f"missing key {KEYS[first]}"


BEATS: list[tuple[Changes, str]] = [
    ({"clip_inserts": GONE},
     "missing key clip_inserts (clip inserts are considered on every video: [] plus clip_inserts_note when none)"),
    ({"cover_beats": []}, "cover_beats is empty"), ({"cover_beats": None}, "cover_beats is empty"),
    ({"cover_beats": {"1": {}}}, "cover_beats is empty"),
    ({"cover_beats/3/tIn": GONE}, "cover_beats rows malformed: 'tIn'"),
    ({"cover_beats/3/tOut": "soon"}, "cover_beats rows malformed: could not convert string to float: 'soon'"),
    ({"cover_beats/3/tIn": 10 ** 400}, "cover_beats rows malformed: int too large to convert to float"),
    ({"cover_beats/3": None}, "cover_beats rows malformed: 'NoneType' object is not subscriptable"),
    ({"cover_beats/1/tOut": 9.0}, "beat 10.0-9.0 has no length"),
    ({"cover_beats/1/tOut": 10.0}, "beat 10.0-10.0 has no length"),
    ({"cover_beats/13/tOut": 120.61}, "beat 70.0-120.61 runs past the spine (120.00s)"),
    ({"cover_beats/1/cover_type": "map"}, "beat 10.0: unknown cover_type 'map'"),
    ({"cover_beats/1/cover_type": GONE}, "beat 10.0: unknown cover_type None"),
    ({"cover_beats/1/cover_type": ["receipt"]}, "beat 10.0: unknown cover_type ['receipt']"),
    ({"cover_beats/1/cover_type": "Receipt"}, "beat 10.0: unknown cover_type 'Receipt'"),
]


@pytest.mark.parametrize(("changes", "why"), BEATS)
def test_the_beats(changes: Changes, why: str) -> None:
    assert refusal(changed(gated(), changes)) == why


@pytest.mark.parametrize("cover_type", ["title", "card", "container"])
def test_a_beat_that_may_have_no_length(cover_type: str) -> None:
    pause = {"tIn": 30.0, "tOut": 30.0, "cover_type": cover_type}
    assert refusal(changed(gated(), {"cover_beats/+": pause})) is None
    before = "beat 30.0-29.9 has no length"   # but never less than none
    assert refusal(changed(gated(), {"cover_beats/+": {**pause, "tOut": 29.9}})) == before


def test_the_reasons_for_one_beat_come_in_this_order() -> None:
    faults: list[tuple[Changes, str]] = [
        ({"cover_beats/13/tOut": 60}, "beat 70.0-60.0 has no length"),
        ({"cover_beats/13/tOut": 130}, "beat 70.0-130.0 runs past the spine (120.00s)"),
        ({"cover_beats/13/cover_type": "map"}, "beat 70.0: unknown cover_type 'map'")]
    assert shown_in_order(gated, faults) == reasons(faults)


def test_two_bad_beats_show_the_first_ones_reason() -> None:
    """The earlier beat's last reason comes before the later beat's first, whatever their order in the file."""
    plan = changed(gated(), {"cover_beats/1/cover_type": "map", "cover_beats/2/tOut": 15.0})
    plan["cover_beats"].reverse()
    assert refusal(plan) == "beat 10.0: unknown cover_type 'map'"


# ── the seconds without a cover ─────────────────────────────────────────────────────────────────────────────────────
# the face windows of a clean plan end at 10 and 62, and begin at 58 and 100
@pytest.mark.parametrize(("changes", "why"), [
    ({"cover_beats/2/tIn": 16.5}, None),
    ({"cover_beats/2/tIn": 16.51}, "0.51s uncovered between 16.00s and 16.51s (not a FACE window)"),
    ({"cover_beats/2/tIn": 15.95}, None), ({"cover_beats/2/tIn": 15.94}, "beats overlap near 15.94s"),
    ({"cover_beats/8": GONE}, "4.00s uncovered between 38.00s and 42.00s (not a FACE window)"),
    ({"cover_beats/0": GONE, "cover_beats/0/tIn": 10.04}, None),   # 10.04 s of face, of a window of 10
    ({"cover_beats/0": GONE, "cover_beats/0/tIn": 10.06}, "10.06s uncovered between 0.00s and 10.06s (not a FACE window)"),
    ({"cover_beats/0/tIn": 9.0, "cover_beats/0/tOut": 9.0}, None),   # a second of face after the title
    ({"cover_beats/11/tOut": 57.96}, None),
    ({"cover_beats/11/tOut": 57.94}, "4.06s uncovered between 57.94s and 62.00s (not a FACE window)"),
    ({"cover_beats/12/tIn": 62.06}, "4.06s uncovered between 58.00s and 62.06s (not a FACE window)"),
    ({"cover_beats/13/tOut": 99.96}, None), ({"cover_beats/13/tOut": 99.94}, "the last 20.06s of the spine are uncovered"),
    ({"cover_beats/13/tOut": 120.6}, None),
])
def test_every_second_without_a_face_has_a_cover(changes: Changes, why: str | None) -> None:
    said = refusal(changed(gated(), {"whiteboards": [], "chapter_themes": GONE, **{
        f"cover_beats/{row}/cover_type": "card" for row in (11, 12, 13)}, **changes}))
    assert said == why


@pytest.mark.parametrize(("last_face", "last_cover", "why"), [
    ((100, 119.4), 100, None), ((100, 119.39), 100, "the last 20.00s of the spine are uncovered"),
    ((58, 62), 119.5, None), ((58, 62), 119.49, "the last 0.51s of the spine are uncovered")])
def test_the_end_of_the_spine(last_face: Share, last_cover: float, why: str | None) -> None:
    plan = changed(bare(), {"cover_beats/0/tOut": last_cover})
    assert refusal(plan, faces=[last_face]) == why


def test_a_gap_from_one_face_window_to_the_next_is_not_seen() -> None:
    """48 seconds without a cover between two face windows pass, because both ends of the gap are in a window. A bug of
    today, pinned as it is."""
    rows = {"clip_inserts": [], "clip_inserts_note": "none", "whiteboards": []}
    plan = changed(gated(), {**rows, "cover_beats/12/cover_type": "card", "cover_beats/13/cover_type": "card"})
    del plan["cover_beats"][1:12]
    assert refusal(plan) is None
    assert refusal(changed(plan, {"cover_beats/1/tIn": 62.06})) == "52.06s uncovered between 10.00s and 62.06s (not a FACE window)"


# ── the b-roll: the references, the reused files, the budgets ───────────────────────────────────────────────────────
NO_REFERENCE = ("chatgpt_list row {} has no `reference` (a path under schedule-tweets/images/reference/ or the string "
                "'none exists (generic approved)')")


def renumbered(row: str, file: str, number: int, kind: str) -> str:
    return f"{row} reuses {file}-...: set n to {number} (the id is {kind}-{{n}}, so a renumbered row claims another slot's file)"


BR_4 = renumbered("envato_list row n=2", "assets/vid/BR-4", 4, "BR")
IMG_2 = renumbered("chatgpt_list row n=3", "assets/img/IMG-2", 2, "IMG")
BROLL: list[tuple[Changes, str]] = [
    *(({"chatgpt_list/1/reference": bad}, NO_REFERENCE.format(2)) for bad in (GONE, None, "", "  ", 7)),
    ({"chatgpt_list/0": {}}, NO_REFERENCE.format(None)),
    ({"envato_list/0/why": "assets/vid/BR-12-a.mp4 or assets/vid/BR-7-b.mp4"},
     "envato_list row n=1 names more than one reused file (BR-12, 7)"),
    ({"chatgpt_list/1/why": "assets/img/IMG-3-b.png"}, "chatgpt_list row n=2 names more than one reused file (IMG-2, 3)"),
    ({"envato_list/1/n": 2}, BR_4), ({"chatgpt_list/1/n": 3}, IMG_2),
    ({"chatgpt_list/1/n": GONE}, IMG_2.replace("n=3", "n=None")),
    ({"budget/envato_used": 4}, "Envato budget exceeded (4/3)"), ({"budget/chatgpt_used": "4"}, "ChatGPT budget exceeded (4/3)"),
    ({"budget": {"envato_used": 11}}, "Envato budget exceeded (11/None)"),        # no cap in the plan: 10
    ({"budget": {"chatgpt_used": 6}}, "ChatGPT budget exceeded (6/None)"),        # and 5
    ({"budget/envato_used": "two"}, "budget fields are not numbers"), ({"budget": [2, 2]}, "budget fields are not numbers"),
    ({"budget/chatgpt_image_max": None}, "budget fields are not numbers"),
]


@pytest.mark.parametrize(("changes", "why"), BROLL)
def test_the_broll(changes: Changes, why: str) -> None:
    assert refusal(changed(gated(), changes)) == why


@pytest.mark.parametrize("changes", [
    {"envato_list/1/n": "4"}, {"envato_list/1/again": "assets/vid/BR-4-clock.mp4"}, {"envato_list": None, "chatgpt_list": None},
    {"envato_list/0/why": "assets/img/IMG-9-a.png, assets/vid/BR-x.mp4"},   # another list's folder, and no number
    {"budget": None}, {"budget": {"envato_used": 10, "chatgpt_used": 5}}, {"budget/envato_used": 3.9}])
def test_broll_that_passes(changes: Changes) -> None:
    assert refusal(changed(gated(), changes)) is None


# ── the clip inserts ────────────────────────────────────────────────────────────────────────────────────────────────
NO_ROW_AT = "clip_inserts CLIP-1: no zero-length cover_beats row (cover_type clip-insert, tIn == tOut) at {}"
SECOND_CLIP = {**gated()["clip_inserts"][0], "id": "CLIP-2"}
INSERTS: list[tuple[Changes, str]] = [
    ({"clip_inserts": None}, "clip_inserts must be a list (empty when the video has none, with clip_inserts_note saying why)"),
    ({"clip_inserts/0/id": "CLIP-A"}, "clip_inserts row with a bad id 'CLIP-A' (CLIP-<n>)"),
    ({"clip_inserts/0/id": GONE}, "clip_inserts row with a bad id '' (CLIP-<n>)"),
    ({"clip_inserts/+": {"id": "CLIP-1"}}, "clip_inserts id CLIP-1 listed twice"),
    *(({f"clip_inserts/0/{key}": bad}, f"clip_inserts CLIP-1 is missing `{key}`")
      for key in ("source", "caption", "splice_at", "seconds") for bad in (GONE, None, "")),
    ({"clip_inserts/0/seconds": "8 s"}, "clip_inserts CLIP-1: splice_at / seconds must be numbers"),
    ({"clip_inserts/0/splice_at": [24]}, "clip_inserts CLIP-1: splice_at / seconds must be numbers"),
    ({"clip_inserts/0/splice_at": 0}, "clip_inserts CLIP-1: splice_at 0.0 is outside the spine (120.00s)"),
    ({"clip_inserts/0/splice_at": 120.06}, "clip_inserts CLIP-1: splice_at 120.06 is outside the spine (120.00s)"),
    ({"clip_inserts/0/splice_at": 120.05}, NO_ROW_AT.format(120.05)),
    ({"clip_inserts/0/seconds": 0.2}, "clip_inserts CLIP-1: seconds must be the clip's length"),
    ({"clip_inserts/0/splice_at": 24.06}, NO_ROW_AT.format(24.06)),
    ({"cover_beats/4": GONE}, NO_ROW_AT.format(24.0)),
    ({"cover_beats/+": {"tIn": 30.0, "tOut": 30.0, "cover_type": "clip-insert"}},
     "cover_beats clip-insert at 30.0 has no clip_inserts row"),
    ({"cover_beats/+": {"tIn": 24.06, "tOut": 24.06, "cover_type": "clip-insert"}},
     "cover_beats clip-insert at 24.06 has no clip_inserts row"),
    ({"clip_inserts": [], "clip_inserts_note": "none"}, "cover_beats clip-insert at 24.0 has no clip_inserts row"),
    *(({"clip_inserts": [], "cover_beats/4": GONE, "clip_inserts_note": note},
       "clip_inserts is empty and clip_inserts_note does not say why (clip inserts are considered on every video)")
      for note in ("", "  ")),
    ({"clip_inserts": [], "cover_beats/4": GONE},
     "clip_inserts is empty and clip_inserts_note does not say why (clip inserts are considered on every video)"),
]


@pytest.mark.parametrize(("changes", "why"), INSERTS)
def test_the_clip_inserts(changes: Changes, why: str) -> None:
    assert refusal(changed(gated(), changes)) == why


@pytest.mark.parametrize("changes", [
    {"clip_inserts/0/splice_at": 24.04}, {"clip_inserts/0/splice_at": "24.0"}, {"clip_inserts/0/seconds": 0.21},
    {"clip_inserts/+": SECOND_CLIP}])   # two clips at one pause
def test_clip_inserts_that_pass(changes: Changes) -> None:
    assert refusal(changed(gated(), changes)) is None


def test_the_reasons_for_one_clip_insert_come_in_this_order() -> None:
    faults: list[tuple[Changes, str]] = [
        ({"clip_inserts/1/id": "2"}, "clip_inserts row with a bad id '2' (CLIP-<n>)"),
        ({"clip_inserts/1/id": "CLIP-1"}, "clip_inserts id CLIP-1 listed twice"),
        *(({f"clip_inserts/1/{key}": ""}, f"clip_inserts CLIP-2 is missing `{key}`")
          for key in ("source", "caption", "splice_at", "seconds")),
        ({"clip_inserts/1/seconds": "8 s"}, "clip_inserts CLIP-2: splice_at / seconds must be numbers"),
        ({"clip_inserts/1/splice_at": -1}, "clip_inserts CLIP-2: splice_at -1.0 is outside the spine (120.00s)"),
        ({"clip_inserts/1/seconds": 0}, "clip_inserts CLIP-2: seconds must be the clip's length"),
        ({"clip_inserts/1/splice_at": 30}, NO_ROW_AT.format(30.0).replace("CLIP-1", "CLIP-2"))]
    assert shown_in_order(lambda: changed(gated(), {"clip_inserts/+": dict(SECOND_CLIP)}), faults) == reasons(faults)


def test_two_bad_clip_inserts_show_the_first_ones_reason() -> None:
    plan = changed(gated(), {"clip_inserts/0/splice_at": 30, "clip_inserts/+": {"id": "no id"}})
    assert refusal(plan) == NO_ROW_AT.format(30.0)


# ── the chapter themes ──────────────────────────────────────────────────────────────────────────────────────────────
LOOK = {"accent": "#ffd700", "image_style": "house"}
THEMES: list[tuple[Changes, str]] = [
    ({"chapter_themes": []}, "chapter_themes must be an object keyed by chapter id (CH1, CH2 ...)"),
    ({"chapter_themes/Chapter 2": LOOK}, "chapter_themes: bad entry 'Chapter 2'"),
    ({"chapter_themes/CH2": "gold"}, "chapter_themes: bad entry 'CH2'"),
    *(({"chapter_themes/CH1/accent": bad}, "chapter_themes CH1: accent must be a #rrggbb colour")
      for bad in (GONE, "gold", "#ffd70", "#ffd700ff")),
    *(({"chapter_themes/CH1/image_style": bad}, "chapter_themes CH1: image_style is required (the chapter's ChatGPT image "
                                                "look; 'house' for the persona default)") for bad in (GONE, "", " ")),
    ({"chapter_themes/CH1/image_style": "", "chapter_themes/no chapter": LOOK},   # the first chapter's reason, not the first rule's
     "chapter_themes CH1: image_style is required (the chapter's ChatGPT image look; 'house' for the persona default)"),
    ({"chapter_themes/CH1": {}}, "chapter_themes CH1: accent must be a #rrggbb colour"),
]


@pytest.mark.parametrize(("changes", "why"), THEMES)
def test_the_chapter_themes(changes: Changes, why: str) -> None:
    assert refusal(changed(gated(), changes)) == why


def test_a_plan_may_name_no_theme() -> None:
    assert refusal(changed(gated(), {"chapter_themes": {}})) is None


# ── the order of the parts ──────────────────────────────────────────────────────────────────────────────────────────
PARTS: list[tuple[Changes, str]] = [   # each part's fault leaves the parts after it readable, so one plan has them all
    ({"receipts": GONE}, "missing key receipts"),
    ({"cover_beats/2/tOut": "x"}, "cover_beats rows malformed: could not convert string to float: 'x'"),
    ({"cover_beats/1/cover_type": "map"}, "beat 10.0: unknown cover_type 'map'"),
    ({"cover_beats/2/tIn": 15.0}, "beats overlap near 15.00s"),
    ({"cover_beats/13/tOut": 90.0}, "the last 30.00s of the spine are uncovered"),
    ({"chatgpt_list/0/reference": ""}, NO_REFERENCE.format(1)),
    ({"envato_list/1/n": 2}, BR_4),
    ({"chatgpt_list/1/n": 3}, IMG_2),
    ({"budget/envato_used": 4}, "Envato budget exceeded (4/3)"),
    ({"budget/chatgpt_used": 4}, "ChatGPT budget exceeded (4/3)"),
    ({"clip_inserts/0/id": "1"}, "clip_inserts row with a bad id '1' (CLIP-<n>)"),
    ({"cover_beats/+": {"tIn": 30.0, "tOut": 30.0, "cover_type": "clip-insert"}},
     "cover_beats clip-insert at 30.0 has no clip_inserts row"),
    ({"whiteboards/0/id": "1"}, "whiteboards row with a bad id '1' (WB<n>)"),
]
GATED_END: list[tuple[Changes, str]] = [
    ({"face_body": ["a row"]}, "face_body rows are only for FACE MODE = screenshare (this video is gated-face)"),
    ({"chapter_themes": []}, "chapter_themes must be an object keyed by chapter id (CH1, CH2 ...)")]
SCREENSHARE_END: list[tuple[Changes, str]] = [
    ({"face_body": None}, "face_body must be a list (FACE MODE = screenshare: one row per FACE window naming its deck-area content)"),
    GATED_END[1]]
MIXED_END: list[tuple[Changes, str]] = [
    ({"visible_windows/0/kind": "both"}, "visible_windows row 1 kind 'both' is not face | screenshare"),
    ({"face_body": None}, "face_body must be a list (FACE MODE = mixed: one row per SCREENSHARE window naming its deck-area content)"),
    GATED_END[1]]


@pytest.mark.parametrize(("face_mode", "end"), [
    ("gated", GATED_END[1:]), ("screenshare", SCREENSHARE_END), ("mixed", MIXED_END)])
def test_the_first_reason_is_the_one_shown(face_mode: str, end: list[tuple[Changes, str]]) -> None:
    """A plan with a fault in every part. Each round mends the fault that was shown, and the next one shows."""
    faults = [*PARTS, *end]
    assert shown_in_order(CLEAN[face_mode], faults, face_mode) == reasons(faults)


@pytest.mark.parametrize(("changes", "why"), [
    ({"cover_beats/2/tIn": 15.0, "cover_beats/13/cover_type": "map"}, "beat 70.0: unknown cover_type 'map'"),
    ({"chatgpt_list/0/why": "assets/img/IMG-7-a.png", "chatgpt_list/1/reference": ""}, NO_REFERENCE.format(2)),
    ({"chatgpt_list/0/why": "assets/img/IMG-7-a.png", "envato_list/1/n": 2}, BR_4),
    ({"cover_beats/0/cover_type": "clip-insert", "clip_inserts/0/seconds": 0}, "clip_inserts CLIP-1: seconds must be the clip's length"),
])
def test_all_rows_are_read_for_one_part_before_the_next_part(changes: Changes, why: str) -> None:
    """The later part's fault is in an earlier row."""
    assert refusal(changed(gated(), changes)) == why


def test_deck_rows_in_a_gated_video_come_after_the_whiteboards_and_before_the_themes() -> None:
    rows: list[object] = [{"id": "FB1", "cover_type": "card"}]
    plan = changed(gated(), {"face_body": rows, "chapter_themes": [], "whiteboards/1/pen": "crayon"})
    assert str(refusal(plan)).startswith("whiteboards WB2: pen 'crayon' is not a kit pen")
    assert refusal(changed(plan, {"whiteboards/1/pen": "neon-ink"})) == GATED_END[0][1]
    assert refusal(changed(plan, {"face_body": []})) == GATED_END[1][1]


# ── plans that crash the check ──────────────────────────────────────────────────────────────────────────────────────
NOT_A_ROW = "'str' object has no attribute 'get'"


@pytest.mark.parametrize(("changes", "error", "text"), [
    ({"chatgpt_list/+": "a door"}, AttributeError, NOT_A_ROW), ({"chatgpt_list": 5}, TypeError, "'int' object is not iterable"),
    ({"envato_list": 5}, TypeError, "'int' object is not iterable"), ({"clip_inserts/+": "CLIP-2"}, AttributeError, NOT_A_ROW),
    ({"envato_list/+": "assets/vid/BR-9-a.mp4"}, AttributeError, NOT_A_ROW),
    ({"clip_inserts/0/seconds": 10 ** 400}, OverflowError, "int too large to convert to float")])
def test_a_plan_that_crashes_the_check(changes: Changes, error: type[Exception], text: str) -> None:
    with pytest.raises(error) as crash:
        refusal(changed(gated(), {**changes, "budget/envato_used": 2}))
    assert str(crash.value) == text


def test_a_crash_keeps_its_place_in_the_order() -> None:
    plan = changed(gated(), {"envato_list": 5, "chatgpt_list/0/reference": "", "budget/envato_used": 4})
    assert refusal(plan) == NO_REFERENCE.format(1)
    with pytest.raises(TypeError):
        refusal(changed(plan, {"chatgpt_list/0/reference": "a.png"}))
    assert refusal(changed(plan, {"envato_list": []})) == "Envato budget exceeded (4/3)"


def test_a_row_of_the_broll_that_names_no_file_is_never_opened() -> None:
    assert refusal(changed(gated(), {"envato_list/+": "a clock"})) is None
