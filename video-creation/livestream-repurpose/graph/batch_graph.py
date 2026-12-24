# batch_graph.py — the BATCH ORCHESTRATOR: one invocation drives a livestream through ALL
# THREE LANES and refuses to report DONE while any lane is still pending.
#
# Its story, its topology and its known limitation are told in batch_wiring.py, which wires the graph. HERE is what only
# this module can hold: the names the checks set their fakes on, the names run.py, clip_evals.py and the tests take from
# it, and for each node a thin function that calls the module with its work. What a node uses from outside (paths, clock,
# agents, segments) goes with that call as a tools object, built from this file's names at that moment: a moved module
# with a copy of its own would go past the fakes (test_batch_graph_faked_names.py).
#
# THE RUNNERS: agent_run.py, image_generator.py, stage_lock_tool.py, process_alive.py, lane3_process.start_process and
# intake_graph.run_streaming start or look at REAL processes. Each is called by ONE function here (spawn_agent,
# _run_generator, _stage_lock, pid_alive, _launch_lane3_process, run_segment), whose name the checks fake. Never call
# one from anywhere else: that call goes past the fake.

from __future__ import annotations

import os
import sys
import time
from datetime import date, datetime
from pathlib import Path
from typing import Any, List, Mapping, Optional

import agent_run
import batch_build
import batch_paths
import batch_publish
import batch_queues
import batch_registry
import batch_segments
import batch_verdict
import batch_wiring
import clip_build
import clip_selection
import evals_record
import image_generator
import intake_graph as ig
import lane3_graph
import lane3_process
import lanes_report
import process_alive
import review_gates
import stage_lock_tool
import step_routes
import tighten_plan
from agent_json import persist_agent_json as persist_agent_json
from batch_state import BatchState as BatchState, ClipBuildState as ClipBuildState, Lane3State
from build_slots import PREP_WORKERS_DEFAULT as PREP_WORKERS_DEFAULT
from chatgpt_turns import ChatGPTTurns as ChatGPTTurns
from clip_selection import clip_prompt_template as clip_prompt_template, clip_prompt_text as clip_prompt_text
from intake_graph import (  # noqa: F401
    DATA, LONGS_FILE, REPO_ROOT, TRANSCRIPTS, now_iso, read_json, write_json_atomic,
    write_progress,
)
from livestream_types import BatchUpdate, ClipFiles, ClipUpdate, LanesStatus, MediaPaths, NodeUpdate
from short_row import is_built as _built

HERE = Path(__file__).resolve().parent
RUN_PY = HERE / "run.py"
LSR = HERE.parent
SCRIPTS = LSR / "scripts"
CLIP_EVALS = LSR / "skills" / "clip-evals"
MEDIA = LSR / "media"
SHORTS = REPO_ROOT / "video-creation" / "shorts"
BATCHES = REPO_ROOT / "batches.json"
sys.path.append(str(REPO_ROOT / "scripts"))
from sibling_repos import chatgpt_image_dir  # noqa: E402  gen_batch.py: the chatgpt-image plugin (claude-toolkit)
from sibling_repos import headless_agent_dir  # noqa: E402  the ONE headless-agent launcher (claude-toolkit)
if str(headless_agent_dir()) not in sys.path:
    sys.path.insert(0, str(headless_agent_dir()))
# claude program + environment + retry rules (529: once more after a minute; Fable allowance out: once more on Opus).
# This file, the longform graph's common.py and linkedin-automation's find_jobs.py each kept a copy until 2026-12-09.
# FABLE_LIMIT_RE / FABLE_FALLBACK_MODEL stay readable as batch_graph.<name> (clip_evals.py reads them).
from headless_agent import FABLE_FALLBACK_MODEL, FABLE_LIMIT_RE, claude_cmd, headless_env  # noqa: E402
LANE3_OUT = REPO_ROOT / "repurpose" / "output"
SHORTS_QUEUE = REPO_ROOT / "schedule-tweets" / "data" / "shorts.json"
LANE_BATCH = 9          # supervisor lane number on the dashboard
UNTIL_STAGES = ["4b", "2nd", "finish", "build", "publish"]
GATE_EXIT_CODE = 2      # "waiting on a human gate" — distinct from 1 = failed


# ── small disk helpers ───────────────────────────────────────────────────────

def reg_entry(batch: str) -> Optional[dict[str, Any]]:
    return batch_registry.read_entry(BATCHES, batch)


def reg_write(entry: dict[str, Any]):
    batch_registry.write_entry(BATCHES, entry)


