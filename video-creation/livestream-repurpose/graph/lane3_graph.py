"""lane3_graph.py: lane 3's own graph, which turns a batch's transcript into queued posts (cut from batch_graph.py, order
D3-1).

draft (the lane3-drafter agent writes the plan) -> repurpose (the segment `run.py repurpose` makes the images and fills
the posting queues) -> visual_qa (the visual-qa agent looks at the images). `run.py lane3` runs it, as a process beside
the batch (lane3_process.py).

Everything a node reads, starts or waits for comes in as `tools`. batch_graph.py makes it new for each call of a node,
from the names on that module at that moment: the checks set fakes there, and a copy in here would go past them
(test_batch_graph_faked_names.py).
"""
from __future__ import annotations

import json
import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from langgraph.graph import END, START, StateGraph

from batch_publish import RunSegment
from batch_state import Lane3State
from clip_build import SpawnAgent
from intake_graph import now_iso, read_json
from livestream_types import NodeUpdate
from step_record import record_step
from step_routes import after

Node = Callable[[Lane3State], NodeUpdate]
# Which folder of schedule-tweets/images an image is in, by its purpose; any other purpose: x.
IMAGE_FOLDERS = {"x-tweets": "x", "yt-posts": "yt", "ig-single": "ig"}


@dataclass(frozen=True)
class Lane3Tools:
    """What the nodes use from outside, for one call of a node."""
    pipelines: Callable[[str], dict[str, Any]]      # batch -> each lane's marker in batches.json, read now
    queue_counts: Callable[[str], dict[str, int]]   # batch -> its entries in each posting queue, read now
    plan_path: Callable[[str], Path]                # batch -> where its lane 3 plan is
    output: Path                                    # repurpose/output, where the image check's report goes
    writer_scripts: Path                            # the folder of queue_writer.py, which has the plan's validator
    images: Path                                    # schedule-tweets/images
    spawn_agent: SpawnAgent
    run_segment: RunSegment


# ── draft ───────────────────────────────────────────────────────────────────────────────────────────────────────────
def draft_plan(state: Lane3State, tools: Lane3Tools) -> NodeUpdate:
    node = "draft"
    batch = state["batch"]
    if state.get("stub"):
        return {"steps": record_step(state, node, "stub")}
    if tools.pipelines(batch).get("repurpose") == "done":
        return {"steps": record_step(state, node, "skipped", "lane 3 already done")}
    problem = _plan_problem(batch, tools.plan_path(batch), tools.writer_scripts)
    if problem is None:
        return {"steps": record_step(state, node, "skipped", "valid plan on disk")}
    print(f"[lane3] draft needed ({problem})", flush=True)
    rc, out = tools.spawn_agent(state, node, "lane3-drafter", _draft_prompt(batch),
                                f"agent-lane3-drafter-{batch}.log")
    problem = _plan_problem(batch, tools.plan_path(batch), tools.writer_scripts)
    if problem:
        err = f"lane3-drafter exit {rc}; plan {problem}. tail:\n{out[-1000:]}"
        return {"status": "failed", "error": err, "steps": record_step(state, node, "failed", err)}
    return {"steps": record_step(state, node, "ran", "plan validated")}


def _draft_prompt(batch: str) -> str:
    """The lane3-drafter's instructions."""
    return (f"Draft Lane 3 for livestream batch `{batch}`. Load its entry in batches.json and honor "
            f"briefs.lane3 in full if present. Write and validate "
            f"`repurpose/output/{batch}-lane3-plan.json` per your instructions, then report.")


def _plan_problem(batch: str, plan: Path, scripts: Path) -> str | None:
    """Reads the plan file: what is wrong with it, or None. `scripts` is queue_writer.py's folder."""
    if not plan.is_file():
        return "plan file missing"
    sys.path.insert(0, str(scripts))
    from queue_writer import validate_lane3_plan
    try:
        return _wrong_with(json.loads(plan.read_text(encoding="utf-8")), batch, validate_lane3_plan)
    except Exception as e:
        return f"unreadable: {e}"


def _wrong_with(plan: Any, batch: str, validate: Callable[[Any], object]) -> str | None:
    """Judges a plan: what is wrong with it, or None. `validate` stops with SystemExit at the first broken rule."""
    if plan.get("batch") != batch:
        return f"plan batch {plan.get('batch')!r} != {batch!r}"
    try:
        validate(plan)
    except SystemExit as e:
        return f"INVALID: {e}"
    return None


