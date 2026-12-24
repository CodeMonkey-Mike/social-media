"""face_crop.py: the crop that centres his face in the face scenes, measured once and kept in overlays/face-reframe.json
(face-reframe-v.json). A part of cover_runs.py. The measuring itself is ../script/face_scenes.py's, handed in."""
import json
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

Measure = Callable[..., dict[str, Any] | None]        # face_scenes.measure(spine, windows, w, h, qa_dir=...)


def saved(face_json: Path) -> dict[str, Any]:
    """The crop measured last ({crop, windows, ...}), empty when there is none."""
    return json.loads(face_json.read_text(encoding="utf-8")) if face_json.is_file() else {}


def _measured(spine: Path, windows: list[list[float]], size: tuple[int, int], qa_dir: Path, measure: Measure) -> dict[str, Any]:
    qa_dir.mkdir(exist_ok=True)
    print(f"  measuring the face crop on {len(windows)} face window(s) ({size[0]}x{size[1]})", flush=True)
    m = measure(spine, windows, *size, qa_dir=qa_dir)
    if not m:
        sys.exit("no face found in the face windows: check them in CUE-REPORT.md section 5b (and the spine's picture)")
    return m


def face_crop(spine: Path, windows: list[list[float]], size: tuple[int, int], face_json: Path, qa_dir: Path, measure: Measure) -> dict[str, Any]:
    """The measured crop for the face windows ({crop, windows, ...}): the kept one, or measured again when the spine, the
    windows or the output size changed."""
    key = {"spine": str(spine), "mtime": int(spine.stat().st_mtime), "windows": windows, "out": [*size]}
    old = saved(face_json)
    if old.get("key") == key and old.get("crop"):
        return old
    m = _measured(spine, windows, size, qa_dir, measure)
    m.update({"key": key, "windows": windows})
    face_json.write_text(json.dumps(m, indent=1) + "\n", encoding="utf-8", newline="\n")
    c = m["crop"]
    print(f"  face crop {c['w']}x{c['h']} at {c['x']},{c['y']} (x{m['scale']}), centred: {'yes' if m['centered'] else 'NO, the zoom cap was hit'}", flush=True)
    return m
