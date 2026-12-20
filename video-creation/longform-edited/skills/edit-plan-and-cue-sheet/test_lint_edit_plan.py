"""Tests for lint_edit_plan.py: seen going red once, on its rule 5, the zero-orphans rule.

The rule, in the grader's own words: "ZERO ORPHANS: every asset id on disk (assets/vid, img, receipts, charts,
diagrams, title-slides, card-slides) appears in the log, or the log marks it BENCH / REJECTED". It matters because an
asset on disk that the EDIT-PLAN never names is a picked image or clip that silently never reaches the comp.

Both inputs are one minimal project folder built in tmp_path: EDIT-PLAN.md, CUE-SHEET.md, AS-RECORDED.md and one
empty stand-in asset, assets/img/IMG-01.png (the grader reads only its file name, never its content). The bad folder's
EDIT-PLAN never names IMG-01; the good one has one event line that places it. Nothing else differs.
No real project, no media, no network.
Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/skills/edit-plan-and-cue-sheet/test_lint_edit_plan.py"""

import subprocess
import sys
from pathlib import Path

GRADER = Path(__file__).resolve().parent / "lint_edit_plan.py"

CUE_SHEET = """# demo - WATCH-ALONG CUE SHEET

## FACE spans
## TRANSITIONS (full per-cut list = TRANSITIONS.md)
## CHAPTER cards
## CONTAINER / DIAGRAM / CHART
## RECEIPTS
## VIDEO b-roll
## IMAGE b-roll
## IMPACTS + RISERS
## MUSIC beds
## CAPTIONS
"""


def build_project(root: Path, place_asset: bool) -> Path:
    """A minimal project folder holding one stand-in asset, IMG-01; the EDIT-PLAN places it only when asked."""
    proj = root / "demo"
    (proj / "assets" / "img").mkdir(parents=True)
    (proj / "assets" / "img" / "IMG-01.png").write_bytes(b"")
    events = ["0:00.0  [FACE] F1 opens", '0:01.0  SAY:  "Hello there."']
    if place_asset:
        events.append("0:02.0  [IMAGE] IMG-01 in")
    edit_plan = "\n".join([
        "# demo - EDIT-PLAN",
        "",
        "> Watch file: `spine/demo.mp4`",
        "",
        "## CH1 - THE START",
        "```",
        *events,
        "```",
        "",
    ])
    (proj / "EDIT-PLAN.md").write_text(edit_plan, encoding="utf-8")
    (proj / "CUE-SHEET.md").write_text(CUE_SHEET, encoding="utf-8")
    (proj / "AS-RECORDED.md").write_text("# demo - AS-RECORDED\n", encoding="utf-8")
    return proj


def run_grader(proj: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(GRADER), str(proj)], capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def test_orphan_asset_fails_the_zero_orphans_rule(tmp_path: Path):
    proj = build_project(tmp_path, place_asset=False)
    assert "IMG-01" not in (proj / "EDIT-PLAN.md").read_text(encoding="utf-8")
    r = run_grader(proj)
    out = r.stdout + r.stderr
    assert r.returncode == 1, out
    assert "zero-orphans rule" in out, out
    assert "IMG-01" in out, out
    assert "EDIT-PLAN-LINT FAIL" in out and "fails=1 " in out, out


def test_placed_asset_passes(tmp_path: Path):
    proj = build_project(tmp_path, place_asset=True)
    r = run_grader(proj)
    out = r.stdout + r.stderr
    assert r.returncode == 0, out
    assert "EDIT-PLAN-LINT PASS" in out and "fails=0 warns=0" in out, out
