"""bed_timing.py: resolves the beds of a music plan: where each one starts and stops on the paused spine, where in its file it
plays from, its fades, and the windows in which it is louder or quieter. A `row` is a bed of MUSIC-PLAN.json, as it is written."""
from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Any, NamedTuple

from mix_types import Bed, Window
from paused_clock import PausedClock

REPO = Path(__file__).resolve().parents[3]


class Place(NamedTuple):
    """Where a row sits: its source seconds, the card it starts at, its end on the paused spine, its fade-out and its level."""
    start: float
    end: float
    card: float | None
    t_end: float
    fade_out: float
    gain_db: float


def music_end(total: float, hold: dict[str, Any], clock: PausedClock) -> float:
    """The paused second the music is placed up to: the video's end, or a later one when an end card is trimmed off."""
    # `end_card_hold.trim` (Mike 2026-10-22, kcc20: "cut off the video after I say later"): the video ends at the spine's end,
    # but the music is still placed as if the hold existed (the end-pinned last bed keeps its chord on the last word), and the
    # mix is cut at the video's end with a short fade after the word
    if hold.get("trim") and hold.get("hold_until_sec"):
        return max(total, clock.sh(float(hold["hold_until_sec"])))
    return total


def _place(row: Any, last: bool, clock: PausedClock, mtotal: float) -> Place:
    s0, s1 = float(row["span"][0]), float(row["span"][1])
    # a card may have been trough-snapped a few hundred ms off the plan's chapter time (137.58 -> 137.46)
    card0, card1 = clock.card_near(s0), clock.card_near(s1)
    # fade_out_sec (optional, golden-kitty 2026-10-02): a bed that hands over to another bed MID-chapter, with no card,
    # needs a real fade for the crossfade; the default 0.25 s is only right for the last bed's stop
    fo = float(row.get("fade_out_sec") or (0.4 if card1 is not None else 0.25))
    if card1 is not None:
        t_end = min(mtotal, clock.card_start(card1) + fo)
    else:
        # only the LAST bed runs to the end of the file. A mid-video bed that does not end on a card stops at
        # its own span end (golden-kitty 2026-10-01: CH2 and CH6 continue cardless into CH3 and CH7; the old
        # `t_end = total` kept those rows playing to the end of the video, doubled over the rows after them).
        t_end = mtotal if last else min(mtotal, clock.sh(s1))
    return Place(s0, s1, card0, t_end, fo, float(row.get("remotion_gain_db")))


def _window(au: Any, gain_db: float, clock: PausedClock, t_start: float) -> Window:
    """One automation row of a bed that sits at `gain_db` and starts at `t_start`."""
    w0, w1 = (float(x) for x in au["window"])
    g_au = float(au["gain_db"])
    # a window's gain_db is ABSOLUTE (a seat like -34.1 dB) unless the row says `relative: true`
    # or the value is plainly a dip (> -15 dB, e.g. the -4.2 dB vibe-cut duck)
    rel_db = g_au if (au.get("relative") or g_au > -15) else g_au - gain_db
    return {"start": clock.sh(w0) - t_start, "end": clock.sh(w1) - t_start, "rel_db": rel_db, "ramp": float(au.get("ramp_sec") or 0.2)}


def _goes_on(before: Any, row: Any, place: Place) -> bool:
    # A CARDLESS CONTINUATION: the same file, sample-continuous with the row before it, and no card (so no
    # pause) at the boundary. It is ONE physical placement: extend the previous bed through this row instead
    # of starting a second copy of the file, and keep this row's automation on the merged bed's clock.
    if place.card is not None or str(before.get("source_file")) != str(row.get("source_file")):
        return False
    in_file = float(row.get("source_in") or 0.0) - float(before.get("source_in") or 0.0)
    return abs(in_file - (place.start - float(before["span"][0]))) < 0.15


def _extend(bed: Bed, row: Any, place: Place, clock: PausedClock) -> None:
    """Take the bed through a row that goes on where it stops."""
    bed["t_end"], bed["fade_out"] = round(place.t_end, 3), place.fade_out
    bed["chapter"] = f"{bed['chapter']}+{row.get('chapter')}"
    if abs(place.gain_db - bed["gain_db"]) > 0.05:      # the row is seated at a different level: a step, not a restart
        bed["automation"].append({"start": clock.sh(place.start) - bed["t_start"], "end": clock.sh(place.end) - bed["t_start"] + 1.0,
                                  "rel_db": place.gain_db - bed["gain_db"], "ramp": 0.5})
    for au in row.get("automation") or []:
        bed["automation"].append(_window(au, place.gain_db, clock, bed["t_start"]))


def _num(v: Any) -> float | None:
    try:
        return None if v is None else float(v)
    except (TypeError, ValueError):
        return None


def _new_bed(row: Any, place: Place, first: bool, last: bool, clock: PausedClock) -> Bed:
    fi = float(row.get("fade_in_sec") or 0.0)
    t_full = clock.sh(place.start)
    t_start = 0.0 if first and place.card is None else max(0.0, t_full - fi)
    src_in = float(row.get("source_in") or 0.0) - (t_full - t_start)  # so the plan's file position lands on the first word
    autom = [_window(au, place.gain_db, clock, t_start) for au in row.get("automation") or []]
    return {"chapter": row.get("chapter"), "file": str(row["source_file"] if Path(row["source_file"]).is_absolute() else (REPO / row["source_file"]).resolve()),
            "t_start": round(t_start, 3), "t_end": round(place.t_end, 3), "source_in": round(max(0.0, src_in), 3),
            "fade_in": fi if t_start < t_full else 0.0, "fade_out": place.fade_out, "gain_db": place.gain_db, "loop": str(row.get("cover", "")).lower() == "loop",
            "loop_in": _num(row.get("loop_in_sec", row.get("loop_point_sec"))) if row.get("loop_out_sec") is not None else None,
            "loop_out": _num(row.get("loop_out_sec")),
            "align_end": bool(row.get("align_end")) or str(row.get("align", "")).lower() == "end" or last,
            "automation": autom}


def resolve_beds(rows: Sequence[Any], clock: PausedClock, mtotal: float) -> list[Bed]:
    """Every bed of the plan in the order it is heard, up to paused second `mtotal`."""
    rows = sorted(rows, key=lambda b: float(b["span"][0]))
    beds: list[Bed] = []
    for i, row in enumerate(rows):
        last = i == len(rows) - 1
        place = _place(row, last, clock, mtotal)
        if i > 0 and _goes_on(rows[i - 1], row, place):
            _extend(beds[-1], row, place, clock)
        else:
            beds.append(_new_bed(row, place, i == 0, last, clock))
    return beds
