"""clip_build.py: builds one short of a livestream batch (cut from batch_graph.py, order D3-1).

The four nodes of the per-short subgraph, plan, images, image_check and build, with its wiring. Each node carries out
one step; what it asks and decides is beside it: short_build_prompts.py (what the agents are told), broll_worklist.py
(the images to make), image_rounds.py (whether another round follows), build_slots.py (the two limits on shorts at
once), chatgpt_turns.py (who gets the ChatGPT browser next).

Everything a node starts or waits for outside this process comes in as `tools`. batch_graph.py makes it new for each
call of a node, from the names on that module at that moment: the checks set fakes there, and a copy in here would go
past them (test_batch_graph_faked_names.py).
"""
from __future__ import annotations

from collections.abc import Callable, Generator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from langgraph.graph import END, START, StateGraph

import build_slots
import short_build_prompts as prompts
from batch_state import ClipBuildOutput, ClipBuildState
from broll_worklist import (
    Item, broll_items, broll_made, broll_missing, failed_files, move_aside, restore_worklist, usable_items)
from chatgpt_turns import ChatGPTTurns
from image_rounds import Round, Settled, first_round, last_note, note_after_check, qa_verdict
from intake_graph import now_iso
from livestream_types import ClipFiles, ClipSlots, ClipUpdate

# ── the per-clip build pipeline (Mike, 2026-11-17, built 2026-11-18) ────────────
# One agent per decision, plain code where there is nothing to decide:
#   1 PLAN    remotion-builder writes BROLL-PLAN.md + broll-images.json and stops
#   2 IMAGES  the `chatgpt` stage lock is taken HERE, in code, and gen_batch.py runs HERE, in code
#             (2026-11-23: no agent around the generator; see image_generator.py)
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


# ── what a node is given ────────────────────────────────────────────────────────────────────────────────────────────
class SpawnAgent(Protocol):
    """batch_graph.spawn_agent: runs a headless agent to its end, gives back its exit code and its text."""
    def __call__(self, state: Mapping[str, object], node: str, agent: str, prompt: str, log_name: str,
                 marker: Path | None = None) -> tuple[int, str]: ...


# batch_graph._run_generator: (state, node, the short's row, how many images are missing, marker) -> its exit code
RunGenerator = Callable[[ClipBuildState, str, dict[str, Any], int, Path | None], int]
StageLock = Callable[[str, str, str], int]                      # batch_graph._stage_lock: (action, stage, owner)
Beat = Callable[[Mapping[str, object], str, str], None]         # batch_graph._beat: (state, node, event)


@dataclass(frozen=True)
class ClipTools:
    """What the nodes use from outside, for one call of a node."""
    clip_files: Callable[[str, str], ClipFiles]     # (batch, slug) -> where the short's files are
    spawn_agent: SpawnAgent
    run_generator: RunGenerator
    stage_lock: StageLock
    beat: Beat
    turns: ChatGPTTurns


# ── the four nodes ──────────────────────────────────────────────────────────────────────────────────────────────────
def _clip_failed(slots: ClipSlots, n: int, slug: str, error: str) -> ClipUpdate:
    """End this short's run with an error row; the other shorts go on."""
    build_slots.free_prep(slots, n)
    return {"error": error, "clip_results": [{"n": n, "slug": slug, "error": error}]}


def _enter(n: int, step: str, detail: str = "") -> None:
    print(f"[batch] {CLIP_NODE}: clip {n} -> {step}" + (f" ({detail})" if detail else ""), flush=True)


def plan_short(state: ClipBuildState, tools: ClipTools) -> ClipUpdate:
    """Node `plan` (step 1): the builder writes BROLL-PLAN.md + broll-images.json and stops. Skipped
    when both are on disk."""
    c = state["clip"]
    batch, slug, n = state["batch"], c["slug"], c["n"]
    slots = build_slots.slots_of(batch, state.get("max_prep"), state.get("max_builders"))
    build_slots.hold_prep(slots, n)
    try:
        files = tools.clip_files(batch, slug)
        if files.plan.is_file() and broll_items(files.worklist) is not None:
            _enter(n, "plan", "on disk, skipped")
            return {}
        _enter(n, "plan")
        log = f"agent-remotion-builder-{batch}-{n}.log"
        prompt = prompts.plan_prompt(batch, n, slug, plan=files.plan, worklist=files.worklist, assets=files.assets)
        tools.spawn_agent(state, CLIP_NODE, "remotion-builder", prompt, log, marker=files.marker)
        if not files.plan.is_file() or broll_items(files.worklist) is None:
            return _clip_failed(slots, n, slug, f"clip {n}: the builder's plan stage left no valid BROLL-PLAN.md + "
                                                f"broll-images.json in {files.folder} (log {log})")
        return {}
    except Exception as e:
        return _clip_failed(slots, n, slug, f"clip {n}: {type(e).__name__}: {e}")


