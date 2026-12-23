"""quantum_examples.py: the WORKED RECIPES of the first set of thumbnail concepts (quantum, 2026-12-23).

Twelve concepts, one function each: copy the function that is closest to the thumbnail you need, point it at a new
picture and change the words. The pictures (art/), the wall textures (walls/) and the outputs live in
video-creation/assets/thumbnail-concepts/quantum-2026-12/; the catalog row of each concept is in library.json there.

    python video-creation/skills/thumbnail-concepts/scripts/quantum_examples.py            # rebuild all twelve
    python video-creation/skills/thumbnail-concepts/scripts/quantum_examples.py 6 12       # only these
    python .../quantum_examples.py --library <another thumbnail-concepts folder> --out <folder>

 1 to 3   LIGHT: an ink drawing on white paper, a serif headline in ink and Bitcoin orange
 4, 11    the words are PART of the drawing (a marker whiteboard, a case-file card): the picture is only fitted
 5, 7     BOARD looks: metal plates, a lit plate, the brass flip counter, on the video's own wall textures
 6, 10    the DARK WHITEBOARD: neon outline cards or flat glowing shapes on black, heavy sans capitals
 8, 9     a REAL diagram or chart still of the video under its own card title (no generated picture)
 12       a picture that fills the frame, with a justified kinetic-text block in two corners (the winner)
"""
from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import concept_kit as k  # noqa: E402

LIBRARY = Path(__file__).resolve().parents[3] / "assets" / "thumbnail-concepts"
SET = "quantum-2026-12"
TAG = "DETAILED EXPLANATION"
INK: k.Rgb = (18, 22, 28)
ORANGE: k.Rgb = (244, 136, 20)
WHITE: k.Rgb = (255, 255, 255)
Line = tuple[str, k.Rgb, k.Face, int]          # words, colour, face, height of the capitals


def art(folder: Path, name: str) -> Any:
    return Image.open(folder / "art" / f"{name}.png").convert("RGB")


# ---------- LIGHT: ink on white paper ----------

def ink_tag(canvas: Any, text: str, y_top: int = 22) -> None:
    """The small tag at the top centre of a light concept: white spaced capitals in an ink pill."""
    font = k.fit_font(k.GEORGIA_BOLD, "H", 2000, 30)
    total, cap = k.spaced_width(text, font, 9), k.cap_height(font)
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([(k.W - total) / 2 - 34, y_top, (k.W + total) / 2 + 34, y_top + cap + 34], radius=10, fill=INK)
    k.spaced_text(d, ((k.W - total) / 2, y_top + 17), text, font, WHITE, 9)


def light_concept(drawing: Any, placing: tuple[int, int, int, int], lines: Sequence[Line], top: int, gap: int) -> Any:
    """White paper, the drawing multiplied in at (width, x, y, clip_top), the tag, then the headline lines."""
    width, x, y, clip_top = placing
    canvas = k.multiply_art(Image.new("RGB", (k.W, k.H), WHITE), drawing, width, x, y, clip_top)
    ink_tag(canvas, TAG)
    y_line = top
    for text, colour, face, cap_h in lines:
        canvas, baseline = k.centred_line(canvas, text, face, cap_h, y_line, colour)
        y_line = baseline + gap
    return canvas


def c1_safecracker(s: Path) -> Any:
    lines: list[Line] = [("THE QUANTUM COMPUTER", INK, k.BODONI_CONDENSED, 150), ("BITCOIN THREAT", ORANGE, k.BODONI_CONDENSED, 176)]
    return light_concept(art(s, "light-1-safecracker"), (1280, 320, 363, 454), lines, 104, 22)


def c2_stopwatch(s: Path) -> Any:
    lines: list[Line] = [("21 SECONDS", INK, k.BODONI_BLACK, 160), ("ON PAPER", ORANGE, k.BODONI_BLACK, 160)]
    return light_concept(art(s, "light-2-stopwatch"), (1432, 244, 284, 0), lines, 104, 24)


def c3_sitting_ducks(s: Path) -> Any:
    lines: list[Line] = [("6.8 MILLION", INK, k.BODONI_BLACK, 150), ("SITTING DUCKS", ORANGE, k.BODONI_BLACK, 150)]
    return light_concept(art(s, "light-3-sitting-ducks"), (2000, -40, 124, 0), lines, 100, 24)


def c4_whiteboard(s: Path) -> Any:
    return k.cover(art(s, "light-4-whiteboard"))


# ---------- BOARD looks: plates on the video's walls ----------

