"""Tests for lint-short-spans.py: a snapped boundary keeps the words the plan gave its span (kitchen, 2026-12-20).

The kitchen short's fourth span was planned to start between "this." and "You", where the audio only dips to -36 dBFS.
The snap took the deepest point in its whole +/-1.2 s search, 0.385 s later, and the span lost "You have". Each rule
here is seen once doing its job and once leaving the case it must not touch alone. No test decodes audio: the
envelope is built by hand (200 windows a second, the tool's own rate).
Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/skills/longform-to-short/test_lint_short_spans.py"""
import importlib.util
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
HZ = 200.0
SPEECH, WEAK, CLEAN = -15.0, -36.0, -60.0
FLOOR, SEARCH = -45.0, 1.2


def load_lint() -> Any:
    spec = importlib.util.spec_from_file_location("lint_short_spans", HERE / "lint-short-spans.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = load_lint()

# "this. You have to": no pause before "You", a real trough only after "have" (the kitchen audio in small)
WORDS = [(0.60, 0.95), (1.03, 1.19), (1.19, 1.38), (1.40, 1.58)]
PLANNED = 0.99


def envelope(dips: dict[float, float], seconds: float = 3.0) -> Any:
    db = np.full(round(seconds * HZ), SPEECH, dtype=np.float32)
    for t, level in dips.items():
        db[round(t * HZ)] = level
    return db


def reach(t: float, words: list[tuple[float, float]]) -> tuple[float, float]:
    lo, hi = L.word_window(words, t)
    return max(lo, t - SEARCH), min(hi, t + SEARCH)


def test_with_no_clean_trough_the_cut_stays_between_its_two_words() -> None:
    # kitchen: the only deep point in the search is after "have"; the cut must stay before "You"
    db = envelope({1.00: WEAK, 1.385: -39.0})
    st, lvl, clean = L.snap(db, HZ, PLANNED, FLOOR, reach(PLANNED, WORDS))
    assert (round(st, 3), round(lvl, 1), clean) == (1.0, WEAK, False)


def test_a_clean_trough_past_a_word_is_out_of_reach() -> None:
    # a trough that clears the floor after "have" would drop two words: with the words it's out of reach
    db = envelope({1.00: WEAK, 1.385: CLEAN})
    assert round(L.snap(db, HZ, PLANNED, FLOOR, reach(PLANNED, WORDS))[0], 3) == 1.0
    # without the words the tool can't know: the nearest clean trough still wins (what the header warns about)
    assert round(L.snap(db, HZ, PLANNED, FLOOR, reach(PLANNED, []))[0], 3) == 1.385


def test_the_nearest_clean_trough_in_the_same_gap_still_wins() -> None:
    # the everyday case is untouched: a clean trough 20 ms away, between the same two words
    db = envelope({1.01: CLEAN, 1.385: -90.0})
    for words in (WORDS, []):
        st, lvl, clean = L.snap(db, HZ, PLANNED, FLOOR, reach(PLANNED, words))
        assert (round(st, 3), round(lvl, 1), clean) == (1.01, CLEAN, True)


def test_a_boundary_already_in_a_trough_does_not_move() -> None:
    db = envelope({PLANNED: CLEAN, 1.00: -90.0})
    assert L.snap(db, HZ, PLANNED, FLOOR, reach(PLANNED, WORDS))[0] == pytest.approx(PLANNED)


def test_without_words_the_fallback_stays_near_the_planned_time() -> None:
    # nothing clears the floor: the deepest point within NEAR wins over a deeper one 0.385 s away
    db = envelope({1.00: WEAK, 1.385: -39.0})
    st, _, clean = L.snap(db, HZ, PLANNED, FLOOR, reach(PLANNED, []))
    assert (round(st, 3), clean) == (1.0, False)
    # and a deeper point inside NEAR is taken
    db = envelope({1.00: WEAK, 1.10: -39.0})
    assert round(L.snap(db, HZ, PLANNED, FLOOR, reach(PLANNED, []))[0], 3) == 1.10


def test_word_window_runs_between_the_two_words_around_the_boundary() -> None:
    lo, hi = L.word_window(WORDS, PLANNED)
    # no deeper than PAD into "this." (it ends at 0.95) or into "You" (it starts at 1.03)
    assert (round(lo, 3), round(hi, 3)) == (round(0.95 - L.PAD, 3), round(1.03 + L.PAD, 3))
    # a short word is never crossed past its middle, however wide PAD is
    lo, hi = L.word_window([(0.60, 0.95), (1.00, 1.06)], 0.99)
    assert round(hi, 3) == 1.03
    # the window always holds the planned time, even one Whisper puts inside a word
    lo, hi = L.word_window(WORDS, 0.70)
    assert lo <= 0.70 <= hi


def test_word_window_is_open_where_there_is_no_word() -> None:
    assert L.word_window(WORDS, 0.0)[0] == -math.inf        # the file's start
    assert L.word_window(WORDS, 2.5)[1] == math.inf         # after the last word
    assert L.word_window([], 1.0) == (-math.inf, math.inf)  # no words file


def test_snap_takes_an_open_reach() -> None:
    # no word on either side and no search limit: the reach ends at the audio's own edges, no overflow
    db = envelope({1.00: WEAK, 1.385: CLEAN})
    assert round(L.snap(db, HZ, PLANNED, FLOOR, (-math.inf, math.inf))[0], 3) == 1.385


def test_load_words_reads_the_three_shapes(tmp_path: Path) -> None:
    rows = [{"word": " You", "start": 1.03, "end": 1.19}, {"word": " this.", "start": 0.6, "end": 0.95}]
    want = [(0.6, 0.95), (1.03, 1.19)]
    for name, doc in (("segments", {"segments": [{"words": rows}]}), ("words", {"words": rows}), ("list", rows)):
        p = tmp_path / f"{name}.json"
        p.write_text(json.dumps(doc), encoding="utf-8")
        assert L.load_words(p) == want


def run_main(tmp_path: Path, monkeypatch: Any, db: Any) -> tuple[int, Path]:
    plan, words, out = tmp_path / "plan.json", tmp_path / "words.json", tmp_path / "snapped.json"
    plan.write_text(json.dumps({"spans": [{"start": PLANNED, "end": 2.0, "says": "You have to"}]}), encoding="utf-8")
    words.write_text(json.dumps({"segments": [{"words": [{"start": s, "end": e} for s, e in WORDS]}]}), encoding="utf-8")

    def hand_built(_spine: Path) -> tuple[Any, float]:
        return db, HZ

    monkeypatch.setattr(L, "envelope", hand_built)
    monkeypatch.setattr(sys, "argv", ["lint-short-spans.py", str(plan), "spine.mp4", "--words", str(words),
                                      "--write-snapped", str(out)])
    return L.main(), out


def test_main_keeps_the_span_words_and_writes_the_snapped_plan(tmp_path: Path, monkeypatch: Any) -> None:
    rc, out = run_main(tmp_path, monkeypatch, envelope({1.00: WEAK, 1.385: CLEAN, 2.0: CLEAN}))
    span = json.loads(out.read_text(encoding="utf-8"))["spans"][0]
    assert (rc, span["start"], span["end"], span["says"]) == (0, 1.0, 2.0, "You have to")


def test_main_fails_a_boundary_that_is_mid_vowel(tmp_path: Path, monkeypatch: Any) -> None:
    # between "this." and "You" the audio never drops under the hard limit: the gate fails and writes no plan,
    # where the old fallback would have moved the cut to the clean trough after "have"
    rc, out = run_main(tmp_path, monkeypatch, envelope({1.385: CLEAN, 2.0: CLEAN}))
    assert (rc, out.exists()) == (1, False)
