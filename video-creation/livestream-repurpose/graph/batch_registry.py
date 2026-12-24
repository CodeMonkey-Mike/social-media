"""batch_registry.py: a batch's entry in batches.json, the repo's list of batches (cut from batch_graph.py, order D3-1).

read_entry and write_entry touch the file. The others only decide: what a new batch's entry holds, and what a run
changes in the entry of a batch that is already registered.

batch_graph.py keeps `reg_entry`, `reg_write`, `pipelines` and the `register` node, and passes in every path and the day's
date: the checks set fakes on batch_graph, and a copy in here would go past them (test_batch_graph_faked_names.py).
"""
from __future__ import annotations

import copy
import json
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from intake_graph import read_json


def read_entry(batches: Path, batch: str) -> dict[str, Any] | None:
    d = read_json(batches, None)
    if not isinstance(d, dict):
        return None
    for e in d.get("batches", []):
        if e.get("batch") == batch:
            return e
    return None


def write_entry(batches: Path, entry: dict[str, Any]) -> None:
    raw = batches.read_text(encoding="utf-8")
    d = json.loads(raw)
    m = re.search(r'\n( +)"', raw)
    indent = len(m.group(1)) if m else 2
    found = False
    for i, e in enumerate(d["batches"]):
        if e.get("batch") == entry["batch"]:
            d["batches"][i] = entry
            found = True
    if not found:
        d["batches"].append(entry)
    batches.write_text(json.dumps(d, indent=indent, ensure_ascii=False), encoding="utf-8", newline="\n")


def pipelines(entry: Mapping[str, Any] | None) -> dict[str, Any]:
    """Each lane's marker in the entry ({} for a batch that isn't registered)."""
    return (entry or {}).get("pipelines", {}) or {}


def given_briefs(lane3: str | None, clips: str | None) -> dict[str, str]:
    """The briefs this run was given, by the key the entry keeps each one under."""
    return {k: v for k, v in (("lane3", lane3), ("clips", clips)) if v}


def new_entry(batch: str, *, name: str, title: object, vertical: str, plain: str, tdir: str, today: str,
              skip_shorts: bool, skip_longform: bool, briefs: dict[str, str]) -> dict[str, Any]:
    """The entry of a batch seen for the first time. `name` is its media folder's name; `vertical`, `plain` and `tdir`
    are paths from the repo root."""
    e: dict[str, Any] = {
        "batch": batch, "track": "livestream-repurpose", "status": "active", "date": today,
        "livestream_title": f"{name} LOW BPS VERTICAL",
        "title": title, "shorts_source": None,
        "source_media": vertical,
        "transcript_plain": plain,
        "transcripts_dir": tdir,
        "dashboard": None, "directories": [f"video-creation/shorts/{batch}"],
        "pipelines": {"shorts": "skip" if skip_shorts else "active",
                      "repurpose": "pending",
                      "longform": "skip" if skip_longform else "done"},
        "note": f"registered by the batch orchestrator {today}",
    }
    # first-run briefs were silently dropped here (perpspad 2026-09-14: "only do 4 clips"
    # never reached the clip-strategist); persist them on create too.
    if briefs:
        e["briefs"] = briefs
    return e


def updated_entry(entry: Mapping[str, Any], *, skip_shorts: bool, briefs: Mapping[str, str]) -> dict[str, Any]:
    """A registered batch's entry as this run leaves it: equal to `entry` when the run changes nothing in it."""
    e = copy.deepcopy(dict(entry))
    e.setdefault("pipelines", {})
    if "repurpose" not in e["pipelines"]:
        e["pipelines"]["repurpose"] = "pending"
    if skip_shorts and e["pipelines"].get("shorts") != "skip":
        e["pipelines"]["shorts"] = "skip"
    # Mike's per-run briefs travel IN the invocation and persist on the registry entry so
    # every later resume (and the headless agents) read the same words.
    for key, val in briefs.items():
        if (e.get("briefs") or {}).get(key) != val:
            e.setdefault("briefs", {})[key] = val
    return e
