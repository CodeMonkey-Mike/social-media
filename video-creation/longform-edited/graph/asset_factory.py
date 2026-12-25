"""asset_factory.py: the node that has every asset of a video's cover plan made.

It sends for what is missing, has visual-qa judge what came, and halts the video on an asset that isn't there or that failed.
longform_graph.py takes the node from here by its name.

What comes from `common` is read off the module when the node runs (`C.spawn_agents_parallel(...)`), never copied into a name
here: the checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
import json
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Optional

import common as C
from asset_expectations import Expectation, asset_expectations
from asset_files import asset_files
from asset_folders import ASSET_FOLDERS
from asset_qa import files_shown, judge_files
from asset_reconcile import Found
from asset_verdicts import Verdict, fails_among, last_verdicts
from builder_brief import about_the_video, builder_brief
from builder_jobs import BUILDER_OF, Job, builder_jobs
from container_look import container_theme_prompt
from longform_state import LongformState, project_dir as _proj, redo_requested as _redo
from rejected_assets import reject_qa_fails
from whiteboard_lane import whiteboard_lane

# ── Wave D node 1+2 (2026-09-28): the ASSET FACTORY fan-out + the reconcile gate ─────────────
# The five builder agents (slide-builder · chart-builder · receipt-capturer · envato-sourcer ·
# image-gen) run IN PARALLEL: each owns a different browser (headless Chromium ×3, the dedicated
# envato-profile, the dedicated chatgpt-profile), so nothing collides. Every builder gets ONLY the
# ids that are still missing on disk (idempotent re-drives; `--redo assets` rebuilds everything),
# writes to the FIXED comp-build §10 folders, and the node verifies FROM DISK. Then `visual-qa`
# opens every asset once and its JSON verdict is persisted; `verify_assets` is the pure-code
# reconcile (zero orphans, no byte-duplicate b-roll, audio stripped, visual-qa clean).

Spec = tuple[str, str, str]   # (a builder, its prompt, its log), as C.spawn_agents_parallel takes them


def _make_folders(root: Path) -> None:
    for sub in set(ASSET_FOLDERS.values()) | {"slide-sources"}:
        (root / sub).mkdir(parents=True, exist_ok=True)


# ── who is sent ─────────────────────────────────────────────────────────────────────────────────────────────────────
def _specs(proj: Path, spine: Optional[Path], themes: Mapping[str, Any], jobs: Mapping[str, Job],
           last: dict[str, Verdict]) -> list[Spec]:
    """One for each builder that has a job."""
    if not jobs:
        return []
    video = about_the_video(proj, spine, themes, container_theme_prompt(proj))
    return [(b, builder_brief(b, video, job, last), f"agent-assets-{b}-{proj.name}.log") for b, job in jobs.items()]


def _who_is_sent(jobs: Mapping[str, Job], beats: Sequence[Expectation]) -> str:
    """The builders with a job, and the whiteboard lane when it has beats."""
    builders = ", ".join(f"{b} ({len(job.todo)} id(s))" for b, job in jobs.items())
    lane = f"the whiteboard lane ({len(beats)} beat(s), one at a time)" if beats else ""
    return f"dispatching {len(jobs)} builder(s) in parallel: " + " + ".join(part for part in (builders, lane) if part)


def _send(state: LongformState, node: str, specs: Sequence[Spec], beats: Sequence[Expectation], last: dict[str, Verdict],
          plan: dict[str, Any]) -> tuple[dict[str, tuple[int, str]], list[str]]:
    """The builders and the whiteboard lane, side by side until both have ended: ({builder: (exit code, output)}, the lane's
    problems)."""
    proj, scope = _proj(state), state.get("scope", "ALL")
    with ThreadPoolExecutor(max_workers=2) as ex:
        f_b = ex.submit(C.spawn_agents_parallel, state, node, specs) if specs else None
        f_w = ex.submit(whiteboard_lane, state, node, proj, beats, last, C.words_json(proj, scope), plan) if beats else None
        return f_b.result() if f_b else {}, f_w.result() if f_w else []


def _build(state: LongformState, node: str, spine: Optional[Path], plan: dict[str, Any], jobs: Mapping[str, Job],
           last: dict[str, Verdict]) -> list[str]:
    """Has the jobs done. Gives the problems of the whiteboard lane; what a builder didn't do shows on the disk."""
    if not jobs:
        print(f"[longform] {node}: every asset already on disk; skipping the builders", flush=True)
        return []
    # the WHITEBOARD lane runs beside the five builders (its own thread), its beats one at a time (whiteboard_lane)
    in_the_lane = BUILDER_OF["whiteboard"]
    agents = {b: job for b, job in jobs.items() if b != in_the_lane}
    beats = jobs[in_the_lane].todo if in_the_lane in jobs else []
    specs = _specs(_proj(state), spine, plan.get("chapter_themes") or {}, agents, last)
    print(f"[longform] {node}: {_who_is_sent(agents, beats)}", flush=True)
    results, wb_problems = _send(state, node, specs, beats, last, plan)
    for b, (rc, _) in results.items():
        print(f"[longform] {node}: {b} exit {rc}", flush=True)
    for p in wb_problems:
        print(f"[longform] {node}: whiteboard lane: {p}", flush=True)
    return wb_problems


