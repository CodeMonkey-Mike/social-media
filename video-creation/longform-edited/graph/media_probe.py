"""media_probe.py: asks ffprobe about a media file."""

import subprocess
from pathlib import Path
from typing import Optional


def ffprobe_values(path: Path, *entries: str) -> list[str]:
    """The values ffprobe prints for `entries` ("stream=r_frame_rate"), one for each line. Empty when it can't tell."""
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", ",".join(entries),
             "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        return [line.strip() for line in out.stdout.splitlines() if line.strip()]
    except Exception:
        return []


def probe_duration(path: Path) -> Optional[float]:
    """The file's length in seconds, or None when ffprobe can't tell."""
    v = ffprobe_values(path, "format=duration")
    try:
        return float(v[0])
    except Exception:
        return None


def carries_audio(video: Path) -> bool:
    """Whether the file has an audio stream."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type",
                        "-of", "csv=p=0", str(video)], capture_output=True, text=True)
    return "audio" in (r.stdout or "")


def count_frames(video: Path) -> Optional[int]:
    """How many pictures the film has, or None when ffprobe can't tell."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                        "stream=nb_read_packets", "-of", "csv=p=0", str(video)], capture_output=True, text=True)
    try:
        return int((r.stdout or "").strip().splitlines()[0])
    except (ValueError, IndexError):
        return None
