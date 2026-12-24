# batch_graph.py — the BATCH ORCHESTRATOR: one invocation drives a livestream through ALL
# THREE LANES and refuses to report DONE while any lane is still pending.
#
# Built 2026-09-10 after batch `kaspa`: the intake graph printed its LANE FRONTIER banner
# ("Lane 3's ONLY precondition is its plan file. Do not hold it for Lane 2.") and the
# human/Claude orchestrator still never invoked Lane 3. An advisory banner cannot stop a
# lane from being forgotten; only a graph that OWNS the DAG can. This is the "full batch
# orchestrator" the ORCHESTRATOR-PLAN's Phase 2 section deferred, built to the same rules
# as every segment: wrap, verify from disk, halt on failure, zero retries, SQLite
# checkpoints, stub mode, artifacts on disk are the contract.
#
# Topology (supervisor; peers never spawn peers):
#
#   START -> intake -> register -> launch_lane3 -> lane2_select -> lane2_cut
#         -> gate_4b (HITL: interrupt unless approved) -> lane2_tighten_plan -> lane2_tighten
#         -> gate_2nd (HITL) -> lane2_finish -> lane2_build =Send per short=> clip_build
#         -> lane2_build_join -> lane2_publish -> join_lane3 -> verify_batch -> END
#
#   * clip_build    = a SUBGRAPH, one run per short (map-reduce with Send): plan -> images ->
#                     image_check -> build, image_check looping back to images for a fix round.
#                     See "the per-short build SUBGRAPH" in clip_build.py.
#
#   * intake        = the Wave 1 intake graph, run as a subprocess (`run.py --source`).
#   * launch_lane3  = Lane 3 runs CONCURRENTLY as its own detached process
#                     (`run.py lane3 --batch <b>` = drafter agent -> repurpose graph ->
#                     visual-qa). It is fire-and-VERIFY: join_lane3 waits on it, re-launches
#                     it if it died, and verify_batch refuses DONE until
#                     batches.json pipelines.repurpose == "done". A lane can no longer be
#                     forgotten, and Lane 3 never waits behind a Lane 2 gate.
#   * Judgment steps spawn HEADLESS CLAUDE AGENTS (`claude -p --agent <name>`) the way
#     nodes spawn ffmpeg, then verify the agent's ARTIFACT from disk (never its chat text):
#     clip-strategist -> clip-plan.json · tighten-strategist -> tighten-plan.json ·
#     lane3-drafter -> <batch>-lane3-plan.json · remotion-builder -> 7-built PASS ·
#     publish-meta-author -> publish-meta.json · visual-qa -> report (non-fatal).
#   * The ONLY human gates are Mike's 4b review and 2nd review. They are literal LangGraph
#     interrupts: the run ends with exit code 2 and prints the resume command;
#     `run.py batch --batch <b> --resume --approve 4b [--delete 2,5]` continues.
#     Approvals are ALSO persisted in progress.json `gates`, so a fresh thread honours them.
#   * `--until 4b|2nd|finish|build|publish` scopes a run (e.g. "up to clip generation only"):
#     Lane 2 stops there, Lane 3 is still awaited, and the report says what was skipped.
#   * Every node is redo-safe: it derives "already done" from disk (phase strings written by
#     the segments themselves) and skips, so `--resume` and re-invocation are always safe.
#
# Known limitation: the dashboard heartbeat (lane_progress.json) is one file; while Lane 3
# runs concurrently its segments overwrite the supervisor's heartbeat and vice versa. The
# run LOG for each is authoritative (graph/data/batch-<b>.log, lane3-<b>.log).
#
# Cut out so far (order D3-1): batch_registry.py (a batch's entry in batches.json), batch_queues.py (look-ups in the
# posting queues), lanes_report.py (the lanes status report), agent_json.py (saves the JSON an agent returned as text),
# clip_selection.py (the clip-strategist's plan), tighten_plan.py (the tighten-strategist's plan), review_gates.py
# (Mike's verdict at a gate), evals_record.py (writes into the evals record), batch_state.py (the graphs' state keys),
# clip_build.py (builds one short; its own parts: short_build_prompts.py, broll_worklist.py, image_rounds.py,
# build_slots.py, chatgpt_turns.py). The functions here that call them pass this file's own paths, clock and helpers
# in, because the checks set fakes on THIS module (test_batch_graph_faked_names.py).

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from datetime import date, datetime
from pathlib import Path
from typing import IO, Any, List, Mapping, Optional, cast

from langgraph.graph import END, START, StateGraph
from langgraph.types import Overwrite, Send

import batch_queues
import batch_registry
import build_slots
import clip_build
import clip_selection
import evals_record
import intake_graph as ig
import lanes_report
import review_gates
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
from headless_agent import (  # noqa: E402,F401
    FABLE_FALLBACK_MODEL, FABLE_LIMIT_RE, agent_cmd, claude_cmd, headless_env,
    needs_one_line, one_line, run_with_fallbacks)