def _files(batch: str) -> batch_paths.BatchFiles:
    return batch_paths.batch_files(batch, shorts=SHORTS, logs=DATA, lane3_out=LANE3_OUT)


def prog(batch: str) -> dict[str, Any]:
    p = read_json(_files(batch).progress, None)
    return p if isinstance(p, dict) else {}


def prog_write(batch: str, p: dict[str, Any]):
    p["last_updated"] = datetime.now().isoformat(timespec="seconds")
    write_json_atomic(_files(batch).progress, p)


def clip_plan_path(batch: str) -> Path:
    return _files(batch).clip_plan


def media_paths(state: BatchState) -> MediaPaths:
    batch = state["batch"]
    return batch_paths.media_paths(batch, reg_entry(batch), state.get("media_dir"), state.get("source"),
                                   media=MEDIA, transcripts=TRANSCRIPTS, root=REPO_ROOT)


def longs_has(batch: str) -> bool:
    return batch_queues.longs_has(read_json(LONGS_FILE, None), batch)


def pipelines(batch: str) -> dict[str, Any]:
    return batch_registry.pipelines(reg_entry(batch))


def pid_alive(pid: Optional[int]) -> bool:
    return process_alive.is_alive(pid)


def shorts_queued(batch: str) -> int:
    return batch_queues.shorts_queued(read_json(SHORTS_QUEUE, None), batch)


def queue_counts(batch: str) -> dict[str, int]:
    """How many of this batch's Lane 3 entries sit in each queue file: see batch_queues.lane3_counts."""
    sys.path.insert(0, str(REPO_ROOT / "repurpose" / "scripts"))
    from queue_writer import QUEUE_FILES, _entry_key  # noqa: E402
    plan = read_json(_files(batch).lane3_plan, None)
    queues = batch_queues.read_lane3_queues(REPO_ROOT / "schedule-tweets" / "data", QUEUE_FILES)
    return batch_queues.lane3_counts(batch, plan, queues, QUEUE_FILES, _entry_key)


# ── running things ───────────────────────────────────────────────────────────

def _beat(state: Mapping[str, object], node: str, event: str):
    if state.get("no_heartbeat"):        # an evals replay (clip_evals.py replay) is not a batch run
        return
    write_progress({
        "lane": LANE_BATCH, "lane_name": "batch", "node": node,
        "batch": state.get("batch"), "status": "running", "stub": bool(state.get("stub")),
        "started_at": now_iso(), "updated_at": now_iso(), "pid": os.getpid(),
        "index": None, "total": None, "last_event": event[:200], "ok": 0, "errors": 0,
    })


def run_segment(state: Mapping[str, object], node: str, args: List[str]):
    """Run one `run.py <segment> ...` as a subprocess, streamed + heartbeat. Returns
    (rc, output). Stub mode never launches anything."""
    if state.get("stub"):
        return (0 if state["stub"] == "ok" else 1), f"STUB {state['stub']} {' '.join(args)}"
    cmd = [sys.executable, "-u", str(RUN_PY), *args]
    print(f"[batch] {node}: run.py {' '.join(args)}", flush=True)
    return ig.run_streaming(cmd, lane=LANE_BATCH, node=node)


def spawn_agent(state: Mapping[str, object], node: str, agent: str, prompt: str, log_name: str,
                marker: Optional[Path] = None) -> tuple[int, str]:
    """Runs a headless Claude agent to its end: its exit code and all it said (agent_run.run_agent says how). `marker` is
    a file that holds the agent's pid while it runs. Stub mode never starts anything."""
    if state.get("stub"):
        return (0 if state["stub"] == "ok" else 1), f"STUB agent {agent}"
    return agent_run.run_agent(
        agent, prompt, claude=claude_cmd, folder=REPO_ROOT, logs=DATA, log_name=log_name, marker=marker, node=node,
        beat=lambda event: _beat(state, node, event), clock=time.monotonic)


# ── gates (HITL) ─────────────────────────────────────────────────────────────

def _apply_deletes(batch: str, gate: str, deletes: List[int]) -> List[int]:
    """4b/2nd verdicts: a deleted clip leaves clip-plan.json clips[] (numbers stay frozen;
    the tighten validator refuses a deleted clip in its plan)."""
    if not deletes:
        return []
    applied = review_gates.delete_from_plan(clip_plan_path(batch), gate, deletes)
    p = prog(batch)
    review_gates.mark_deleted(p, gate, deletes)
    if p:
        prog_write(batch, p)
    return applied