def make_images(state: ClipBuildState, tools: ClipTools) -> ClipUpdate:
    """Node `images` (step 2, one round): on a fix round, move the failed images aside and have
    image-gen rewrite ONLY their prompts; then make every missing image with gen_batch.py, in code,
    in this short's ChatGPT turn and under the cross-process `chatgpt` lock. Its first visit resumes
    where the files on disk say the last run stopped, and may find nothing left to do."""
    c = state["clip"]
    batch, slug, n = state["batch"], c["slug"], c["n"]
    slots = build_slots.slots_of(batch, state.get("max_prep"), state.get("max_builders"))
    build_slots.hold_prep(slots, n)
    try:
        files = tools.clip_files(batch, slug)
        items = usable_items(files.worklist, state.get("items"))
        now = _this_round(int(state.get("round") or 0), bool(state.get("remake")), state.get("verdict"), items,
                          files.report)
        if isinstance(now, Settled):
            _enter(n, "images", now.why)
            return {"images_done": True, "notes": now.notes}
        rnd, remake, verdict = now
        _enter(n, "images", f"round {rnd}" + (", remake" if remake else ""))
        if remake:
            # FIX ROUND: the failed files go aside in code; an agent rewrites ONLY their prompts.
            failed = failed_files(files.report.read_text(encoding="utf-8"), items)
            if not failed:
                print(f"[batch] {CLIP_NODE}: clip {n} image check FAILED but names no worklist file; "
                      f"not regenerating blind", flush=True)
                return {"round": rnd, "images_done": True, "notes": last_note(verdict, broll_missing(items))}
            move_aside(failed, files.rejected, rnd)
            prompt = prompts.fix_prompts_prompt(batch, n, slug, failed, plan=files.plan, worklist=files.worklist,
                                                report=files.report, rejected=files.rejected)
            tools.spawn_agent(state, CLIP_NODE, "image-gen", prompt, f"agent-image-gen-{batch}-{n}.log",
                              marker=files.marker)
            items = broll_items(files.worklist) or items    # the corrected prompts
        missing = broll_missing(items)
        if missing:
            # the generator reads the file, not `items`
            if restore_worklist(files.worklist, items, files.rejected, rnd):
                print(f"[batch] {CLIP_NODE}: {slug}: worklist missing, malformed or emptied, last good list back",
                      flush=True)
            tools.beat(state, CLIP_NODE, f"clip {n}: waiting for the ChatGPT browser"
                                         + (" (remake, goes first)" if remake else ""))
            with _chatgpt_browser(tools.turns, tools.stage_lock, f"{batch}-{slug}-images", remake):
                tools.run_generator(state, CLIP_NODE, c, len(missing), files.marker)
            items = broll_items(files.worklist) or items
        return {"round": rnd, "remake": remake, "verdict": verdict, "items": items, "images_done": False}
    except Exception as e:
        return _clip_failed(slots, n, slug, f"clip {n}: {type(e).__name__}: {e}")


def _this_round(started: int, remake: bool, verdict: str | None, items: list[Item], report: Path) -> Round | Settled:
    """The round this visit runs. `started`: the round this run last started, 0 on its first visit, when only what the
    last run left on disk counts."""
    if started != 0:
        return Round(started + 1, remake, verdict)
    if not items or not report.is_file():
        return first_round(items, None, [])
    return first_round(items, report.read_text(encoding="utf-8"), broll_missing(items))


@contextmanager
def _chatgpt_browser(turns: ChatGPTTurns, stage_lock: StageLock, owner: str, remake: bool) -> Generator[None]:
    """The ChatGPT browser for one short: its turn among this batch's shorts, then the lock every process takes."""
    with turns.turn(remake=remake):
        if stage_lock("acquire", "chatgpt", owner) != 0:
            raise RuntimeError("could not take the chatgpt stage lock")
        try:
            yield
        finally:
            stage_lock("release", "chatgpt", owner)


