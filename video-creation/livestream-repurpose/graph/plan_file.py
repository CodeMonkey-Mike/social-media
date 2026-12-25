"""plan_file.py: gets a run of run.py the plan that was left on disk for it (cut from run.py, order D3-1).

A plan is a judgment: an agent, or a session with Mike, writes it before the run, and the run only carries it out.
"""
from __future__ import annotations

import json
import os
from typing import Any

from refusal import refuse


def plan_path(given: str | None, folder: str, name: str) -> str:
    """Where the plan is. `given`: the option that names it, from the current folder; without one it is `name` in the
    batch's folder."""
    return os.path.abspath(given) if given else os.path.join(folder, name)


def read_plan(path: str, called: str) -> Any:
    """What the plan holds: parsed JSON of any shape, the script's own validator judges it. `called`: its name in the
    refusal when it is no JSON."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        refuse(f"{called} is not valid JSON: {e}")
