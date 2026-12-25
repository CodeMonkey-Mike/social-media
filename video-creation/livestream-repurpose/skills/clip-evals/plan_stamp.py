"""plan_stamp.py: the stamp in a clip plan that says which strategist made it (cut from clip_evals.py, order D3-1).

It is `eval` in clip-plan.json. The gates copy it into the record with every verdict (gate_verdicts.py).
"""
from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any, Optional

from clip_evals_types import PromptInfo
from json_on_disk import write_json_atomic


def _stamp(info: PromptInfo, brief: Optional[str], at: str, fallback_model: Optional[str]) -> dict[str, Any]:
    stamp = {**info, "brief": brief if brief and brief != "none" else None, "selected_at": at}
    if fallback_model:
        stamp["model"] = f"{fallback_model} (Fable fallback)"
    return stamp


def stamp_plan(plan_path: Path, info: PromptInfo, brief: Optional[str], now: Callable[[], str],
               fallback_model: Optional[str] = None) -> None:
    """Puts the stamp into the plan's file. The rest of the plan stays as it is."""
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    plan["eval"] = _stamp(info, brief, now(), fallback_model)
    write_json_atomic(plan_path, plan)
