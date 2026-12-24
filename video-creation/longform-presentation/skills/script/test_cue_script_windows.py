"""Pins where each line's words and its window begin and end while cue_script.py is cut into modules (Mike's order D3-1, roadmap
D3): the words between two matched lines shared out, a start moved onto a sentence or a pause, the lead before the first word,
the cover from the first frame, the pins, the clips spliced in, and what is wrong with a window. It runs `cue_script.main()` on
a made-up project (fake_cue_script.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/script/test_cue_script_windows.py
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from fake_cue_script import CLIPS, Demo, clip, cover, face, names, share, show, windows

A, B = names("a", 8), names("b", 8)          # two lines he says word for word, a word every 0.4 s


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    return Demo(tmp_path, monkeypatch)


def heard(cues: dict[str, Any]) -> list[str]:
    return [r["heard"] for r in cues["lines"]]


# ---------------------------------------------------------------- the words between two lines


@pytest.mark.parametrize(("tail", "head", "said", "to_tail", "to_head"), [
    (2, 2, 0, 0, 0),
    (0, 0, 3, 0, 0),            # both lines were said whole: the words between belong to neither
    (2, 2, 1, 0, 1),            # half a word each: the half goes to the even side, 0
    (2, 2, 3, 2, 1),            # one and a half: 2
    (3, 3, 5, 2, 3),            # two and a half: 2
    (1, 3, 2, 0, 2),
    (0, 2, 1, 0, 1),
    (2, 0, 1, 1, 0),
    (2, 1, 3, 2, 1),
    (2, 2, 5, 2, 2),            # more words than the two lines miss: the one left in the middle belongs to neither
])
def test_the_words_between_are_shared_by_what_each_line_misses(demo: Demo, tail: int, head: int, said: int, to_tail: int, to_head: int) -> None:
    """Line 4 misses `tail` words at its end, line 5 misses `head` at its start, and he said `said` others between them."""
    demo.script(share(f"{A} {names('x', tail)}"), share(f"{names('y', head)} {B}"))
    between = names("q", said).split()
    demo.said((1.0, " ".join([A, *between, B])))
    assert heard(demo.cues()) == [" ".join([A, *between[:to_tail]]), " ".join([*between[said - to_head:], B])]


def paused(*pauses: tuple[str, float]) -> list[dict[str, Any]]:
    """A, q0 to q3, B without a stop, a word every 0.4 s, with a longer pause before some of them."""
    at, words = 1.0, list[dict[str, Any]]()
    for word in [*A.split(), *names("q", 4).split(), *B.split()]:
        name = word.strip(".")
        at += dict(pauses).get(name, 0.1)
        words.append({"word": f" {word}", "start": round(at, 3), "end": round(at + 0.3, 3)})
        at += 0.3
    return words


@pytest.mark.parametrize(("pauses", "sentence_ends", "first"), [
    ((), (), "q2"),                                          # no pause: the two words line 5 misses
    ((("q3", 0.16),), (), "q3"),                             # onto the pause, when it is one
    ((("q3", 0.14),), (), "q2"),
    ((("q0", 0.6),), (), "q0"),                              # up to two words further back
    ((("q1", 0.3), ("b0", 0.4)), (), "b0"),                  # the widest one
    ((("q1", 0.3),), ("q2",), "q3"),                         # a new sentence counts for 0.25 s more
    ((("q1", 0.4),), ("q2",), "q1"),
    ((), ("q0",), "q1"),                                     # and needs no pause of its own
    ((("q1", 0.3), ("q3", 0.3)), (), "q1"),                  # the first of two alike
])
def test_a_start_moves_onto_a_sentence_or_the_widest_pause(demo: Demo, pauses: tuple[tuple[str, float], ...], sentence_ends: tuple[str, ...],
                                                           first: str) -> None:
    demo.script(share(A), share(f"{names('y', 2)} {B}"))
    words = paused(*pauses)
    for w in words:
        w["word"] += "." if w["word"].strip() in sentence_ends else ""
    demo.words(words)
    assert heard(demo.cues())[1].split()[0].strip(".") == first


@pytest.mark.parametrize("mark", ["?", "!", ". "])
def test_a_sentence_ends_with_its_mark(demo: Demo, mark: str) -> None:
    demo.script(share(A), share(f"{names('y', 2)} {B}"))
    words = paused(("q1", 0.3))
    words[10]["word"] += mark                                # q2
    demo.words(words)
    assert heard(demo.cues())[1].startswith("q3 ")


def test_a_start_that_moves_back_ends_the_line_before_sooner(demo: Demo) -> None:
    """Line 4 would get q0 and q1, line 5 q2 and q3; the pause before q1 gives line 5 three of them."""
    demo.script(share(f"{A} {names('x', 2)}"), share(f"{names('y', 2)} {B}"))
    demo.words(paused(("q1", 0.5)))
    assert heard(demo.cues()) == [f"{A} q0", f"q1 q2 q3 {B}"]


def test_a_start_never_moves_into_the_middle_of_a_word(demo: Demo) -> None:
    """The word before B counts as four; the pause before it is wider than the one before B, but only its last three are near."""
    demo.script(share(A), share(f"y0 {B}"))
    demo.said((1.0, f"{A}"), (4.7, "one-two-three-four"), (5.3, B))
    assert heard(demo.cues()) == [A, B]


def test_the_first_line_may_start_at_the_first_word(demo: Demo) -> None:
    demo.script(share(f"{names('y', 2)} {B}"))
    demo.said((1.0, f"{names('q', 2)} {B}"))
    assert heard(demo.cues()) == [f"q0 q1 {B}"]


def test_the_last_line_takes_the_words_it_misses_and_no_more(demo: Demo) -> None:
    demo.script(share(f"{A} {names('x', 2)}"))
    demo.said((1.0, f"{A} q0 q1 q2"))
    assert heard(demo.cues()) == [f"{A} q0 q1"]
    demo.said((1.0, f"{A} q0"))
    assert heard(demo.cues()) == [f"{A} q0"]


# ---------------------------------------------------------------- the start of a window


def test_a_window_starts_in_the_pause_before_its_first_word(demo: Demo) -> None:
    """0.3 s before the word, never before the word before it has ended, and at the word itself when the two overlap."""
    demo.script(*[share(names(x, 4)) for x in "abcd"])
    demo.said((0.2, names("a", 4)), (3.0, names("b", 4)), (4.6, names("c", 4)), (6.0, names("d", 4)))
    cues = demo.cues()
    assert windows(cues) == {4: (0.0, 2.7), 5: (2.7, 4.5), 6: (4.5, 6.0), 7: (6.0, 7.85)}
    assert [(r["said_in"], r["said_out"]) for r in cues["lines"]] == [(0.2, 1.7), (3.0, 4.5), (4.6, 6.1), (6.0, 7.5)]


def test_times_are_kept_to_the_millisecond(demo: Demo) -> None:
    demo.script(share("one two"), share("three four"))
    demo.words([{"word": w, "start": s, "end": s + 0.30003} for w, s in ((" one", 1.00049), (" two", 1.5), (" three", 4.123456), (" four", 4.6))])
    row = demo.cues()["lines"][0]
    assert (row["tIn"], row["tOut"], row["said_in"], row["said_out"]) == (0.7, 3.823, 1.0, 1.8)


def test_a_word_before_zero(demo: Demo) -> None:
    demo.script(share("one two"))
    demo.words([{"word": " one", "start": -0.2, "end": 0.1}, {"word": " two", "start": 0.3, "end": 0.6}])
    assert windows(demo.cues()) == {4: (0.0, 0.95)}


@pytest.mark.parametrize(("before", "line", "t"), [
    ("um so", cover("The card says it all."), 0.0),
    ("well um so", cover("The card says it all."), 4.7),
    ("um so", share("The card says it all."), 4.7),
])
def test_a_video_that_opens_on_a_cover_is_covered_from_its_first_frame(demo: Demo, before: str, line: str, t: float) -> None:
    demo.script(line, *([show("map")] if "COVER" in line else []))
    demo.said((1.0, before), (5.0, "The card says it all."))
    assert windows(demo.cues())[4][0] == t


def test_the_opening_cover_is_the_first_line_he_said(demo: Demo) -> None:
    demo.script(share("Nobody ever says these words."), cover("The card says it all."), cover("The card says one more."), show("map"))
    demo.said((5.0, "The card says it all."), (9.0, "The card says one more."))
    assert windows(demo.cues()) == {5: (0.0, 8.7), 6: (8.7, 11.25)}


# ---------------------------------------------------------------- the pins


def three(demo: Demo) -> None:
    """Three lines, the middle one not said; eight other words are, in its place."""
    demo.script(share(A), share("Nobody ever says these words."), share(B))
    demo.said((1.0, A), (6.0, "He puts it in a quite different way."), (12.0, B))


def test_a_line_he_said_in_other_words_gets_its_window_from_a_pin(demo: Demo) -> None:
    """What he says in it = every word that starts from 0.05 s before the window to the next one's start."""
    three(demo)
    assert [r["status"] for r in demo.cues()["lines"]] == ["KEPT", "MISSING", "KEPT"]
    for pin, words, said in ((5.8, "He puts it in a quite different way.", (6.0, 9.1)), (6.05, "He puts it in a quite different way.", (6.0, 9.1)),
                             (6.06, "puts it in a quite different way.", (6.4, 9.1)), (9.0, "", (9.0, 9.0))):
        row = demo.cues("--pin", f"5={pin}")["lines"][1]
        assert (row["status"], row["score"], row["heard"]) == ("PINNED", 0.0, words)
        assert (row["tIn"], row["tOut"], row["said_in"], row["said_out"]) == (pin, 11.7, *said)
    row = demo.cues("--pin", "5=5.8", "--pin", "6=8.4")["lines"][1]
    assert (row["heard"], row["said_out"]) == ("He puts it in a quite", 8.3)


