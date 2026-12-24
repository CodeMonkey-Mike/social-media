"""Pins, letter for letter, the prompt the longform graph's transitions node gives the transition-strategist, while
longform_graph.py is split into one module per stage (Mike's order D3-1, roadmap D3): its paragraph for each face style and each
face mode, and the screen shares of a mixed video in it. What the node does around its agent is pinned in
test_transitions_node.py, and what it says of a plan in test_transition_plan_check.py and test_face_style_check.py.

The texts below are what longform_graph.py made before the split. A path inside the project is written «DATA.md», and a {name}
is filled by its test. A prompt that changes on purpose changes here in the same commit.

Nothing real runs, and the made-up project is in pytest's temp folder: transition_samples.py has the stand-ins. The strategist
writes no plan here, so the node halts right after it.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_transition_prompt.py
"""
from __future__ import annotations

import re
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import longform_graph as G  # noqa: E402
from blueprint_samples import NAME, SPINE, Outside, no_heartbeat, put  # noqa: E402
from test_music_plan_node import AgentCall, run_state  # noqa: E402
from transition_samples import (  # noqa: E402
    LIBRARY, MEASURED, PLAN, STRATEGIST, as_recorded, put_windows, settle, stand_in)

PROMPT = """\
Author the TRANSITION plan for the longform-edited project `{name}` (folder `«.»`).
FINAL spine: `{spine}` ({length}s, 30 fps; every tc is a final-spine second, pre-card-pause).
Placement (every scene change to assign): `«CUE-SHEET.md»` (layer-grouped; its TRANSITIONS section lists the candidates) and `«EDIT-PLAN.md»` (time-ordered event log; rows marked `→TRANSITIONS.md` are yours to resolve). FACE windows + chapter cards: `«AS-RECORDED.md»`. Cover beats + marquee notes: `«COVER-PLAN.json»`. Music hits: `«MUSIC-PLAN.json»`. Rulings: `«PROJECT-LOG.md»`.
Library meta: `{library}` (ids must resolve exactly).
Hard rules the graph verifies from disk: ONE rmn: card pick (fires at every chapter `card ON`); ONE face pick (hand:film-burn or a lib:blocks-max-* id) with a `face-cut` row at EVERY FACE cut-in and cut-out edge; a `card` row at every title card; every row source-tagged (rmn:/lib:/hand:) with a numeric tc on the spine; melt/spin rows set sfx_duck true and justify TRANSFORM vs NEW FACET; melt_spin_budget equals the rows; no em dashes anywhere.
VARIETY RULE (the graph verifies it from disk with usage_ledger.py check): FIRST run `python video-creation/skills/usage-ledger/usage_ledger.py report --what transitions --exclude-project "{name}"` and pick against it. Anything it marks BLOCKED (the previous video used it) is off the table unless `«PROJECT-LOG.md»` records Mike waiving it (then add a top-level `usage_waivers` object naming it). Avoid what the last three videos used. Among the options that FIT the beat, prefer `fresh` (never used), then the least recently used. Fit comes first: never pick a wrong-mood option only because it is unused.
The gated slots are the card move, the melt look, the spin look and the FACE LIGHT-LEAK SET (ledger slot face_leak); the face pick and the AI-still glitch are reported for your judgment; fade / cross-fade / cross-warp stay the constant house style.
FACE PUNCH POINTS: `«spine/jumpcuts-final.json»` lists every desilencer/defumbler join inside each FACE window (`punch_candidates_s`). {clause}Return the JSON per your definition AND also save it to EXACTLY `«TRANSITION-PLAN.json»` with Bash (a quoted heredoc)."""

