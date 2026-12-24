"""line_windows.py: gives each script line its window on the spine (a part of cue_script.py; script.md, step 6).

A line's window starts in the pause before its first word and runs to the next line's window, so the windows are contiguous.
A pin moves a start, and the clips spliced into the spine move the two around them. A line is named by its place in the script.
"""
from typing import Any, NamedTuple

from line_spans import Span
from presentation_script_types import ScriptLine
from transcript_words import Transcript

LEAD = 0.3            # s: a window may start this much before its first word (inside the pause)


class Window(NamedTuple):
    start: float
    end: float


def first_starts(lines: list[ScriptLine], spans: dict[int, Span], heard: Transcript) -> dict[int, float]:
    """Where the window of each line he said starts: up to LEAD before its first word, never before the previous word ends."""
    t_in: dict[int, float] = {}
    for pos, (i, span) in enumerate(spans.items()):
        fw = heard.toks[span.first][1]
        ws = heard.words[fw]["start"]
        prev_end = heard.words[fw - 1]["end"] if fw else 0.0
        t = min(ws, max(prev_end, ws - LEAD))
        if pos == 0 and lines[i]["tag"] == "COVER" and span.first <= 2:
            t = 0.0                                          # the video opens on a cover: cover it from the first frame
        t_in[i] = round(max(0.0, t), 3)
    return t_in


def pinned(t_in: dict[int, float], lines: list[ScriptLine], pins: dict[str, float]) -> dict[int, float]:
    """The starts with the pinned ones in their place: a pinned window start always wins (cue-pins.json)."""
    by_n = {e["n"]: i for i, e in enumerate(lines)}
    return t_in | {by_n[int(n)]: round(float(t), 3) for n, t in pins.items() if int(n) in by_n}


def around_clips(t_in: dict[int, float], lines: list[ScriptLine],
                 clips: list[dict[str, Any]]) -> tuple[dict[int, float], dict[int, tuple[float, float]]]:
    """`[INSERT]` clips: the line BEFORE the clips ends where they start, the line AFTER starts where they end; between
    them the spine's own picture is the clips (no cover, no scene of his) -> (the starts, the cuts)."""
    t_in = dict(t_in)
    cut_after: dict[int, tuple[float, float]] = {}           # script line n -> (at, dur): the set-up line's window ends at `at`
    for ins in clips:
        cut_after[ins["after_line"]] = (ins["at"], ins["dur"])
        nxt = next((j for j, e in enumerate(lines) if e["n"] > ins["line"] and j in t_in), None)
        if nxt is not None:
            t_in[nxt] = round(ins["at"] + ins["dur"], 3)
    return t_in, cut_after


def windows(t_in: dict[int, float], lines: list[ScriptLine], cut_after: dict[int, tuple[float, float]], dur: float) -> dict[int, Window]:
    """Each start with its end, in the script's order: the next line's start, the end of the spine, or the clips."""
    order = sorted(t_in)
    ends = [*(t_in[i] for i in order[1:]), round(dur, 3)]
    return {i: Window(t_in[i], round(cut_after[lines[i]["n"]][0], 3) if lines[i]["n"] in cut_after else end)
            for i, end in zip(order, ends)}