def test_a_pin_out_of_order_is_a_fail(demo: Demo) -> None:
    """The windows follow the script's order, not the clock."""
    three(demo)
    assert demo.cues("--pin", "4=12.5", "--pin", "6=11.7")["problems"] == ["windows not monotonic at script lines 4 -> 6 (12.5 -> 11.7)"]
    assert demo.main("--pin", "5=11.7") == 1                 # the same second is no order either
    assert [x for x in demo.printed if "FAIL  " in x] == ["  FAIL  windows not monotonic at script lines 4 -> 5 (12.5 -> 11.7)",
                                                         "  FAIL  windows not monotonic at script lines 5 -> 6 (11.7 -> 11.7)"]


def test_the_problems_come_in_order(demo: Demo) -> None:
    """The windows, the last window, then the covers he did not say; --allow-missing drops the last."""
    demo.script(cover("Nobody ever says these words."), show("map"), share(A), share(B), cover("Nor does he say a thing of this."), show("map"))
    demo.said((1.0, A), (6.0, B))
    found = ["windows not monotonic at script lines 6 -> 7 (20.0 -> 15.5)",
             "the last line's window is empty (15.5 -> 9.45)",
             "2 `[COVER]` line(s) were not said and have no window (script lines 4, 8): read them in CUE-REPORT.md; if Mike dropped them on "
             "purpose re-run with --allow-missing, otherwise fix the script line or the transcript match"]
    assert demo.cues("--pin", "6=20", "--pin", "7=15.5")["problems"] == found
    assert [x for x in demo.printed if "FAIL  " in x] == [f"  FAIL  {p}" for p in found]
    assert demo.section("5")[-3:] == [f"- **FAIL:** {p}" for p in found]
    assert demo.cues("--allow-missing")["problems"] == found[:2]


