"""cover_plan_check.py: judges a cover plan, the COVER-PLAN.json that says what is on the screen in every second of a video.

cover_plan_check() gives the first reason to refuse a plan, or None. The coverage node halts the video on that one reason, and
the plan is fixed by it, so the order counts: the parts of the plan come in the order cover_plan_check() names them, and in a
part all of the first bad row's checks come before the next row's. The whiteboard beats and the deck areas have a check of
their own (whiteboard_check.py, deck_area_check.py), run in their place.
"""
import json
import re
from collections.abc import Sequence
from typing import Any, Optional

from deck_area_check import deck_area_check
from whiteboard_check import whiteboard_check

Row = dict[str, Any]
Window = tuple[float, float]


# ── the cover beats ─────────────────────────────────────────────────────────────────────────────────────────────────
def _nothing_to_judge(plan: dict[str, Any]) -> Optional[str]:
    for k in ("cover_beats", "receipts", "envato_list", "chatgpt_list", "containers", "budget", "budget_check", "clip_inserts"):
        if k not in plan:
            return f"missing key {k}" + (" (clip inserts are considered on every video: [] plus clip_inserts_note when none)" if k == "clip_inserts" else "")
    beats = plan["cover_beats"]
    if not isinstance(beats, list) or not beats:
        return "cover_beats is empty"
    return None


def _in_order(beats: Sequence[Row]) -> list[Row]:
    return sorted(({"tIn": float(b["tIn"]), "tOut": float(b["tOut"]), "type": b.get("cover_type")} for b in beats),
                  key=lambda b: b["tIn"])


def _bad_beat(seq: Sequence[Row], duration: float) -> Optional[str]:
    for b in seq:
        if b["tOut"] < b["tIn"] or (b["tOut"] == b["tIn"] and b["type"] not in ("title", "card", "container", "clip-insert")):
            return f"beat {b['tIn']}-{b['tOut']} has no length"  # zero-length is legal ONLY for a title-card / clip-insert pause
        if b["tOut"] > duration + 0.6:
            return f"beat {b['tIn']}-{b['tOut']} runs past the spine ({duration:.2f}s)"
        if b["type"] not in ("receipt", "real-chart", "animated-chart", "container", "diagram", "timeline",
                             "envato-video", "chatgpt-image", "card", "title", "clip-insert", "whiteboard"):
            return f"beat {b['tIn']}: unknown cover_type {b['type']!r}"
    return None


def _in_face(t: float, faces: Sequence[Window]) -> bool:
    return any(a - 0.05 <= t <= z + 0.05 for a, z in faces)


def _gap(cursor: float, t: float, faces: Sequence[Window]) -> Optional[str]:
    if t - cursor > 0.5 and not (_in_face(cursor, faces) and _in_face(t, faces)):
        # a gap is fine only if the whole gap sits inside one face window
        covered_by_face = any(a - 0.05 <= cursor and t <= z + 0.05 for a, z in faces)
        if not covered_by_face:
            return f"{t - cursor:.2f}s uncovered between {cursor:.2f}s and {t:.2f}s (not a FACE window)"
    return None


def _uncovered(seq: Sequence[Row], faces: Sequence[Window], duration: float) -> Optional[str]:
    # the non-FACE timeline must be covered: walk it and find any gap > 0.5 s outside a face window
    cursor = 0.0
    for b in seq:
        why = _gap(cursor, b["tIn"], faces)
        if why:
            return why
        if b["tIn"] < cursor - 0.05 and b["tOut"] > b["tIn"]:   # a zero-length pause marker (title / clip-insert) covers no time
            return f"beats overlap near {b['tIn']:.2f}s"
        cursor = max(cursor, b["tOut"])
    if duration - cursor > 0.5 and not any(a - 0.05 <= cursor and duration <= z + 0.6 for a, z in faces):
        return f"the last {duration - cursor:.2f}s of the spine are uncovered"
    return None


# ── the b-roll ──────────────────────────────────────────────────────────────────────────────────────────────────────
def _no_reference(chatgpt_list: Sequence[Row]) -> Optional[str]:
    for row in chatgpt_list:
        if not isinstance(row.get("reference"), str) or not row["reference"].strip():
            return (f"chatgpt_list row {row.get('n')} has no `reference` (a path under schedule-tweets/images/reference/ "
                    "or the string 'none exists (generic approved)')")
    return None


def _renumbered(key: str, rows: Sequence[Row], folder: str, pre: str) -> Optional[str]:
    # a REUSED file keeps its own number: ids are derived from `n` (BR-{n} / IMG-{n}), so a re-plan that renumbers 1..N
    # while reusing assets/vid/BR-4-... claims the WRONG file for the slot (kcc20, Mike 2026-10-21)
    for row in rows:
        nums = set(re.findall(rf"assets/{folder}/{pre}-(\d+)-", json.dumps(row, ensure_ascii=False)))
        if len(nums) > 1:
            return f"{key} row n={row.get('n')} names more than one reused file ({pre}-{', '.join(sorted(nums))})"
        if nums and str(row.get("n")) != next(iter(nums)):
            return (f"{key} row n={row.get('n')} reuses assets/{folder}/{pre}-{next(iter(nums))}-...: set n to "
                    f"{next(iter(nums))} (the id is {pre}-{{n}}, so a renumbered row claims another slot's file)")
    return None


def _over_budget(bud: dict[str, Any]) -> Optional[str]:
    for used, cap, what, default in (("envato_used", "envato_video_max", "Envato", 10),
                                     ("chatgpt_used", "chatgpt_image_max", "ChatGPT", 5)):
        try:
            if int(bud.get(used, 0)) > int(bud.get(cap, default)):
                return f"{what} budget exceeded ({bud.get(used)}/{bud.get(cap)})"
        except Exception:
            return "budget fields are not numbers"
    return None