# ── repurpose ───────────────────────────────────────────────────────────────────────────────────────────────────────
def run_repurpose(state: Lane3State, tools: Lane3Tools) -> NodeUpdate:
    node = "repurpose"
    batch = state["batch"]
    if state.get("stub"):
        rc, out = tools.run_segment(state, node, ["repurpose", "--batch", batch])
        return ({"steps": record_step(state, node, "stub")} if rc == 0 else
                {"status": "failed", "error": out, "steps": record_step(state, node, "failed", out)})
    if tools.pipelines(batch).get("repurpose") == "done":
        return {"steps": record_step(state, node, "skipped", "pipelines.repurpose already done")}
    # never --resume here: the repurpose graph is idempotent (existing images/entries are
    # skipped) and a --resume on a thread with no checkpoint raises EmptyInputError
    # (caught live on kaspa, 2026-09-10).
    rc, out = tools.run_segment(state, node, ["repurpose", "--batch", batch])
    flag = tools.pipelines(batch).get("repurpose")
    end = _segment_end(rc, flag)
    if end == "failed":
        err = f"repurpose graph exit {rc}; pipelines.repurpose={flag!r}; tail:\n{out[-1500:]}"
        return {"status": "failed", "error": err, "steps": record_step(state, node, "failed", err)}
    if end == "partial":
        # everything that verified is queued; the HELD ledger names the rest. The batch
        # supervisor's join relaunches this lane once, which retries the missing images.
        return {"steps": record_step(state, node, "ran", "PARTIAL: some entries held back "
                                     "(see repurpose/output/<batch>-lane3-held.json)")}
    return {"steps": record_step(state, node, "ran", json.dumps(tools.queue_counts(batch)))}


def _segment_end(rc: int, flag: object) -> Literal["done", "partial", "failed"]:
    """How the segment ended, by its exit code and the marker it left in batches.json."""
    if rc != 0 or flag not in ("done", "partial"):
        return "failed"
    return "partial" if flag == "partial" else "done"


# ── visual_qa ───────────────────────────────────────────────────────────────────────────────────────────────────────
def check_images(state: Lane3State, tools: Lane3Tools) -> NodeUpdate:
    """Report-only gate: opens every generated image and writes a PASS/FAIL report for
    Mike. A FAIL never fails the lane (the copy is queued; a bad image is a regen call)."""
    node = "visual_qa"
    batch = state["batch"]
    if state.get("stub"):
        return {"steps": record_step(state, node, "stub")}
    report = tools.output / f"{batch}-lane3-visual-qa.md"
    if report.is_file():
        return {"steps": record_step(state, node, "skipped", f"report exists {report.name}")}
    plan_path = tools.plan_path(batch)
    files = _image_files(read_json(plan_path, {}) or {}, tools.images)
    rc, out = tools.spawn_agent(state, node, "visual-qa", _check_prompt(batch, plan_path, files, report),
                                f"agent-visual-qa-{batch}.log")
    if not report.is_file() and rc == 0 and (out or "").strip():
        # visual-qa carries no Write tool; it returns the report as text (perpspad 2026-09-14:
        # 17/17 PASS came back as chat and "no report" was logged). Persist it ourselves.
        _save_report(report, batch, out)
    detail = "report written" if report.is_file() else f"agent exit {rc}, no report (non-fatal)"
    return {"steps": record_step(state, node, "ran", detail)}


def _image_files(plan: Mapping[str, Any], images: Path) -> list[str]:
    """Where each image of the plan is, under `images`."""
    return [str(images / IMAGE_FOLDERS.get(im["purpose"], "x") /
                f"{im['purpose']}-{im['image_id']}-{im['slug']}.png")
            for im in plan.get("images", [])]


def _check_prompt(batch: str, plan: Path, files: list[str], report: Path) -> str:
    """The visual-qa agent's instructions."""
    return (f"Visual-QA every Lane 3 image of batch `{batch}` against its prompt in "
            f"`{plan}` and the house style (repurpose/SKILL.md image sections; "
            f"carousel slides must match their version exemplar, no stray text, no chartreuse "
            f"drift on V1, counters exactly once). Files:\n" + "\n".join(files) +
            f"\n\nWrite the per-asset PASS/FAIL report with specific defects and the fix to "
            f"`{report}`. Report only; change nothing.")


def _save_report(report: Path, batch: str, text: str) -> None:
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(f"# {batch} — Lane 3 visual QA (persisted from agent output "
                      f"{now_iso()})\n\n{text}", encoding="utf-8")


# ── the graph around them ───────────────────────────────────────────────────────────────────────────────────────────
def build_lane3_graph(draft: Node, repurpose: Node, visual_qa: Node, checkpointer: Any) -> Any:
    """The graph around the three nodes. batch_graph.py gives it its own functions, which hand each node its tools."""
    g = StateGraph(Lane3State)
    g.add_node("draft", draft)
    g.add_node("repurpose", repurpose)
    g.add_node("visual_qa", visual_qa)
    g.add_edge(START, "draft")
    g.add_conditional_edges("draft", after("draft", "repurpose"))
    g.add_conditional_edges("repurpose", after("repurpose", "visual_qa"))
    g.add_edge("visual_qa", END)
    return g.compile(checkpointer=checkpointer)
