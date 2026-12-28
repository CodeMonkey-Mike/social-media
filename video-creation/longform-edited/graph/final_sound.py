"""final_sound.py: how loud a finished video is, and the step that brings it to YouTube's level (skills/loudness). The
longform, vertical and short graphs reach it through longform_graph.py."""
from __future__ import annotations

import re
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import common as C

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills" / "loudness"))
from youtube_level import level_fault, level_for_youtube  # noqa: E402


def measure_lufs(path: Path) -> tuple[float | None, float | None]:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return (float(m[-1]) if m else None), (float(p[-1]) if p else None)


def sound_faults(lufs: float | None, peak: float | None) -> list[str]:
    """What is wrong with a finished video's sound, for the three verify nodes: YouTube's level, and no clipping."""
    clips = [f"peak {peak} dBFS (clipping)"] if peak is not None and peak > -0.1 else []
    return clips + [fault for fault in [level_fault(lufs)] if fault]


def leveled(state: Mapping[str, Any], node: str, video: Path, note: str) -> C.NodeUpdate:
    """The end of a mix node: the mix goes to YouTube's level, drafts too (Mike hears it as it will play), and one that
    can't get there fails the node."""
    if fault := level_for_youtube(video):
        return C.fail_node(state, node, fault)
    return {"steps": C.record_step(state, node, "ran", note)}
