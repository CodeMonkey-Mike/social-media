"""Pins what the longform graph's transitions node asks of a TRANSITION-PLAN.json for the video's face style and face mode,
while longform_graph.py is split into one module per stage (Mike's order D3-1, roadmap D3): a clean plan for each of them,
each sentence it refuses one with, and which windows and rows it looks at. It only asks once the plan itself has passed
(test_transition_plan_check.py).

Mike is visible four times in the made-up video: at 0, 20, 44 and 55.25 seconds. Nothing real runs, and the made-up project is in
pytest's temp folder: transition_samples.py has the stand-ins and the clean plans.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_face_style_check.py
"""
from __future__ import annotations

import json
import re
import sys
from collections.abc import Iterator, Sequence
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
from blueprint_samples import Outside, halted, no_heartbeat, put, step  # noqa: E402
from cover_plan_samples import GONE, Changes, changed  # noqa: E402
from transition_samples import (  # noqa: E402
    IDS, JUMPCUTS, LIBRARY_READ, MEASURED, PROGRAMS, PUNCH, WRITTEN, as_recorded, clean, library_of, put_windows, run, settle,
    stand_in)

REFUSED = "TRANSITION-PLAN.json failed verification: {} (fix the plan and re-drive; --redo transitions re-runs the strategist)"
STYLES, MODES = ("leak", "glitch", "optics"), ("gated", "mixed", "screenshare")
ON_A_SCREEN_SHARE = ("face mode is mixed but {} punch row(s) at {} land in a SCREENSHARE window [(44.0, 48.5), (55.25, 58.0)] (a "
                     "screen share is never zoomed; punch rows go on the gated FACE windows only)")
NO_OPTICS = "face style is optics but the cut-in of F{} at {}s has no face-cut row on a ZOOM Optics id"
NO_SWING = "face style is glitch but no face-cut row uses a lib:split-swinging-offset-* id (every cover->face cut-in must)"
IN, OUT = "lib:zoom-optics-in", "lib:zoom-optics-out"


@pytest.fixture
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Outside]:
    yield stand_in(monkeypatch, tmp_path)
    assert no_heartbeat(), "the node wrote the real dashboard heartbeat"


def video(outside: Outside, style: str, mode: str) -> None:
    settle(outside.project, face_style=style, face_mode=mode)
    put_windows(outside.project, mode)


def add_to_library(outside: Outside, tid: str) -> None:
    library_of(outside).write_text(json.dumps([{"id": i} for i in (*IDS, tid)]), encoding="utf-8")


def refused(outside: Outside, plan: object) -> str:
    """Why the node halts the video with this plan. It asked for no program."""
    why = halted(run(outside, plan), "transitions")
    before, after = REFUSED.split("{}")
    assert why.startswith(before) and why.endswith(after)
    assert outside.asked == [MEASURED, LIBRARY_READ]
    return why.removeprefix(before).removesuffix(after)


# ── plans that pass ─────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("style", STYLES)
def test_a_clean_plan_of_each_style_and_mode(outside: Outside, style: str, mode: str) -> None:
    video(outside, style, mode)
    assert step(run(outside, clean(style, mode)), "transitions") == WRITTEN
    assert outside.asked == [MEASURED, LIBRARY_READ, *PROGRAMS]


@pytest.mark.parametrize(("style", "mode"), [(None, None), ("sparkle", None), (None, "voice-only")])
@pytest.mark.parametrize("plan_of", STYLES)
def test_a_video_without_a_style_asks_nothing(outside: Outside, style: str | None, mode: str | None, plan_of: str) -> None:
    """Nor does one with light leaks, and neither document with the windows is opened."""
    settle(outside.project, face_style=style, face_mode=mode)
    assert step(run(outside, clean(plan_of)), "transitions") == WRITTEN


def test_the_plan_itself_comes_first(outside: Outside) -> None:
    video(outside, "glitch", "screenshare")
    assert refused(outside, changed(clean(), {"transitions/9/tc": 99})) == "row at 99.0s is outside the spine (70.04s)"


# ── a video that is all screen share ────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("style", STYLES)
@pytest.mark.parametrize("role", ["punch-leak", "punch-glitch"])
def test_a_punch_row_in_a_screen_share(outside: Outside, style: str, role: str) -> None:
    video(outside, style, "screenshare")
    assert refused(outside, changed(clean(), {f"transitions/{PUNCH}/role": role})) == (
        "face mode is screenshare (house rule #1b) but the plan carries 1 punch row(s) at [23.5] (a screen share is never zoomed)")