def _record_gate(batch: str, gate: str, deletes: List[int], missed: Optional[str] = None) -> str:
    p = prog(batch)
    review_gates.approve(p, gate, deletes)
    prog_write(batch, p)
    return evals_record.record_gate(CLIP_EVALS, batch, gate, read_json(clip_plan_path(batch), {}) or {}, missed)


def _gate(state: BatchState, gate: str, delete_key: str) -> BatchUpdate:
    return review_gates.pass_gate(state, gate, delete_key, review_gates.GateTools(
        progress=prog, dashboard=_files(state["batch"]).dashboard, apply_deletes=_apply_deletes, record=_record_gate,
        beat=_beat))


# ── nodes ────────────────────────────────────────────────────────────────────

def _segment_tools() -> batch_segments.SegmentTools:
    """What the nodes that are one segment of run.py each use from this file, read at each call: see _clip_tools."""
    return batch_segments.SegmentTools(media_paths=media_paths, longs_has=longs_has, progress=prog, beat=_beat,
                                       run_segment=run_segment)


def intake(state: BatchState) -> BatchUpdate:
    return batch_segments.run_intake(state, _segment_tools())


def register(state: BatchState) -> BatchUpdate:
    return batch_registry.register_batch(state, batch_registry.RegisterTools(
        read_entry=reg_entry, write_entry=reg_write, media_paths=media_paths, root=REPO_ROOT,
        today=lambda: str(date.today())))


def _launch_lane3_process(batch: str) -> int:
    """Starts the batch's lane 3: a REAL run (agent, images, posting queues). A test or a check sets its stand-in on
    this name, and both nodes below get it."""
    DATA.mkdir(parents=True, exist_ok=True)
    files = _files(batch)
    return lane3_process.start_process(batch, run_py=RUN_PY, folder=REPO_ROOT, log=files.lane3_log,
                                       pid_file=files.lane3_pid, env=headless_env())


def _process_tools() -> lane3_process.ProcessTools:
    """What the two nodes that keep lane 3 running use from this file, read at each call of a node: see _clip_tools."""
    return lane3_process.ProcessTools(
        pipelines=pipelines, pid_file=lambda batch: _files(batch).lane3_pid,
        log_file=lambda batch: _files(batch).lane3_log, pid_alive=pid_alive, launch=_launch_lane3_process, beat=_beat,
        sleep=time.sleep)


def launch_lane3(state: BatchState) -> BatchUpdate:
    return lane3_process.launch_lane3(state, _process_tools())


def _clip_prompt(state: BatchState) -> str:
    batch = state["batch"]
    mp = media_paths(state)
    e = reg_entry(batch) or {}
    brief = ((e.get("briefs") or {}).get("clips")) or "none"
    return clip_prompt_text(batch, mp["chunks"], mp["plain"], mp["words"], mp["vertical"],
                            clip_plan_path(batch), brief)


def _evals_selected(state: BatchState, master_len: float, log: Path, log_offset: int) -> str:
    batch = state["batch"]
    def read_inputs() -> evals_record.SelectionInputs:
        mp = media_paths(state)
        return ({"chunks": mp["chunks"], "plain": mp["plain"], "words": mp["words"]},
                ((reg_entry(batch) or {}).get("briefs") or {}).get("clips"))
    return evals_record.stamp_selection(
        CLIP_EVALS, batch, clip_plan_path(batch), clip_prompt_template(), read_inputs, master_seconds=master_len,
        log=log, log_offset=log_offset, limit_re=FABLE_LIMIT_RE, fallback_model=FABLE_FALLBACK_MODEL)


def lane2_select(state: BatchState) -> BatchUpdate:
    batch = state["batch"]
    return clip_selection.select_clips(state, clip_selection.SelectionTools(
        plan=clip_plan_path(batch), log=DATA / f"agent-clip-strategist-{batch}.log", scripts=SCRIPTS,
        prompt=_clip_prompt, media_paths=media_paths, stamp=_evals_selected, beat=_beat, spawn_agent=spawn_agent))


def lane2_cut(state: BatchState) -> BatchUpdate:
    return batch_segments.run_cut(state, _segment_tools())


def gate_4b(state: BatchState) -> BatchUpdate:
    return _gate(state, "4b", "delete_4b")


def _tighten_prompt(state: BatchState, group: List[dict[str, Any]], part: Path) -> str:
    batch = state["batch"]
    mp = media_paths(state)
    return tighten_plan.tighten_prompt_text(
        batch, group, part, clip_plan=clip_plan_path(batch), words=mp["words"], words_json=mp["words_json"],
        vertical=mp["vertical"], clips_dir=SHORTS / batch)


