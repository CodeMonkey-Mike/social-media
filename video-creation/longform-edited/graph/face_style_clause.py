"""face_style_clause.py: says, for the transition-strategist's prompt, which transitions the FACE windows of a video get.

That is a setting of the video twice over: its face style (the leaks, the glitches or the optics of a gated face) and its face
mode (which windows are a gated face at all). A new face style is a new row of STYLES and a new face mode a new row of MODES,
never a branch. Whether the plan keeps to it is judged in face_style_check.py.
"""
from collections.abc import Callable, Sequence
from pathlib import Path

import common as C   # it puts scripts/ on the path, where the next line's module is
from script_types import WindowRow


# ── the rules of each face style ────────────────────────────────────────────────────────────────────────────────────
def _leaks() -> str:
    return ("At EVERY punch point write one bucket `face` row with role `punch-leak`, source `lib`, id one of the "
            "video's 3-4 chosen LIGHT LEAKS ids (`lib:lightleaks-*`, cycle them, the previous video's ids are BLOCKED), `why` naming the "
            "join: the comp steps the ~15-20% punch-in and peaks the leak on that frame (overlays.md section 1, Mike 2026-10-07). "
            "No other punch-in rows, no synthetic light leak.\n")


def _glitch() -> str:
    return ("FACE STYLE = glitch (Mike 2026-10-16, this video's setting; it overrides the light-leak default and the face-pick "
            "rule for CUT-INS): (1) every cover->face CUT-IN `face-cut` row takes a RANDOM `lib:split-swinging-offset-*` id (long or short; "
            "vary them, never the same id twice in a row); the face->cover CUT-OUT rows keep the face_glitch_pick. (2) At EVERY punch point "
            "write one bucket `face` row with role `punch-glitch`, source `lib`, id a RANDOM `lib:glitchoffset-*` or `lib:blocks-*` id (mix "
            "both families; vary, never the same id twice in a row), `duration_s` = that id's library durationSeconds, `why` naming the "
            "join: the comp steps the ~15-20% punch-in and plays the glitch ACROSS the join (the continuous spine is both A and B). No "
            "light leaks on face punch-ins in this video: no `punch-leak` rows, no synthetic light leak.\n")


def _optics() -> str:
    return ("FACE STYLE = optics (Mike 2026-11-03, this video's setting; it overrides the face-pick rule for CUT-INS): every "
            "cover->face CUT-IN `face-cut` row takes a RANDOM id from " + ", ".join(f"`lib:{i}`" for i in C.OPTICS_FACE_IDS)
            + " (use all 6 before repeating one, never the same id twice in a row), its `duration_s` = that id's library "
            "durationSeconds, its `tc` = the face window's first frame. A face that opens the video has no cut-in. The face->cover "
            "CUT-OUT rows keep the face_glitch_pick. Punch-ins stay light leaks as below.\n" + _leaks())


STYLES: dict[str, Callable[[], str]] = {"glitch": _glitch, "optics": _optics}   # a style without a row has the light leaks


def _style_rules(face_style: str) -> str:
    return STYLES.get(face_style, _leaks)()


# ── the windows ─────────────────────────────────────────────────────────────────────────────────────────────────────
def _joins(proj: Path) -> str:
    return (f"FACE PUNCH POINTS: `{proj / 'spine' / 'jumpcuts-final.json'}` lists every desilencer/defumbler join inside each FACE window "
            "(`punch_candidates_s`). ")


def _read_screen_shares(proj: Path) -> list[WindowRow]:
    """The windows of a mixed video that are a screen share. None of them when the kinds can't be read: face_style_check.py
    refuses the plan for that."""
    try:
        return [w for w in C.visible_windows(proj) if w["kind"] == "screenshare"]
    except C.WindowKindError:
        return []


def _screen_share_rules(windows: Sequence[WindowRow]) -> str:
    return ("FACE MODE = MIXED (house rule #1c, this video): the SCREENSHARE windows "
            + (", ".join(f"F{w['n']} {w['a']:.2f}-{w['z']:.2f}" for w in windows) or "(none)")
            + " are Mike's OBS screen share played verbatim (the jumpcuts file lists NO punch candidate in them, `kind: "
            "screenshare`): NO punch row of any kind inside one; their cover->screenshare CUT-IN and CUT-OUT rows take the plain "
            "face pick (face_glitch_pick), never the face-style cut-in below; their deck-area body changes are container entrances "
            "the comp handles, not transition rows. Every other FACE window (`kind: face`) is the gated face and follows the rules "
            "below exactly.\n")


# ── the clause of each face mode ────────────────────────────────────────────────────────────────────────────────────
def _gated(proj: Path) -> str:
    return _joins(proj) + _style_rules(C.face_style(proj))


def _mixed(proj: Path) -> str:
    return _joins(proj) + _screen_share_rules(_read_screen_shares(proj)) + _style_rules(C.face_style(proj))


def _screenshare(proj: Path) -> str:
    """No window is a gated face, so the face style has nothing to say."""
    return (_joins(proj) + "FACE MODE = SCREEN SHARE (house rule #1b, this video): a FACE window is Mike's OBS screen share played verbatim, "
            "so there are NO punch rows of any kind (no `punch-leak`, no `punch-glitch`, nothing on a join inside a FACE window). The "
            "cover->face CUT-IN and face->cover CUT-OUT rows are written as usual (the face pick); the deck-area body changes inside a "
            "window are container entrances handled by the comp, not transition rows.\n")


MODES: dict[str, Callable[[Path], str]] = {"mixed": _mixed, "screenshare": _screenshare}   # a mode without a row is a gated face


def face_style_clause(proj: Path) -> str:
    """The FACE PUNCH POINTS paragraph of the transition-strategist prompt, per the video's face style
    (common.FACE_STYLES; `run.py --face-style`, persisted in GRAPH-PROGRESS.json)."""
    return MODES.get(C.face_mode(proj), _gated)(proj)
