"""Tests for board_gate.py: which seconds of a draft are a board, and what the gate says about them.

No video is read: the motion reader is passed in, so the tests hand in a stand-in.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_board_gate.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import board_gate as bg  # noqa: E402

# kitchen, 2026-12-20: hands and eyes with his face in the middle, and the CH2 world that ends on a chapter card
HANDS = {"world": "hands", "tIn": 568.0, "tOut": 599.75}
CH2 = {"world": "ch2", "tIn": 43.83, "tOut": 136.267}
GLANCE = {"world": "rule1", "tIn": 255.48, "tOut": 258.3}
FACES = [[0.0, 3.433], [136.267, 140.7], [579.767, 581.8]]
PAUSES = [{"at": 33.47, "dur": 1.5}, {"at": 136.24, "dur": 1.5}, {"at": 565.395, "dur": 1.5}]


def project(tmp_path: Path, passages: list[dict[str, Any]]) -> tuple[Path, Path, Path]:
    plan = tmp_path / "COVER-PLAN.json"
    plan.write_text(json.dumps({"face_windows": FACES, "board_passages": passages}), encoding="utf-8")
    spine = tmp_path / "ALL.g.paused.mp4"
    spine.with_suffix(".json").write_text(json.dumps({"pauses": PAUSES}), encoding="utf-8")
    draft = tmp_path / "draft.mp4"
    draft.write_bytes(b"")
    return plan, draft, spine


def test_a_face_scene_splits_the_passage_in_two() -> None:
    plan = {"face_windows": FACES, "board_passages": [HANDS]}
    assert bg.stretches(plan, []) == [bg.Stretch("hands", 568.0, 579.767), bg.Stretch("hands", 581.8, 599.75)]


def test_a_card_pause_splits_it_too() -> None:
    plan = {"face_windows": [], "board_passages": [CH2]}
    assert bg.stretches(plan, [33.47, 136.24]) == [bg.Stretch("ch2", 43.83, 136.24), bg.Stretch("ch2", 136.24, 136.267)]


def test_the_window_is_on_the_drafts_own_clock() -> None:
    pauses = [(33.47, 1.5), (136.24, 1.5)]
    # after the first pause, and it ends ON the second one: that pause is not inside it
    assert bg.paused_window(bg.Stretch("ch2", 43.83, 136.24), pauses) == (45.33, 137.74)
    # a stretch that starts on a pause starts after it
    assert bg.paused_window(bg.Stretch("x", 136.24, 140.0), pauses) == (139.24, 143.0)


def test_every_stretch_is_read_without_its_edges(tmp_path: Path) -> None:
    plan, draft, spine = project(tmp_path, [HANDS])
    seen: list[tuple[float, float]] = []

    def reader(video: Path, start: float, end: float) -> tuple[bool, str]:
        seen.append((round(start, 2), round(end, 2)))
        return True, "MOTION-READ moves=9 BOARD-MOTION PASS"

    out = bg.results(plan, draft, spine, read=reader)
    # +4.5 s of pauses before it, 0.6 s left out at each end
    assert seen == [(573.1, 583.67), (586.9, 603.65)]
    assert bg.failed(out) == [] and len(out) == 2


def test_a_passage_that_does_not_move_fails(tmp_path: Path) -> None:
    plan, draft, spine = project(tmp_path, [HANDS])
    out = bg.results(plan, draft, spine, read=lambda video, start, end: (start > 580, "MOTION-READ moves=1 BOARD-MOTION FAIL"))
    assert bg.failed(out) == ["board hands 568.00-579.77"]


def test_a_short_stretch_is_reported_not_judged(tmp_path: Path) -> None:
    plan, draft, spine = project(tmp_path, [GLANCE])

    def reader(video: Path, start: float, end: float) -> tuple[bool, str]:
        raise AssertionError("a 2.8 s stretch must not be measured")

    out = bg.results(plan, draft, spine, read=reader)
    assert bg.failed(out) == [] and out["board rule1 255.48-258.30"]["line"].startswith("not judged")


def test_a_video_with_no_board_passage_has_no_result(tmp_path: Path) -> None:
    plan, draft, spine = project(tmp_path, [])
    assert bg.results(plan, draft, spine) == {}
    assert bg.results(tmp_path / "missing.json", draft, spine) == {}


def test_a_missing_draft_fails_every_passage(tmp_path: Path) -> None:
    plan, _, spine = project(tmp_path, [HANDS])
    assert len(bg.failed(bg.results(plan, None, spine))) == 2
