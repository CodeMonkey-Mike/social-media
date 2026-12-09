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
#                     See "the per-short build subgraph" below.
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

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import heapq
import itertools
import threading
import time
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Annotated, List, Optional, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Overwrite, Send, interrupt

import intake_graph as ig
from intake_graph import (  # noqa: F401
    DATA, LONGS_FILE, REPO_ROOT, TRANSCRIPTS, _now_iso, _read_json, _write_json_atomic,
    write_progress,
)

HERE = Path(__file__).resolve().parent
RUN_PY = HERE / "run.py"
LSR = HERE.parent
SCRIPTS = LSR / "scripts"
MEDIA = LSR / "media"
SHORTS = REPO_ROOT / "video-creation" / "shorts"
BATCHES = REPO_ROOT / "batches.json"
sys.path.append(str(REPO_ROOT / "scripts"))
from sibling_repos import chatgpt_image_dir  # noqa: E402  gen_batch.py: the chatgpt-image plugin (claude-toolkit)
LANE3_OUT = REPO_ROOT / "repurpose" / "output"
SHORTS_QUEUE = REPO_ROOT / "schedule-tweets" / "data" / "shorts.json"
LANE_BATCH = 9          # supervisor lane number on the dashboard
LANE_LANE3 = 8          # the lane-3 wrapper (draft -> repurpose -> visual-qa)
UNTIL_STAGES = ["4b", "2nd", "finish", "build", "publish"]
GATE_EXIT_CODE = 2      # "waiting on a human gate" — distinct from 1 = failed

# Windows creation flags so a detached child survives this process ending at a gate.
_DETACHED = 0
if os.name == "nt":
    _DETACHED = subprocess.CREATE_NEW_PROCESS_GROUP | getattr(subprocess, "DETACHED_PROCESS", 0x8)


def _add_clip_results(old: Optional[list], new: Optional[list]) -> list:
    """Reducer for `clip_results`: every clip_build run adds its row. lane2_build clears the list with
    Overwrite([]) before each fan-out, so a re-drive on the same thread never sees the last run's rows."""
    return list(old or []) + list(new or [])


class BatchState(TypedDict, total=False):
    batch: str
    source: str
    media_dir: str
    min_sil: float               # Lane 1 longform desilence knob (canonical 0.5)
    shorts_min_sil: float        # Lane 2 5B knob (canonical 0.25)
    skip_longform: bool
    publish_date: str
    until: str
    approve: List[str]
    delete_4b: List[int]
    delete_2nd: List[int]
    missed: Optional[str]        # --missed "...": what the clip-strategist should have found (evals recall)
    missed_gate: str             # the gate that --missed was said at
    max_builders: int
    max_prep: int                # clips in steps 1-3 (plan, images, image check) at once; env BATCH_MAX_PREP
    build_clips: List[int]       # per-run --clips scope for lane2_build (empty = every surviving clip)
    build_plan: dict             # lane2_build -> lane2_build_join: the shorts sent to clip_build, awaited, verified
    clip_results: Annotated[List[dict], _add_clip_results]   # one {n, slug, error} row per clip_build run
    lane3_brief: Optional[str]
    clip_brief: Optional[str]
    stub: str
    steps: dict
    lane3_pid: Optional[int]
    status: str
    error: str
    waiting_gate: str
    summary: dict


# ── small disk helpers ───────────────────────────────────────────────────────

def slugify(stem: str) -> str:
    s = re.sub(r"[^a-z0-9-]", "", stem.lower().replace(" ", "-"))
    return re.sub(r"-{2,}", "-", s).strip("-")


def reg_entry(batch: str) -> Optional[dict]:
    d = _read_json(BATCHES, None)
    if not isinstance(d, dict):
        return None
    for e in d.get("batches", []):
        if e.get("batch") == batch:
            return e
    return None


def reg_write(entry: dict):
    raw = BATCHES.read_text(encoding="utf-8")
    d = json.loads(raw)
    m = re.search(r'\n( +)"', raw)
    indent = len(m.group(1)) if m else 2
    found = False
    for i, e in enumerate(d["batches"]):
        if e.get("batch") == entry["batch"]:
            d["batches"][i] = entry
            found = True
    if not found:
        d["batches"].append(entry)
    BATCHES.write_text(json.dumps(d, indent=indent, ensure_ascii=False),
                       encoding="utf-8", newline="\n")


def prog_path(batch: str) -> Path:
    return SHORTS / batch / "progress.json"


def prog(batch: str) -> dict:
    p = _read_json(prog_path(batch), None)
    return p if isinstance(p, dict) else {}


def prog_write(batch: str, p: dict):
    p["last_updated"] = datetime.now().isoformat(timespec="seconds")
    _write_json_atomic(prog_path(batch), p)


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


def media_paths(state: BatchState) -> dict:
    """Derive every intake artifact path from the media folder (the folder name is the
    artifact name — the intake graph's own rule)."""
    e = reg_entry(state["batch"])
    media_dir = Path(state.get("media_dir") or (
        Path(state["source"]).parent if state.get("source") else MEDIA / state["batch"]))
    name = media_dir.name
    tdir = Path(e["transcripts_dir"]) if e and e.get("transcripts_dir") \
        else TRANSCRIPTS / f"{name} LOW BPS VERTICAL"
    if not tdir.is_absolute():
        tdir = REPO_ROOT / tdir
    vertical = Path(e["source_media"]) if e and e.get("source_media") \
        else media_dir / f"{name} LOW BPS VERTICAL.mp4"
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
    d = _read_json(LONGS_FILE, None)
    items = d.get("longs", d) if isinstance(d, dict) else d
    if not isinstance(items, list):
        return False
    return any(x.get("batch") == batch or str(x.get("id", "")).endswith(f"-{batch}")
               for x in items if isinstance(x, dict))


def intake_done(state: BatchState) -> bool:
    mp = media_paths(state)
    ok = mp["plain"].is_file() and mp["words_json"].is_file() and mp["vertical"].is_file()
    if not state.get("skip_longform"):
        ok = ok and longs_has(state["batch"])
    return ok


def pipelines(batch: str) -> dict:
    e = reg_entry(batch)
    return (e or {}).get("pipelines", {}) or {}


def pid_alive(pid: Optional[int]) -> bool:
    if not pid:
        return False
    if os.name == "nt":
        r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"],
                           capture_output=True, text=True)
        return str(pid) in r.stdout
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def shorts_queued(batch: str) -> int:
    d = _read_json(SHORTS_QUEUE, None)
    items = d.get("shorts", d) if isinstance(d, dict) else d
    if not isinstance(items, list):
        return 0
    return sum(1 for x in items if isinstance(x, dict) and x.get("batch") == batch)


def queue_counts(batch: str) -> dict:
    """How many of this batch's Lane 3 entries sit in each queue file (pending or posted).

    Lane 3 rows carry no `batch` field: the queue writer writes the plan's own entries, keyed
    by id, else image_id, else the tweet text (`queue_writer._entry_key`). So a row counts
    when its key is one of the entries in `<batch>-lane3-plan.json`; a row that does carry
    `batch` counts too. The old `batch`-field-only match reported 0 for every Lane 3 queue
    (found on batch nvidia, 2026-11-24). An entry the repurpose graph held back is not in
    the queue, so it is not counted."""
    sys.path.insert(0, str(REPO_ROOT / "repurpose"))
    from queue_writer import QUEUE_FILES, _entry_key  # noqa: E402
    plan = _read_json(lane3_plan_path(batch), None)
    plan = plan if isinstance(plan, dict) else {}
    out = {}
    for plan_key, (fn, listkey) in QUEUE_FILES.items():
        own = {_entry_key(plan_key, e) for e in plan.get(plan_key) or [] if isinstance(e, dict)}
        own.discard(None)
        d = _read_json(REPO_ROOT / "schedule-tweets" / "data" / fn, None)
        items = (d.get(listkey) if isinstance(d, dict) else d) or []
        out[fn.replace(".json", "")] = sum(
            1 for x in items if isinstance(x, dict)
            and (x.get("batch") == batch or _entry_key(plan_key, x) in own))
    return out


# ── running things ───────────────────────────────────────────────────────────

def _step(state: BatchState, node: str, status: str, detail: str = "") -> dict:
    steps = dict(state.get("steps") or {})
    steps[node] = {"status": status, "detail": detail, "at": _now_iso()}
    print(f"[batch] {node}: {status}{(' — ' + detail) if detail else ''}", flush=True)
    return steps


def _beat(state: BatchState, node: str, event: str):
    if state.get("no_heartbeat"):        # an evals replay (clip_evals.py replay) is not a batch run
        return
    write_progress({
        "lane": LANE_BATCH, "lane_name": "batch", "node": node,
        "batch": state.get("batch"), "status": "running", "stub": bool(state.get("stub")),
        "started_at": _now_iso(), "updated_at": _now_iso(), "pid": os.getpid(),
        "index": None, "total": None, "last_event": event[:200], "ok": 0, "errors": 0,
    })


