"""rejected_assets.py: moves the asset files visual-qa rejected out of the assets folder, so that they are built again."""
import shutil
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, Optional


def _free_place(f: Path, rej: Path) -> Path:
    """Where the file can go in `rej` without overwriting an earlier try of the same name."""
    dest = rej / f.name
    n = 1
    while dest.exists():
        n += 1
        dest = rej / f"{f.stem}.try{n}{f.suffix}"
    return dest


def reject_qa_fails(fails: Sequence[Mapping[str, Any]], files: Sequence[tuple[Optional[Path], Path]], rej: Path) -> list[str]:
    """Move every asset file whose visual-qa verdict is a FAIL into `rej` (`files` = (file, shown) pairs; a video is judged by
    its .mid.png), so the run's re-drive rebuilds ONLY that gap with the verdict as the builder's feedback. Left in place, the
    supervisor's automatic re-drive found every file present, re-judged the same file and failed identically: the retry was a
    no-op and the run sat failed overnight (inference vertical + only-18 short, 2026-10-27). Returns the moved file names."""
    bad = {Path(str(a.get("path", ""))).name for a in fails}
    moved = []
    for f, shown in files:
        if Path(shown).name in bad and f is not None and f.is_file():
            rej.mkdir(parents=True, exist_ok=True)
            shutil.move(str(f), str(_free_place(f, rej)))
            moved.append(f.name)
    return moved