def _bad_broll(plan: dict[str, Any]) -> Optional[str]:
    return (_no_reference(plan.get("chatgpt_list") or [])
            or _renumbered("envato_list", plan.get("envato_list") or [], "vid", "BR")
            or _renumbered("chatgpt_list", plan.get("chatgpt_list") or [], "img", "IMG")
            or _over_budget(plan.get("budget") or {}))


# ── the clip inserts ────────────────────────────────────────────────────────────────────────────────────────────────
def _clip_pauses(seq: Sequence[Row]) -> list[float]:
    """Where the cover beats stop the spine for a clip insert."""
    return [b["tIn"] for b in seq if b["type"] == "clip-insert"]


def _bad_insert_id(rid: str, seen_ids: set[str]) -> Optional[str]:
    if not re.match(r"^CLIP-\d+$", rid):
        return f"clip_inserts row with a bad id {rid!r} (CLIP-<n>)"
    if rid in seen_ids:
        return f"clip_inserts id {rid} listed twice"
    return None


def _bad_insert(rid: str, r: Row, pauses: Sequence[float], duration: float) -> Optional[str]:
    for k in ("source", "caption", "splice_at", "seconds"):
        if r.get(k) in (None, ""):
            return f"clip_inserts {rid} is missing `{k}`"
    try:
        sa, sec = float(r["splice_at"]), float(r["seconds"])
    except (TypeError, ValueError):
        return f"clip_inserts {rid}: splice_at / seconds must be numbers"
    if not 0 < sa <= duration + 0.05:
        return f"clip_inserts {rid}: splice_at {sa} is outside the spine ({duration:.2f}s)"
    if sec <= 0.2:
        return f"clip_inserts {rid}: seconds must be the clip's length"
    if not any(abs(t - sa) <= 0.05 for t in pauses):
        return f"clip_inserts {rid}: no zero-length cover_beats row (cover_type clip-insert, tIn == tOut) at {sa}"
    return None


def _bad_clip_inserts(ins: object, note: object, pauses: Sequence[float], duration: float) -> Optional[str]:
    # CLIP INSERTS (skills/clip-inserts/clip-inserts.md, Mike 2026-10-09): considered on every video, so the key is
    # required; each row is a real clip with its own voice at a spine pause, cued off the transcript.
    if not isinstance(ins, list):
        return "clip_inserts must be a list (empty when the video has none, with clip_inserts_note saying why)"
    seen_ids: set[str] = set()
    for r in ins:
        rid = str(r.get("id", ""))
        why = _bad_insert_id(rid, seen_ids) or _bad_insert(rid, r, pauses, duration)
        if why:
            return why
        seen_ids.add(rid)
    for t in pauses:
        if not any(abs(float(r.get("splice_at") or -1) - t) <= 0.05 for r in ins):
            return f"cover_beats clip-insert at {t} has no clip_inserts row"
    if not ins and not str(note).strip():
        return "clip_inserts is empty and clip_inserts_note does not say why (clip inserts are considered on every video)"
    return None


# ── the chapter themes ──────────────────────────────────────────────────────────────────────────────────────────────
def _bad_themes(themes: object) -> Optional[str]:
    # CHAPTER THEMES (optional, Mike 2026-10-10): the per-chapter visual differential that mirrors the per-chapter beds.
    # {"CH1": {"accent": "#ffd700", "accent_name": "gold", "image_style": "...", "note": "..."}, ...}
    if themes is None:
        return None
    if not isinstance(themes, dict):
        return "chapter_themes must be an object keyed by chapter id (CH1, CH2 ...)"
    for ch, th in themes.items():
        if not re.match(r"^CH\d+$", str(ch)) or not isinstance(th, dict):
            return f"chapter_themes: bad entry {ch!r}"
        if not re.match(r"^#[0-9a-fA-F]{6}$", str(th.get("accent", ""))):
            return f"chapter_themes {ch}: accent must be a #rrggbb colour"
        if not str(th.get("image_style", "")).strip():
            return f"chapter_themes {ch}: image_style is required (the chapter's ChatGPT image look; 'house' for the persona default)"
    return None


# ── the whole plan ──────────────────────────────────────────────────────────────────────────────────────────────────
def cover_plan_check(plan: dict[str, Any], face_windows: Sequence[Window], duration: float, wb_share: Optional[Window] = None,
                     card_pause: float = 1.5, face_mode: str = "gated") -> Optional[str]:
    """COVER-PLAN.json verified from disk: schema, consecutive beats, every non-FACE second assigned
    (no gap over 0.5 s, nothing past the spine), the budget honoured, the whiteboard beats (rows, windows, the
    per-video share when `wb_share` = (lo, hi) is set). Returns a reason or None."""
    why = _nothing_to_judge(plan)
    if why:
        return why
    try:
        seq = _in_order(plan["cover_beats"])
    except Exception as e:
        return f"cover_beats rows malformed: {e}"
    why = _bad_beat(seq, duration)
    if why:
        return why
    faces = sorted((float(a), float(z)) for a, z in (face_windows or []))
    return (_uncovered(seq, faces, duration)
            or _bad_broll(plan)
            or _bad_clip_inserts(plan.get("clip_inserts"), plan.get("clip_inserts_note", ""), _clip_pauses(seq), duration)
            or whiteboard_check(plan, faces, duration, wb_share, card_pause)   # `faces` = the sorted FACE windows above
            or deck_area_check(plan, faces, duration, face_mode)
            or _bad_themes(plan.get("chapter_themes")))