def run_segment(state: BatchState, node: str, args: List[str]):
    """Run one `run.py <segment> ...` as a subprocess, streamed + heartbeat. Returns
    (rc, output). Stub mode never launches anything."""
    if state.get("stub"):
        return (0 if state["stub"] == "ok" else 1), f"STUB {state['stub']} {' '.join(args)}"
    cmd = [sys.executable, "-u", str(RUN_PY), *args]
    print(f"[batch] {node}: run.py {' '.join(args)}", flush=True)
    return ig._run_streaming(cmd, lane=LANE_BATCH, node=node)


def _claude_exe_fallback() -> Optional[str]:
    """The real claude.exe when `claude` is not on PATH (2026-10-22: an npm self-update with sessions open left its
    launchers as `.claude-XXXX` temp files, so every headless spawner died with FileNotFoundError; a Git Bash alias
    does not reach a Python subprocess). Keep IDENTICAL in common.py, batch_graph.py and find_jobs.py."""
    home = Path(os.environ.get("USERPROFILE") or Path.home())
    for p in (Path(os.environ.get("APPDATA") or home / "AppData" / "Roaming") / "npm" / "node_modules" / "@anthropic-ai" / "claude-code" / "bin" / "claude.exe",
              home / ".local" / "bin" / "claude.exe"):
        if p.is_file():
            return str(p)
    return None


def claude_cmd() -> List[str]:
    exe = shutil.which("claude") or _claude_exe_fallback() or "claude"
    if exe.lower().endswith((".cmd", ".bat")):
        # npm's claude.CMD shim runs under cmd.exe, and cmd.exe CUTS a multi-line argument at its first newline:
        # every headless agent received only LINE ONE of its prompt (found 2026-10-01 on the longform graph, when
        # the desilencer never got its --min-sil). Call the real executable the shim wraps whenever it exists.
        real = Path(exe).parent / "node_modules" / "@anthropic-ai" / "claude-code" / "bin" / "claude.exe"
        if real.is_file():
            return [str(real)]
        return ["cmd.exe", "/c", exe]
    return [exe]


def headless_env() -> dict:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"}
    # A Claude Code session refuses to nest unless these are cleared (verified 2026-09-10).
    for k in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT"):
        env.pop(k, None)
    return env


def spawn_agent(state: BatchState, node: str, agent: str, prompt: str, log_name: str,
                marker: Optional[Path] = None):
    """Spawn a headless Claude agent (`claude -p --agent <name>`) like any other tool,
    tee its output to graph/data/<log_name>, and return (rc, output). The CALLER verifies
    the agent's artifact from disk; nothing here trusts the chat text. `marker` = a file
    that holds the agent's pid while it runs (a resumed supervisor reads it to avoid
    double-spawning the same work); removed on exit."""
    if state.get("stub"):
        return (0 if state["stub"] == "ok" else 1), f"STUB agent {agent}"
    rc, out = _spawn_agent_once(state, node, agent, prompt, log_name, marker, model=None)
    # API OVERLOAD RETRY (Mike, 2026-10-27, after batch `best-time` clip 3's remotion-builder died
    # 3 min in on "API Error: 529 Overloaded" and sat unbuilt for an hour while its sibling built):
    # a 529 is transient server load, so wait a minute and respawn ONCE with the same model.
    if rc != 0 and API_OVERLOAD_RE.search(out or ""):
        print(f"[batch] {node}: API overloaded (529), respawning {agent} once in "
              f"{API_OVERLOAD_WAIT_S}s", flush=True)
        time.sleep(API_OVERLOAD_WAIT_S)
        rc, out = _spawn_agent_once(state, node, agent, prompt, log_name, marker, model=None)
    # FABLE ALLOWANCE FALLBACK (Mike, 2026-08-09; put in code 2026-09-14 after both Lane 2 + 3
    # advisors of batch `perpspad` died in 6s): a `model: fable` agent has no automatic fallback,
    # so when the weekly Fable allowance is out, respawn ONCE with an explicit Opus override
    # (CLI --model beats the agent frontmatter; the definitions are never edited).
    if rc != 0 and FABLE_LIMIT_RE.search(out or ""):
        print(f"[batch] {node}: Fable allowance exhausted — respawning {agent} with "
              f"--model {FABLE_FALLBACK_MODEL}", flush=True)
        rc, out = _spawn_agent_once(state, node, agent, prompt, log_name, marker,
                                    model=FABLE_FALLBACK_MODEL)
    return rc, out


# The CLI's message when the weekly Fable allowance is out (seen live 2026-09-14, batch perpspad):
#   "You've reached your Fable limit. Switch to another model, or manage usage credits at claude.ai/settings/usage..."
# Matched loosely ("Fable" and "limit" on one line, either order) so a CLI rewording ("weekly limit for Fable",
# "Fable usage limit reached") still triggers the ONE Opus respawn; only checked when the agent exited non-zero.
# Keep this pattern IDENTICAL in every headless spawner (longform common.py, batch_graph.py, find_jobs.py).
FABLE_LIMIT_RE = re.compile(r"\bFable\b[^\n]{0,40}\blimit\b|\blimit\b[^\n]{0,40}\bFable\b", re.I)
FABLE_FALLBACK_MODEL = "opus"

# The CLI's message when the API is overloaded (seen live 2026-10-27, batch best-time):
#   "API Error: 529 Overloaded. This is a server-side issue, usually temporary — try again in a moment."
# Keep IDENTICAL in common.py, batch_graph.py and find_jobs.py.
API_OVERLOAD_RE = re.compile(r"API Error:\s*529\b|\b529 Overloaded\b|overloaded_error", re.I)
API_OVERLOAD_WAIT_S = 60


def _spawn_agent_once(state: BatchState, node: str, agent: str, prompt: str, log_name: str,
                      marker: Optional[Path], model: Optional[str]):
    base = claude_cmd()
    if base[0].lower() == "cmd.exe":
        # Only the cmd.exe shim is available: it would cut the prompt at its first newline, so flatten it to one line.
        prompt = " ".join(x.strip() for x in prompt.splitlines() if x.strip())
    cmd = [*base, "-p", "--agent", agent, "--dangerously-skip-permissions",
           "--output-format", "text", *(["--model", model] if model else []), prompt]
    print(f"[batch] {node}: spawning headless agent {agent}"
          f"{f' (--model {model})' if model else ''} (log {log_name})", flush=True)
    started = time.monotonic()
    env = headless_env()
    proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace", env=env,
                            cwd=str(REPO_ROOT))
    if marker is not None:
        try:
            marker.parent.mkdir(parents=True, exist_ok=True)
            marker.write_text(f"{proc.pid} {_now_iso()}", encoding="utf-8")
        except Exception:
            pass
    lines = []
    log = DATA / log_name
    DATA.mkdir(parents=True, exist_ok=True)
    with open(log, "a", encoding="utf-8") as lf:
        lf.write(f"\n===== {agent} @ {_now_iso()} =====\n")
        for line in proc.stdout:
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


def persist_agent_json(out: str, dest: Path, want_key: Optional[str] = None) -> bool:
    """Advisor contract: the agents' own definitions say "return the JSON, the orchestrator
    persists it" (they carry no Write tool). Fable happened to write the file via Bash; Opus
    (the Fable-limit fallback) returned it as chat text and batch `perpspad` failed on
    "clip-plan.json missing" (2026-09-14). So: when the agent did not write `dest`, pull the
    LAST JSON object out of its output (fenced or bare) and write it. Returns True if `dest`
    now holds a JSON object (with `want_key`, when given)."""
    def _ok(d):
        return isinstance(d, (dict, list)) and (not want_key or (isinstance(d, dict) and d.get(want_key)))
    if dest.is_file() and _ok(_read_json(dest, None)):
        return True
    cands = re.findall(r"```(?:json)?\s*([\{\[].*?[\}\]])\s*```", out or "", flags=re.S)
    if not cands:
        m = re.search(r"[\{\[].*[\}\]]", out or "", flags=re.S)   # bare: first bracket to last
        cands = [m.group(0)] if m else []
    for txt in reversed(cands):
        try:
            data = json.loads(txt)
        except Exception:
            continue
        if _ok(data):
            dest.parent.mkdir(parents=True, exist_ok=True)
            _write_json_atomic(dest, data)
            print(f"[batch] persisted agent-returned JSON -> {dest}", flush=True)
            return True
    return False


# ── gates (HITL) ─────────────────────────────────────────────────────────────

