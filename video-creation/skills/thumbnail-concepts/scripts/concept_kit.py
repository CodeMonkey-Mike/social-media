"""concept_kit.py: the parts a thumbnail concept is built from (video-creation/skills/thumbnail-concepts/thumbnail-concepts.md).

A concept = one PICTURE (a drawing made on pure black or on white paper, or a real diagram still of the video)
+ the WORDS, set here in code so they change without a new picture. This file draws everything but the picture:

  walls and light     wall, light_pool, edge_background
  placing a picture   screen_art / paste_over (a drawing on BLACK), multiply_art (a drawing on WHITE), feathered_crop
  type                fit_font, glow_text, centred_line, spaced_text
  plates              metal_plate (brushed silver, brass), lit_plate, flip_counter, pill, place, place_centred

Fonts: the looks' open-source faces are fetched once into video-creation/cache/fonts/ (FONT_SOURCES); any other
file name is read from C:/Windows/Fonts. A worked recipe per look: quantum_examples.py.
"""
from __future__ import annotations

import sys
import urllib.request
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cache_path import cache_dir  # noqa: E402

W, H = 1920, 1080
Rgb = tuple[int, int, int]
Face = tuple[str, list[float] | None]          # (font file, variation axes or None)
Stops = Sequence[tuple[float, str]]            # a vertical gradient: (position 0..1, hex colour)

GOOGLE = "https://github.com/google/fonts/raw/main/ofl/"
FONT_SOURCES: dict[str, str] = {
    "SairaCondensed-ExtraBold.ttf": "sairacondensed/SairaCondensed-ExtraBold.ttf",
    "ArchivoBlack-Regular.ttf": "archivoblack/ArchivoBlack-Regular.ttf",
    "ChakraPetch-Bold.ttf": "chakrapetch/ChakraPetch-Bold.ttf",
    "ZillaSlab-Bold.ttf": "zillaslab/ZillaSlab-Bold.ttf",
    "IBMPlexMono-SemiBold.ttf": "ibmplexmono/IBMPlexMono-SemiBold.ttf",
    "PlayfairDisplay-VF.ttf": "playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf",
    "DMSans-VF.ttf": "dmsans/DMSans%5Bopsz,wght%5D.ttf",
    "Montserrat-VF.ttf": "montserrat/Montserrat%5Bwght%5D.ttf",
    "Montserrat-Italic-VF.ttf": "montserrat/Montserrat-Italic%5Bwght%5D.ttf",
}
WINDOWS_FONTS = Path("C:/Windows/Fonts")

SAIRA: Face = ("SairaCondensed-ExtraBold.ttf", None)
ARCHIVO: Face = ("ArchivoBlack-Regular.ttf", None)
MONT: Face = ("Montserrat-VF.ttf", [900])
MONT_ITALIC: Face = ("Montserrat-Italic-VF.ttf", [900])
PLAYFAIR: Face = ("PlayfairDisplay-VF.ttf", [900])
DMSANS: Face = ("DMSans-VF.ttf", [14, 800])
BODONI_BLACK: Face = ("BOD_BLAR.TTF", None)
BODONI_CONDENSED: Face = ("BOD_CB.TTF", None)
GEORGIA_BOLD: Face = ("georgiab.ttf", None)

SILVER: Stops = [(0, "#f8fbfd"), (0.05, "#e6ebf0"), (0.16, "#cbd3dc"), (0.55, "#aab4c0"), (0.93, "#8793a0"), (1, "#6a7683")]
BRASS: Stops = [(0, "#fff0b8"), (0.06, "#f3cf72"), (0.40, "#dcab4c"), (0.60, "#a67828"), (0.72, "#b88a35"), (0.93, "#d6aa52"), (1, "#8a6420")]
DARK_BRASS: Stops = [(0, "#3a2a10"), (0.5, "#231808"), (1, "#16100a")]


def rgb(hex_colour: str) -> Rgb:
    h = hex_colour.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _gain(k: float) -> Callable[[int], int]:
    def f(v: int) -> int:
        return min(255, int(v * k))
    return f


def _lift_floor(floor: int) -> Callable[[int], int]:
    def f(v: int) -> int:
        return 0 if v <= floor else int((v - floor) * 255 / (255 - floor))
    return f


def _whiten(ceiling: int) -> Callable[[int], int]:
    def f(v: int) -> int:
        return 255 if v >= ceiling else int(v * 255 / ceiling)
    return f