def _still_missing(missing: Sequence[Expectation], wb_problems: Sequence[str]) -> str:
    """The halt for assets without a file, by the builder that should have made them."""
    by_b: dict[str, list[str]] = {}
    for e in missing:
        by_b.setdefault(BUILDER_OF[e["kind"]], []).append(e["id"])
    return ("assets still missing after the builders ran: "
            + "; ".join(f"{b}: {', '.join(ids)}" for b, ids in by_b.items())
            + (" | whiteboard lane: " + " | ".join(wb_problems)[:700] if wb_problems else "")
            + " (read graph/data/agent-assets-<builder>-<project>.log; a re-drive dispatches only the missing ids)")


# ── what came ───────────────────────────────────────────────────────────────────────────────────────────────────────
def _failed_qa(fails: Sequence[Verdict], n_moved: int) -> str:
    """The halt for files visual-qa failed."""
    return (f"visual-qa FAILED {len(fails)} asset(s): "
            + "; ".join(f"{Path(a.get('path', '?')).name}: {', '.join(a.get('defects') or [])[:140]}" for a in fails[:8])
            + f" (moved {n_moved} failing file(s) to _previews/qa/rejected/: a re-drive rebuilds ONLY those, with these defects as feedback)")


def _take_files(state: LongformState, node: str, exp: Sequence[Expectation], last: Mapping[str, Verdict], qa_file: Path,
                n_sent: int) -> C.NodeUpdate:
    """The node's second half: visual-qa judges the files, and those that fail are moved aside to be built again."""
    proj = _proj(state)
    files = files_shown(proj, exp)
    if halt := judge_files(state, node, proj, files, last, qa_file):
        return halt
    entries = json.loads(qa_file.read_text(encoding="utf-8")).get("assets", [])
    fails = fails_among(entries, {s.shown.name for s in files})   # a verdict on a file already moved aside is not this round's
    if fails:
        moved = reject_qa_fails(fails, [(s.file, s.shown) for s in files], proj / "_previews" / "qa" / "rejected")
        return C.fail_node(state, node, _failed_qa(fails, len(moved)))
    return {"steps": C.record_step(state, node, "ran", f"{len(exp)} asset id(s) built ({n_sent} builder(s) dispatched), visual-qa PASS on {len(entries)} file(s)")}


def assets(state: LongformState) -> C.NodeUpdate:
    """Has every asset of the cover plan made that isn't on the disk yet, then has visual-qa judge the files. It halts the video on
    an asset that is still missing, and on a file that failed."""
    node = "assets"
    proj, scope = _proj(state), state.get("scope", "ALL")
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    plan_p = C.doc(proj, "cover_plan")
    if not plan_p.is_file():
        return C.fail_node(state, node, "COVER-PLAN.json missing")
    plan: dict[str, Any] = json.loads(plan_p.read_text(encoding="utf-8"))
    fs = C.final_spine(proj, scope)
    exp = asset_expectations(plan)
    if not exp:
        return C.fail_node(state, node, "the cover plan commits to no renderable assets")
    _make_folders(proj / "assets")
    qa_file, redo = proj / "assets" / "VISUAL-QA.json", _redo(state, node)
    last = {} if redo else last_verdicts(qa_file)
    jobs = builder_jobs([Found(e, asset_files(proj, e)) for e in exp], last, redo)
    wb_problems = _build(state, node, fs, plan, jobs, last)
    missing = [e for e in exp if not asset_files(proj, e)]
    if missing:
        return C.fail_node(state, node, _still_missing(missing, wb_problems))
    return _take_files(state, node, exp, last, qa_file, len(jobs))
