"""vertical_frame.py: the 1080x1920 frame of a screen-share scene in the vertical cut (`cover_runs.py --vertical`): which two
rectangles of the recording it is made of, and where each goes. A part of cover_runs.py; card_overlays.py renders it
(its "layout"). script.md "The extras", Mike 2026-11-15."""
import sys
from typing import Any

from card_overlays_types import Layout, Pane, Rect

VERT_W, VERT_H = 1080, 1920
# the screen-share layout of a standard recording, in spine pixels (measured on binance, 1920x1080; card-overlays.md
# "The layout"): the deck area, and the webcam under the membership box in the right column. Re-measure on a new OBS
# layout and pass --deck-rect / --cam-rect; the layout proof in the QA step shows both rectangles on a real frame.
DECK_RECT = {"x": 0, "y": 0, "w": 1464, "h": 1080}
CAM_RECT = {"x": 1466, "y": 400, "w": 454, "h": 680}
VERT_TOP, VERT_GAP, VERT_BOTTOM = 60, 24, 40     # px: above the slide, between the slide and the webcam, under the webcam
CAM_MAX_UP = 1.5                  # the webcam is small in the recording: never enlarge it past this (it goes soft)
VERT_BG = "0x0a0c10"              # the deck's --bg-deep


def _even(v: float) -> int:
    return int(round(v)) // 2 * 2


def stacked_panes(deck: Rect, cam: Rect | None) -> list[Pane]:
    """The vertical frame of a SCREEN-SHARE scene: the slide area across the top at full width, the webcam centred
    under it (as large as the room left allows, never past CAM_MAX_UP). cam None = the slide area alone."""
    dh = _even(deck["h"] * VERT_W / deck["w"])
    panes: list[Pane] = [{"name": "deck", "src": deck, "dst": {"x": 0, "y": VERT_TOP, "w": VERT_W, "h": dh}}]
    if cam:
        avail = VERT_H - VERT_TOP - dh - VERT_GAP - VERT_BOTTOM
        sc = min(avail / cam["h"], VERT_W / cam["w"], CAM_MAX_UP)
        cw, ch = _even(cam["w"] * sc), _even(cam["h"] * sc)
        panes.append({"name": "webcam", "src": cam, "dst": {"x": _even((VERT_W - cw) / 2), "y": VERT_TOP + dh + VERT_GAP, "w": cw, "h": ch}})
    return panes


def _rect(text: str) -> Rect:
    try:
        x, y, w, h = (int(v) for v in text.replace(" ", "").split(","))
    except ValueError:
        sys.exit(f"a rectangle is x,y,w,h in spine pixels, got '{text}'")
    return {"x": x, "y": y, "w": w, "h": h}


def source_rects(deck_rect: str | None, cam_rect: str | None, saved: dict[str, Any]) -> tuple[Rect, Rect | None]:
    """The deck and the webcam in the recording: the rectangles given on the command line, else the ones in the layout
    already saved in cards-v.json, else the standard recording layout. A layout saved without a webcam stays without."""
    prev = {p["name"]: p["src"] for p in saved.get("panes", [])}
    deck = _rect(deck_rect) if deck_rect else prev.get("deck") or dict(DECK_RECT)
    if cam_rect:
        cam = None if cam_rect.strip().lower() == "none" else _rect(cam_rect)
    else:
        cam = prev.get("webcam") if saved else dict(CAM_RECT)
    return deck, cam


def _fits(r: Rect, sw: int, sh: int) -> bool:
    return 0 <= r["x"] and 0 <= r["y"] and r["x"] + r["w"] <= sw and r["y"] + r["h"] <= sh and r["w"] > 0 and r["h"] > 0


def stacked_layout(deck: Rect, cam: Rect | None, spine_size: tuple[int, int], bg: str) -> Layout:
    """card_overlays.py's "layout" for these two rectangles. One that is not inside the recording stops the run."""
    sw, sh = spine_size
    for name, r in (("deck", deck), ("webcam", cam)):
        if r and not _fits(r, sw, sh):
            sys.exit(f"the {name} rectangle {r} does not fit the {sw}x{sh} spine")
    return {"w": VERT_W, "h": VERT_H, "bg": bg, "panes": stacked_panes(deck, cam)}
