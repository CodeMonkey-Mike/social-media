"""batch_build.py: drives a batch's shorts through their builds (cut from batch_graph.py, order D3-1).

fan_out picks the shorts to build, send_shorts gives each one a run of the per-short graph (clip_build.py), and fan_in
runs when they have all ended and checks that every short came back built. The build plan, a dict in the graph's state,
says which shorts are sent, which are awaited and which are checked at the end.

What the two nodes ask or wait for outside this process comes in as `tools`. batch_graph.py makes it new for each call
of a node, from the names on that module at that moment: the checks set fakes there, and a copy in here would go past
them (test_batch_graph_faked_names.py).
"""
from __future__ import annotations

import os
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from langgraph.types import Overwrite, Send

import build_slots
from batch_state import BatchState
from clip_build import Beat
from livestream_types import BatchUpdate
from short_row import is_built, is_deleted
from step_record import record_step

BUILDERS_DEFAULT = 2
Row = dict[str, Any]            # one short's row in progress.json, or what the build plan keeps of it
PidAlive = Callable[[int | None], bool]     # batch_graph.pid_alive: is that process running?


@dataclass(frozen=True)
class BuildTools:
    """What the two nodes use from outside, for one call of a node."""
    progress: Callable[[str], dict[str, Any]]   # batch -> its progress.json, read now
    marker: Callable[[str, str], Path]          # (batch, slug) -> the short's .building.pid
    pid_alive: PidAlive
    beat: Beat
    sleep: Callable[[float], None]


# ── the fan-out ─────────────────────────────────────────────────────────────────────────────────────────────────────
def fan_out(state: BatchState, tools: BuildTools) -> BatchUpdate:
    """FAN-OUT: pick the shorts to build and send each to its own clip_build run (`send_shorts`).
    Up to `max_prep` shorts are in plan / images / image_check at once (env BATCH_MAX_PREP, default
    4) and at most `max_builders` build at once (env BATCH_MAX_BUILDERS, default 2), each
    overridable per run so a resumed supervisor can change it. A short whose `.building.pid`
    marker points at a LIVE process is being built by someone else (a previous supervisor
    incarnation, or a hand-spawned builder): it is not sent, lane2_build_join WAITS for it."""
    node = "lane2_build"
    batch = state["batch"]
    if state.get("stub"):
        return {"build_plan": {"stub": True}, "clip_results": Overwrite([])}
    workers = _limit(os.environ.get("BATCH_MAX_BUILDERS"), state.get("max_builders"), BUILDERS_DEFAULT)
    prep_workers = _limit(os.environ.get("BATCH_MAX_PREP"), state.get("max_prep"), build_slots.PREP_WORKERS_DEFAULT)
    surviving = [c for c in tools.progress(batch).get("clips", []) if not is_deleted(c)]
    # --clips scope (Mike, 2026-11-02, batch kaspa-cocktails: "only clip 1 into the queue, the others later",
    # so the shorts do not hog the run queue while a longform has priority). Held clips are NOT deleted:
    # a later `run.py batch --batch <b> --clips N,N --until build` builds them.
    scope = [int(n) for n in (state.get("build_clips") or [])]
    if scope:
        surviving, held = _split_by_scope(surviving, scope)
        print(f"[batch] {node}: scoped by --clips to {scope}; held for later: {held}", flush=True)
    todo, external = _who_builds(batch, surviving, tools.marker, tools.pid_alive)
    plan = _build_plan(todo, external, surviving, scoped=bool(scope), max_prep=prep_workers, max_builders=workers)
    if not todo and not external:
        return {"build_plan": {**plan, "skip": True}, "clip_results": Overwrite([])}
    print(f"[batch] {node}: {_to_build_in_words(len(todo), external, prep_workers, workers)}", flush=True)
    tools.beat(state, node, f"building {len(todo)} clip(s), {workers} concurrent")
    build_slots.make_fresh(batch, prep_workers, workers)
    return {"build_plan": plan, "clip_results": Overwrite([])}


def _limit(env: str | None, asked: int | None, default: int) -> int:
    """How many shorts at once: what the environment says, else what this run was asked for, else the default."""
    return max(1, int(env or asked or default))


def _split_by_scope(shorts: list[Row], scope: list[int]) -> tuple[list[Row], list[Any]]:
    """The shorts `--clips` asks for, and the numbers of the ones it holds for later."""
    return [c for c in shorts if c["n"] in scope], [c["n"] for c in shorts if c["n"] not in scope]


def _who_builds(batch: str, shorts: list[Row], marker_of: Callable[[str, str], Path],
                pid_alive: PidAlive) -> tuple[list[Row], list[Row]]:
    """The shorts to build here, and the ones someone else is building, each with the pid to wait for. A built short is
    in neither."""
    todo: list[Row] = []
    external: list[Row] = []
    for c in shorts:
        if is_built(c):
            continue
        m = marker_of(batch, c["slug"])
        pid = _marker_pid(m) if m.is_file() else None
        if pid and pid_alive(pid):
            external.append({"n": c["n"], "slug": c["slug"], "pid": pid})
        else:
            _remove_marker(m)       # stale marker from a dead builder
            todo.append(c)
    return todo, external


