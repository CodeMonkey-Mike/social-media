"""mix_timing.py: WHEN a sound of the post-mix starts. Pure arithmetic, used by mix_music.py.

One rule so far: a library transition's sound belongs to its engine window, so it starts where the window starts.
"""
from __future__ import annotations

from typing import Any


def lib_sfx_start(row: dict[str, Any], paused_tc: float) -> float:
    """The second a library transition's sound starts, on the paused timeline. `row` is its TRANSITION-PLAN.json row.

    A window is centred on the cut (`paused_tc`), so it starts half its length earlier. A row marked `ends_on_cut` has
    a window that ENDS on the cut (the comp places it so: a cut INTO a live face, comp-build section 6a), so its sound
    starts a whole length earlier. Never before the video starts.
    """
    dur = float(row.get("duration_s") or 0.5)
    lead = dur if row.get("ends_on_cut") else dur / 2
    return round(max(0.0, paused_tc - lead), 3)
