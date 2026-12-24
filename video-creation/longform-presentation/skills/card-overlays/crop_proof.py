"""crop_proof.py: the proof pictures of the rectangles taken from the recording: a real frame of it with the rectangles drawn
on it, beside the frame of the finished cut they make. A part of cover_runs.py's QA: Mike opens them before a cut is
delivered. `stem` is where the pictures go: <project>/_qa/<the cut's name>, without the last part of a picture's name.
Types: the checker's environment has no Pillow, so a picture is typed Any."""
from collections.abc import Callable
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from cards_sheet import Tile, face_tile
from card_overlays_types import Layout, Rect
from video_frames import frame_at
from video_probe import frame_size

LEFT_W, GAP = 960, 12             # px: the recording's width in a proof, and the black between the two frames


# ── one proof ────────────────────────────────────────────────────────────────────────────────────────────────────────
def _pair(spine: Path, final: Path, t: float, spine_size: tuple[int, int], final_size: tuple[int, int]) -> tuple[Any, Any] | None:
    """The recording's frame at t seconds and the finished cut's, equally high. None when either can't be read."""
    ph = round(LEFT_W * spine_size[1] / spine_size[0])
    src = frame_at(spine, t, LEFT_W, ph)
    got = frame_at(final, t, round(ph * final_size[0] / final_size[1]), ph)
    return None if src is None or got is None else (src, got)


def _rectangle(d: Any, r: Rect, k: float, colour: str) -> None:
    """A rectangle in spine pixels, drawn on a frame of the recording that is k times its size."""
    d.rectangle([r["x"] * k, r["y"] * k, (r["x"] + r["w"]) * k - 1, (r["y"] + r["h"]) * k - 1], outline=colour, width=3)


def _beside(src: Any, got: Any, draw: Callable[[Any], None]) -> Any:
    """The two frames side by side, with `draw`'s marks on the recording's."""
    left = Image.fromarray(src)
    draw(ImageDraw.Draw(left))
    proof = Image.new("RGB", (LEFT_W + got.shape[1] + GAP, src.shape[0]), "black")
    proof.paste(left, (0, 0))
    proof.paste(Image.fromarray(got), (LEFT_W + GAP, 0))
    return proof


def _stacked(proofs: list[Any]) -> Any:
    """Several proofs in one picture, one under the other."""
    picture = Image.new("RGB", (max(r.width for r in proofs), sum(r.height for r in proofs)), "black")
    y = 0
    for r in proofs:
        picture.paste(r, (0, y))
        y += r.height
    return picture


# ── the pictures ─────────────────────────────────────────────────────────────────────────────────────────────────────
def save_layout_proof(spine: Path, final: Path, t: float, layout: Layout, stem: Path) -> None:
    """The vertical cut: the slide's and the webcam's rectangle, each with its name. No picture when a frame can't be read."""
    spine_size = frame_size(spine)
    k = LEFT_W / spine_size[0]
    pair = _pair(spine, final, t, spine_size, (layout["w"], layout["h"]))
    if pair is None:
        return

    def draw(d: Any) -> None:
        for p, colour in zip(layout["panes"], ("lime", "yellow", "cyan")):
            _rectangle(d, p["src"], k, colour)
            d.text((p["src"]["x"] * k + 8, p["src"]["y"] * k + 6), p["name"], fill=colour)
    dst = Path(f"{stem}-layout-proof.png")
    _beside(*pair, draw).save(dst)
    print(f"layout proof -> {dst} (the rectangles on the recording at {t:.2f} s, and the vertical frame they make)")


def _face_marks(k: float, crop: Rect | None, words: str) -> Callable[[Any], None]:
    def draw(d: Any) -> None:
        if crop:
            _rectangle(d, crop, k, "lime")
        d.text((8, 6), words, fill="yellow")
    return draw


def save_face_proof(spine: Path, final: Path, windows: list[list[float]], crop: Rect | None, final_size: tuple[int, int], stem: Path,
                    draw_tile: Callable[[Tile], Any]) -> list[Any]:
    """The face scenes: the measured crop on each, one under the other -> the contact sheet's tile of each, drawn with
    `draw_tile`. A scene that can't be read has neither."""
    spine_size = frame_size(spine)
    proofs: list[Any] = []
    tiles: list[Any] = []
    for n, (a, b) in enumerate(windows, 1):
        t = (a + b) / 2
        pair = _pair(spine, final, t, spine_size, final_size)
        if pair is None:
            continue
        proofs.append(_beside(*pair, _face_marks(LEFT_W / spine_size[0], crop, f"face {n}: {a:.2f}-{b:.2f} s")))
        tiles.append(draw_tile(face_tile(n, t)))
    if proofs:
        dst = Path(f"{stem}-face-proof.png")
        _stacked(proofs).save(dst)
        print(f"face proof -> {dst} (the crop on the recording, and the frame it makes, per face window)")
    return tiles
