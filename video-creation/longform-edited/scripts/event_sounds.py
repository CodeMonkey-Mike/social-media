"""event_sounds.py: turns the sound rows of the event log into the sounds of the mix. A row that can't be mixed is said, never
dropped in silence."""
from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import sound_rows
from drone_seat import DroneSeat
from event_log import Block, Tag, tags_in
from mix_types import EventSound
from paused_clock import PausedClock
from sound_files import find_by_id, find_sfx
from sound_kinds import EVENT_KINDS
from sound_times import NotMixed, start_of


def _file_of(tag: Tag, t_row: float) -> Path:
    fname = sound_rows.file_name(tag.body)
    if fname:
        path = find_sfx(fname)
        if not path:
            raise NotMixed(f"SFX file not found in assets/sfx: {fname}")
        return path
    # an ID-ONLY row (`[WHOOSH] swoosh-4 (kinetic-text, neutral)`; growth-scale-up 2026-10-28: 84 of 85 kinetic-text
    # sounds were silently dropped this way): resolve the id against assets/sfx, and never drop a row without saying so
    sid = sound_rows.sound_id(tag.body)
    path = find_by_id(sid) if sid else None
    if not path:
        raise NotMixed(f"[{tag.kind}] row at {t_row:.1f}s names no SFX file and no catalog id, NOT mixed: {tag.body.strip()[:60]}")
    return path


def _sound(tag: Tag, block: Block, clock: PausedClock, card_turn: float, sfx_db: float, seat: DroneSeat) -> EventSound:
    path = _file_of(tag, block.t)
    start = start_of(tag, block, clock, card_turn)
    kind = EVENT_KINDS[tag.kind]
    said_db = sound_rows.mix_gain(tag.body)
    row: EventSound = {"kind": tag.kind, "file": str(path), "t": round(start.t, 3), "source_t": start.source_t,
                       "gain_db": sfx_db if said_db is None else said_db, "placed": start.placed}
    play = sound_rows.played_part(tag.body, kind.ends_on_its_peak)
    fi, fo = sound_rows.fade_in(tag.body), sound_rows.fade_out(tag.body)
    if play:
        row["play"] = play
    if fi is not None:
        row["fade_in"] = fi
    if fo is not None:
        row["fade_out"] = fo
    if kind.seated:
        row["gain_db"] = seat.gain_db(path)
    return row


def event_sounds(blocks: Sequence[Block], clock: PausedClock, card_turn: float, sfx_db: float, seat: DroneSeat) -> list[EventSound]:
    """Every sound of the log that can be mixed, in the order of the log."""
    sfx: list[EventSound] = []
    for block in blocks:
        for tag in tags_in(block):
            if sound_rows.wants_no_sound(tag.body):
                continue
            try:
                sfx.append(_sound(tag, block, clock, card_turn, sfx_db, seat))
            except NotMixed as why:
                print(f"  warn  {why}")
    return sfx
