"""Pins how cue_script.py lines the script up with the transcript while it is cut into modules (Mike's order D3-1, roadmap D3):
the match's two score limits, the stray matches it leaves out, the ad-libs, and `load_words` and `align` as
../clip-insert/clip_insert.py calls them. The rest runs `cue_script.main()` on a made-up project (fake_cue_script.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/script/test_cue_script_match.py
"""
from __future__ import annotations

import importlib
import json
from pathlib import Path
from typing import Any

import pytest

import cue_script
import script_common
from fake_cue_script import CLIPS, HEAD, Demo, cover, names, share, show
from presentation_script_types import Word

A, B = names("a", 8), names("b", 8)          # two lines he says word for word, a word every 0.4 s


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    return Demo(tmp_path, monkeypatch)


def statuses(cues: dict[str, Any]) -> list[tuple[str, float]]:
    return [(r["status"], r["score"]) for r in cues["lines"]]


# ---------------------------------------------------------------- the score


@pytest.mark.parametrize(("said", "of", "status"), [
    (17, 20, ("KEPT", 0.85)), (16, 20, ("CHANGED", 0.8)), (17, 50, ("CHANGED", 0.34)), (1, 3, ("MISSING", 0.0)), (0, 3, ("MISSING", 0.0)),
])
def test_kept_changed_or_missing(demo: Demo, said: int, of: int, status: tuple[str, float]) -> None:
    """The share of the line's words he said: KEPT from 0.85, CHANGED from 0.34, MISSING under it."""
    demo.script(share(names("w", of)))
    demo.said((1.0, f"{names('w', said)} {names('q', 4)}"))
    assert statuses(demo.cues()) == [status]


def test_words_are_compared_without_their_case_and_marks(demo: Demo) -> None:
    demo.script(share("It’s 5% of the café, AND that's R&D."))
    demo.said((1.0, "it's 5 percent of the caf and THAT’S r and d"))
    assert statuses(demo.cues()) == [("KEPT", 1.0)]


def test_a_line_with_no_word_to_compare_is_missing(demo: Demo) -> None:
    demo.script(share(A), share("..."), share(B))
    demo.said((1.0, A), (6.0, B))
    assert statuses(demo.cues()) == [("KEPT", 1.0), ("MISSING", 0.0), ("KEPT", 1.0)]


def test_a_common_word_counts_in_a_long_transcript(demo: Demo) -> None:
    """difflib would drop a word that comes often once the transcript is 200 words long: it is told not to."""
    demo.script(share("so we buy the dip"))
    demo.said((1.0, f"{names('p', 150)} so we buy the dip {' '.join(f'so {x} we {x}x buy {x}y the {x}z dip' for x in names('r', 12).split())}"))
    assert statuses(demo.cues()) == [("KEPT", 1.0)]


def test_the_lines_match_in_the_scripts_order_only(demo: Demo) -> None:
    demo.script(share(f"{A} a8 a9"), share(B))
    demo.said((1.0, B), (6.0, f"{A} a8 a9"))
    assert statuses(demo.cues()) == [("KEPT", 1.0), ("MISSING", 0.0)]


# ---------------------------------------------------------------- the stray matches


@pytest.mark.parametrize(("missed", "between", "score", "ends"), [
    (0, 10, 0.6, "w5"),         # 1 word further in the script, 11 in what he said: still the same stretch
    (0, 11, 0.4, "q5"),         # 12: a stretch of its own; the longer one counts, with the 6 words it misses at its end
    (1, 13, 0.6, "w6"),         # 2 words further in the script: 14 are still the same stretch
    (1, 14, 0.4, "q5"),
])
def test_a_far_match_starts_a_stretch_of_its_own(demo: Demo, missed: int, between: int, score: float, ends: str) -> None:
    demo.script(share(names("w", 10)))
    demo.said((1.0, f"w0 w1 w2 w3 {names('q', between)} w{4 + missed} w{5 + missed}"))
    row = demo.cues()["lines"][0]
    assert (row["score"], row["heard"].split()[0], row["heard"].split()[-1]) == (score, "w0", ends)


def test_the_longest_stretch_counts(demo: Demo) -> None:
    demo.script(share(names("w", 10)))
    demo.said((1.0, f"w0 w1 w2 {names('q', 20)} w3 w4 w5 w6 w7 w8 w9"))
    row = demo.cues()["lines"][0]
    assert (row["score"], row["heard"]) == (0.7, "q17 q18 q19 w3 w4 w5 w6 w7 w8 w9")


def test_the_first_of_two_stretches_as_long(demo: Demo) -> None:
    demo.script(share(A))
    demo.said((1.0, f"a0 a1 a2 a3 {names('q', 20)} a4 a5 a6 a7"))
    row = demo.cues()["lines"][0]
    assert (row["score"], row["heard"]) == (0.5, "a0 a1 a2 a3 q0 q1 q2 q3")


