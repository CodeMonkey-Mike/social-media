"""review_gates.py: carries out Mike's verdict at a review gate, 4b or 2nd (cut from batch_graph.py, order D3-1).

His verdict comes from the command line (flag_verdict) or as the answer to the interrupt that stops the run (ask_mike).
A deleted clip leaves clip-plan.json (delete_from_plan) and is marked in progress.json, where the approval is kept too
(mark_deleted, approve: they change the progress dict they are given, and batch_graph.py saves it). pass_gate is the
graph's node, the same one for both gates.

batch_graph.py keeps the names `_gate`, `_apply_deletes` and `_record_gate`, and passes in every path: the checks set
fakes on batch_graph, and a copy in here would go past them (test_batch_graph_faked_names.py).
"""
from __future__ import annotations

from collections.abc import Callable, Collection
from dataclasses import dataclass
from pathlib import Path
from typing import Any, NamedTuple

from batch_state import BatchState
from clip_build import Beat
from intake_graph import now_iso, read_json, write_json_atomic
from langgraph.types import interrupt
from livestream_types import BatchUpdate
from step_record import record_step


class Verdict(NamedTuple):
    """Mike approved a gate."""
    how: str               # "via flag" or "on resume", for the step's detail
    deletes: list[int]     # the clip numbers he killed
    missed: str | None     # what the clip-strategist should have found, for the evals record


# ── the verdict ─────────────────────────────────────────────────────────────────────────────────────────────────────
def flag_verdict(gate: str, approved: Collection[str], deletes: list[int], missed: str | None,
                 missed_gate: str | None) -> Verdict | None:
    """The verdict in `--approve <gate> --delete ... --missed ...`, None when this gate wasn't approved there."""
    if gate not in approved:
        return None
    return Verdict("via flag", deletes, missed if missed_gate == gate else None)


def ask_mike(batch: str, gate: str, dashboard: str) -> Verdict:
    # Literal LangGraph HITL: the run stops here (exit 2) and prints the resume command.
    answer = interrupt({
        "gate": gate, "batch": batch,
        "dashboard": dashboard,
        "resume": f"python video-creation/livestream-repurpose/graph/run.py batch "
                  f"--batch {batch} --resume --approve {gate} [--delete N,N] "
                  f'[--missed "MM:SS-MM:SS what it should have found; ..." | --missed none]',
    }) or {}
    return Verdict("on resume", [int(x) for x in answer.get("delete", [])], answer.get("missed"))


# ── what it changes ─────────────────────────────────────────────────────────────────────────────────────────────────
def delete_from_plan(plan: Path, gate: str, deletes: Collection[int]) -> list[int]:
    """Takes the deleted clips out of clip-plan.json. Returns the ones that were in it; with none, the file isn't
    written."""
    cp = read_json(plan, None) or {}
    applied = _take_out(cp, gate, deletes)
    if applied:
        write_json_atomic(plan, cp)
    return applied


def _take_out(cp: dict[str, Any], gate: str, deletes: Collection[int]) -> list[int]:
    keep: list[dict[str, Any]] = []
    gone: list[dict[str, Any]] = []
    for c in cp.get("clips", []):
        (gone if int(c.get("clip_id", -1)) in deletes else keep).append(c)
    if gone:
        cp["clips"] = keep
        # "clip" = the strategist's whole proposal: a kill used to keep only its id + slug, so the
        # evals record could not say WHAT was rejected.
        cp.setdefault("deleted_at_gate", []).extend(
            {"gate": gate, "clip_id": c["clip_id"], "slug": c.get("slug"),
             "at": now_iso(), "clip": c} for c in gone)
    return [c["clip_id"] for c in gone]


def mark_deleted(progress: dict[str, Any], gate: str, deletes: Collection[int]) -> None:
    for c in progress.get("clips", []):
        if int(c.get("n", -1)) in deletes:
            c["gate"] = f"deleted-{gate}"


def approve(progress: dict[str, Any], gate: str, deletes: list[int]) -> None:
    progress.setdefault("gates", {})[gate] = {"approved_at": now_iso(), "deleted": deletes}


# ── the node ────────────────────────────────────────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class GateTools:
    """What the node uses from outside, for one call of it."""
    progress: Callable[[str], dict[str, Any]]                   # batch -> its progress.json, read now
    dashboard: Path                                             # the page Mike reviews the shorts on
    apply_deletes: Callable[[str, str, list[int]], list[int]]   # batch_graph._apply_deletes: (batch, gate, clip numbers)
    record: Callable[[str, str, list[int], str | None], str]    # batch_graph._record_gate: (batch, gate, deleted, missed)
    beat: Beat


def pass_gate(state: BatchState, gate: str, delete_key: str, tools: GateTools) -> BatchUpdate:
    """`delete_key`: the key of the state that holds the clip numbers given with this gate's approval."""
    node = f"gate_{gate}"
    batch = state["batch"]
    if state.get("stub"):
        return {"steps": record_step(state, node, "stub")}
    already = (tools.progress(batch).get("gates") or {}).get(gate)
    if already:
        return {"steps": record_step(state, node, "skipped", f"approved {already.get('approved_at')}")}
    verdict = flag_verdict(gate, state.get("approve") or [], state.get(delete_key) or [],
                           state.get("missed"), state.get("missed_gate"))
    if verdict is None:
        tools.beat(state, node, f"WAITING on Mike's {gate} review")
        verdict = ask_mike(batch, gate, str(tools.dashboard))
    applied = tools.apply_deletes(batch, gate, verdict.deletes)
    note = tools.record(batch, gate, applied, verdict.missed)
    return {"steps": record_step(state, node, "ran", f"approved {verdict.how}; deleted {applied}; {note}")}
