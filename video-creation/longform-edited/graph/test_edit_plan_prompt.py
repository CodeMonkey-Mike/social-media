"""Pins, letter for letter, the prompt the longform graph's edit_plan node gives the edit-plan-author, while longform_graph.py
is split into one module per stage (Mike's order D3-1, roadmap D3): its part for each face style and each face mode, and the
cover plan's rows in it. What the node does around its agent is pinned in test_edit_plan_node.py.

The texts below are what longform_graph.py made before the split. A path inside the project is written «DATA.md», and a {name}
is filled by its test. A prompt that changes on purpose changes here in the same commit.

Nothing real runs, and the made-up project is in pytest's temp folder: blueprint_samples.py has the stand-ins.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_edit_plan_prompt.py
"""
from __future__ import annotations

import re
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402
from blueprint_samples import BLUEPRINT, NAME, SPINE, Outside, no_heartbeat, put, put_plan, stand_in  # noqa: E402
from cover_plan_samples import bare  # noqa: E402
from test_music_plan_node import AgentCall, run_state  # noqa: E402

PROMPT = """\
Author the pre-build blueprint pair for the longform-edited project `blueprint-video` (folder `«.»`): `«EDIT-PLAN.md»` and `«CUE-SHEET.md»`.
Seed event log (every SAY line, cover beat, bed, duck, hard hit, FACE window and chapter card, already on FINAL-spine seconds): `«_previews/EDIT-PLAN.seed.md»`. FINAL spine: `{spine}` ({length}s, 30 fps).
Plans: `«AS-RECORDED.md»` (chapter map + FACE windows + flags), `«COVER-PLAN.json»`, `«MUSIC-PLAN.json»` (beds, automation, hard hits, the ONE vibe-cut duck), `«PROJECT-LOG.md»` (Mike's rulings for THIS video: read its `Open flags` section, every flag is load-bearing, e.g. face background-swap clips in assets/face-swap/, image slots that play a motion clip from assets/img-motion/, on-screen figure rules).
FACE joins: `«spine/jumpcuts-final.json»` (every desilencer/defumbler jump cut inside each FACE window, frame-exact). {style}{mode}Built assets + their word-cued states: `«assets»` (read assets/diagrams/_state-cues.md and assets/charts/*.spec.md; card states are the -sN files).
SFX kit: video-creation/assets/sfx/ (Impacts/library.json + WHEN-TO-USE-IMPACTS.md, risers/). Pick every impact by MEASURED tail and name the file in the log.
Follow your agent definition: refine the seed (never re-derive timecodes), remove the SEED marker and every placeholder, zero orphans, no em dashes, write ONLY the two files, then run `python {lint} "«.»" --duration {exact}` until it prints EDIT-PLAN-LINT PASS and report its last line plus every open decision that would move a cue."""

# ── its part for the face style ─────────────────────────────────────────────────────────────────────────────────────
LEAK = """\
The seed already carries `[PUNCH-IN]` + `[LIGHTLEAK]` on each punch point: keep them ON those joins (never a fixed +2 s punch, never a mid-hold leak pulse); a window with no interior join gets neither (overlays.md section 1, Mike 2026-10-07).
"""
GLITCH = """\
The seed already carries `[PUNCH-IN]` + `[GLITCH]` on each punch point (FACE STYLE glitch, Mike 2026-10-16: a random glitch offset / glitch blocks hit across the join, a random split swinging offset on every cover->face cut-in, NO light leaks): keep them ON those joins (never a fixed +2 s punch); a window with no interior join gets neither.
"""
STYLES = {None: LEAK, "leak": LEAK, "optics": LEAK, "glitch": GLITCH, "sparkle": LEAK}   # the last is no face style

# ── its part for the face mode ──────────────────────────────────────────────────────────────────────────────────────
MIXED = """\
FACE MODE = MIXED (house rule #1c): the visible windows are of two kinds (COVER-PLAN visible_windows: {windows}). Each SCREENSHARE window is Mike's OBS screen share played verbatim, its deck area painted by the comp with COVER-PLAN face_body[]: {bodies}. Write that body (id, asset, state) into each SCREENSHARE FACE row's text; NO [PUNCH-IN], [LIGHTLEAK], [GLITCH] or caption row inside a SCREENSHARE window (the seed carries none there). The `kind: face` windows are the gated face: keep their punch-in, leak / glitch and caption rows exactly as for any gated video. Keep the `[SCREEN SHARE ...]` / `[kind: face ...]` tag on every FACE row, and name the kind on each FACE span row of the CUE-SHEET.
"""
SCREENSHARE = """\
FACE MODE = SCREEN SHARE (house rule #1b): every FACE window is Mike's OBS screen share played verbatim, its deck area painted by the comp with COVER-PLAN face_body[]: {bodies}. Write that body (id, asset, state) into each FACE row's text so the event log reads it; NO [PUNCH-IN], [LIGHTLEAK] or [GLITCH] rows in this video (the seed carries none; a screen share is never zoomed), no caption rows, and no SFX hung on a screen-share beat's body change beyond what the CUE-SHEET's container rules allow.
"""
MODES = {None: "", "gated": "", "voice-only": "", "mixed": MIXED, "screenshare": SCREENSHARE}   # the third is no face mode

