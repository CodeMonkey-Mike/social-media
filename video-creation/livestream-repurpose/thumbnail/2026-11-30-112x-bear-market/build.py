"""Thumbnail "112x in a Bear Market" (2026-11-30): a re-edit of "My Plays Are Ripping" (AXFQBOWPfMw, built 2026-11-18).

ONE change only: the headline text. Everything else is the 11-18 build's own pieces, loaded by path (never YouTube's
re-compressed copy): its clean plate (old headline out, the green candle rebuilt) and its white_headline (white Impact
fitted to the same span, same cap top, same halo + shadow). The source headline is all caps, so this one is too.
source.jpg = YouTube's copy of the 11-18 result, kept only as the reference Mike linked.
Run:  python build.py   ->  thumbnail.jpg
"""
import importlib.util
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PREV = os.path.join(os.path.dirname(HERE), '2026-11-18-plays-ripping')
sys.path.insert(0, os.path.dirname(HERE))
from thumb_kit import H, W, export  # noqa: E402

spec = importlib.util.spec_from_file_location('prev_build', os.path.join(PREV, 'build.py'))
prev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)

TEXT = '112X IN A BEAR MARKET'


def build():
    canvas = Image.open(os.path.join(PREV, 'assets', 'clean-plate.png')).convert('RGB').resize((W, H), Image.LANCZOS)
    canvas = canvas.convert('RGBA')
    prev.white_headline(canvas, TEXT, prev.X0, prev.X1, prev.CAP_TOP)
    export(canvas, os.path.join(HERE, 'thumbnail.jpg'))


if __name__ == '__main__':
    build()
