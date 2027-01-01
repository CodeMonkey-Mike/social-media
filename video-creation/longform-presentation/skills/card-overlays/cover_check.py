"""cover_check.py: what is wrong with the plan of the cover runs, before anything is built. A part of cover_runs.py.

Each check yields its findings: a FAIL stops the build, a FLAG is only said."""
import json
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any, NamedTuple

from PIL import Image

import card_files
from card_overlays import IN_FRAMES, OUT_S
from card_overlays_types import Run
from video_probe import frame_count, frame_size


class Finding(NamedTuple):
    level: str                   # "FAIL" or "FLAG"
    text: str


# ── the script lines ─────────────────────────────────────────────────────────────────────────────────────────────────
def line_findings(lines: list[dict[str, Any]], plan: list[Run], allow_missing: bool) -> Iterator[Finding]:
    """Every `[COVER]` line he said sits in a run, and every one has a window unless Mike allowed it."""
    missing = [r["n"] for r in lines if r["status"] == "MISSING" and r["tag"] == "COVER"]
    if missing and not allow_missing:
        yield Finding("FAIL", f"`[COVER]` script line(s) {', '.join(map(str, missing))} have no window (cue_script.py failed on them)")
    for r in lines:
        if r["tag"] == "COVER" and r["status"] != "MISSING" and not any(r["n"] in run["lines"] for run in plan):
            yield Finding("FAIL", f"script line {r['n']} is a `[COVER]` line with a window but sits in no run")


def face_findings(has_face_lines: bool, face_windows: list[list[float]] | None) -> Iterator[Finding]:
    """`face_windows` None = cues.json has none, [] = cue_script.py looked and found none."""
    if has_face_lines and face_windows is None:
        yield Finding("FAIL", "the script has `[FACE]` lines but cues.json has no face windows: re-run cue_script.py with --spine")
    elif has_face_lines and not face_windows:
        yield Finding("FAIL", "the script has `[FACE]` lines but the spine has no full-camera scene (cue_script.py found none): "
                              "was the take recorded without switching OBS to the full-camera scene?")


def _following_clips(proj: Path) -> list[dict[str, Any]]:
    """The circle clips face_circle.py cut for this video, those whose file is there."""
    made = proj / "assets" / "face-circles" / "face-circles.json"
    rows = json.loads(made.read_text(encoding="utf-8"))["circles"] if made.is_file() else []
    return [r for r in rows if (made.parent / r["file"]).is_file()]


def circle_findings(circles: list[dict[str, Any]], proj: Path) -> Iterator[Finding]:
    """His face in the circle (`[FACE CIRCLE]`) is drawn in the card's own clip by its builder: nothing here adds it. What the
    builder draws is the clip that follows his face, so that one has to be there, cut at these times (Mike, 2027-01-01)."""
    clips = _following_clips(proj) if circles else []
    for c in circles:
        if not any(abs(r["tIn"] - c["tIn"]) < 0.05 and abs(r["tOut"] - c["tOut"]) < 0.05 for r in clips):
            yield Finding("FAIL", f"script line(s) {', '.join(map(str, c['lines']))}: no clip that follows his face from {c['tIn']:.2f} to {c['tOut']:.2f} s "
                                  "in assets/face-circles: run skills/face-circle/face_circle.py, then draw the circle with it")
        yield Finding("FLAG", f"script line(s) {', '.join(map(str, c['lines']))}: his face is in the circle from {c['tIn']:.2f} to {c['tOut']:.2f} s, and "
                              "cover_runs.py doesn't draw it: look for it in the clip (script.md, \"Face circles\")")


