"""face_check.py: checks that every `[FACE]` line was said on the full-camera scene (a part of cue_script.py; script.md, "Face
scenes").

Where the recording is on that scene is found in the picture by face_scenes.py; cue_script.py asks it and passes the windows in.
"""
from collections.abc import Sequence
from typing import Any

from cue_labels import mmss
from presentation_script_types import CueRow, FaceCheck


def cut_out(w: float, z: float, a0: float, a1: float) -> list[list[float]]:
    """What is left of the window `w` to `z` without `a0` to `a1`."""
    if z <= a0 or w >= a1:
        return [[w, z]]
    cut: list[list[float]] = []
    if w < a0:
        cut.append([w, a0])
    if z > a1:
        cut.append([a1, z])
    return cut


def without_clips(face_windows: Sequence[Sequence[float]], clips: list[dict[str, Any]]) -> list[list[float]]:
    """The face windows of the recording: a pillarboxed clip has black side bars too: never a face window, never zoomed."""
    kept = [list(w) for w in face_windows]
    for ins in clips:
        a0, a1 = ins["at"], ins["at"] + ins["dur"]
        kept = [part for w, z in kept for part in cut_out(w, z, a0, a1)]
    return kept


def check_face_lines(live: list[CueRow], face_windows: list[list[float]]) -> list[FaceCheck]:
    """Does every `[FACE]` line that has a window sit inside a face window?"""
    face_check: list[FaceCheck] = []
    for r in live:
        if r["tag"] != "FACE":
            continue
        a, b = r["said_in"], r["said_out"]
        inside = sum(max(0.0, min(b, z) - max(a, w)) for w, z in face_windows)
        ok = inside >= (b - a) - 0.15                    # 0.15 s of slack: the switch can land on the first syllable
        face_check.append({"n": r["n"], "said_in": a, "said_out": b, "on_face_s": round(inside, 2), "ok": ok})
    return face_check


def off_camera(face_check: list[FaceCheck]) -> list[str]:
    """The `[FACE]` lines that are not on the full-camera scene: the video would show the screen share there. A FAIL, or a flag
    when Mike accepts it."""
    return [f"script line {c['n']} is a `[FACE]` line, but only {c['on_face_s']:.2f} s of its {c['said_out'] - c['said_in']:.2f} s "
            f"({mmss(c['said_in'])} to {mmss(c['said_out'])}) is on the full-camera scene (OBS not switched, or switched late): "
            "re-record it, retag it, or re-run with --allow-face-mismatch"
            for c in face_check if not c["ok"]]


def empty_window_flags(face_windows: list[list[float]], face_check: list[FaceCheck]) -> list[str]:
    """The face windows that hold no `[FACE]` line."""
    return [f"a full-camera window {mmss(w)} to {mmss(z)} ({z - w:.2f} s) holds no `[FACE]` line (a cover "
            "hides it; under a screen-share line it plays, his face centred)"
            for w, z in face_windows
            if not any(c["ok"] and w - 0.2 <= c["said_in"] and c["said_out"] <= z + 0.2 for c in face_check)]


def unsaid_flags(rows: list[CueRow]) -> list[str]:
    return [f"script line {r['n']} is a `[FACE]` line he did not say" for r in rows if r["status"] == "MISSING" and r["tag"] == "FACE"]