LANE3_OUT = REPO_ROOT / "repurpose" / "output"
SHORTS_QUEUE = REPO_ROOT / "schedule-tweets" / "data" / "shorts.json"
LANE_BATCH = 9          # supervisor lane number on the dashboard
LANE_LANE3 = 8          # the lane-3 wrapper (draft -> repurpose -> visual-qa)
UNTIL_STAGES = ["4b", "2nd", "finish", "build", "publish"]
GATE_EXIT_CODE = 2      # "waiting on a human gate" — distinct from 1 = failed

# Windows creation flags so a detached child survives this process ending at a gate.
_detached = 0
if os.name == "nt":
    _detached = subprocess.CREATE_NEW_PROCESS_GROUP | getattr(subprocess, "DETACHED_PROCESS", 0x8)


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
    if not pid:
        return False
    if os.name == "nt":
        r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True)
        return str(pid) in r.stdout
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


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

def _step(state: BatchState | Lane3State, node: str, status: str, detail: str = "") -> dict[str, dict[str, str]]:
    steps = dict(state.get("steps") or {})
    steps[node] = {"status": status, "detail": detail, "at": now_iso()}
    print(f"[batch] {node}: {status}{(' — ' + detail) if detail else ''}", flush=True)
    return steps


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
    """Spawn a headless Claude agent (`claude -p --agent <name>`) like any other tool,
    tee its output to graph/data/<log_name>, and return (rc, output). The CALLER verifies
    the agent's artifact from disk; nothing here trusts the chat text. `marker` = a file
    that holds the agent's pid while it runs (a resumed supervisor reads it to avoid
    double-spawning the same work); removed on exit.

    The toolkit's retry rules (headless_agent.run_with_fallbacks): API OVERLOAD (Mike, 2026-10-27, after batch
    `best-time` clip 3's remotion-builder died 3 min in on "API Error: 529 Overloaded" and sat unbuilt for an hour)
    = wait a minute and run once more on the same model; FABLE ALLOWANCE (Mike, 2026-08-09; in code 2026-09-14 after
    both Lane 2 + 3 advisors of batch `perpspad` died in 6s) = run once more with --model opus (the CLI flag beats the
    agent frontmatter; the definitions are never edited)."""
    if state.get("stub"):
        return (0 if state["stub"] == "ok" else 1), f"STUB agent {agent}"
    def once(model: Optional[str]) -> tuple[int, str]:
        return _spawn_agent_once(state, node, agent, prompt, log_name, marker, model=model)
    def say(m: str) -> None:
        print(f"[batch] {node}: {m}", flush=True)
    return run_with_fallbacks(once, agent=agent, say=say)


def _spawn_agent_once(state: Mapping[str, object], node: str, agent: str, prompt: str, log_name: str,
                      marker: Optional[Path], model: Optional[str]):
    base = claude_cmd()
    if needs_one_line(base):
        # Only the cmd.exe shim is available: it would cut the prompt at its first newline, so flatten it to one line.
        prompt = one_line(prompt)
    cmd = agent_cmd(base, agent, prompt, model=model)
    print(f"[batch] {node}: spawning headless agent {agent}"
          f"{f' (--model {model})' if model else ''} (log {log_name})", flush=True)
    started = time.monotonic()
    env = headless_env()
    proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace", env=env, cwd=str(REPO_ROOT))
    if marker is not None:
        try:
            marker.parent.mkdir(parents=True, exist_ok=True)
            marker.write_text(f"{proc.pid} {now_iso()}", encoding="utf-8")
        except Exception:
            pass
    lines = []
    log = DATA / log_name
    DATA.mkdir(parents=True, exist_ok=True)
    with open(log, "a", encoding="utf-8") as lf:
        lf.write(f"\n===== {agent} @ {now_iso()} =====\n")
        for line in cast(IO[str], proc.stdout):   # stdout=PIPE, so never None
            lines.append(line)
            lf.write(line)
            lf.flush()
            _beat(state, node, f"{agent}: {line.strip()[:120]}")
    proc.wait()
    if marker is not None:
        try:
            marker.unlink()
        except Exception:
            pass
    print(f"[batch] {node}: agent {agent} exit {proc.returncode} after "
          f"{(time.monotonic() - started) / 60:.1f} min", flush=True)
    return proc.returncode, "".join(lines)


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

def intake(state: BatchState) -> BatchUpdate:
    node = "intake"
    _beat(state, node, "checking intake artifacts")
    if state.get("stub"):
        rc, out = run_segment(state, node, ["--source", "stub.mkv"])
        return ({"steps": _step(state, node, "stub")} if rc == 0 else
                {"status": "failed", "error": out, "steps": _step(state, node, "failed", out)})
    if intake_done(state):
        return {"steps": _step(state, node, "skipped", "artifacts on disk")}
    if not (source := state.get("source")):
        err = ("intake artifacts are missing and no --source was given; pass the recording "
               "path to run the intake graph")
        return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    args = ["--source", source, "--min-sil", str(state.get("min_sil", 0.5))]
    if state.get("skip_longform"):
        args.append("--skip-longform")
    rc, out = run_segment(state, node, args)
    if rc != 0 or not intake_done(state):
        err = f"intake graph exit {rc} or artifacts still missing; tail:\n{out[-1200:]}"
        return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    return {"steps": _step(state, node, "ran")}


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


