"""publish_date.py: holds a batch to the date it was first published under (cut from run.py, order D3-1)."""
from __future__ import annotations

import glob
import os

from refusal import refuse


def require_first_date(batch: str, run_date: str, dest_root: str) -> None:
    """`run_date`: --date. `dest_root`: where each publish of a batch has its folder, <batch>-<date>."""
    # the --date dedupe trap, mechanized: publishing the same batch under a second
    # date re-queues every clip with new ids (publish-shorts globs the whole out dir)
    other = [d for d in _staged_folders(batch, dest_root) if os.path.basename(d) != f"{batch}-{run_date}"]
    if other:
        refuse(f"REFUSED: this batch is already staged under a different date: {other}\n"
               f"Pass --date {os.path.basename(other[0])[len(batch) + 1:]} to "
               "resume that publish instead of double-queuing.")


def _staged_folders(batch: str, dest_root: str) -> list[str]:
    return [d for d in glob.glob(os.path.join(dest_root, f"{batch}-*")) if os.path.isdir(d)]