# ---------- fonts ----------

def font_path(name: str) -> Path:
    """Where a font file is: the shared font cache (fetched once from Google Fonts) or the Windows font folder."""
    if name not in FONT_SOURCES:
        return WINDOWS_FONTS / name
    path = cache_dir("fonts") / name
    if not path.exists():
        urllib.request.urlretrieve(GOOGLE + FONT_SOURCES[name], path)
    return path


def load_font(face: Face, size: int) -> Any:
    name, axes = face
    font = ImageFont.truetype(str(font_path(name)), size)
    if axes:
        font.set_variation_by_axes(axes)
    return font


def ink_box(font: Any, text: str) -> tuple[int, int, int, int]:
    """The box of a line's rendered ink, measured from pixels (getbbox alone is 6 to 8 px off)."""
    left, top, right, bottom = font.getbbox(text)
    mask = Image.new("L", (int(right - left) + 60, int(bottom - top) + 60), 0)
    ImageDraw.Draw(mask).text((30 - left, 30 - top), text, fill=255, font=font)
    x0, y0, x1, y1 = mask.getbbox() or (0, 0, 0, 0)
    return (int(x0 - 30 + left), int(y0 - 30 + top), int(x1 - 30 + left), int(y1 - 30 + top))


def cap_height(font: Any, sample: str = "H") -> int:
    _, y0, _, y1 = ink_box(font, sample)
    return y1 - y0


def line_width(font: Any, text: str) -> int:
    x0, _, x1, _ = ink_box(font, text)
    return x1 - x0


def fit_font(face: Face, text: str, max_w: float, cap_h: float, sample: str = "H") -> Any:
    """The largest size whose capitals are at most cap_h tall and whose line is at most max_w wide."""
    lo, hi = 10, 700
    while lo < hi:
        mid = (lo + hi + 1) // 2
        font = load_font(face, mid)
        if line_width(font, text) <= max_w and cap_height(font, sample) <= cap_h:
            lo = mid
        else:
            hi = mid - 1
    return load_font(face, lo)


# ---------- walls and light ----------

def wall(base_hex: str, texture: Path | None = None, texture_gain: float = 1.0) -> Any:
    """A wall in its base colour, with a brushed texture (an RGBA image) laid over it when given."""
    canvas = Image.new("RGB", (W, H), rgb(base_hex))
    if texture is None:
        return canvas
    tex = Image.open(texture).convert("RGBA")
    scale = max(W / tex.width, H / tex.height)
    tex = tex.resize((round(tex.width * scale), round(tex.height * scale)), Image.Resampling.LANCZOS)
    x, y = (tex.width - W) // 2, (tex.height - H) // 2
    tex = tex.crop((x, y, x + W, y + H))
    tex.putalpha(tex.getchannel("A").point(_gain(texture_gain)))
    canvas.paste(tex, (0, 0), tex)
    return canvas