def _launch_lane3_process(state: BatchState) -> int:
    batch = state["batch"]
    log = lane3_log_path(batch)
    DATA.mkdir(parents=True, exist_ok=True)
    lf = open(log, "a", encoding="utf-8")
    lf.write(f"\n===== lane3 launched by batch orchestrator @ {now_iso()} =====\n")
    lf.flush()
    proc = subprocess.Popen(
        [sys.executable, "-u", str(RUN_PY), "lane3", "--batch", batch, "--resume"],
        stdout=lf, stderr=subprocess.STDOUT, cwd=str(REPO_ROOT), env=headless_env(),
        creationflags=_detached, close_fds=True)
    lane3_pid_path(batch).write_text(str(proc.pid), encoding="utf-8")
    print(f"[batch] lane3 running concurrently: pid {proc.pid}, log {log}", flush=True)
    return proc.pid


def launch_lane3(state: BatchState) -> BatchUpdate:
    node = "launch_lane3"
    batch = state["batch"]
    if state.get("stub"):
        return {"steps": _step(state, node, "stub")}
    if pipelines(batch).get("repurpose") == "done":
        return {"steps": _step(state, node, "skipped", "lane 3 already done")}
    old = lane3_pid_path(batch)
    if old.is_file():
        pid = int(old.read_text().strip() or 0)
        if pid_alive(pid):
            return {"lane3_pid": pid, "steps": _step(state, node, "skipped", f"lane 3 already running pid {pid}")}
    pid = _launch_lane3_process(state)
    return {"lane3_pid": pid, "steps": _step(state, node, "ran", f"pid {pid}")}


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
    node = "lane2_cut"
    batch = state["batch"]
    if state.get("stub"):
        rc, out = run_segment(state, node, ["cut", "--batch", batch])
        return ({"steps": _step(state, node, "stub")} if rc == 0 else
                {"status": "failed", "error": out, "steps": _step(state, node, "failed", out)})
    if prog(batch).get("clips"):
        return {"steps": _step(state, node, "skipped", "progress.json past cut")}
    rc, out = run_segment(state, node, ["cut", "--batch", batch])
    if rc != 0 or not prog(batch).get("clips"):
        err = f"cut graph exit {rc}; tail:\n{out[-1200:]}"
        return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    return {"steps": _step(state, node, "ran", f"{len(prog(batch)['clips'])} clips cut")}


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
    node = "lane2_tighten"
    batch = state["batch"]
    if state.get("stub"):
        rc, out = run_segment(state, node, ["tighten", "--batch", batch])
        return ({"steps": _step(state, node, "stub")} if rc == 0 else
                {"status": "failed", "error": out, "steps": _step(state, node, "failed", out)})
    if prog(batch).get("phase") in ("5B-desilenced", "6-transcribed") or \
            any(str(c.get("phase", "")).startswith("7-") for c in prog(batch).get("clips", [])):
        return {"steps": _step(state, node, "skipped", f"phase {prog(batch).get('phase')}")}
    rc, out = run_segment(state, node, ["tighten", "--batch", batch, "--min-sil",
                                        str(state.get("shorts_min_sil", 0.25))])
    if rc != 0 or prog(batch).get("phase") != "5B-desilenced":
        err = f"tighten graph exit {rc}; phase {prog(batch).get('phase')!r}; tail:\n{out[-1200:]}"
        return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    return {"steps": _step(state, node, "ran", "5B-desilenced")}


def gate_2nd(state: BatchState) -> BatchUpdate:
    return _gate(state, "2nd", "delete_2nd")


def lane2_finish(state: BatchState) -> BatchUpdate:
    node = "lane2_finish"
    batch = state["batch"]
    if state.get("stub"):
        rc, out = run_segment(state, node, ["finish", "--batch", batch])
        return ({"steps": _step(state, node, "stub")} if rc == 0 else
                {"status": "failed", "error": out, "steps": _step(state, node, "failed", out)})
    if prog(batch).get("phase") == "6-transcribed" or \
            any(str(c.get("phase", "")).startswith("7-") for c in prog(batch).get("clips", [])):
        return {"steps": _step(state, node, "skipped", f"phase {prog(batch).get('phase')}")}
    rc, out = run_segment(state, node, ["finish", "--batch", batch])
    if rc != 0 or prog(batch).get("phase") != "6-transcribed":
        err = f"finish graph exit {rc}; phase {prog(batch).get('phase')!r}; tail:\n{out[-1200:]}"
        return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    return {"steps": _step(state, node, "ran", "6-transcribed, render-assets staged")}


def _built(c: dict[str, Any]) -> bool:
    return str(c.get("phase", "")) == "7-built" and "PASS" in str(c.get("gate", ""))


# ── the per-short build step ────────────────────────────────────────────────────
# clip_build.py builds one short, and says how it goes. Here is what it is given: the paths, the stage lock, the
# generator and the other names of this file that the checks set fakes on.
STAGE_LOCK = SHORTS / "_tooling" / "stage_lock.py"
# The generator bounds itself (each image ~8 min of capture waits + one retry; an image cap is
# waited out up to 3 h; another run holding the Chrome profile up to 30 min). This is only the
# backstop for a wedged process: per image to make, plus the cap and profile allowances.
GEN_MIN_PER_IMAGE = 20
GEN_ALLOWANCE_MIN = 3 * 60 + 30


