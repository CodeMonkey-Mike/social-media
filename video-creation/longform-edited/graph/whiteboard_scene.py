"""whiteboard_scene.py: finds what the Remotion repo holds of a whiteboard beat: the file of its scene, and its composition in
Root.tsx."""
import hashlib
import sys
from pathlib import Path
from typing import Optional

import common as C

if str(C.REPO_ROOT / "scripts") not in sys.path:   # sibling_repos.py is in the repo's scripts/ folder, not in this one
    sys.path.append(str(C.REPO_ROOT / "scripts"))
from sibling_repos import remotion_dir  # noqa: E402  the Remotion repo

WB_BEATS_DIR = remotion_dir() / "src" / "whiteboard" / "beats"
ROOT_TSX = remotion_dir() / "src" / "Root.tsx"


def scene_file(comp: str) -> Path:
    return WB_BEATS_DIR / (comp + ".tsx")


def scene_hash(comp: str) -> Optional[str]:
    """What the scene's file holds, as a short hash. None when there is no file."""
    path = scene_file(comp)
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16] if path.is_file() else None


def is_registered(comp: str) -> bool:
    """Whether Root.tsx has a composition of this name."""
    try:
        root = ROOT_TSX.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    return f'id="{comp}"' in root or f"id='{comp}'" in root or f"id={{'{comp}'}}" in root
