"""The finished video has the recording's colours and its timing: a saturated recording goes through the real render."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

import card_overlays

needs_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="makes a real video; GitHub's check machine has no ffmpeg")
COLOUR = "0x1E8C96"            # the teal of his wall: BT.601 and BT.709 are far apart on it


def ff(*args: str) -> bytes:
    return subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True, capture_output=True).stdout


def probe(path: Path, entries: str) -> list[str]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", entries, "-of", "default=nw=1:nk=1", str(path)],
                         check=True, capture_output=True, text=True).stdout
    return out.split()


def as_hd(path: Path, x: int) -> list[int]:
    """The colour at column x as a player shows it: HD is read as BT.709."""
    return list(ff("-ss", "1", "-i", str(path), "-frames:v", "1", "-vf", f"scale=in_color_matrix=bt709:in_range=tv,format=rgb24,crop=2:2:{x}:100",
                   "-f", "rawvideo", "-"))[:3]


def no_levelling(_out: Path) -> None:
    """The loudness step is not what is tested here, and the demo is silent."""


@needs_ffmpeg
@pytest.mark.parametrize("labelled", [True, False])
def test_colours_and_times_stay_the_recordings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, labelled: bool) -> None:
    monkeypatch.setattr(card_overlays, "level_or_stop", no_levelling)
    spine, clip, out = tmp_path / "spine.mp4", tmp_path / "card.mp4", tmp_path / "out.mp4"
    tags = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"] if labelled else []
    label = f",{card_overlays.BT709_TAGS}" if labelled else ",setparams=colorspace=unknown:color_primaries=unknown:color_trc=unknown"
    ff("-f", "lavfi", "-i", f"color={COLOUR}:s=640x360:r=30:d=2", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo:d=2",
       "-vf", f"format=rgb24,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p{label},settb=1/15360,setpts=N*512+gte(N\\,20)*323", "-c:v", "libx264", "-crf", "4",
       *tags, "-video_track_timescale", "15360", "-enc_time_base", "1:15360", "-fps_mode", "passthrough", "-c:a", "aac", str(spine))
    ff("-f", "lavfi", "-i", f"color={COLOUR}:s=320x360:r=30:d=1", "-c:v", "libx264", "-crf", "4", "-pix_fmt", "yuv444p", str(clip))
    assert (probe(spine, "stream=color_space") == ["bt709"]) is labelled
    card_overlays.render({"spine": spine, "out": out, "region": {"x": 0, "y": 0, "w": 320, "h": 360},
                          "cards": [{"id": "c", "kind": "clip", "src": clip, "in": 0.5, "out": 1.5}]}, 30)
    want = as_hd(spine, 500)
    for x in (100, 500):                       # the card, and the recording beside it
        assert all(abs(a - b) <= 2 for a, b in zip(as_hd(out, x), want)), (x, as_hd(out, x), want)
    assert probe(out, "stream=color_space,color_transfer,color_primaries") == ["bt709"] * 3
    times = [[float(t) for t in probe(f, "frame=pts_time")] for f in (spine, out)]
    assert times[0][20] - times[0][19] > 0.05                                    # the join in the recording is really there
    assert max(abs(a - b) for a, b in zip(*times, strict=True)) < 0.001
