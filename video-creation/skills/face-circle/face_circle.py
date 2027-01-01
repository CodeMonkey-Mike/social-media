"""face_circle.py: cuts the clip that plays inside a face circle, and it FOLLOWS his face (face-circle.md; Mike, 2027-01-01).

  python video-creation/skills/face-circle/face_circle.py "<final spine>.mp4" --cues "<project>/overlays/cues.json" --cam 1372,400,548,680
  python video-creation/skills/face-circle/face_circle.py "<spine>.mp4" --window 1241.73-1251.79 --out "<project>/assets/face-circles"

--cam = where his webcam is in the picture (x,y,w,h); leave it out when he fills the frame. --cues = every `[FACE CIRCLE]` the
script has; --window A-B (repeatable) = a stretch by hand, for a video without cues.json.
Writes face-circle-<n>.mp4 (740 x 740, 30 fps, no sound) and face-circles.json, by default in <project>/assets/face-circles/.
A clip starts 0.3 s before his first word and ends 0.6 s after the last: its frame N is the spine's frame `start_frame` + N.
Machine line: FACE-CIRCLE PASS|FAIL circles=N still=<% he would drift> follows=<% he drifts> out=<folder> · exit 0 = PASS
"""
from __future__ import annotations

import argparse
import io
import json
import subprocess
import sys
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path
from typing import Any, NamedTuple

import face_track

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cache_path import cache_path  # noqa: E402

SIZE, FPS = 740, 30
WARM_UP = 5                      # frames read and dropped before a clip: after a jump into the video the first one can be the next picture
LEAD_S, TAIL_S = 0.3, 0.6        # room for the pop-in and for the way out
# the recordings are BT.709; a clip without these tags is read as BT.601, and his teal wall came out blue (feature-map, 2027-01-01)
COLOUR = ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"
          "setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709"]
MAX_MISSING = 0.1                # more frames than this without a face = the wrong webcam rectangle, or he left
Box = tuple[int, int, int, int]


class Circle(NamedTuple):
    tIn: float
    tOut: float
    lines: list[int]


class Made(NamedTuple):
    row: dict[str, Any]          # what face-circles.json says of this circle
    problems: list[str]


# ── what to cut ──────────────────────────────────────────────────────────────────────────────────────────────────────
def circles_of(cues: Path | None, windows: list[str]) -> list[Circle]:
    """The circles of cues.json, or the stretches named by hand."""
    if cues is not None:
        rows = json.loads(cues.read_text(encoding="utf-8")).get("face_circles", [])
        return [Circle(r["tIn"], r["tOut"], r["lines"]) for r in rows]
    pairs = [[float(v) for v in w.split("-")] for w in windows]
    return [Circle(a, b, []) for a, b in pairs]


def frames_of(c: Circle) -> tuple[int, int]:
    """(the spine's frame the clip starts on, how many frames)."""
    start = max(0, round((c.tIn - LEAD_S) * FPS))
    return start, round((c.tOut + TAIL_S) * FPS) - start


# ── reading and writing pictures ─────────────────────────────────────────────────────────────────────────────────────
def frame_size(video: Path) -> tuple[int, int]:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0",
                        str(video)], capture_output=True, text=True, check=True)
    w, h = (int(v) for v in r.stdout.strip().split(",")[:2])
    return w, h


def read_frames(video: Path, cam: Box, start: int, count: int) -> Iterator[Any]:
    """His webcam's pictures (RGB) on the 30 fps clock of the spine."""
    import numpy as np
    x, y, w, h = cam
    early = min(start, WARM_UP)
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{(start - early) / FPS:.4f}", "-i", str(video), "-an", "-vf", f"fps={FPS},crop={w}:{h}:{x}:{y}",
           "-frames:v", str(early + count), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as p:
        assert p.stdout is not None
        p.stdout.read(early * w * h * 3)
        while len(raw := p.stdout.read(w * h * 3)) == w * h * 3:
            yield np.frombuffer(raw, np.uint8).reshape(h, w, 3)


