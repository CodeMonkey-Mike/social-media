"""Tests for lint_docset.py rule 6: a video with board passages carries its CAMERA-PLAN.md, a section per passage.

Why the rule exists (kitchen, 2026-12-20): a board passage built with no written camera plan is how the first draft
came out as slides. The plan in words is what Mike corrects before the code (skills/board-camera/board-camera.md step 3).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/skills/doc-reference/test_lint_docset.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lint_docset as ld  # noqa: E402


def project(tmp_path: Path, passages: list[dict[str, Any]] | None, camera_plan: str | None) -> Path:
    plan: dict[str, Any] = {"cover_beats": []}
    if passages is not None:
        plan["board_passages"] = passages
    (tmp_path / "COVER-PLAN.json").write_text(json.dumps(plan), encoding="utf-8")
    if camera_plan is not None:
        (tmp_path / "CAMERA-PLAN.md").write_text(camera_plan, encoding="utf-8")
    return tmp_path


RULE1 = {"world": "rule1", "tIn": 189.34, "tOut": 210.75, "plan": "CAMERA-PLAN.md, section B"}
FIX = {"world": "fix", "tIn": 620.05, "tOut": 634.3, "plan": "CAMERA-PLAN.md, section C"}


def test_a_video_with_no_board_passage_needs_no_camera_plan(tmp_path: Path) -> None:
    assert ld.camera_plan_fails(project(tmp_path, None, None)) == []
    assert ld.camera_plan_fails(project(tmp_path, [], None)) == []


def test_board_passages_without_a_camera_plan_fail(tmp_path: Path) -> None:
    fails = ld.camera_plan_fails(project(tmp_path, [RULE1, FIX], None))
    assert len(fails) == 1 and fails[0].startswith("MISSING CAMERA-PLAN.md") and "2 board passage(s)" in fails[0]


def test_every_passage_needs_its_own_section(tmp_path: Path) -> None:
    plan = "# camera plans\n\n## B · rule 1, one check command\n\n| # | Draft |\n"
    fails = ld.camera_plan_fails(project(tmp_path, [RULE1, FIX], plan))
    assert len(fails) == 1 and "'fix'" in fails[0]


def test_a_section_name_is_matched_whole(tmp_path: Path) -> None:
    # "C" must not be satisfied by a heading that merely starts with the letter c ("CH2 ...")
    plan = "## CH2 · the restaurant\n\n## B · rule 1\n"
    assert len(ld.camera_plan_fails(project(tmp_path, [RULE1, FIX], plan))) == 1
    plan += "\n## C · CH6, the correction\n"
    assert ld.camera_plan_fails(project(tmp_path, [RULE1, FIX], plan)) == []


def test_a_passage_may_name_two_sections_and_a_remark(tmp_path: Path) -> None:
    rows = [{"world": "ch2", "tIn": 43.83, "tOut": 136.267, "plan": "CAMERA-PLAN.md, section CH2 and A"},
            {"world": "rule1", "tIn": 255.48, "tOut": 258.3, "plan": "CAMERA-PLAN.md, section B (the glance back)"}]
    plan = "## CH2 · the restaurant\n\n## B · rule 1\n"
    assert ld.camera_plan_fails(project(tmp_path, rows, plan)) == []
