"""tighten_plan.py: makes a batch's tighten plan, the seconds to cut out of each clip (cut from batch_graph.py, order
D3-1).

The tighten-strategist writes it in groups of four clips. Each function is one step: the clips that survived the 4b
gate, one part file per group, the parts read back into one list, the whole plan, and the tightener's own check of it. A
step that can't go on raises TightenPlanError with the message the graph's step fails with.

batch_graph.py keeps `_tighten_prompt` and the `lane2_tighten_plan` node, and passes in every path, the day's date and
the call that starts an agent: the checks set fakes on batch_graph, and a copy in here would go past them
(test_batch_graph_faked_names.py).
"""
from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

from agent_json import persist_agent_json
from intake_graph import read_json

Clip = dict[str, Any]   # one clip of clip-plan.json (parsed JSON)
# (the group's clips, the part file to write, "group k/n") -> the agent's exit code and its text
AskStrategist = Callable[[list[Clip], Path, str], tuple[int, str]]


class TightenPlanError(Exception):
    """There is no tighten plan to go on with: the message says why."""


def tighten_prompt_text(batch: str, group: list[Clip], part: Path, *, clip_plan: Path, words: Path, words_json: Path,
                        vertical: Path, clips_dir: Path) -> str:
    """The tighten-strategist's instructions for one group of clips."""
    rows = "\n".join(f"{c['clip_id']}. `{c['slug']}` ({c.get('variant', 'full')})" for c in group)
    return (
        f"Author the Phase 5 tighten removal spans for batch `{batch}`, ONLY these clips:\n{rows}\n\n"
        f"INPUTS: clip plan `{clip_plan}`; word timings `{words}`; words JSON "
        f"`{words_json}`; master (all timecodes are MASTER timecodes) `{vertical}`; "
        f"cut clips in `{clips_dir}`.\n\n"
        f"TARGET ~10% voiced-content removal per clip, HARD CEILING 15% (measured vs Whisper words by "
        f"`video-creation/livestream-repurpose/scripts/tighten_clips.py` clip_measures). Remove false "
        f"starts, restatements, self-corrections, rambling, filler tics; never substance, numbers, "
        f"named opponents or the hard-out. Impact/short clips may need NO removals (an empty list is "
        f"correct; never manufacture cuts).\n\n"
        f"OUTPUT: WRITE the file `{part}` containing a JSON LIST, one object per clip:\n"
        f'[{{"id":"<slug>","n":<clip_id int>,"removals":[{{"start":<master sec>,"end":<master sec>,'
        f'"why":"<reason>"}}],"boundary_relock":[{{"segment_index":<int>,"new_start":<sec>,'
        f'"new_end":<sec>}}]}}]\n'
        f"In boundary_relock OMIT any key you are not changing; never write null (the tightener "
        f"does float(value) on every present key). "
        f"RULES: every removal inside one of that clip's segments; end > start; cut only in silence "
        f"between words (use the word timings), never mid-word; omit boundary_relock when unneeded; "
        f"no em dashes. Report the measured removal % per clip."
    )


def surviving_clips(clip_plan: dict[str, Any] | None) -> list[Clip]:
    clips = (clip_plan or {}).get("clips", [])
    if not clips:
        raise TightenPlanError("no surviving clips in clip-plan.json")
    return clips


def groups_of_four(clips: list[Clip]) -> list[list[Clip]]:
    return [clips[i:i + 4] for i in range(0, len(clips), 4)]


def author_parts(groups: list[list[Clip]], folder: Path, ask_strategist: AskStrategist) -> list[Path]:
    """One part file per group, written by an agent unless it is on disk already."""
    parts: list[Path] = []
    for k, group in enumerate(groups, 1):
        part = folder / f"tighten-plan.part{k}.json"
        if not part.is_file():
            rc, out = ask_strategist(group, part, f"group {k}/{len(groups)}")
            if not persist_agent_json(out, part):
                raise TightenPlanError(
                    f"tighten-strategist group {k} exit {rc}; {part.name} missing. tail:\n{out[-800:]}")
        parts.append(part)
    return parts


def merge_parts(parts: list[Path]) -> list[Any]:
    merged: list[Any] = []
    for part in parts:
        merged.extend(_rows_of(part.name, read_json(part, None)))
    return merged


def _rows_of(name: str, data: Any) -> list[Any]:
    """The list in one part's parsed JSON: an agent may have put it in a dict, under `clips`."""
    if isinstance(data, dict) and "clips" in data:
        data = data["clips"]
    if not isinstance(data, list):
        raise TightenPlanError(f"{name} is not a JSON list")
    return data


def whole_plan(batch: str, merged: list[Any], today: str) -> dict[str, Any]:
    return {"batch": batch, "authored_by": f"tighten-strategist agents via batch orchestrator {today}",
            "clips": merged}


def check_plan(plan: dict[str, Any], clip_plan: dict[str, Any], vertical: Path, words_json: Path,
               scripts: Path) -> None:
    """`scripts` is the tightener's folder."""
    # fail fast with the tightener's own validator (one source of truth)
    sys.path.insert(0, str(scripts))
    from tighten_clips import dur as clip_dur, load_words, validate_tighten_plan
    try:
        validate_tighten_plan(plan, clip_plan, clip_dur(str(vertical)), load_words(str(words_json)))
    except SystemExit as e:
        raise TightenPlanError(f"merged tighten plan INVALID: {e}") from e
