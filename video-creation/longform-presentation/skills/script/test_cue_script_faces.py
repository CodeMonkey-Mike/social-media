"""Pins the face-scene check of cue_script.py while it is cut into modules (Mike's order D3-1, roadmap D3): is every `[FACE]`
line on the full-camera scene, which full-camera windows hold no such line, and the black bars of a spliced clip that are no
face window. It runs `cue_script.main()` on a made-up project with the face detection replaced (fake_cue_script.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/script/test_cue_script_faces.py
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from fake_cue_script import CLIPS, Demo, clip, face, names, share

LINE = names("a", 8)                    # said from 10.0 to 13.1
ELSE = names("b", 8)                    # said from 20.0 to 23.1


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    """A `[FACE]` line said from 10.0 to 13.1, and a line over the screen share from 20.0 to 23.1."""
    demo = Demo(tmp_path, monkeypatch)
    demo.script(face(LINE), share(ELSE))
    demo.said((10.0, LINE), (20.0, ELSE))
    return demo


def cued(demo: Demo, *windows: tuple[float, float], options: tuple[str, ...] = ()) -> dict[str, Any]:
    demo.outside.faces = list(windows)
    return demo.cues("--spine", str(demo.spine), *options)


def empty(start: str, end: str, length: str) -> str:
    return (f"a full-camera window {start} to {end} ({length} s) holds no `[FACE]` line (a cover hides it; under a screen-share line it "
            "plays, his face centred)")


def off_camera(n: int, inside: str, length: str, start: str, end: str) -> str:
    return (f"script line {n} is a `[FACE]` line, but only {inside} s of its {length} s ({start} to {end}) is on the full-camera scene (OBS "
            "not switched, or switched late): re-record it, retag it, or re-run with --allow-face-mismatch")


# ---------------------------------------------------------------- the lines


@pytest.mark.parametrize(("windows", "on_face", "ok"), [
    ([(9.8, 13.4)], 3.1, True),
    ([(10.14, 13.1)], 2.96, True),                          # 0.15 s of slack: the switch lands on the first syllable
    ([(10.16, 13.1)], 2.94, False),
    ([(10.1234, 13.1)], 2.98, True),                        # kept to 0.01 s
    ([(9.0, 11.0), (11.1, 14.0)], 3.0, True),               # two windows count together
    ([(9.0, 11.0), (12.0, 14.0)], 2.1, False),
    ([(1.0, 2.0), (15.0, 16.0)], 0.0, False),
])
def test_a_face_line_sits_on_the_full_camera_scene(demo: Demo, windows: list[tuple[float, float]], on_face: float, ok: bool) -> None:
    cues = cued(demo, *windows)
    assert cues["face_windows"] == [list(w) for w in windows]
    assert cues["face_check"] == [{"n": 4, "said_in": 10.0, "said_out": 13.1, "on_face_s": on_face, "ok": ok}]
    assert cues["problems"] == ([] if ok else [off_camera(4, f"{on_face:.2f}", "3.10", "0:10.00", "0:13.10")])
    assert cues["machine"].endswith(f" faces={len(windows)}")


def test_a_spine_with_no_full_camera_scene(demo: Demo) -> None:
    """The seconds on it are a whole 0 then."""
    cues = cued(demo)
    assert '"on_face_s": 0,\n' in demo.text("cues.json")
    assert cues["problems"] == [off_camera(4, "0.00", "3.10", "0:10.00", "0:13.10")]
    assert demo.section("5b") == ["- no full-camera window found in the spine",
                                  "- script line 4 `[FACE]`, said 0:10.00 to 0:13.10: **only 0.00 s on the full-camera scene**"]


def test_a_mismatch_mike_accepts_is_a_flag(demo: Demo) -> None:
    """The accepted lines come first, then the windows that hold no line, then the lines he did not say."""
    demo.script(face("nobody says this"), face(LINE), share(ELSE), face(f"{names('c', 8)}"))
    demo.said((10.0, LINE), (20.0, ELSE), (75.0, names("c", 8)))
    demo.outside.length = "80"
    flags = [off_camera(5, "1.00", "3.10", "0:10.00", "0:13.10"), off_camera(7, "0.00", "3.10", "1:15.00", "1:18.10"),
             empty("0:12.10", "0:14.00", "1.90"), empty("1:05.50", "1:06.00", "0.50"), "script line 4 is a `[FACE]` line he did not say"]
    cues = cued(demo, (12.1, 14.0), (65.5, 66.0), options=("--allow-face-mismatch",))
    assert (cues["flags"], cues["problems"], cues["allow_face_mismatch"]) == (flags, [], True)
    cues = cued(demo, (12.1, 14.0), (65.5, 66.0))
    assert (cues["flags"], cues["problems"], cues["allow_face_mismatch"]) == (flags[2:], flags[:2], False)


def test_a_face_line_he_did_not_say_is_a_flag(demo: Demo) -> None:
    demo.script(face("nobody says this"), share(ELSE))
    cues = cued(demo)
    assert (cues["flags"], cues["problems"], cues["face_check"]) == (["script line 4 is a `[FACE]` line he did not say"], [], [])
    assert "5b" not in demo.text("CUE-REPORT.md")


# ---------------------------------------------------------------- the windows


@pytest.mark.parametrize(("window", "rest", "holds"), [
    ((10.14, 13.1), None, True),
    ((10.19, 13.1), (10.0, 10.1), True),
    ((10.21, 13.1), (10.0, 10.1), False),
    ((10.0, 12.91), (13.0, 13.1), True),
    ((10.0, 12.89), (13.0, 13.1), False),
])
def test_how_far_a_line_may_stick_out_of_its_window(demo: Demo, window: tuple[float, float], rest: tuple[float, float] | None, holds: bool) -> None:
    """The line is on the full-camera scene, a short gap left out; the window holds it with 0.2 s to spare at each end."""
    cues = cued(demo, window, *([rest] if rest else []))
    assert cues["face_check"][0]["ok"] is True
    start = f"a full-camera window 0:{window[0]:05.2f} "
    assert any(f.startswith(start) for f in cues["flags"]) is not holds


def test_a_window_around_a_line_that_is_off_camera_is_flagged_too(demo: Demo) -> None:
    demo.script(face(f"{LINE} {names('x', 1)}"), share(ELSE))
    cues = cued(demo, (9.95, 12.9))
    assert (cues["face_check"][0]["ok"], cues["flags"]) == (False, [empty("0:09.95", "0:12.90", "2.95")])


# ---------------------------------------------------------------- the clips


@pytest.mark.parametrize(("found", "left"), [
    ((9.0, 14.0), [[9.0, 14.0]]),                            # before the clips
    ((21.0, 25.0), [[21.0, 25.0]]),
    ((9.0, 15.0), [[9.0, 15.0]]),                            # up to their start, and from their end on
    ((21.0, 22.0), [[21.0, 22.0]]),
    ((16.0, 18.0), []),                                      # a clip with black bars of its own
    ((15.0, 21.0), []),
    ((9.0, 17.0), [[9.0, 15.0]]),
    ((17.0, 25.0), [[21.0, 25.0]]),
    ((9.0, 25.0), [[9.0, 15.0], [21.0, 25.0]]),
])
def test_a_clip_is_never_a_face_window(demo: Demo, found: tuple[float, float], left: list[list[float]]) -> None:
    """The clips play from 15 to 21."""
    demo.script(face(LINE), CLIPS, share(ELSE))
    demo.said((10.0, LINE), (22.0, ELSE))
    demo.inserts(clip(15.0, 6.0, after=4, line=5))
    cues = cued(demo, found)
    assert (cues["face_windows"], cues["machine"].split()[-1]) == (left, f"faces={len(left)}")


def test_every_clip_is_cut_out(demo: Demo) -> None:
    demo.script(face(LINE), CLIPS, share(ELSE), CLIPS)
    demo.said((10.0, LINE), (20.0, ELSE))
    demo.inserts(clip(15.0, 2.0, after=4, line=5), clip(24.0, 3.0, after=6, line=7))
    assert cued(demo, (9.0, 30.0))["face_windows"] == [[9.0, 15.0], [17.0, 24.0], [27.0, 30.0]]
