"""adlibs.py: finds what Mike said that is in no script line (a part of cue_script.py; script.md, step 6).

An ad-lib inherits the scene of the line before it: the card on screen stays up; under a screen-share line the recording keeps
playing.
"""
from cue_labels import card_label
from line_spans import Span
from presentation_script_types import Adlib, ScriptLine
from transcript_words import Transcript

ADLIB_MIN = 4         # transcript words no line covers, before it is reported as an ad-lib
# What is on screen during an ad-lib, by the tag of the line before it. A new kind of line is a new row.
ON_SCREEN: dict[str | None, str] = {"COVER": "stays on {card}", "FACE": "face scene, centred", "SCREENSHARE": "screen share, as filmed"}


def scene_after(line: ScriptLine | None) -> str:
    if line is None:
        return "as filmed (before the first line)"
    return ON_SCREEN[line["tag"]].format(card=card_label(line["card"], line["state"]))


def between_lines(lines: list[ScriptLine], spans: dict[int, Span], n_toks: int) -> list[tuple[int, int, ScriptLine | None]]:
    """The tokens in no line's span: (first, last, the line before them). None at all when he said no line."""
    if not spans:
        return []
    before: list[tuple[int, ScriptLine | None]] = [(-1, None), *((s.last, lines[i]) for i, s in spans.items())]
    nexts = [*(s.first for s in spans.values()), n_toks]
    return [(last + 1, nxt - 1, line) for (last, line), nxt in zip(before, nexts)]


def long_enough(a_tok: int, b_tok: int, heard: Transcript) -> bool:
    """Counted in tokens, then in words: "state-of-the-art" is four tokens and one word."""
    return b_tok - a_tok + 1 >= ADLIB_MIN and heard.toks[b_tok][1] - heard.toks[a_tok][1] + 1 >= ADLIB_MIN


def find_adlibs(lines: list[ScriptLine], spans: dict[int, Span], heard: Transcript) -> list[Adlib]:
    found: list[Adlib] = []
    for a_tok, b_tok, after in between_lines(lines, spans, len(heard.toks)):
        if long_enough(a_tok, b_tok, heard):
            text, t0, t1 = heard.said(a_tok, b_tok)
            found.append({"after_line": None if after is None else after["n"], "tIn": round(t0, 3), "tOut": round(t1, 3), "text": text,
                          "scene": scene_after(after)})
    return found
