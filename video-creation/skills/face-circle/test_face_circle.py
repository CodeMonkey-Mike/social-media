"""The circle follows his face: it keeps him near the middle, stays inside the webcam, and starts on the spine's own frame."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import face_circle  # noqa: E402
import face_track  # noqa: E402
from face_track import Face  # noqa: E402

CAM = (548, 680)
needs_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="makes a real video; GitHub's check machine has no ffmpeg")


def lean(left: float, right: float, seconds: float = 8) -> face_track.Floats:
    """His face (210 px wide) going slowly from one side to the other and back."""
    t = np.linspace(0, 2 * np.pi, round(seconds * 30))
    x = (left + right) / 2 - np.cos(t) * (right - left) / 2
    return np.stack([x, np.full_like(x, 285), np.full_like(x, 210)], axis=1)


def test_his_face_stays_near_the_middle_when_he_leans():
    track = lean(230, 320)
    side = face_track.square_side(track, CAM)
    still, follows = face_track.swing(track, face_track.follow(track, side, CAM, 30), side)
    assert still > 0.19
    assert follows < still / 3


def test_the_square_never_goes_further_past_the_webcam_than_allowed():
    track = lean(120, 440)
    side = face_track.square_side(track, CAM)
    corners = face_track.follow(track, side, CAM, 30)
    room = face_track.MAX_STRETCH * side + 1e-6
    assert corners[:, 0].min() >= -room
    assert corners[:, 0].max() <= CAM[0] - side + room


def test_the_square_moves_without_a_jerk():
    """A shaky face (4 px of noise a frame) gives a calm picture."""
    track = lean(230, 320)
    track[:, 0] += np.random.default_rng(1).normal(0, 4, len(track))
    corners = face_track.follow(track, 456, CAM, 30)
    assert np.abs(np.diff(corners[:, 0], n=2)).max() < 0.5


def test_his_face_is_never_wider_than_the_webcam_allows():
    assert face_track.square_side(np.array([[270.0, 340.0, 400.0]]), CAM) == 548


def test_a_frame_without_a_face_sits_between_its_neighbours():
    assert face_track.fill_gaps([Face(100, 50, 200), None, Face(120, 70, 200)])[1].tolist() == [110, 60, 200]


def test_no_face_at_all_is_an_error():
    with pytest.raises(ValueError, match="is --cam his webcam"):
        face_track.fill_gaps([None, None])


def test_a_cut_face_is_counted():
    track = np.array([[228.0, 228.0, 210.0], [400.0, 228.0, 210.0]])
    assert face_track.cut_off(track, np.zeros((2, 2)), 456) == [1]


@pytest.mark.parametrize(("missing", "cut", "got", "said"), [
    (0, 0, 100, []),
    (10, 0, 100, []),
    (11, 0, 100, ["no face in 11 of 100 frames: check --cam"]),
    (0, 3, 100, ["the circle's edge cuts his face in 3 frames"]),
    (0, 0, 90, ["the video ends 10 frames before his last word does"]),
])
def test_what_makes_a_circle_unusable(missing: int, cut: int, got: int, said: list[str]):
    assert face_circle.problems_of(missing, cut, got, 100) == said


def test_the_circles_come_from_the_cues_or_by_hand(tmp_path: Path):
    cues = tmp_path / "cues.json"
    cues.write_text(json.dumps({"face_circles": [{"tIn": 60.62, "tOut": 66.68, "lines": [66]}]}), encoding="utf-8")
    assert face_circle.circles_of(cues, []) == [(60.62, 66.68, [66])]
    assert face_circle.circles_of(None, ["1.5-4"]) == [(1.5, 4.0, [])]


def test_a_clip_has_room_for_the_pop_and_the_way_out():
    start, count = face_circle.frames_of(face_circle.Circle(60.62, 66.68, []))
    assert (start, start + count) == (1810, 2018)
    assert face_circle.frames_of(face_circle.Circle(0.1, 2.0, []))[0] == 0


@needs_ffmpeg
@pytest.mark.parametrize("start", [1, 37])
def test_the_first_picture_is_the_spines_picture_of_that_second(tmp_path: Path, start: int):
    """Picture n of the made-up spine is n steps of grey. Its clock starts 0.021 s late, as the real spine's does, so the picture
    nearest to second k / 30 is number k - 1."""
    spine = tmp_path / "spine.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=black:s=64x64:r=30:d=3,geq=lum='16+2*N':cb=128:cr=128",
                    "-f", "lavfi", "-i", "sine=d=3", "-vf", "settb=1/30000,setpts=PTS+630", "-fps_mode", "passthrough", "-enc_time_base", "1:30000",
                    "-video_track_timescale", "30000", "-c:v", "libx264", "-crf", "1", "-c:a", "aac", str(spine)], check=True)
    late = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=start_time", "-of", "csv=p=0", str(spine)],
                          capture_output=True, text=True, check=True).stdout
    assert float(late) == pytest.approx(0.021)
    shown = [f.mean() for f in face_circle.read_frames(spine, (0, 0, 64, 64), start, 10)]
    levels = [n * 2 * 255 / 219 for n in range(start - 1, start + 9)]
    assert len(shown) == 10
    assert np.abs(np.array(shown) - levels).max() < 1.1


@needs_ffmpeg
def test_the_clip_keeps_his_colours(tmp_path: Path):
    """A teal wall stays teal: the clip says it is BT.709, as the recordings are, and a player that trusts it gets the colour back."""
    teal = np.full((64, 64, 3), (10, 130, 150), np.uint8)
    clip = tmp_path / "clip.mp4"
    face_circle.write_clip(iter([teal] * 3), np.zeros((3, 2)), 64, clip)
    tags = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=color_range,color_space,color_transfer,color_primaries",
                           "-of", "csv=p=0", str(clip)], capture_output=True, text=True, check=True).stdout.strip()
    assert tags == "tv,bt709,bt709,bt709"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(clip), "-vf", "scale=in_color_matrix=bt709", "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    assert np.abs(np.frombuffer(raw, np.uint8).reshape(-1, 3).mean(axis=0) - (10, 130, 150)).max() < 4
