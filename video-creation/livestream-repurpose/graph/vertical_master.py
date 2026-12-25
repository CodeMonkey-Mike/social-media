"""vertical_master.py: gets a run of run.py the vertical master it cuts from (cut from run.py, order D3-1)."""
from __future__ import annotations

import os
import sys
from collections.abc import Callable
from pathlib import Path

from intake_graph import ffprobe_geometry
from refusal import refuse, require_file


def find_master(given: str | None, planned: Callable[[], str | None], repo: Path) -> str:
    """`given`: --master, from the current folder. `planned` reads the clip plan's source_vertical, from the repo's root:
    asked only when there is no --master."""
    if given:
        master = os.path.abspath(given)
    else:
        sv = planned()
        if not sv:
            refuse("clip-plan.json has no source_vertical and no --master given.")
        master = sv if os.path.isabs(sv) else str(repo / sv)
    require_file(master, f"vertical master not found: {master}")
    return master


def master_size(master: str, *, in_sandbox: bool) -> str:
    """Its "WxH". Any size will do in a sandbox; elsewhere another than a VERTICAL's is warned of."""
    geo = ffprobe_geometry(master)
    if geo is None:
        refuse(f"cannot probe the master: {master}")
    size = f"{geo[0]}x{geo[1]}"
    if not in_sandbox and size != "1080x1920":
        print(f"WARNING: master geometry {size} != 1080x1920 — a real "
              "batch master should be the verified VERTICAL.", file=sys.stderr)
    return size
