"""mix_meter.py: what the music mix asks ffprobe and ffmpeg about a file: how long it is, and how loud."""
from __future__ import annotations

import re
import subprocess
from collections.abc import Sequence
from pathlib import Path


def probe(path: str | Path, entries: str, select: str | None = None) -> str:
    cmd = ["ffprobe", "-v", "error"] + (["-select_streams", select] if select else []) + ["-show_entries", entries, "-of", "csv=p=0", str(path)]
    return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()


def duration(path: str | Path) -> float:
    """The seconds of a file, 0.0 when they can't be read."""
    try:
        return float(probe(path, "format=duration").splitlines()[0])
    except Exception:
        return 0.0


def lufs_and_peak(path: Path) -> tuple[float | None, float | None]:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return (float(m[-1]) if m else None), (float(p[-1]) if p else None)


def window_lufs(path: Path, start: float | None = None, end: float | None = None, exclude: Sequence[tuple[float, float]] = ()) -> float | None:
    """Integrated LUFS of one window of `path` (start..end), or of the whole file with the `exclude` windows dropped
    (aselect on t, so the excluded audio never enters the meter). None when unmeasurable."""
    af = ""
    if exclude:
        af = "aselect='not(" + "+".join(f"between(t,{c0:.3f},{c1:.3f})" for c0, c1 in exclude) + ")',asetpts=N/SR/TB,"
    cmd = ["ffmpeg", "-hide_banner", "-nostats"]
    if start is not None:
        cmd += ["-ss", f"{start:.3f}", "-to", f"{end:.3f}"]
    cmd += ["-i", str(path), "-vn", "-af", af + "ebur128", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(m[-1]) if m else None