def test_a_script_he_said_nothing_of(demo: Demo) -> None:
    demo.script(share("Nobody ever says these words."), cover("Nor does he say a thing of this."), show("map"))
    demo.said((1.0, A))
    assert demo.main("--allow-missing") == 0
    assert demo.printed[:2] == ["  MISSING script line 4 (SCREENSHARE): Nobody ever says these words.",
                                "  MISSING script line 5 (COVER): Nor does he say a thing of this."]
    assert demo.printed[-1] == "SCRIPT-CUE PASS lines=2 kept=0 changed=0 missing=2 adlibs=0 number_mismatches=0 runs=0 faces=0"


def test_a_long_missing_line_is_printed_short(demo: Demo) -> None:
    demo.script(share(A), share("word " * 30))
    demo.said((1.0, A))
    demo.main()
    assert demo.printed[0] == "  MISSING script line 5 (SCREENSHARE): " + ("word " * 16)


# ---------------------------------------------------------------- the clips spliced in


def test_the_line_before_the_clips_ends_and_the_line_after_starts_there(demo: Demo) -> None:
    """The clips are the spine's own picture: no line's window runs over them, and that is no hole."""
    demo.script(share(A), CLIPS, share(B))
    demo.said((1.0, A), (10.0, B))
    demo.inserts(clip(4.33333, 5.50004, after=4, line=5))
    cues = demo.cues("--pin", "4=0.5", "--pin", "6=9.9")     # the clips win over a pin
    assert windows(cues) == {4: (0.5, 4.333), 6: (9.833, 13.45)}
    assert cues["problems"] == []


