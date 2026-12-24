"""music_source.py: finds the music file a plan names."""
from pathlib import Path
from typing import Optional

import common as C


def resolve_music(path_str: str) -> Optional[Path]:
    """The file, by its full path, or from the repo root, or from the music folder. None when it is in none of them."""
    p = Path(str(path_str))
    for cand in ([p] if p.is_absolute() else [C.REPO_ROOT / p, C.REPO_ROOT / "video-creation" / "assets" / "music" / p]):
        if cand.is_file():
            return cand
    return None
