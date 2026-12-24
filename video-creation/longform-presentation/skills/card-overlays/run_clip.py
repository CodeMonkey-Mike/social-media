"""run_clip.py: one cover run rendered as one clip, runs/<id>.mp4: near-lossless yuv444p, exactly the frames of its window. A
part of cover_runs.py. One ffmpeg encodes the raw frames as they are made; how a card is shown hangs on its kind (`SHOW`)."""
import subprocess
import sys
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image  # Types: the checker's environment has no numpy or Pillow, so a frame array is typed Any

import card_files
import card_moves
import chart_clip
from card_overlays import IN_FRAMES       # a new card's entrance, the same look as a card_overlays still
from card_overlays_types import Run
from video_frames import first_frames
from video_probe import frame_count

XF_FRAMES = 6                     # a state change of the same card


class RunEncoder:
    """The ffmpeg that turns raw frames into the run's clip. `written` counts the frames it was given."""

    def __init__(self, out: Path, size: tuple[int, int], fps: int, crf: int):
        self.out, self.written = out, 0
        self.ffmpeg = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(fps),
                                        "-i", "-", "-an", "-c:v", "libx264", "-crf", str(crf), "-preset", "fast", "-pix_fmt", "yuv444p",
                                        "-g", str(max(1, fps // 2)),         # a keyframe every half second: the QA seeks into this clip
                                        str(out)], stdin=subprocess.PIPE)

    def put(self, picture: Any, times: int = 1) -> None:
        assert self.ffmpeg.stdin is not None
        buf = picture.tobytes()
        for _ in range(times):
            self.ffmpeg.stdin.write(buf)
        self.written += times

    def finish(self) -> None:
        assert self.ffmpeg.stdin is not None
        self.ffmpeg.stdin.close()
        if self.ffmpeg.wait():
            sys.exit(f"ffmpeg failed encoding {self.out}")


@dataclass(frozen=True)
class CardWindow:
    """One card window of a run: the card, its file, how many frames it is up, and what to call and make its clip."""
    src: Path
    seg: dict[str, Any]
    frames: int
    size: tuple[int, int]
    fps: int
    run_id: str
    clip: Path                   # where a card that has to be rendered first (an animated chart) goes


@dataclass(frozen=True)
class Shown:
    """What is on screen when a card window starts: the last picture, and the card it is of."""
    picture: Any
    card: str


# ── how a card is shown, by its kind: each puts its window's frames and returns the picture the next card goes over ──────
def _play(clip: Path, window: CardWindow, before: Shown | None, encoder: RunEncoder) -> Any:
    """A clip from its first frame, easing in over the previous card."""
    fade = min(IN_FRAMES, window.frames) if before is not None else 0
    raw = None
    for i, raw in enumerate(first_frames(clip, window.size, window.frames)):
        encoder.put(card_moves.blended(before.picture, raw, card_moves.eased(i, fade)) if before is not None and i < fade else raw)
    return np.array(raw)


def _show_beat(window: CardWindow, before: Shown | None, encoder: RunEncoder) -> Any:
    return _play(window.src, window, before, encoder)        # a whiteboard beat is rendered already


def _show_chart(window: CardWindow, before: Shown | None, encoder: RunEncoder) -> Any:
    if not chart_clip.is_current(window.clip, window.src, window.frames):
        print(f"  {window.run_id}: rendering animated chart {window.seg['card']} ({window.frames} frames) through html_clip.py", flush=True)
        chart_clip.render_page(window.src, window.clip, window.frames, window.size, window.fps)
    return _play(window.clip, window, before, encoder)


def _still_move(card: Any, picture: Any, window: CardWindow, before: Shown | None) -> Iterator[Any]:
    if before is None:
        return iter(())                                      # the run's first card: card_overlays fades the clip in
    if window.seg["card"] == before.card:
        return card_moves.cross_fade(before.picture, picture, min(XF_FRAMES, window.frames))
    return card_moves.entrance(before.picture, card, min(IN_FRAMES, window.frames))


def _show_still(window: CardWindow, before: Shown | None, encoder: RunEncoder) -> Any:
    """The move to the card, then the card held to the end of its window."""
    card = Image.open(window.src).convert("RGB")
    picture = np.asarray(card, dtype=np.uint8)
    moved = 0
    for moved, moving in enumerate(_still_move(card, picture, window, before), 1):
        encoder.put(moving)
    encoder.put(picture, window.frames - moved)
    return picture


Show = Callable[[CardWindow, Shown | None, RunEncoder], Any]
SHOW: dict[str, Show] = {"animated-chart": _show_chart, "whiteboard": _show_beat}


def render_run(run: Run, out: Path, dirs: list[Path], size: tuple[int, int], fps: int, crf: int) -> None:
    """The run's clip, checked: ffprobe must count exactly the frames of its window in it."""
    encoder, before = RunEncoder(out, size, fps, crf), None
    for k, seg in enumerate(run["segments"]):
        src = card_files.card_file(dirs, seg)
        assert src is not None
        window = CardWindow(src=src, seg=seg, frames=seg["frames"], size=size, fps=fps, run_id=run["id"],
                            clip=out.parent / f"_{run['id']}-{k:02d}-{seg['card']}.mp4")
        picture = card_files.by_kind(SHOW, seg, _show_still)(window, before, encoder)
        before = Shown(picture, seg["card"])
    encoder.finish()
    got = frame_count(out)
    if got != run["frames"] or encoder.written != run["frames"]:
        sys.exit(f"{out.name}: {got} frames encoded ({encoder.written} written), the window is {run['frames']}")
