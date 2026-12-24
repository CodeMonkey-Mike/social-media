"""transcript_words.py: the words Mike said, with their times (a part of cue_script.py; script.md, step 6)."""
import json
from pathlib import Path
from typing import NamedTuple

from presentation_script_types import Word


class Said(NamedTuple):
    """A stretch of what he said, with the second its first word starts and the second its last one ends."""
    text: str
    start: float
    end: float


class Transcript(NamedTuple):
    """The final spine's words, and the tokens script_aligner.align() made of them, each with the index of its word."""
    words: list[Word]
    toks: list[tuple[str, int]]

    def said(self, a_tok: int, b_tok: int) -> Said:
        """The words from one token to another."""
        wa, wb = self.toks[a_tok][1], self.toks[b_tok][1]
        return Said("".join(w["raw"] for w in self.words[wa:wb + 1]).strip(), self.words[wa]["start"], self.words[wb]["end"])


def load_words(path: str | Path) -> list[Word]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    segs = data.get("segments", data) if isinstance(data, dict) else data
    words: list[Word] = []
    for seg in segs:
        for w in seg.get("words", []):
            raw = w.get("word", w.get("text", ""))
            if raw.strip():
                words.append({"start": float(w["start"]), "end": float(w["end"]), "raw": raw})
    return words