# ── its paragraph for the face style ────────────────────────────────────────────────────────────────────────────────
LEAK = """\
At EVERY punch point write one bucket `face` row with role `punch-leak`, source `lib`, id one of the video's 3-4 chosen LIGHT LEAKS ids (`lib:lightleaks-*`, cycle them, the previous video's ids are BLOCKED), `why` naming the join: the comp steps the ~15-20% punch-in and peaks the leak on that frame (overlays.md section 1, Mike 2026-10-07). No other punch-in rows, no synthetic light leak.
"""
GLITCH = """\
FACE STYLE = glitch (Mike 2026-10-16, this video's setting; it overrides the light-leak default and the face-pick rule for CUT-INS): (1) every cover->face CUT-IN `face-cut` row takes a RANDOM `lib:split-swinging-offset-*` id (long or short; vary them, never the same id twice in a row); the face->cover CUT-OUT rows keep the face_glitch_pick. (2) At EVERY punch point write one bucket `face` row with role `punch-glitch`, source `lib`, id a RANDOM `lib:glitchoffset-*` or `lib:blocks-*` id (mix both families; vary, never the same id twice in a row), `duration_s` = that id's library durationSeconds, `why` naming the join: the comp steps the ~15-20% punch-in and plays the glitch ACROSS the join (the continuous spine is both A and B). No light leaks on face punch-ins in this video: no `punch-leak` rows, no synthetic light leak.
"""
OPTICS = """\
FACE STYLE = optics (Mike 2026-11-03, this video's setting; it overrides the face-pick rule for CUT-INS): every cover->face CUT-IN `face-cut` row takes a RANDOM id from `lib:zoom-optics-in`, `lib:zoom-optics-in-impact`, `lib:zoom-optics-in-out-1`, `lib:zoom-optics-in-out-2`, `lib:zoom-optics-in-out-3`, `lib:zoom-optics-out` (use all 6 before repeating one, never the same id twice in a row), its `duration_s` = that id's library durationSeconds, its `tc` = the face window's first frame. A face that opens the video has no cut-in. The face->cover CUT-OUT rows keep the face_glitch_pick. Punch-ins stay light leaks as below.
""" + LEAK
STYLES = {None: LEAK, "leak": LEAK, "glitch": GLITCH, "optics": OPTICS, "sparkle": LEAK}   # the last is no face style

# ── and what it says before that for the face mode ──────────────────────────────────────────────────────────────────
MIXED = """\
FACE MODE = MIXED (house rule #1c, this video): the SCREENSHARE windows {windows} are Mike's OBS screen share played verbatim (the jumpcuts file lists NO punch candidate in them, `kind: screenshare`): NO punch row of any kind inside one; their cover->screenshare CUT-IN and CUT-OUT rows take the plain face pick (face_glitch_pick), never the face-style cut-in below; their deck-area body changes are container entrances the comp handles, not transition rows. Every other FACE window (`kind: face`) is the gated face and follows the rules below exactly.
"""
SCREENSHARE = """\
FACE MODE = SCREEN SHARE (house rule #1b, this video): a FACE window is Mike's OBS screen share played verbatim, so there are NO punch rows of any kind (no `punch-leak`, no `punch-glitch`, nothing on a join inside a FACE window). The cover->face CUT-IN and face->cover CUT-OUT rows are written as usual (the face pick); the deck-area body changes inside a window are container entrances handled by the comp, not transition rows.
"""
MODES = {None: "", "gated": "", "voice-only": "", "mixed": MIXED}   # the third is no face mode
WINDOWS = "F3 44.00-48.50, F4 55.25-58.00"


@pytest.fixture
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Outside]:
    yield stand_in(monkeypatch, tmp_path)
    assert no_heartbeat(), "the node wrote the real dashboard heartbeat"


def expected(project: Path, clause: str = LEAK, spine: str = f"«{SPINE}»", length: str = "70.04") -> AgentCall:
    """The one call of the agent, each «path» of PROMPT made a path of the project."""
    text = PROMPT.format(name=project.name, spine=spine, length=length, library=LIBRARY, clause=clause)
    prompt = re.sub("«(.+?)»", lambda path: str(project / path[1]), text)
    return AgentCall("transitions", STRATEGIST, prompt, f"agent-transitions-{project.name}.log")


# ── the whole prompt ────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("style", STYLES)
def test_the_strategists_prompt(outside: Outside, style: str | None, mode: str | None) -> None:
    """Only a mixed video's names its screen shares."""
    settle(outside.project, face_style=style, face_mode=mode)
    put_windows(outside.project, "mixed")
    G.transitions(run_state(outside.project))
    assert outside.calls == [expected(outside.project, MODES[mode].format(windows=WINDOWS) + STYLES[style])]
    assert outside.asked == [MEASURED, STRATEGIST]   # the library is named, and not read


