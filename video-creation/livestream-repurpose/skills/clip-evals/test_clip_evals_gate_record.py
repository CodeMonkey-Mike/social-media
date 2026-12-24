"""Pins what clip_evals.py writes into the record of kept and killed clips, letter for letter, and what it reads back
(order D3-1): a gate's verdicts, the lines a gate leaves out, and the .jsonl file itself. Made-up clips in a temp
folder (fake_evals.py).

Run: python -m pytest -q -p no:cacheprovider \
         video-creation/livestream-repurpose/skills/clip-evals/test_clip_evals_gate_record.py
"""
from __future__ import annotations

import json
from collections.abc import Generator
from pathlib import Path

import pytest

import clip_evals as ce
from fake_evals import FakeEvals, Row, clip, fake_evals

RECORD = "evals/clip-verdicts.jsonl"
EVAL = {"prompt_version": "aaaaaaaaaaaa", "model": "fable/max", "brief": "3 clips", "prompt_parts": {"agent": "x"},
        "selected_at": "earlier"}
ONE, TWO, THREE = clip(1, "one", (0, 60)), clip(2, "zwei-ü", (100, 160.126), (30, 40)), clip(3, "three", (200, 260))
AFTER_4B: Row = {"eval": EVAL, "clips": [ONE, THREE], "deleted_at_gate": [
    {"gate": "4b", "clip_id": 2, "slug": "zwei-ü", "at": "killed at", "clip": TWO}]}
AFTER_2ND: Row = {**AFTER_4B, "clips": [ONE], "deleted_at_gate": [
    *AFTER_4B["deleted_at_gate"], {"gate": "2nd", "clip_id": 3, "slug": "three", "clip": THREE}]}

LINES_4B = [
    '{"v":1,"type":"verdict","batch":"demo","clip_id":1,"slug":"one","gate":"4b","verdict":"kept","at":"tick 1",'
    '"segments":[[0.0,60.0]],"seconds":60.0,"prompt_version":"aaaaaaaaaaaa","model":"fable/max","source":"gate",'
    '"title":"one title","variant":"full","brief":"3 clips","prompt_parts":{"agent":"x"},"proposal":{"clip_id":1,'
    '"slug":"one","title":"one title","variant":"full","segments":[{"start":0,"end":60,"why":"x"}]}}\n',
    '{"v":1,"type":"verdict","batch":"demo","clip_id":3,"slug":"three","gate":"4b","verdict":"kept","at":"tick 1",'
    '"segments":[[200.0,260.0]],"seconds":60.0,"prompt_version":"aaaaaaaaaaaa","model":"fable/max","source":"gate",'
    '"title":"three title","variant":"full","brief":"3 clips","prompt_parts":{"agent":"x"},"proposal":{"clip_id":3,'
    '"slug":"three","title":"three title","variant":"full","segments":[{"start":200,"end":260,"why":"x"}]}}\n',
    '{"v":1,"type":"verdict","batch":"demo","clip_id":2,"slug":"zwei-ü","gate":"4b","verdict":"killed",'
    '"at":"killed at","segments":[[100.0,160.13],[30.0,40.0]],"seconds":70.13,"prompt_version":"aaaaaaaaaaaa",'
    '"model":"fable/max","source":"gate","title":"zwei-ü title","variant":"full","brief":"3 clips",'
    '"prompt_parts":{"agent":"x"},"proposal":{"clip_id":2,"slug":"zwei-ü","title":"zwei-ü title","variant":"full",'
    '"segments":[{"start":100,"end":160.126,"why":"x"},{"start":30,"end":40,"why":"x"}]}}\n',
    '{"v":1,"type":"missed","batch":"demo","gate":"4b","at":"tick 1","none":false,"start":750.0,"end":850.0,'
    '"spans":[[750.0,850.0]],"note":"the “ETF” rant","source":"gate"}\n']
LINES_2ND = [
    '{"v":1,"type":"verdict","batch":"demo","clip_id":1,"slug":"one","gate":"2nd","verdict":"kept","at":"given",'
    '"segments":[[0.0,60.0]],"seconds":60.0,"prompt_version":"aaaaaaaaaaaa","model":"fable/max","source":"repair"}\n',
    '{"v":1,"type":"verdict","batch":"demo","clip_id":3,"slug":"three","gate":"2nd","verdict":"killed","at":"given",'
    '"segments":[[200.0,260.0]],"seconds":60.0,"prompt_version":"aaaaaaaaaaaa","model":"fable/max",'
    '"source":"repair"}\n']


