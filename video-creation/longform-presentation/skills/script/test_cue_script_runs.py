"""Pins the cover runs of cues.json while cue_script.py is cut into modules (Mike's order D3-1, roadmap D3): which lines make a
run, which share one card window, a card's kind, and the flags for a scene or a card that is up too short. It runs
`cue_script.main()` on a made-up project (fake_cue_script.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/script/test_cue_script_runs.py
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from fake_cue_script import CARDS, CLIPS, Demo, clip, cover, face, names, share, show


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    return Demo(tmp_path, monkeypatch)


def say(demo: Demo, *starts: float) -> None:
    """One line of three words from each start on: a0 a1 a2, b0 b1 b2, ..."""
    demo.said(*[(at, names(letter, 3)) for at, letter in zip(starts, "abcdefghij")])


def line(letter: str) -> str:
    return names(letter, 3)


def runs(cues: dict[str, Any]) -> list[tuple[str, list[int], list[tuple[Any, ...]]]]:
    """Each run: its id, its lines, and its card windows (card, state, lines)."""
    return [(r["id"], r["lines"], [(s["card"], s["state"], s["lines"]) for s in r["segments"]]) for r in cues["runs"]]


# ---------------------------------------------------------------- the runs


def test_the_lines_on_one_card_and_state_share_a_window(demo: Demo) -> None:
    """A new state is a new window, and so is a card that comes back."""
    demo.script(cover(line("a")), cover(line("b")), show("price.low"), cover(line("c")), show("price.low"), cover(line("d")), show("price.high"),
                cover(line("e")), show("price"), cover(line("f")), show("map"), cover(line("g")), show("price"))
    say(demo, 2, 5, 8, 11, 14, 17, 20)
    cues = demo.cues()
    assert runs(cues) == [("run-01", [4, 5, 7, 9, 11, 13, 15],
                           [("price", "low", [4, 5, 7]), ("price", "high", [9]), ("price", None, [11]), ("map", None, [13]), ("price", None, [15])])]
    assert (cues["runs"][0]["tIn"], cues["runs"][0]["tOut"]) == (0.0, 21.45)
    assert [(s["tIn"], s["tOut"]) for s in cues["runs"][0]["segments"]] == [(0.0, 10.7), (10.7, 13.7), (13.7, 16.7), (16.7, 19.7), (19.7, 21.45)]


def test_a_run_ends_at_a_scene_of_his_and_at_the_clips(demo: Demo) -> None:
    demo.script(cover(line("a")), show("map"), share(line("b")), cover(line("c")), show("map"), CLIPS, cover(line("d")), show("map"),
                face(line("e")), cover(line("f")), show("map"))
    say(demo, 2, 5, 8, 20, 23, 26)
    demo.inserts(clip(9.5, 10.0, after=7, line=9))
    demo.outside.faces = [(22.5, 25.0)]
    demo.outside.length = "27.45"
    cues = demo.cues("--spine", str(demo.spine))
    assert runs(cues) == [("run-01", [4], [("map", None, [4])]), ("run-02", [7], [("map", None, [7])]),
                          ("run-03", [10], [("map", None, [10])]), ("run-04", [13], [("map", None, [13])])]
    assert [(r["tIn"], r["tOut"]) for r in cues["runs"]] == [(0.0, 4.7), (7.7, 9.5), (19.5, 22.7), (25.7, 27.45)]


def test_a_line_he_did_not_say_does_not_end_a_run(demo: Demo) -> None:
    """Neither one of the cards nor one of his own scenes."""
    demo.script(cover(line("a")), show("map"), share("nobody says this"), cover("nor will anybody say that"), show("flow"), cover(line("b")), show("map"))
    say(demo, 2, 5)
    assert runs(demo.cues("--allow-missing")) == [("run-01", [4, 9], [("map", None, [4, 9])])]


def test_a_cards_kind_comes_from_the_table(demo: Demo) -> None:
    """A card the table doesn't have counts as a card."""
    demo.script(cover(line("a")), show("flow"), cover(line("b")), show("map"), cover(line("c")), show("nowhere.lit"))
    say(demo, 2, 5, 8)
    cues = demo.cues()
    assert [s["kind"] for s in cues["runs"][0]["segments"]] == ["animated-chart", "chart-still", "card"]
    assert demo.section("6")[2:] == ["| run-01 | 0:00.00 | 0:09.45 | 9.4 s | flow (4.7 s) > map (3.0 s) > nowhere.lit (1.7 s) |"]


def test_the_cards_as_the_table_has_them(demo: Demo) -> None:
    demo.script(share(line("a")), cards=CARDS + "| x | | | | |\n")
    say(demo, 2)
    assert demo.cues()["cards"] == {"price": {"kind": "card", "states": ["low", "high"]}, "flow": {"kind": "animated-chart", "states": []},
                                    "map": {"kind": "chart-still", "states": []}, "x": {"kind": "", "states": []}}


# ---------------------------------------------------------------- too short


def short_scene(n: int, tag: str, seconds: str) -> str:
    return (f"script line {n}: a `[{tag}]` scene of {seconds} s between covers (the covers fade out and straight back in; consider "
            "making it a cover line)")


def test_a_scene_of_his_under_a_second_and_a_half(demo: Demo) -> None:
    demo.script(share(line("a")), face(line("b")), share(line("c")), share(line("d")))
    say(demo, 1, 3, 5, 7)
    demo.outside.faces = [(2.0, 6.0)]
    options = ("--spine", str(demo.spine), "--pin", "4=1.0", "--pin", "5=2.5", "--pin", "6=3.99", "--pin", "7=5.49")
    assert demo.cues(*options)["flags"] == [short_scene(5, "FACE", "1.49")]


def test_a_card_under_a_second(demo: Demo) -> None:
    """Counted per card window, not per line: two short lines on one card are long enough together."""
    demo.script(cover(line("a")), show("map"), cover(line("b")), show("price.low"), cover(line("c")), cover(line("d")), show("price.high"),
                share(line("e")), cover(line("f")), show("flow"))
    say(demo, 1, 3, 5, 7, 9, 11)
    pins = [f"--pin={n}={t}" for n, t in ((4, 0.5), (6, 1.5), (8, 2.49), (9, 3.0), (11, 3.6), (12, 4.6))]
    assert demo.cues(*pins)["flags"] == [short_scene(11, "SCREENSHARE", "1.00"), "run-01: card price.low is up for only 0.99 s (script line 6)"]


def test_the_scenes_are_flagged_before_the_cards(demo: Demo) -> None:
    demo.script(cover(line("a")), show("map"), share(line("b")), cover(line("c")), show("price.low"), share(line("d")))
    say(demo, 1, 3, 5, 7)
    demo.outside.length = "4.0"
    pins = [f"--pin={n}={t}" for n, t in ((4, 0.5), (6, 1.0), (7, 2.0), (9, 2.75))]
    flags = [short_scene(6, "SCREENSHARE", "1.00"), short_scene(9, "SCREENSHARE", "1.25"), "run-01: card map is up for only 0.50 s (script line 4)",
             "run-02: card price.low is up for only 0.75 s (script line 7)"]
    assert demo.cues("--spine", str(demo.spine), *pins)["flags"] == flags
    assert demo.section("5") == [f"- {f}" for f in flags]