@pytest.mark.parametrize("style", STYLES)
def test_a_video_that_is_all_screen_share_has_no_face_style(outside: Outside, style: str | None) -> None:
    settle(outside.project, face_style=style, face_mode="screenshare")
    put_windows(outside.project, "screenshare")
    G.transitions(run_state(outside.project))
    assert outside.calls == [expected(outside.project, SCREENSHARE)]


# ── the screen shares of a mixed video ──────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("table", [
    None, "", as_recorded([]), as_recorded(["FACE"] * 4),
    as_recorded(["FACE", "SCREENSHARE", "", ""]), as_recorded(["FACE", "SCREENSHARE", "FACE]` `[SCREENSHARE", "FACE"])])
@pytest.mark.parametrize("style", ["leak", "glitch", "optics"])
def test_a_mixed_video_without_screen_shares_the_node_can_name(outside: Outside, style: str, table: str | None) -> None:
    """No document, no table, no screen share in it, and one that can't be read are all the same: the last two have a window
    with no kind, and one with both."""
    settle(outside.project, face_style=style, face_mode="mixed")
    if table is not None:
        put(outside.project, "AS-RECORDED.md", table)
    G.transitions(run_state(outside.project))
    assert outside.calls == [expected(outside.project, MIXED.format(windows="(none)") + STYLES[style])]


def test_the_windows_seconds_have_two_decimals(outside: Outside) -> None:
    settle(outside.project, face_mode="mixed")
    put(outside.project, "AS-RECORDED.md", "## FACE windows\n| 7 | 1-9.504 | `[SCREENSHARE]` |\n| 12 | 100.126 - 120 | \U0001F5A5 |\n")
    G.transitions(run_state(outside.project))
    assert outside.calls == [expected(outside.project, MIXED.format(windows="F7 1.00-9.50, F12 100.13-120.00") + LEAK)]


@pytest.mark.parametrize("mode", ["gated", "mixed", "screenshare"])
def test_a_window_table_that_is_no_utf8(outside: Outside, mode: str) -> None:
    """As it is today: it crashes a mixed video before the strategist is sent, and nobody opens it in the other two."""
    settle(outside.project, face_mode=mode)
    (outside.project / "AS-RECORDED.md").write_bytes(b"## FACE windows\n\xff\n")
    if mode == "mixed":
        with pytest.raises(UnicodeDecodeError):
            G.transitions(run_state(outside.project))
        assert outside.asked == [MEASURED]
    else:
        G.transitions(run_state(outside.project))
        assert outside.calls == [expected(outside.project, SCREENSHARE if mode == "screenshare" else LEAK)]


# ── the spine ───────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("mode", ["gated", "mixed"])
def test_a_video_without_its_final_spine(outside: Outside, mode: str) -> None:
    """As it is today: the strategist is sent all the same, for the spine `None` of no length."""
    (outside.project / SPINE).unlink()
    settle(outside.project, face_mode=mode, face_style="glitch")
    put_windows(outside.project, "mixed")
    G.transitions(run_state(outside.project))
    clause = MODES[mode].format(windows=WINDOWS) + GLITCH
    assert outside.calls == [expected(outside.project, clause, spine="None", length="0.00")]
    assert outside.asked == [STRATEGIST]


@pytest.mark.parametrize("answer", ["", "N/A\n"])
def test_a_spine_ffprobe_cant_measure(outside: Outside, answer: str) -> None:
    outside.length = answer
    G.transitions(run_state(outside.project))
    assert outside.calls == [expected(outside.project, length="0.00")]


def test_the_spine_of_the_scope(outside: Outside) -> None:
    for name in ("CH1.c.desilenced.mp4", "CH1.e.enhanced.mp4", "CH1.f.paused.mp4"):   # the last is a film of the build
        put(outside.project, f"spine/{name}")
    outside.length = "61.2346\n"
    G.transitions(run_state(outside.project, scope="CH1"))
    assert outside.calls == [expected(outside.project, spine="«spine/CH1.e.enhanced.mp4»", length="61.23")]


def test_a_redo_gets_the_same_prompt(outside: Outside) -> None:
    put(outside.project, PLAN, "an old one")
    G.transitions(run_state(outside.project, "transitions"))
    assert outside.calls == [expected(outside.project)]
    assert outside.project.name == NAME
