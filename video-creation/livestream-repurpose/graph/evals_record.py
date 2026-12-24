"""evals_record.py: writes a batch into the evals record, the score layer in skills/clip-evals (cut from batch_graph.py,
order D3-1).

Every keep / kill at a gate is appended to evals/clip-verdicts.jsonl (committed, never recycled), with the
prompt version that produced the plan. The record must never break a batch: a failure here is printed loudly
and shown in the gate's step detail, and `clip_evals.py record --batch <b> --gate <g>` repairs it afterwards.

batch_graph.py keeps `_evals_selected` and `_record_gate`, and passes in the skill's folder, the paths and what it read:
the checks set fakes on batch_graph, and a copy of a path in here would go past them (test_batch_graph_faked_names.py).
"""
from __future__ import annotations

import re
import sys
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

# The transcript files the strategist read, by clip_evals.TRANSCRIPT_FILES' keys, and Mike's brief for the clips.
SelectionInputs = tuple[dict[str, Path | None], str | None]


def _clip_evals(skill: Path):
    """clip_evals.py, from the skill's folder. Imported when it is used: it imports batch_graph back for a replay."""
    d = str(skill)
    if d not in sys.path:
        sys.path.insert(0, d)
    import clip_evals
    return clip_evals


def stamp_selection(skill: Path, batch: str, plan: Path, template: str, read_inputs: Callable[[], SelectionInputs], *,
                    master_seconds: float, log: Path, log_offset: int, limit_re: re.Pattern[str],
                    fallback_model: str) -> str:
    """Writes the prompt version into the clip plan and keeps the transcripts. Returns the words for the step's detail.
    `read_inputs` is called in here, so inputs that can't be read don't break the batch either. `limit_re` finds the
    Fable limit in the agent's `log` from `log_offset` on: then the plan was made by `fallback_model`."""
    try:
        ce = _clip_evals(skill)
        sources, brief = read_inputs()
        fb = fallback_model if ce.fell_back(log, log_offset, limit_re) else None
        ver = ce.stamp_selection(batch, plan, template, brief, sources,
                                 master_seconds=master_seconds, fallback_model=fb)
        return f"evals: prompt {ver}"
    except Exception as e:
        print(f"[batch] EVALS WARNING: the prompt version / transcripts were NOT saved for {batch}: {e!r}", flush=True)
        return f"evals: NOT STAMPED ({e!r})"


def record_gate(skill: Path, batch: str, gate: str, plan: dict[str, Any], missed: str | None) -> str:
    """Appends one gate's verdicts, read off the clip plan as the gate left it. Returns the words for the step's
    detail."""
    try:
        return _verdicts_in_words(_clip_evals(skill).record_gate(batch, gate, plan, missed=missed), missed)
    except Exception as e:
        print(f"[batch] EVALS WARNING: gate {gate} verdicts were NOT recorded for {batch}: {e!r}. Repair: "
              f"python video-creation/livestream-repurpose/skills/clip-evals/clip_evals.py record "
              f"--batch {batch} --gate {gate}", flush=True)
        return f"evals: NOT RECORDED ({e!r})"


def _verdicts_in_words(c: Mapping[str, int], missed: str | None) -> str:
    return (f"evals: {c['kept']} kept, {c['killed']} killed"
            + (f", {c['missed']} missed" if missed else "")
            + (f" ({c['already']} already on record)" if c["already"] else ""))
