"""whiteboard_check.py: judges the whiteboard beats of a cover plan: its `whiteboards` rows and the cover rows that show them.

whiteboard_check() gives the first reason to refuse them, or None. The graph halts a video on that one reason, so the order
counts: all of the first bad row's checks come before the next row's. What a beat has to be is in whiteboard_beat.py.
"""
import re
from collections.abc import Mapping, Sequence
from typing import Any, Optional

from whiteboard_beat import WB_CANVAS, WB_MAX_S, WB_MIN_S, wb_on_screen, wb_pens, wb_runtime

Row = dict[str, Any]
Window = tuple[float, float]


# ── one `whiteboards` row ───────────────────────────────────────────────────────────────────────────────────────────
def _bad_id(wid: str, seen: set[str]) -> Optional[str]:
    if not re.match(r"^WB\d+$", wid):
        return f"whiteboards row with a bad id {wid!r} (WB<n>)"
    if wid in seen:
        return f"whiteboards id {wid} listed twice"
    return None


def _missing_key(wid: str, r: Row) -> Optional[str]:
    for k in ("tIn", "tOut", "words", "scene", "pen", "canvas", "comp", "out"):
        if r.get(k) in (None, ""):
            return f"whiteboards {wid} is missing `{k}`"
    return None


def _bad_window(wid: str, r: Row, duration: float) -> Optional[str]:
    try:
        a, z = float(r["tIn"]), float(r["tOut"])
    except (TypeError, ValueError):
        return f"whiteboards {wid}: tIn / tOut must be numbers (final-spine seconds)"
    if not 0 <= a < z <= duration + 0.6:
        return f"whiteboards {wid}: {a}-{z} is outside the spine ({duration:.2f}s)"
    if not WB_MIN_S - 0.05 <= z - a <= WB_MAX_S + 0.05:
        return (f"whiteboards {wid} runs {z - a:.2f}s; a whiteboard beat is {WB_MIN_S:g} to {WB_MAX_S:g} s "
                "(video-creation/skills/whiteboard-beat/whiteboard-beat.md)")
    return None


def _bad_drawing(wid: str, r: Row, pens: set[str]) -> Optional[str]:
    if str(r["pen"]) not in pens:
        return f"whiteboards {wid}: pen {r['pen']!r} is not a kit pen ({', '.join(sorted(pens))}; remotion/src/whiteboard/pen.ts)"
    if str(r["canvas"]).replace(" ", "").lower() != WB_CANVAS:
        return f"whiteboards {wid}: canvas must be {WB_CANVAS} (longform-edited composites a beat over the full frame)"
    return None


def _bad_files(wid: str, comp: str, out: str, comps: set[str]) -> Optional[str]:
    if not re.match(r"^[A-Z][A-Za-z0-9]*$", comp):
        return f"whiteboards {wid}: comp {comp!r} must be a PascalCase Remotion id (e.g. <Project>{wid})"
    if comp in comps:
        return f"whiteboards {wid}: comp id {comp} is used by another beat"
    if out.replace("\\", "/") != f"assets/whiteboard/{wid}.mp4":
        return f"whiteboards {wid}: out must be assets/whiteboard/{wid}.mp4 (comp-build section 10)"
    return None


def _bad_row(rows: Sequence[Row], pens: set[str], duration: float) -> Optional[str]:
    seen: set[str] = set()
    comps: set[str] = set()
    for r in rows:
        wid = str(r.get("id", ""))
        why = (_bad_id(wid, seen) or _missing_key(wid, r) or _bad_window(wid, r, duration) or _bad_drawing(wid, r, pens)
               or _bad_files(wid, str(r["comp"]), str(r["out"]), comps))
        if why:
            return why
        seen.add(wid)
        comps.add(str(r["comp"]))
    return None


# ── the cover rows of the beats ─────────────────────────────────────────────────────────────────────────────────────
def _off_its_beat(wb_beats: Sequence[Row], windows: Mapping[str, Window]) -> Optional[str]:
    for b in wb_beats:
        wid = str(b.get("asset", ""))
        if wid not in windows:
            return f"cover_beats whiteboard row at {b.get('tIn')} names asset {wid!r}, which has no whiteboards row"
        a, z = windows[wid]
        if float(b["tIn"]) < a - 0.05 or float(b["tOut"]) > z + 0.05:
            return f"cover_beats whiteboard row {wid} {b['tIn']}-{b['tOut']} runs outside its beat window {a}-{z}"
    return None


