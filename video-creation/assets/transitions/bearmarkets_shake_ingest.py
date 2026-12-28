"""bearmarkets_shake_ingest.py: turns a shake's 60 s Corner Pin export into the compact master the library plays, after
checking it against the 2 s row it extends. Cut from _build-bearmarkets-rows.py (order D3-2), which says which files."""
import json
from pathlib import Path
from typing import Any

from transition_types import Corners, Die, ParsedRow


def read_export(src: Path, preset: str, die: Die) -> dict[str, Any]:
    if not src.is_file():
        die(f"shake export missing: {src}")
    d = json.loads(src.read_text(encoding="utf-8"))
    if d.get("preset") != preset:
        die(f"{src.name}: preset {d.get('preset')!r}, expected {preset!r}")
    return d


def export_corners(d: dict[str, Any], name: str, die: Die) -> Corners:
    """The four corners' keys out of an export, all on one time grid. `name` is the export's file name, for the stops."""
    corners = {"ul": d["upper_left"], "ur": d["upper_right"], "ll": d["lower_left"], "lr": d["lower_right"]}
    ts = [k[0] for k in corners["ul"]]
    if len(ts) != 1500 or any(abs(t - i * 0.04) > 1e-6 for i, t in enumerate(ts)):
        die(f"{name}: expected 1500 keys every 0.04 s from 0, got {len(ts)}")
    for c, keys in corners.items():
        if [k[0] for k in keys] != ts:
            die(f"{name}: corner {c} keys are not on the shared time grid")
    return corners


def inline_difference(p: ParsedRow, corners: Corners) -> float:
    """The largest difference, in t, x or y, between the inline keys of a 2 s row (`p` is its params) and the export's."""
    worst = 0.0
    for c, keys in corners.items():
        for i, kf in enumerate(p[c]):
            worst = max(worst, abs(kf["t"] - keys[i][0]), abs(kf["x"] - keys[i][1]), abs(kf["y"] - keys[i][2]))
    return worst


def check_inline_row(p: ParsedRow, lens_curvature: float, corners: Corners, name: str, die: Die) -> float:
    """Stops unless the export is the 2 s row's own shake, gone on: the same lens and the same first keys. Their largest
    difference."""
    if float(lens_curvature) != float(p["lensK"]):
        die(f"{name}: lens curvature {lens_curvature} != row lensK {p['lensK']}")
    worst = inline_difference(p, corners)
    if worst > 1.5e-4:
        die(f"{name}: its first {len(p['ul'])} keys differ from the inline 2 s row by {worst:.6f} (> 1.5e-4)")
    return worst


def master_text(n: str, preset: str, lens_curvature: float, md5: str | None, corners: Corners, worst: float) -> str:
    """The master as it goes to disk: one line of JSON, x and y at six decimals, the times left out (they are i * 0.04)."""
    out = {
        "$doc": (f"Full 60 s Corner Pin master of the Swiftly Studio 850 preset '{preset}' (AE Corner Pin, all four "
                 "corners keyed every 0.04 s = a baked real handheld wiggle; continuous-Bezier keys, sampled "
                 "linearly key to key by MotionShake like the inline rows). Read from the '044 Bear Markets' "
                 "Premiere project (the preset instance as applied, which starts the track at t = 0); its first "
                 f"2.08 s are the inline keys of library row motion-shake-optics-{n} (max diff {worst:.6f}). "
                 "Used by library row motion-shake-optics-" + n + "-long via params.track. Written by "
                 "assets/transitions/_build-bearmarkets-rows.py --ingest-shake; do not hand-edit."),
        "preset": preset,
        "keyStep": 0.04,
        "keys": 1500,
        "durationSeconds": 59.96,
        "coords": "frame fractions (x * width, y * height = px); key i at t = i * keyStep",
        "lensCurvature": float(lens_curvature),
        "sourceDataMd5": md5,
        **{c: [[round(k[1], 6), round(k[2], 6)] for k in keys] for c, keys in corners.items()},
    }
    return json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n"
