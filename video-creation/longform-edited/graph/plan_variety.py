"""plan_variety.py: holds a plan to the VARIETY RULE, that a video doesn't repeat the one before it.

It is below the stages, because more than one plans something that has to vary: the music, and the transitions. The
strategist reads the rule in its prompt (usage_prompt), and usage_ledger.py judges the plan it made (usage_check).
"""
import re
import sys
from pathlib import Path

import common as C
from longform_state import LongformState

# The VARIETY ledger (Mike, 2026-10-01): which music + transitions every delivered video used, so the next one
# picks something else. report = what the strategists read; check = the gate here; record = stage_longform.
USAGE_LEDGER = C.REPO_ROOT / "video-creation" / "skills" / "usage-ledger" / "usage_ledger.py"
USAGE_LINT_RE = re.compile(r"^USAGE-LINT (PASS|FAIL) what=(\w+) fails=(\d+) warns=(\d+)", re.M)


def usage_prompt(proj: Path, what: str) -> str:
    return (f"VARIETY RULE (the graph verifies it from disk with usage_ledger.py check): FIRST run "
            f"`python video-creation/skills/usage-ledger/usage_ledger.py report --what {what} --exclude-project \"{proj.name}\"` "
            "and pick against it. Anything it marks BLOCKED (the previous video used it) is off the table unless "
            f"`{C.doc(proj, 'project_log')}` records Mike waiving it (then add a top-level `usage_waivers` object naming it). "
            "Avoid what the last three videos used. Among the options that FIT the beat, prefer `fresh` (never used), then "
            "the least recently used. Fit comes first: never pick a wrong-mood option only because it is unused.\n")


def _read_verdict(rc: int, out: str) -> tuple[bool, str]:
    m = USAGE_LINT_RE.search(out or "")
    return bool(rc == 0 and m and m.group(1) == "PASS"), (f"variety {m.group(1)} ({m.group(3)} fails, {m.group(4)} warns)" if m else "no USAGE-LINT line")


def usage_check(state: LongformState, node: str, proj: Path, what: str) -> tuple[bool, str]:
    """usage_ledger.py check: FAIL when the plan repeats the previous video in a rotating pool / slot with no waiver."""
    if not USAGE_LEDGER.is_file():
        return True, "usage ledger tool missing (variety not checked)"
    rc, out = C.run_streaming([sys.executable, "-u", str(USAGE_LEDGER), "check", "--project", str(proj), "--what", what], state, node)
    return _read_verdict(rc, out)