def light_pool(canvas: Any, colour_hex: str, cx: float, cy: float, rx: float, ry: float, strength: float) -> Any:
    """Add one soft pool of coloured light (a gaussian spot, screen-blended)."""
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    spot = np.exp(-(((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2)) * strength
    layer = (spot[..., None] * np.array(rgb(colour_hex), dtype=np.float32)).clip(0, 255).astype(np.uint8)
    return ImageChops.screen(canvas, Image.fromarray(layer, "RGB"))


def edge_background(image: Any) -> Any:
    """A smooth background rebuilt from an image's four edges (a Coons patch): its own colours, none of its content."""
    a = np.asarray(image.convert("RGB").resize((W, H), Image.Resampling.LANCZOS), dtype=np.float32)
    top, bottom, left, right = a[2], a[-3], a[:, 2], a[:, -3]
    v = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    u = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]
    patch = (1 - v) * top[None] + v * bottom[None] + (1 - u) * left[:, None] + u * right[:, None]
    patch -= (1 - u) * (1 - v) * a[2, 2] + u * (1 - v) * a[2, -3] + (1 - u) * v * a[-3, 2] + u * v * a[-3, -3]
    return Image.fromarray(patch.clip(0, 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(24))


# ---------- placing a picture ----------

def cover(image: Any) -> Any:
    """An image fitted to 1920x1080, centre-cropped."""
    scale = max(W / image.width, H / image.height)
    im = image.resize((round(image.width * scale), round(image.height * scale)), Image.Resampling.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


def screen_art(canvas: Any, art: Any, width: int, x: int, y: int, floor: int = 10) -> Any:
    """Put a drawing made on PURE BLACK onto the canvas: scaled, moved, screen-blended (its glows stay glows)."""
    art = art.convert("RGB").point(_lift_floor(floor))
    height = round(art.height * width / art.width)
    layer = Image.new("RGB", canvas.size, (0, 0, 0))
    layer.paste(art.resize((width, height), Image.Resampling.LANCZOS), (x, y))
    return ImageChops.screen(canvas, layer)


def paste_over(canvas: Any, art: Any, width: int, x: int, y: int, floor: int = 22, feather: float = 3) -> Any:
    """Put a drawing made on pure black onto the canvas as a SOLID object: only its black becomes see-through."""
    height = round(art.height * width / art.width)
    art = art.convert("RGB").resize((width, height), Image.Resampling.LANCZOS)
    lum = np.asarray(art, dtype=np.float32).max(axis=2)
    alpha = (np.clip((lum - floor) / 28.0, 0, 1) * 255).astype(np.uint8)
    canvas.paste(art, (x, y), Image.fromarray(alpha, "L").filter(ImageFilter.GaussianBlur(feather)))
    return canvas


def multiply_art(canvas: Any, art: Any, width: int, x: int, y: int, clip_top: int = 0, paper: int = 244) -> Any:
    """Put a drawing made on WHITE PAPER onto a white canvas: its paper pushed to pure white, then multiplied in."""
    art = art.convert("RGB").point(_whiten(paper))
    height = round(art.height * width / art.width)
    layer = Image.new("RGB", canvas.size, (255, 255, 255))
    layer.paste(art.resize((width, height), Image.Resampling.LANCZOS), (x, y))
    if clip_top:
        ImageDraw.Draw(layer).rectangle([0, 0, canvas.width, clip_top], fill=(255, 255, 255))
    return ImageChops.multiply(canvas, layer)


def content_box(image: Any, floor: int = 26) -> tuple[float, float, float, float]:
    """The box of everything that is not black, as fractions of the image."""
    lum = np.asarray(image.convert("RGB"), dtype=np.uint8).max(axis=2) > floor
    rows, cols = np.where(lum.sum(axis=1) > 2)[0], np.where(lum.sum(axis=0) > 2)[0]
    h, w = lum.shape
    return (float(cols[0] / w), float(rows[0] / h), float((cols[-1] + 1) / w), float((rows[-1] + 1) / h))


def fit_content(canvas: Any, art: Any, box: tuple[int, int, int, int], align_y: float = 1.0, solid: bool = False) -> Any:
    """Scale a drawing made on black so that its CONTENT fills the box (x0, y0, x1, y1), centred, then blend it in."""
    fx0, fy0, fx1, fy1 = content_box(art)
    cw, ch = (fx1 - fx0) * art.width, (fy1 - fy0) * art.height
    scale = min((box[2] - box[0]) / cw, (box[3] - box[1]) / ch)
    x = round(box[0] + (box[2] - box[0] - cw * scale) * 0.5 - fx0 * art.width * scale)
    y = round(box[1] + (box[3] - box[1] - ch * scale) * align_y - fy0 * art.height * scale)
    blend = paste_over if solid else screen_art
    return blend(canvas, art, round(art.width * scale), x, y)


def feathered_crop(canvas: Any, image: Any, box: tuple[int, int, int, int], width: int, x: int, y: int, feather: int = 44) -> Any:
    """Paste a crop of a still (a diagram, a chart) with soft edges, so only its content shows on the new background."""
    crop = image.convert("RGB").crop(box)
    height = round(crop.height * width / crop.width)
    crop = crop.resize((width, height), Image.Resampling.LANCZOS)
    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).rectangle([feather, feather, width - feather, height - feather], fill=255)
    canvas.paste(crop, (x, y), mask.filter(ImageFilter.GaussianBlur(feather / 2)))
    return canvas


# ---------- type ----------

def glow_text(canvas: Any, xy: tuple[float, float], text: str, font: Any, fill: Rgb, glow: Rgb | None = None,
              radius: float = 18, gain: float = 1.0) -> Any:
    """Draw a line whose INK starts at xy, with a soft coloured glow under it when a glow colour is given."""
    x0, y0, _, _ = ink_box(font, text)
    pos = (xy[0] - x0, xy[1] - y0)
    if glow:
        layer = Image.new("RGB", canvas.size, (0, 0, 0))
        ImageDraw.Draw(layer).text(pos, text, fill=glow, font=font)
        canvas = ImageChops.screen(canvas, layer.filter(ImageFilter.GaussianBlur(radius)).point(_gain(gain)))
    ImageDraw.Draw(canvas).text(pos, text, fill=fill, font=font)
    return canvas


def centred_line(canvas: Any, text: str, face: Face, cap_h: float, y_top: int, fill: Rgb, glow: Rgb | None = None,
                 max_w: float = 1800) -> tuple[Any, int]:
    """One centred headline line whose capitals start at y_top. Returns the canvas and the y of the baseline."""
    font = fit_font(face, text, max_w, cap_h)
    canvas = glow_text(canvas, ((W - line_width(font, text)) // 2, y_top), text, font, fill, glow, 22)
    return canvas, y_top + cap_height(font)


def spaced_width(text: str, font: Any, tracking: float) -> float:
    return sum(float(font.getlength(ch)) for ch in text) + tracking * (len(text) - 1)


def spaced_text(draw: Any, xy: tuple[float, float], text: str, font: Any, fill: Rgb, tracking: float) -> None:
    """Letter-spaced capitals: left edge at x, top of the capitals at y."""
    x, y = xy
    _, cap_top, _, _ = ink_box(font, "H")
    for ch in text:
        draw.text((x, y - cap_top), ch, fill=fill, font=font)
        x += float(font.getlength(ch)) + tracking


# ---------- plates ----------

def gradient(width: int, height: int, stops: Stops) -> Any:
    """A vertical gradient as a float array (height, width, 3)."""
    pos = np.array([p for p, _ in stops], dtype=np.float32)
    cols = np.array([rgb(c) for _, c in stops], dtype=np.float32)
    v = np.linspace(0, 1, height, dtype=np.float32)
    column = np.stack([np.interp(v, pos, cols[:, k]) for k in range(3)], axis=1)
    return np.repeat(column[:, None, :], width, axis=1)


def brushed(array: Any, amount: float, seed: int) -> Any:
    """Add a horizontal brushed grain to a metal gradient."""
    h, w, _ = array.shape
    rng = np.random.default_rng(seed)
    rows = rng.normal(0, amount, (h, 1, 1)).astype(np.float32)
    streaks = np.repeat(rng.normal(0, amount * 0.7, (h, w // 48 + 2, 1)).astype(np.float32), 48, axis=1)[:, :w]
    return (array + rows + streaks).clip(0, 255)


def rounded_mask(width: int, height: int, radius: int) -> Any:
    mask = Image.new("L", (width * 2, height * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, width * 2 - 1, height * 2 - 1], radius=radius * 2, fill=255)
    return mask.resize((width, height), Image.Resampling.LANCZOS)


def with_shadow(body: Any, mask: Any, margin: int = 40, offset: int = 12, blur: float = 16, alpha: int = 170) -> Any:
    """Wrap a masked body in an RGBA tile that carries its drop shadow; tile.info['margin'] is the room around the body."""
    w, h = body.size
    tile = Image.new("RGBA", (w + 2 * margin, h + 2 * margin), (0, 0, 0, 0))
    shadow = Image.new("L", tile.size, 0)
    shadow.paste(mask.point(_gain(alpha / 255)), (margin, margin + offset))
    tile.putalpha(shadow.filter(ImageFilter.GaussianBlur(blur)))
    tile.paste(body, (margin, margin), mask)
    tile.info["margin"] = margin
    return tile


def metal_plate(text: str, face: Face, cap_h: int, stops: Stops, ink_hex: str, rivet_hex: str = "#7d8793", seed: int = 1,
                tracking: float = 0) -> Any:
    """A metal plate with two rivets and the words stamped in ink (the video's board plates). Returns an RGBA tile."""
    font = fit_font(face, text, 99999, cap_h)
    pad_x, pad_y = round(cap_h * 0.62), round(cap_h * 0.34)
    pw = round(spaced_width(text, font, tracking)) + 2 * pad_x if tracking else line_width(font, text) + 2 * pad_x
    ph = cap_height(font) + 2 * pad_y
    body = Image.fromarray(brushed(gradient(pw, ph, stops), 3.2, seed).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(body)
    r, rivet = max(3, round(ph * 0.036)), rgb(rivet_hex)
    for cx in (round(pad_x * 0.42), pw - round(pad_x * 0.42)):
        d.ellipse([cx - r, ph // 2 - r, cx + r, ph // 2 + r], fill=rivet)
        d.ellipse([cx - r + 1, ph // 2 - r + 1, cx, ph // 2], fill=(min(255, rivet[0] + 70), min(255, rivet[1] + 70), min(255, rivet[2] + 70)))
    x0, y0, _, _ = ink_box(font, text)
    for dy, colour in ((2, (255, 255, 255)), (0, rgb(ink_hex))):          # the light lip under stamped letters, then the ink
        if tracking:
            spaced_text(d, (pad_x, pad_y + dy), text, font, colour, tracking)
        else:
            d.text((pad_x - x0, pad_y - y0 + dy), text, fill=colour, font=font)
    return with_shadow(body, rounded_mask(pw, ph, max(4, round(ph * 0.09))))


def _lit_alpha(size: tuple[int, int], box: list[int], radius: int, light: Any) -> Any:
    """The alpha of a lit tile: solid inside the plate, and as strong as its glow outside it."""
    alpha = Image.new("L", size, 0)
    ImageDraw.Draw(alpha).rounded_rectangle(box, radius=radius, fill=255)
    lum = Image.fromarray(np.asarray(light, dtype=np.float32).max(axis=2).clip(0, 255).astype(np.uint8), "L")
    return ImageChops.lighter(alpha, lum.point(_gain(1.7)))


def lit_plate(text: str, face: Face, cap_h: int, edge_hex: str, core: Stops, text_hex: str) -> Any:
    """A LIT plate: a dark core, a bright edge with a glow, glowing words. Returns an RGBA tile, the glow included."""
    font = fit_font(face, text, 99999, cap_h)
    pad_x, pad_y, margin = round(cap_h * 0.60), round(cap_h * 0.36), round(cap_h * 0.9)
    pw, ph = line_width(font, text) + 2 * pad_x, cap_height(font) + 2 * pad_y
    radius, edge_w, edge = max(6, round(ph * 0.10)), max(3, round(ph * 0.026)), rgb(edge_hex)
    size = (pw + 2 * margin, ph + 2 * margin)
    box = [margin, margin, margin + pw - 1, margin + ph - 1]
    outline = Image.new("RGB", size, (0, 0, 0))
    ImageDraw.Draw(outline).rounded_rectangle(box, radius=radius, outline=edge, width=edge_w * 3)
    light = ImageChops.screen(outline.filter(ImageFilter.GaussianBlur(cap_h * 0.30)).point(_gain(1.5)),
                              outline.filter(ImageFilter.GaussianBlur(cap_h * 0.08)).point(_gain(1.2)))
    tile = light.copy()
    tile.paste(Image.fromarray(gradient(pw, ph, core).astype(np.uint8), "RGB"), (margin, margin), rounded_mask(pw, ph, radius))
    ImageDraw.Draw(tile).rounded_rectangle(box, radius=radius, outline=edge, width=edge_w)
    tile = glow_text(tile, (margin + pad_x, margin + pad_y), text, font, rgb(text_hex), edge, cap_h * 0.10)
    tile = tile.convert("RGBA")
    tile.putalpha(_lit_alpha(size, box, radius, light))
    tile.info["margin"] = margin
    return tile


def _counter_tile(body: Any, digit: str, font: Any, x: int, y: int, size: tuple[int, int], cap_h: int) -> Any:
    """One dark tile of the flip counter with its glowing digit, drawn onto the counter's body."""
    tw, th = size
    body.paste(Image.fromarray(gradient(tw, th, DARK_BRASS).astype(np.uint8), "RGB"), (x, y), rounded_mask(tw, th, round(tw * 0.10)))
    ImageDraw.Draw(body).line([x + 4, y + th // 2, x + tw - 5, y + th // 2], fill=(58, 42, 18), width=2)   # the flip seam
    x0, y0, x1, y1 = ink_box(font, digit)
    ink_xy = (x + (tw - (x1 - x0)) // 2, y + (th - (y1 - y0)) // 2)
    return glow_text(body, ink_xy, digit, font, rgb("#ffe9c6"), rgb("#f7931a"), cap_h * 0.09)


def flip_counter(digits: str, word: str, face: Face, cap_h: int, seed: int = 3) -> Any:
    """The brass counter of the video: dark tiles with glowing digits, then a word stamped in the brass. RGBA tile."""
    digit_font = fit_font(face, "8", 99999, cap_h)
    word_font = fit_font(face, word, 99999, round(cap_h * 0.74))
    tile_w, tile_h = round(cap_h * 1.12), round(cap_h * 1.62)
    pad, gap, gutter = round(cap_h * 0.20), round(cap_h * 0.07), round(cap_h * 0.50)
    pw = pad + len(digits) * (tile_w + gap) - gap + gutter + line_width(word_font, word) + gutter
    ph = tile_h + 2 * pad
    body: Any = Image.fromarray(brushed(gradient(pw, ph, BRASS), 3.0, seed).astype(np.uint8), "RGB")
    ImageDraw.Draw(body).rounded_rectangle([5, 5, pw - 6, ph - 6], radius=round(ph * 0.07), outline=(255, 236, 170), width=2)
    x = pad
    for ch in digits:
        body = _counter_tile(body, ch, digit_font, x, pad, (tile_w, tile_h), cap_h)
        x += tile_w + gap
    wx0, wy0, _, wy1 = ink_box(word_font, word)
    word_xy = (x - gap + gutter - wx0, (ph - (wy1 - wy0)) // 2 - wy0)
    d = ImageDraw.Draw(body)
    d.text((word_xy[0], word_xy[1] + 2), word, fill=(255, 240, 190), font=word_font)
    d.text(word_xy, word, fill=rgb("#2b1b06"), font=word_font)
    return with_shadow(body, rounded_mask(pw, ph, round(ph * 0.08)), offset=16, blur=22)


def pill(text: str, face: Face, cap_h: int, edge_hex: str, text_hex: str, fill_hex: str = "#0a0a0c", glow: bool = True) -> Any:
    """A neon outline pill with small spaced capitals, as on the video's dark whiteboard. Returns an RGBA tile."""
    font = fit_font(face, text, 99999, cap_h)
    tracking = 4
    pad_x, pad_y, margin = round(cap_h * 1.1), round(cap_h * 0.62), round(cap_h * 1.4)
    pw, ph = round(spaced_width(text, font, tracking)) + 2 * pad_x, cap_height(font) + 2 * pad_y
    size = (pw + 2 * margin, ph + 2 * margin)
    box = [margin, margin, margin + pw - 1, margin + ph - 1]
    light = Image.new("RGB", size, (0, 0, 0))
    if glow:
        ImageDraw.Draw(light).rounded_rectangle(box, radius=ph // 2, outline=rgb(edge_hex), width=6)
        light = light.filter(ImageFilter.GaussianBlur(cap_h * 0.35))
    tile = light.copy()
    d = ImageDraw.Draw(tile)
    d.rounded_rectangle(box, radius=ph // 2, fill=rgb(fill_hex), outline=rgb(edge_hex), width=max(2, round(cap_h * 0.10)))
    spaced_text(d, (margin + pad_x, margin + pad_y), text, font, rgb(text_hex), tracking)
    tile = tile.convert("RGBA")
    tile.putalpha(_lit_alpha(size, box, ph // 2, light))
    tile.info["margin"] = margin
    return tile


def body_size(tile: Any) -> tuple[int, int]:
    margin = int(tile.info.get("margin", 0))
    return tile.width - 2 * margin, tile.height - 2 * margin


def place(canvas: Any, tile: Any, x: float, y: float) -> None:
    """Paste a tile so that its BODY (not its shadow or glow) has its top-left corner at x, y."""
    margin = int(tile.info.get("margin", 0))
    canvas.paste(tile, (round(x) - margin, round(y) - margin), tile)


def place_centred(canvas: Any, tile: Any, y: float, centre_x: float = W / 2) -> int:
    """Paste a tile centred on centre_x with its body's top at y. Returns the y of the body's bottom."""
    w, h = body_size(tile)
    place(canvas, tile, centre_x - w / 2, y)
    return round(y) + h


def save(image: Any, folder: Path, name: str) -> None:
    """A concept's two files: the PNG master and a JPEG under YouTube's 2 MB cap."""
    image.save(folder / f"{name}.png")
    image.save(folder / f"{name}.jpg", quality=92, subsampling=0)
