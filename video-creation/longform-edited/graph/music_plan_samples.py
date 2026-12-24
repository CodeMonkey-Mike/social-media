"""music_plan_samples.py: makes the made-up music plan, and the made-up video it is for, that the tests of the music stage
work on.

A video of 100 seconds in three chapters, and a clean plan with one bed for each: one file that is long enough, one that
loops, and one named by its full path. `cover_plan_samples.changed()` breaks a plan in named places. Only tests import this
module: no graph does.
"""
from pathlib import Path
from typing import Any

import common as C

Plan = dict[str, Any]

SPINE = "spine/ALL.d.desilenced.mp4"
DURATION = 100.0
HEADERS = ('### CH1 - THE HOOK (0.00-40.00) · card OFF · Bed A\n'
           '### CH2 - THE DUMP (40.00-70.00) · card ON "WHY IT DUMPED" · Bed B\n'
           '### CH3 - THE END (70.00-100.00) · card OFF · Bed C\n')

# the three music files: the plan names the first from the repo root, the second from the music folder, the third in full
MUSIC = C.REPO_ROOT / "video-creation" / "assets" / "music"
FULL_PATH = str(Path(MUSIC.anchor) / "made-up" / "three.wav")
ONE, TWO, THREE = MUSIC / "Made Up" / "one.mp3", MUSIC / "Made Up" / "two.mp3", Path(FULL_PATH)
LENGTHS = {ONE: 50.0, TWO: 20.0, THREE: 40.0}   # in seconds


def clean() -> Plan:
    """A plan without a fault: CH1 plays one file through, CH2 loops a shorter one, CH3 plays a section."""
    return {
        "track": "one", "hard_hits": [], "energy_profile": "low, high, low",
        "beds": [
            {"chapter": "CH1", "span": [0.0, 39.5], "source_file": "video-creation/assets/music/Made Up/one.mp3", "source_in": 5.0,
             "cover": "oneshot", "level_db_under_vo": -18.0},
            {"chapter": "CH2", "span": [40.0, 70.0], "source_file": "Made Up/two.mp3", "cover": "loop", "loop_in_sec": 2.0,
             "loop_out_sec": 18.0, "level_db_under_vo": -20},
            {"chapter": "CH3", "span": [70.0, 99.5], "source_file": FULL_PATH, "source_in": 8.0, "cover": "Section",
             "level_db_under_vo": "-16"}]}


def silent() -> Plan:
    """The plan of a video that Mike ruled has no music."""
    return {"no_music": True, "beds": [], "hard_hits": [], "energy_profile": "", "tracks": []}


def make_project(folder: Path, headers: str = HEADERS) -> Path:
    """A project with a final spine and the chapters in its AS-RECORDED.md."""
    (folder / "spine").mkdir(parents=True)
    (folder / SPINE).write_text("", encoding="utf-8")
    (folder / "AS-RECORDED.md").write_text(f"# AS-RECORDED\n\n{headers}", encoding="utf-8")
    return folder
