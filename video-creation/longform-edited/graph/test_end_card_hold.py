"""Pins longform_graph.end_hold_extra, while longform_graph.py is split into one module per stage (Mike's order D3-1, roadmap D3):
how long a video runs past its spine for an end card that is held. The build and the delivery ask it, and so do short_graph.py and
vertical_graph.py.

ffprobe is a stand-in, and the made-up project is in pytest's temp folder: pause_samples.py has both.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_end_card_hold.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import longform_graph as G  # noqa: E402
from blueprint_samples import put  # noqa: E402
from pause_samples import SPINE, Outside, film, stand_in  # noqa: E402

MEASURED = [f"length of {SPINE}"]


@pytest.fixture
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Outside:
    return stand_in(monkeypatch, tmp_path)


def hold(outside: Outside, value: object, scope: str = "ALL") -> float:
    put(outside.project, "MUSIC-PLAN.json", json.dumps({"end_card_hold": value}))
    return G.end_hold_extra(outside.project, scope)


@pytest.mark.parametrize(("value", "extra"), [
    ({"hold_until_sec": 73.25}, 3.25), ({"hold_until_sec": "73.25", "trim": False}, 3.25), ({"hold_until_sec": 60}, 0.0),
    ({"hold_until_sec": -2}, 0.0)])
def test_a_held_end_card(outside: Outside, value: object, extra: float) -> None:
    """The seconds after the spine, and none for a hold that ends before it does."""
    assert hold(outside, value) == extra
    assert outside.asked == MEASURED


@pytest.mark.parametrize("value", [
    None, {}, {"hold_until_sec": None}, {"hold_until_sec": 0}, {"hold_until_sec": 73.25, "trim": True},
    {"hold_until_sec": "the end"}, {"hold_until_sec": "the end", "trim": 1}, ["73.25"], 73.25])
def test_no_hold(outside: Outside, value: object) -> None:
    """A trimmed one ends with the last word: it only places the music. A value nobody can read is none."""
    assert hold(outside, value) == 0.0
    assert outside.asked == []


@pytest.mark.parametrize("text", [None, "", "[]", "{"])
def test_a_video_without_a_music_plan(outside: Outside, text: str | None) -> None:
    if text is not None:
        put(outside.project, "MUSIC-PLAN.json", text)
    assert G.end_hold_extra(outside.project, "ALL") == 0.0
    assert outside.asked == []


def test_the_spine_of_the_scope(outside: Outside) -> None:
    """The source spine, never the paused one. Without one, or without its length, nothing is held."""
    film(outside.project, "spine/CH1.d.desilenced.mp4", 71.0)
    film(outside.project, "spine/CH1.e.paused.mp4", 72.0)
    assert hold(outside, {"hold_until_sec": 73.25}, scope="CH1") == 2.25
    assert hold(outside, {"hold_until_sec": 73.25}, scope="CH2") == 0.0
    put(outside.project, SPINE)
    assert hold(outside, {"hold_until_sec": 73.25}) == 0.0
    assert outside.asked == ["length of spine/CH1.d.desilenced.mp4", *MEASURED]
