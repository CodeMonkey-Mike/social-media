"""A quiet video is brought to YouTube's level with its picture untouched, and a quiet one never passes the check."""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from youtube_level import level_fault, level_filter_to_match, level_for_youtube, measure, raise_to_target  # noqa: E402

needs_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="makes a real video; GitHub's check machine has no ffmpeg")
SCRIPT = Path(__file__).resolve().parent / "youtube_level.py"


def video(path: Path, volume_db: float) -> Path:
    """4 s of picture with a pulsing tone at a volume."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=64x64:r=30:d=4", "-f", "lavfi", "-i",
                    "sine=f=440:r=48000:d=4", "-af", f"tremolo=f=3:d=0.7,volume={volume_db}dB", "-c:v", "libx264", "-c:a", "aac",
                    str(path)], check=True)
    return path


def picture(path: Path) -> str:
    return subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v", "-c", "copy", "-f", "md5", "-"],
                          capture_output=True, text=True, check=True).stdout


@needs_ffmpeg
def test_a_quiet_video_is_raised_and_its_picture_is_untouched(tmp_path: Path):
    f = video(tmp_path / "quiet.mp4", -8)
    before = picture(f)
    assert level_fault(measure(f)[0]) is not None
    raise_to_target(f)
    lufs, peak = measure(f)
    assert level_fault(lufs) is None
    assert peak is not None and peak < -0.5
    assert picture(f) == before
    assert list(tmp_path.iterdir()) == [f]


@needs_ffmpeg
def test_a_video_at_the_target_is_left_alone(tmp_path: Path):
    f = video(tmp_path / "v.mp4", -8)
    raise_to_target(f)
    done = f.read_bytes()
    assert "left as it is" in raise_to_target(f)
    assert f.read_bytes() == done


@pytest.mark.parametrize(("lufs", "ok"), [(-14.0, True), (-14.9, True), (-13.2, True), (-15.2, False), (-22.7, False), (-10.0, False),
                                          (None, False), (-70.0, False)])
def test_what_passes(lufs: float | None, ok: bool):
    assert (level_fault(lufs) is None) is ok


@needs_ffmpeg
def test_the_command_fails_on_a_quiet_file(tmp_path: Path):
    f = video(tmp_path / "quiet.mp4", -8)
    r = subprocess.run([sys.executable, str(SCRIPT), "check", str(f)], capture_output=True, text=True)
    assert r.returncode == 1 and "LOUDNESS FAIL" in r.stdout


@needs_ffmpeg
def test_sound_from_the_quiet_recording_matches_its_leveled_video(tmp_path: Path):
    quiet, final = video(tmp_path / "edit.mp4", -8), video(tmp_path / "final.mp4", -8)
    assert level_for_youtube(final) is None
    got, want = measure(quiet, level_filter_to_match(quiet, final))[0], measure(final)[0]
    assert got is not None and want is not None and abs(got - want) <= 0.3
