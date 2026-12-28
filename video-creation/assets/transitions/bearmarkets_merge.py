"""bearmarkets_merge.py: puts the five built rows among the catalog's, by id, without touching another row. Cut from
_build-bearmarkets-rows.py (order D3-2), which reads library.json and writes it."""
import json
from collections.abc import Sequence

from transition_types import BuiltRow, Die, ParsedRow

IDS = ("motion-shake-optics-2x-long", "motion-shake-optics-3x-long", "zoom-mirror-punch-in", "scary-pumpkin-fire", "scary-6-normal75")
# a row that isn't in the catalog yet -> the row it goes right after
ANCHORS = {"motion-shake-optics-2x-long": "motion-shake-optics-6x",
           "motion-shake-optics-3x-long": "motion-shake-optics-2x-long",
           "scary-6-normal75": "scary-6"}


def index_for(r: BuiltRow, merged: Sequence[ParsedRow | BuiltRow]) -> int:
    """Where a row that isn't in the catalog yet goes: after its anchor, else after the last row of its category, else
    after the last row."""
    anchor = ANCHORS.get(r["id"])
    idx = next((i for i, x in enumerate(merged) if x["id"] == anchor), None)
    if idx is None:
        idx = max((i for i, x in enumerate(merged) if x["category"] == r["category"]), default=len(merged) - 1)
    return idx + 1


def merge_rows(old: list[ParsedRow], rows: list[BuiltRow]) -> list[ParsedRow | BuiltRow]:
    """The catalog's rows with each built one in its place: where its id is already, else where index_for says."""
    new = {r["id"]: r for r in rows}
    merged: list[ParsedRow | BuiltRow] = []
    placed: set[str] = set()
    for r in old:
        if r["id"] in new:
            merged.append(new[r["id"]])
            placed.add(r["id"])
        else:
            merged.append(r)
    # first build: each new row goes right after its family's last row (gallery + scan order stay grouped)
    for r in rows:
        if r["id"] in placed:
            continue
        merged.insert(index_for(r, merged), r)
        placed.add(r["id"])
    return merged


def others(rows: Sequence[ParsedRow | BuiltRow]) -> dict[str, str]:
    """The rows this build doesn't own, each as text, by id."""
    return {r["id"]: json.dumps(r, sort_keys=True) for r in rows if r["id"] not in IDS}


def check_merged(old: list[ParsedRow], merged: list[ParsedRow | BuiltRow], die: Die) -> None:
    if others(old) != others(merged):
        die("merge would change a row this build does not own")
    if len({r["id"] for r in merged}) != len(merged):
        die("duplicate ids after merge")
