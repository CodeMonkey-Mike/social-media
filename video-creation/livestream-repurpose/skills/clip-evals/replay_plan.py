"""replay_plan.py: decides whether the plan of a replay can be scored (cut from clip_evals.py, order D3-1).

A real batch's plan is checked against the video it is cut from. A replay has only the length that was kept.
"""
from __future__ import annotations

from typing import Any, Optional

from clip_overlap import segs_of


def end_limit(master: Any, last: Any) -> Optional[float]:
    """The second no clip may end after: the vertical master's end, or a while after the last word."""
    return (master + 0.5) if master else ((last + 30.0) if last else None)


def check_replay_plan(plan: object, limit: Optional[float]) -> Optional[str]:
    clips = plan.get("clips") if isinstance(plan, dict) else None
    if not isinstance(clips, list) or not clips:
        return "the plan has no clips[]"
    for c in clips:
        segs = segs_of(c)
        if not segs or len(segs) != len(c.get("segments") or []):
            return f"clip {c.get('slug')!r} has a missing or bad segment"
        if limit and max(b for _, b in segs) > limit:
            return f"clip {c.get('slug')!r} ends after the recording ({limit:.0f}s)"
    return None