def test_the_line_after_the_clips_is_the_next_one_he_said(demo: Demo) -> None:
    demo.script(share(A), CLIPS, share("Nobody ever says these words."), share(B))
    demo.said((1.0, A), (10.0, B))
    demo.inserts(clip(4.3, 5.5, after=4, line=5))
    assert windows(demo.cues()) == {4: (0.7, 4.3), 7: (9.8, 13.45)}


def test_clips_after_a_line_he_did_not_say_leave_a_hole_nobody_checks(demo: Demo) -> None:
    """Line 4 is the last one with a window before the clips, and only the set-up line's own window ends at them."""
    demo.script(share(A), share("Nobody ever says these words."), CLIPS, share(B))
    demo.said((1.0, A), (10.0, B))
    demo.inserts(clip(4.3, 5.5, after=5, line=6))
    cues = demo.cues()
    assert (windows(cues), cues["problems"]) == ({4: (0.7, 9.8), 7: (9.8, 13.45)}, [])


def test_clips_after_the_last_line(demo: Demo) -> None:
    demo.script(share(A), share(B), CLIPS)
    demo.said((1.0, A), (6.0, B))
    demo.inserts(clip(9.3, 5.5, after=5, line=6))
    assert windows(demo.cues()) == {4: (0.7, 5.7), 5: (5.7, 9.3)}


def test_two_montages(demo: Demo) -> None:
    demo.script(share(A), CLIPS, share(B), CLIPS, face(names("c", 8)))
    demo.said((1.0, A), (10.0, B), (20.0, names("c", 8)))
    demo.inserts(clip(4.3, 5.0, after=4, line=5), clip(13.3, 6.5, after=6, line=7))
    demo.outside.length = "24\n"
    cues = demo.cues("--spine", str(demo.spine))
    assert windows(cues) == {4: (0.7, 4.3), 6: (9.3, 13.3), 8: (19.8, 24.0)}
    assert demo.section("5c") == [
        "- CLIP-MONTAGE: 2 clip(s), 0:04.30 to 0:09.30 (5.00 s), after script line 4; no cover plays over them",
        "- CLIP-MONTAGE: 2 clip(s), 0:13.30 to 0:19.80 (6.50 s), after script line 6; no cover plays over them"]
    assert not [x for x in demo.printed if "monotonic" in x]


def test_clips_that_leave_the_line_before_no_room(demo: Demo) -> None:
    demo.script(share(A), CLIPS, share(B))
    demo.said((1.0, A), (10.0, B))
    demo.inserts(clip(0.2, 0.3, after=4, line=5))
    assert demo.cues()["problems"] == ["windows not monotonic at script lines 4 -> 6 (0.7 -> 0.5)"]


def test_a_hole_between_two_windows_is_a_fail(demo: Demo) -> None:
    """The clips end the window of a line that is not the one before them."""
    demo.script(share(A), share(B), CLIPS, share(names("c", 8)))
    demo.said((1.0, A), (6.0, B), (20.0, names("c", 8)))
    demo.inserts(clip(4.3, 5.0, after=4, line=6))
    assert demo.cues()["problems"] == ["windows not monotonic at script lines 4 -> 5 (0.7 -> 5.7)"]


@pytest.mark.parametrize("gone", ["after_line", "line", "at", "dur"])
def test_a_clip_with_a_key_missing_stops_it(demo: Demo, gone: str) -> None:
    demo.script(share(A), CLIPS, share(B))
    demo.said((1.0, A), (10.0, B))
    entry = clip(4.3, 5.5, after=4, line=5)
    del entry[gone]
    demo.inserts(entry)
    with pytest.raises(KeyError, match=gone):
        demo.main()
    assert not (demo.overlays / "cues.json").exists()


def test_a_clip_without_its_files_stops_the_report_only(demo: Demo) -> None:
    """cues.json is written before the report is."""
    demo.script(share(A), CLIPS, share(B))
    demo.said((1.0, A), (10.0, B))
    entry = clip(4.3, 5.5, after=4, line=5)
    del entry["clips"]
    demo.inserts(entry)
    with pytest.raises(KeyError, match="clips"):
        demo.main()
    assert sorted(p.name for p in demo.overlays.iterdir()) == ["cues.json", "inserts.json"]
