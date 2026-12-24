"""Pins how clip_evals.py takes down Mike's words, letter for letter (order D3-1): what the strategist should have found
("missed"), why a clip was killed ("why"), and the commands that write the record: `missed`, `why` and `record`.
Made-up words in a temp folder (fake_evals.py); each command runs through main() in this process.

Run: python -m pytest -q -p no:cacheprovider \
         video-creation/livestream-repurpose/skills/clip-evals/test_clip_evals_mikes_words.py
"""
from __future__ import annotations

import json
import sys
from collections.abc import Callable, Generator
from pathlib import Path
from typing import Any

import pytest

import clip_evals as ce
from fake_evals import FakeEvals, clip, fake_evals

RECORD = "evals/clip-verdicts.jsonl"
Run = Callable[..., tuple[int, str, str]]
NONE = {"none": True, "start": None, "end": None, "spans": [], "note": None}


@pytest.fixture(autouse=True)
def evals(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[FakeEvals]:
    with fake_evals(monkeypatch, tmp_path) as made_up:
        yield made_up


def lines(*rows: dict[str, Any]) -> str:
    """Record lines as the record holds them."""
    return "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows)


def verdict(batch: str, cid: object, gate: str, said: str) -> dict[str, Any]:
    return {"type": "verdict", "batch": batch, "clip_id": cid, "gate": gate, "verdict": said}


# ── what the strategist should have found ───────────────────────────────────────────────────────────────────────────
def miss(note: str | None, *spans: list[float | None]) -> dict[str, Any]:
    start, end = spans[0] if spans else (None, None)
    return {"none": False, "start": start, "end": end, "spans": list(spans), "note": note}


@pytest.mark.parametrize(("text", "items"), [
    *((word, [NONE]) for word in ("none", " None ", "NO", "nothing", "0")),
    ("", []), (" ; \n ;", []),
    ("none; 1:00 x", [miss("none"), miss("x", [60.0, None])]),
    ("12:30-14:10 the ETF rant; 45:00 kaspa\nthe whole Q and A", [
        miss("the ETF rant", [750.0, 850.0]), miss("kaspa", [2700.0, None]), miss("the whole Q and A")]),
    ("1:02:03.456 to 1:02:05.5: late", [miss("late", [3723.46, 3725.5])]),
    ("2:44 - 6:44, 8:56 and 28:04-28:53 & 30:00 the talk, said 3 times", [
        miss("the talk, said 3 times", [164.0, 404.0], [536.0, None], [1684.0, 1733.0], [1800.0, None])]),
    ("14:10-12:30 backwards", [miss("backwards", [850.0, None])]),
    ("5:00-5:00 no length", [miss("no length", [300.0, None])]),
    ("5:00, and then he said", [miss("and then he said", [300.0, None])]),
    ("5:00 , : , he said", [miss(": , he said", [300.0, None])]),
    ("5:00 and 6:00 and seven", [miss("and seven", [300.0, None], [360.0, None])]),
    ("5:00", [miss(None, [300.0, None])]),
    ("5:00, 6:00,", [miss(None, [300.0, None], [360.0, None])]),
    ("at 5:00 he said", [miss("at 5:00 he said")]),
    ("1234:00 is no time", [miss("1234:00 is no time")]),
    ("99:99 is one", [miss("is one", [6039.0, None])]),
])
def test_what_he_missed_is_read(text: str, items: list[dict[str, Any]]) -> None:
    assert ce.parse_missed(text) == items


def test_misses_are_written_letter_for_letter_and_the_same_item_only_once(evals: FakeEvals) -> None:
    text = "2:44-6:44, 28:04 the “IPO” talk; 45:00; 2:44-6:44, 28:04 the “IPO” talk"
    assert ce.record_missed("demo", text) == 2
    first = ('{"v":1,"type":"missed","batch":"demo","gate":null,"at":"tick 1","none":false,"start":164.0,"end":404.0,'
             '"spans":[[164.0,404.0],[1684.0,null]],"note":"the “IPO” talk","source":"cli"}\n'
             '{"v":1,"type":"missed","batch":"demo","gate":null,"at":"tick 2","none":false,"start":2700.0,"end":null,'
             '"spans":[[2700.0,null]],"note":null,"source":"cli"}\n')
    assert evals.text(RECORD) == first
    assert ce.record_missed("demo", text, gate="4b", at="given", source="other") == 0
    assert evals.text(RECORD) == first
    # the same note with other stretches is a new line, and so is "none", once
    assert ce.record_missed("demo", "1:00 the “IPO” talk", gate="4b", at="given", source="located-in-transcript") == 1
    assert (ce.record_missed("demo", "none", at="given"), ce.record_missed("demo", "Nothing")) == (1, 0)
    assert ce.record_missed("other", "45:00") == 1
    assert evals.text(RECORD) == first + (
        '{"v":1,"type":"missed","batch":"demo","gate":"4b","at":"given","none":false,"start":60.0,"end":null,'
        '"spans":[[60.0,null]],"note":"the “IPO” talk","source":"located-in-transcript"}\n'
        '{"v":1,"type":"missed","batch":"demo","gate":null,"at":"given","none":true,"start":null,"end":null,'
        '"spans":[],"note":null,"source":"cli"}\n'
        '{"v":1,"type":"missed","batch":"other","gate":null,"at":"tick 3","none":false,"start":2700.0,"end":null,'
        '"spans":[[2700.0,null]],"note":null,"source":"cli"}\n')


def test_an_older_line_with_only_a_start_and_an_end_is_the_same_miss(evals: FakeEvals) -> None:
    old = lines({"type": "missed", "batch": "demo", "start": 60.0, "end": 90.0, "note": "a"},
                {"type": "missed", "batch": "demo", "start": 60.0, "note": "b"},
                {"type": "missed", "batch": "demo", "note": "c"},
                {"type": "missed", "batch": "demo", "spans": [], "start": 60.0, "note": "d"},
                {"type": "verdict", "batch": "demo", "note": "e"})
    evals.put(RECORD, old)
    assert ce.record_missed("demo", "1:00-1:30 a; 1:00 b; c; d") == 0
    assert ce.record_missed("demo", "1:00 d; e") == 2
    assert [x["note"] for x in ce.read_record()[5:]] == ["d", "e"]


# ── why a clip was killed ───────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("text", "items", "bad"), [
    ("2: duplicate of clip 1; 5 = weak: hook\n 07 :x ", [(2, "duplicate of clip 1"), (5, "weak: hook"), (7, "x")], []),
    ("", [], []), (";;\n", [], []),
    ("clip 2: weak; 3 weak; 4:; 5: ok", [(5, "ok")], ["clip 2: weak", "3 weak", "4:"]),
])
def test_a_reason_is_read(text: str, items: list[tuple[int, str]], bad: list[str]) -> None:
    assert ce.parse_reasons(text) == (items, bad)