def c5_blue_steel(s: Path) -> Any:
    c = k.wall("#0b0f14", s / "walls" / "wall-b1.png", 1.6)
    c = k.light_pool(c, "#2c6fb3", 960, 800, 900, 380, 0.26)
    c = k.light_pool(c, "#6f63b8", 1760, 120, 420, 260, 0.10)
    c = k.fit_content(c, art(s, "dark-5-blue-steel"), (250, 540, 1670, 1064), solid=True)
    y = k.place_centred(c, k.metal_plate(TAG, k.SAIRA, 26, k.SILVER, "#17202a", seed=5, tracking=4), 26)
    y = k.place_centred(c, k.metal_plate("THE QUANTUM COMPUTER", k.SAIRA, 104, k.SILVER, "#17202a", seed=7), y + 18)
    k.place_centred(c, k.lit_plate("BITCOIN THREAT", k.SAIRA, 124, "#7fb4e6", [(0, "#16324a"), (1, "#0d2032")], "#d9efff"), y + 22)
    return c


def c7_brass_counter(s: Path) -> Any:
    c = k.wall("#090807", s / "walls" / "wall-b2.png", 1.6)
    c = k.light_pool(c, "#c8700f", 1500, 540, 560, 500, 0.30)
    c = k.fit_content(c, art(s, "dark-7-brass"), (1120, 50, 1900, 1030), align_y=0.5)
    cx = 590
    y = k.place_centred(c, k.metal_plate(TAG, k.ARCHIVO, 24, k.BRASS, "#2b1b06", "#8a6420", seed=9, tracking=4), 236, cx)
    y = k.place_centred(c, k.flip_counter("21", "SECONDS", k.ARCHIVO, 118), y + 44, cx)
    k.place_centred(c, k.lit_plate("ON PAPER", k.ARCHIVO, 104, "#f7931a", [(0, "#3a1f04"), (1, "#1c0e02")], "#ffe2b8"), y + 52, cx)
    return c


# ---------- the DARK WHITEBOARD ----------

def dark_whiteboard(drawing: Any, box: tuple[int, int, int, int], lines: Sequence[tuple[str, int]], accent_hex: str,
                    glow_hex: str, pool: tuple[str, float, float, float, float, float], pill_edge: str) -> Any:
    """Black, one soft pool of light, the drawing in its box, a pill tag, line 1 white and line 2 in the accent."""
    c = k.light_pool(k.wall("#040405"), *pool)
    c = k.fit_content(c, drawing, box)
    k.place_centred(c, k.pill(TAG, k.MONT, 22, pill_edge, "#ffffff", glow=pill_edge != "#ffffff"), 26)
    (text1, cap1), (text2, cap2) = lines
    c, baseline = k.centred_line(c, text1, k.MONT, cap1, 116, WHITE)
    c, _ = k.centred_line(c, text2, k.MONT, cap2, baseline + 30, k.rgb(accent_hex), k.rgb(glow_hex))
    return c


def c6_neon_whiteboard(s: Path) -> Any:
    lines = [("THE QUANTUM COMPUTER", 96), ("BITCOIN THREAT", 120)]
    pool = ("#2a2a36", 960.0, 560.0, 1000.0, 520.0, 0.45)
    return dark_whiteboard(art(s, "dark-6-neon-whiteboard"), (40, 430, 1880, 1052), lines, "#FFD60A", "#a07800", pool, "#ffffff")


def c10_pond(s: Path) -> Any:
    lines = [("6.8 MILLION", 122), ("SITTING DUCKS", 122)]
    pool = ("#0e6660", 960.0, 930.0, 1100.0, 360.0, 0.42)
    return dark_whiteboard(art(s, "dark-10-pond"), (56, 452, 1864, 1062), lines, "#2fd3b5", "#0e7a6c", pool, "#2fd3b5")


# ---------- a REAL diagram or chart of the video under its card title ----------

def card_headline(c: Any, line1: str, line2: str, accent_hex: str, cap_h: int = 104, x: int = 72) -> Any:
    """The video's diagram-card title: a small grey kicker, a serif title in white then one accent, a short rule."""
    accent = k.rgb(accent_hex)
    k.spaced_text(ImageDraw.Draw(c), (x + 4, 50), TAG, k.fit_font(k.DMSANS, "H", 9999, 24), k.rgb("#8b90a6"), 7)
    f1 = k.fit_font(k.PLAYFAIR, line1, 1780, cap_h, sample="T")
    c = k.glow_text(c, (x, 108), line1, f1, WHITE)
    f2 = k.fit_font(k.PLAYFAIR, line2, 1780, cap_h, sample="T")
    top2 = 108 + k.cap_height(f1, "T") + round(cap_h * 0.42)
    drop = k.ink_box(f2, line2)[1] - k.ink_box(f2, "T")[1]          # a line that starts with a short letter sits lower
    c = k.glow_text(c, (x, top2 + drop), line2, f2, accent, accent, 26, 0.55)
    ImageDraw.Draw(c).rounded_rectangle([x + 4, top2 + cap_h + 30, x + 124, top2 + cap_h + 37], radius=3, fill=accent)
    return c


