"""blueprint_lints.py: runs the lints of a blueprint's documents: EDIT-PLAN.md with CUE-SHEET.md, and TRANSITIONS.md.

It is below the nodes, because each lint runs twice: in the node that makes the document, and once more after the picked
transitions have been written into the edit plan (blueprint_gate.py).
"""
import re
import sys
from typing import NamedTuple

import common as C
from longform_state import LongformState, project_dir as _proj

LINT_EDIT_PLAN = C.SKILLS / "edit-plan-and-cue-sheet" / "lint_edit_plan.py"
EP_LINT_RE = re.compile(r"^EDIT-PLAN-LINT (PASS|FAIL) events=(\d+) say=(\d+) fails=(\d+) warns=(\d+)", re.M)
LINT_TRANSITIONS = C.SKILLS / "comp-build" / "lint_transitions.py"


class EditPlanVerdict(NamedTuple):
    """What lint_edit_plan.py says of the two documents. A count is "?" when it printed no result line."""
    ok: bool
    events: str
    warns: str
    out: str


def _read_verdict(rc: int, out: str) -> EditPlanVerdict:
    m = EP_LINT_RE.search(out or "")
    return EditPlanVerdict(ok=rc == 0 and bool(m) and m.group(1) == "PASS", events=m.group(2) if m else "?",
                           warns=m.group(5) if m else "?", out=out)


def run_lint_edit_plan(state: LongformState, node: str, duration: float) -> EditPlanVerdict:
    """Lints EDIT-PLAN.md and CUE-SHEET.md. `duration` is the final spine's length, 0.0 when nobody knows it."""
    args = [sys.executable, "-u", str(LINT_EDIT_PLAN), str(_proj(state))] + (["--duration", f"{duration:.3f}"] if duration else [])
    rc, out = C.run_streaming(args, state, node)
    return _read_verdict(rc, out)


def run_lint_transitions(state: LongformState, node: str) -> tuple[int, str]:
    """Lints TRANSITIONS.md: the lint's exit code, and what it said."""
    return C.run_streaming([sys.executable, "-u", str(LINT_TRANSITIONS), str(_proj(state))], state, node)