def test_the_first_six_punch_rows_are_named(outside: Outside) -> None:
    video(outside, "leak", "screenshare")
    rows = {f"transitions/{n}/role": "punch-leak" for n in (*range(7), 9)}
    assert refused(outside, changed(clean(), rows)) == (
        "face mode is screenshare (house rule #1b) but the plan carries 8 punch row(s) at [10.0, 20.0, 26.0, 23.5, 44.0, 48.5] (a "
        "screen share is never zoomed)")


@pytest.mark.parametrize("mode", ["mixed", "screenshare"])
def test_a_punch_in_row_in_a_screen_share(outside: Outside, mode: str) -> None:
    """As it is today: it is no punch row, the two roles above are."""
    video(outside, "leak", mode)
    punch_in = {"tc": 45.0, "role": "punch-in", "id": "hand:fade"}
    assert step(run(outside, changed(clean("leak", mode), {"transitions/+": punch_in})), "transitions") == WRITTEN


def test_a_video_that_is_all_screen_share_has_no_face_style(outside: Outside) -> None:
    """No split swinging offset, no Optics id, and no window's document."""
    for style in STYLES:
        settle(outside.project, face_style=style, face_mode="screenshare")
        assert step(run(outside, clean("leak", "screenshare")), "transitions") == WRITTEN


# ── a mixed video ───────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("tc", "refuses"), [
    (43.94, False), (43.96, True), (46, True), ("48.5", True), (48.54, True), (48.56, False), (55.21, True), (59.0, False),
    (float("nan"), False)])
@pytest.mark.parametrize("style", STYLES)
def test_a_punch_row_in_a_screen_share_of_a_mixed_video(outside: Outside, style: str, tc: object, refuses: bool) -> None:
    """The window's edges have 0.05 s of room."""
    video(outside, style, "mixed")
    plan = changed(clean(style, "mixed"), {f"transitions/{PUNCH}/tc": tc})
    if refuses:
        assert refused(outside, plan) == ON_A_SCREEN_SHARE.format(1, f"[{tc!r}]")
    else:
        assert step(run(outside, plan), "transitions") == WRITTEN


def test_the_first_six_punch_rows_in_screen_shares_are_named(outside: Outside) -> None:
    video(outside, "glitch", "mixed")
    rows = [{"tc": 44 + n / 2, "role": ("punch-leak", "punch-glitch")[n % 2], "id": "hand:fade"} for n in range(8)]
    plan = clean("glitch", "mixed")
    plan["transitions"] = [*rows, *plan["transitions"]]
    assert refused(outside, plan) == ON_A_SCREEN_SHARE.format(8, "[44.0, 44.5, 45.0, 45.5, 46.0, 46.5]")


@pytest.mark.parametrize(("kinds", "why"), [
    (["FACE", "FACE", "", "SCREENSHARE"], "AS-RECORDED FACE window(s) 3 (44.00-48.50s) name no kind (`[FACE]` or `[SCREENSHARE]` in the "
                                          "scripted-beat cell) and the cover-blackout map carries none"),
    (["FACE", "FACE]` `[SCREENSHARE", "FACE", "FACE"],
     "AS-RECORDED FACE window 2 (20.00-26.00s) names BOTH [FACE] and [SCREENSHARE]: a face beat and a screen-share beat ran back to "
     "back in one window; split the row at the OBS scene switch (the frame the webcam layout appears / leaves)")])
def test_a_window_table_that_cant_be_read(outside: Outside, kinds: Sequence[str], why: str) -> None:
    """It is a reason of its own here, punch rows or not: the prompt only says (none)."""
    video(outside, "leak", "mixed")
    put(outside.project, "AS-RECORDED.md", as_recorded(kinds))
    assert refused(outside, changed(clean(), {f"transitions/{PUNCH}": GONE})) == (
        f"face mode is mixed but the window kinds cannot be read: {why}")


def test_a_mixed_video_goes_on_to_its_style(outside: Outside) -> None:
    video(outside, "glitch", "mixed")
    leak = {f"transitions/{PUNCH}/role": "punch-leak"}
    in_a_share = {**leak, f"transitions/{PUNCH}/tc": 45.0}
    assert refused(outside, changed(clean("glitch", "mixed"), in_a_share)) == ON_A_SCREEN_SHARE.format(1, "[45.0]")
    outside.asked.clear()
    assert refused(outside, changed(clean("glitch", "mixed"), leak)) == (
        "face style is glitch (Mike 2026-10-16) but the plan carries punch-leak rows")