KILLS = lines(verdict("demo", 1, "4b", "kept"), verdict("demo", 2, "4b", "killed"), verdict("demo", 3, "4b", "kept"),
              verdict("demo", 3, "2nd", "killed"), verdict("demo", 5, "4b", "killed"), verdict("demo", 5, "2nd", "killed"),
              verdict("other", 7, "4b", "killed"), {"type": "missed", "batch": "demo", "clip_id": 8})


def test_reasons_are_written_letter_for_letter_and_the_same_one_only_once(evals: FakeEvals) -> None:
    evals.put(RECORD, KILLS)
    assert ce.record_reasons("demo", "2: a “weak” hook; 5: twice; 2: a “weak” hook; 3: off topic") == {
        "recorded": 3, "already": 1, "problems": []}
    first = KILLS + (
        '{"v":1,"type":"reason","batch":"demo","clip_id":2,"gate":"4b","reason":"a “weak” hook","at":"tick 1",'
        '"source":"cli"}\n'
        '{"v":1,"type":"reason","batch":"demo","clip_id":5,"gate":"2nd","reason":"twice","at":"tick 2",'
        '"source":"cli"}\n'
        '{"v":1,"type":"reason","batch":"demo","clip_id":3,"gate":"2nd","reason":"off topic","at":"tick 3",'
        '"source":"cli"}\n')
    assert evals.text(RECORD) == first
    assert ce.record_reasons("demo", "3: off topic; 2: a “weak” hook") == {"recorded": 0, "already": 2, "problems": []}
    assert evals.text(RECORD) == first
    assert ce.record_reasons("demo", "2: too long", at="given", source="x") == {
        "recorded": 1, "already": 0, "problems": []}
    assert evals.text(RECORD) == first + (
        '{"v":1,"type":"reason","batch":"demo","clip_id":2,"gate":"4b","reason":"too long","at":"given",'
        '"source":"x"}\n')
    assert ce.reason_table(ce.read_record()) == {
        ("demo", 2): ["a “weak” hook", "too long"], ("demo", 5): ["twice"], ("demo", 3): ["off topic"]}
    assert ce.reason_table(ce.read_record(), "other") == {}


