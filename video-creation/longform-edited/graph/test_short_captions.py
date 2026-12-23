"""Tests for short_captions.py: the short lane's caption word picking and grouping (solana short, 2026-12-14).

Each rule is seen once doing its job and once leaving the case it must not touch alone. The last test runs the real
build_captions.py on two spans and proves no group crosses the seam and the cut line's tail is gone.
Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_short_captions.py"""
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import short_captions as SC  # noqa: E402

BUILDER = Path(__file__).resolve().parents[2] / "skills" / "captions" / "build_captions.py"


def w(word: str, s: float, e: float) -> dict[str, Any]:
    return {"word": " " + word, "start": s, "end": e}


def texts(ws: list[dict[str, Any]]) -> list[str]:
    return [str(x["word"]).strip() for x in ws]


def test_cut_sentence_tail_at_the_in_point_is_dropped() -> None:
    # solana: 'it.' 4.92-5.10 straddles span 2's in-point 5.00 (midpoint 5.01) and is never heard
    assert texts(SC.words_in_span([w("it.", 4.92, 5.10), w("DTCC", 5.16, 5.54)], 5.0, 9.0)) == ["DTCC"]


def test_a_short_unpunctuated_tail_is_dropped_too() -> None:
    assert texts(SC.words_in_span([w("it", 4.92, 5.08), w("DTCC", 5.16, 5.54)], 5.0, 9.0)) == ["DTCC"]


def test_an_early_stamped_first_word_is_kept() -> None:
    # reset 2026-10-30: 'Inflation' stamped 26.30 against a span starting 26.40, a real first word
    assert texts(SC.words_in_span([w("Inflation", 26.30, 26.90), w("is", 26.90, 27.0)], 26.40, 30.0)) == ["Inflation", "is"]


def test_a_lone_mid_sentence_word_joins_the_next_group() -> None:
    kept = [(13.37, "on november", 13.91), (13.91, "12", 14.53), (15.03, "2026, it", 16.51), (16.51, "announced plans", 17.25)]
    out = SC.merge_groups(kept, [[5.33, 18.83]])
    assert [h for _, h, _ in out] == ["on november", "12 2026, it", "announced plans"]
    assert out[1] == (13.91, "12 2026, it", 16.51)


def test_a_lone_word_never_joins_across_a_caption_window() -> None:
    kept = [(13.91, "12", 14.53), (15.03, "2026, it", 16.51)]
    assert [h for _, h, _ in SC.merge_groups(kept, [[5.0, 15.0], [15.0, 20.0]])] == ["12", "2026, it"]


def test_a_lone_word_that_ends_a_sentence_stays_alone() -> None:
    kept = [(12.85, "assets.", 13.19), (13.37, "on november", 13.91)]
    assert [h for _, h, _ in SC.merge_groups(kept, [[5.0, 20.0]])] == ["assets.", "on november"]


def test_a_merge_that_breaks_the_2_4_rule_is_skipped() -> None:
    kept = [(1.0, "twelve", 1.4), (1.6, "thousand dollars", 2.4)]
    assert [h for _, h, _ in SC.merge_groups(kept, [[0.0, 5.0]])] == ["twelve", "thousand dollars"]


def test_a_flash_still_joins_the_group_before_it() -> None:
    kept = [(1.0, "the whole", 1.9), (1.9, "group.", 2.05), (2.4, "next one", 3.0)]
    assert [h for _, h, _ in SC.merge_groups(kept, [[0.0, 5.0]])] == ["the whole group.", "next one"]


def test_caption_rows_never_cross_a_span_seam(tmp_path: Path) -> None:
    words = [w("even", 3.66, 3.90), w("go", 3.90, 4.02), w("live.", 4.02, 4.30), w("it.", 4.92, 5.10),
             w("DTCC", 5.16, 5.54), w("is", 5.54, 5.70), w("the", 5.70, 5.90)]
    full = {"segments": [{"start": 3.66, "end": 5.90, "text": " ".join(texts(words)), "words": words}]}
    spans = [{"src_start": 0.0, "src_end": 5.0}, {"src_start": 5.0, "src_end": 8.0}]
    rows, wl, failed = SC.caption_rows(BUILDER, full, spans, tmp_path)
    assert failed is None
    assert rows, "no caption row was parsed from the builder's output, so the checks below would prove nothing"
    said = " | ".join(h.lower() for _, h in rows)
    assert "live" in said and "dtcc" in said, said
    assert "it." not in said.split() and " it" not in said, said
    assert not any("live" in h.lower() and "dtcc" in h.lower() for _, h in rows), said
    assert len(wl) == 6
    assert json.loads((tmp_path / "FINAL-TIME-words.span-02.json").read_text(encoding="utf-8"))["segments"][0]["words"][0]["word"] == " DTCC"


def slope() -> dict[str, Any]:
    return {"segments": [{"words": [w("It", 10.0, 10.1), w("is", 10.1, 10.2), w("in", 10.2, 10.3), w("a", 10.3, 10.4), w("slope", 10.4, 10.8)]}]}


def test_a_fix_that_the_grouping_would_split_is_applied_to_the_words() -> None:
    out = SC.fix_words(slope(), [("It is in a slope", "It isn't a slope", [10.05])])
    ws = out["segments"][0]["words"]
    assert texts(ws) == ["It", "isn't", "a", "slope"]
    assert (ws[1]["start"], ws[1]["end"]) == (10.1, 10.3)      # the new word keeps the seconds of the two it replaces


def test_a_fix_touches_only_its_own_moment_and_never_the_input() -> None:
    full = slope()
    assert texts(SC.fix_words(full, [("It is in a slope", "It isn't a slope", [55.0])])["segments"][0]["words"]) == ["It", "is", "in", "a", "slope"]
    SC.fix_words(full, [("It is in a slope", "It isn't a slope", [10.05])])
    assert texts(full["segments"][0]["words"]) == ["It", "is", "in", "a", "slope"]


def test_a_fixed_word_keeps_its_punctuation_and_an_untimed_fix_is_left_to_the_groups() -> None:
    full = {"segments": [{"words": [w("The", 1.0, 1.1), w("thread,", 1.1, 1.5), w("is", 1.6, 1.7)]}]}
    assert texts(SC.fix_words(full, [("thread is", "threat is", [1.2])])["segments"][0]["words"]) == ["The", "threat,", "is"]
    assert texts(SC.fix_words(full, [("thread is", "threat is", None)])["segments"][0]["words"]) == ["The", "thread,", "is"]