def test_a_mixed_video_without_as_recorded_has_no_screen_share(outside: Outside) -> None:
    settle(outside.project, face_mode="mixed")
    assert step(run(outside, changed(clean(), {f"transitions/{PUNCH}/tc": 45.0})), "transitions") == WRITTEN


# ── the glitch style ────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("changes", "why"), [
    ({"transitions/3/role": "punch-leak"}, "face style is glitch (Mike 2026-10-16) but the plan carries punch-leak rows"),
    ({"transitions/3/id": "lib:lightleaks-1"}, "punch-glitch at 23.5s must be lib:glitchoffset-* or lib:blocks-*, got 'lib:lightleaks-1'"),
    ({"transitions/3/id": "hand:blocks-max-1", "transitions/3/tc": " 24"},
     "punch-glitch at  24s must be lib:glitchoffset-* or lib:blocks-*, got 'hand:blocks-max-1'"),
    ({f"transitions/{n}/id": "lib:blocks-max-1" for n in (1, 4, 6)}, NO_SWING),
    ({f"transitions/{n}/role": "scene-cut" for n in (1, 4, 6)}, NO_SWING),
    ({"transitions/9/role": "punch-leak", "transitions/3/id": "hand:fade"},   # the light leaks are looked for first
     "face style is glitch (Mike 2026-10-16) but the plan carries punch-leak rows"),
    ({"transitions/3/id": "hand:fade", **{f"transitions/{n}/role": "" for n in (1, 4, 6)}},
     "punch-glitch at 23.5s must be lib:glitchoffset-* or lib:blocks-*, got 'hand:fade'")])
def test_the_glitch_style(outside: Outside, changes: Changes, why: str) -> None:
    video(outside, "glitch", "gated")
    assert refused(outside, changed(clean("glitch"), changes)) == why


def test_glitch_cut_ins_of_another_split_family(outside: Outside) -> None:
    """The library has it, and it splits the picture too."""
    video(outside, "glitch", "gated")
    add_to_library(outside, "split-ease-diagonal-1")
    cut_ins = {f"transitions/{n}/id": "lib:split-ease-diagonal-1" for n in (1, 4, 6)}
    assert refused(outside, changed(clean("glitch"), cut_ins)) == NO_SWING


@pytest.mark.parametrize("changes", [
    {"transitions/3/id": "lib:blocks-max-1"}, {"transitions/3": GONE},
    {f"transitions/{n}/id": "lib:blocks-max-1" for n in (4, 6)}])   # one cut-in is enough
def test_glitch_plans_that_pass(outside: Outside, changes: Changes) -> None:
    """And nobody opens the windows."""
    settle(outside.project, face_style="glitch")
    assert step(run(outside, changed(clean("glitch"), changes)), "transitions") == WRITTEN


# ── the optics style ────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("changes", "why"), [
    ({"transitions/1/id": "lib:blocks-max-1"}, NO_OPTICS.format(2, "20.00")), ({"transitions/1/role": "scene-cut"}, NO_OPTICS.format(2, "20.00")),
    ({"transitions/1/tc": 19.49}, NO_OPTICS.format(2, "20.00")), ({"transitions/6/tc": 55.76}, NO_OPTICS.format(4, "55.25")),
    ({"transitions/4/tc": float("nan")}, NO_OPTICS.format(3, "44.00")),
    ({"transitions/4/id": OUT}, f"face style is optics but {OUT} is used on two cut-ins in a row"),
    ({"transitions/4/id": OUT, "transitions/6/id": "hand:fade"}, NO_OPTICS.format(4, "55.25")),   # every cut-in before the repeats
    ({"transitions/+": {"tc": 44.2, "role": "face-cut", "id": OUT}, "transitions/6/id": IN},      # the first hit counts
     f"face style is optics but {IN} is used on two cut-ins in a row")])
def test_the_optics_style(outside: Outside, changes: Changes, why: str) -> None:
    video(outside, "optics", "gated")
    assert refused(outside, changed(clean("optics"), changes)) == why


@pytest.mark.parametrize("changes", [
    {"transitions/1/tc": 19.5}, {"transitions/1/tc": "20.5"}, {"transitions/3": GONE},
    {"transitions/+": {"tc": 44.2, "role": "face-cut", "id": OUT}},
    {"transitions/3": {"tc": 43.9, "role": "face-cut", "id": "lib:blocks-max-1"}}])   # above the Optics row of the same cut-in
def test_optics_plans_that_pass(outside: Outside, changes: Changes) -> None:
    video(outside, "optics", "gated")
    assert step(run(outside, changed(clean("optics"), changes)), "transitions") == WRITTEN


