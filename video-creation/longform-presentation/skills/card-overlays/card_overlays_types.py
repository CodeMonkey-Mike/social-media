"""card_overlays_types.py: the dict shapes card_overlays.py and cover_runs.py build (order D1-8, ticket T2, 2026-12-21).

Types only: importing this module runs nothing but definitions. card_overlays.py and cover_runs.py import it for real;
they are run as scripts from this folder, and a script that imports them puts this folder on sys.path first, so this
module is found the same way they are.
"""
from typing import Any, NotRequired, TypedDict

# A rectangle in pixels, {"x", "y", "w", "h"}: a region, a pane's src / dst, a face crop.
Rect = dict[str, int]


class Pane(TypedDict):
    """One rectangle of the recording (`src`, spine pixels) scaled to its place on the new frame (`dst`)."""
    name: str
    src: Rect
    dst: Rect


class Layout(TypedDict):
    """card_overlays.py's OPT-IN "layout" (cover_runs.py --vertical): the frame the recording is re-stacked onto."""
    w: int
    h: int
    bg: NotRequired[str]
    panes: list[Pane]


# One cover run of cover_runs.py's plan (run_frames.plan_runs). Its segments are cues.json's (parsed JSON) with "f0" and
# "frames" added. Both use TypedDict's call form because they have an `in` key, and `in` is a Python keyword.
Run = TypedDict("Run", {"id": str, "in": float, "out": float, "f_in": int, "frames": int, "lines": list[int],
                        "segments": list[dict[str, Any]]})

# The `kind: clip` card cover_runs.py writes into cards.json for one run (cards_spec.run_card).
CardEntry = TypedDict("CardEntry", {"id": str, "in": float, "out": float, "say": str, "kind": str, "src": str,
                                    "cover_cards": list[str], "fade_in": NotRequired[bool],
                                    "fade_out": NotRequired[bool]})
