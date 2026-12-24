"""cover_job.py: what one cover_runs.py job is: the video, the cut (16:9 or vertical) and everything that is settled before
the first step. A part of cover_runs.py; `make_job` works it out from the cues, the specs already saved and the options."""
import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import run_frames
import vertical_frame
from card_overlays import FULL
from card_overlays_types import Layout, Rect, Run
from video_probe import frame_size, probe


@dataclass(frozen=True)
class Cut:
    """What a cut's files are called and which frame it fills. A cover always fills the whole frame (Mike 2026-11-14)."""
    name: str                    # in the deliverable's file name
    region: Rect
    assets: str                  # the card set, in the project folder
    spec: str                    # in overlays/, as the next two
    runs: str
    face: str


WIDE = Cut("FINAL", FULL, "assets", "cards.json", "runs", "face-reframe.json")
# the VERTICAL cut is the same cues rendered a second time: its own spec, run clips and card set, so the 16:9 files are never
# touched
VERTICAL = Cut("VERTICAL", {"x": 0, "y": 0, "w": vertical_frame.VERT_W, "h": vertical_frame.VERT_H}, "assets/vertical",
               "cards-v.json", "runs-v", "face-reframe-v.json")


@dataclass(frozen=True)
class Job:
    """One cut of one video. The steps of cover_runs.py read it; nothing changes it."""
    cues: dict[str, Any]
    proj: Path                   # the project folder
    overlays: Path               # its overlays/, where cues.json is and every path in a spec starts from
    vertical: bool
    region: Rect                 # the frame a cover fills
    spine: Path
    fps: int
    dur: float                   # the spine's length in seconds
    plan: list[Run]
    dirs: list[Path]             # where a card's file is looked up, in order
    crf: int
    runs_dir: Path
    cards_json: Path             # the spec card_overlays.py renders
    old_spec: dict[str, Any]     # what that file held before this run
    out: str                     # the deliverable and the deck, relative to overlays/
    deck: str
    layout: Layout | None        # the vertical frame of the screen-share scenes
    has_face_lines: bool
    face_windows: list[list[float]]
    face_json: Path              # the measured face crop, kept

    @property
    def size(self) -> tuple[int, int]:
        return self.region["w"], self.region["h"]


def _saved(spec: Path) -> dict[str, Any]:
    return json.loads(spec.read_text(encoding="utf-8")) if spec.is_file() else {}


def _find_spine(option: str | None, cues_spine: str | None, overlays: Path, specs: tuple[dict[str, Any], ...]) -> Path:
    """The spine named on the command line, else in the cues, else in the first spec that names one."""
    saved = next((s["spine"] for s in specs if s.get("spine")), None)
    spine = option or cues_spine or (str((overlays / saved).resolve()) if saved else None)
    if not spine or not Path(spine).is_file():
        sys.exit("no spine: pass --spine <final spine.mp4> (or run cue_script.py with --spine)")
    return Path(spine).resolve()


def _rate_and_length(spine: Path) -> tuple[int, float]:
    """The spine's frames per second, as a whole number, and its length in seconds."""
    num, den = probe(spine, "stream=r_frame_rate")[0].split("/")
    return round(int(num) / int(den)), float(probe(spine, "format=duration", stream=False)[0])


def _card_folders(chosen: list[str], card_set: Path) -> list[Path]:
    """The --cards-dir folders, else the card set's own four."""
    if chosen:
        return [Path(d).resolve() for d in chosen]
    return [card_set / d for d in ("cards", "diagrams", "charts", "whiteboard")]


def _layout(deck_rect: str | None, cam_rect: str | None, bg: str | None, saved: dict[str, Any], spine: Path) -> Layout:
    deck, cam = vertical_frame.source_rects(deck_rect, cam_rect, saved)
    return vertical_frame.stacked_layout(deck, cam, frame_size(spine), bg or saved.get("bg") or vertical_frame.VERT_BG)


def make_job(a: argparse.Namespace) -> Job:
    """The job the command line asks for (`a`: cover_runs.py's options). It reads cues.json and the saved specs, and asks
    ffprobe about the spine; it writes nothing."""
    cues_path = Path(a.cues).resolve()
    cues: dict[str, Any] = json.loads(cues_path.read_text(encoding="utf-8"))
    overlays = cues_path.parent
    proj = overlays.parent
    cut = VERTICAL if a.vertical else WIDE
    old = _saved(overlays / cut.spec)
    wide = _saved(overlays / WIDE.spec) if a.vertical else {}        # where a first vertical run finds the spine and the deck
    spine = _find_spine(a.spine, cues.get("spine"), overlays, (old, wide))
    fps, dur = _rate_and_length(spine)
    layout = _layout(a.deck_rect, a.cam_rect, a.bg, old.get("layout") or {}, spine) if a.vertical else None
    face_windows = [list(w) for w in cues.get("face_windows", [])]
    return Job(
        cues=cues, proj=proj, overlays=overlays, vertical=a.vertical, region=cut.region, spine=spine, fps=fps, dur=dur,
        plan=run_frames.plan_runs(cues.get("runs", []), face_windows, dur, fps),
        dirs=_card_folders(a.cards_dir, proj / cut.assets), crf=a.crf, runs_dir=overlays / cut.runs, cards_json=overlays / cut.spec, old_spec=old,
        out=a.out or old.get("out") or f"../{proj.name} {cut.name}-v1.mp4",
        deck=a.deck or old.get("deck") or wide.get("deck") or f"../{proj.name}.html",
        layout=layout, has_face_lines=any(r["tag"] == "FACE" for r in cues["lines"]), face_windows=face_windows,
        face_json=overlays / cut.face)