def check_images(state: ClipBuildState, tools: ClipTools) -> ClipUpdate:
    """Node `image_check` (step 3, one round): visual-qa opens every image against its prompt. PASS
    -> build. FAIL with rounds left -> back to images for a fix round (the conditional edge after
    this node is the evaluator-optimizer loop). No verdict to act on, or no rounds left -> build,
    and the builder is told to remap."""
    c = state["clip"]
    batch, slug, n = state["batch"], c["slug"], c["n"]
    rnd = int(state.get("round") or 1)
    slots = build_slots.slots_of(batch, state.get("max_prep"), state.get("max_builders"))
    build_slots.hold_prep(slots, n)
    _enter(n, "image_check", f"round {rnd}")
    try:
        files = tools.clip_files(batch, slug)
        items = broll_items(files.worklist) or state.get("items") or []
        made = broll_made(items)
        if not made:
            raise RuntimeError(f"the generator produced none of the {len(items)} images "
                               f"(log gen-{batch}-{n}.log)")
        prompt = prompts.image_check_prompt(batch, n, slug, made, plan=files.plan, worklist=files.worklist)
        rc, out = tools.spawn_agent(state, CLIP_NODE, "visual-qa", prompt, f"agent-visual-qa-{batch}-clip{n}.log",
                                    marker=files.marker)
        verdict = qa_verdict(out)
        if rc == 0 and (out or "").strip():
            # visual-qa carries no Write tool: its report comes back as text and is persisted here.
            files.report.write_text(f"# {batch} clip {n} `{slug}`: b-roll visual QA, round {rnd} "
                                    f"({now_iso()})\n\n{out}", encoding="utf-8")
        print(f"[batch] {CLIP_NODE}: clip {n} image check round {rnd}: {verdict or 'no verdict'}", flush=True)
        missing = broll_missing(items)
        remake = verdict == "FAIL" and files.report.is_file()
        notes = note_after_check(rnd, verdict, missing, remake)
        if notes is not None:
            return {"verdict": verdict, "images_done": True, "notes": notes}
        return {"verdict": verdict, "remake": remake, "items": items, "images_done": False}
    except Exception as e:
        return _clip_failed(slots, n, slug, f"clip {n}: {type(e).__name__}: {e}")


def build_short(state: ClipBuildState, tools: ClipTools) -> ClipUpdate:
    """Node `build` (step 4): the builder builds and renders the short from what is on disk, at most
    `max_builders` at once. Success is verified later from progress.json (lane2_build_join)."""
    c = state["clip"]
    batch, slug, n = state["batch"], c["slug"], c["n"]
    slots = build_slots.slots_of(batch, state.get("max_prep"), state.get("max_builders"))
    build_slots.free_prep(slots, n)  # the images are settled: the next short may start its plan
    print(f"[batch] {CLIP_NODE}: clip {n} images done; queued for build", flush=True)
    try:
        with slots["build"]:
            _enter(n, "build")
            files = tools.clip_files(batch, slug)
            prompt = prompts.build_prompt(batch, n, slug, state.get("notes") or "", plan=files.plan,
                                          worklist=files.worklist, report=files.report, project=files.project,
                                          progress=files.progress)
            tools.spawn_agent(state, CLIP_NODE, "remotion-builder", prompt, f"agent-remotion-builder-{batch}-{n}.log",
                              marker=files.marker)
    except Exception as e:
        return _clip_failed(slots, n, slug, f"clip {n}: {type(e).__name__}: {e}")
    return {"clip_results": [{"n": n, "slug": slug, "error": None}]}


# ── the wiring ──────────────────────────────────────────────────────────────────────────────────────────────────────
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


ClipNode = Callable[[ClipBuildState], ClipUpdate]


def build_clip_graph(plan: ClipNode, images: ClipNode, image_check: ClipNode, build: ClipNode) -> Any:
    """ONE short: plan -> images -> image_check -> build, image_check -> images being the fix round. The nodes are
    batch_graph.py's: each hands its step above the tools of that moment."""
    g = StateGraph(ClipBuildState, output_schema=ClipBuildOutput)
    g.add_node("plan", plan)
    g.add_node("images", images)
    g.add_node("image_check", image_check)
    g.add_node("build", build)
    g.add_edge(START, "plan")
    g.add_conditional_edges("plan", _after_plan, ["images", END])
    g.add_conditional_edges("images", _after_images, ["image_check", "build", END])
    g.add_conditional_edges("image_check", _after_image_check, ["images", "build", END])
    g.add_edge("build", END)
    return g.compile()
