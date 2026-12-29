"""Only an EDIT that is uploaded as it is goes to YouTube's level here; any other is leveled later, once, by its own tool.

desilence.py takes over stdout when it is imported, which a test runner's capture does not survive, so each case runs in a
Python of its own. No ffmpeg: the leveling is a stand-in that says what it was given."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
RUN = """
import sys
sys.path.insert(0, sys.argv[1])
import desilence_preset as P
P.level_or_stop = lambda path: print("leveled", path.name)
P.finish(sys.argv[2], sys.argv[3])
"""


@pytest.mark.parametrize(("folder", "leveled"), [("desilence-only", True), ("standard", False), ("deck-lecture", False), ("vscode-coding", False)])
def test_which_edit_is_leveled(folder: str, leveled: bool):
    media = HERE / "media" / folder / "what-to-buy"
    r = subprocess.run([sys.executable, "-c", RUN, str(HERE), str(media / "take.mkv"), str(media / "what-to-buy EDIT.mp4")],
                       capture_output=True, text=True, check=True)
    assert ("leveled what-to-buy EDIT.mp4" in r.stdout) is leveled
    assert "out = " in r.stdout
