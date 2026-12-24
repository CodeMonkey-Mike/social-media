"""docset_lint.py: runs the lint of a project's document set, skills/doc-reference/lint_docset.py.

It is below the stages, because more than one needs it: the plan's documents are linted once the last of them is there, and
the whole set again before the build.
"""
import re
import sys

import common as C
from longform_state import LongformState, project_dir as _proj

LINT_DOCSET = C.SKILLS / "doc-reference" / "lint_docset.py"
DOCSET_RE = re.compile(r"^DOCSET-LINT (PASS|FAIL) stage=(\w+) fails=(\d+) warns=(\d+)", re.M)


def _read_verdict(rc: int, out: str) -> tuple[bool, int]:
    """Whether the lint passed the set, and how many warnings it counted (0 when it printed no verdict)."""
    m = DOCSET_RE.search(out or "")
    return (rc == 0 and bool(m) and m.group(1) == "PASS"), (int(m.group(4)) if m else 0)


def run_lint_docset(state: LongformState, node: str, stage: str) -> tuple[bool, int, str]:
    """Whether the documents this stage needs pass, how many warnings they have, and what the lint said."""
    proj = _proj(state)
    rc, out = C.run_streaming([sys.executable, "-u", str(LINT_DOCSET), str(proj), "--stage", stage], state, node)
    ok, warns = _read_verdict(rc, out)
    return ok, warns, out