# ── a run's frames ───────────────────────────────────────────────────────────────────────────────────────────────────
def _run_findings(run: Run, prev_out: float, fps: int) -> Iterator[Finding]:
    if run["in"] < prev_out - 1e-6:
        yield Finding("FAIL", f"{run['id']} starts at {run['in']} before the previous run ends ({prev_out})")
    min_run = IN_FRAMES + round(OUT_S * fps) + fps
    if run["frames"] < min_run:
        yield Finding("FAIL", f"{run['id']} is {run['frames']} frames; card_overlays.py needs at least {min_run} "
                              "(entrance + exit + 1 s). Make the line a screen-share line or merge it into a neighbour")
    windows = [s["frames"] for s in run["segments"]]
    if sum(windows) != run["frames"] or any(n <= 0 for n in windows):
        yield Finding("FAIL", f"{run['id']}: its card windows do not add up to the run ({windows} vs {run['frames']})")


# ── a card's file, by its kind ───────────────────────────────────────────────────────────────────────────────────────
def _still_findings(src: Path, seg: dict[str, Any], size: tuple[int, int], fps: int) -> Iterator[Finding]:
    w, h = Image.open(src).size
    if (w, h) != size:
        yield Finding("FAIL", f"{src.name} is {w}x{h}, a cover is the full frame {size[0]}x{size[1]} (build it at that size)")


def _beat_findings(src: Path, seg: dict[str, Any], size: tuple[int, int], fps: int) -> Iterator[Finding]:
    w, h = frame_size(src)
    if (w, h) != size:
        yield Finding("FAIL", f"{src.name} is {w}x{h}, a cover is the full frame {size[0]}x{size[1]} (render the beat at that size)")
    n_beat = frame_count(src)
    lengths = f"whiteboard beat {seg['card']} is {n_beat / fps:.1f} s, its window {seg['frames'] / fps:.1f} s: "
    if n_beat < seg["frames"]:
        yield Finding("FLAG", lengths + "the last drawn frame is held (re-time the beat to the cue, CUE-REPORT.md section 6)")
    elif n_beat > seg["frames"] + 2:
        yield Finding("FLAG", lengths + "it is cut at the window (re-time the beat to the cue)")


def _page_findings(src: Path, seg: dict[str, Any], size: tuple[int, int], fps: int) -> Iterator[Finding]:
    if "setT" not in src.read_text(encoding="utf-8", errors="replace"):
        yield Finding("FAIL", f"{src.name} has no window.setT(t): an animated chart is a TIME-DRIVEN page (card-overlays.md, kind clip)")


FileCheck = Callable[[Path, dict[str, Any], tuple[int, int], int], Iterator[Finding]]
FILE_CHECKS: dict[str, FileCheck] = {"animated-chart": _page_findings, "whiteboard": _beat_findings}


def _card_findings(seg: dict[str, Any], dirs: list[Path], size: tuple[int, int], fps: int, vertical: bool) -> Iterator[Finding]:
    src = card_files.card_file(dirs, seg)
    if src is None:
        yield Finding("FAIL", f"no file `{card_files.file_name(seg)}` for card {card_files.label(seg)} in {', '.join(str(d) for d in dirs)}"
                              + (" (the VERTICAL card set: every card is rebuilt native 1080x1920 by its builder, "
                                 "never a scaled or cropped 16:9 card; script.md 'The extras')" if vertical else ""))
        return
    yield from card_files.by_kind(FILE_CHECKS, seg, _still_findings)(src, seg, size, fps)
    if seg["frames"] < fps:
        yield Finding("FLAG", f"card {card_files.label(seg)} is up for only {seg['frames'] / fps:.2f} s")


def plan_findings(plan: list[Run], dirs: list[Path], size: tuple[int, int], fps: int, vertical: bool) -> Iterator[Finding]:
    """Run by run: its frames, then its cards, each with the run's name before it."""
    prev_out = 0.0
    for run in plan:
        yield from _run_findings(run, prev_out, fps)
        prev_out = run["out"]
        for seg in run["segments"]:
            for found in _card_findings(seg, dirs, size, fps, vertical):
                yield Finding(found.level, f"{run['id']}: {found.text}")