FULL = {   # a plan that has both, for a video with a face and two screen shares
    "cover_beats": [], "visible_windows": [
        {"n": 1, "tIn": 0, "tOut": 9.504, "kind": "face"}, {"n": 2, "tIn": 58.0, "tOut": 62.0, "kind": "screenshare"},
        {"n": 3, "tIn": 100.125, "tOut": 120, "kind": "screenshare"}],
    "face_body": [
        {"id": "FB1", "face": 2, "tIn": 58.0, "tOut": 62.0, "cover_type": "container", "asset": "C1", "state": "s2"},
        {"id": "FB2", "face": 3, "tIn": 100.125, "tOut": 120, "cover_type": "whiteboard", "asset": "WB1", "from": 8.0}]}
WINDOWS = "F1 0.00-9.50 face, F2 58.00-62.00 screenshare, F3 100.12-120.00 screenshare"
BODIES = "FB1 F2 58.00-62.00 s container C1; FB2 F3 100.12-120.00 s whiteboard WB1"

BEFORE_THE_AUTHOR = [f"length of {SPINE}", "list_face_joins.py", "gen_editplan.py"]


@pytest.fixture
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Outside]:
    yield stand_in(monkeypatch, tmp_path)
    assert no_heartbeat(), "the node wrote the real dashboard heartbeat"


def expected(project: Path, style: str = LEAK, mode: str = "", spine: str = f"«{SPINE}»", length: str = "70.04",
             exact: str = "70.042") -> AgentCall:
    """The one call of the agent, each «path» of PROMPT made a path of the project."""
    text = PROMPT.format(style=style, mode=mode, spine=spine, length=length, exact=exact, lint=BLUEPRINT / "lint_edit_plan.py")
    prompt = re.sub("«(.+?)»", lambda path: str(project / path[1]), text)
    return AgentCall("edit_plan", "edit-plan-author", prompt, "agent-edit-plan-blueprint-video.log")


def settle(project: Path, **settings: str | None) -> None:
    """The settings `run.py --face-style / --face-mode` leaves; None for one that was never given."""
    for key, value in settings.items():
        if value is not None:
            C.set_setting(project, key, value)


# ── the whole prompt ────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("style", STYLES)
def test_the_authors_prompt(outside: Outside, style: str | None, mode: str | None) -> None:
    """With a cover plan that has windows and bodies: only the two modes with a screen share name them."""
    settle(outside.project, face_style=style, face_mode=mode)
    put_plan(outside.project, FULL)
    G.edit_plan(run_state(outside.project))
    clause = MODES[mode].format(windows=WINDOWS, bodies=BODIES)
    assert outside.calls == [expected(outside.project, STYLES[style], clause)]


@pytest.mark.parametrize("plan", [None, "not JSON", "", "{}", "bare", '{"visible_windows": null, "face_body": null}',
                                  '{"visible_windows": [], "face_body": []}', '{"visible_windows": 0, "face_body": ""}'])
@pytest.mark.parametrize("mode", ["gated", "mixed", "screenshare"])
def test_a_cover_plan_without_windows_and_bodies(outside: Outside, mode: str, plan: str | None) -> None:
    """No plan, one that can't be read and one with nothing in it are all the same: the part is there, and lists nothing."""
    settle(outside.project, face_mode=mode)
    if plan == "bare":
        put_plan(outside.project, bare())
    elif plan is not None:
        put(outside.project, "COVER-PLAN.json", plan)
    G.edit_plan(run_state(outside.project))
    assert outside.calls == [expected(outside.project, mode=MODES[mode].format(windows="", bodies=""))]


def test_a_cover_plan_that_is_no_utf8(outside: Outside) -> None:
    settle(outside.project, face_mode="mixed")
    (outside.project / "COVER-PLAN.json").write_bytes(b'{"face_body": "\xff"}')
    G.edit_plan(run_state(outside.project))
    assert outside.calls == [expected(outside.project, mode=MIXED.format(windows="", bodies=""))]


@pytest.mark.parametrize("mode", ["gated", "mixed"])
def test_a_video_without_its_final_spine(outside: Outside, mode: str) -> None:
    """As it is today: the author is sent all the same, for the spine `None` of no length."""
    (outside.project / SPINE).unlink()
    settle(outside.project, face_mode=mode, face_style="glitch")
    put_plan(outside.project, FULL)
    G.edit_plan(run_state(outside.project))
    clause = MODES[mode].format(windows=WINDOWS, bodies=BODIES)
    assert outside.calls == [expected(outside.project, GLITCH, clause, spine="None", length="0.00", exact="0.000")]


