"""replay_files.py: the files the replays are kept in (cut from clip_evals.py, order D3-1).

One folder for all of them, a file each: <batch>--<prompt version>--rN.json. clip_evals.py passes the folder in
(test_clip_evals_record_folder.py says why).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

from json_on_disk import warn


def read_replays(folder: Path, batch: Optional[str] = None) -> list[dict[str, Any]]:
    """Every replay in the folder, by file name, each with that name as `file`. A file without a plan is none."""
    out = []
    for p in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            warn(f"{p.name} is not JSON, skipped")
            continue
        if isinstance(d, dict) and d.get("plan") and (not batch or d.get("batch") == batch):
            d["file"] = p.name
            out.append(d)
    return out


def next_replay_file(folder: Path, batch: str, prompt_version: str) -> Path:
    """Where the batch's next replay under this prompt version goes. A plan kept aside counts too."""
    n = len(list(folder.glob(f"{batch}--{prompt_version}--r*.json"))) + 1
    return folder / f"{batch}--{prompt_version}--r{n}.json"
