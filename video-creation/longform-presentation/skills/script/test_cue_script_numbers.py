"""Pins the number check of cue_script.py while it is cut into modules (Mike's order D3-1, roadmap D3): how the numbers of a
script line and of what he said are read and compared, each case as a pair of texts. It runs `cue_script.main()` on a made-up
project (fake_cue_script.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/script/test_cue_script_numbers.py
"""
from __future__ import annotations

from pathlib import Path

import pytest

from fake_cue_script import Demo, share

REST = "alpha bravo charlie delta echo foxtrot golf hotel india juliet"      # said word for word after every pair


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    return Demo(tmp_path, monkeypatch)


def compared(demo: Demo, scripted: str, heard: str) -> tuple[str, list[str], list[str]] | None:
    """The line's entry in the number check: (kind, only in the script, only in what he said). None = the numbers agree."""
    demo.script(share(f"{scripted} {REST}"))
    demo.said((1.0, f"{heard} {REST}"))
    found = demo.cues()["number_mismatches"]
    if not found:
        return None
    (m,) = found
    assert (m["n"], m["text"], m["heard"], m["tIn"]) == (4, f"{scripted} {REST}", f"{heard} {REST}", 1.0)
    return m["kind"], m["script_only"], m["heard_only"]


@pytest.mark.parametrize(("scripted", "heard"), [
    ("it cost 1,200 dollars", "it cost 1200 dollars"),
    ("about 12,345,678 coins", "about 12345678 coins"),
    ("it cost $5", "it cost 5 dollars"),
    ("up 5%", "up 5 percent"),
    ("up five percent", "up 5%"),
    ("at 0.02 dollars", "at 0 .02 dollars"),
    ("at 3.05 now", "at 3 dollars and 5 cents now"),
    ("at 3.50 now", "at 3 dollars and 50 cents now"),
    ("at 1.01 now", "at 1 dollar and 1 cent now"),
    ("two three four five six seven", "2 3 4 5 6 7"),
    ("eight nine ten eleven twelve", "8 9 10 11 12"),
    ("1 billion coins", "one billion coins"),
    ("1 million coins", "a million coins"),
    ("a few 100 dollars", "a few hundred dollars"),
    ("the 1st and the 2nd", "the 1 and the 2"),
    ("the 3rd and the 4th", "the three and the four"),
    ("170k coins", "170 thousand coins"),
    ("5m and 2bn and 3b", "5 million and 2 billion and three billion"),
    ("1 trillion coins", "1000 billion coins"),
    ("1.1 million coins", "1,100,000 coins"),                # 1100000.0000000001: near enough
    ("1.0000000001 coins", "1 coins"),
    ("5 MILLION coins", "5 million coins"),
    ("1 paid install", "one paid install"),
    ("one paid install", "1 paid install"),
    ("then 7 and 9", "then 9 and 7"),                        # in any order
    ("no number here", "none said either"),
])
def test_the_numbers_agree(demo: Demo, scripted: str, heard: str) -> None:
    assert compared(demo, scripted, heard) is None


@pytest.mark.parametrize(("scripted", "heard", "found"), [
    ("170 thousand coins", "170 million coins", ("different", ["170 thousand"], ["170 million"])),
    ("up 5%", "up 5", ("different", ["5 percent"], ["5"])),
    ("1,20 coins", "120 coins", ("different", ["1", "20"], ["120"])),
    ("3 dollars and 50 cents", "3 dollars and 5 cents", ("different", ["3.50"], ["3.05"])),
    ("thirteen coins", "13 coins", ("added", [], ["13"])),
    ("170 k coins", "170 thousand coins", ("different", ["170"], ["170 thousand"])),
    ("170kg of it", "170 thousand of it", ("different", ["170"], ["170 thousand"])),
    ("the 21st time", "the time", ("left out", ["21st"], [])),
    ("5 and 5 and 7", "5 and 7", ("left out", ["5"], [])),
    ("8 and 6 and 7", "9 and 5", ("different", ["8", "6", "7"], ["9", "5"])),
    ("1 and 1 more", "one more", ("left out", ["1"], [])),   # one "one" makes up for one 1
    ("one and one more", "1 and 1 and 1 more", ("added", [], ["1"])),
    ("the 1st install", "the one install", ("left out", ["1st"], [])),
    ("1.0 coins", "one coin", ("left out", ["1.0"], [])),
    ("1.000001 coins", "1 coins", ("different", ["1.000001"], ["1"])),
    ("200 thousand coins", "two hundred thousand coins", ("different", ["200 thousand"], ["2 hundred", "1 thousand"])),
])
def test_the_numbers_differ(demo: Demo, scripted: str, heard: str, found: tuple[str, list[str], list[str]]) -> None:
    assert compared(demo, scripted, heard) == found


def test_only_a_different_number_is_counted(demo: Demo) -> None:
    demo.script(share(f"5 coins {REST}"), share(f"6 dogs {REST}"), share(f"some cats {REST}"))
    demo.said((1.0, f"4 coins {REST}"), (10.0, f"dogs {REST}"), (20.0, f"8 cats {REST}"))
    cues = demo.cues()
    assert [m["kind"] for m in cues["number_mismatches"]] == ["different", "left out", "added"]
    assert " number_mismatches=1 " in cues["machine"]


def test_a_line_he_did_not_say_has_no_number_check(demo: Demo) -> None:
    """A pinned one has: its number is looked for in what he says in its window."""
    demo.script(share(REST), share("Nobody says 7 of them."))
    demo.said((1.0, REST), (9.0, "it is 8 today"))
    assert demo.cues()["number_mismatches"] == []
    (m,) = demo.cues("--pin", "5=8.9")["number_mismatches"]
    assert (m["script_only"], m["heard_only"], m["heard"], m["tIn"]) == (["7"], ["8"], "it is 8 today", 9.0)