def _apply_deletes(batch: str, gate: str, deletes: List[int]) -> List[int]:
    """4b/2nd verdicts: a deleted clip leaves clip-plan.json clips[] (numbers stay frozen;
    the tighten validator refuses a deleted clip in its plan)."""
    applied = []
    if deletes:
        cp_path = clip_plan_path(batch)
        cp = _read_json(cp_path, None) or {}
        keep, gone = [], []
        for c in cp.get("clips", []):
            (gone if int(c.get("clip_id", -1)) in deletes else keep).append(c)
        if gone:
            cp["clips"] = keep
            # "clip" = the strategist's whole proposal: a kill used to keep only its id + slug, so the
            # evals record could not say WHAT was rejected.
            cp.setdefault("deleted_at_gate", []).extend(
                {"gate": gate, "clip_id": c["clip_id"], "slug": c.get("slug"),
                 "at": _now_iso(), "clip": c} for c in gone)
            _write_json_atomic(cp_path, cp)
            applied = [c["clip_id"] for c in gone]
        p = prog(batch)
        for c in p.get("clips", []):
            if int(c.get("n", -1)) in deletes:
                c["gate"] = f"deleted-{gate}"
        if p:
            prog_write(batch, p)
    return applied


def _record_gate(batch: str, gate: str, deletes: List[int], missed: Optional[str] = None) -> str:
    p = prog(batch)
    p.setdefault("gates", {})[gate] = {"approved_at": _now_iso(), "deleted": deletes}
    if p:
        prog_write(batch, p)
    return _evals_gate(batch, gate, missed)


# ── the eval score layer (skills/clip-evals) ─────────────────────────────────
# Every keep / kill at a gate is appended to evals/clip-verdicts.jsonl (committed, never recycled), with the
# prompt version that produced the plan. The record must never break a batch: a failure here is printed loudly
# and shown in the gate's step detail, and `clip_evals.py record --batch <b> --gate <g>` repairs it afterwards.

def _evals():
    d = str(LSR / "skills" / "clip-evals")
    if d not in sys.path:
        sys.path.insert(0, d)
    import clip_evals  # noqa: E402
    return clip_evals


def _evals_selected(state: BatchState, master_len, log: Path, log_offset: int) -> str:
    batch = state["batch"]
    try:
        ce, mp = _evals(), media_paths(state)
        brief = ((reg_entry(batch) or {}).get("briefs") or {}).get("clips")
        fb = FABLE_FALLBACK_MODEL if ce.fell_back(log, log_offset, FABLE_LIMIT_RE) else None
        ver = ce.stamp_selection(batch, clip_plan_path(batch), clip_prompt_template(), brief,
                                 {"chunks": mp["chunks"], "plain": mp["plain"], "words": mp["words"]},
                                 master_seconds=master_len, fallback_model=fb)
        return f"evals: prompt {ver}"
    except Exception as e:  # noqa: BLE001
        print(f"[batch] EVALS WARNING: the prompt version / transcripts were NOT saved for {batch}: {e!r}",
              flush=True)
        return f"evals: NOT STAMPED ({e!r})"


def _evals_gate(batch: str, gate: str, missed: Optional[str]) -> str:
    try:
        c = _evals().record_gate(batch, gate, _read_json(clip_plan_path(batch), {}) or {}, missed=missed)
        return (f"evals: {c['kept']} kept, {c['killed']} killed"
                + (f", {c['missed']} missed" if missed else "")
                + (f" ({c['already']} already on record)" if c["already"] else ""))
    except Exception as e:  # noqa: BLE001
        print(f"[batch] EVALS WARNING: gate {gate} verdicts were NOT recorded for {batch}: {e!r}. Repair: "
              f"python video-creation/livestream-repurpose/skills/clip-evals/clip_evals.py record "
              f"--batch {batch} --gate {gate}", flush=True)
        return f"evals: NOT RECORDED ({e!r})"


def _gate(state: BatchState, gate: str, delete_key: str) -> BatchState:
    node = f"gate_{gate}"
    batch = state["batch"]
    if state.get("stub"):
        return {"steps": _step(state, node, "stub")}
    already = (prog(batch).get("gates") or {}).get(gate)
    if already:
        return {"steps": _step(state, node, "skipped",
                               f"approved {already.get('approved_at')}")}
    if gate in (state.get("approve") or []):
        applied = _apply_deletes(batch, gate, state.get(delete_key) or [])
        missed = state.get("missed") if state.get("missed_gate") == gate else None
        note = _record_gate(batch, gate, applied, missed)
        return {"steps": _step(state, node, "ran", f"approved via flag; deleted {applied}; {note}")}
    _beat(state, node, f"WAITING on Mike's {gate} review")
    # Literal LangGraph HITL: the run stops here (exit 2) and prints the resume command.
    answer = interrupt({
        "gate": gate, "batch": batch,
        "dashboard": str(SHORTS / batch / "dashboard.html"),
        "resume": f"python video-creation/livestream-repurpose/graph/run.py batch "
                  f"--batch {batch} --resume --approve {gate} [--delete N,N] "
                  f'[--missed "MM:SS-MM:SS what it should have found; ..." | --missed none]',
    })
    deletes = [int(x) for x in (answer or {}).get("delete", [])]
    applied = _apply_deletes(batch, gate, deletes)
    note = _record_gate(batch, gate, applied, (answer or {}).get("missed"))
    return {"steps": _step(state, node, "ran", f"approved on resume; deleted {applied}; {note}")}


# ── nodes ────────────────────────────────────────────────────────────────────

def intake(state: BatchState) -> BatchState:
    node = "intake"
    _beat(state, node, "checking intake artifacts")
    if state.get("stub"):
        rc, out = run_segment(state, node, ["--source", "stub.mkv"])
        return ({"steps": _step(state, node, "stub")} if rc == 0 else
                {"status": "failed", "error": out, "steps": _step(state, node, "failed", out)})
    if intake_done(state):
        return {"steps": _step(state, node, "skipped", "artifacts on disk")}
    if not state.get("source"):
        err = ("intake artifacts are missing and no --source was given; pass the recording "
               "path to run the intake graph")
        return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    args = ["--source", state["source"], "--min-sil", str(state.get("min_sil", 0.5))]
    if state.get("skip_longform"):
        args.append("--skip-longform")
    rc, out = run_segment(state, node, args)
    if rc != 0 or not intake_done(state):
        err = f"intake graph exit {rc} or artifacts still missing; tail:\n{out[-1200:]}"
        return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    return {"steps": _step(state, node, "ran")}


def register(state: BatchState) -> BatchState:
    node = "register"
    batch = state["batch"]
    if state.get("stub"):
        return {"steps": _step(state, node, "stub")}
    e = reg_entry(batch)
    mp = media_paths(state)
    rel = lambda p: os.path.relpath(str(p), str(REPO_ROOT)).replace("\\", "/")  # noqa: E731
    if not e:
        meta = _read_json(mp["meta"], {}) or {}
        e = {
            "batch": batch, "track": "livestream-repurpose", "status": "active",
            "date": str(date.today()),
            "livestream_title": f"{mp['name']} LOW BPS VERTICAL",
            "title": meta.get("title"), "shorts_source": None,
            "source_media": rel(mp["vertical"]),
            "transcript_plain": rel(mp["plain"]),
            "transcripts_dir": rel(mp["tdir"]),
            "dashboard": None, "directories": [f"video-creation/shorts/{batch}"],
            "pipelines": {"shorts": "active", "repurpose": "pending",
                          "longform": "skip" if state.get("skip_longform") else "done"},
            "note": f"registered by the batch orchestrator {date.today()}",
        }
        # first-run briefs were silently dropped here (perpspad 2026-09-14: "only do 4 clips"
        # never reached the clip-strategist); persist them on create too.
        briefs = {k: v for k, v in (("lane3", state.get("lane3_brief")),
                                    ("clips", state.get("clip_brief"))) if v}
        if briefs:
            e["briefs"] = briefs
        reg_write(e)
        return {"steps": _step(state, node, "ran",
                               "batches.json entry created" + (" (+briefs)" if briefs else ""))}
    changed = False
    e.setdefault("pipelines", {})
    if "repurpose" not in e["pipelines"]:
        e["pipelines"]["repurpose"] = "pending"
        changed = True
    # Mike's per-run briefs travel IN the invocation and persist on the registry entry so
    # every later resume (and the headless agents) read the same words.
    for key, val in (("lane3", state.get("lane3_brief")), ("clips", state.get("clip_brief"))):
        if val and (e.get("briefs") or {}).get(key) != val:
            e.setdefault("briefs", {})[key] = val
            changed = True
    if changed:
        reg_write(e)
    return {"steps": _step(state, node, "skipped" if not changed else "ran",
                           "already registered" + (" (briefs/pipelines updated)" if changed else ""))}