# ---------------------------------------------------------------- the ad-libs


def adlibs(demo: Demo, *phrases: str) -> list[tuple[int | None, str]]:
    """What is reported when he says these around the two lines A and B: (after which script line, what he said)."""
    demo.script(share(A), share(B))
    demo.said((1.0, " ".join(phrases)))
    return [(a["after_line"], a["text"]) for a in demo.cues()["adlibs"]]


def test_an_ad_lib_is_four_words_or_more(demo: Demo) -> None:
    three, four = "um so yeah", "um so yeah okay"
    assert adlibs(demo, three, A, three, B, three) == []
    assert adlibs(demo, four, A, four, B, four) == [(None, four), (4, four), (5, four)]


def test_one_word_that_counts_as_four_is_no_ad_lib(demo: Demo) -> None:
    assert adlibs(demo, A, "state-of-the-art", B, "one - and - done -") == []
    assert adlibs(demo, A, "one-two is three four") == [(4, "one-two is three four")]


def test_what_an_ad_lib_says_and_when(demo: Demo) -> None:
    demo.script(share(A), cover(B), show("price.high"))
    demo.said((1.0, A), (5.12, "that one is mine"), (9.0, B), (13.0, "and it stays here"))
    assert demo.cues()["adlibs"] == [
        {"after_line": 4, "tIn": 5.12, "tOut": 6.62, "text": "that one is mine", "scene": "screen share, as filmed"},
        {"after_line": 5, "tIn": 13.0, "tOut": 14.5, "text": "and it stays here", "scene": "stays on price.high"}]


def test_the_words_a_line_misses_are_no_ad_lib(demo: Demo) -> None:
    """Line 4 misses 4 words at its end: the 4 others he says there are its own, reworded."""
    demo.script(share(f"{A} {names('x', 4)}"), share(B))
    demo.said((1.0, f"{A} {names('q', 4)}"), (8.0, B))
    assert demo.cues()["adlibs"] == []


# ---------------------------------------------------------------- what clip_insert.py takes from it


def test_load_words_as_clip_insert_calls_it(tmp_path: Path) -> None:
    words = [{"word": " Two", "start": 1, "end": "1.5"}, {"word": " "}, {"text": "months ", "start": 1.5, "end": 2.0}]
    expected = [{"start": 1.0, "end": 1.5, "raw": " Two"}, {"start": 1.5, "end": 2.0, "raw": "months "}]
    for name, data in (("dict.json", {"segments": [{"words": words[:1]}, {}, {"words": words[1:]}]}), ("list.json", [{"words": words}])):
        path = tmp_path / name
        path.write_text(json.dumps(data), encoding="utf-8")
        assert cue_script.load_words(path) == expected
        assert cue_script.load_words(str(path)) == expected


def test_align_as_clip_insert_calls_it() -> None:
    """Per line the match, or None; and every transcript token with the number of its word."""
    lines = script_common.parse(HEAD + "\n".join([share("one two 3% four five"), share("never said at all"), share("a b c d")]) + "\n")["lines"]
    words: list[Word] = [{"start": float(i), "end": i + 0.5, "raw": raw}
                         for i, raw in enumerate([" Um,", " two", " 3%", " —", " five.", " B-c", " x"])]
    hits, tokens = cue_script.align(lines, words)
    assert tokens == [("um", 0), ("two", 1), ("3", 2), ("percent", 2), ("five", 4), ("b", 5), ("c", 5), ("x", 6)]
    assert hits == [{"si_f": 1, "ti_f": 1, "si_l": 5, "ti_l": 4, "score": 4 / 6, "k_head": 1, "k_tail": 0}, None,
                    {"si_f": 11, "ti_f": 5, "si_l": 12, "ti_l": 6, "score": 0.5, "k_head": 1, "k_tail": 1}]


def test_clip_insert_finds_its_splice_through_it(demo: Demo) -> None:
    """The set-up line's last word, the next word, and the words before the splice, from the real clip_insert.py."""
    demo.monkeypatch.syspath_prepend(str(Path(cue_script.__file__).resolve().parents[1] / "clip-insert"))
    clip_insert = importlib.import_module("clip_insert")
    demo.script(share(f"{A} {names('x', 1)}"), CLIPS, share(B))
    demo.said((1.0, f"{A} q0"), (6.0, B))
    parsed = script_common.parse(demo.script_path.read_text(encoding="utf-8"))
    assert clip_insert.splice_point(parsed, demo.words_path, parsed["inserts"][0]) == (4.5, 6.0, "a3 a4 a5 a6 a7 q0")
