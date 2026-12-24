"""whiteboard_lane.py: takes the whiteboard beats of a video from its cover plan to their clips, one beat after the other.

longform_graph.py's assets node starts the lane, whiteboard_lane(). For each beat it has the brief written, has the scene built
and judged in at most two rounds, and has the clip rendered. A beat that doesn't get its clip gives one problem, and the lane
goes on with the next.

What comes from `common` is read off the module when the lane runs (`C.spawn_agent(...)`), never copied into a name here: the
checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
from collections.abc import Sequence
from pathlib import Path
from typing import Any, NamedTuple, Optional, TypeGuard

import common as C
from longform_state import LongformState, redo_requested as _redo
from qa_verdicts import qa_feedback
from whiteboard_beat import wb_window_frames
from whiteboard_brief import write_brief
from whiteboard_prompts import builder_prompt, rebuild_order
from whiteboard_render import render_clip
from whiteboard_scene import is_registered, scene_file, scene_hash
from whiteboard_stills import set_aside, stills_in
from whiteboard_verdict import Verdict, judge_stills, kept_verdict

# ── the WHITEBOARD lane (video-creation/skills/whiteboard-beat/whiteboard-beat.md, procedure steps 2-4) ──────────────
# Runs BESIDE the five-builder fan-out (its own thread) but its beats run ONE AT A TIME: every whiteboard-builder edits
# the shared kit (remotion/src/whiteboard/*.tsx) and Root.tsx and bundles Remotion for its stills, so two at once would
# collide. Per beat: the brief (written from COVER-PLAN `whiteboards[]`) -> whiteboard-builder (scene comp + still QA)
# -> visual-qa on its stills (one rebuild round with the defects) -> chunked-render to assets/whiteboard/<id>.mp4 ->
# verified from disk (frame count == the window, no audio). The common visual-qa pass then opens the clip's mid frame.

MIN_STILLS = 3   # what a build has to leave for visual-qa


class _Beat(NamedTuple):
    """One beat on its way through the lane: its row in the plan, and its files."""
    proj: Path
    row: dict[str, Any]
    wid: str
    comp: str               # its composition in the Remotion repo
    brief: Path
    words: Optional[Path]   # the final spine's word timings, for its builder
    qa_dir: Path            # its stills, the verdict on them, and the record of its render


def _open_beat(proj: Path, row: dict[str, Any], wid: str, wj: Optional[Path], themes: Optional[dict[str, Any]]) -> _Beat:
    """Makes the beat's QA folder and writes its brief."""
    comp = str(row["comp"])
    qa_dir = proj / "_previews" / "qa" / "whiteboard" / wid
    qa_dir.mkdir(parents=True, exist_ok=True)
    return _Beat(proj, row, wid, comp, write_brief(proj, row, wj, themes), wj, qa_dir)


# ── the steps of a round ────────────────────────────────────────────────────────────────────────────────────────────
def _failed(verdict: Optional[Verdict]) -> TypeGuard[Verdict]:
    return verdict is not None and not verdict.get("pass")


def _needs_builder(comp: str, qa_dir: Path, sha: Optional[str], verdict: Optional[Verdict]) -> bool:
    """True without a scene in the Remotion repo, without a still of it, and when its stills failed."""
    return not sha or not is_registered(comp) or not stills_in(qa_dir) or _failed(verdict)


def _start_builder(state: LongformState, node: str, beat: _Beat, feedback: str) -> None:
    set_aside(beat.qa_dir)
    rc, _ = C.spawn_agent(state, node, "whiteboard-builder",
                          builder_prompt(beat.proj, beat.row, beat.brief, beat.words, beat.qa_dir, feedback),
                          f"agent-assets-whiteboard-{beat.wid}-{beat.proj.name}.log")
    print(f"[longform] {node}: whiteboard-builder {beat.wid} exit {rc}", flush=True)


def _build_fault(wid: str, comp: str, qa_dir: Path, sha: Optional[str]) -> Optional[str]:
    """Why visual-qa can't judge what the builder left, or None."""
    if not sha or not is_registered(comp):
        return f"{wid}: the builder left no registered comp {comp} ({scene_file(comp).name} / Root.tsx)"
    if len(stills_in(qa_dir)) < MIN_STILLS:
        return f"{wid}: the builder wrote {len(stills_in(qa_dir))} QA still(s) into {qa_dir} (at least {MIN_STILLS} needed)"
    return None


def _judge(state: LongformState, node: str, beat: _Beat, sha: Optional[str]) -> Verdict:
    print(f"[longform] {node}: visual-qa on {beat.wid}'s {len(stills_in(beat.qa_dir))} still(s)", flush=True)
    return judge_stills(state, node, beat.proj, beat.row, stills_in(beat.qa_dir), beat.qa_dir, sha)


# ── a beat, then all of them ────────────────────────────────────────────────────────────────────────────────────────
def _no_pass(wid: str, verdict: Optional[Verdict]) -> str:
    """The problem of a beat whose rounds are over."""
    if verdict is None:   # never so today: every round ends on a verdict
        return f"{wid}: no visual-qa PASS on its stills"
    return f"{wid}: stills still FAIL visual-qa after one rebuild: " + " | ".join(verdict.get("defects") or [])[:500]


def _clear_stills(state: LongformState, node: str, beat: _Beat, rebuild: bool, feedback: str) -> Optional[str]:
    """Has the beat built and judged until its stills pass, in two rounds at most. None, or why there is nothing to render.

    `rebuild` asks for a build whatever is on the disk, and `feedback` is what the builder is told then. Both are for the first
    round alone. The verdict is all that goes from one round to the next, and it says whether to build again and why."""
    verdict: Optional[Verdict] = None
    for asked, told in ((rebuild, feedback), (False, "")):
        sha = scene_hash(beat.comp)
        if not asked and sha and is_registered(beat.comp):
            verdict = kept_verdict(beat.qa_dir, sha)
        if asked or _needs_builder(beat.comp, beat.qa_dir, sha, verdict):
            defects = rebuild_order(verdict.get("defects") or []) if _failed(verdict) else ""
            _start_builder(state, node, beat, told + defects)
            sha, verdict = scene_hash(beat.comp), None
            if fault := _build_fault(beat.wid, beat.comp, beat.qa_dir, sha):
                return fault
        if verdict is None:
            verdict = _judge(state, node, beat, sha)
        if verdict.get("pass"):
            return None
    return _no_pass(beat.wid, verdict)


def whiteboard_lane(state: LongformState, node: str, proj: Path, todo: Sequence[dict[str, Any]], prev: dict[str, Any],
                    wj: Optional[Path], plan: dict[str, Any]) -> list[str]:
    """Build, QA and render every whiteboard id in `todo`, one at a time. Returns the problems (empty = all rendered)."""
    problems: list[str] = []
    redo = _redo(state, node)
    for e in todo:
        beat = _open_beat(proj, e["row"], e["id"], wj, plan.get("chapter_themes"))
        feedback = qa_feedback(prev, [e])          # the rendered clip failed the common visual-qa pass and was moved aside
        problem = (_clear_stills(state, node, beat, redo or bool(feedback), feedback)
                   or render_clip(state, node, proj, beat.wid, beat.comp, wb_window_frames(beat.row), beat.qa_dir))
        if problem:
            problems.append(problem)
    return problems