@pytest.mark.parametrize(("text", "problems"), [
    ("2: fine; 1: was kept; words; 7: of the other batch; 8: no verdict; more words", [
        'cannot read "words": write each item as <clip number>: <reason>',
        'cannot read "more words": write each item as <clip number>: <reason>',
        "clip 1 of demo is kept, not killed", "clip 7 of demo is not on record", "clip 8 of demo is not on record"]),
    ("words", ['cannot read "words": write each item as <clip number>: <reason>']),
    (" ; ", ["no reason given"]),
])
def test_reasons_are_written_all_or_not_at_all(text: str, problems: list[str], evals: FakeEvals) -> None:
    evals.put(RECORD, KILLS)
    assert ce.record_reasons("demo", text) == {"recorded": 0, "already": 0, "problems": problems}
    assert evals.watch.files() == set() and evals.text(RECORD) == KILLS


# ── the commands ────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.fixture
def run(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> Run:
    """`run("missed", ...)` is `python clip_evals.py missed ...`: its exit code, what it printed, and what it said on
    the error stream."""
    def command(*args: str) -> tuple[int, str, str]:
        monkeypatch.setattr(sys, "argv", ["clip_evals.py", *args])
        code = ce.main()
        out = capsys.readouterr()
        return code, out.out, out.err
    return command


def test_the_command_missed(run: Run, evals: FakeEvals) -> None:
    assert run("missed", "--batch", "demo", "--gate", "2nd", "1:00 a; 2:00 b") == (
        0, "recorded 2 new missed line(s) for demo\n", "")
    assert run("missed", "--batch", "demo", "1:00 a") == (0, "recorded 0 new missed line(s) for demo\n", "")
    assert evals.text(RECORD) == lines(
        {"v": 1, "type": "missed", "batch": "demo", "gate": "2nd", "at": "tick 1", **miss("a", [60.0, None]),
         "source": "cli"},
        {"v": 1, "type": "missed", "batch": "demo", "gate": "2nd", "at": "tick 2", **miss("b", [120.0, None]),
         "source": "cli"})


def test_the_command_why(run: Run, evals: FakeEvals) -> None:
    evals.put(RECORD, KILLS)
    assert run("why", "--batch", "demo", "2: weak") == (0, "recorded 1 kill reason(s) for demo\n", "")
    assert run("why", "--batch", "demo", "2: weak; 5: long") == (
        0, "recorded 1 kill reason(s) for demo (1 already on record)\n", "")
    before = evals.text(RECORD)
    assert run("why", "--batch", "demo", "1: kept; words; 2: long") == (
        1, "", 'nothing recorded:\n  cannot read "words": write each item as <clip number>: <reason>\n'
               "  clip 1 of demo is kept, not killed\n")
    assert evals.text(RECORD) == before == KILLS + lines(
        {"v": 1, "type": "reason", "batch": "demo", "clip_id": 2, "gate": "4b", "reason": "weak", "at": "tick 1",
         "source": "cli"},
        {"v": 1, "type": "reason", "batch": "demo", "clip_id": 5, "gate": "2nd", "reason": "long", "at": "tick 2",
         "source": "cli"})


def test_the_command_record(run: Run, evals: FakeEvals) -> None:
    plan = evals.root / "shorts" / "demo" / "clip-plan.json"
    assert run("record", "--batch", "demo", "--gate", "4b") == (1, "", f"no plan on disk: {plan}\n")
    assert not evals.record.exists()
    evals.put("shorts/demo/clip-plan.json", json.dumps({
        "clips": [clip(1, "one", (0, 60))], "deleted_at_gate": [{"gate": "4b", "clip_id": 2, "clip": clip(2, "two")}]}))
    assert run("record", "--batch", "demo", "--gate", "4b", "--missed", "none") == (
        0, "demo gate 4b: {'kept': 1, 'killed': 1, 'already': 0, 'missed': 1}\n", "")
    assert run("record", "--batch", "demo", "--gate", "4b") == (
        0, "demo gate 4b: {'kept': 0, 'killed': 0, 'already': 2, 'missed': 0}\n", "")
    assert evals.watch.files() == {RECORD}
    assert evals.text(RECORD) == (
        '{"v":1,"type":"verdict","batch":"demo","clip_id":1,"slug":"one","gate":"4b","verdict":"kept","at":"tick 1",'
        '"segments":[[0.0,60.0]],"seconds":60.0,"prompt_version":null,"model":null,"source":"repair",'
        '"title":"one title","variant":"full","brief":null,"prompt_parts":null,"proposal":{"clip_id":1,"slug":"one",'
        '"title":"one title","variant":"full","segments":[{"start":0,"end":60,"why":"x"}]}}\n'
        '{"v":1,"type":"verdict","batch":"demo","clip_id":2,"slug":"two","gate":"4b","verdict":"killed","at":"tick 1",'
        '"segments":null,"seconds":null,"prompt_version":null,"model":null,"source":"repair","matched":false}\n'
        '{"v":1,"type":"missed","batch":"demo","gate":"4b","at":"tick 1","none":true,"start":null,"end":null,'
        '"spans":[],"note":null,"source":"repair"}\n')