@pytest.mark.parametrize("answer", ["", "N/A\n"])
def test_a_spine_ffprobe_cant_measure(outside: Outside, answer: str) -> None:
    outside.length = answer
    G.edit_plan(run_state(outside.project))
    assert outside.calls == [expected(outside.project, length="0.00", exact="0.000")]


def test_the_spine_of_the_scope(outside: Outside) -> None:
    for name in ("CH1.c.desilenced.mp4", "CH1.e.enhanced.mp4", "CH1.f.paused.mp4"):   # the last is a film of the build
        put(outside.project, f"spine/{name}")
    outside.length = "61.2346\n"
    G.edit_plan(run_state(outside.project, scope="CH1"))
    assert outside.calls == [expected(outside.project, spine="«spine/CH1.e.enhanced.mp4»", length="61.23", exact="61.235")]


# ── the rows of the cover plan ──────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("row", "window", "body"), [
    ({}, "FNone 0.00-0.00 None", "None FNone 0.00-0.00 s None None"),
    ({"tIn": None, "tOut": None}, "FNone 0.00-0.00 None", "None FNone 0.00-0.00 s None None"),
    ({"tIn": "7", "tOut": "12.345"}, "FNone 7.00-12.35 None", "None FNone 7.00-12.35 s None None"),
    ({"tIn": False, "tOut": True, "n": "2a", "face": 0}, "F2a 0.00-1.00 None", "None F0 0.00-1.00 s None None"),
    ({"tIn": -1, "tOut": 1e3, "kind": "", "id": "", "cover_type": [], "asset": {}}, "FNone -1.00-1000.00 ",
     " FNone -1.00-1000.00 s [] {}")])
def test_a_row_with_something_missing(outside: Outside, row: dict[str, object], window: str, body: str) -> None:
    """A missing time is 0, and anything else that is missing is `None`."""
    settle(outside.project, face_mode="mixed")
    put_plan(outside.project, {"visible_windows": [row, row], "face_body": [row]})
    G.edit_plan(run_state(outside.project))
    assert outside.calls == [expected(outside.project, mode=MIXED.format(windows=f"{window}, {window}", bodies=body))]


CRASHES = [
    ([7], AttributeError, "'int' object has no attribute 'get'"), ({"FB1": {}}, AttributeError, "'str' object has no attribute 'get'"),
    (7, TypeError, "'int' object is not iterable"), ([{"tIn": "soon"}], ValueError, "could not convert string to float: 'soon'"),
    ([{"tOut": [1]}], TypeError, "float() argument must be a string or a real number, not 'list'")]


@pytest.mark.parametrize(("rows", "error", "said"), CRASHES)
@pytest.mark.parametrize(("mode", "key"), [("mixed", "visible_windows"), ("mixed", "face_body"), ("screenshare", "face_body")])
def test_rows_that_crash_the_node(outside: Outside, mode: str, key: str, rows: object, error: type[Exception], said: str) -> None:
    """As it is today: after the two scripts, and before the author."""
    settle(outside.project, face_mode=mode)
    put_plan(outside.project, {key: rows})
    with pytest.raises(error, match=f"^{re.escape(said)}$"):
        G.edit_plan(run_state(outside.project))
    assert outside.asked == BEFORE_THE_AUTHOR


def test_the_windows_are_read_before_the_bodies(outside: Outside) -> None:
    settle(outside.project, face_mode="mixed")
    put_plan(outside.project, {"face_body": [7], "visible_windows": [{"tIn": "soon"}]})
    with pytest.raises(ValueError, match="'soon'"):
        G.edit_plan(run_state(outside.project))


@pytest.mark.parametrize(("plan", "kind"), [([], "list"), (None, "NoneType"), ("rows", "str"), (7, "int")])
def test_a_cover_plan_that_is_no_json_object(outside: Outside, plan: object, kind: str) -> None:
    """As it is today: it crashes a mixed video, and one that is all screen share has no bodies."""
    put_plan(outside.project, plan)
    settle(outside.project, face_mode="mixed")
    with pytest.raises(AttributeError, match=f"^'{kind}' object has no attribute 'get'$"):
        G.edit_plan(run_state(outside.project))
    settle(outside.project, face_mode="screenshare")
    G.edit_plan(run_state(outside.project))
    assert outside.calls == [expected(outside.project, mode=SCREENSHARE.format(bodies=""))]


def test_a_redo_gets_the_same_prompt(outside: Outside) -> None:
    for document in ("EDIT-PLAN.md", "CUE-SHEET.md"):
        put(outside.project, document, "an old one")
    G.edit_plan(run_state(outside.project, "edit_plan"))
    assert outside.calls == [expected(outside.project)]
    assert outside.project.name == NAME
