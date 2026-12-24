"""music_plan_check.py: judges a music plan, the MUSIC-PLAN.json that says what plays under every second of a video.

music_plan_check() gives the first reason to refuse a plan, or None. The music_plan node halts the video on that one reason,
and the plan is fixed by it, so the order counts: the plan as a whole comes first, then its beds by their seconds, and all of
the first bad bed's checks come before the next bed's. A bed's file is looked for, and measured, only when its turn comes
(_bad_bed); the checks themselves get what was found.
"""
import json
from collections.abc import Sequence
from typing import Any, NamedTuple, Optional

from chapter_headers import Chapter
from media_probe import probe_duration
from music_source import resolve_music

MAX_BREATH_S = 1.0     # house rule #10: a breath between beds, never a silent stretch
LEVEL_RANGE = (-24.0, -12.0)   # music.md: ~16-22 dB under the VO; anything outside is a typo, not a call


class Bed(NamedTuple):
    """One row of the plan's `beds`, with its chapter and its seconds on the final spine read out of it."""
    cid: str
    start: float
    end: float
    row: Any   # the JSON object itself: a key may be missing, and hold anything


# ── the plan as a whole ─────────────────────────────────────────────────────────────────────────────────────────────
def _nothing_to_judge(plan: dict[str, Any]) -> Optional[str]:
    for k in ("beds", "hard_hits", "energy_profile"):
        if k not in plan:
            return f"missing key {k}"
    if "track" not in plan and "tracks" not in plan:
        return "missing key track/tracks"
    beds = plan["beds"]
    if not isinstance(beds, list) or not beds:
        return "beds is empty"
    if "\u2014" in json.dumps(plan, ensure_ascii=False):
        return "em dash in the plan text (persona rule)"
    return None


def _in_order(beds: Sequence[Any]) -> list[Bed]:
    return sorted((Bed(str(b["chapter"]).replace(" ", ""), float(b["span"][0]), float(b["span"][1]), b) for b in beds),
                  key=lambda bed: bed.start)


def _chapter_without_bed(chapters: Sequence[Chapter], beds: Sequence[Bed]) -> Optional[str]:
    have = {bed.cid for bed in beds}
    for cid, title, _, _, _ in chapters:
        if cid not in have:
            return f"{cid} ({title}) has no bed (house rule #10: music covers EVERY chapter)"
    return None


# ── one bed ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def _bad_span(bed: Bed, cursor: float) -> Optional[str]:
    """`cursor` is the second up to which the beds before this one play."""
    cid, a, z, _ = bed
    if z <= a:
        return f"{cid} bed span {a}-{z} has no length"
    if a - cursor > MAX_BREATH_S:
        return f"{a - cursor:.2f}s of silence before the {cid} bed at {a:.2f}s (max breath {MAX_BREATH_S}s)"
    return None


def _cover(bed: Bed) -> str:
    """How the file fills the span: loop, oneshot or section in a good plan."""
    return str(bed.row.get("cover", "")).lower()


def _bad_cover(bed: Bed) -> Optional[str]:
    if _cover(bed) not in ("loop", "oneshot", "section"):
        return f"{bed.cid} bed cover must be loop|oneshot|section, got {bed.row.get('cover')!r}"
    return None


def _bad_loop_region(bed: Bed, name: str, file_len: float) -> Optional[str]:
    # REMIX LOOP (Mike, 2026-10-06): a looping bed names a bar-aligned region; the mixer repeats it with aloop.
    cid, b = bed.cid, bed.row
    li, lo = b.get("loop_in_sec", b.get("loop_point_sec")), b.get("loop_out_sec")
    try:
        li, lo = float(li), float(lo)
    except (TypeError, ValueError):
        return (f"{cid} bed loops but names no loop region: give loop_in_sec and loop_out_sec on the beat grid, inside one "
                "steady section (music.md section LOOP, Mike 2026-10-06); a whole-file restart is not a loop")
    if not (0.0 <= li < lo <= file_len + 0.05) or (lo - li) < 1.0:
        return f"{cid} bed loop region {li:.3f}-{lo:.3f}s is not inside {name} ({file_len:.1f}s) or is under 1 s"
    return None


def _bad_length(bed: Bed, name: str, file_len: float) -> Optional[str]:
    """Whether the file, `name`, reaches the end of its bed: it is long enough from its in-point, or it loops well."""
    cid, a, z, b = bed
    avail = file_len - float(b.get("source_in") or 0.0)
    if not avail + 0.25 < (z - a):
        return None
    cover = _cover(bed)
    if cover != "loop":
        return (f"{cid} bed: {name} has {avail:.1f}s from its in-point but the span is {z - a:.1f}s and cover is "
                f"'{cover}' (a bed shorter than its span MUST loop, music.md)")
    return _bad_loop_region(bed, name, file_len)


def _bad_level(bed: Bed) -> Optional[str]:
    try:
        lvl = float(bed.row.get("level_db_under_vo"))
    except Exception:
        return f"{bed.cid} bed level_db_under_vo missing"
    if not (LEVEL_RANGE[0] <= lvl <= LEVEL_RANGE[1]):
        return f"{bed.cid} bed level_db_under_vo {lvl} outside {LEVEL_RANGE} (music.md: ~16-22 dB under the VO)"
    return None


def _bad_bed(bed: Bed, cursor: float) -> Optional[str]:
    """Its checks in their order, with its file looked for and measured in between: a bed refused before never gets there."""
    why = _bad_span(bed, cursor)
    if why:
        return why
    src = resolve_music(bed.row.get("source_file", ""))
    if src is None:
        return f"{bed.cid} bed source_file not found: {bed.row.get('source_file')}"
    return _bad_cover(bed) or _bad_length(bed, src.name, probe_duration(src) or 0.0) or _bad_level(bed)


# ── the whole plan ──────────────────────────────────────────────────────────────────────────────────────────────────
def _bad_beds(beds: Sequence[Bed], duration: float) -> Optional[str]:
    cursor = 0.0
    for bed in beds:
        why = _bad_bed(bed, cursor)
        if why:
            return why
        cursor = max(cursor, bed.end)
    if duration - cursor > MAX_BREATH_S:
        return f"the last {duration - cursor:.2f}s of the spine have no bed"
    return None


def music_plan_check(plan: dict[str, Any], chapters: Sequence[Chapter], duration: float) -> Optional[str]:
    """MUSIC-PLAN.json verified from disk: schema, every chapter has a bed, beds cover the whole spine with
    at most a breath between them, every source file exists, a bed shorter than its span loops (the bed-A
    rule), levels sane, no em dashes. Returns a reason or None."""
    why = _nothing_to_judge(plan)
    if why:
        return why
    try:
        beds = _in_order(plan["beds"])
    except Exception as e:
        return f"bed rows malformed: {e}"
    return _chapter_without_bed(chapters, beds) or _bad_beds(beds, duration)
