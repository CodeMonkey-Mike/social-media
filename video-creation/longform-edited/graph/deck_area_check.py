"""deck_area_check.py: judges the deck areas of a cover plan, the `face_body` rows the comp paints into Mike's screen shares.

deck_area_check() gives the first reason to refuse them, or None. The graph halts a video on that one reason, so the order
counts: all of the first bad row's checks come before the next row's. Which visible windows have a deck area is the video's
FACE MODE (common.py): every one in a screenshare video, those of that kind in a mixed one, none in a gated one.
"""
import re
from collections.abc import Callable, Mapping, Sequence
from typing import Any, NamedTuple, Optional

import common as C

# SCREEN-SHARE face mode (longform-edited.md house rule #1b, built 2026-11-04 on quant): a FACE window is Mike's OBS screen
# share and the comp PAINTS its deck area (x 0 to 1464) with the plan's `face_body[]` rows. The asset is the normal 1920x1080
# stage (card / diagram / chart / receipt / whiteboard clip) scaled into the deck area by the comp (comp-build.md section 4c):
# no builder renders a second canvas.
FB_DECK_AREA = "1464x1080"
FB_TYPES = ("container", "card", "diagram", "timeline", "animated-chart", "real-chart", "receipt", "whiteboard")

Row = dict[str, Any]
Window = tuple[float, float]


class _Declared(NamedTuple):
    """What a row may name as its asset: the ids in the plan's receipts and containers, and the window of each whiteboard."""
    receipts: set[str]
    containers: set[str]
    whiteboards: Mapping[str, Window]


class _Painted(NamedTuple):
    """What a row paints into its window, and when."""
    rid: str
    a: float
    z: float
    typ: str
    asset: str
    start: Any   # the row's `from`, as it is in the plan


# ── the two kinds of visible window in a mixed video ────────────────────────────────────────────────────────────────
def _visible_windows_check(vw: object, faces: Sequence[Window]) -> tuple[Optional[str], list[str]]:
    """FACE MODE = mixed: COVER-PLAN `visible_windows` (stamped by the coverage node from scripts/window_kinds.py) is one row
    per FACE window, same order and times, each with a kind. Returns (reason, kinds)."""
    kinds: list[str] = []
    if not isinstance(vw, list) or not vw:
        return ("FACE MODE = mixed but COVER-PLAN.json carries no `visible_windows` (the coverage node stamps it from "
                "scripts/window_kinds.py; re-drive coverage)"), kinds
    if len(vw) != len(faces):
        return f"visible_windows lists {len(vw)} window(s), AS-RECORDED.md {len(faces)}", kinds
    for i, (w, (fa, fz)) in enumerate(zip(vw, faces), 1):
        try:
            a, z = float(w["tIn"]), float(w["tOut"])
        except (KeyError, TypeError, ValueError):
            return f"visible_windows row {i} needs numeric tIn / tOut", kinds
        if abs(a - fa) > 0.05 or abs(z - fz) > 0.05:
            return f"visible_windows row {i} {a}-{z} is not AS-RECORDED window {i} {fa}-{fz}", kinds
        if w.get("kind") not in C.WINDOW_KINDS:
            return f"visible_windows row {i} kind {w.get('kind')!r} is not face | screenshare", kinds
        kinds.append(w["kind"])
    return None, kinds


def _on_a_gated_face(rows: Sequence[Row], faces: Sequence[Window], kinds: Sequence[str]) -> Optional[str]:
    gated = [(w, i + 1) for i, (w, k) in enumerate(zip(faces, kinds)) if k == "face"]
    for r in rows:
        try:
            a, z = float(r["tIn"]), float(r["tOut"])
        except (KeyError, TypeError, ValueError):
            continue   # the shared checks below name it
        for (fa, fz), n in gated:
            if a < fz and fa < z:
                return (f"face_body {r.get('id')}: {a}-{z} lands in FACE window F{n} ({fa:.2f}-{fz:.2f}s), a GATED face scene "
                        "(kind face): face_body rows go on SCREENSHARE windows only (house rule #1c)")
    return None


# ── a row's asset: one check for each kind that is looked up in a list of its own ───────────────────────────────────
def _no_such_receipt(p: _Painted, declared: _Declared) -> Optional[str]:
    if p.asset not in declared.receipts:
        return f"face_body {p.rid}: receipt {p.asset!r} has no receipts[] row"
    return None


def _no_such_container(p: _Painted, declared: _Declared) -> Optional[str]:
    if p.asset not in declared.containers:
        return f"face_body {p.rid}: {p.typ} {p.asset!r} has no containers[] row"
    return None


