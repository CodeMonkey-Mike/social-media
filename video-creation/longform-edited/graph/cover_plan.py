"""cover_plan.py: COVER-PLAN.json, what is on the screen whenever Mike isn't.

One node, coverage: it sends the coverage-strategist for the plan, judges it, and has render_cover_plan.py lay it out in the
documents the later steps read. longform_graph.py takes the node from here by its name.

What comes from `common` is read off the module when the node runs (`C.spawn_agent(...)`), never copied into a name here:
the checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Optional

import common as C
from broll_budget import broll_budget
from clip_insert_troughs import insert_troughs
from cover_plan_check import cover_plan_check
from coverage_prompt import coverage_prompt
from face_windows import FaceWindows, read_face_windows
from longform_state import LongformState, project_dir as _proj, redo_requested as _redo
from media_probe import probe_duration
from script_types import WindowRow
from title_card_pause import DEFAULT_CARD_PAUSE
from whiteboard_beat import wb_on_screen, wb_runtime

# the documents render_cover_plan.py writes, and what each has to speak of
DOCUMENTS = {"broll_plan": [r"envato", r"chatgpt|image"], "edit_plan_prep": [r"beat|layer"]}


def _mixed_fault(face_mode: str, mixed_supported: bool) -> Optional[str]:
    """Why the plan of a mixed video can't be made, while the plan and build nodes don't know its two kinds of window."""
    if face_mode == "mixed" and not mixed_supported:
        return ("FACE MODE = mixed (canton, Mike 2026-11-09) is supported through the screenplay and the spine "
                "only; build the plan / build support (graph/common.py FACE MODE comment) before this node runs")
    return None


def _kinds_stamp(kinds: Sequence[WindowRow]) -> list[dict[str, object]]:
    return [{"n": w["n"], "tIn": w["a"], "tOut": w["z"], "kind": w["kind"]} for w in kinds]


def _render_command(proj: Path, force: bool) -> list[str]:
    return [sys.executable, "-u", str(C.SCRIPTS / "render_cover_plan.py"), str(proj)] + (["--force"] if force else [])


def _documents_fault(proj: Path) -> Optional[str]:
    """None when render_cover_plan.py left both its documents whole, else the reason."""
    for k, patterns in DOCUMENTS.items():
        ok, missing = C.doc_check(C.doc(proj, k), 400, patterns)
        if not ok:
            return f"{C.DOCS[k]} not rendered acceptably ({', '.join(missing)})"
    return None


def _summary(plan: dict[str, Any], duration: float, card_pause: float) -> str:
    n = len(plan.get("cover_beats") or [])
    n_ins = len(plan.get("clip_inserts") or [])
    n_wb = len(plan.get("whiteboards") or [])
    wb_s = sum(wb_on_screen(plan).values())
    wb_note = (f", {n_wb} whiteboard beat(s) {wb_s:.0f}s = {wb_s / max(1e-6, wb_runtime(plan, duration, card_pause)):.0%} of the runtime"
               if n_wb else "")
    return f"COVER-PLAN.json ok ({n} cover beats, {n_ins} clip insert(s){wb_note}), BROLL-PLAN + EDIT-PLAN-prep rendered"


def _take_plan(state: LongformState, node: str, spine: Path, windows: FaceWindows, duration: float,
               wb_share: Optional[tuple[float, float]], card_pause: float) -> C.NodeUpdate:
    """The node's second half: the COVER-PLAN.json on the disk is judged, then laid out in its documents."""
    proj = _proj(state)
    dest = C.doc(proj, "cover_plan")
    try:
        plan = json.loads(dest.read_text(encoding="utf-8"))
    except Exception as e:
        return C.fail_node(state, node, f"COVER-PLAN.json invalid JSON: {e}")
    if windows.kinds is not None:
        # MIXED: stamp every visible window's kind into the plan (from scripts/window_kinds.py, never the strategist) so
        # render_cover_plan, gen_editplan and lint_covers read one record
        stamp = _kinds_stamp(windows.kinds)
        if plan.get("visible_windows") != stamp:
            plan["visible_windows"] = stamp
            C.write_json_atomic(dest, plan)
    why = cover_plan_check(plan, windows.spans, duration, wb_share, card_pause, face_mode=C.face_mode(proj))
    if why:
        return C.fail_node(state, node, f"COVER-PLAN.json failed verification: {why} (fix COVER-PLAN.json and resume; "
                                    "--redo coverage re-runs the strategist instead)")
    bad = insert_troughs(plan.get("clip_inserts") or [], spine)
    if bad:
        return C.fail_node(state, node, "clip insert splice point(s) have no silence trough on the final spine: " + "; ".join(bad)
                       + " (move splice_at to a different sentence boundary in COVER-PLAN.json, e.g. the end of the previous or next "
                         "spoken line, and resume; never mid-word)")
    rc, out = C.run_streaming(_render_command(proj, _redo(state, node)), state, node)
    if rc != 0:
        return C.fail_node(state, node, "render_cover_plan.py failed", out)
    if fault := _documents_fault(proj):
        return C.fail_node(state, node, fault)
    return {"steps": C.record_step(state, node, "ran", _summary(plan, duration, card_pause))}


def coverage(state: LongformState) -> C.NodeUpdate:
    """Wave C node 2 (2026-09-28): the coverage-strategist (Fable/max, read-only) proposes what is on
    screen for every cover second; the node persists COVER-PLAN.json, verifies it from disk (schema,
    consecutive beats, every non-FACE second covered, budget), then renders the canonical BROLL-PLAN.md
    worklists + EDIT-PLAN-prep.md with scripts/render_cover_plan.py. Mike gates the plan next (GATE 3)."""
    node = "coverage"
    proj, scope = _proj(state), state.get("scope", "ALL")
    dest = C.doc(proj, "cover_plan")
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    if fault := _mixed_fault(C.face_mode(proj), C.MIXED_PLAN_SUPPORT):
        return C.fail_node(state, node, fault)
    fs = C.final_spine(proj, scope)
    wj = C.words_json(proj, scope)
    if not fs or not wj:
        return C.fail_node(state, node, "final spine / word JSON missing")
    duration = probe_duration(fs) or 0.0
    try:
        windows = read_face_windows(proj, scope)
    except C.WindowKindError as e:
        return C.fail_node(state, node, f"FACE MODE = mixed: the visible windows' kinds cannot be read: {e} (fix AS-RECORDED.md's "
                                    "FACE windows rows, then --redo coverage)")
    wb_share = C.whiteboard_share(proj)
    card_pause = float(state.get("card_pause") or DEFAULT_CARD_PAUSE)
    if not (dest.is_file() and not _redo(state, node)):
        budget = broll_budget(duration, state.get("envato_max"), state.get("chatgpt_max"))
        prompt = coverage_prompt(proj, fs, wj, duration, windows, budget, wb_share, card_pause, C.face_mode(proj))
        rc, out = C.spawn_agent(state, node, "coverage-strategist", prompt, f"agent-coverage-{proj.name}.log")
        if not C.persist_agent_json(out, dest, want_key="cover_beats"):
            return C.fail_node(state, node, f"coverage-strategist returned no usable COVER-PLAN.json (rc {rc})", out)
    return _take_plan(state, node, fs, windows, duration, wb_share, card_pause)
