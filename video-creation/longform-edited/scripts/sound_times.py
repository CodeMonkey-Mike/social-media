"""sound_times.py: decides when a sound of the event log starts, on the paused spine. A card's sound waits for the card to
turn: the `rows` that say how long that takes are the transitions of TRANSITION-PLAN.json."""
from __future__ import annotations

from collections.abc import Sequence
from typing import Any, NamedTuple

import sound_rows
from event_log import Block, Tag
from paused_clock import PausedClock
from sound_kinds import EVENT_KINDS

CARD_TURN = 0.37                     # seconds, when the plan gives no card's


def card_turn(rows: Sequence[Any]) -> float:
    """How long a title card takes to turn, by the plan's last card row that has a length."""
    turn = CARD_TURN
    for r in rows:
        if str(r.get("role")) == "card" and r.get("duration_s"):
            turn = float(r["duration_s"])
    return turn


class NotMixed(Exception):
    """A sound row that can't be mixed. Its text says why."""


class Start(NamedTuple):
    t: float
    source_t: float
    placed: str                      # how it got there


def start_of(tag: Tag, block: Block, clock: PausedClock, turn: float) -> Start:
    """The row's own time or its file's, unless its block is a card, its beat pause holds it, or it names a place in a pause."""
    said = sound_rows.file_start(tag.body)
    t_src = block.t if said is None else said
    t_out, placed = clock.sh(t_src), "row time" if said is None else "file start"
    card = clock.card_near(block.t) if "[CARD]" in block.text and said is None else None
    if card is not None:
        t_out, placed = clock.card_start(card) + turn, "card landing"
    # a braam with a `spine pause`: it starts ON the first frame of its beat pause (the voice is silent until it ends)
    beat = clock.beat_near(block.t) if EVENT_KINDS[tag.kind].on_a_beat and "spine pause" in tag.body else None
    if beat is not None:
        t_out, placed = clock.pause_start(beat), "beat pause start"
    inside = sound_rows.in_pause(tag.body)
    if inside:
        ref = block.t if inside.at is None else inside.at
        bp = clock.beat_or_card_near(ref)
        if bp is None:
            raise NotMixed(f"[{tag.kind}] row at {block.t:.1f}s says in-pause but no beat pause sits at {ref:.2f}, NOT mixed")
        t_out, placed = clock.pause_start(bp) + inside.after, f"beat pause +{inside.after:.2f}s"
    return Start(t_out, t_src, placed)