def _off_its_beat(p: _Painted, declared: _Declared) -> Optional[str]:
    if p.asset not in declared.whiteboards:
        return f"face_body {p.rid}: whiteboard {p.asset!r} has no whiteboards[] row"
    wa, wz = declared.whiteboards[p.asset]
    if p.a < wa - 0.05 or p.z > wz + 0.05:
        return f"face_body {p.rid}: {p.a}-{p.z} runs outside the {p.asset} window {wa}-{wz}"
    try:
        frm = float(p.start or 0)
    except (TypeError, ValueError):
        return f"face_body {p.rid}: `from` must be a number (seconds into the {p.asset} clip)"
    if abs(frm - (p.a - wa)) > 0.05:
        return (f"face_body {p.rid}: `from` must be {p.a - wa:.2f} (its tIn minus the {p.asset} beat's tIn; the clip's clock runs "
                "with the spine)")
    return None


_ASSET_CHECKS: Mapping[str, Callable[[_Painted, _Declared], Optional[str]]] = {
    "receipt": _no_such_receipt, "whiteboard": _off_its_beat}   # every other type is a kind of container


def _bad_asset(p: _Painted, declared: _Declared) -> Optional[str]:
    if p.typ not in FB_TYPES:
        return f"face_body {p.rid}: cover_type {p.typ!r} is not one of {', '.join(FB_TYPES)} (no Envato, no ChatGPT in a deck area)"
    if not p.asset:
        return f"face_body {p.rid} names no `asset` (a receipts[] / containers[] / whiteboards[] id)"
    return _ASSET_CHECKS.get(p.typ, _no_such_container)(p, declared)


# ── the rest of a row ───────────────────────────────────────────────────────────────────────────────────────────────
def _bad_id(rid: str, seen: set[str]) -> Optional[str]:
    if not re.match(r"^FB\d+$", rid):
        return f"face_body row with a bad id {rid!r} (FB<n>)"
    if rid in seen:
        return f"face_body id {rid} listed twice"
    return None


def _bad_times(rid: str, r: Row, duration: float) -> Optional[str]:
    try:
        a, z = float(r["tIn"]), float(r["tOut"])
    except (KeyError, TypeError, ValueError):
        return f"face_body {rid}: tIn / tOut must be numbers (final-spine seconds)"
    if not 0 <= a < z <= duration + 0.6:
        return f"face_body {rid}: {a}-{z} is outside the spine ({duration:.2f}s)"
    return None


def _painted(rid: str, r: Row) -> _Painted:
    return _Painted(rid, float(r["tIn"]), float(r["tOut"]), str(r.get("cover_type", "")).lower(), str(r.get("asset") or ""),
                    r.get("from", 0))


def _window_around(p: _Painted, faces: Sequence[Window]) -> Optional[int]:
    """The place in `faces` of the window the row sits inside, or None."""
    return next((i for i, (fa, fz) in enumerate(faces) if fa - 0.05 <= p.a and p.z <= fz + 0.05), None)


def _under_a_cover(p: _Painted, covers: Sequence[Window]) -> Optional[str]:
    for (x, y) in covers:
        if p.a < y and x < p.z:
            return f"face_body {p.rid}: {p.a}-{p.z} overlaps a cover_beats row {x}-{y} (a FACE window carries no cover)"
    return None


def _bad_canvas(rid: str, canvas: object) -> Optional[str]:
    if str(canvas or FB_DECK_AREA).replace(" ", "").lower() != FB_DECK_AREA:
        return f"face_body {rid}: canvas is the deck area {FB_DECK_AREA} (the comp scales the 1920x1080 stage into it)"
    return None


def _over_another_row(p: _Painted, painted: Sequence[Window]) -> Optional[str]:
    for (x, y) in painted:
        if p.a < y and x < p.z:
            return f"face_body {p.rid}: overlaps another face_body row in the same FACE window ({x}-{y})"
    return None


# ── all rows, against the windows that have a deck area ─────────────────────────────────────────────────────────────
def _what_is_declared(plan: dict[str, Any]) -> _Declared:
    return _Declared(
        receipts={str(r.get("id")) for r in plan.get("receipts") or []},
        containers={str(c.get("id")) for c in plan.get("containers") or []},
        whiteboards={str(w.get("id")): (float(w.get("tIn") or 0), float(w.get("tOut") or 0)) for w in plan.get("whiteboards") or []})


