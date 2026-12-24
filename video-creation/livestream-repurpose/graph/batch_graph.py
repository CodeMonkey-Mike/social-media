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

import json
import os
import re
import sys
import time
from datetime import date, datetime
from pathlib import Path
from typing import Any, List, Mapping, Optional

import agent_run
import batch_build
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
from short_row import is_built as _built, is_deleted
from step_record import record_step as _step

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
LANE_LANE3 = 8          # the lane-3 wrapper (draft -> repurpose -> visual-qa)
UNTIL_STAGES = ["4b", "2nd", "finish", "build", "publish"]
GATE_EXIT_CODE = 2      # "waiting on a human gate" — distinct from 1 = failed


# ── small disk helpers ───────────────────────────────────────────────────────

def slugify(stem: str) -> str:
    s = re.sub(r"[^a-z0-9-]", "", stem.lower().replace(" ", "-"))
    return re.sub(r"-{2,}", "-", s).strip("-")


def reg_entry(batch: str) -> Optional[dict[str, Any]]:
    return batch_registry.read_entry(BATCHES, batch)


def reg_write(entry: dict[str, Any]):
    batch_registry.write_entry(BATCHES, entry)


def prog_path(batch: str) -> Path:
    return SHORTS / batch / "progress.json"


def prog(batch: str) -> dict[str, Any]:
    p = read_json(prog_path(batch), None)
    return p if isinstance(p, dict) else {}


def prog_write(batch: str, p: dict[str, Any]):
    p["last_updated"] = datetime.now().isoformat(timespec="seconds")
    write_json_atomic(prog_path(batch), p)


def clip_plan_path(batch: str) -> Path:
    return SHORTS / batch / "clip-plan.json"


def tighten_plan_path(batch: str) -> Path:
    return SHORTS / batch / "tighten-plan.json"


def publish_meta_path(batch: str) -> Path:
    return SHORTS / batch / "publish-meta.json"


def lane3_plan_path(batch: str) -> Path:
    return LANE3_OUT / f"{batch}-lane3-plan.json"


def lane3_log_path(batch: str) -> Path:
    return DATA / f"lane3-{batch}.log"


def lane3_pid_path(batch: str) -> Path:
    return DATA / f"lane3-{batch}.pid"


def media_paths(state: BatchState) -> MediaPaths:
    """Derive every intake artifact path from the media folder (the folder name is the
    artifact name — the intake graph's own rule)."""
    e = reg_entry(state["batch"])
    media_dir = Path(state.get("media_dir") or (
        Path(source).parent if (source := state.get("source")) else MEDIA / state["batch"]))
    name = media_dir.name
    tdir = Path(e["transcripts_dir"]) if e and e.get("transcripts_dir") else TRANSCRIPTS / f"{name} LOW BPS VERTICAL"
    if not tdir.is_absolute():
        tdir = REPO_ROOT / tdir
    vertical = Path(e["source_media"]) if e and e.get("source_media") else media_dir / f"{name} LOW BPS VERTICAL.mp4"
    if not vertical.is_absolute():
        vertical = REPO_ROOT / vertical
    return {
        "media_dir": media_dir, "name": name, "vertical": vertical, "tdir": tdir,
        "plain": tdir / f"{name} LOW BPS VERTICAL_plain.txt",
        "chunks": tdir / f"{name} LOW BPS VERTICAL_chunks_90s.txt",
        "words": tdir / f"{name} LOW BPS VERTICAL_words.txt",
        "words_json": tdir / f"{name} LOW BPS VERTICAL.json",
        "meta": media_dir / "longform-meta.json",
    }


def longs_has(batch: str) -> bool:
    return batch_queues.longs_has(read_json(LONGS_FILE, None), batch)


def intake_done(state: BatchState) -> bool:
    mp = media_paths(state)
    ok = mp["plain"].is_file() and mp["words_json"].is_file() and mp["vertical"].is_file()
    if not state.get("skip_longform"):
        ok = ok and longs_has(state["batch"])
    return ok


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
    plan = read_json(lane3_plan_path(batch), None)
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
    node = f"gate_{gate}"
    batch = state["batch"]
    if state.get("stub"):
        return {"steps": _step(state, node, "stub")}
    already = (prog(batch).get("gates") or {}).get(gate)
    if already:
        return {"steps": _step(state, node, "skipped", f"approved {already.get('approved_at')}")}
    verdict = review_gates.flag_verdict(gate, state.get("approve") or [], state.get(delete_key) or [],
                                        state.get("missed"), state.get("missed_gate"))
    if verdict is None:
        _beat(state, node, f"WAITING on Mike's {gate} review")
        verdict = review_gates.ask_mike(batch, gate, str(SHORTS / batch / "dashboard.html"))
    applied = _apply_deletes(batch, gate, verdict.deletes)
    note = _record_gate(batch, gate, applied, verdict.missed)
    return {"steps": _step(state, node, "ran", f"approved {verdict.how}; deleted {applied}; {note}")}


