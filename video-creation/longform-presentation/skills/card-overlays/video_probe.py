"""video_probe.py: what ffprobe says of a video file. A part of cover_runs.py."""
import subprocess
from pathlib import Path


def probe(path: Path, entries: str, stream: bool = True) -> list[str]:
    """The values ffprobe gives for these entries, of the picture stream or (stream=False) of the whole file."""
    r = subprocess.run(["ffprobe", "-v", "error"] + (["-select_streams", "v:0"] if stream else []) + ["-show_entries", entries, "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True)
    return r.stdout.split()


def frame_size(path: Path) -> tuple[int, int]:
    w, h = (int(v) for v in probe(path, "stream=width,height")[:2])
    return w, h


def frame_count(path: Path) -> int:
    """How many frames the file says it holds; 0 when ffprobe gives no number."""
    return int((probe(path, "stream=nb_frames") or ["0"])[0])
