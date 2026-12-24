"""cards_sheet.py: the contact sheet of a finished cut, one small frame of it per scene with its name on it. A part of
cover_runs.py's QA. Types: the checker's environment has no Pillow, so a picture is typed Any."""
from pathlib import Path
from typing import Any, NamedTuple

from PIL import Image, ImageDraw

from card_files import label
from card_overlays_types import Run
from video_frames import frame_at


class Tile(NamedTuple):
    """The frame to show and the words on it."""
    t: float
    words: str
    colour: str


# ── which frames ─────────────────────────────────────────────────────────────────────────────────────────────────────
def card_tiles(plan: list[Run], fps: int) -> list[Tile]:
    """The middle of every card window."""
    tiles: list[Tile] = []
    for run in plan:
        for s in run["segments"]:
            t = (run["f_in"] + s["f0"] + s["frames"] / 2) / fps
            tiles.append(Tile(t, f"{run['id']} {label(s)} {t:.2f}s", "white"))
    return tiles


def share_tiles(lines: list[dict[str, Any]]) -> list[Tile]:
    """The middle of every `[SCREENSHARE]` line he said: the vertical cut re-stacks them, the 16:9 ships them as filmed."""
    middles = [(r["n"], (r["tIn"] + r["tOut"]) / 2) for r in lines if r["tag"] == "SCREENSHARE" and r["status"] != "MISSING"]
    return [Tile(t, f"screen-share L{n} {t:.2f}s", "yellow") for n, t in middles]


def insert_tiles(inserts: list[dict[str, Any]]) -> list[Tile]:
    """The middle of every spliced clip."""
    middles = [(ins["id"], k, c["start"] + c["dur"] / 2) for ins in inserts for k, c in enumerate(ins["clips"], 1)]
    return [Tile(t, f"{name} clip {k} {t:.2f}s", "orange") for name, k, t in middles]


def face_tile(k: int, t: float) -> Tile:
    return Tile(t, f"face {k} {t:.2f}s", "lime")


# ── the pictures ─────────────────────────────────────────────────────────────────────────────────────────────────────
def draw_tile(video: Path, size: tuple[int, int], tile: Tile) -> Any:
    """The tile's frame, black when it can't be read."""
    fr = frame_at(video, tile.t, *size)
    im = Image.fromarray(fr) if fr is not None else Image.new("RGB", size, "black")
    ImageDraw.Draw(im).text((6, 4), tile.words, fill=tile.colour)
    return im


def _sheet(tiles: list[Any], size: tuple[int, int], cols: int) -> Any:
    """The tiles in reading order, `cols` in a row."""
    tw, th = size
    picture = Image.new("RGB", (tw * cols, th * ((len(tiles) + cols - 1) // cols)), "black")
    for i, im in enumerate(tiles):
        picture.paste(im, ((i % cols) * tw, (i // cols) * th))
    return picture


def save_sheet(cards: list[Any], scenes: list[Any], size: tuple[int, int], cols: int, dst: Path) -> None:
    """The card windows' tiles, then the other scenes'."""
    _sheet([*cards, *scenes], size, cols).save(dst)
    print(f"qa sheet -> {dst} ({len(cards)} card window(s)" + (f" + {len(scenes)} screen-share / face scene(s)" if scenes else "") + ")")
