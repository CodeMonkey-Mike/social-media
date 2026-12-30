"""bake_card_pauses.py puts every pause on a frame, so the voice stays where its sidecar says it is.

Before 2026-12-29 a pause could sit between two frames: the picture of each piece was then up to a frame longer than its sound,
and many pauses added up (robinhood: 29 pauses, 0.23 s)."""
import json
import shutil
import subprocess
import sys
from array import array
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import bake_card_pauses as B

SCRIPT = Path(B.__file__)
GAPS = [i + 0.713 for i in range(1, 13)]    # twelve silences of 0.2 s, none of them starting on a frame
needs_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="makes a real film; GitHub's check machine has no ffmpeg")


@pytest.fixture(scope="module")
def spine(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """14 s of tone with a silence in every second, under a black picture of 30 frames a second."""
    out = tmp_path_factory.mktemp("spine") / "spine.mp4"
    quiet = "+".join(f"between(t,{g},{g + 0.2})" for g in GAPS)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=black:s=64x36:r=30:d=14", "-f", "lavfi", "-i",
                    f"aevalsrc='if({quiet},0,0.3*sin(2*PI*440*t))':s=48000:d=14", "-c:v", "libx264", "-c:a", "aac", "-shortest", str(out)], check=True)
    return out


def last_tone_start(film: Path) -> float:
    """The second the sound comes back after the last silence, from the decoded samples (not by seeking, which is loose in AAC)."""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(film), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    loud = [abs(v) > 500 for v in array("h", raw)]
    end = len(loud) - loud[::-1].index(True)
    quiet = next(i for i in range(end - 400, 0, -1) if not any(loud[i - 400:i]))
    return quiet / 8000


@needs_ffmpeg
def test_twelve_pauses_do_not_move_the_voice(spine: Path, tmp_path: Path) -> None:
    out = tmp_path / "paused.mp4"
    cards = ",".join(f"{g + 0.1:.3f}@1.46:BRAAM-{i}" for i, g in enumerate(GAPS))
    r = subprocess.run([sys.executable, str(SCRIPT), str(spine), "--cards", cards, "--out", str(out)], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout + r.stderr
    side = json.loads(out.with_suffix(".json").read_text(encoding="utf-8"))
    for p in side["pauses"]:
        assert p["at"] * 30 == pytest.approx(round(p["at"] * 30), abs=1e-3)
        assert p["dur"] == pytest.approx(44 / 30, abs=1e-5) and p["dur_exact"] == 1.46
    # the tone after the LAST pause is exactly as much later as the sidecar says
    added = sum(p["dur"] for p in side["pauses"])
    assert last_tone_start(out) - last_tone_start(spine) == pytest.approx(added, abs=0.003)


@needs_ffmpeg
def test_a_hold_after_the_last_word_starts_on_a_frame_that_exists(tmp_path: Path) -> None:
    film = tmp_path / "end.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=black:s=64x36:r=30:d=4", "-f", "lavfi", "-i",
                    "aevalsrc='if(gt(t,3.6),0,0.3*sin(2*PI*440*t))':s=48000:d=4", "-c:v", "libx264", "-c:a", "aac", "-shortest", str(film)], check=True)
    at, where = B.snap(film, 3.95)
    assert at is not None and at <= 4 - 2 / 30 + 1e-6, where


@needs_ffmpeg
def test_the_clip_baker_keeps_the_frames_of_a_beat_pause(spine: Path, tmp_path: Path) -> None:
    """It reads the card baker's sidecar, whose 1.46 s is 1.466667 there: counted again from that number it was 45 frames, not 44."""
    clip, cards, out = tmp_path / "clip.mp4", tmp_path / "cards.json", tmp_path / "all.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(spine), "-t", "2", "-c", "copy", str(clip)], check=True)
    cards.write_text(json.dumps({"pause_s": 1.5, "pauses": [{"at": 2.8, "planned": 2.8, "dur": 1.466667, "dur_exact": 1.46, "beat": "BRAAM-1"}]}), encoding="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPT.with_name("bake_clip_insert.py")), str(spine), "--cards-json", str(cards), "--insert", f"5.8:{clip}:CLIP-1",
                        "--out", str(out)], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout + r.stderr
    beat = next(p for p in json.loads(out.with_suffix(".json").read_text(encoding="utf-8"))["pauses"] if p.get("beat"))
    assert beat["frames"] == 44 and beat["dur_exact"] == 1.46


def test_a_trough_too_short_for_a_frame_keeps_its_own_points() -> None:
    assert B.in_trough(1.001, 1.031, 30.0) == [1.001, 1.006, 1.011, 1.016, 1.021, 1.026, 1.031]
    assert B.in_trough(1.0, 1.1, 30.0) == [1.0, 1.033333, 1.066667, 1.1]
