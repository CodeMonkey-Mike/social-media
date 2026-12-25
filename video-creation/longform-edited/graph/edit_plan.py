"""edit_plan.py: EDIT-PLAN.md with CUE-SHEET.md, everything that happens in a video, by time and by layer.

One node, edit_plan: it has the face joins listed and the event log seeded, sends the edit-plan-author for the two documents, and
has them linted. longform_graph.py takes the node from here by its name.

What comes from `common` is read off the module when the node runs (`C.spawn_agent(...)`), never copied into a name here:
the checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Optional

import common as C
from blueprint_lints import run_lint_edit_plan
from edit_plan_prompt import edit_plan_prompt
from face_mode_clause import face_mode_clause
from longform_state import LongformState, project_dir as _proj, redo_requested as _redo
from spine_length import spine_length

GEN_EDITPLAN = C.SKILLS / "edit-plan-and-cue-sheet" / "gen_editplan.py"
LIST_FACE_JOINS = C.SCRIPTS / "list_face_joins.py"   # spine/jumpcuts-final.json (overlays.md 1)

BEFORE_THE_AUTHOR = (   # in order: (a script, what the video is halted with when it fails)
    # the joins inside every FACE window (frame-exact): the punch-in + library light leak land ON them (overlays.md 1)
    (LIST_FACE_JOINS, "list_face_joins.py failed to write spine/jumpcuts-final.json"),
    (GEN_EDITPLAN, "gen_editplan.py failed to seed the event log"))


def _prepare(state: LongformState, node: str) -> Optional[C.NodeUpdate]:
    """Runs what the author builds on. The halt when a script fails, else None."""
    proj, scope = _proj(state), state.get("scope", "ALL")
    for script, why in BEFORE_THE_AUTHOR:
        rc, out = C.run_streaming([sys.executable, "-u", str(script), str(proj), "--scope", scope], state, node)
        if rc != 0:
            return C.fail_node(state, node, why, out)
    return None


def _unwritten(documents: Sequence[Path]) -> Optional[Path]:
    """The first document that isn't there, or is too short to be one."""
    return next((p for p in documents if not p.is_file() or p.stat().st_size < 1500), None)


def _send_author(state: LongformState, node: str, documents: Sequence[Path], spine: Optional[Path],
                 duration: float) -> Optional[C.NodeUpdate]:
    """Has the documents written. The halt when one is missing after that, else None."""
    proj = _proj(state)
    prompt = edit_plan_prompt(proj, spine, duration, C.face_style(proj), face_mode_clause(proj))
    rc, out = C.spawn_agent(state, node, "edit-plan-author", prompt, f"agent-edit-plan-{proj.name}.log")
    p = _unwritten(documents)
    return C.fail_node(state, node, f"edit-plan-author did not write {p.name} (rc {rc})", out) if p else None


def edit_plan(state: LongformState) -> C.NodeUpdate:
    """Wave D node 3 (2026-09-28): the pre-build BLUEPRINT pair. gen_editplan.py (the Python port of the
    retired _gen_editplan.example.js, now PRE-build from the verified plans) seeds the event log; the
    edit-plan-author agent (opus/high) refines it into EDIT-PLAN.md + authors CUE-SHEET.md (sub-point
    spotlight rows, the SFX layer by measured tail, face treatment, zero orphans); lint_edit_plan.py is
    the code gate (format, monotonic timecodes, SAY coverage, zero orphans, every hard hit has its SFX
    event, every card has its impact, cue-sheet sections, no em dashes)."""
    node = "edit_plan"
    proj, scope = _proj(state), state.get("scope", "ALL")
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    documents = (C.doc(proj, "edit_plan"), C.doc(proj, "cue_sheet"))
    fs = C.final_spine(proj, scope)
    duration = spine_length(fs)
    if not all(p.is_file() for p in documents) or _redo(state, node):
        halt = _prepare(state, node) or _send_author(state, node, documents, fs, duration)
        if halt:
            return halt
    lint = run_lint_edit_plan(state, node, duration)
    if not lint.ok:
        return C.fail_node(state, node, "EDIT-PLAN.md / CUE-SHEET.md fail lint_edit_plan.py (see FAIL lines above; fix and re-drive, "
                                    "--redo edit_plan re-runs the author)", lint.out)
    return {"steps": C.record_step(state, node, "ran", f"EDIT-PLAN.md ({lint.events} events) + CUE-SHEET.md written, "
                                                       f"lint PASS ({lint.warns} warning(s))")}
