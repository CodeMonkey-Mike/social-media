"""whiteboard_stills.py: looks after the stills a whiteboard beat's builder shoots of it, in the beat's QA folder."""
import shutil
from datetime import datetime
from pathlib import Path


def stills_in(qa_dir: Path) -> list[Path]:
    return sorted(p for p in qa_dir.glob("*.png") if p.is_file()) if qa_dir.is_dir() else []


def _stamp() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def set_aside(qa_dir: Path) -> None:
    """Moves the stills of an earlier build into a folder of their own beside the new ones."""
    old = stills_in(qa_dir)
    if old:
        aside = qa_dir / f"_old-{_stamp()}"
        aside.mkdir(parents=True, exist_ok=True)
        for s in old:
            shutil.move(str(s), str(aside / s.name))
