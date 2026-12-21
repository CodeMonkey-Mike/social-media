"""face_swap_batch.sidecar_single when ffprobe can't read the returned clip (order D1-8, ticket T13, 2026-12-21).

sidecar_single ran ffprobe for the retimed clip's duration and frame count and ignored its return code: a failed
ffprobe left only its error text, and the function crashed a few lines later on float(...). Now a failed ffprobe, or
an answer whose duration isn't a number, stops the batch with the file's own SWAP-WINDOW FAIL line (the window, the
clip, ffprobe's exit code and its output), and no sidecar JSON is written. A good answer writes the same sidecar as
before.

face_swap_batch is imported for real: its top level is imports, two constants and definitions (script_types, which it
imports, holds types only). Its run() is faked, so no ffprobe starts. The project is a temp folder holding one made-up
source JSON; the clip is a path that is never created.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/scripts/test_face_swap_sidecar.py
"""
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import face_swap_batch as fsb

NAME, W0, W1 = "F2", 28.3, 31.233


def project(tmp: Path) -> Path:
    """A made-up project folder with the one file sidecar_single reads before ffprobe: the window's source JSON."""
    swap = tmp / "assets" / "face-swap"
    swap.mkdir(parents=True)
    (swap / f"{NAME}-raw-for-higgsfield.json").write_text(json.dumps({"window_starts_at_clip_s": 0.9}), encoding="utf-8")
    return tmp


def sidecar(proj: Path, rc: int, said: str) -> object:
    """sidecar_single for window F2, with ffprobe answering `said` and exiting `rc`."""
    clip = proj / "assets" / "face-swap" / f"{NAME}-higgsfield-bg-swap.mp4"

    def run(cmd: list[str]) -> tuple[int, str]:
        assert cmd[0] == "ffprobe" and cmd[-1] == str(clip), cmd
        return rc, said

    with patch.object(fsb, "run", run):
        return fsb.sidecar_single(proj, NAME, W0, W1)


def test_a_failed_ffprobe_stops_with_the_fail_line_and_writes_no_sidecar(tmp_path: Path) -> None:
    proj = project(tmp_path)
    clip = proj / "assets" / "face-swap" / f"{NAME}-higgsfield-bg-swap.mp4"
    # the last case fails ffprobe's exit code alone: its answer parses, so only the return-code check can stop it
    for rc, said in ((1, f"{clip}: No such file or directory\n"), (0, ""), (0, "N/A,240\n"), (1, "8.008000,240\n")):
        out = io.StringIO()
        try:
            with redirect_stdout(out):
                sidecar(proj, rc, said)
        except SystemExit as e:
            line = out.getvalue().strip()
            assert e.code == 1, (rc, said, e.code)
            assert line.startswith(f"SWAP-WINDOW FAIL name={NAME} sidecar: ") and str(clip) in line, line
            assert f"exit {rc}" in line and (said.strip() or "(no output)") in line, line
        else:
            raise AssertionError(f"ffprobe exit {rc} answering {said!r} did not stop the batch")
        assert not (proj / "assets" / "face-swap" / f"{NAME}-higgsfield-bg-swap.json").exists(), (rc, said)


def test_a_good_answer_writes_the_same_sidecar_as_before(tmp_path: Path) -> None:
    proj = project(tmp_path)
    swap = proj / "assets" / "face-swap"
    clip = swap / f"{NAME}-higgsfield-bg-swap.mp4"
    # ffprobe prints a stream's fields in its own order, duration before nb_frames, whatever order -show_entries names
    for retime in ({}, {"residual_ms": 12}):
        if retime:
            clip.with_suffix(".retime.json").write_text(json.dumps(retime), encoding="utf-8")
        for said, frames, secs in (("8.008000,240\n", 240, 8.008), ("8.0,N/A\n", None, 8.0), ("8.0\n", None, 8.0)):
            want = {"name": NAME, "clip": str(clip), "clip_frames": frames, "clip_s": secs, "fps": 30,
                    "window_s": [W0, W1], "window_frames": [849, 937], "window_starts_at_clip_s": 0.9,
                    "window_starts_at_clip_frame": 27, "built_from": "one generation (window under ~8 s)",
                    "retime": retime}
            assert sidecar(proj, 0, said) == want, said
            assert (swap / f"{NAME}-higgsfield-bg-swap.json").read_text(encoding="utf-8") == json.dumps(want, indent=2)
