"""Pins how clip_evals.py scores the strategist from the record of kept and killed clips (order D3-1): the record folded
to one row per clip, the misses to one per note, and precision and recall per prompt version and model. Made-up records
(fake_record.py), no file is read.

Run: python -m pytest -q -p no:cacheprovider \
         video-creation/livestream-repurpose/skills/clip-evals/test_clip_evals_record_score.py
"""
from __future__ import annotations

import json
from typing import Any

import pytest

import clip_evals as ce
from fake_evals import Row
from fake_record import MADE_BY, RECORD, SECOND, missed, reason, verdict

SCORE = [        # each row's values, in the order of KEYS
    ("aaaaaaaaaaaa | fable/max", "aaaaaaaaaaaa", "fable/max", 1, 4, 3, 1, 75.0, 1, 25.0, 1, 2, 60.0),
    ("aaaaaaaaaaaa | unknown", "aaaaaaaaaaaa", None, 1, 1, 1, 0, 100.0, 0, 100.0, 1, 0, 100.0),
    ("bbbbbbbbbbbb | a-model-with-a-name-longer-than-its-column", "bbbbbbbbbbbb",
     "a-model-with-a-name-longer-than-its-column", 0, 0, 0, 0, None, 0, None, 0, 0, None),
    ("not recorded | unknown", None, None, 1, 1, 0, 1, 0.0, 0, None, 1, 0, None)]
KEYS = ("group", "prompt_version", "model", "batches", "judged", "kept_4b", "killed_4b", "selection_precision",
        "killed_2nd", "final_precision", "recall_batches", "missed", "recall")


def as_text(rows: object) -> str:
    """Values and the order of the keys, and 1 is not 1.0."""
    return json.dumps(rows, ensure_ascii=False)


# ── one row per clip ────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_record_becomes_one_row_per_clip_in_the_order_it_names_them() -> None:
    table = ce.clip_table(RECORD)
    assert list(table) == [("demo", 2), ("demo", 1), ("demo", 3), ("demo", None), ("late", 1), ("late", 2), ("old", 6),
                           ("old", 7), (SECOND, 1)]
    assert as_text([table["demo", 1], table["late", 1], table["old", 6]]) == as_text([
        {"batch": "demo", "clip_id": 1, "slug": "one", "title": "One “ü”", "segments": [[0.0, 60.0]],
         "prompt_version": "aaaaaaaaaaaa", "model": "fable/max", "gates": {"4b": "kept", "2nd": "kept"}, "matched": True},
        {"batch": "late", "clip_id": 1, "slug": "late", "title": None, "segments": [[0.0, 30.0]],
         "prompt_version": "aaaaaaaaaaaa", "model": None, "gates": {"2nd": "kept", "4b": "kept"}, "matched": True},
        {"batch": "old", "clip_id": 6, "slug": "six", "title": None, "segments": None, "prompt_version": None,
         "model": None, "gates": {"4b": "killed"}, "matched": False}])
    assert list(ce.clip_table(RECORD, "late")) == [("late", 1), ("late", 2)]
    assert ce.clip_table(RECORD, "unseen") == {}
    assert list(ce.clip_table(RECORD, "")) == list(table), "no batch is every batch"


def test_the_first_value_that_says_something_wins_and_the_last_verdict_of_a_gate() -> None:
    lines = [verdict("b", 1, "4b", "kept", None, slug="", segments=[], title=0, model=None),
             verdict("b", 1, "4b", "killed", None, slug="first", segments=[[1, 2]], matched=False),
             verdict("b", 1, "2nd", "kept", None, slug="second", segments=[[3, 4]], matched=True, title="t", model="m")]
    assert ce.clip_table(lines) == {("b", 1): {
        "batch": "b", "clip_id": 1, "slug": "first", "title": "t", "segments": [[1, 2]], "prompt_version": None,
        "model": "m", "gates": {"4b": "killed", "2nd": "kept"}, "matched": False}}
    # only a plain `false` unties a clip
    assert [c["matched"] for c in ce.clip_table([verdict("b", n, "4b", "kept", None, matched=said)
                                                 for n, said in enumerate((None, 0, "no", False))]).values()] == [
        True, True, True, False]


def test_a_line_without_a_batch_breaks_the_tables_that_read_its_kind() -> None:
    nameless = [{"type": "verdict", "clip_id": 1}]
    with pytest.raises(KeyError, match="batch"):
        ce.clip_table(nameless)
    assert ce.clip_table(nameless, "demo") == {} and ce.miss_table(nameless) == {}
    with pytest.raises(KeyError, match="batch"):
        ce.miss_table([{"type": "missed"}])


