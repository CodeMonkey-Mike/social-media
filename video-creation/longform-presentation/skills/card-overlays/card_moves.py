"""card_moves.py: the pictures of a move from one card to the next, inside a cover run. A part of cover_runs.py.

A new card is always composited over the PREVIOUS card, so the recording can never show through. Pillow and numpy only: no
file is read and no program is started. Types: the checker's environment has neither, so a picture is typed Any."""
from collections.abc import Iterator
from typing import Any

import numpy as np
from PIL import Image


def blended(under: Any, over: Any, share: float) -> Any:
    """`over` laid on `under` with this much of it showing, as 8-bit pixels."""
    return (under.astype(np.float32) * (1 - share) + over.astype(np.float32) * share + 0.5).astype(np.uint8)


def eased(i: int, n: int) -> float:
    """How far a move of n frames is at its frame i, slowing down into its end (cubic). The last frame is there: 1.0."""
    return 1 - (1 - (i + 1) / n) ** 3


def cross_fade(under: Any, over: Any, n: int) -> Iterator[Any]:
    """A new state of the same card: a straight cross-fade over n frames."""
    for i in range(n):
        yield blended(under, over, (i + 1) / n)


def entrance(under: Any, card: Any, n: int) -> Iterator[Any]:
    """A new card (a Pillow image at the full frame): 0.93 -> 1 scale + alpha over the previous card, over n frames."""
    full_w, full_h = card.size
    for i in range(n):
        e = eased(i, n)
        s = 0.93 + 0.07 * e
        w, h = round(full_w * s), round(full_h * s)
        x0, y0 = (full_w - w) // 2, (full_h - h) // 2
        base = Image.fromarray(under)
        base.paste(Image.blend(base.crop((x0, y0, x0 + w, y0 + h)), card.resize((w, h), Image.LANCZOS), e), (x0, y0))
        yield np.asarray(base, dtype=np.uint8)