def _not_one_clip(wid: str, window: Window, segs: Sequence[Window], faces: Sequence[Window]) -> Optional[str]:
    if not segs:
        return f"whiteboards {wid} has no cover_beats row (cover_type whiteboard, asset {wid})"
    # the window is its cover rows; a gap is legal ONLY where a FACE line interrupts the beat (the clip's clock keeps
    # running under the face, so the drawing stays in sync with the words when the cover returns)
    cursor, z = window
    for x, y in [*segs, (z, z)]:
        if x - cursor > 0.5 and not any(fa - 0.05 <= cursor and x <= fz + 0.05 for fa, fz in faces):
            return (f"whiteboards {wid}: {cursor:.2f}-{x:.2f} s of its window is neither its cover row nor a FACE window "
                    "(a beat is one continuous clip; split it only around a FACE line)")
        cursor = max(cursor, y)
    return None


def _pause_inside(wid: str, window: Window, beats: Sequence[Row]) -> Optional[str]:
    a, z = window
    for b in beats:   # a pause inside the window would freeze the spine while the drawing runs on
        ct = str(b.get("cover_type", "")).lower()
        if ct in ("title", "clip-insert") and a + 0.05 < float(b["tIn"]) < z - 0.05:
            return (f"whiteboards {wid}: a {ct} pause at {float(b['tIn']):.2f}s falls inside its window {a}-{z} "
                    "(the drawing is cued to the spine; move the beat or the pause)")
    return None


def _broken_beat(windows: Mapping[str, Window], wb_beats: Sequence[Row], beats: Sequence[Row],
                 faces: Sequence[Window]) -> Optional[str]:
    for wid, window in windows.items():
        segs = sorted((float(b["tIn"]), float(b["tOut"])) for b in wb_beats if str(b.get("asset", "")) == wid)
        why = _not_one_clip(wid, window, segs, faces) or _pause_inside(wid, window, beats)
        if why:
            return why
    return None


# ── the share of the runtime ────────────────────────────────────────────────────────────────────────────────────────
def _off_the_share(wb_share: Window, windows: Mapping[str, Window], on_screen: Mapping[str, float],
                   runtime: float) -> Optional[str]:
    lo, hi = wb_share
    tot = sum(on_screen.get(w, 0.0) for w in windows)
    if not windows:
        return (f"the video's whiteboard target is {lo:.0%} to {hi:.0%} of the runtime (GRAPH-PROGRESS.json settings."
                "whiteboard_share) and COVER-PLAN.json carries no whiteboards")
    frac = tot / runtime if runtime else 0.0
    if not lo - 1e-9 <= frac <= hi + 1e-9:
        return (f"whiteboard beats fill {tot:.1f}s = {frac:.1%} of the estimated runtime {runtime:.1f}s (spine + clip inserts "
                f"+ title pauses); the target is {lo:.0%} to {hi:.0%} = {lo * runtime:.0f} to {hi * runtime:.0f}s")
    return None


def whiteboard_check(plan: dict[str, Any], faces: Sequence[Window], duration: float, wb_share: Optional[Window],
                     card_pause: float) -> Optional[str]:
    """The `whiteboards[]` rows + their `whiteboard` cover rows. Returns a reason or None."""
    rows = plan.get("whiteboards")
    rows = [] if rows is None else rows
    if not isinstance(rows, list):
        return "whiteboards must be a list (one row per whiteboard beat)"
    beats = plan.get("cover_beats") or []
    wb_beats = [b for b in beats if str(b.get("cover_type", "")).lower() == "whiteboard"]
    why = _bad_row(rows, wb_pens(), duration)
    if why:
        return why
    windows = {str(r["id"]): (float(r["tIn"]), float(r["tOut"])) for r in rows}
    why = _off_its_beat(wb_beats, windows)
    if why:
        return why
    on_screen = wb_on_screen(plan)   # with or without a share: a `face_body` row it can't read stops every video here
    return (_broken_beat(windows, wb_beats, beats, faces)
            or (_off_the_share(wb_share, windows, on_screen, wb_runtime(plan, duration, card_pause)) if wb_share else None))
