"""face_style_check.py: judges whether a transition plan keeps to the video's face style.

face_style_check() gives the first reason to refuse the plan's rows, or None. It runs on a plan transition_plan_check.py found
nothing wrong with, so every row is an object with a time that is a number. The face mode comes first: it says which windows are
a gated face at all, and only those have a style. A new face style is a new row of STYLES and a new face mode a new row of MODES,
never a branch. What the strategist is told of all this is in face_style_clause.py.
"""
import json
import re
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any, Optional

import common as C

Rows = Sequence[Mapping[str, Any]]   # the plan's `transitions`: its JSON's own values
Window = tuple[float, float]


# ── the punch rows, which no screen share has ───────────────────────────────────────────────────────────────────────
def _punches(rows: Rows) -> Rows:
    return [r for r in rows if str(r.get("role")) in ("punch-leak", "punch-glitch")]


def _punched(rows: Rows) -> Optional[str]:
    bad = _punches(rows)
    if bad:
        return (f"face mode is screenshare (house rule #1b) but the plan carries {len(bad)} punch row(s) at "
                f"{[r.get('tc') for r in bad][:6]} (a screen share is never zoomed)")
    return None


def _punched_in(rows: Rows, screen_shares: Sequence[Window]) -> Optional[str]:
    bad = [r for r in _punches(rows) if any(a - 0.05 <= float(r.get("tc", -99)) <= z + 0.05 for a, z in screen_shares)]
    if bad:
        return (f"face mode is mixed but {len(bad)} punch row(s) at {[r.get('tc') for r in bad][:6]} land in a SCREENSHARE window "
                f"{screen_shares} (a screen share is never zoomed; punch rows go on the gated FACE windows only)")
    return None


# ── the glitch style ────────────────────────────────────────────────────────────────────────────────────────────────
def _glitch(rows: Rows) -> Optional[str]:
    if any(str(r.get("role")) == "punch-leak" for r in rows):
        return "face style is glitch (Mike 2026-10-16) but the plan carries punch-leak rows"
    for r in rows:
        tid = str(r.get("id", ""))
        if str(r.get("role")) == "punch-glitch" and not re.match(r"^lib:(glitchoffset-|blocks-)", tid):
            return f"punch-glitch at {r.get('tc')}s must be lib:glitchoffset-* or lib:blocks-*, got {tid!r}"
    if not any(str(r.get("role")) == "face-cut" and str(r.get("id", "")).startswith("lib:split-swinging-offset-") for r in rows):
        return "face style is glitch but no face-cut row uses a lib:split-swinging-offset-* id (every cover->face cut-in must)"
    return None


# ── the optics style ────────────────────────────────────────────────────────────────────────────────────────────────
def _read_windows(proj: Path) -> Any:
    """The FACE windows list_face_joins.py found on the FINAL spine."""
    return json.loads((proj / "spine" / "jumpcuts-final.json").read_text(encoding="utf-8")).get("face_windows") or []


def _cut_ins(windows: Iterable[Any]) -> Iterator[tuple[object, float]]:
    """The number and the first second of each window that has a cut-in of its style, one at a time: the caller stops at the
    first one it refuses, and the windows after it are never looked at."""
    for w in windows:
        start = float(w["window_s"][0])
        if start <= 0.05:   # opens ON the face: no cut-in
            continue
        if w.get("kind") == "screenshare":   # FACE MODE = mixed: a screen share's cut-in is the plain face pick
            continue
        yield w.get("n"), start


def _optics_id(rows: Rows, start: float) -> Optional[str]:
    """The first Optics id among the face-cut rows at this second: a row there with another id is passed over."""
    allowed = {f"lib:{i}" for i in C.OPTICS_FACE_IDS}
    ids = (str(r.get("id", "")) for r in rows if str(r.get("role")) == "face-cut" and abs(float(r.get("tc", -99)) - start) <= 0.5)
    return next((tid for tid in ids if tid in allowed), None)


def _bad_cut_in(rows: Rows, windows: Iterable[Any]) -> Optional[str]:
    picked: list[str] = []
    for n, start in _cut_ins(windows):
        tid = _optics_id(rows, start)
        if tid is None:
            return f"face style is optics but the cut-in of F{n} at {start:.2f}s has no face-cut row on a ZOOM Optics id"
        picked.append(tid)
    for a, b in zip(picked, picked[1:]):
        if a == b:
            return f"face style is optics but {a} is used on two cut-ins in a row"
    return None


def _optics(rows: Rows, proj: Path) -> Optional[str]:
    """Every cover->face cut-in on the FINAL spine (spine/jumpcuts-final.json) has a face-cut row on an Optics id."""
    try:
        windows = _read_windows(proj)
    except (OSError, ValueError) as e:
        return f"face style is optics but spine/jumpcuts-final.json cannot be read ({e})"
    return _bad_cut_in(rows, windows)


# ── each style and each mode ────────────────────────────────────────────────────────────────────────────────────────
Rule = Callable[[Rows, Path], Optional[str]]   # of the plan's rows and, for a rule that reads more, the project folder

STYLES: dict[str, Rule] = {"glitch": lambda rows, _proj: _glitch(rows), "optics": _optics}   # a style without a row asks nothing


def _gated(rows: Rows, proj: Path) -> Optional[str]:
    rule = STYLES.get(C.face_style(proj))
    return rule(rows, proj) if rule else None


def _mixed(rows: Rows, proj: Path) -> Optional[str]:
    # house rule #1c: no punch row inside a SCREENSHARE window
    try:
        ss = C.windows_of(C.visible_windows(proj), "screenshare")
    except C.WindowKindError as e:
        return f"face mode is mixed but the window kinds cannot be read: {e}"
    return _punched_in(rows, ss) or _gated(rows, proj)


MODES: dict[str, Rule] = {"screenshare": lambda rows, _proj: _punched(rows), "mixed": _mixed}   # a mode without a row is a gated face


def face_style_check(rows: Rows, proj: Path) -> Optional[str]:
    """glitch face style (Mike 2026-10-16): the cut-ins are split swinging offsets, the punch rows are glitch
    offset / glitch blocks, and no light leak rides a punch. optics face style (Mike 2026-11-03): every face
    window's cut-in is one of the 6 ZOOM Optics ids, never the same id twice in a row."""
    return MODES.get(C.face_mode(proj), _gated)(rows, proj)