def lane2_tighten_plan(state: BatchState) -> BatchUpdate:
    files = _files(state["batch"])
    return tighten_plan.plan_tightening(state, tighten_plan.TightenTools(
        clip_plan=files.clip_plan, plan=files.tighten_plan, folder=files.folder, scripts=SCRIPTS,
        prompt=_tighten_prompt, media_paths=media_paths, today=lambda: str(date.today()), beat=_beat,
        spawn_agent=spawn_agent))


def lane2_tighten(state: BatchState) -> BatchUpdate:
    return batch_segments.run_tighten(state, _segment_tools())


def gate_2nd(state: BatchState) -> BatchUpdate:
    return _gate(state, "2nd", "delete_2nd")


def lane2_finish(state: BatchState) -> BatchUpdate:
    return batch_segments.run_finish(state, _segment_tools())


# ── the per-short build step ────────────────────────────────────────────────────
# clip_build.py builds one short, and says how it goes. Here is what it is given: the paths, the stage lock, the
# generator and the other names of this file that the checks set fakes on.

def broll_list_path(batch: str, slug: str) -> Path:
    return _clip_files(batch, slug).worklist


def _stage_lock(action: str, stage: str, owner: str) -> int:
    return stage_lock_tool.ask_tool(action, stage, owner, folder=REPO_ROOT)


CHATGPT_TURNS = ChatGPTTurns()


def _run_generator(state: ClipBuildState, node: str, c: dict[str, Any], n_missing: int,
                   marker: Optional[Path] = None) -> int:
    """Makes the images that are missing of a short's worklist, caller holding the chatgpt lock: the generator's exit
    code (image_generator.run_generator says how)."""
    batch, slug, n = state["batch"], c["slug"], c["n"]
    return image_generator.run_generator(
        broll_list_path(batch, slug), n_missing, program=chatgpt_image_dir() / "gen_batch.py", folder=REPO_ROOT,
        batch=batch, n=n, log=DATA / f"gen-{batch}-{n}.log", marker=marker, node=node,
        beat=lambda event: _beat(state, node, event), sleep=time.sleep, clock=time.monotonic)


def _clip_files(batch: str, slug: str) -> ClipFiles:
    files = _files(batch)
    return batch_paths.clip_files(files.folder, files.progress, slug)


def _clip_tools() -> clip_build.ClipTools:
    """What a node of the build step uses from this file, read from this module's names at EACH call of a node, so a
    fake set on one of them is what the node gets. Never kept in a variable of the module, never a default argument."""
    return clip_build.ClipTools(clip_files=_clip_files, spawn_agent=spawn_agent, run_generator=_run_generator,
                                stage_lock=_stage_lock, beat=_beat, turns=CHATGPT_TURNS)


def clip_plan(state: ClipBuildState) -> ClipUpdate:
    return clip_build.plan_short(state, _clip_tools())


def clip_images(state: ClipBuildState) -> ClipUpdate:
    return clip_build.make_images(state, _clip_tools())


def clip_image_check(state: ClipBuildState) -> ClipUpdate:
    return clip_build.check_images(state, _clip_tools())


def clip_build_short(state: ClipBuildState) -> ClipUpdate:
    return clip_build.build_short(state, _clip_tools())


def build_clip_graph() -> Any:
    return clip_build.build_clip_graph(clip_plan, clip_images, clip_image_check, clip_build_short)


# ── the batch's side of the build step, and publishing ───────────────────────────

def _build_tools() -> batch_build.BuildTools:
    """What the fan-out and the fan-in use from this file, read at each call of a node: see _clip_tools."""
    return batch_build.BuildTools(progress=prog, marker=lambda batch, slug: _clip_files(batch, slug).marker,
                                  pid_alive=pid_alive, beat=_beat, sleep=time.sleep)


def lane2_build(state: BatchState) -> BatchUpdate:
    return batch_build.fan_out(state, _build_tools())


def _send_clips(state: BatchState) -> str | List[object]:
    return batch_build.send_shorts(state)


def lane2_build_join(state: BatchState) -> BatchUpdate:
    return batch_build.fan_in(state, _build_tools())


def _queued_slugs(batch: str) -> set[str]:
    return batch_queues.queued_slugs(read_json(SHORTS_QUEUE, None), batch)


def _queued_date(batch: str) -> Optional[str]:
    return batch_queues.queued_date(read_json(SHORTS_QUEUE, None), batch)


