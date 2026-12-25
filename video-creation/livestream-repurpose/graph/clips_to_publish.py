"""clips_to_publish.py: says which clips of a batch a publish run takes (cut from run.py, order D3-1)."""
from __future__ import annotations

import sys
from typing import Any

from refusal import refuse


def clips_to_publish(clips: list[dict[str, Any]], run_date: str) -> list[dict[str, Any]]:
    """The ones that are ready; the others are named and held back. `clips`: progress.json's. `run_date`: --date."""
    # INCREMENTAL PUBLISH (Mike, 2026-08-18). This used to demand that EVERY clip be
    # 7-built+PASS before anything could ship. That made sense when a batch finished in one
    # sitting; it does not here. Remotion encodes h264 on CPU on this box, renders are
    # serialized 2-at-a-time by the render lock, and a six-clip batch spans a whole day, so
    # an all-or-nothing frontier left finished shorts unpostable for hours.
    #
    # Now: publish EVERY clip that is ready, name the ones that are not, and let the run
    # repeat as each straggler lands. What is NOT relaxed is the completion signal itself -
    # a clip still ships only at phase '7-built' with a PASS gate. An mp4 on disk proves
    # nothing (a BLOCKED or superseded render sits in the same folder), so the ready set is
    # passed down as --only-slugs and publish-shorts stages nothing else.
    #
    # Safe to repeat because ids are <prefix>-<date>-<slug>: publish-shorts skips ids already
    # in shorts.json and never re-copies an existing mp4. Keep --date CONSTANT across the
    # runs of one batch or every clip re-queues under a new id.
    ready: list[dict[str, Any]] = []
    pending: list[dict[str, Any]] = []
    for c in clips:
        (ready if _is_ready(c) else pending).append(c)
    if not ready:
        print("no clip is at '7-built' with a PASS gate yet - nothing to publish.", file=sys.stderr)
        refuse(f"  pending: {[c['slug'] for c in pending]}")
    slugs = [c["slug"] for c in ready]      # a ready clip without one stops the run here, before anything is said
    if pending:
        _say_held_back(pending, len(slugs), run_date)
    return ready


def _is_ready(clip: dict[str, Any]) -> bool:
    return clip.get("phase") == "7-built" and "PASS" in str(clip.get("gate", ""))


def _say_held_back(pending: list[dict[str, Any]], n_ready: int, run_date: str) -> None:
    print("  " + "-" * 68)
    print(f"  INCREMENTAL PUBLISH - staging {n_ready} ready clip(s); "
          f"{len(pending)} NOT publishable yet and deliberately held back:")
    for c in pending:
        print(f"    - {c['slug']}: phase={c.get('phase')} gate={c.get('gate')}")
    print(f"  Re-run this SAME command (same --date {run_date}) as each lands; "
          "already-staged clips are skipped.")
    print("  " + "-" * 68)
