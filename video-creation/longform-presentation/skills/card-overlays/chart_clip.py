"""chart_clip.py: the clip of an animated chart page, rendered for exactly its window by html_clip.py (Playwright, frame by
frame at setT(f / fps)). A part of cover_runs.py."""
import subprocess
import sys
from pathlib import Path

from video_probe import probe

HERE = Path(__file__).resolve().parent


def newest_change(page: Path) -> float:
    """The newest change to an animated chart page OR the files it loads from its own folder (a shared .js / .css / data
    .json next to it): editing a shared file must re-render the clip too (longest-bear, 2026-11-25)."""
    return max(f.stat().st_mtime for f in page.parent.iterdir() if f.is_file() and f.suffix in (".html", ".js", ".css", ".json"))


def is_current(clip: Path, page: Path, frames: int) -> bool:
    """Whether the clip already there is newer than its page and exactly this long."""
    return clip.is_file() and clip.stat().st_mtime >= newest_change(page) and (probe(clip, "stream=nb_frames") or ["0"])[0] == str(frames)


def render_page(page: Path, clip: Path, frames: int, size: tuple[int, int], fps: int) -> None:
    rc = subprocess.run([sys.executable, "-u", str(HERE / "html_clip.py"), str(page), "--frames", str(frames), "--fps", str(fps), "--size", f"{size[0]}x{size[1]}", "--crf", "10", "--out", str(clip)]).returncode
    if rc or not clip.is_file():
        sys.exit(f"html_clip.py failed on {page}")