def _publish_tools() -> batch_publish.PublishTools:
    """What the publishing step uses from this file, read at each call of the node: see _clip_tools."""
    return batch_publish.PublishTools(
        progress=prog, progress_path=lambda batch: _files(batch).progress,
        meta_path=lambda batch: _files(batch).publish_meta, queued_slugs=_queued_slugs, queued_date=_queued_date,
        today=lambda: str(date.today()), beat=_beat, spawn_agent=spawn_agent, run_segment=run_segment)


def lane2_publish(state: BatchState) -> BatchUpdate:
    return batch_publish.stage_shorts(state, _publish_tools())


def join_lane3(state: BatchState) -> BatchUpdate:
    return lane3_process.join_lane3(state, _process_tools())


def verify_batch(state: BatchState) -> BatchUpdate:
    return batch_verdict.judge_batch(state, batch_verdict.VerdictTools(
        progress=prog, longs_has=longs_has, queued_slugs=_queued_slugs, shorts_skipped=_shorts_skipped,
        pipelines=pipelines, queue_counts=queue_counts))


# ── routing ──────────────────────────────────────────────────────────────────

_after = step_routes.after      # the graphs' modules take it from step_routes; test_batch_lane3_graph.py from here


def _shorts_skipped(state: BatchState) -> bool:
    """--skip-shorts (Mike's "no clips at all", 2026-12-12). The flag, or the registry marker it leaves
    (pipelines.shorts == "skip"), so a later re-drive without the flag still skips Lane 2."""
    if state.get("skip_shorts"):
        return True
    return ((reg_entry(state["batch"]) or {}).get("pipelines") or {}).get("shorts") == "skip"


def build_batch_graph(checkpointer: Any = None) -> Any:
    nodes: dict[str, Any] = {
        "intake": intake, "register": register, "launch_lane3": launch_lane3, "lane2_select": lane2_select,
        "lane2_cut": lane2_cut, "gate_4b": gate_4b, "lane2_tighten_plan": lane2_tighten_plan,
        "lane2_tighten": lane2_tighten, "gate_2nd": gate_2nd, "lane2_finish": lane2_finish, "lane2_build": lane2_build,
        "clip_build": build_clip_graph(), "lane2_build_join": lane2_build_join, "lane2_publish": lane2_publish,
        "join_lane3": join_lane3, "verify_batch": verify_batch}
    return batch_wiring.build_batch_graph(nodes, _send_clips, _shorts_skipped, checkpointer)


# ── Lane 3 wrapper graph: draft (agent) -> repurpose (segment) -> visual-qa (agent) ─

def _lane3_tools() -> lane3_graph.Lane3Tools:
    """What the nodes of lane 3's graph use from this file, read at each call of a node: see _clip_tools."""
    return lane3_graph.Lane3Tools(
        pipelines=pipelines, queue_counts=queue_counts, plan_path=lambda batch: _files(batch).lane3_plan,
        output=LANE3_OUT, writer_scripts=REPO_ROOT / "repurpose" / "scripts",
        images=REPO_ROOT / "schedule-tweets" / "images", spawn_agent=spawn_agent, run_segment=run_segment)


def l3_draft(state: Lane3State) -> NodeUpdate:
    return lane3_graph.draft_plan(state, _lane3_tools())


def l3_repurpose(state: Lane3State) -> NodeUpdate:
    return lane3_graph.run_repurpose(state, _lane3_tools())


def l3_visual_qa(state: Lane3State) -> NodeUpdate:
    return lane3_graph.check_images(state, _lane3_tools())


def build_lane3_graph(checkpointer: Any = None) -> Any:
    return lane3_graph.build_lane3_graph(l3_draft, l3_repurpose, l3_visual_qa, checkpointer)


# ── the pending-lanes footer (printed by EVERY segment report + `run.py status`) ──

def lanes_status(batch: str) -> LanesStatus:
    files = _files(batch)
    return lanes_report.lanes_status(
        reg_entry(batch) or {}, prog(batch), queued=_queued_slugs(batch), is_built=_built,
        clip_plan_on_disk=files.clip_plan.is_file(), lane3_plan_on_disk=files.lane3_plan.is_file(),
        longform_queued=longs_has(batch))


def print_lanes_footer(batch: str):
    try:
        s = lanes_status(batch)
    except Exception as e:  # a footer must never fail a run
        print(f"  (lanes footer unavailable: {e})")
        return
    lanes_report.print_footer(batch, s)
