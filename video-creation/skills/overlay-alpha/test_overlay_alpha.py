"""Tests for overlay_alpha.py on a 4-pixel image made here. The expected alphas are written out, not recomputed with
the tool's own formula: black 0 -> 0, 11 (under the floor) -> 0, 12 -> int(12 * 1.8) = 21, 200 -> capped at 255.

Run: python -m pytest -p no:cacheprovider video-creation/skills/overlay-alpha/test_overlay_alpha.py
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("overlay_alpha", HERE / "overlay_alpha.py")
assert _spec is not None and _spec.loader is not None   # a .py path always has a spec and a loader
overlay_alpha = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(overlay_alpha)

GREYS = [(0, 0, 0), (11, 11, 11), (12, 12, 12), (200, 200, 200)]


def make(path: Path) -> Path:
    im = Image.new("RGB", (4, 1))
    im.putdata(GREYS)
    im.save(path)
    return path


def pixels(path: Path) -> list[tuple[int, ...]]:
    with Image.open(path) as im:
        assert im.mode == "RGBA"
        return [im.getpixel((x, 0)) for x in range(im.width)]


def test_black_goes_clear_the_glow_stays_and_the_colours_are_kept(tmp_path: Path):
    png = make(tmp_path / "ov-coin.png")
    assert overlay_alpha.main([str(png)]) == 0
    px = pixels(png)
    assert [p[3] for p in px] == [0, 0, 21, 255]
    assert [p[:3] for p in px] == GREYS


def test_converting_twice_gives_the_same_file(tmp_path: Path):
    png = make(tmp_path / "ov-coin.png")
    overlay_alpha.main([str(png)])
    first = png.read_bytes()
    overlay_alpha.main([str(png)])
    assert png.read_bytes() == first


def test_out_dir_leaves_the_original_alone(tmp_path: Path):
    png = make(tmp_path / "ov-coin.png")
    before = png.read_bytes()
    assert overlay_alpha.main([str(png), "--out-dir", str(tmp_path / "out")]) == 0
    assert png.read_bytes() == before
    assert [p[3] for p in pixels(tmp_path / "out" / "ov-coin.png")] == [0, 0, 21, 255]


def test_a_missing_file_is_an_error_and_the_rest_still_convert(tmp_path: Path):
    png = make(tmp_path / "ov-coin.png")
    assert overlay_alpha.main([str(tmp_path / "nope.png"), str(png)]) == 1
    assert [p[3] for p in pixels(png)] == [0, 0, 21, 255]
