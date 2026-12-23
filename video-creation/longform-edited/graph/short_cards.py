"""short_cards.py: small facts about the native-vertical cards of a short (short_graph.s_vertical_cards)."""
from pathlib import Path
from typing import Any


def live_note(png: Path) -> dict[str, str]:
    """{"live": note} when the card's PNG has a `<same name>.live.md` beside it: the card MOVES in the short. The PNG is then only
    its last frame (for visual-qa) and the note names the Remotion component the short comp mounts instead (quantum 2026-12-23:
    the clock chart is on screen for 11.9 s and draws a cliff on his words; one still under it would have stood dead)."""
    note = png.with_name(png.stem + ".live.md")
    return {"live": " ".join(note.read_text(encoding="utf-8").split())} if note.is_file() else {}


def first_of_each(hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The first beat of every card id, in order: a card that shows on two beats is built once."""
    first: dict[str, dict[str, Any]] = {}
    for hit in hits:
        first.setdefault(hit["id"], hit)
    return list(first.values())