def clip_dir(batch: str, slug: str) -> Path:
    return SHORTS / batch / slug


def broll_plan_path(batch: str, slug: str) -> Path:
    return clip_dir(batch, slug) / "BROLL-PLAN.md"


def broll_list_path(batch: str, slug: str) -> Path:
    return clip_dir(batch, slug) / "broll-images.json"


def broll_qa_path(batch: str, slug: str) -> Path:
    return clip_dir(batch, slug) / "broll-visual-qa.md"


def _stage_lock(action: str, stage: str, owner: str) -> int:
    """Acquire records THIS process as the holder: the slot is then broken only if the batch
    process dies, never for its age (a clip waiting out a ChatGPT image cap holds it for hours).
    Every clip's prep now waits on this one lock, so a waiter may queue behind several clips'
    images: the wait timeout is 12 h, not the tool's 3 h default."""
    extra = ["--holder-pid", str(os.getpid()), "--timeout-min", "720"] if action == "acquire" else []
    r = subprocess.run([sys.executable, "-u", str(STAGE_LOCK), action, stage, "--owner", owner] + extra,
                       cwd=str(REPO_ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(f"[batch] stage_lock {action} {stage} ({owner}) exit {r.returncode}: "
              f"{(r.stdout or '').strip()[-300:]}", flush=True)
    return r.returncode


CHATGPT_TURNS = ChatGPTTurns()


def _kill_tree(pid: int) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
    else:
        try:
            os.kill(pid, 9)
        except OSError:
            pass


def _run_generator(state: ClipBuildState, node: str, c: dict[str, Any], n_missing: int,
                   marker: Optional[Path] = None) -> int:
    """Step 2 in CODE: run gen_batch.py on the clip's worklist, caller holding the chatgpt lock.
    No agent wraps it any more (2026-11-23): the image-gen agent ran it in a tool call that its
    CLI cuts off at 10 min, so every clip's run died after one or two images, Chrome closed and
    reopened, and the agent re-ran it (clip 2 of evaa-pieverse: 146 min). gen_batch skips files
    that exist, rejects a captured reference or a duplicate sibling itself, and waits out
    ChatGPT's image cap itself, so there is nothing here to decide."""
    batch, slug, n = state["batch"], c["slug"], c["n"]
    lst = broll_list_path(batch, slug)
    log = DATA / f"gen-{batch}-{n}.log"
    cmd = [sys.executable, "-u", str(chatgpt_image_dir() / "gen_batch.py"), "--list", str(lst), "--prefix", "broll",
           "--batch", batch]
    limit_s = (GEN_MIN_PER_IMAGE * max(1, n_missing) + GEN_ALLOWANCE_MIN) * 60
    print(f"[batch] {node}: clip {n} generating {n_missing} image(s) (log {log.name})", flush=True)
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    t0 = time.monotonic()
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(f"\n===== gen_batch @ {now_iso()} =====\n")
        fh.flush()
        proc = subprocess.Popen(cmd, cwd=str(REPO_ROOT), stdin=subprocess.DEVNULL, stdout=fh,
                                stderr=subprocess.STDOUT, env=env)
        if marker is not None:
            try:
                marker.parent.mkdir(parents=True, exist_ok=True)
                marker.write_text(f"{proc.pid} {now_iso()}", encoding="utf-8")
            except OSError:
                pass
        beat_at = 0.0
        try:
            while proc.poll() is None:
                time.sleep(10)
                el = time.monotonic() - t0
                if el - beat_at >= 300:
                    _beat(state, node, f"clip {n}: generating images ({int(el // 60)} min)")
                    beat_at = el
                if el > limit_s:
                    print(f"[batch] {node}: clip {n} generator still running after {int(el // 60)} min "
                          f"(backstop {limit_s // 60} min): stopping it", flush=True)
                    _kill_tree(proc.pid)
                    break
        finally:
            rc = proc.wait()
            if marker is not None:
                try:
                    marker.unlink()
                except OSError:
                    pass
    print(f"[batch] {node}: clip {n} generator exit {rc} after {(time.monotonic() - t0) / 60:.1f} min", flush=True)
    return rc


def build_marker(batch: str, slug: str) -> Path:
    return SHORTS / batch / slug / ".building.pid"


def _marker_pid(marker: Path) -> Optional[int]:
    try:
        return int(marker.read_text(encoding="utf-8").split()[0])
    except Exception:
        return None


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


def lane2_build(state: BatchState) -> BatchUpdate:
    """FAN-OUT: pick the shorts to build and send each to its own clip_build run (`_send_clips`).
    Up to `max_prep` shorts are in plan / images / image_check at once (env BATCH_MAX_PREP, default
    4) and at most `max_builders` build at once (env BATCH_MAX_BUILDERS, default 2), each
    overridable per run so a resumed supervisor can change it. A short whose `.building.pid`
    marker points at a LIVE process is being built by someone else (a previous supervisor
    incarnation, or a hand-spawned builder): it is not sent, lane2_build_join WAITS for it."""
    node = "lane2_build"
    batch = state["batch"]
    if state.get("stub"):
        return {"build_plan": {"stub": True}, "clip_results": Overwrite([])}
    workers = int(os.environ.get("BATCH_MAX_BUILDERS") or state.get("max_builders") or 2)
    workers = max(1, workers)
    prep_workers = max(1, int(os.environ.get("BATCH_MAX_PREP") or state.get("max_prep") or PREP_WORKERS_DEFAULT))
    surviving = [c for c in prog(batch).get("clips", []) if not str(c.get("gate", "")).startswith("deleted")]
    # --clips scope (Mike, 2026-11-02, batch kaspa-cocktails: "only clip 1 into the queue, the others later",
    # so the shorts do not hog the run queue while a longform has priority). Held clips are NOT deleted:
    # a later `run.py batch --batch <b> --clips N,N --until build` builds them.
    scope = [int(n) for n in (state.get("build_clips") or [])]
    if scope:
        held = [c["n"] for c in surviving if c["n"] not in scope]
        surviving = [c for c in surviving if c["n"] in scope]
        print(f"[batch] {node}: scoped by --clips to {scope}; held for later: {held}", flush=True)
    todo, external = [], []
    for c in surviving:
        if _built(c):
            continue
        m = build_marker(batch, c["slug"])
        pid = _marker_pid(m) if m.is_file() else None
        if pid and pid_alive(pid):
            external.append({"n": c["n"], "slug": c["slug"], "pid": pid})
        else:
            if m.is_file():
                m.unlink()          # stale marker from a dead builder
            todo.append(c)
    plan = {"todo": todo, "external": external, "scoped": bool(scope),
            "surviving": [{"n": c["n"], "slug": c["slug"]} for c in surviving],
            "max_prep": prep_workers, "max_builders": workers}
    if not todo and not external:
        return {"build_plan": {**plan, "skip": True}, "clip_results": Overwrite([])}
    print(f"[batch] {node}: {len(todo)} to build (images for {prep_workers} at a time, "
          f"builds {workers} at a time)"
          + (f"; {len(external)} already building elsewhere: "
             f"{[(x['n'], x['pid']) for x in external]}" if external else ""), flush=True)
    _beat(state, node, f"building {len(todo)} clip(s), {workers} concurrent")
    build_slots.make_fresh(batch, prep_workers, workers)
    return {"build_plan": plan, "clip_results": Overwrite([])}


def _send_clips(state: BatchState) -> str | List[object]:
    """The conditional edge after lane2_build: one Send per short to build, else straight to the join."""
    plan = state.get("build_plan") or {}
    if not plan.get("todo"):
        return "lane2_build_join"
    return [Send("clip_build", {"batch": state["batch"], "stub": state.get("stub") or "", "clip": c,
                                "max_prep": plan["max_prep"], "max_builders": plan["max_builders"]})
            for c in plan["todo"]]


def lane2_build_join(state: BatchState) -> BatchUpdate:
    """FAN-IN: runs once every clip_build run has ended. Waits for the shorts outside builders are
    building, then verifies EVERY surviving short from progress.json. The step keeps the name
    `lane2_build` (run.py's re-drive list, the run queue and the dashboard read that name)."""
    node = "lane2_build"
    batch = state["batch"]
    plan = state.get("build_plan") or {}
    if state.get("stub") or plan.get("stub"):
        return {"steps": _step(state, node, "stub")}
    if plan.get("skip"):
        return {"steps": _step(state, node, "skipped",
                               "every " + ("scoped" if plan.get("scoped") else "surviving") + " clip is 7-built PASS")}
    rows = sorted(state.get("clip_results") or [], key=lambda r: r.get("n") or 0)
    errors = [r["error"] for r in rows if r.get("error")]
    for e in errors:
        print(f"[batch] {node}: {e}", flush=True)
    waited = 0
    for x in plan.get("external") or []:
        while pid_alive(x["pid"]):
            _beat(state, node, f"waiting on external builder pid {x['pid']} (clip {x['n']}, {waited // 60} min)")
            time.sleep(30)
            waited += 30
        m = build_marker(batch, x["slug"])
        if m.is_file():
            m.unlink()
    surviving = plan.get("surviving") or []
    fresh = {c["n"]: c for c in prog(batch).get("clips", [])}
    still = [c["slug"] for c in surviving if not _built(fresh.get(c["n"], {}))]
    if still:
        err = f"clips not 7-built PASS after the builders: {still}" + ("; " + "; ".join(errors) if errors else "")
        return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    return {"steps": _step(state, node, "ran",
                           f"{len(plan.get('todo') or [])} built here, {len(plan.get('external') or [])} awaited; "
                           f"all {len(surviving)} 7-built PASS")}


def _queued_slugs(batch: str) -> set[str]:
    return batch_queues.queued_slugs(read_json(SHORTS_QUEUE, None), batch)


def _queued_date(batch: str) -> Optional[str]:
    return batch_queues.queued_date(read_json(SHORTS_QUEUE, None), batch)


def lane2_publish(state: BatchState) -> BatchUpdate:
    """INCREMENTAL: stage every 7-built PASS clip that is not in shorts.json yet (the
    publish segment is idempotent per clip and names the stragglers). Never skips just
    because something is already queued (Mike, 2026-09-10: clip 4 went to review while
    seven builders were still running)."""
    node = "lane2_publish"
    batch = state["batch"]
    if state.get("stub"):
        rc, out = run_segment(state, node, ["publish", "--batch", batch])
        return ({"steps": _step(state, node, "stub")} if rc == 0 else
                {"status": "failed", "error": out, "steps": _step(state, node, "failed", out)})
    built = [c for c in prog(batch).get("clips", []) if _built(c)]
    queued = _queued_slugs(batch)
    todo = [c for c in built if c["slug"] not in queued]
    if not todo:
        return {"steps": _step(state, node, "skipped", f"{len(queued)} queued, nothing new to stage")}
    meta = SHORTS / batch / "publish-meta.json"
    covered = set()
    if meta.is_file():
        m = read_json(meta, {}) or {}
        covered = {c.get("slug") for c in (m.get("clips") or []) if isinstance(c, dict)}
    if any(c["slug"] not in covered for c in todo):
        _beat(state, node, "publish-meta-author drafting hooks/captions/tags")
        rc, out = spawn_agent(state, node, "publish-meta-author",
                              f"Author or EXTEND `{meta}` for batch `{batch}` per "
                              f"`video-creation/PUBLISH-SHORTS.md`: an entry (slug, title, hook, "
                              f"caption, tags) for EVERY clip that is 7-built with a PASS gate in "
                              f"`{prog_path(batch)}`. Keep existing entries exactly as they are. "
                              f"No em dashes.",
                              f"agent-publish-meta-{batch}.log")
        m = read_json(meta, {}) if meta.is_file() else {}
        covered = {c.get("slug") for c in ((m or {}).get("clips") or []) if isinstance(c, dict)}
        lacking = [c["slug"] for c in todo if c["slug"] not in covered]
        if lacking:
            err = (f"publish-meta-author exit {rc}; publish-meta.json still lacks {lacking}. "
                   f"tail: {out[-800:]}")
            return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    pub_date = _queued_date(batch) or state.get("publish_date") or str(date.today())
    rc, out = run_segment(state, node, ["publish", "--batch", batch, "--date", pub_date])
    now = _queued_slugs(batch)
    missing = [c["slug"] for c in todo if c["slug"] not in now]
    if rc != 0 or missing:
        err = f"publish graph exit {rc}; not staged: {missing}; tail: {out[-1200:]}"
        return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    return {"steps": _step(state, node, "ran",
                           f"staged {len(todo)} clip(s) under date {pub_date}; "
                           f"{len(now)} queued total")}


def join_lane3(state: BatchState) -> BatchUpdate:
    """Wait for the concurrent Lane 3 process; relaunch it ONCE per invocation if it died
    before finishing. Lane 3 can never be silently forgotten past this node."""
    node = "join_lane3"
    batch = state["batch"]
    if state.get("stub"):
        return {"steps": _step(state, node, "stub")}
    relaunched = False
    pid = state.get("lane3_pid")
    if not pid and lane3_pid_path(batch).is_file():
        pid = int(lane3_pid_path(batch).read_text().strip() or 0)
    waited = 0
    while True:
        if pipelines(batch).get("repurpose") == "done":
            return {"steps": _step(state, node, "ran" if waited else "skipped",
                                   f"lane 3 done (waited {waited // 60} min)")}
        if pid_alive(pid):
            _beat(state, node, f"waiting on lane 3 (pid {pid}, {waited // 60} min)")
            time.sleep(30)
            waited += 30
            continue
        if relaunched:
            err = (f"lane 3 process ended without pipelines.repurpose=done (twice). Read "
                   f"{lane3_log_path(batch)} and re-run `run.py lane3 --batch {batch} --resume`.")
            return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
        print(f"[batch] {node}: lane 3 not running and not done — relaunching once", flush=True)
        pid = _launch_lane3_process(state)
        relaunched = True


def verify_batch(state: BatchState) -> BatchUpdate:
    node = "verify_batch"
    batch = state["batch"]
    if state.get("stub"):
        return {"status": "done", "summary": {"stub": True}, "steps": _step(state, node, "stub")}
    p = prog(batch)
    clips = [c for c in p.get("clips", []) if not str(c.get("gate", "")).startswith("deleted")]
    queued = _queued_slugs(batch)
    lane2_stage = (
        "published" if clips and all(c["slug"] in queued for c in clips) else
        f"partially published ({sum(1 for c in clips if c['slug'] in queued)}/{len(clips)} staged)"
        if queued else
        "built" if clips and all(_built(c) for c in clips) else
        str(p.get("phase") or ("cut" if clips else "not started")))
    summary: dict[str, object] = {
        "batch": batch,
        "lane1_longform": "queued" if longs_has(batch) else
                          ("skipped" if state.get("skip_longform") else "MISSING"),
        "lane2_shorts": "skipped" if (_shorts_skipped(state) and not clips) else lane2_stage,
        "lane2_clips": len(clips),
        "lane3_repurpose": pipelines(batch).get("repurpose", "MISSING"),
        "lane3_queued": queue_counts(batch),
        "until": state.get("until") or "",
    }
    lane3_ok = summary["lane3_repurpose"] == "done"
    lane1_ok = summary["lane1_longform"] in ("queued", "skipped")
    lane2_ok = (summary["lane2_shorts"] in ("published", "skipped")) or bool(state.get("until"))
    if lane3_ok and lane1_ok and lane2_ok:
        return {"status": "done", "summary": summary, "steps": _step(state, node, "ran")}
    err = f"batch NOT complete: {json.dumps(summary)}"
    return {"status": "failed", "error": err, "summary": summary,
            "steps": _step(state, node, "failed", err)}


# ── routing ──────────────────────────────────────────────────────────────────

def _shorts_skipped(state: BatchState) -> bool:
    """--skip-shorts (Mike's "no clips at all", 2026-12-12). The flag, or the registry marker it leaves
    (pipelines.shorts == "skip"), so a later re-drive without the flag still skips Lane 2."""
    if state.get("skip_shorts"):
        return True
    return ((reg_entry(state["batch"]) or {}).get("pipelines") or {}).get("shorts") == "skip"


def _after_launch_lane3(state: BatchState) -> str:
    if state.get("status") == "failed":
        return END
    return "join_lane3" if _shorts_skipped(state) else "lane2_select"


def _after(node: str, next_node: str, until_key: Optional[str] = None):
    def route(state: BatchState) -> str:
        if state.get("status") == "failed":
            return END
        if until_key and state.get("until") == until_key:
            return "join_lane3"
        return next_node
    return route


def build_batch_graph(checkpointer: Any = None) -> Any:
    g = StateGraph(BatchState)
    for name, fn in [("intake", intake), ("register", register),
                     ("launch_lane3", launch_lane3), ("lane2_select", lane2_select),
                     ("lane2_cut", lane2_cut), ("gate_4b", gate_4b),
                     ("lane2_tighten_plan", lane2_tighten_plan), ("lane2_tighten", lane2_tighten),
                     ("gate_2nd", gate_2nd), ("lane2_finish", lane2_finish),
                     ("lane2_build", lane2_build), ("clip_build", build_clip_graph()),
                     ("lane2_build_join", lane2_build_join), ("lane2_publish", lane2_publish),
                     ("join_lane3", join_lane3), ("verify_batch", verify_batch)]:
        g.add_node(name, fn)
    g.add_edge(START, "intake")
    g.add_conditional_edges("intake", _after("intake", "register"))
    g.add_conditional_edges("register", _after("register", "launch_lane3"))
    g.add_conditional_edges("launch_lane3", _after_launch_lane3)
    g.add_conditional_edges("lane2_select", _after("lane2_select", "lane2_cut"))
    g.add_conditional_edges("lane2_cut", _after("lane2_cut", "gate_4b", until_key="4b"))
    g.add_conditional_edges("gate_4b", _after("gate_4b", "lane2_tighten_plan"))
    g.add_conditional_edges("lane2_tighten_plan", _after("lane2_tighten_plan", "lane2_tighten"))
    g.add_conditional_edges("lane2_tighten", _after("lane2_tighten", "gate_2nd", until_key="2nd"))
    g.add_conditional_edges("gate_2nd", _after("gate_2nd", "lane2_finish"))
    g.add_conditional_edges("lane2_finish", _after("lane2_finish", "lane2_build", until_key="finish"))
    # the build step: fan out one clip_build subgraph run per short (Send), fan back in at the join
    g.add_conditional_edges("lane2_build", _send_clips, ["clip_build", "lane2_build_join"])
    g.add_edge("clip_build", "lane2_build_join")
    g.add_conditional_edges("lane2_build_join", _after("lane2_build_join", "lane2_publish", until_key="build"))
    g.add_conditional_edges("lane2_publish", _after("lane2_publish", "join_lane3"))
    g.add_conditional_edges("join_lane3", _after("join_lane3", "verify_batch"))
    g.add_edge("verify_batch", END)
    return g.compile(checkpointer=checkpointer)


# ── Lane 3 wrapper graph: draft (agent) -> repurpose (segment) -> visual-qa (agent) ─

def _lane3_prompt(batch: str) -> str:
    return (f"Draft Lane 3 for livestream batch `{batch}`. Load its entry in batches.json and honor "
            f"briefs.lane3 in full if present. Write and validate "
            f"`repurpose/output/{batch}-lane3-plan.json` per your instructions, then report.")


def _plan_valid(batch: str) -> Optional[str]:
    p = lane3_plan_path(batch)
    if not p.is_file():
        return "plan file missing"
    sys.path.insert(0, str(REPO_ROOT / "repurpose" / "scripts"))
    from queue_writer import validate_lane3_plan  # noqa: E402
    try:
        plan = json.loads(p.read_text(encoding="utf-8"))
        if plan.get("batch") != batch:
            return f"plan batch {plan.get('batch')!r} != {batch!r}"
        validate_lane3_plan(plan)
    except SystemExit as e:
        return f"INVALID: {e}"
    except Exception as e:
        return f"unreadable: {e}"
    return None


def l3_draft(state: Lane3State) -> NodeUpdate:
    node = "draft"
    batch = state["batch"]
    if state.get("stub"):
        return {"steps": _step(state, node, "stub")}
    if pipelines(batch).get("repurpose") == "done":
        return {"steps": _step(state, node, "skipped", "lane 3 already done")}
    problem = _plan_valid(batch)
    if problem is None:
        return {"steps": _step(state, node, "skipped", "valid plan on disk")}
    print(f"[lane3] draft needed ({problem})", flush=True)
    rc, out = spawn_agent(state, node, "lane3-drafter", _lane3_prompt(batch),
                          f"agent-lane3-drafter-{batch}.log")
    problem = _plan_valid(batch)
    if problem:
        err = f"lane3-drafter exit {rc}; plan {problem}. tail:\n{out[-1000:]}"
        return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    return {"steps": _step(state, node, "ran", "plan validated")}


def l3_repurpose(state: Lane3State) -> NodeUpdate:
    node = "repurpose"
    batch = state["batch"]
    if state.get("stub"):
        rc, out = run_segment(state, node, ["repurpose", "--batch", batch])
        return ({"steps": _step(state, node, "stub")} if rc == 0 else
                {"status": "failed", "error": out, "steps": _step(state, node, "failed", out)})
    if pipelines(batch).get("repurpose") == "done":
        return {"steps": _step(state, node, "skipped", "pipelines.repurpose already done")}
    # never --resume here: the repurpose graph is idempotent (existing images/entries are
    # skipped) and a --resume on a thread with no checkpoint raises EmptyInputError
    # (caught live on kaspa, 2026-09-10).
    rc, out = run_segment(state, node, ["repurpose", "--batch", batch])
    flag = pipelines(batch).get("repurpose")
    if rc != 0 or flag not in ("done", "partial"):
        err = f"repurpose graph exit {rc}; pipelines.repurpose={flag!r}; tail:\n{out[-1500:]}"
        return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    if flag == "partial":
        # everything that verified is queued; the HELD ledger names the rest. The batch
        # supervisor's join relaunches this lane once, which retries the missing images.
        return {"steps": _step(state, node, "ran", "PARTIAL: some entries held back "
                               "(see repurpose/output/<batch>-lane3-held.json)")}
    return {"steps": _step(state, node, "ran", json.dumps(queue_counts(batch)))}


def l3_visual_qa(state: Lane3State) -> NodeUpdate:
    """Report-only gate: opens every generated image and writes a PASS/FAIL report for
    Mike. A FAIL never fails the lane (the copy is queued; a bad image is a regen call)."""
    node = "visual_qa"
    batch = state["batch"]
    if state.get("stub"):
        return {"steps": _step(state, node, "stub")}
    report = LANE3_OUT / f"{batch}-lane3-visual-qa.md"
    if report.is_file():
        return {"steps": _step(state, node, "skipped", f"report exists {report.name}")}
    plan = read_json(lane3_plan_path(batch), {}) or {}
    sub = {"x-tweets": "x", "yt-posts": "yt", "ig-single": "ig"}
    files = [str(REPO_ROOT / "schedule-tweets" / "images" / sub.get(im["purpose"], "x") /
                 f"{im['purpose']}-{im['image_id']}-{im['slug']}.png")
             for im in plan.get("images", [])]
    prompt = (f"Visual-QA every Lane 3 image of batch `{batch}` against its prompt in "
              f"`{lane3_plan_path(batch)}` and the house style (repurpose/SKILL.md image sections; "
              f"carousel slides must match their version exemplar, no stray text, no chartreuse "
              f"drift on V1, counters exactly once). Files:\n" + "\n".join(files) +
              f"\n\nWrite the per-asset PASS/FAIL report with specific defects and the fix to "
              f"`{report}`. Report only; change nothing.")
    rc, out = spawn_agent(state, node, "visual-qa", prompt, f"agent-visual-qa-{batch}.log")
    if not report.is_file() and rc == 0 and (out or "").strip():
        # visual-qa carries no Write tool; it returns the report as text (perpspad 2026-09-14:
        # 17/17 PASS came back as chat and "no report" was logged). Persist it ourselves.
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(f"# {batch} — Lane 3 visual QA (persisted from agent output "
                          f"{now_iso()})\n\n{out}", encoding="utf-8")
    detail = "report written" if report.is_file() else f"agent exit {rc}, no report (non-fatal)"
    return {"steps": _step(state, node, "ran", detail)}


def build_lane3_graph(checkpointer: Any = None) -> Any:
    g = StateGraph(Lane3State)
    g.add_node("draft", l3_draft)
    g.add_node("repurpose", l3_repurpose)
    g.add_node("visual_qa", l3_visual_qa)
    g.add_edge(START, "draft")
    g.add_conditional_edges("draft", _after("draft", "repurpose"))
    g.add_conditional_edges("repurpose", _after("repurpose", "visual_qa"))
    g.add_edge("visual_qa", END)
    return g.compile(checkpointer=checkpointer)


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
