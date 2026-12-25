"""run_frames.py: how many frames each cover run and each of its card windows holds. A part of cover_runs.py.

Frame maths identical to card_overlays.py's: a run's clip must hold round(out * fps) - round(in * fps) frames."""
from typing import Any

from card_overlays_types import Run


def _snapped(t_in: float, t_out: float, face_windows: list[list[float]]) -> tuple[float, float]:
    """A run that meets a FACE scene meets it exactly: its edge snaps onto the face window's measured edge, so no frame of
    the screen share (before the OBS switch) is left between the card and the face (livestream-aws 2026-11-25: the run
    ended 0.02 s early and one screen-share frame flashed before the face). Hard cut there."""
    for a, b in face_windows:
        if 0 <= a - t_out < 0.5:
            t_out = a
        if 0 <= t_in - b < 0.5:
            t_in = b
    return t_in, t_out


def _card_windows(segments: list[dict[str, Any]], f_in: int, frames: int, fps: int) -> list[dict[str, Any]]:
    """The run's segments, each with the frame it starts on ("f0", counted from the run's first) and how many it holds."""
    edges = [round(s["tIn"] * fps) - f_in for s in segments] + [frames]
    edges[0] = 0
    return [{**s, "f0": a, "frames": b - a} for s, a, b in zip(segments, edges, edges[1:])]


def plan_runs(runs: list[dict[str, Any]], face_windows: list[list[float]], dur: float, fps: int) -> list[Run]:
    """cues.json's runs, in frames. A run ends with the spine at the latest."""
    plan: list[Run] = []
    for run in runs:
        t_in, t_out = _snapped(run["tIn"], min(run["tOut"], dur), face_windows)
        f_in = round(t_in * fps)
        frames = round(t_out * fps) - f_in
        plan.append({"id": run["id"], "in": t_in, "out": t_out, "f_in": f_in, "frames": frames, "lines": run["lines"],
                     "segments": _card_windows(run["segments"], f_in, frames, fps)})
    return plan