def _marker_pid(marker: Path) -> int | None:
    try:
        return int(marker.read_text(encoding="utf-8").split()[0])
    except Exception:
        return None


def _remove_marker(marker: Path) -> None:
    if marker.is_file():
        marker.unlink()


def _build_plan(todo: list[Row], external: list[Row], surviving: list[Row], *, scoped: bool, max_prep: int,
                max_builders: int) -> dict[str, Any]:
    return {"todo": todo, "external": external, "scoped": scoped,
            "surviving": [{"n": c["n"], "slug": c["slug"]} for c in surviving],
            "max_prep": max_prep, "max_builders": max_builders}


def _to_build_in_words(n_todo: int, external: list[Row], prep_workers: int, workers: int) -> str:
    return (f"{n_todo} to build (images for {prep_workers} at a time, "
            f"builds {workers} at a time)"
            + (f"; {len(external)} already building elsewhere: "
               f"{[(x['n'], x['pid']) for x in external]}" if external else ""))


# ── what it sends ───────────────────────────────────────────────────────────────────────────────────────────────────
def send_shorts(state: BatchState) -> str | list[object]:
    """The conditional edge after lane2_build: one Send per short to build, else straight to the join."""
    plan = state.get("build_plan") or {}
    if not plan.get("todo"):
        return "lane2_build_join"
    return [Send("clip_build", {"batch": state["batch"], "stub": state.get("stub") or "", "clip": c,
                                "max_prep": plan["max_prep"], "max_builders": plan["max_builders"]})
            for c in plan["todo"]]


# ── the fan-in ──────────────────────────────────────────────────────────────────────────────────────────────────────
def fan_in(state: BatchState, tools: BuildTools) -> BatchUpdate:
    """FAN-IN: runs once every clip_build run has ended. Waits for the shorts outside builders are
    building, then verifies EVERY surviving short from progress.json. The step keeps the name
    `lane2_build` (run.py's re-drive list, the run queue and the dashboard read that name)."""
    node = "lane2_build"
    batch = state["batch"]
    plan = state.get("build_plan") or {}
    if state.get("stub") or plan.get("stub"):
        return {"steps": record_step(state, node, "stub")}
    if plan.get("skip"):
        return {"steps": record_step(state, node, "skipped", "every " + ("scoped" if plan.get("scoped") else "surviving")
                                     + " clip is 7-built PASS")}
    errors = _errors_in_order(state.get("clip_results") or [])
    for e in errors:
        print(f"[batch] {node}: {e}", flush=True)
    external, surviving = _listed(plan, "external"), _listed(plan, "surviving")
    def beat(event: str) -> None:
        tools.beat(state, node, event)
    waited = 0
    for x in external:
        waited = _wait_for_builder(x, waited, beat, tools.pid_alive, tools.sleep)
        _remove_marker(tools.marker(batch, x["slug"]))
    still = _not_built(surviving, tools.progress(batch).get("clips", []))
    if still:
        err = "; ".join([f"clips not 7-built PASS after the builders: {still}", *errors])
        return {"status": "failed", "error": err, "steps": record_step(state, node, "failed", err)}
    return {"steps": record_step(state, node, "ran",
                                 f"{len(_listed(plan, 'todo'))} built here, {len(external)} awaited; "
                                 f"all {len(surviving)} 7-built PASS")}


def _listed(plan: Mapping[str, Any], part: str) -> list[Row]:
    """One of the build plan's lists of shorts, empty when the run has no plan."""
    return plan.get(part) or []


def _errors_in_order(results: list[Row]) -> list[str]:
    """What went wrong, in the order of the shorts' numbers. `results`: one {n, slug, error} row per clip_build run."""
    rows = sorted(results, key=lambda r: r.get("n") or 0)
    return [r["error"] for r in rows if r.get("error")]


def _wait_for_builder(x: Row, waited: int, beat: Callable[[str], None], pid_alive: PidAlive,
                      sleep: Callable[[float], None]) -> int:
    """Waits until the process building short `x` elsewhere has ended. `waited`: the seconds spent on the ones before
    it. Returns them with its own on top."""
    while pid_alive(x["pid"]):
        beat(f"waiting on external builder pid {x['pid']} (clip {x['n']}, {waited // 60} min)")
        sleep(30)
        waited += 30
    return waited


def _not_built(surviving: list[Row], clips: list[Row]) -> list[str]:
    """The surviving shorts that are not built by progress.json's rows, `clips`, as they are now."""
    fresh = {c["n"]: c for c in clips}
    return [c["slug"] for c in surviving if not is_built(fresh.get(c["n"], {}))]
