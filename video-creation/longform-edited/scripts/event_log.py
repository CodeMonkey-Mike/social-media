"""event_log.py: cuts the event log of EDIT-PLAN.md into its blocks, and a block into its sound tags."""
from __future__ import annotations

import re
from collections.abc import Sequence
from typing import NamedTuple

from sound_kinds import EVENT_KINDS

# Every SFX row of the event log, ONE parser (2026-10-17, tao-detailed): an event BLOCK is the timecoded line plus its
# indented continuation lines; each SFX tag in it (IMPACT, RISER, BRAAM, DRONE, ACCENT, DOWNSHIFTER, WHOOSH, TEXTURE,
# longform-edited.md section 7) takes the first .wav/.mp3 after the tag in the block. Start = `file start <t>` if given,
# a [CARD] block's impact lands at card start + the card turn, else the event's own time. `play A-B` trims the file,
# `X s fade-in` / `Y s fade-out` fade it. The old two regexes only read IMPACT/RISER with the file on the SAME line,
# so the card hits (file on a continuation line) and every new SFX type were silently dropped.
KINDS = "|".join(EVENT_KINDS)
EVENT_RE = re.compile(r"^(\d+):(\d{2}\.\d)\s+")
# the body runs to the NEXT SFX tag, not the next "[": a [CARD] row names its impact file after the [TRANSITION] text
TAG_RE = re.compile(r"\[(" + KINDS + r")(?:→IMPACT|->IMPACT)?\](.*?)(?=\[(?:" + KINDS + r")\b|$)")
COUNT_RE = re.compile(r"\[(?:" + KINDS + r")(?:→IMPACT|->IMPACT)?\]")
NO_LAYER_RE = re.compile(r"\[(?:" + KINDS + r")(?:→IMPACT|->IMPACT)?\]\s*layer:\s*none")


class Block(NamedTuple):
    t: float                         # the event's own source second
    text: str                        # its line, with the lines that continue it


class Tag(NamedTuple):
    kind: str
    body: str                        # what the block says up to its next sound tag


def blocks_of(log: str) -> list[Block]:
    blocks: list[Block] = []
    for ln in log.split("\n"):
        e = EVENT_RE.match(ln)
        if e:
            blocks.append(Block(int(e.group(1)) * 60 + float(e.group(2)), ln))
        elif blocks and ln.startswith(" ") and ln.strip():
            # a filename wrapped at its hyphen ("downshifter-slow-" / "downlifter-3.wav") rejoins WITHOUT a space
            t, text = blocks[-1]
            blocks[-1] = Block(t, text + ("" if text.endswith("-") else " ") + ln.strip())
    return blocks


def tags_in(block: Block) -> list[Tag]:
    return [Tag(m.group(1), m.group(2)) for m in TAG_RE.finditer(block.text)]


def check_line(blocks: Sequence[Block], placed: int) -> str:
    """The SFX-CHECK line: how many tags the log has, and how many of them are heard."""
    # NEVER A SILENT DROP (growth-scale-up 2026-10-28: a stray BACKSPACE byte in tag_re, where a word boundary was meant,
    # swallowed every second sound on an event line, 7 of 85 on that video): count the tags with an independent pattern
    # and say so when placed + `layer: none` rows fall short of it
    n_tags = sum(len(COUNT_RE.findall(block.text)) for block in blocks)
    n_none = sum(len(NO_LAYER_RE.findall(block.text)) for block in blocks)
    return (f"SFX-CHECK tags={n_tags} placed={placed} layer_none={n_none}"
            + ("" if placed + n_none >= n_tags else f"  WARN {n_tags - n_none - placed} SFX row(s) NOT mixed (see the warn lines above)"))
