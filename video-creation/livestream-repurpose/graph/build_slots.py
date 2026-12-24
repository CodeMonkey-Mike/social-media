"""build_slots.py: the two limits on how many of a batch's shorts are in the build step at once (cut from
batch_graph.py, order D3-1).

A short holds a `prep` slot from its plan until its images are settled, and a `build` slot while its builder runs. The
limits are kept here per batch, for as long as the process runs: batch_graph.py's fan-out makes them (make_fresh), and
clip_build.py's nodes take and give back the slots, several shorts at once in LangGraph's threads.
"""
from __future__ import annotations

import threading

from livestream_types import ClipSlots

# 4, not 3 (batch nvidia, 2026-11-24): a prep slot is held through the image check, so with 3 slots
# clip 4 of 4 could not even PLAN until clip 1's images passed, 1 h 50 min into the build step.
# A slot that waits for ChatGPT costs nothing; the image work itself still takes turns on the lock.
PREP_WORKERS_DEFAULT = 4

_SLOTS: dict[str, ClipSlots] = {}   # batch -> {"prep": semaphore, "build": semaphore, "held": {clip n}}
_SLOTS_GUARD = threading.Lock()


def _new_slots(max_prep: int, max_builders: int) -> ClipSlots:
    return {"prep": threading.BoundedSemaphore(max(1, int(max_prep))),
            "build": threading.BoundedSemaphore(max(1, int(max_builders))), "held": set()}


def make_fresh(batch: str, max_prep: int, max_builders: int) -> None:
    """New limits for a batch, whatever it had: no short holds a slot any more."""
    with _SLOTS_GUARD:
        _SLOTS[batch] = _new_slots(max_prep, max_builders)


def slots_of(batch: str, max_prep: int | None, max_builders: int | None) -> ClipSlots:
    """This batch's two limits. lane2_build makes them fresh before every fan-out (a re-driven batch
    with a new --max-prep / --max-builders gets the new numbers); a run resumed from a checkpoint
    straight into clip_build makes them from the numbers its Send carried."""
    with _SLOTS_GUARD:
        s = _SLOTS.get(batch)
        if s is None:
            s = _SLOTS[batch] = _new_slots(max_prep or PREP_WORKERS_DEFAULT, max_builders or 2)
        return s


def hold_prep(s: ClipSlots, n: int) -> None:
    """Take short `n`'s steps 1-3 slot, unless it holds one already (each of plan, images and
    image_check calls this, so a run resumed into any of them still takes its slot)."""
    with _SLOTS_GUARD:
        if n in s["held"]:
            return
    s["prep"].acquire()
    with _SLOTS_GUARD:
        s["held"].add(n)


def free_prep(s: ClipSlots, n: int) -> None:
    with _SLOTS_GUARD:
        if n not in s["held"]:
            return
        s["held"].discard(n)
    s["prep"].release()