def c8_pipeline(s: Path) -> Any:
    still = art(s, "video-pipeline-diagram")                       # 3840x2160, the video's own diagram
    c = k.light_pool(k.edge_background(still), "#7a2fd0", 1700, 60, 700, 420, 0.22)
    c = k.feathered_crop(c, still, (60, 468, 3780, 1770), 1880, 20, 418)
    return card_headline(c, "The quantum computer", "Bitcoin threat", "#b46cff")


def c9_cliff(s: Path) -> Any:
    still = art(s, "video-cliff-chart")                            # 1920x1080, the video's own chart
    crop, width, x, y = (20, 226, 1880, 852), 1860, 30, 432        # the chart without its title and its row of dials
    c = k.light_pool(k.edge_background(still), "#b06a00", 1650, 80, 700, 420, 0.20)
    c = k.feathered_crop(c, still, crop, width, x, y)
    c = card_headline(c, "From trillions of years", "to seconds", "#ffb020")
    scale = width / (crop[2] - crop[0])
    px, py = x + (1645 - crop[0]) * scale, y + (772 - crop[1]) * scale          # the chart's last point
    font, text, amber = k.fit_font(k.DMSANS, "H", 9999, 27), "21 SECONDS, ON PAPER", k.rgb("#ffb020")
    right, bottom = min(k.W - 40, px + 70), py - 78
    box = [right - round(k.spaced_width(text, font, 3)) - 44, bottom - 61, right, bottom]
    d = ImageDraw.Draw(c)
    d.line([px, bottom, px, py - 20], fill=amber, width=3)                      # the leader down to the point
    d.rounded_rectangle(box, radius=8, fill=amber)
    k.spaced_text(d, (box[0] + 22, box[1] + 17), text, font, k.rgb("#1a1206"), 3)
    return c


def c11_case_file(s: Path) -> Any:
    return k.cover(art(s, "dark-11-case-file"))


# ---------- a picture that fills the frame, kinetic text in two corners ----------

def justified(c: Any, lines: Sequence[str], face: k.Face, box: tuple[int, int, int], colour: k.Rgb, right: bool = False) -> Any:
    """Stack lines so that each one fills the width x0..x1 from y0 down (box = x0, y0, x1), on a soft dark halo."""
    x0, y, x1 = box
    for text in lines:
        font = k.fit_font(face, text, x1 - x0, 400)
        x = x1 - k.line_width(font, text) if right else x0
        ix0, iy0, _, iy1 = k.ink_box(font, text)
        halo = Image.new("L", c.size, 0)
        ImageDraw.Draw(halo).text((x - ix0, y - iy0), text, fill=216, font=font, stroke_width=10)
        c.paste((0, 0, 0), (0, 0), halo.filter(ImageFilter.GaussianBlur(14)))
        c = k.glow_text(c, (x, y), text, font, colour)
        y += (iy1 - iy0) + 24
    return c


def c12_lightning(s: Path) -> Any:
    c = k.cover(art(s, "dark-12-lightning"))
    c = justified(c, ["THE QUANTUM", "COMPUTER"], k.MONT_ITALIC, (1050, 120, 1872), WHITE, right=True)
    tile = k.pill(TAG, k.MONT, 20, "#3fd0ff", "#ffffff")
    k.place(c, tile, 1872 - k.body_size(tile)[0], 40)
    return justified(c, ["BITCOIN", "THREAT"], k.MONT_ITALIC, (56, 688, 880), k.rgb("#ff4d63"))


RECIPES: list[tuple[int, str, Callable[[Path], Any]]] = [
    (1, "safecracker", c1_safecracker), (2, "stopwatch", c2_stopwatch), (3, "sitting-ducks", c3_sitting_ducks),
    (4, "whiteboard", c4_whiteboard), (5, "blue-steel-plates", c5_blue_steel), (6, "neon-whiteboard", c6_neon_whiteboard),
    (7, "brass-counter", c7_brass_counter), (8, "pipeline", c8_pipeline), (9, "cliff", c9_cliff), (10, "pond", c10_pond),
    (11, "case-file", c11_case_file), (12, "lightning", c12_lightning),
]


def file_stem(n: int, name: str) -> str:
    return f"concept-{n:02d}-{name}"


def main() -> None:
    ap = argparse.ArgumentParser(description="Rebuild the quantum set of thumbnail concepts.")
    ap.add_argument("numbers", nargs="*", type=int, help="which concepts (default: all twelve)")
    ap.add_argument("--library", type=Path, default=LIBRARY, help="the thumbnail-concepts folder that holds the set")
    ap.add_argument("--out", type=Path, default=None, help="where the files go (default: the set's own folder)")
    args = ap.parse_args()
    folder: Path = args.library / SET
    out: Path = args.out or folder
    out.mkdir(parents=True, exist_ok=True)
    for n, name, build in RECIPES:
        if not args.numbers or n in args.numbers:
            k.save(build(folder), out, file_stem(n, name))
            print("built", file_stem(n, name))


if __name__ == "__main__":
    main()