# ── nodes ────────────────────────────────────────────────────────────────────

def _segment_tools() -> batch_segments.SegmentTools:
    """What the nodes that are one segment of run.py each use from this file, read at each call: see _clip_tools."""
    return batch_segments.SegmentTools(intake_done=intake_done, progress=prog, beat=_beat, run_segment=run_segment)


def intake(state: BatchState) -> BatchUpdate:
    return batch_segments.run_intake(state, _segment_tools())


def register(state: BatchState) -> BatchUpdate:
    node = "register"
    batch = state["batch"]
    if state.get("stub"):
        return {"steps": _step(state, node, "stub")}
    e = reg_entry(batch)
    mp = media_paths(state)
    def rel(p: Path) -> str:
        return os.path.relpath(str(p), str(REPO_ROOT)).replace("\\", "/")
    briefs = batch_registry.given_briefs(state.get("lane3_brief"), state.get("clip_brief"))
    if not e:
        meta = read_json(mp["meta"], {}) or {}
        reg_write(batch_registry.new_entry(
            batch, name=mp["name"], title=meta.get("title"), vertical=rel(mp["vertical"]), plain=rel(mp["plain"]),
            tdir=rel(mp["tdir"]), today=str(date.today()), skip_shorts=bool(state.get("skip_shorts")),
            skip_longform=bool(state.get("skip_longform")), briefs=briefs))
        return {"steps": _step(state, node, "ran", "batches.json entry created" + (" (+briefs)" if briefs else ""))}
    updated = batch_registry.updated_entry(e, skip_shorts=bool(state.get("skip_shorts")), briefs=briefs)
    if updated == e:
        return {"steps": _step(state, node, "skipped", "already registered")}
    reg_write(updated)
    return {"steps": _step(state, node, "ran", "already registered (briefs/pipelines updated)")}


def _launch_lane3_process(batch: str) -> int:
    """Starts the batch's lane 3: a REAL run (agent, images, posting queues). A test or a check sets its stand-in on
    this name, and both nodes below get it."""
    DATA.mkdir(parents=True, exist_ok=True)
    return lane3_process.start_process(batch, run_py=RUN_PY, folder=REPO_ROOT, log=lane3_log_path(batch),
                                       pid_file=lane3_pid_path(batch), env=headless_env())


def _process_tools() -> lane3_process.ProcessTools:
    """What the two nodes that keep lane 3 running use from this file, read at each call of a node: see _clip_tools."""
    return lane3_process.ProcessTools(
        pipelines=pipelines, pid_file=lane3_pid_path, log_file=lane3_log_path, pid_alive=pid_alive,
        launch=_launch_lane3_process, beat=_beat, sleep=time.sleep)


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
    node = "lane2_select"
    batch = state["batch"]
    cp = clip_plan_path(batch)
    if state.get("stub"):
        return {"steps": _step(state, node, "stub")}
    if clip_selection.is_selected(cp):
        return {"steps": _step(state, node, "skipped", "clip-plan.json on disk")}
    _beat(state, node, "clip-strategist selecting clips")
    log = DATA / f"agent-clip-strategist-{batch}.log"
    log_offset = log.stat().st_size if log.is_file() else 0
    rc, out = spawn_agent(state, node, "clip-strategist", _clip_prompt(state), log.name)
    try:
        clip_selection.save_plan(rc, out, cp)
        master_len = clip_selection.check_plan(read_json(cp, {}), media_paths(state)["vertical"], SCRIPTS)
    except clip_selection.ClipPlanError as e:
        return {"status": "failed", "error": str(e), "steps": _step(state, node, "failed", str(e))}
    note = _evals_selected(state, master_len, log, log_offset)
    return {"steps": _step(state, node, "ran", f"{len(read_json(cp, {})['clips'])} clips planned; {note}")}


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
    node = "lane2_tighten_plan"
    batch = state["batch"]
    tp = tighten_plan_path(batch)
    if state.get("stub"):
        return {"steps": _step(state, node, "stub")}
    if tp.is_file():
        return {"steps": _step(state, node, "skipped", "tighten-plan.json on disk")}
    def ask_strategist(group: List[dict[str, Any]], part: Path, which: str) -> tuple[int, str]:
        _beat(state, node, f"tighten-strategist {which}")
        return spawn_agent(state, node, "tighten-strategist", _tighten_prompt(state, group, part),
                           f"agent-tighten-strategist-{batch}.log")
    try:
        clips = tighten_plan.surviving_clips(read_json(clip_plan_path(batch), {}))
        parts = tighten_plan.author_parts(tighten_plan.groups_of_four(clips), SHORTS / batch, ask_strategist)
        merged = tighten_plan.merge_parts(parts)
        plan = tighten_plan.whole_plan(batch, merged, str(date.today()))
        mp = media_paths(state)
        tighten_plan.check_plan(plan, read_json(clip_plan_path(batch), {}), mp["vertical"], mp["words_json"], SCRIPTS)
    except tighten_plan.TightenPlanError as e:
        return {"status": "failed", "error": str(e), "steps": _step(state, node, "failed", str(e))}
    write_json_atomic(tp, plan)
    return {"steps": _step(state, node, "ran", f"{len(merged)} clips planned from {len(parts)} part(s)")}


