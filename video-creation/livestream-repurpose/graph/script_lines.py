"""script_lines.py: reads the `KEY=value` lines a Lane 2 script prints for the graph that started it (cut from
shorts_graph.py, order D3-1).

The patterns here are of the lines more than one of cut_topics.py, tighten_clips.py and finish_batch.py prints. A line
that only one of them prints has its pattern in that script's graph.
"""
from __future__ import annotations

import re
from collections.abc import Iterable

from shorts_types import FinalizeOut

LOG_RE = re.compile(r"^LOG=(.+)")
DASHBOARD_RE = re.compile(r"^DASHBOARD=(.+)")
PROGRESSFILE_RE = re.compile(r"^PROGRESSFILE=(.+)")


def first_value(pattern: re.Pattern[str], lines: Iterable[str]) -> str | None:
    """What the first line of this kind says, None when there is none."""
    return next((m.group(1) for m in map(pattern.match, lines) if m), None)


def finalize_said(output: str) -> FinalizeOut:
    """What `--stage finalize` of tighten_clips.py and of finish_batch.py printed. cut_topics.py's says one thing more:
    cut_graph.py reads it itself."""
    lines = output.splitlines()
    return {"dashboard": first_value(DASHBOARD_RE, lines), "progress_file": first_value(PROGRESSFILE_RE, lines),
            "output_tail": output[-1500:]}
