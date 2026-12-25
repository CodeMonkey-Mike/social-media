"""spine_length.py: asks ffprobe how long the spine is (a part of cue_script.py; script.md, step 6)."""
import subprocess
from pathlib import Path


def duration_of(spine: str | Path) -> float | None:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(spine)], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None
