"""Pins how clip_evals.py compares two clips (order D3-1): a clip's segments, its seconds, the seconds two clips have in
common, and which judged clip a new pick is.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/skills/clip-evals/test_clip_evals_overlap.py
"""
from __future__ import annotations

from typing import Any

import pytest

import clip_evals as ce

Segments = list[list[float]]


@pytest.mark.parametrize(("clip", "segments"), [
    (None, []), ({}, []), ({"segments": None}, []), ({"segments": []}, []),
    ({"segments": [{"start": "1.005", "end": 2.126, "why": "x"}, [3, 4, "x"], (5.5, "6")]}, [[1.0, 2.13], [3.0, 4.0], [5.5, 6.0]]),
    ({"segments": [{"start": 9, "end": 10}, {"start": 1, "end": 2}]}, [[9.0, 10.0], [1.0, 2.0]]),
    ({"segments": [{"start": 1}, {"start": None, "end": 2}, {"start": "a", "end": 2}, [1], 5, None, [7, 8]]}, [[7.0, 8.0]]),
    ({"segments": [[2, 1], [2, 2], [2, 2.001]]}, [[2.0, 2.0]]),
])
def test_a_clips_segments_as_the_plan_says_them(clip: dict[str, Any] | None, segments: Segments) -> None:
    assert ce.segs_of(clip) == segments


@pytest.mark.parametrize(("segments", "seconds"), [
    ([], 0), ([[0, 10], [5, 15]], 15), ([[10, 20], [0, 10]], 20), ([[0, 30], [5, 10], [40, 41.236]], 31.24)])
def test_seconds_that_are_there_twice_count_once(segments: Segments, seconds: float) -> None:
    given = [list(s) for s in segments]
    assert ce.seconds(segments) == seconds
    assert segments == given, "the clip's own segments were changed"


@pytest.mark.parametrize(("x", "y", "common", "score"), [
    ([[0, 60]], [[30, 90]], 30, (0.5, 30 / 90)),
    ([[0, 10]], [[10, 20]], 0, (0.0, 0.0)),
    ([], [[0, 10]], 0, (0.0, 0.0)),
    ([[0, 10], [100, 120]], [[5, 105]], 10, (10 / 30, 10 / 120)),
    ([[100, 120], [0, 10]], [[0, 4], [6, 10], [110, 111]], 9, (1.0, 9 / 30)),
    ([[0, 10], [5, 20]], [[0, 20]], 20, (1.0, 1.0)),
])
def test_what_two_clips_have_in_common(x: Segments, y: Segments, common: float, score: tuple[float, float]) -> None:
    assert (ce.overlap(x, y), ce.overlap(y, x)) == (common, common)
    assert (ce.match_score(x, y), ce.match_score(y, x)) == (score, score)


JUDGED = [{"clip_id": 1, "segments": None}, {"clip_id": 2}, {"clip_id": 3, "segments": [[100, 180]]},
          {"clip_id": 4, "segments": [[130, 150]]}, {"clip_id": 5, "segments": [[100, 180]]},
          {"clip_id": 6, "segments": [[300, 400]]}]


@pytest.mark.parametrize(("pick", "clip_id"), [
    ([[102, 178]], 3),             # the long clip, not the short one inside it; the first of two that are the same
    ([[131, 149]], 4),             # the short one
    ([[350, 450]], 6),             # exactly half
    ([[350.5, 450.5]], None),      # just under half
    ([[500, 600]], None), ([], None),
])
def test_the_judged_clip_a_pick_is(pick: Segments, clip_id: int | None) -> None:
    match = ce.best_match(pick, JUDGED)
    assert match is next((c for c in JUDGED if c["clip_id"] == clip_id), None)
