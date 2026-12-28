"""Pins how lint_as_recorded.py counts FACE windows: a normal video needs at least one, a narrator-only one (--face-max 0) none.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/skills/doc-reference/test_lint_as_recorded.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lint_as_recorded as L  # noqa: E402

DOC = """\
**Final spine:** x
**Transcript (cue source):** x
**Timecode chain:** x

## FACE windows
| # | start-end | beat |
|---|---|---|
{row}
## Whisper mishears to FIX
none

## AS-RECORDED beats
### CH1
| TC | as recorded | vs screenplay |
|---|---|---|
| 0.0 | "hello" | KEPT |

## Divergences from SCREENPLAY.md
none

## Flags carried into the edit
none
"""
NO_FACE = DOC.format(row="| none | none | narrator only |\n")
ONE_FACE = DOC.format(row="| 1 | 2.0-4.0 | CH1 Beat 1 |\n")
NO_ROWS = "no FACE window rows (| # | start-end | ... |)"


@pytest.mark.parametrize(("doc", "face_max", "fails"), [
    (NO_FACE, 0, []),                                                          # narrator only: every scene a cover
    (NO_FACE, None, [NO_ROWS]),
    (NO_FACE, 3, [NO_ROWS]),                                                   # a budget is not permission to have none
    (ONE_FACE, None, []),
    (ONE_FACE, 0, ["1 FACE windows; this video allows at most 0"]),
])
def test_face_windows(doc: str, face_max: int | None, fails: list[str]) -> None:
    assert L.lint(doc, duration=10.0, face_max=face_max)[0] == fails