@pytest.fixture(autouse=True)
def evals(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[FakeEvals]:
    with fake_evals(monkeypatch, tmp_path) as made_up:
        yield made_up


# ── a gate's verdicts ───────────────────────────────────────────────────────────────────────────────────────────────
def test_two_gates_and_a_miss_are_written_letter_for_letter_and_only_once(evals: FakeEvals) -> None:
    assert ce.record_gate("demo", "4b", AFTER_4B, missed="12:30-14:10 the “ETF” rant") == {
        "kept": 2, "killed": 1, "already": 0, "missed": 1}
    assert evals.text(RECORD) == "".join(LINES_4B)
    assert ce.record_gate("demo", "2nd", AFTER_2ND, at="given", source="repair") == {
        "kept": 1, "killed": 1, "already": 0, "missed": 0}
    assert evals.text(RECORD) == "".join(LINES_4B + LINES_2ND)
    assert evals.watch.files() == {RECORD}
    assert ce.record_gate("demo", "4b", AFTER_4B, missed="12:30-14:10 the “ETF” rant") == {
        "kept": 0, "killed": 0, "already": 3, "missed": 0}
    assert ce.record_gate("demo", "2nd", AFTER_2ND) == {"kept": 0, "killed": 0, "already": 2, "missed": 0}
    assert evals.watch.files() == set()
    assert ce.read_record() == [json.loads(line) for line in LINES_4B + LINES_2ND]


def test_the_counts_come_in_the_order_they_are_printed_in() -> None:
    assert list(ce.record_gate("demo", "4b", AFTER_4B)) == ["kept", "killed", "already", "missed"]


def test_the_second_gate_first_keeps_the_proposals_with_its_own_lines() -> None:
    ce.record_gate("demo", "2nd", AFTER_2ND)
    assert [("proposal" in x, x["gate"], x["clip_id"]) for x in ce.read_record()] == [(True, "2nd", 1), (True, "2nd", 3)]
    ce.record_gate("demo", "4b", AFTER_4B)
    assert [("proposal" in x, x["gate"], x["clip_id"]) for x in ce.read_record()[2:]] == [
        (False, "4b", 1), (False, "4b", 3), (True, "4b", 2)]


def test_a_clip_that_stands_twice_in_a_plan_is_written_once() -> None:
    plan = {"clips": [ONE, ONE, {**ONE, "slug": "other"}],
            "deleted_at_gate": [{"gate": "4b", "clip_id": 1, "clip": ONE}, {"gate": "4b", "clip_id": 2, "clip": TWO},
                                {"gate": "4b", "clip_id": 2, "clip": TWO}]}
    assert ce.record_gate("demo", "4b", plan) == {"kept": 1, "killed": 1, "already": 4, "missed": 0}
    assert [(x["clip_id"], x["slug"], x["verdict"]) for x in ce.read_record()] == [
        (1, "one", "kept"), (2, "zwei-ü", "killed")]


def test_a_proposal_is_kept_once_for_a_clip_of_a_batch_also_without_a_number() -> None:
    """Clips without a number share the key (batch, None): the first is written, the second is on record already."""
    no_number = {"slug": "x", "segments": [[0, 30]]}
    assert ce.record_gate("demo", "4b", {"clips": [no_number, no_number]})["already"] == 1
    ce.record_gate("other", "4b", {"clips": [no_number]})
    ce.record_gate("demo", "2nd", {"clips": [no_number]})
    assert [(x["batch"], x["gate"], x["clip_id"], "proposal" in x) for x in ce.read_record()] == [
        ("demo", "4b", None, True), ("other", "4b", None, True), ("demo", "2nd", None, False)]


def test_a_kill_without_a_clip_is_kept_as_a_fact(evals: FakeEvals) -> None:
    ce.record_gate("demo", "4b", {"clips": None, "deleted_at_gate": [
        {"gate": "4b", "clip_id": 6, "slug": "six"}, {"gate": "4b", "clip_id": 7, "clip": {}, "at": ""},
        {"gate": "2nd", "clip_id": 8, "clip": ONE}, {"clip_id": 9}]})
    assert evals.text(RECORD) == (
        '{"v":1,"type":"verdict","batch":"demo","clip_id":6,"slug":"six","gate":"4b","verdict":"killed","at":"tick 1",'
        '"segments":null,"seconds":null,"prompt_version":null,"model":null,"source":"gate","matched":false}\n'
        '{"v":1,"type":"verdict","batch":"demo","clip_id":7,"slug":null,"gate":"4b","verdict":"killed","at":"tick 1",'
        '"segments":null,"seconds":null,"prompt_version":null,"model":null,"source":"gate","matched":false}\n')


def test_a_gate_with_nothing_to_say_touches_nothing(evals: FakeEvals) -> None:
    assert ce.record_gate("demo", "4b", {}) == {"kept": 0, "killed": 0, "already": 0, "missed": 0}
    assert ce.record_gate("demo", "4b", {"clips": [], "eval": None}, missed="")["missed"] == 0
    assert not (evals.root / "evals").exists()


def test_the_verdicts_are_written_before_the_misses_are_read(evals: FakeEvals) -> None:
    evals.put(RECORD, '{"type":"missed","spans":5}\n')       # only a look for misses already on record breaks on it
    with pytest.raises(TypeError, match="not iterable"):
        ce.record_gate("demo", "4b", AFTER_4B, missed="none")
    assert evals.text(RECORD) == '{"type":"missed","spans":5}\n' + "".join(LINES_4B[:3])


@pytest.mark.parametrize(("with_proposal", "more"), [
    (True, {"title": None, "variant": "impact", "brief": "b", "prompt_parts": None}), (False, {})])
def test_a_verdict_line_carries_the_proposal_only_when_asked(with_proposal: bool, more: Row) -> None:
    given = {"clip_id": 4, "variant": "impact", "segments": [[5, 4], [10, 20], ["15", "30.5"], [1], None]}
    line = ce.verdict_line("demo", "4b", given, "kept", None, {"brief": "b", "model": "m"}, with_proposal, "seed")
    expected = {"v": 1, "type": "verdict", "batch": "demo", "clip_id": 4, "slug": None, "gate": "4b", "verdict": "kept",
                "at": None, "segments": [[10.0, 20.0], [15.0, 30.5]], "seconds": 20.5, "prompt_version": None,
                "model": "m", "source": "seed", **more, **({"proposal": given} if with_proposal else {})}
    assert list(line.items()) == list(expected.items())


# ── the .jsonl file ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_lines_are_appended_and_two_records_never_glued_together(evals: FakeEvals) -> None:
    path = evals.root / "deep" / "er" / "x.jsonl"
    ce.append_jsonl(path, [])
    assert not path.parent.parent.exists()
    ce.append_jsonl(path, [{"a": 1, "ü": [1.5, None, "\n“"]}, {}])
    assert evals.text("deep/er/x.jsonl") == '{"a":1,"ü":[1.5,null,"\\n“"]}\n{}\n'
    evals.put("deep/er/x.jsonl", '{"a":1}\r\n{"b":2}')
    ce.append_jsonl(path, [{"c": 3}])
    assert evals.text("deep/er/x.jsonl") == '{"a":1}\r\n{"b":2}\n{"c":3}\n'
    evals.put("deep/er/x.jsonl", "")
    ce.append_jsonl(path, [{"d": 4}])
    assert evals.text("deep/er/x.jsonl") == '{"d":4}\n'


def test_a_line_that_cannot_be_written_leaves_the_ones_before_it(evals: FakeEvals) -> None:
    with pytest.raises(TypeError, match="not JSON serializable"):
        ce.append_jsonl(evals.record, [{"a": 1}, {"b": {1}}, {"c": 1}])
    assert evals.text(RECORD) == '{"a":1}\n'


def test_a_line_that_is_not_json_is_named_and_skipped(evals: FakeEvals, capsys: pytest.CaptureFixture[str]) -> None:
    assert ce.read_record() == []
    evals.put(RECORD, '\n  {"a": 1}  \r\n\nnot json\n[1, 2]\n5\n{"b": 2')
    assert ce.read_record() == [{"a": 1}, [1, 2], 5]
    out = capsys.readouterr()
    assert out.out == ""
    assert out.err == ("[clip-evals] WARNING: line 4 of clip-verdicts.jsonl is not JSON, skipped\n"
                       "[clip-evals] WARNING: line 7 of clip-verdicts.jsonl is not JSON, skipped\n")


def test_a_line_that_is_no_object_breaks_the_gate_before_anything_is_written(evals: FakeEvals) -> None:
    evals.put(RECORD, "[1, 2]\n")
    with pytest.raises(AttributeError):
        ce.record_gate("demo", "4b", AFTER_4B)
    assert evals.text(RECORD) == "[1, 2]\n"
