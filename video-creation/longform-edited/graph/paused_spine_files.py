"""paused_spine_files.py: names the files a paused spine is written to: the letters after the final spine's own (comp-build.md §13a)."""
import re
from pathlib import Path
from typing import NamedTuple

from planned_pauses import PlannedPauses


class BakeFiles(NamedTuple):
    """Where the bakers write."""
    cards: Path           # the film with the title cards and the beat pauses
    cards_sidecar: Path   # its sidecar, which the clip baker reads
    final: Path           # the film with every pause


def _next_letter(spine: Path, scope: str) -> str:
    letter = re.search(rf"^{re.escape(scope)}\.([a-z])\.", spine.name)
    return chr(ord(letter.group(1)) + 1) if letter else "g"


def paused_file(spine: Path, scope: str) -> Path:
    """The paused spine of a video that needs one film."""
    return spine.with_name(f"{scope}.{_next_letter(spine, scope)}.paused.mp4")


def bake_files(spine: Path, scope: str, planned: PlannedPauses) -> BakeFiles:
    """A video with title cards has a film for them, and one a letter further for its clips. Without a card, both bakers write the
    same film."""
    nxt = _next_letter(spine, scope)
    cards = paused_file(spine, scope)   # the cards-only bake
    baked_first = planned.cards or planned.beats
    return BakeFiles(
        cards=cards, cards_sidecar=cards.with_suffix(".json") if baked_first else spine.with_name(f"{scope}.{nxt}.cards.json"),
        final=spine.with_name(f"{scope}.{chr(ord(nxt) + 1)}.paused.mp4") if (planned.cards and planned.inserts) else cards)