def lane2_tighten(state: BatchState) -> BatchUpdate:
    return batch_segments.run_tighten(state, _segment_tools())


def gate_2nd(state: BatchState) -> BatchUpdate:
    return _gate(state, "2nd", "delete_2nd")


def lane2_finish(state: BatchState) -> BatchUpdate:
    return batch_segments.run_finish(state, _segment_tools())


# ── the per-short build step ────────────────────────────────────────────────────
# clip_build.py builds one short, and says how it goes. Here is what it is given: the paths, the stage lock, the
# generator and the other names of this file that the checks set fakes on.

def clip_dir(batch: str, slug: str) -> Path:
    return SHORTS / batch / slug


def broll_plan_path(batch: str, slug: str) -> Path:
    return clip_dir(batch, slug) / "BROLL-PLAN.md"


def broll_list_path(batch: str, slug: str) -> Path:
    return clip_dir(batch, slug) / "broll-images.json"


def broll_qa_path(batch: str, slug: str) -> Path:
    return clip_dir(batch, slug) / "broll-visual-qa.md"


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


def build_marker(batch: str, slug: str) -> Path:
    return SHORTS / batch / slug / ".building.pid"


def _clip_files(batch: str, slug: str) -> ClipFiles:
    folder = clip_dir(batch, slug)
    return ClipFiles(
        folder=folder, plan=broll_plan_path(batch, slug), worklist=broll_list_path(batch, slug),
        report=broll_qa_path(batch, slug), rejected=folder / "_qa" / "rejected", marker=build_marker(batch, slug),
        project=SHORTS / batch, assets=SHORTS / batch / "render-assets", progress=prog_path(batch))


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
    return batch_build.BuildTools(progress=prog, marker=build_marker, pid_alive=pid_alive, beat=_beat,
                                  sleep=time.sleep)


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
        progress=prog, progress_path=prog_path, meta_path=publish_meta_path, queued_slugs=_queued_slugs,
        queued_date=_queued_date, today=lambda: str(date.today()), beat=_beat, spawn_agent=spawn_agent,
        run_segment=run_segment)


def lane2_publish(state: BatchState) -> BatchUpdate:
    return batch_publish.stage_shorts(state, _publish_tools())


def join_lane3(state: BatchState) -> BatchUpdate:
    return lane3_process.join_lane3(state, _process_tools())


def verify_batch(state: BatchState) -> BatchUpdate:
    node = "verify_batch"
    batch = state["batch"]
    if state.get("stub"):
        return {"status": "done", "summary": {"stub": True}, "steps": _step(state, node, "stub")}
    p = prog(batch)
    clips = [c for c in p.get("clips", []) if not is_deleted(c)]
    queued = _queued_slugs(batch)
    summary: dict[str, object] = {
        "batch": batch,
        "lane1_longform": batch_verdict.lane1_stage(longs_has(batch), skipped=bool(state.get("skip_longform"))),
        "lane2_shorts": batch_verdict.lane2_stage(clips, queued, p.get("phase"), skipped=_shorts_skipped(state)),
        "lane2_clips": len(clips),
        "lane3_repurpose": pipelines(batch).get("repurpose", "MISSING"),
        "lane3_queued": queue_counts(batch),
        "until": state.get("until") or "",
    }
    if batch_verdict.is_complete(summary):
        return {"status": "done", "summary": summary, "steps": _step(state, node, "ran")}
    err = f"batch NOT complete: {json.dumps(summary)}"
    return {"status": "failed", "error": err, "summary": summary,
            "steps": _step(state, node, "failed", err)}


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
        pipelines=pipelines, queue_counts=queue_counts, plan_path=lane3_plan_path, output=LANE3_OUT,
        writer_scripts=REPO_ROOT / "repurpose" / "scripts", images=REPO_ROOT / "schedule-tweets" / "images",
        spawn_agent=spawn_agent, run_segment=run_segment)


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
    return lanes_report.lanes_status(
        reg_entry(batch) or {}, prog(batch), queued=_queued_slugs(batch), is_built=_built,
        clip_plan_on_disk=clip_plan_path(batch).is_file(), lane3_plan_on_disk=lane3_plan_path(batch).is_file(),
        longform_queued=longs_has(batch))


def print_lanes_footer(batch: str):
    try:
        s = lanes_status(batch)
    except Exception as e:  # a footer must never fail a run
        print(f"  (lanes footer unavailable: {e})")
        return
    lanes_report.print_footer(batch, s)
