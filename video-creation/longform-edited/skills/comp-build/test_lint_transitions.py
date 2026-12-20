"""Tests for lint_transitions.py: rule 4, "ONE card pick, ONE face pick; at most one melt family and one spin family
in §4", seen going red once. Why it matters: the three-bucket policy (longform-edited/CLAUDE.md) says chapter/title
cards "pick ONE per video from the handful (slide · flip · cube · book-flip · swap) and use it for EVERY title card",
so a plan that names two card picks would give one video chapter cards that don't match.

The grader runs the way its docstring says, `python lint_transitions.py <project dir>`, on a minimal TRANSITIONS.md
built in tmp_path. The bad plan names two card picks; the good plan is the same with one. No TRANSITION-PLAN.json,
AS-RECORDED.md or COVER-PLAN.json is written, so ffprobe is never called.
Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/skills/comp-build/test_lint_transitions.py"""

import subprocess
import sys
from pathlib import Path

GRADER = Path(__file__).resolve().parent / "lint_transitions.py"


def write_plan(project: Path, two_card_picks: bool) -> Path:
    """A TRANSITIONS.md that passes every other rule; with two_card_picks, §1 names two different card picks."""
    cards = "This video = **rmn:slide** (from-right, every card).\n"
    if two_card_picks:
        cards += "This video = **rmn:flip** (a second pick).\n"
    doc = (
        "# test - TRANSITIONS plan\n\n"
        "## 1. Chapter / title cards, ONE pick for the whole video\n"
        + cards
        + "\n## 2. Glitchy-fast hits, glitch library (AI stills only)\n"
        "None in this video.\n\n"
        "## 3. Face + b-roll + TEXT-containers, hand-rolled overlays\n"
        "- FACE cut in/out → **hand:film-burn** on every face cut, in and out.\n\n"
        "## 4. DIAGRAM / CHART MARQUEES, reserved melt + spin\n"
        "None in this video.\n"
    )
    project.mkdir(parents=True, exist_ok=True)
    (project / "TRANSITIONS.md").write_text(doc, encoding="utf-8")
    return project


def run_grader(project: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(GRADER), str(project)], capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def test_two_card_picks_fail(tmp_path: Path) -> None:
    result = run_grader(write_plan(tmp_path / "proj", two_card_picks=True))
    assert result.returncode == 1, result.stdout + result.stderr
    assert "must name exactly ONE" in result.stdout
    assert "rmn:slide" in result.stdout and "rmn:flip" in result.stdout
    assert "TRANSITIONS-LINT FAIL" in result.stdout


def test_one_card_pick_passes(tmp_path: Path) -> None:
    result = run_grader(write_plan(tmp_path / "proj", two_card_picks=False))
    assert result.returncode == 0, result.stdout + result.stderr
    assert "TRANSITIONS-LINT PASS" in result.stdout
