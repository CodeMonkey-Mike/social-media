"""middle_frame.py: takes the picture from the middle of a clip, which visual-qa judges the clip by."""
import subprocess
from pathlib import Path
from typing import Optional

from media_probe import probe_duration


def mid_frame(video: Path, dest: Path) -> Optional[Path]:
    """`dest`, or None when ffmpeg made no picture. The first one is taken of a clip ffprobe can't measure."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    d = probe_duration(video) or 0.0
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{d / 2:.3f}", "-i", str(video), "-frames:v", "1", str(dest)],
                       capture_output=True, text=True)
    return dest if r.returncode == 0 and dest.is_file() else None