def _launch_lane3_process(state: BatchState) -> int:
    batch = state["batch"]
    log = lane3_log_path(batch)
    DATA.mkdir(parents=True, exist_ok=True)
    lf = open(log, "a", encoding="utf-8")
    lf.write(f"\n===== lane3 launched by batch orchestrator @ {_now_iso()} =====\n")
    lf.flush()
    proc = subprocess.Popen(
        [sys.executable, "-u", str(RUN_PY), "lane3", "--batch", batch, "--resume"],
        stdout=lf, stderr=subprocess.STDOUT, cwd=str(REPO_ROOT), env=headless_env(),
        creationflags=_DETACHED, close_fds=True)
    lane3_pid_path(batch).write_text(str(proc.pid), encoding="utf-8")
    print(f"[batch] lane3 running concurrently: pid {proc.pid}, log {log}", flush=True)
    return proc.pid


def launch_lane3(state: BatchState) -> BatchState:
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
            return {"lane3_pid": pid,
                    "steps": _step(state, node, "skipped", f"lane 3 already running pid {pid}")}
    pid = _launch_lane3_process(state)
    return {"lane3_pid": pid, "steps": _step(state, node, "ran", f"pid {pid}")}


def clip_prompt_text(batch, chunks, plain, words, vertical, out_path, brief) -> str:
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


def _clip_prompt(state: BatchState) -> str:
    batch = state["batch"]
    mp = media_paths(state)
    e = reg_entry(batch) or {}
    brief = ((e.get("briefs") or {}).get("clips")) or "none"
    return clip_prompt_text(batch, mp["chunks"], mp["plain"], mp["words"], mp["vertical"],
                            clip_plan_path(batch), brief)


def lane2_select(state: BatchState) -> BatchState:
    node = "lane2_select"
    batch = state["batch"]
    cp = clip_plan_path(batch)
    if state.get("stub"):
        return {"steps": _step(state, node, "stub")}
    if cp.is_file() and (_read_json(cp, {}) or {}).get("clips"):
        return {"steps": _step(state, node, "skipped", "clip-plan.json on disk")}
    _beat(state, node, "clip-strategist selecting clips")
    log = DATA / f"agent-clip-strategist-{batch}.log"
    log_offset = log.stat().st_size if log.is_file() else 0
    rc, out = spawn_agent(state, node, "clip-strategist", _clip_prompt(state), log.name)
    if not persist_agent_json(out, cp, want_key="clips"):
        err = f"clip-strategist exit {rc}; clip-plan.json missing/empty. tail:\n{out[-1000:]}"
        return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    # fail fast with the cutter's own validator (one source of truth)
    sys.path.insert(0, str(SCRIPTS))
    from cut_topics import validate_plan as validate_clip_plan  # noqa: E402
    try:
        master_len = validate_clip_plan(_read_json(cp, {}), str(media_paths(state)["vertical"]))
    except SystemExit as e:
        err = f"clip-plan.json INVALID: {e}"
        return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    note = _evals_selected(state, master_len, log, log_offset)
    return {"steps": _step(state, node, "ran",
                           f"{len(_read_json(cp, {})['clips'])} clips planned; {note}")}


def lane2_cut(state: BatchState) -> BatchState:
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


def gate_4b(state: BatchState) -> BatchState:
    return _gate(state, "4b", "delete_4b")


