"""card_files.py: which file a card window shows. A part of cover_runs.py.

What a card IS, its `kind` in cues.json, is looked up in tables of handlers (`by_kind`), never asked in an `if`: its file's
name here, what can be wrong with it in cover_check.py, how it is shown in run_clip.py. A new kind is a row in each."""
from collections.abc import Callable
from pathlib import Path
from typing import Any


def by_kind[T](table: dict[str, T], seg: dict[str, Any], still: T) -> T:
    """The table's handler for this card's kind. A kind with no row of its own (card, chart-still) is a still."""
    return table.get(str(seg.get("kind")), still)


def label(seg: dict[str, Any]) -> str:
    return seg["card"] + (f".{seg['state']}" if seg.get("state") else "")


def _still(seg: dict[str, Any]) -> str:
    return f"{seg['card']}-{seg['state']}.png" if seg.get("state") else f"{seg['card']}.png"


def _page(seg: dict[str, Any]) -> str:
    return f"{seg['card']}.html"


def _beat(seg: dict[str, Any]) -> str:
    """A beat already rendered (Remotion, chunked_render.py --no-audio) at the full frame (2026-11-25)."""
    return f"{seg['card']}.mp4"


FILE_NAMES: dict[str, Callable[[dict[str, Any]], str]] = {"animated-chart": _page, "whiteboard": _beat}


def file_name(seg: dict[str, Any]) -> str:
    return by_kind(FILE_NAMES, seg, _still)(seg)


def card_file(dirs: list[Path], seg: dict[str, Any]) -> Path | None:
    """The card's file in the first folder that has it."""
    name = file_name(seg)
    for d in dirs:
        if (d / name).is_file():
            return d / name
    return None