# ── the misses ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_misses_with_the_same_note_are_one_miss_and_a_review_that_found_nothing_counts() -> None:
    table = ce.miss_table(RECORD)
    assert list(table) == ["demo", "late", "old", "unseen"]
    assert (table["late"], len(table["old"]), len(table["unseen"])) == ([], 1, 1)
    assert as_text(table["demo"]) == as_text([
        {"note": "the rant", "gate": "4b", "at": "2026-01-02T10:00:00", "start": 750.0, "end": 810.0,
         "spans": [[750.0, 810.0], [900.0, 960.0]]},
        {"note": None, "gate": "4b", "at": "2026-01-02T10:00:00", "start": 2000.0, "end": None,
         "spans": [[2000.0, None]]}])
    assert list(ce.miss_table(RECORD, "late")) == ["late"]


def test_misses_without_a_note_stay_apart_and_so_do_two_batches() -> None:
    lines = [missed("a", start=1.0), missed("a", start=1.0, note=""), missed("a", spans=[[5, 6], [5, 6]], note="x"),
             missed("b", spans=[], note="x"), missed("a", none=True), missed("a", spans=[[5, 6], [7, None]], note="x")]
    table = ce.miss_table(lines)
    assert [(m["note"], m["spans"]) for m in table["a"]] == [
        (None, [[1.0, None]]), ("", [[1.0, None]]), ("x", [[5, 6], [7, None]])]
    assert [(m["note"], m["spans"]) for m in table["b"]] == [("x", [])]
    assert lines[2]["spans"] == [[5, 6], [5, 6]], "the record's own line was changed"


# ── precision and recall ────────────────────────────────────────────────────────────────────────────────────────────
def test_the_score_of_every_prompt_version_and_model() -> None:
    score = ce.score_record(RECORD)
    assert as_text(score) == as_text({"rows": [dict(zip(KEYS, row, strict=True)) for row in SCORE],
                                      "unmatched": [("old", 6)], "left_out_batches": ["old"]})
    assert score["unmatched"] == [("old", 6)]
    assert as_text(ce.score_record(RECORD, "demo")["rows"]) == as_text([dict(zip(KEYS, SCORE[0], strict=True))])
    assert ce.score_record(RECORD, "unseen") == ce.score_record([]) == {
        "rows": [], "unmatched": [], "left_out_batches": []}
    assert ce.score_record([x for x in RECORD if x["type"] != "reason"]) == score, "a reason changed the score"


def test_a_batch_with_one_kill_tied_to_no_clip_is_left_out_whole() -> None:
    kept = [verdict("bad", n, "4b", "kept", None, **MADE_BY) for n in (1, 2)]
    fine = [verdict("fine", n, "4b", said, None, **MADE_BY) for n, said in ((1, "kept"), (2, "killed"), (3, "killed"))]
    kills = [verdict("bad", n, "4b", "killed", None, matched=False) for n in (9, None, 10)]
    score = ce.score_record([*kept, *fine, *kills, missed("bad", note="x"), missed("fine", note="y")])
    assert (score["unmatched"], score["left_out_batches"]) == ([("bad", 10), ("bad", 9), ("bad", None)], ["bad"])
    [row] = score["rows"]
    assert (row["batches"], row["judged"], row["selection_precision"], row["recall_batches"], row["recall"]) == (
        1, 3, 33.3, 1, 50.0)


def test_the_final_precision_counts_only_batches_that_reached_the_second_gate() -> None:
    lines = [verdict("one", n, "4b", said, None) for n, said in ((1, "kept"), (2, "kept"), (3, "killed"))]
    lines += [verdict("two", n, "4b", "kept", None) for n in (1, 2)]
    lines += [verdict("one", 1, "2nd", "kept", None), verdict("one", 2, "2nd", "killed", None),
              verdict("one", 4, "2nd", "kept", None)]
    [row] = ce.score_record(lines)["rows"]
    assert row == {"group": "not recorded | unknown", "prompt_version": None, "model": None, "batches": 2, "judged": 5,
                   "kept_4b": 4, "killed_4b": 1, "selection_precision": 80.0, "killed_2nd": 1, "final_precision": 33.3,
                   "recall_batches": 0, "missed": 0, "recall": None}


@pytest.mark.parametrize(("lines", "error"), [
    ([verdict("b", 1, "4b", "kept", None), {**verdict("b", 1, "4b", "killed", None, matched=False), "batch": 5},
      verdict("b", 2, "4b", "killed", None, matched=False)], TypeError),          # batch names that don't sort
    ([verdict("b", 1, "4b", "kept", None), {"type": "missed", "batch": "b", "spans": 5}], TypeError),
    ([reason("b", 1, "x"), "a text"], AttributeError),
])
def test_a_malformed_record_breaks_the_score(lines: list[Any], error: type[Exception]) -> None:
    with pytest.raises(error):
        ce.score_record(lines)


def test_the_record_itself_is_never_changed() -> None:
    before = json.dumps(RECORD)
    ce.score_record(RECORD)
    lines: list[Row] = [*RECORD]
    ce.miss_table(lines)
    assert json.dumps(RECORD) == before and lines == RECORD