def _tighten_prompt(state: BatchState, group: List[dict], part: Path) -> str:
    batch = state["batch"]
    mp = media_paths(state)
    rows = "\n".join(f"{c['clip_id']}. `{c['slug']}` ({c.get('variant', 'full')})"
                     for c in group)
    return (
        f"Author the Phase 5 tighten removal spans for batch `{batch}`, ONLY these clips:\n{rows}\n\n"
        f"INPUTS: clip plan `{clip_plan_path(batch)}`; word timings `{mp['words']}`; words JSON "
        f"`{mp['words_json']}`; master (all timecodes are MASTER timecodes) `{mp['vertical']}`; "
        f"cut clips in `{SHORTS / batch}`.\n\n"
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


def lane2_tighten_plan(state: BatchState) -> BatchState:
    node = "lane2_tighten_plan"
    batch = state["batch"]
    tp = tighten_plan_path(batch)
    if state.get("stub"):
        return {"steps": _step(state, node, "stub")}
    if tp.is_file():
        return {"steps": _step(state, node, "skipped", "tighten-plan.json on disk")}
    clips = (_read_json(clip_plan_path(batch), {}) or {}).get("clips", [])
    if not clips:
        err = "no surviving clips in clip-plan.json"
        return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    groups = [clips[i:i + 4] for i in range(0, len(clips), 4)]
    parts = []
    for k, group in enumerate(groups, 1):
        part = SHORTS / batch / f"tighten-plan.part{k}.json"
        if not part.is_file():
            _beat(state, node, f"tighten-strategist group {k}/{len(groups)}")
            rc, out = spawn_agent(state, node, "tighten-strategist",
                                  _tighten_prompt(state, group, part),
                                  f"agent-tighten-strategist-{batch}.log")
            if not persist_agent_json(out, part):
                err = f"tighten-strategist group {k} exit {rc}; {part.name} missing. tail:\n{out[-800:]}"
                return {"status": "failed", "error": err,
                        "steps": _step(state, node, "failed", err)}
        parts.append(part)
    merged = []
    for part in parts:
        data = _read_json(part, None)
        if isinstance(data, dict) and "clips" in data:
            data = data["clips"]
        if not isinstance(data, list):
            err = f"{part.name} is not a JSON list"
            return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
        merged.extend(data)
    plan = {"batch": batch, "authored_by": f"tighten-strategist agents via batch orchestrator {date.today()}",
            "clips": merged}
    # fail fast with the tightener's own validator (one source of truth)
    sys.path.insert(0, str(SCRIPTS))
    from tighten_clips import dur as clip_dur, load_words, validate_tighten_plan  # noqa: E402
    mp = media_paths(state)
    try:
        validate_tighten_plan(plan, _read_json(clip_plan_path(batch), {}),
                              clip_dur(str(mp["vertical"])), load_words(str(mp["words_json"])))
    except SystemExit as e:
        err = f"merged tighten plan INVALID: {e}"
        return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    _write_json_atomic(tp, plan)
    return {"steps": _step(state, node, "ran", f"{len(merged)} clips planned from {len(parts)} part(s)")}


def lane2_tighten(state: BatchState) -> BatchState:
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


def gate_2nd(state: BatchState) -> BatchState:
    return _gate(state, "2nd", "delete_2nd")


def lane2_finish(state: BatchState) -> BatchState:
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


def _built(c: dict) -> bool:
    return str(c.get("phase", "")) == "7-built" and "PASS" in str(c.get("gate", ""))


# ── the per-clip build pipeline (Mike, 2026-11-17, built 2026-11-18) ────────────
# One agent per decision, plain code where there is nothing to decide:
#   1 PLAN    remotion-builder writes BROLL-PLAN.md + broll-images.json and stops
#   2 IMAGES  the `chatgpt` stage lock is taken HERE, in code, and gen_batch.py runs HERE, in code
#             (2026-11-23: no agent around the generator; see _run_generator)
#   3 QA      visual-qa opens every image; on a FAIL the failed files are moved aside in code, an
#             image-gen agent rewrites only those prompts, and step 2 runs again (BROLL_QA_ROUNDS)
#   4 BUILD   remotion-builder builds the composition from the images on disk
# Before this the builder did all four itself: a builder once quit while waiting on the lock
# (archie-promo 2026-09-24), nobody but the builder ever looked at a short's images, and the
# image work ran at the builder's Opus/xhigh tier. Every stage is resumable from disk.
# Since 2026-11-27 the 4 stages are the 4 nodes of the `clip_build` subgraph (below).
#
# SCHEDULING (Mike, 2026-11-23, batch evaa-pieverse took ~9 h for five shorts): steps 1-3 ("prep")
# and step 4 ("build") have SEPARATE limits. Up to BATCH_MAX_PREP clips (default 4) prep at once, so
# ChatGPT works through the clips back to back; a clip's build starts the moment its prep ends and
# at most `max_builders` (default 2, the render ceiling) build at a time. Before, ONE pool of 2 ran
# each clip's whole chain, so clip 3 could not even plan until clip 1 or 2 had finished BUILDING, and
# ChatGPT sat idle ~1.5 h waiting on builders' caption checks.
# Inside the batch, ChatGPT turns go to a REMAKE (fix round) before any clip's first round
# (`ChatGPTTurns`): a remake is one or two images and is the only thing holding up that clip's build.
BUILD_SKILL = "video-creation/livestream-repurpose/skills/remotion-shorts-build/SKILL.md"
STAGE_LOCK = SHORTS / "_tooling" / "stage_lock.py"
BROLL_QA_ROUNDS = 2
# 4, not 3 (batch nvidia, 2026-11-24): a prep slot is held through the image check, so with 3 slots
# clip 4 of 4 could not even PLAN until clip 1's images passed, 1 h 50 min into the build step.
# A slot that waits for ChatGPT costs nothing; the image work itself still takes turns on the lock.
PREP_WORKERS_DEFAULT = 4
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


def broll_items(batch: str, slug: str) -> Optional[List[dict]]:
    """The clip's image worklist, or None when it is missing or malformed. An EMPTY list is
    valid: a clip whose scoped directive exempts it from coverage needs no images."""
    d = _read_json(broll_list_path(batch, slug), None)
    if not isinstance(d, list):
        return None
    for it in d:
        if not (isinstance(it, dict) and str(it.get("prompt") or "").strip()
                and Path(str(it.get("file") or "")).is_absolute()
                and str(it["file"]).lower().endswith(".png")):
            return None
    return d


def _broll_missing(items: List[dict]) -> List[str]:
    return [it["file"] for it in items if not Path(it["file"]).is_file()]


def _plan_prompt(state: BatchState, c: dict) -> str:
    batch = state["batch"]
    return (
        f"STAGE 1 of 2 (PLAN ONLY) for vertical short clip {c['n']} `{c['slug']}` of batch `{batch}`. "
        f"Read the FINALIZED-SHORT contract (`{BUILD_SKILL}`) and its canon, read this clip's scoped "
        f"directives (`clip_directives.py --batch {batch} --clip {c['n']}`), then author TWO files and STOP:\n"
        f"1. `{broll_plan_path(batch, c['slug'])}`: the BROLL-PLAN (one row per beat, with the explicit "
        f"BASE-SHOWING beats, to the coverage budget, the reference-image gate run live).\n"
        f"2. `{broll_list_path(batch, c['slug'])}`: the image worklist, a JSON array with one object per "
        f"image to generate: `file` (ABSOLUTE path `{SHORTS / batch / 'render-assets'}\\broll-<batch code><clip n>-<beat>.png`, "
        f"a name no other clip uses), `prompt` (the full house-style prompt, well-known brands named explicitly), "
        f"`beat` (the plan row it serves), and `ref` (absolute path of the reference image) ONLY when the plan's "
        f"reference gate calls for one. Screenshots, code-drawn cards and base-showing beats are NOT in the list. "
        f"An empty array is correct only when a scoped directive exempts this clip from coverage.\n"
        f"Do NOT generate images, do NOT touch the ChatGPT browser or the stage locks, do NOT write the "
        f"composition, do NOT render. A separate image agent generates the list, visual-qa checks it, and you "
        f"are called again to build. Your final message is one JSON object: "
        f'{{"broll_plan": "<path>", "broll_list": "<path>", "images": <count>}}.'
    )


def _fix_prompts_prompt(state: BatchState, c: dict, report: Path, moved: List[str]) -> str:
    """The fix round's ONE judgment step: rewrite the failed items' prompts. The agent never runs
    the generator (the graph does, in code, right after) and never moves files (done in code)."""
    batch = state["batch"]
    lst = broll_list_path(batch, c["slug"])
    names = ", ".join(Path(f).name for f in moved)
    return (
        f"FIX ROUND for the ChatGPT b-roll of vertical SHORT clip {c['n']} `{c['slug']}` of livestream batch "
        f"`{batch}`. visual-qa failed these images: {names}. Its report is `{report}`; the plan is "
        f"`{broll_plan_path(batch, c['slug'])}`. The failed files are ALREADY moved aside into "
        f"`{clip_dir(batch, c['slug']) / '_qa' / 'rejected'}` (open them there to see the defect).\n"
        f"Your ONLY job: in the worklist `{lst}`, rewrite the `prompt` of each of those items so the reported "
        f"defect cannot recur (say plainly what the image must and must not show, keep the house style, keep "
        f"`file`, `beat` and `ref` as they are). Touch no other item, no other field, no other file.\n"
        f"Do NOT run any generator or browser and do NOT touch the ChatGPT profile or any lock: the batch graph "
        f"generates the missing files itself as soon as you finish.\n"
        f"Your final message is one JSON object: per rewritten item its `file` name and a one-line `change`."
    )


def _broll_qa_prompt(state: BatchState, c: dict, items: List[dict]) -> str:
    batch = state["batch"]
    files = "\n".join(it["file"] for it in items if Path(it["file"]).is_file())
    return (
        f"Visual-QA every ChatGPT b-roll image of vertical short clip {c['n']} `{c['slug']}` (batch `{batch}`) "
        f"against ITS prompt in `{broll_list_path(batch, c['slug'])}`, its beat in "
        f"`{broll_plan_path(batch, c['slug'])}`, and the b-roll rules of `{BUILD_SKILL}` (step 2a brand buckets, "
        f"step 5 persona inspection: a real logo or real face the prompt did NOT ask for is a FAIL, a named "
        f"well-known brand the prompt DID ask for is correct; invented numbers or chart figures are a FAIL; "
        f"wrong subject, wrong coin colour, stray text, artifacts, two near-identical images are FAILs). Files:\n"
        f"{files}\n\n"
        f"Report only; change nothing. Give one line per file, exactly `PASS: <file name>` or "
        f"`FAIL: <file name> | <the defect> | <the prompt fix>`, and make the LAST line exactly "
        f"`VERDICT: PASS` (every file passed) or `VERDICT: FAIL`."
    )


def _build_prompt(state: BatchState, c: dict, notes: str = "") -> str:
    batch = state["batch"]
    return (
        f"STAGE 2 of 2 (BUILD) for vertical short clip {c['n']} `{c['slug']}` of batch `{batch}`: build it to "
        f"the FINALIZED-SHORT contract (`{BUILD_SKILL}`). The b-roll is ALREADY DONE: the plan is "
        f"`{broll_plan_path(batch, c['slug'])}`, the generated images are the `file` paths in "
        f"`{broll_list_path(batch, c['slug'])}`, and the independent image check is "
        f"`{broll_qa_path(batch, c['slug'])}`. Do NOT generate or regenerate images and do NOT touch the "
        f"ChatGPT browser or the `chatgpt` lock. Build from what is on disk: the Remotion composition, SFX, "
        f"captions (captions skill), frame-0 thumbnail, ONE full-quality render via `render_short.py full` (NO "
        f"low-bitrate draft; fix any defect with `render_short.py splice` / `audio`, never a second full "
        f"render unless it is clip-wide), then run the mechanical gate "
        f"(`finalized_short_gate.py --clip {c['n']}`) and self-QA. A beat whose image is missing or still "
        f"FAILED in the image check is remapped to another clean image of this clip, a code-drawn card or a "
        f"base-showing beat (update the BROLL-PLAN to match, zero orphans) and named in your report.{notes} "
        f"WHISPER QA BUDGET (Mike, 2026-11-23): about 15 minutes in all, per the skill's \"Whisper QA budget\" "
        f"section: medium.en only (no large-v3 on this machine), every decode batched through `whisper_jobs.py` "
        f"with `--device cpu`, job ids of letters, digits, dot, dash and underscore only. One SFX-masking batch "
        f"and one caption verify on the final render; a word still in doubt after that goes into `needs_review` "
        f"for Mike instead of another sweep. "
        f"Project folder: `{SHORTS / batch}`; progress: `{prog_path(batch)}`. Respect the `render` stage lock "
        f"(render_short.py takes it itself). Done means progress.json shows this clip phase 7-built with a PASS gate."
    )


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


class ChatGPTTurns:
    """In-process turn order for the ChatGPT browser among this batch's clips: a remake (fix
    round) goes before any clip's first round, then first come, first served. The cross-process
    `chatgpt` stage lock is still taken INSIDE the turn, so another process (Lane 3, a longform
    image job) is still waited for. Batch nvidia, 2026-11-24: the stage lock alone is a polling
    mutex, so clip 1's one-image remake (ready 10:25) was passed over at 11:02 for clip 3's whole
    first round (7 images, 29 min), and clip 1's build started that much later."""

    def __init__(self):
        self._cv = threading.Condition()
        self._waiting: List[tuple] = []          # heap of (priority, seq)
        self._seq = itertools.count()
        self._busy = False

    @contextmanager
    def turn(self, remake: bool):
        with self._cv:
            ticket = (0 if remake else 1, next(self._seq))
            heapq.heappush(self._waiting, ticket)
            while self._busy or self._waiting[0] != ticket:
                self._cv.wait()
            heapq.heappop(self._waiting)
            self._busy = True
        try:
            yield
        finally:
            with self._cv:
                self._busy = False
                self._cv.notify_all()


CHATGPT_TURNS = ChatGPTTurns()


def _qa_verdict(out: str) -> Optional[str]:
    m = re.findall(r"^\W*VERDICT:\s*(PASS|FAIL)\b", out or "", flags=re.M | re.I)
    return m[-1].upper() if m else None


def _failed_files(report_text: str, items: List[dict]) -> List[str]:
    """The worklist `file` paths visual-qa FAILED (`FAIL: <file name> | <defect> | <fix>`)."""
    names = {m.strip() for m in re.findall(r"^\W*FAIL:\s*([^|\n]+?)\s*\|", report_text or "", flags=re.M)}
    return [it["file"] for it in items if Path(it["file"]).name in names]


def _move_aside(batch: str, slug: str, files: List[str], rnd: int) -> None:
    """Move failed images into <clip>/_qa/rejected/ (never deleted, never overwritten) so the
    generator, which only makes MISSING files, regenerates exactly these."""
    rej = clip_dir(batch, slug) / "_qa" / "rejected"
    rej.mkdir(parents=True, exist_ok=True)
    for f in files:
        src = Path(f)
        if not src.is_file():
            continue                                        # already aside (a resumed fix round)
        k, dst = rnd, rej / f"{src.stem}.rejected-{rnd}{src.suffix}"
        while dst.exists():
            k += 1
            dst = rej / f"{src.stem}.rejected-{k}{src.suffix}"
        shutil.move(str(src), str(dst))


def _kill_tree(pid: int) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
    else:
        try:
            os.kill(pid, 9)
        except OSError:
            pass


def _run_generator(state: BatchState, node: str, c: dict, n_missing: int,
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
        fh.write(f"\n===== gen_batch @ {_now_iso()} =====\n")
        fh.flush()
        proc = subprocess.Popen(cmd, cwd=str(REPO_ROOT), stdin=subprocess.DEVNULL, stdout=fh,
                                stderr=subprocess.STDOUT, env=env)
        if marker is not None:
            try:
                marker.parent.mkdir(parents=True, exist_ok=True)
                marker.write_text(f"{proc.pid} {_now_iso()}", encoding="utf-8")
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
    print(f"[batch] {node}: clip {n} generator exit {rc} after {(time.monotonic() - t0) / 60:.1f} min",
          flush=True)
    return rc


def _images_note(verdict: Optional[str], missing: List[str], rounds: int) -> str:
    return (f" NOTE FROM THE GRAPH: after {rounds} image round(s) the image check ended "
            f"{verdict or 'with no verdict'}" + (f" and these images are missing: {missing}" if missing else "")
            + ". Read the image check first and remap those beats.")


def build_marker(batch: str, slug: str) -> Path:
    return SHORTS / batch / slug / ".building.pid"


def _marker_pid(marker: Path) -> Optional[int]:
    try:
        return int(marker.read_text(encoding="utf-8").split()[0])
    except Exception:
        return None


# ── the per-short build SUBGRAPH (Mike, 2026-11-22; built 2026-11-27) ─────────────────────────────
# The 4 steps above are the 4 nodes of ONE small graph per short, and `lane2_build` fans the shorts
# out to it with Send (map-reduce):
#
#   lane2_build ==Send(short)==> clip_build:  START -> plan -> images -> image_check --pass--> build -> END
#        |                                                    ^              |
#        |                                                    +----fail------+  (at most BROLL_QA_ROUNDS)
#        +-- nothing to send --> lane2_build_join <== every clip_build run ==+
#
# A SUBGRAPH, not 4 nodes in the batch graph: LangGraph runs in supersteps, so 4 fanned-out nodes
# would move in lockstep (every short's plan done before any short's images start). One subgraph
# run per short lets each short move on its own, as the old thread pools did. It is compiled
# without a checkpointer, so it uses the batch graph's: a checkpoint after every node, under that
# short's own namespace.
#
# Kept in plain code, because a graph has no knob for them:
#   * the TWO limits. A short holds one of `max_prep` slots from its plan until its images are
#     settled (the old prep pool: a slot waiting on ChatGPT costs nothing), and at most
#     `max_builders` builders run at once (the render ceiling). LangGraph's `max_concurrency` is
#     one number for a whole superstep and cannot say both, so each is a semaphore (`_slots`).
#   * the ChatGPT turn order (`ChatGPTTurns`: a remake first) and the cross-process `chatgpt`
#     stage lock, taken in code with its `finally`.
#   * resume FROM DISK: each node reads what its files already say (the plan files, the image
#     check's report and its round number), so a batch re-driven on a fresh run skips what is done.
# A node never raises: a short's failure becomes its row in `clip_results` and the other shorts
# go on. lane2_build_join verifies every short from progress.json, never from an agent's text.

CLIP_NODE = "lane2_build"   # the label in the batch log and on the dashboard heartbeat, as before


class ClipBuildState(TypedDict, total=False):
    # sent in by lane2_build (the Send payload)
    batch: str
    stub: str
    clip: dict                   # the short's progress.json row (n, slug, ...)
    max_prep: int
    max_builders: int
    # the short's own working state
    round: int                   # the image round last started (0 = none yet in this run)
    remake: bool                 # the next images visit is a fix round
    verdict: Optional[str]       # the last image check's verdict in this run
    items: List[dict]            # the last valid image worklist (if a fix agent breaks the file)
    images_done: bool            # the images are settled: go build
    notes: str                   # what the builder is told about the images
    error: Optional[str]
    # handed back to the batch graph: the ONLY key that leaves the subgraph
    clip_results: Annotated[List[dict], _add_clip_results]


class ClipBuildOutput(TypedDict, total=False):
    clip_results: Annotated[List[dict], _add_clip_results]


_SLOTS: dict = {}                # batch -> {"prep": semaphore, "build": semaphore, "held": {clip n}}
_SLOTS_GUARD = threading.Lock()


def _new_slots(max_prep: int, max_builders: int) -> dict:
    return {"prep": threading.BoundedSemaphore(max(1, int(max_prep))),
            "build": threading.BoundedSemaphore(max(1, int(max_builders))), "held": set()}


def _slots(state: ClipBuildState) -> dict:
    """This batch's two limits. lane2_build makes them fresh before every fan-out (a re-driven batch
    with a new --max-prep / --max-builders gets the new numbers); a run resumed from a checkpoint
    straight into clip_build makes them from the numbers its Send carried."""
    with _SLOTS_GUARD:
        s = _SLOTS.get(state["batch"])
        if s is None:
            s = _SLOTS[state["batch"]] = _new_slots(state.get("max_prep") or PREP_WORKERS_DEFAULT,
                                                    state.get("max_builders") or 2)
        return s


def _hold_prep(state: ClipBuildState) -> None:
    """Take this short's steps 1-3 slot, unless it holds one already (each of plan, images and
    image_check calls this, so a run resumed into any of them still takes its slot)."""
    s, n = _slots(state), state["clip"]["n"]
    with _SLOTS_GUARD:
        if n in s["held"]:
            return
    s["prep"].acquire()
    with _SLOTS_GUARD:
        s["held"].add(n)


def _free_prep(state: ClipBuildState) -> None:
    s, n = _slots(state), state["clip"]["n"]
    with _SLOTS_GUARD:
        if n not in s["held"]:
            return
        s["held"].discard(n)
    s["prep"].release()


def _clip_failed(state: ClipBuildState, error: str) -> dict:
    """End this short's run with an error row; the other shorts go on."""
    _free_prep(state)
    c = state["clip"]
    return {"error": error, "clip_results": [{"n": c["n"], "slug": c["slug"], "error": error}]}


def _enter(state: ClipBuildState, step: str, detail: str = "") -> None:
    print(f"[batch] {CLIP_NODE}: clip {state['clip']['n']} -> {step}" + (f" ({detail})" if detail else ""),
          flush=True)


def clip_plan(state: ClipBuildState) -> dict:
    """Node `plan` (step 1): the builder writes BROLL-PLAN.md + broll-images.json and stops. Skipped
    when both are on disk."""
    c = state["clip"]
    batch, slug, n = state["batch"], c["slug"], c["n"]
    _hold_prep(state)
    try:
        if broll_plan_path(batch, slug).is_file() and broll_items(batch, slug) is not None:
            _enter(state, "plan", "on disk, skipped")
            return {}
        _enter(state, "plan")
        log = f"agent-remotion-builder-{batch}-{n}.log"
        spawn_agent(state, CLIP_NODE, "remotion-builder", _plan_prompt(state, c), log,
                    marker=build_marker(batch, slug))
        if not broll_plan_path(batch, slug).is_file() or broll_items(batch, slug) is None:
            return _clip_failed(state, f"clip {n}: the builder's plan stage left no valid BROLL-PLAN.md + "
                                       f"broll-images.json in {clip_dir(batch, slug)} (log {log})")
        return {}
    except Exception as e:
        return _clip_failed(state, f"clip {n}: {type(e).__name__}: {e}")


def clip_images(state: ClipBuildState) -> dict:
    """Node `images` (step 2, one round): on a fix round, move the failed images aside and have
    image-gen rewrite ONLY their prompts; then make every missing image with gen_batch.py, in code,
    in this short's ChatGPT turn and under the cross-process `chatgpt` lock. Its first visit resumes
    where the files on disk say the last run stopped, and may find nothing left to do."""
    c = state["clip"]
    batch, slug, n = state["batch"], c["slug"], c["n"]
    _hold_prep(state)
    try:
        items = broll_items(batch, slug)
        report = broll_qa_path(batch, slug)
        rnd, remake, verdict = int(state.get("round") or 0), bool(state.get("remake")), state.get("verdict")
        if rnd == 0:
            if not items:
                _enter(state, "images", "no images to make")
                return {"images_done": True, "notes": ""}
            done_rounds, remake = 0, False
            if report.is_file():
                old = report.read_text(encoding="utf-8")
                on_disk = _qa_verdict(old)
                m = re.search(r"visual QA, round (\d+)", old.splitlines()[0] if old else "")
                done_rounds = int(m.group(1)) if m else 0
                if not _broll_missing(items):
                    if on_disk == "PASS":
                        _enter(state, "images", "passed on disk, skipped")
                        return {"images_done": True, "notes": ""}
                    if done_rounds >= BROLL_QA_ROUNDS:
                        # A re-driven batch: this clip already used its image rounds (batch `ripping`, 2026-11-19:
                        # clips 1, 6 and 7 ended FAIL after two rounds and their builders remapped). Do not
                        # regenerate again; the builder gets the same note. Delete the report to force new rounds.
                        _enter(state, "images", f"{done_rounds} rounds on disk, none left")
                        return {"images_done": True, "notes": _images_note(on_disk, [], done_rounds)}
                    remake = on_disk == "FAIL" and done_rounds > 0   # resume AT the fix round, no second look first
            rnd, verdict = (done_rounds + 1 if remake else 1), None
        else:
            rnd += 1
        _enter(state, "images", f"round {rnd}" + (", remake" if remake else ""))
        marker = build_marker(batch, slug)
        if remake:
            # FIX ROUND: the failed files go aside in code; an agent rewrites ONLY their prompts.
            failed = _failed_files(report.read_text(encoding="utf-8"), items)
            if not failed:
                print(f"[batch] {CLIP_NODE}: clip {n} image check FAILED but names no worklist file; "
                      f"not regenerating blind", flush=True)
                return {"round": rnd, "images_done": True,
                        "notes": _images_note(verdict, [Path(f).name for f in _broll_missing(items)],
                                              BROLL_QA_ROUNDS)}
            _move_aside(batch, slug, failed, rnd)
            spawn_agent(state, CLIP_NODE, "image-gen", _fix_prompts_prompt(state, c, report, failed),
                        f"agent-image-gen-{batch}-{n}.log", marker=marker)
            items = broll_items(batch, slug) or items       # the corrected prompts
        missing = _broll_missing(items)
        if missing:
            owner = f"{batch}-{slug}-images"
            _beat(state, CLIP_NODE, f"clip {n}: waiting for the ChatGPT browser"
                                    + (" (remake, goes first)" if remake else ""))
            with CHATGPT_TURNS.turn(remake=remake):
                if _stage_lock("acquire", "chatgpt", owner) != 0:
                    raise RuntimeError("could not take the chatgpt stage lock")
                try:
                    _run_generator(state, CLIP_NODE, c, len(missing), marker)
                finally:
                    _stage_lock("release", "chatgpt", owner)
            items = broll_items(batch, slug) or items
        return {"round": rnd, "remake": remake, "verdict": verdict, "items": items, "images_done": False}
    except Exception as e:
        return _clip_failed(state, f"clip {n}: {type(e).__name__}: {e}")


def clip_image_check(state: ClipBuildState) -> dict:
    """Node `image_check` (step 3, one round): visual-qa opens every image against its prompt. PASS
    -> build. FAIL with rounds left -> back to images for a fix round (the conditional edge after
    this node is the evaluator-optimizer loop). No verdict to act on, or no rounds left -> build,
    and the builder is told to remap."""
    c = state["clip"]
    batch, slug, n = state["batch"], c["slug"], c["n"]
    rnd = int(state.get("round") or 1)
    _hold_prep(state)
    _enter(state, "image_check", f"round {rnd}")
    try:
        items = broll_items(batch, slug) or state.get("items") or []
        if not any(Path(it["file"]).is_file() for it in items):
            raise RuntimeError(f"the generator produced none of the {len(items)} images "
                               f"(log gen-{batch}-{n}.log)")
        report = broll_qa_path(batch, slug)
        rc, out = spawn_agent(state, CLIP_NODE, "visual-qa", _broll_qa_prompt(state, c, items),
                              f"agent-visual-qa-{batch}-clip{n}.log", marker=build_marker(batch, slug))
        verdict = _qa_verdict(out)
        if rc == 0 and (out or "").strip():
            # visual-qa carries no Write tool: its report comes back as text and is persisted here.
            report.write_text(f"# {batch} clip {n} `{slug}`: b-roll visual QA, round {rnd} "
                              f"({_now_iso()})\n\n{out}", encoding="utf-8")
        print(f"[batch] {CLIP_NODE}: clip {n} image check round {rnd}: {verdict or 'no verdict'}", flush=True)
        missing = _broll_missing(items)
        if verdict == "PASS" and not missing:
            return {"verdict": verdict, "images_done": True, "notes": ""}
        remake = verdict == "FAIL" and report.is_file()
        if (not remake and not missing) or rnd >= BROLL_QA_ROUNDS:
            # nothing to act on (never regenerate blind), or no rounds left: build, and the builder remaps
            return {"verdict": verdict, "images_done": True,
                    "notes": _images_note(verdict, [Path(f).name for f in missing], BROLL_QA_ROUNDS)}
        return {"verdict": verdict, "remake": remake, "items": items, "images_done": False}
    except Exception as e:
        return _clip_failed(state, f"clip {n}: {type(e).__name__}: {e}")


def clip_build_short(state: ClipBuildState) -> dict:
    """Node `build` (step 4): the builder builds and renders the short from what is on disk, at most
    `max_builders` at once. Success is verified later from progress.json (lane2_build_join)."""
    c = state["clip"]
    batch, slug, n = state["batch"], c["slug"], c["n"]
    _free_prep(state)                # the images are settled: the next short may start its plan
    print(f"[batch] {CLIP_NODE}: clip {n} images done; queued for build", flush=True)
    try:
        with _slots(state)["build"]:
            _enter(state, "build")
            spawn_agent(state, CLIP_NODE, "remotion-builder", _build_prompt(state, c, state.get("notes") or ""),
                        f"agent-remotion-builder-{batch}-{n}.log", marker=build_marker(batch, slug))
    except Exception as e:
        return _clip_failed(state, f"clip {n}: {type(e).__name__}: {e}")
    return {"clip_results": [{"n": n, "slug": slug, "error": None}]}


def _after_plan(state: ClipBuildState) -> str:
    return END if state.get("error") else "images"


def _after_images(state: ClipBuildState) -> str:
    if state.get("error"):
        return END
    return "build" if state.get("images_done") else "image_check"


def _after_image_check(state: ClipBuildState) -> str:
    """The fix-round loop: back to images while the check failed and rounds are left."""
    if state.get("error"):
        return END
    return "build" if state.get("images_done") else "images"


def build_clip_graph():
    """ONE short: plan -> images -> image_check -> build, image_check -> images being the fix round."""
    g = StateGraph(ClipBuildState, output_schema=ClipBuildOutput)
    g.add_node("plan", clip_plan)
    g.add_node("images", clip_images)
    g.add_node("image_check", clip_image_check)
    g.add_node("build", clip_build_short)
    g.add_edge(START, "plan")
    g.add_conditional_edges("plan", _after_plan, ["images", END])
    g.add_conditional_edges("images", _after_images, ["image_check", "build", END])
    g.add_conditional_edges("image_check", _after_image_check, ["images", "build", END])
    g.add_edge("build", END)
    return g.compile()


def lane2_build(state: BatchState) -> BatchState:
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
    prep_workers = max(1, int(os.environ.get("BATCH_MAX_PREP") or state.get("max_prep")
                              or PREP_WORKERS_DEFAULT))
    surviving = [c for c in prog(batch).get("clips", [])
                 if not str(c.get("gate", "")).startswith("deleted")]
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
    with _SLOTS_GUARD:
        _SLOTS[batch] = _new_slots(prep_workers, workers)
    return {"build_plan": plan, "clip_results": Overwrite([])}


def _send_clips(state: BatchState):
    """The conditional edge after lane2_build: one Send per short to build, else straight to the join."""
    plan = state.get("build_plan") or {}
    if not plan.get("todo"):
        return "lane2_build_join"
    return [Send("clip_build", {"batch": state["batch"], "stub": state.get("stub") or "", "clip": c,
                                "max_prep": plan["max_prep"], "max_builders": plan["max_builders"]})
            for c in plan["todo"]]


def lane2_build_join(state: BatchState) -> BatchState:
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
        err = f"clips not 7-built PASS after the builders: {still}" + \
              ("; " + "; ".join(errors) if errors else "")
        return {"status": "failed", "error": err, "steps": _step(state, node, "failed", err)}
    return {"steps": _step(state, node, "ran",
                           f"{len(plan.get('todo') or [])} built here, {len(plan.get('external') or [])} awaited; "
                           f"all {len(surviving)} 7-built PASS")}


def _queued_slugs(batch: str) -> set:
    d = _read_json(SHORTS_QUEUE, None)
    items = d.get("shorts", d) if isinstance(d, dict) else d
    out = set()
    for x in items or []:
        if isinstance(x, dict) and x.get("batch") == batch:
            out.add(x.get("source_clip") or x.get("slug")
                    or Path(str(x.get("video_path", ""))).stem)
    return out


def _queued_date(batch: str) -> Optional[str]:
    """The --date the batch was first staged under. publish refuses a second date for a
    staged batch, so every incremental run must reuse it."""
    d = _read_json(SHORTS_QUEUE, None)
    items = d.get("shorts", d) if isinstance(d, dict) else d
    for x in items or []:
        if isinstance(x, dict) and x.get("batch") == batch:
            m = re.search(r"(\d{4})(\d{2})(\d{2})", str(x.get("id", "")))
            if m:
                return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
            m = re.search(r"(\d{4}-\d{2}-\d{2})", str(x.get("id", "")))
            if m:
                return m.group(1)
    return None


def lane2_publish(state: BatchState) -> BatchState:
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
        return {"steps": _step(state, node, "skipped",
                               f"{len(queued)} queued, nothing new to stage")}
    meta = SHORTS / batch / "publish-meta.json"
    covered = set()
    if meta.is_file():
        m = _read_json(meta, {}) or {}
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
        m = _read_json(meta, {}) if meta.is_file() else {}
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


def join_lane3(state: BatchState) -> BatchState:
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


def verify_batch(state: BatchState) -> BatchState:
    node = "verify_batch"
    batch = state["batch"]
    if state.get("stub"):
        return {"status": "done", "summary": {"stub": True},
                "steps": _step(state, node, "stub")}
    p = prog(batch)
    clips = [c for c in p.get("clips", []) if not str(c.get("gate", "")).startswith("deleted")]
    queued = _queued_slugs(batch)
    lane2_stage = (
        "published" if clips and all(c["slug"] in queued for c in clips) else
        f"partially published ({sum(1 for c in clips if c['slug'] in queued)}/{len(clips)} staged)"
        if queued else
        "built" if clips and all(_built(c) for c in clips) else
        str(p.get("phase") or ("cut" if clips else "not started")))
    summary = {
        "batch": batch,
        "lane1_longform": "queued" if longs_has(batch) else
                          ("skipped" if state.get("skip_longform") else "MISSING"),
        "lane2_shorts": lane2_stage, "lane2_clips": len(clips),
        "lane3_repurpose": pipelines(batch).get("repurpose", "MISSING"),
        "lane3_queued": queue_counts(batch),
        "until": state.get("until") or "",
    }
    lane3_ok = summary["lane3_repurpose"] == "done"
    lane1_ok = summary["lane1_longform"] in ("queued", "skipped")
    lane2_ok = (summary["lane2_shorts"] == "published") or bool(state.get("until"))
    if lane3_ok and lane1_ok and lane2_ok:
        return {"status": "done", "summary": summary, "steps": _step(state, node, "ran")}
    err = f"batch NOT complete: {json.dumps(summary)}"
    return {"status": "failed", "error": err, "summary": summary,
            "steps": _step(state, node, "failed", err)}


# ── routing ──────────────────────────────────────────────────────────────────

def _after(node: str, next_node: str, until_key: Optional[str] = None):
    def route(state: BatchState) -> str:
        if state.get("status") == "failed":
            return END
        if until_key and state.get("until") == until_key:
            return "join_lane3"
        return next_node
    return route


def build_batch_graph(checkpointer=None):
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
    g.add_conditional_edges("launch_lane3", _after("launch_lane3", "lane2_select"))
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

class Lane3State(TypedDict, total=False):
    batch: str
    stub: str
    steps: dict
    status: str
    error: str


def _lane3_prompt(batch: str) -> str:
    return (f"Draft Lane 3 for livestream batch `{batch}`. Load its entry in batches.json and honor "
            f"briefs.lane3 in full if present. Write and validate "
            f"`repurpose/output/{batch}-lane3-plan.json` per your instructions, then report.")


def _plan_valid(batch: str) -> Optional[str]:
    p = lane3_plan_path(batch)
    if not p.is_file():
        return "plan file missing"
    sys.path.insert(0, str(REPO_ROOT / "repurpose"))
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


def l3_draft(state: Lane3State) -> Lane3State:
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


def l3_repurpose(state: Lane3State) -> Lane3State:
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


def l3_visual_qa(state: Lane3State) -> Lane3State:
    """Report-only gate: opens every generated image and writes a PASS/FAIL report for
    Mike. A FAIL never fails the lane (the copy is queued; a bad image is a regen call)."""
    node = "visual_qa"
    batch = state["batch"]
    if state.get("stub"):
        return {"steps": _step(state, node, "stub")}
    report = LANE3_OUT / f"{batch}-lane3-visual-qa.md"
    if report.is_file():
        return {"steps": _step(state, node, "skipped", f"report exists {report.name}")}
    plan = _read_json(lane3_plan_path(batch), {}) or {}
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
                          f"{_now_iso()})\n\n{out}", encoding="utf-8")
    detail = "report written" if report.is_file() else f"agent exit {rc}, no report (non-fatal)"
    return {"steps": _step(state, node, "ran", detail)}


def build_lane3_graph(checkpointer=None):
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

def lanes_status(batch: str) -> dict:
    e = reg_entry(batch) or {}
    p = prog(batch)
    clips = [c for c in p.get("clips", []) if not str(c.get("gate", "")).startswith("deleted")]
    gates = p.get("gates") or {}
    queued = _queued_slugs(batch)
    n_q = sum(1 for c in clips if c["slug"] in queued)
    n_b = sum(1 for c in clips if _built(c))
    if clips and n_q == len(clips):
        l2 = "published (queue staged)"
    elif n_q:
        l2 = f"{n_q}/{len(clips)} staged, {n_b - n_q} built awaiting publish, {len(clips) - n_b} building; PENDING"
    elif clips and all(_built(c) for c in clips):
        l2 = "built, publish PENDING"
    elif p.get("phase") == "6-transcribed":
        l2 = "finished, builds PENDING"
    elif p.get("phase") == "5B-desilenced":
        l2 = "tightened, 2nd review " + ("approved" if "2nd" in gates else "PENDING (HITL)")
    elif clips:
        l2 = "cut, 4b review " + ("approved" if "4b" in gates else "PENDING (HITL)")
    elif clip_plan_path(batch).is_file():
        l2 = "clip-plan on disk, cut PENDING"
    elif e:
        l2 = "PENDING (no clip-plan)"
    else:
        l2 = "PENDING (batch not registered)"
    rp = (e.get("pipelines") or {}).get("repurpose", "PENDING")
    l3 = "done" if rp == "done" else "PARTIAL: queued, some entries held back (re-run lane3) PENDING" if rp == "partial" else (
        "plan on disk, repurpose graph PENDING" if lane3_plan_path(batch).is_file()
        else "PENDING (no plan)")
    l1 = "queued" if longs_has(batch) else (
        "skipped" if (e.get("pipelines") or {}).get("longform") == "skip" else "PENDING")
    return {"lane1_longform": l1, "lane2_shorts": l2, "lane3_repurpose": l3,
            "pending": [k for k, v in (("lane1", l1), ("lane2", l2), ("lane3", l3))
                        if "PENDING" in v]}


def print_lanes_footer(batch: str):
    try:
        s = lanes_status(batch)
    except Exception as e:  # a footer must never fail a run
        print(f"  (lanes footer unavailable: {e})")
        return
    print("  --------------------------------------------------------------------")
    print(f"  BATCH LANES · {batch}")
    print(f"    lane 1 longform : {s['lane1_longform']}")
    print(f"    lane 2 shorts   : {s['lane2_shorts']}")
    print(f"    lane 3 repurpose: {s['lane3_repurpose']}")
    if s["pending"]:
        print(f"  ** STILL PENDING: {', '.join(s['pending'])} — the batch is NOT done. "
              f"`run.py batch --batch {batch} --resume` drives every lane to the end.")
    else:
        print("  all three lanes complete.")
    print("  --------------------------------------------------------------------")