def _covers(beats: Sequence[Row]) -> list[Window]:
    """The covers on the screen: a pause has no length and covers nothing."""
    return [(float(b["tIn"]), float(b["tOut"])) for b in beats if float(b["tOut"]) > float(b["tIn"])]


def _empty_window(names: Sequence[str], per_window: Sequence[Sequence[Window]]) -> Optional[str]:
    for name, painted in zip(names, per_window):
        if not painted:
            return f"{name} has no face_body row (every screen share needs its deck-area content)"
    return None


def _face_body_check(plan: dict[str, Any], rows: Sequence[Row], faces: Sequence[Window], names: Sequence[str],
                     duration: float) -> Optional[str]:
    """`faces` = the windows that have a deck area, `names` = what to call each when it has no row."""
    declared = _what_is_declared(plan)
    covers = _covers(plan.get("cover_beats") or [])
    seen: set[str] = set()
    per_window: list[list[Window]] = [[] for _ in faces]
    for r in rows:
        rid = str(r.get("id", ""))
        why = _bad_id(rid, seen) or _bad_times(rid, r, duration)
        if why:
            return why
        seen.add(rid)
        p = _painted(rid, r)
        win = _window_around(p, faces)
        if win is None:
            return f"face_body {rid}: {p.a}-{p.z} does not sit inside one FACE window {[(round(x, 2), round(y, 2)) for x, y in faces]}"
        why = (_under_a_cover(p, covers) or _bad_asset(p, declared) or _bad_canvas(rid, r.get("canvas"))
               or _over_another_row(p, per_window[win]))
        if why:
            return why
        per_window[win].append((p.a, p.z))
    return _empty_window(names, per_window)


# ── one check for each FACE MODE ────────────────────────────────────────────────────────────────────────────────────
def _screen_share_check(plan: dict[str, Any], faces: Sequence[Window], duration: float) -> Optional[str]:
    """SCREEN-SHARE face mode (house rule #1b): `face_body[]` rows, one or more per FACE window, each naming a declared asset
    (receipts[] / containers[] / whiteboards[] id) painted into the deck area. Returns a reason or None."""
    rows = plan.get("face_body")
    if not isinstance(rows, list):
        return "face_body must be a list (FACE MODE = screenshare: one row per FACE window naming its deck-area content)"
    if not faces:
        return None if not rows else "face_body rows exist but the spine has no FACE window"
    names = [f"FACE window {i} ({fa:.2f}-{fz:.2f}s)" for i, (fa, fz) in enumerate(faces, 1)]
    return _face_body_check(plan, rows, faces, names, duration)


def _mixed_check(plan: dict[str, Any], faces: Sequence[Window], duration: float) -> Optional[str]:
    """MIXED (house rule #1c): `kinds` = each window's kind, in `faces` order (scripts/window_kinds.py); the rows go on the
    SCREENSHARE windows only (every one needs a row) and a row inside a FACE-kind window fails (a gated face has no deck area)."""
    why, kinds = _visible_windows_check(plan.get("visible_windows"), faces)
    if why:
        return why
    rows = plan.get("face_body")
    if not isinstance(rows, list):
        return "face_body must be a list (FACE MODE = mixed: one row per SCREENSHARE window naming its deck-area content)"
    why = _on_a_gated_face(rows, faces, kinds)
    if why:
        return why
    faces = [w for w, k in zip(faces, kinds) if k == "screenshare"]
    if not faces:
        return None if not rows else "face_body rows exist but the spine has no SCREENSHARE window (FACE MODE = mixed)"
    names = [f"SCREENSHARE window {fa:.2f}-{fz:.2f}s" for fa, fz in faces]
    return _face_body_check(plan, rows, faces, names, duration)


def _no_deck_area(plan: dict[str, Any], _faces: Sequence[Window], _duration: float) -> Optional[str]:
    if plan.get("face_body"):
        return "face_body rows are only for FACE MODE = screenshare (this video is gated-face)"
    return None


_MODE_CHECKS: Mapping[str, Callable[[dict[str, Any], Sequence[Window], float], Optional[str]]] = {
    "screenshare": _screen_share_check,   # house rule #1b: the deck-area content of every screen share
    "mixed": _mixed_check}                # house rule #1c: the deck-area content of every SCREENSHARE window, none on a face window


def deck_area_check(plan: dict[str, Any], faces: Sequence[Window], duration: float, face_mode: str) -> Optional[str]:
    """The first reason to refuse the plan's `face_body` rows for a video of this FACE MODE, or None."""
    return _MODE_CHECKS.get(face_mode, _no_deck_area)(plan, faces, duration)
