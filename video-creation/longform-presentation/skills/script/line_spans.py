"""line_spans.py: finds where each script line's words begin and end in the transcript (a part of cue_script.py; script.md, step 6).

The match of a line (script_aligner.py) is only the words he said as written. Here it is extended over the words he said in
place of the ones it misses.
"""
from typing import NamedTuple

from presentation_script_types import AlignHit
from transcript_words import Transcript


class Span(NamedTuple):
    """A line's first / last transcript TOKEN index."""
    first: int
    last: int


def shared_out(said: int, tail: int, head: int) -> tuple[int, int]:
    """`said` words lie between two matches; the line before misses `tail` words at its end, the line after `head` at its start
    -> how many go to each."""
    if said <= 0 or (tail + head) == 0:
        return 0, 0
    if said <= tail + head:
        tail_ext = round(said * tail / (tail + head))
        return tail_ext, said - tail_ext
    return tail, head


def snapped(ft: int, lo: int, hi: int, heard: Transcript) -> int:
    """A line's start, moved from token `ft` onto a sentence start / the widest pause among the tokens `lo` to `hi`."""
    toks, words = heard.toks, heard.words
    cands = [c for c in range(lo, hi + 1) if c == 0 or toks[c][1] != toks[c - 1][1]]

    def gap(c: int) -> float:
        w = toks[c][1]
        return words[w]["start"] - (words[w - 1]["end"] if w else 0.0)

    def sentence_start(c: int) -> bool:
        w = toks[c][1]
        return w == 0 or words[w - 1]["raw"].rstrip()[-1:] in ".?!"
    if cands:
        bestc = max(cands, key=lambda c: gap(c) + (0.25 if sentence_start(c) else 0.0))
        if gap(bestc) >= 0.15 or sentence_start(bestc):
            return bestc
    return ft


def line_spans(hits: list[AlignHit | None], heard: Transcript) -> dict[int, Span]:
    """Each matched line's first / last TOKEN index, extended over the unmatched words at its own head and tail. The key is the
    line's place in the script."""
    found = [(i, r) for i, r in enumerate(hits) if r]
    first: list[int] = []
    last: list[int] = []
    prev_l, k_tail = -1, 0                                   # the matched line before: its last token, the words it misses after it
    for _, r in found:
        tail_ext, head_ext = shared_out(r["ti_f"] - prev_l - 1, k_tail, r["k_head"])
        ft = r["ti_f"] - head_ext
        if head_ext:                                         # snap the start onto a sentence start / the widest pause
            ft = snapped(ft, max(prev_l + 1, ft - 2), r["ti_f"], heard)
        if first:
            last.append(min(prev_l + tail_ext, ft - 1))
        first.append(ft)
        prev_l, k_tail = r["ti_l"], r["k_tail"]
    if found:
        last.append(min(len(heard.toks) - 1, prev_l + k_tail))
    return {i: Span(a, b) for (i, _), a, b in zip(found, first, last)}
