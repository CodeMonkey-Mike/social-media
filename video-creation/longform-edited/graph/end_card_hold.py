"""end_card_hold.py: says how long a video runs past its spine, while its end card is held.

It is below the stages, because more than one needs it: the build, the delivery, the vertical cut and the short all count these
seconds in the length a video must have.
"""
import json
from pathlib import Path

import common as C
from media_probe import probe_duration


def _hold_until(music_plan: Path) -> float:
    """The source-spine second the plan holds the end card to. 0.0 when it holds nothing, or can't be read."""
    try:
        hold = json.loads(music_plan.read_text(encoding="utf-8")).get("end_card_hold") or {}
        return 0.0 if hold.get("trim") else float(hold.get("hold_until_sec") or 0)
    except Exception:
        return 0.0


def end_hold_extra(proj: Path, scope: str) -> float:
    """Seconds the comp legitimately runs PAST the paused spine: MUSIC-PLAN `end_card_hold.hold_until_sec` (a source-spine
    second, Mike's plan-gate ruling, e.g. the closing chord ringing out on a held end card, tao-detailed 2026-10-16) minus
    the source spine's own length. 0 when the plan holds nothing, or when `trim` is set (Mike 2026-10-22, kcc20: the video
    ends after the last word; the hold only positions the end-pinned music, mix_music.py cuts it at the video's end)."""
    until = _hold_until(C.doc(proj, "music_plan"))
    fs = C.final_spine(proj, scope)
    return max(0.0, until - (probe_duration(fs) or until)) if (until and fs) else 0.0
