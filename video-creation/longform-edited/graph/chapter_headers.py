"""chapter_headers.py: reads what the chapter headers of AS-RECORDED.md say of a video.

It is below the stages, because more than one needs it: the music is planned chapter by chapter, and the build puts a pause
at every title card.
"""
import re
from pathlib import Path

import common as C

Chapter = tuple[str, str, float, float, str]   # (id, title, tIn, tOut, header_tail)

CH_HEADER_RE = re.compile(r"^###\s+(CH\s*\d+)\s*[-:]\s*([^(\n]+?)\s*\((\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)\)([^\n]*)", re.M)


def read_chapters(proj: Path) -> list[Chapter]:
    """[(id, title, tIn, tOut, header_tail)] from AS-RECORDED's `### CHn - TITLE (tIn-tOut) ...` headers."""
    ar = C.doc(proj, "as_recorded")
    if not ar.is_file():
        return []
    return [(m.group(1).replace(" ", ""), m.group(2).strip(), float(m.group(3)), float(m.group(4)), m.group(5).strip())
            for m in CH_HEADER_RE.finditer(ar.read_text(encoding="utf-8"))]


def card_titles(proj: Path) -> tuple[list[tuple[float, str]], list[str]]:
    """([(tIn, title)] for every chapter header with `card ON "TITLE"`, [ids of the `card ON` headers with no readable
    title]). An empty title or one not in straight quotes is listed, so card_pauses fails naming the chapter instead
    of crashing (empty, or a curly closing quote) or dropping the card (curly quotes on both sides)."""
    cards: list[tuple[float, str]] = []
    untitled: list[str] = []
    for cid, _, ta, _, tail in read_chapters(proj):
        if re.search(r"card\s+ON\b", tail):
            m = re.search(r'card\s+ON\s*"([^"]+)"', tail)
            if m:
                cards.append((ta, m.group(1)))
            else:
                untitled.append(cid)
    return cards, untitled
