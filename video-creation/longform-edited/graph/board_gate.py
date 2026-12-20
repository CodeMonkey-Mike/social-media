"""board_gate.py: the MOTION gate of a draft's board passages, for the longform graph's `verify_comp` node.

A board passage (COVER-PLAN.json `board_passages`) is one world of objects under a camera that never cuts, not pages
joined by slides (skills/board-camera/board-camera.md). The kitchen video's first draft was built as slides and passed
every gate, because every gate read stills and rules. This one reads the MOTION of the rendered draft: each passage
goes through `motion_read.py --gate board`.

What is measured is the board alone:
- a FACE scene inside a passage, or a chapter-card pause, is not the board: the passage is measured on each side of it;
- the first and last EDGE seconds of a stretch are left out (the transition into and out of the passage);
- a stretch shorter than MIN_SECONDS cannot be judged by the gate's numbers (a move every 4 s, no rest over 15 s): it
  is reported as "not judged", never failed.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple

MOTION_READ = Path(__file__).resolve().parents[1] / "skills" / "board-camera" / "motion_read.py"
MIN_SECONDS = 8.0
EDGE = 0.6
VERDICT_RE = re.compile(r"^BOARD-MOTION (PASS|FAIL)", re.M)
READ_RE = re.compile(r"^MOTION-READ .+$", re.M)

Span = tuple[float, float]
Reader = Callable[[Path, float, float], tuple[bool, str]]


class Stretch(NamedTuple):
    """A run of spine seconds in which one board world is on screen."""
    world: str
    start: float
    end: float


def load_json(path: Path | None) -> dict[str, Any]:
    """The JSON object in `path`; an empty one when the file is missing, unreadable or not an object."""
    if path is None or not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def face_spans(cover_plan: dict[str, Any]) -> list[Span]:
    """The face windows of a cover plan, as (start, end) in spine seconds. A window is `[a, b]` or `{tIn, tOut}`."""
    out: list[Span] = []
    for row in cover_plan.get("face_windows") or []:
        if isinstance(row, dict):
            out.append((float(row.get("tIn", 0.0)), float(row.get("tOut", 0.0))))
        elif isinstance(row, (list, tuple)) and len(row) >= 2:
            out.append((float(row[0]), float(row[1])))
    return out


def cut_out(span: Span, holes: list[Span]) -> list[Span]:
    """`span` with every hole taken out, in time order. A hole of no length still splits the span at that second."""
    pieces = [span]
    for lo, hi in sorted(holes):
        cut: list[Span] = []
        for a, b in pieces:
            if hi < a or lo > b:
                cut.append((a, b))
                continue
            cut.extend(piece for piece in ((a, lo), (hi, b)) if piece[1] > piece[0])
        pieces = cut
    return pieces


def stretches(cover_plan: dict[str, Any], pause_starts: list[float]) -> list[Stretch]:
    """Every board passage of the plan, split wherever the board is not on screen: a face window or a card pause."""
    holes = face_spans(cover_plan) + [(at, at) for at in pause_starts]
    out: list[Stretch] = []
    for row in cover_plan.get("board_passages") or []:
        if not isinstance(row, dict):
            continue
        span = (float(row.get("tIn", 0.0)), float(row.get("tOut", 0.0)))
        out.extend(Stretch(str(row.get("world", "?")), a, b) for a, b in cut_out(span, holes))
    return out


def paused_window(stretch: Stretch, pauses: list[Span]) -> Span:
    """The stretch on the PAUSED timeline (the draft's own clock). `pauses` are (spine second, length).

    A stretch that starts on a pause starts after it; one that ends on a pause ends before it.
    """
    start = stretch.start + sum(dur for at, dur in pauses if at <= stretch.start)
    end = stretch.end + sum(dur for at, dur in pauses if at < stretch.end)
    return start, end


def read_window(draft: Path, start: float, end: float) -> tuple[bool, str]:
    """Run the motion gate on one window of the draft: (passed, the tool's reading)."""
    done = subprocess.run([sys.executable, "-u", str(MOTION_READ), str(draft), "--start", f"{start:.2f}", "--end", f"{end:.2f}", "--gate", "board"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    text = done.stdout or ""
    verdict, reading = VERDICT_RE.search(text), READ_RE.search(text)
    line = " ".join(m.group(0) for m in (reading, verdict) if m) or (done.stderr or text).strip()[-300:] or "motion_read.py printed nothing"
    return bool(verdict and verdict.group(1) == "PASS" and done.returncode == 0), line


def results(cover_plan_path: Path, draft: Path | None, paused_spine: Path | None, read: Reader = read_window) -> dict[str, dict[str, Any]]:
    """The gate's result for every board stretch of the draft, keyed for verify-comp.json. Empty when the plan has none."""
    plan = load_json(cover_plan_path)
    side = load_json(paused_spine.with_suffix(".json") if paused_spine else None)
    pauses = [(float(p["at"]), float(p.get("dur", 0.0))) for p in side.get("pauses") or [] if isinstance(p, dict) and "at" in p]
    out: dict[str, dict[str, Any]] = {}
    for stretch in stretches(plan, [at for at, _ in pauses]):
        key = f"board {stretch.world} {stretch.start:.2f}-{stretch.end:.2f}"
        start, end = paused_window(stretch, pauses)
        start, end = start + EDGE, end - EDGE
        if draft is None:
            out[key] = {"ok": False, "line": "no draft render to measure"}
        elif end - start < MIN_SECONDS:
            out[key] = {"ok": True, "line": f"not judged: {max(0.0, end - start):.1f} s of board is under {MIN_SECONDS:.0f} s"}
        else:
            ok, line = read(draft, start, end)
            out[key] = {"ok": ok, "line": line, "window_s": [round(start, 2), round(end, 2)]}
    return out


def failed(gate_results: dict[str, dict[str, Any]]) -> list[str]:
    """The stretches that did not pass."""
    return [key for key, result in gate_results.items() if not result.get("ok")]
