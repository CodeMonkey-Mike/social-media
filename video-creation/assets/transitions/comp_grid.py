"""comp_grid.py: the frame grid the library's rows are timed on: a comp's size, its rate, and the way it rounds seconds
to frames. Cut from _build-bearmarkets-rows.py (order D3-2)."""
import math

COMP_FPS = 30
W, H = 1920, 1080


def js_round(x: float) -> int:
    return int(math.floor(x + 0.5))
