"""blueprint_gate.py: what a video's blueprint has to pass before anything is built from it.

Three nodes, in this order: reconcile_docs (its documents say the same), lint_docset (the whole document set is there) and
gate_blueprint (Mike approves it). longform_graph.py takes each from here by its name.

What comes from `common` is read off the module when a node runs (`C.run_streaming(...)`), never copied into a name here:
the checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
import re
import sys

import common as C
from blueprint_lints import run_lint_edit_plan, run_lint_transitions
from clips_to_watch import with_clips
from docset_lint import run_lint_docset
from longform_state import LongformState, project_dir as _proj
from spine_length import spine_length

RECONCILE_DOCS = C.SKILLS / "edit-plan-and-cue-sheet" / "reconcile_docs.py"
RECONCILE_RE = re.compile(r"^RECONCILE (PASS|FAIL) resolved=(\d+) placeholders_left=(\d+) fails=(\d+)", re.M)


def reconcile_docs(state: LongformState) -> C.NodeUpdate:
    """Wave D node 5 (2026-09-28): pure code. reconcile_docs.py fans the TRANSITION-PLAN.json picks back into
    the EDIT-PLAN.md / CUE-SHEET.md rows still marked `→TRANSITIONS.md` (matched by timecode + role), then
    CROSS-CHECKS the blueprint set (zero placeholders, every plan row / cover beat / bed start has its event,
    every [TRANSITION] carries a prefixed id, TRANSITIONS.md §5 complete, no em dashes). The two document
    lints re-run afterwards so the fan-in cannot break a format the earlier nodes proved."""
    node = "reconcile_docs"
    proj, scope = _proj(state), state.get("scope", "ALL")
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    duration = spine_length(C.final_spine(proj, scope))
    rc, out = C.run_streaming([sys.executable, "-u", str(RECONCILE_DOCS), str(proj), "--apply"], state, node)
    m = RECONCILE_RE.search(out or "")
    if rc != 0 or not m or m.group(1) != "PASS":
        return C.fail_node(state, node, "blueprint set does not reconcile (see FAIL lines above; fix the named rows by hand, then re-drive)", out)
    lint = run_lint_edit_plan(state, node, duration)
    if not lint.ok:
        return C.fail_node(state, node, "EDIT-PLAN.md / CUE-SHEET.md fail lint_edit_plan.py after the fan-in", lint.out)
    rc, out = run_lint_transitions(state, node)
    if rc != 0:
        return C.fail_node(state, node, "TRANSITIONS.md fails lint_transitions.py after the fan-in", out)
    return {"steps": C.record_step(state, node, "ran", f"{m.group(2)} transition pick(s) fanned into the event log, cross-check PASS, both lints PASS")}


def lint_docset(state: LongformState) -> C.NodeUpdate:
    """The PRE-BUILD gate in code: skills/doc-reference/lint_docset.py (ported from lint-docset.js 2026-09-28; the JS
    was deleted 2026-11-27). The full §13 set + §13a naming + the transcript-first order, every video."""
    node = "lint_docset"
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    ok, warns, out = run_lint_docset(state, node, "build")
    if not ok:
        return C.fail_node(state, node, "document set fails the pre-build gate (see FAIL lines above)", out)
    return {"steps": C.record_step(state, node, "ran", f"docset PASS ({warns} warning(s) to review)")}


def gate_blueprint(state: LongformState) -> C.NodeUpdate:
    proj = _proj(state)
    return C.gate(state, "blueprint", "the pre-build blueprint: EDIT-PLAN, CUE-SHEET, TRANSITIONS",
                  with_clips(proj, [C.doc(proj, "edit_plan"), C.doc(proj, "cue_sheet"), C.doc(proj, "transitions")]))