def write_clip(frames: Iterator[Any], corners: Any, side: float, out: Path) -> None:
    """The square that follows him, cut out of every picture and brought to the clip's size."""
    import cv2
    import numpy as np
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SIZE}x{SIZE}", "-r", str(FPS), "-i", "-",
           *COLOUR, "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-g", "15", "-movflags", "+faststart", str(out)]
    k = SIZE / side
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as p:
        assert p.stdin is not None
        for picture, (x, y) in zip(frames, corners, strict=True):
            move = np.array([[k, 0, -x * k], [0, k, -y * k]], dtype=np.float32)
            square = cv2.warpAffine(picture, move, (SIZE, SIZE), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
            p.stdin.write(square.tobytes())
    if p.returncode:
        raise RuntimeError(f"ffmpeg could not write {out}")


# ── one circle ───────────────────────────────────────────────────────────────────────────────────────────────────────
def problems_of(missing: int, cut: int, got: int, needed: int) -> list[str]:
    """Why a circle can't be used; empty = it can. `needed` = the frames up to his last word: the way out may be cut short."""
    said: list[str] = []
    if got < needed:
        said.append(f"the video ends {needed - got} frames before his last word does")
    if missing > MAX_MISSING * got:
        said.append(f"no face in {missing} of {got} frames: check --cam")
    if cut:
        said.append(f"the circle's edge cuts his face in {cut} frames")
    return said


def make(video: Path, cam: Box, model: Path, out: Path, job: tuple[int, Circle]) -> Made:
    n, circle = job
    start, count = frames_of(circle)
    find = face_track.face_detector(model)
    faces = [find(f) for f in read_frames(video, cam, start, count)]          # read twice, never held: a full-frame clip is 2 GB
    track, size = face_track.fill_gaps(faces), (cam[2], cam[3])
    side = face_track.square_side(track, size)
    corners = face_track.follow(track, side, size, FPS)
    clip = out / f"face-circle-{n}.mp4"
    write_clip(read_frames(video, cam, start, len(faces)), corners, side, clip)
    still, follows = face_track.swing(track, corners, side)
    row = {"file": clip.name, "tIn": circle.tIn, "tOut": circle.tOut, "lines": circle.lines, "start_frame": start, "frames": len(faces),
           "side": round(side, 1), "drift_if_still": round(still, 3), "drift": round(follows, 3)}
    needed = round(circle.tOut * FPS) - start
    return Made(row, [f"circle {n}: {p}" for p in
                      problems_of(faces.count(None), len(face_track.cut_off(track, corners, side)), len(faces), needed)])


# ── all of them ──────────────────────────────────────────────────────────────────────────────────────────────────────
def arguments() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="The clip inside a face circle, following his face (face-circle.md).")
    ap.add_argument("video", type=Path)
    which = ap.add_mutually_exclusive_group(required=True)
    which.add_argument("--cues", type=Path)
    which.add_argument("--window", action="append", default=[], metavar="A-B")
    ap.add_argument("--cam", default="", metavar="X,Y,W,H")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    if a.out is None and a.cues is None:
        ap.error("--window needs --out (the project's assets/face-circles)")
    return a


def webcam(option: str, video: Path) -> Box:
    """Where his webcam is in the picture: --cam, else the whole frame."""
    if not option:
        return (0, 0, *frame_size(video))
    x, y, w, h = (int(v) for v in option.split(","))
    return x, y, w, h


def report(made: list[Made], out: Path) -> bool:
    """Say what is wrong and how well the circles follow -> whether every one can be used."""
    problems = [p for m in made for p in m.problems]
    for p in problems:
        print(f"  FAIL  {p}")
    still, follows = (max(m.row[k] for m in made) for k in ("drift_if_still", "drift"))
    print(f"FACE-CIRCLE {'FAIL' if problems else 'PASS'} circles={len(made)} still={still:.0%} follows={follows:.0%} out={out}")
    return not problems


def main() -> int:
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = arguments()
    out: Path = a.out or a.cues.resolve().parent.parent / "assets" / "face-circles"
    circles = circles_of(a.cues, a.window)
    if not circles:
        print("FACE-CIRCLE PASS circles=0 (no `[FACE CIRCLE]` line)")
        return 0
    cam = webcam(a.cam, a.video)
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        made = list(pool.map(partial(make, a.video, cam, cache_path("mediapipe", "face_landmarker.task"), out), enumerate(circles, 1)))
    made_json = {"video": str(a.video.resolve()), "cam": cam, "fps": FPS, "circles": [m.row for m in made]}
    (out / "face-circles.json").write_text(json.dumps(made_json, indent=1, ensure_ascii=False), encoding="utf-8")
    return 0 if report(made, out) else 1


if __name__ == "__main__":
    sys.exit(main())
