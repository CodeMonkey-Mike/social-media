"""bearmarkets_shake_measure.py: measures what a shake's 60 s master does to the picture: how far it moves it, and how
close its edges come to showing through the engine's lens. Cut from _build-bearmarkets-rows.py (order D3-2).

Types: the checker's environment has no numpy, so an array is typed Any."""
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from bearmarkets_study import LENS_PX_PER_K
from comp_grid import H, W
from transition_types import Die, ShakeMotion

Quads = dict[str, Any]   # ul / ur / ll / lr -> an array of [x, y] in frame fractions, one a key


def read_master(path: Path, die: Die) -> tuple[dict[str, Any], Quads]:
    if not path.is_file():
        die(f"shake master missing: {path} (run with --ingest-shake <study data dir>)")
    d = json.loads(path.read_text(encoding="utf-8"))
    C = {c: np.array(d[c], dtype=np.float64) for c in ("ul", "ur", "ll", "lr")}
    if any(len(v) != d["keys"] for v in C.values()) or d["keys"] != 1500 or d["keyStep"] != 0.04:
        die(f"{path.name}: malformed master")
    return d, C


def motion_of(C: Quads) -> ShakeMotion:
    # equivalent motion over the whole master (quad centroid, top/bottom edge angle, mean edge scale)
    cx = (C["ul"][:, 0] + C["ur"][:, 0] + C["ll"][:, 0] + C["lr"][:, 0]) / 4 * W
    cy = (C["ul"][:, 1] + C["ur"][:, 1] + C["ll"][:, 1] + C["lr"][:, 1]) / 4 * H
    ang = np.degrees((np.arctan2((C["ur"][:, 1] - C["ul"][:, 1]) * H, (C["ur"][:, 0] - C["ul"][:, 0]) * W)
                      + np.arctan2((C["lr"][:, 1] - C["ll"][:, 1]) * H, (C["lr"][:, 0] - C["ll"][:, 0]) * W)) / 2)
    sc = ((C["ur"][:, 0] - C["ul"][:, 0] + C["lr"][:, 0] - C["ll"][:, 0]) / 2
          + (C["ll"][:, 1] - C["ul"][:, 1] + C["lr"][:, 1] - C["ur"][:, 1]) / 2) / 2
    return {
        "tx": float(cx.max() - cx.min()), "ty": float(cy.max() - cy.min()), "rot": float(ang.max() - ang.min()),
        "scale": float(sc.mean()),
    }


def border_through_lens(k: float) -> tuple[Any, Any]:
    """Where in the pinned layer each border pixel of the picture (one every 8 px) is sampled, x and y in px."""
    # edge coverage through the engine: every output border pixel samples the corner-pinned layer at the chained
    # lens displacement (4 passes of k*5.4*nx*r/4 px, MotionShake/lensMap); it must land inside the pinned quad
    xs, ys = np.arange(0, W + 1, 8.0), np.arange(0, H + 1, 8.0)
    B = np.concatenate([np.stack([xs, np.zeros_like(xs)], 1), np.stack([xs, np.full_like(xs, H)], 1),
                        np.stack([np.zeros_like(ys), ys], 1), np.stack([np.full_like(ys, W), ys], 1)])
    fx, fy = B[:, 0].copy(), B[:, 1].copy()
    for _ in range(4):
        nx, ny = (fx - W / 2) / (H / 2), (fy - H / 2) / (H / 2)
        r = np.hypot(nx, ny)
        fx, fy = fx + k * LENS_PX_PER_K * nx * r / 4, fy + k * LENS_PX_PER_K * ny * r / 4
    return fx, fy


def tightest_margin(C: Quads, key_step: float, fx: Any, fy: Any) -> tuple[float, float | None]:
    """The nearest a border sample comes to the pinned quad's edge on any key, in px (below 0 it is outside), and when
    that is, in seconds."""
    worst, worst_t = 1e9, None
    for i in range(len(C["ul"])):
        P = [(C["ul"][i, 0] * W, C["ul"][i, 1] * H), (C["ur"][i, 0] * W, C["ur"][i, 1] * H),
             (C["lr"][i, 0] * W, C["lr"][i, 1] * H), (C["ll"][i, 0] * W, C["ll"][i, 1] * H)]
        m = np.full(len(fx), 1e9)
        for a, b in zip(P, P[1:] + P[:1]):
            ex, ey = b[0] - a[0], b[1] - a[1]
            m = np.minimum(m, (ex * (fy - a[1]) - ey * (fx - a[0])) / math.hypot(ex, ey))
        if m.min() < worst:
            worst, worst_t = float(m.min()), i * key_step
    return worst, worst_t
