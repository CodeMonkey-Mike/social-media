"""face_windows.py: reads where Mike is visible on the final spine: each window's seconds and, in a mixed video, its kind."""
import re
from pathlib import Path
from typing import NamedTuple, Optional

import common as C   # it puts scripts/ on the path, where the next line's module is
from script_types import WindowRow


class FaceWindows(NamedTuple):
    """The windows in the order of AS-RECORDED.md."""
    spans: list[tuple[float, float]]    # each window's start and end, in seconds of the final spine
    kinds: Optional[list[WindowRow]]    # the same windows with their kinds; None in a video with one kind only


def _rows_with_seconds(as_recorded: str) -> list[tuple[float, float]]:
    """The start and end in each table row that begins `| <number> | <seconds> - <seconds> |`."""
    return [(float(m.group(1)), float(m.group(2))) for m in
            re.finditer(r"^\|\s*\d+\s*\|\s*(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*\|", as_recorded, re.M)]


def windows_in_table(proj: Path) -> list[tuple[float, float]]:
    """FACE windows from AS-RECORDED.md's table, whatever the video's face mode. Empty without the document."""
    ar = C.doc(proj, "as_recorded")
    return _rows_with_seconds(ar.read_text(encoding="utf-8")) if ar.is_file() else []


def read_face_windows(proj: Path, scope: str) -> FaceWindows:
    """Raises C.WindowKindError when a mixed video's kinds can't be read."""
    if C.face_mode(proj) == "mixed":   # house rule #1c: each visible window's kind, from the ONE source (scripts/window_kinds.py)
        wins = C.visible_windows(proj, scope)
        return FaceWindows([(w["a"], w["z"]) for w in wins], wins)
    # face windows from AS-RECORDED (measured from the picture there); fallback: none
    return FaceWindows(windows_in_table(proj), None)
