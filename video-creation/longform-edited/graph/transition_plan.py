"""transition_plan.py: TRANSITIONS.md, which transition each scene change of a video gets.

One node, transitions: it sends the transition-strategist for TRANSITION-PLAN.json, has that plan judged, and has the document
written from it. longform_graph.py takes the node from here by its name.

What comes from `common` is read off the module when the node runs (`C.spawn_agent(...)`), never copied into a name here:
the checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
import json
import re
import sys
from collections.abc import Iterable
from pathlib import Path
from typing import Any, Optional

import common as C
from blueprint_lints import run_lint_transitions
from face_style_check import face_style_check
from face_style_clause import face_style_clause
from longform_state import LongformState, project_dir as _proj, redo_requested as _redo
from plan_variety import usage_check
from spine_length import spine_length
from transition_plan_check import transition_plan_check
from transition_prompt import transition_prompt

RENDER_TRANSITIONS = C.SKILLS / "comp-build" / "render_transitions.py"
TR_LINT_RE = re.compile(r"^TRANSITIONS-LINT (PASS|FAIL) rows=(\d+) fails=(\d+) warns=(\d+)", re.M)


# ── the plan ────────────────────────────────────────────────────────────────────────────────────────────────────────
def _send_strategist(state: LongformState, node: str, dest: Path, spine: Optional[Path], duration: float) -> Optional[C.NodeUpdate]:
    """Has the plan written to `dest`. The halt when there is none that can be used after that, else None."""
    proj = _proj(state)
    prompt = transition_prompt(proj, spine, duration, face_style_clause(proj))
    rc, out = C.spawn_agent(state, node, "transition-strategist", prompt, f"agent-transitions-{proj.name}.log")
    if not C.persist_agent_json(out, dest, want_key="transitions"):
        return C.fail_node(state, node, f"transition-strategist returned no usable TRANSITION-PLAN.json (rc {rc})", out)
    return None


def _normalize_ids(rows: Iterable[Any]) -> None:
    """The strategist's schema carries `source` (lib|rmn|hand) beside a bare `id`; the doc convention is the
    prefixed form (`lib:melt-rgb-3`). Prefix in place so every downstream reader sees one form."""
    for r in rows:
        tid, src = str(r.get("id", "")), str(r.get("source", "")).strip().lower()
        if tid and not re.match(r"^(rmn|lib|hand):", tid) and src in ("lib", "rmn", "hand"):
            r["id"] = f"{src}:{tid}"


def _save_with_prefixes(dest: Path, plan: Any) -> None:
    """Gives the plan's ids their prefix, and writes its file again only when one was without."""
    before = json.dumps(plan, sort_keys=True)
    _normalize_ids(plan.get("transitions") or [])
    if json.dumps(plan, sort_keys=True) != before:
        C.write_json_atomic(dest, plan)


# ── the document ────────────────────────────────────────────────────────────────────────────────────────────────────
def _scene_changes(rc: int, out: str) -> Optional[str]:
    """How many the lint counted in a document that passed it, else None."""
    m = TR_LINT_RE.search(out or "")
    return m.group(2) if rc == 0 and m and m.group(1) == "PASS" else None


def _write_document(state: LongformState, node: str, variety: str) -> C.NodeUpdate:
    """The end of the node: TRANSITIONS.md is written and linted. `variety` is what the usage check said of the plan."""
    args = [sys.executable, "-u", str(RENDER_TRANSITIONS), str(_proj(state))] + (["--force"] if _redo(state, node) else [])
    rc, out = C.run_streaming(args, state, node)
    if rc != 0:
        return C.fail_node(state, node, "render_transitions.py failed", out)
    rc, out = run_lint_transitions(state, node)
    changes = _scene_changes(rc, out)
    if changes is None:
        return C.fail_node(state, node, "TRANSITIONS.md fails lint_transitions.py (see FAIL lines above)", out)
    return {"steps": C.record_step(state, node, "ran", f"TRANSITION-PLAN.json ok ({changes} scene changes), {variety}, TRANSITIONS.md rendered, lint PASS")}


# ── the node ────────────────────────────────────────────────────────────────────────────────────────────────────────
def transitions(state: LongformState) -> C.NodeUpdate:
    """Wave D node 4 (2026-09-28): the transition-strategist (Fable/max, read-only) assigns every scene change
    in the cue sheet across the three buckets and reserves MELT/SPIN for the marquees; the node persists
    TRANSITION-PLAN.json, verifies it from disk, renders TRANSITIONS.md (comp-build §14 skeleton) with
    render_transitions.py and gates it with lint_transitions.py (sections, prefixes, library ids, one card
    and one face pick, every card ON and FACE edge covered)."""
    node = "transitions"
    proj, scope = _proj(state), state.get("scope", "ALL")
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    dest = C.doc(proj, "transition_plan")
    fs = C.final_spine(proj, scope)
    duration = spine_length(fs)
    if not (dest.is_file() and not _redo(state, node)):
        halt = _send_strategist(state, node, dest, fs, duration)
        if halt:
            return halt
    try:
        plan = json.loads(dest.read_text(encoding="utf-8"))
    except Exception as e:
        return C.fail_node(state, node, f"TRANSITION-PLAN.json invalid JSON: {e}")
    _save_with_prefixes(dest, plan)
    why = transition_plan_check(plan, duration) or face_style_check(plan.get("transitions") or [], proj)
    if why:
        return C.fail_node(state, node, f"TRANSITION-PLAN.json failed verification: {why} (fix the plan and re-drive; --redo transitions re-runs the strategist)")
    v_ok, v_msg = usage_check(state, node, proj, "transitions")
    if not v_ok:
        return C.fail_node(state, node, "TRANSITION-PLAN.json repeats the previous video's card / melt / spin look (see the USAGE FAIL lines "
                                    "above): pick another (--redo transitions), or record Mike's waiver as `usage_waivers` in the plan")
    return _write_document(state, node, v_msg)