@pytest.mark.parametrize(("tid", "passes"), [
    ("zoom-optics-in-impact", True), ("zoom-optics-in-out-1", True), ("zoom-optics-in-out-2", True), ("zoom-optics-in-out-3", True),
    ("zoom-optics-short-in", False), ("zoom-optics-spin-in-cw", False)])
def test_the_optics_ids_of_a_cut_in(outside: Outside, tid: str, passes: bool) -> None:
    """Six of the library's Optics: these four, and the two of the clean plan."""
    video(outside, "optics", "gated")
    add_to_library(outside, tid)
    plan = changed(clean("optics"), {"transitions/4/id": f"lib:{tid}"})
    if passes:
        assert step(run(outside, plan), "transitions") == WRITTEN
    else:
        assert refused(outside, plan) == NO_OPTICS.format(3, "44.00")


@pytest.mark.parametrize(("window", "why"), [
    ({"n": 1, "window_s": [0.05, 4]}, None), ({"n": 1, "window_s": ["0.06", 4]}, NO_OPTICS.format(1, "0.06")),
    ({"window_s": [30]}, NO_OPTICS.format(None, "30.00")), ({"n": 3, "window_s": [30, 31], "kind": "screenshare"}, None),
    ({"n": 3, "window_s": [30, 31], "kind": "SCREENSHARE"}, NO_OPTICS.format(3, "30.00"))])
def test_the_windows_with_a_cut_in(outside: Outside, window: object, why: str | None) -> None:
    """Every one but the one at the very start, and those of a screen share."""
    settle(outside.project, face_style="optics")
    put(outside.project, JUMPCUTS, json.dumps({"face_windows": [window]}))
    if why:
        assert refused(outside, clean("optics")) == why
    else:
        assert step(run(outside, clean("optics")), "transitions") == WRITTEN


@pytest.mark.parametrize("jumpcuts", ["{}", '{"face_windows": null}', '{"face_windows": []}', '{"face_windows": {}}'])
def test_a_video_without_windows_asks_no_optics(outside: Outside, jumpcuts: str) -> None:
    settle(outside.project, face_style="optics")
    put(outside.project, JUMPCUTS, jumpcuts)
    assert step(run(outside, clean()), "transitions") == WRITTEN


@pytest.mark.parametrize(("jumpcuts", "why"), [
    ("not JSON", "Expecting value: line 1 column 1 (char 0)"), ("", "Expecting value: line 1 column 1 (char 0)")])
def test_jump_cuts_that_cant_be_read(outside: Outside, jumpcuts: str, why: str) -> None:
    settle(outside.project, face_style="optics")
    put(outside.project, JUMPCUTS, jumpcuts)
    assert refused(outside, clean("optics")) == f"face style is optics but spine/jumpcuts-final.json cannot be read ({why})"


def test_a_video_without_its_jump_cuts(outside: Outside) -> None:
    settle(outside.project, face_style="optics")
    path = str(outside.project / JUMPCUTS)
    assert refused(outside, clean("optics")) == (
        f"face style is optics but spine/jumpcuts-final.json cannot be read ([Errno 2] No such file or directory: {path!r})")


BROKEN = [([], AttributeError, "'list' object has no attribute 'get'"), ({"face_windows": [{}]}, KeyError, "'window_s'"),
          ({"face_windows": [{"window_s": []}]}, IndexError, "list index out of range"),
          ({"face_windows": [{"window_s": ["soon"]}]}, ValueError, "could not convert string to float: 'soon'"),
          ({"face_windows": 7}, TypeError, "'int' object is not iterable")]


@pytest.mark.parametrize(("jumpcuts", "error", "said"), BROKEN)
def test_jump_cuts_that_crash_the_node(outside: Outside, jumpcuts: object, error: type[Exception], said: str) -> None:
    """As it is today: JSON of another shape is no reason, but for its reading."""
    settle(outside.project, face_style="optics")
    put(outside.project, JUMPCUTS, json.dumps(jumpcuts))
    with pytest.raises(error, match=f"^{re.escape(said)}$"):
        run(outside, clean("optics"))
    assert outside.asked == [MEASURED, LIBRARY_READ]


def test_the_windows_are_judged_one_by_one(outside: Outside) -> None:
    """The first without its row is named before anybody looks at a broken one after it."""
    settle(outside.project, face_style="optics")
    put(outside.project, JUMPCUTS, json.dumps({"face_windows": [{"n": 9, "window_s": [30, 31]}, {"window_s": None}]}))
    assert refused(outside, clean("optics")) == NO_OPTICS.format(9, "30.00")
