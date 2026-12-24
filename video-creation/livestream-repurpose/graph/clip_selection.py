"""clip_selection.py: gets a batch's clip plan, the parts of the stream that become shorts, from the clip-strategist
(cut from batch_graph.py, order D3-1).

First its instructions. Then the plan it made: saved from the text it returned, and checked by the cutter itself. A plan
that can't be used raises ClipPlanError with the message the graph's step fails with. select_clips is the graph's node,
which takes the steps in their order.

batch_graph.py keeps the names `clip_prompt_text` and `clip_prompt_template` (skills/clip-evals/clip_evals.py takes them
from there), `_clip_prompt` and `lane2_select`. It passes in every path and the call that starts the agent: the checks set
fakes on batch_graph, and a copy in here would go past them (test_batch_graph_faked_names.py).
"""
from __future__ import annotations

import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from agent_json import persist_agent_json
from batch_state import BatchState
from clip_build import Beat, SpawnAgent
from intake_graph import read_json
from livestream_types import BatchUpdate, MediaPaths
from step_record import record_step


class ClipPlanError(Exception):
    """There is no clip plan to go on with: the message says why."""


def clip_prompt_text(batch: str, chunks: str | Path, plain: str | Path, words: str | Path, vertical: str | Path,
                     out_path: str | Path, brief: str) -> str:
    """The clip-strategist's instructions. ONE text for the live run (`_clip_prompt`) and for an evals replay
    (skills/clip-evals/clip_evals.py replay), so a replay asks exactly what a real batch asks. Editing this
    wording is a PROMPT CHANGE: it is part of the prompt version the evals record stores."""
    return (
        f"Select the vertical-shorts clip plan for livestream batch `{batch}` (Lane 2, Phase 3-4).\n\n"
        f"SOURCE ARTIFACTS (glossary-adjudicated by the intake graph):\n"
        f"- 90s chunk transcript (primary input): `{chunks}`\n"
        f"- Plain transcript: `{plain}`\n- Word timings: `{words}`\n"
        f"- Vertical master the timecodes index: `{vertical}`\n\n"
        f"OUTPUT: write `{out_path}` in the canonical clip-plan schema consumed by "
        f"`run.py cut --batch {batch}` (see `video-creation/livestream-repurpose/scripts/cut_topics.py` "
        f"validate_plan; it MUST pass). Create the folder if needed.\n\n"
        f"CONSTRAINTS: best 5 topics, no more than 8 clips total; a long clip AND a shorter impact "
        f"clip of a very impactful section within it are allowed; scatter-gather (stitching the same "
        f"topic from several points of the stream into one short) is allowed.\n"
        f"MIKE'S PER-RUN BRIEF FOR CLIPS: {brief}\n\n"
        f"SELECTION DOCTRINE: `video-creation/livestream-repurpose/skills/topic-finding/SKILL.md` and "
        f"`persona/persona.json` (avoid_in_drafts). Lead with hype and conviction, not market "
        f"narration; skip political/personal tangents, membership pitches, ElizaOS. Return the plan "
        f"with timecodes, durations and rationale per clip."
    )


def clip_prompt_template() -> str:
    """The instruction text with placeholders for everything that differs per batch (what gets versioned)."""
    return clip_prompt_text("{batch}", "{chunks}", "{plain}", "{words}", "{vertical}", "{clip_plan}", "{brief}")


def is_selected(plan: Path) -> bool:
    """A clip plan with clips in it is on disk."""
    return plan.is_file() and bool((read_json(plan, {}) or {}).get("clips"))


def save_plan(rc: int, out: str, plan: Path) -> None:
    """The strategist's plan on disk: it wrote the file itself, or returned the plan in its text."""
    if not persist_agent_json(out, plan, want_key="clips"):
        raise ClipPlanError(f"clip-strategist exit {rc}; clip-plan.json missing/empty. tail:\n{out[-1000:]}")


def check_plan(plan: dict[str, Any], vertical: Path, scripts: Path) -> float:
    """The length of the vertical master in seconds, when the plan can be cut from it. `scripts` is the cutter's
    folder."""
    # fail fast with the cutter's own validator (one source of truth)
    sys.path.insert(0, str(scripts))
    from cut_topics import validate_plan as validate_clip_plan
    try:
        return validate_clip_plan(plan, str(vertical))
    except SystemExit as e:
        raise ClipPlanError(f"clip-plan.json INVALID: {e}") from e


# ── the node ────────────────────────────────────────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class SelectionTools:
    """What the node uses from outside, for one call of it."""
    plan: Path                                              # the batch's clip-plan.json
    log: Path                                               # the strategist's log: each run of it is added at the end
    scripts: Path                                           # the cutter's folder
    prompt: Callable[[BatchState], str]                     # batch_graph._clip_prompt
    media_paths: Callable[[BatchState], MediaPaths]         # where the batch's intake artifacts are, worked out now
    stamp: Callable[[BatchState, float, Path, int], str]    # batch_graph._evals_selected
    beat: Beat
    spawn_agent: SpawnAgent


def select_clips(state: BatchState, tools: SelectionTools) -> BatchUpdate:
    node = "lane2_select"
    cp = tools.plan
    if state.get("stub"):
        return {"steps": record_step(state, node, "stub")}
    if is_selected(cp):
        return {"steps": record_step(state, node, "skipped", "clip-plan.json on disk")}
    tools.beat(state, node, "clip-strategist selecting clips")
    log = tools.log
    log_offset = log.stat().st_size if log.is_file() else 0
    rc, out = tools.spawn_agent(state, node, "clip-strategist", tools.prompt(state), log.name)
    try:
        save_plan(rc, out, cp)
        master_len = check_plan(read_json(cp, {}), tools.media_paths(state)["vertical"], tools.scripts)
    except ClipPlanError as e:
        return {"status": "failed", "error": str(e), "steps": record_step(state, node, "failed", str(e))}
    note = tools.stamp(state, master_len, log, log_offset)
    return {"steps": record_step(state, node, "ran", f"{len(read_json(cp, {})['clips'])} clips planned; {note}")}
