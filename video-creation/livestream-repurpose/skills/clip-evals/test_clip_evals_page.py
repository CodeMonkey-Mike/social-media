"""Pins the data of the dashboard's Evals page (order D3-1): dashboard_data() for the made-up record that has everything
(fake_record.py), held as one JSON text, and what it reads, in which order. The page is served by a process that runs for
days, and it draws whatever this object says.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/skills/clip-evals/test_clip_evals_page.py
"""
from __future__ import annotations

import json
from collections.abc import Generator
from pathlib import Path
from typing import Any

import pytest

import clip_evals as ce
from fake_evals import FakeEvals, Row, fake_evals
from fake_record import MADE_BY, RECORD, missed, put_all, put_record, reason, verdict

# One object, cut into lines between two of its values: put together again it is the text as a whole.
PAGE = """\
{"generated_at":"tick 1",
"match_min":0.5,
"totals":{"lines":23,"batches":4,"scored_batches":2,"judged":6,"kept":4,"killed_4b":2,"killed_2nd":1,"precision":66.7,
"recall":66.7,"recall_batches":2,"missed":2,"replays":5,"replayable":1,"kills_with_reason":2,"left_out":["old"],
"last_verdict_at":"2026-01-03T11:00:00"},
"score":{"record":[{"group":"aaaaaaaaaaaa | fable/max","prompt_version":"aaaaaaaaaaaa","model":"fable/max",
"batches":1,"judged":4,"kept_4b":3,"killed_4b":1,"selection_precision":75.0,"killed_2nd":1,"final_precision":25.0,
"recall_batches":1,"missed":2,"recall":60.0},{"group":"aaaaaaaaaaaa | unknown","prompt_version":"aaaaaaaaaaaa",
"model":null,"batches":1,"judged":1,"kept_4b":1,"killed_4b":0,"selection_precision":100.0,"killed_2nd":0,
"final_precision":100.0,"recall_batches":1,"missed":0,"recall":100.0},
{"group":"bbbbbbbbbbbb | a-model-with-a-name-longer-than-its-column","prompt_version":"bbbbbbbbbbbb",
"model":"a-model-with-a-name-longer-than-its-column","batches":0,"judged":0,"kept_4b":0,"killed_4b":0,
"selection_precision":null,"killed_2nd":0,"final_precision":null,"recall_batches":0,"missed":0,"recall":null},
{"group":"not recorded | unknown","prompt_version":null,"model":null,"batches":1,"judged":1,"kept_4b":0,"killed_4b":1,
"selection_precision":0.0,"killed_2nd":0,"final_precision":null,"recall_batches":1,"missed":0,"recall":null}],
"replays":[{"group":"bbbbbbbbbbbb | fable/max","replays":4,"picks":9,"hit":3,"bad":1,"found_miss":3,"unjudged":2,
"kept_total":7,"killed_total":2,"kept_refound":3,"killed_repicked":1,"reuses_killed":1,"precision_on_judged":85.7,
"kept_refound_pct":42.9,"killed_repicked_pct":50.0},{"group":"unknown | unknown","replays":1,"picks":2,"hit":1,
"bad":0,"found_miss":0,"unjudged":1,"kept_total":3,"killed_total":1,"kept_refound":1,"killed_repicked":0,
"reuses_killed":0,"precision_on_judged":100.0,"kept_refound_pct":33.3,"killed_repicked_pct":0.0}]},
"noise":[{"batch":"demo","prompt_version":"bbbbbbbbbbbb","model":"fable/max","runs":2,"picks":[6,2],"agreement":57.1,
"precisions":[75.0,100.0],"precision_spread":25.0}],
"batches":[
{"batch":"late","prompt_version":"aaaaaaaaaaaa","model":null,"brief":null,"source":null,
"first_at":"2026-01-03T10:00:00","gates":{"2nd":{"at":"2026-01-03T11:00:00","kept":1,"killed":0},
"4b":{"at":"2026-01-03T10:00:00","kept":1,"killed":0}},"clips":[{"clip_id":1,"slug":"late","title":null,
"variant":null,"seconds":null,"segments":[[0.0,30.0]],"verdicts":{"2nd":"kept","4b":"kept"},"matched":true,
"notes":null,"why":[],"reasons":[]},{"clip_id":2,"slug":null,"title":null,"variant":null,"seconds":null,
"segments":null,"verdicts":{"4b":"maybe"},"matched":true,"notes":null,"why":[],"reasons":[]}],"scored":true,
"misses_reviewed":true,"misses":[],"transcript_saved":false,"replays":1},
{"batch":"demo","prompt_version":"aaaaaaaaaaaa","model":"fable/max","brief":"3 clips","source":"gate",
"first_at":"2026-01-02T10:00:00","gates":{"4b":{"at":"2026-01-02T10:00:05","kept":3,"killed":1},
"2nd":{"at":"2026-01-02T11:00:00","kept":1,"killed":1}},"clips":[{"clip_id":1,"slug":"one","title":"One “ü”",
"variant":"full","seconds":60.0,"segments":[[0.0,60.0]],"verdicts":{"4b":"kept","2nd":"kept"},"matched":true,
"notes":"strong","why":["the hook",null],"reasons":["said of a kept clip"]},{"clip_id":2,"slug":"two","title":"Two",
"variant":null,"seconds":60.0,"segments":[[100.0,160.0]],"verdicts":{"4b":"killed"},"matched":true,"notes":null,
"why":[],"reasons":["a weak hook","too long"]},{"clip_id":3,"slug":"three","title":"Three","variant":null,
"seconds":null,"segments":[[200.0,260.0]],"verdicts":{"4b":"kept","2nd":"killed"},"matched":true,"notes":null,
"why":[],"reasons":["off topic"]},{"clip_id":null,"slug":"no-number","title":null,"variant":null,"seconds":null,
"segments":[[300.0,330.0]],"verdicts":{"4b":"kept"},"matched":true,"notes":null,"why":[],"reasons":[]}],"scored":true,
"misses_reviewed":true,"misses":[{"start":750.0,"end":810.0,"spans":[[750.0,810.0],[900.0,960.0]],"note":"the rant",
"gate":"4b"},{"start":2000.0,"end":null,"spans":[[2000.0,null]],"note":null,"gate":"4b"}],"transcript_saved":true,
"replays":3},
{"batch":"old","prompt_version":"aaaaaaaaaaaa","model":"fable/max","brief":null,"source":"seed",
"first_at":"2025-12-01T09:00:00","gates":{"4b":{"at":"2025-12-01T09:00:00","kept":1,"killed":1}},
"clips":[{"clip_id":6,"slug":"six","title":null,"variant":null,"seconds":null,"segments":null,
"verdicts":{"4b":"killed"},"matched":false,"notes":null,"why":[],"reasons":[]},{"clip_id":7,"slug":"seven",
"title":null,"variant":null,"seconds":null,"segments":[[0.0,30.0]],"verdicts":{"4b":"kept"},"matched":true,
"notes":null,"why":[],"reasons":[]}],"scored":false,"misses_reviewed":true,"misses":[{"start":null,"end":null,
"spans":[],"note":"left out with its batch","gate":"4b"}],"transcript_saved":false,"replays":0},
{"batch":"second-gate-only-with-a-name-longer-than-its-column","prompt_version":"bbbbbbbbbbbb",
"model":"a-model-with-a-name-longer-than-its-column","brief":null,"source":null,"first_at":null,
"gates":{"2nd":{"at":null,"kept":0,"killed":1}},"clips":[{"clip_id":1,"slug":"only","title":null,"variant":null,
"seconds":null,"segments":null,"verdicts":{"2nd":"killed"},"matched":true,"notes":null,"why":[],"reasons":[]}],
"scored":true,"misses_reviewed":false,"misses":[],"transcript_saved":false,"replays":0}
],
"replays":[
{"file":"demo--bbbbbbbbbbbb--r1.json","batch":"demo","prompt_version":"bbbbbbbbbbbb","model":"fable/max","picks":5,
"hit":1,"bad":1,"found_miss":2,"unjudged":1,"kept_total":3,"killed_total":1,"kept_refound":[1],"killed_repicked":[2],
"reuses_killed":0,"detail":[{"slug":"one-again","title":"one-again title","seconds":56.0,"segments":[[2.0,58.0]],
"kind":"hit","match":1,"reuses_killed":[],"result":"matches kept clip 1 (one)"},{"slug":"two-again",
"title":"two-again title","seconds":53.0,"segments":[[105.0,158.0]],"kind":"bad","match":2,"reuses_killed":[],
"result":"re-picks KILLED clip 2 (two)"},{"slug":"the-rant","title":"the-rant title","seconds":50.0,
"segments":[[905.0,955.0]],"kind":"found_miss","match":null,"reuses_killed":[],
"result":"finds a recorded miss (the rant)"},{"slug":"new","title":"new title","seconds":60.13,
"segments":[[1500.0,1560.13]],"kind":"unjudged","match":null,"reuses_killed":[],
"result":"no verdict on record (new territory)"},{"slug":"near-the-time","title":"near-the-time title","seconds":20.0,
"segments":[[2030.0,2050.0]],"kind":"found_miss","match":null,"reuses_killed":[],
"result":"finds a recorded miss (no note)"}],"replayed_at":"2026-02-01T10:00:00","brief":"3 clips"},
{"file":"demo--bbbbbbbbbbbb--r2.json","batch":"demo","prompt_version":"bbbbbbbbbbbb","model":"fable/max","picks":2,
"hit":1,"bad":0,"found_miss":1,"unjudged":0,"kept_total":3,"killed_total":1,"kept_refound":[1],"killed_repicked":[],
"reuses_killed":1,"detail":[{"slug":"one-and-some-of-two-with-a-name-longer-than-its-column",
"title":"one-and-some-of-two-with-a-name-longer-than-its-column title","seconds":65.0,"segments":[[0.0,50.0],
[100.0,115.0]],"kind":"hit","match":1,"reuses_killed":[{"clip_id":2,"seconds":15.0}],
"result":"matches kept clip 1 (one); also reuses 15 s of killed clip 2"},{"slug":"the-rant","title":"the-rant title",
"seconds":50.0,"segments":[[900.0,950.0]],"kind":"found_miss","match":null,"reuses_killed":[],
"result":"finds a recorded miss (the rant)"}],"replayed_at":"2026-02-02T10:00:00","brief":null},
{"file":"demo--unknown--r1.json","batch":"demo","prompt_version":null,"model":null,"picks":2,"hit":1,"bad":0,
"found_miss":0,"unjudged":1,"kept_total":3,"killed_total":1,"kept_refound":[3],"killed_repicked":[],"reuses_killed":0,
"detail":[{"slug":"three-again","title":"three-again title","seconds":60.0,"segments":[[200.0,260.0]],"kind":"hit",
"match":3,"reuses_killed":[],"result":"matches kept clip 3 (three)"},{"slug":"too-far-from-the-time",
"title":"too-far-from-the-time title","seconds":19.5,"segments":[[2030.5,2050.0]],"kind":"unjudged","match":null,
"reuses_killed":[],"result":"no verdict on record (new territory)"}],"replayed_at":null,"brief":null},
{"file":"late--bbbbbbbbbbbb--r1.json","batch":"late","prompt_version":"bbbbbbbbbbbb","model":"fable/max","picks":1,
"hit":1,"bad":0,"found_miss":0,"unjudged":0,"kept_total":1,"killed_total":0,"kept_refound":[1],"killed_repicked":[],
"reuses_killed":0,"detail":[{"slug":"late-again","title":"late-again title","seconds":29.0,"segments":[[0.0,29.0]],
"kind":"hit","match":1,"reuses_killed":[],"result":"matches kept clip 1 (late)"}],"replayed_at":null,"brief":null},
{"file":"nowhere--bbbbbbbbbbbb--r1.json","batch":"nowhere","prompt_version":"bbbbbbbbbbbb","model":"fable/max",
"picks":1,"hit":0,"bad":0,"found_miss":0,"unjudged":1,"kept_total":0,"killed_total":0,"kept_refound":[],
"killed_repicked":[],"reuses_killed":0,"detail":[{"slug":"of-no-batch-on-record",
"title":"of-no-batch-on-record title","seconds":30.0,"segments":[[0.0,30.0]],"kind":"unjudged","match":null,
"reuses_killed":[],"result":"no verdict on record (new territory)"}],"replayed_at":null,"brief":null}
],
"history":[{"n":2},{"n":3},{"n":4},{"n":5},{"n":6},{"n":7},{"n":8},{"n":9},{"n":10},{"n":11},{"n":12},{"n":13},
{"n":14},{"n":15},{"n":16},{"n":17},{"n":18},{"n":19},{"n":20},{"n":21},{"n":22},{"n":23},{"n":24},{"n":25},{"n":26},
{"n":27},{"n":28},{"n":29},{"n":30},{"n":31}]}
"""
EMPTY = """\
{"generated_at":"tick 1","match_min":0.5,"totals":{"lines":0,"batches":0,"scored_batches":0,"judged":0,"kept":0,
"killed_4b":0,"killed_2nd":0,"precision":null,"recall":null,"recall_batches":0,"missed":0,"replays":0,"replayable":0,
"kills_with_reason":0,"left_out":[],"last_verdict_at":null},"score":{"record":[],"replays":[]},"noise":[],"batches":[],
"replays":[],"history":[]}
"""


@pytest.fixture(autouse=True)
def evals(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[FakeEvals]:
    with fake_evals(monkeypatch, tmp_path) as made_up:
        yield made_up


def as_text(data: object) -> str:
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def page_of(evals: FakeEvals, *rows: Row) -> dict[str, Any]:
    put_record(evals, list(rows))
    return ce.dashboard_data()


# ── the whole page ──────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_page_of_a_record_that_has_everything(evals: FakeEvals) -> None:
    put_all(evals)
    assert as_text(ce.dashboard_data()) == "".join(PAGE.splitlines())
    assert as_text(ce.dashboard_data()) == "".join(PAGE.splitlines()).replace("tick 1", "tick 2", 1), (
        "the second page of the same process is another one, or asked the time more than once")
    assert evals.watch.files() == set(), "the page is read-only"


def test_the_page_of_no_record_at_all(evals: FakeEvals) -> None:
    assert as_text(ce.dashboard_data()) == "".join(EMPTY.splitlines())
    assert not (evals.root / "evals").exists()


def test_the_record_is_read_once_the_replays_twice_and_the_saved_scores_last(
        evals: FakeEvals, capsys: pytest.CaptureFixture[str]) -> None:
    put_all(evals)
    evals.put("evals/clip-verdicts.jsonl", "a broken line\n" + evals.text("evals/clip-verdicts.jsonl"))
    ce.dashboard_data()
    replays = "[clip-evals] WARNING: broken.json is not JSON, skipped\n"
    assert capsys.readouterr() == ("", "[clip-evals] WARNING: line 1 of clip-verdicts.jsonl is not JSON, skipped\n"
                                   + replays * 2 + "[clip-evals] WARNING: line 1 of scores.jsonl is not JSON, skipped\n")


@pytest.mark.parametrize(("rows", "reads", "error"), [
    ([{"type": "verdict"}], 0, KeyError),                                                 # before any replay is read
    ([verdict("b", 1, "4b", "kept", None), {**verdict("b", 1, "4b", "killed", None, matched=False), "batch": 5},
      verdict("b", 2, "4b", "killed", None, matched=False)], 0, TypeError),               # batches that don't sort
    ([verdict("b", 1, "4b", "kept", "x"), verdict("b", 1, "4b", "kept", 5)], 2, TypeError),       # times that don't compare
    ([verdict("b", 1, "4b", "kept", None), verdict("b", "1", "4b", "kept", None)], 2, TypeError),       # nor do clips
    ([verdict("b", 1, "4b", "kept", None, proposal=[1])], 2, AttributeError),
    ([verdict("b", 1, "4b", "kept", None, proposal={"segments": 5})], 2, TypeError),
])
def test_a_malformed_record_breaks_the_page_after_the_same_files_were_read(
        rows: list[Row], reads: int, error: type[Exception], evals: FakeEvals, capsys: pytest.CaptureFixture[str]) -> None:
    evals.put("evals/replays/broken.json", "not json")
    evals.put("evals/scores.jsonl", "not json\n")
    with pytest.raises(error):
        page_of(evals, *rows)
    assert capsys.readouterr().err == "[clip-evals] WARNING: broken.json is not JSON, skipped\n" * reads


# ── the batches ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_batches_come_newest_first_by_their_first_verdict(evals: FakeEvals) -> None:
    page = page_of(evals, verdict("old", 1, "4b", "kept", "2026-01-01"), verdict("none", 1, "4b", "kept", ""),
                   verdict("twice", 1, "4b", "kept", None), verdict("new", 1, "4b", "kept", "2026-03-01"),
                   verdict("twice", 1, "2nd", "kept", "2026-02-02"), verdict("twice", 2, "4b", "kept", "2026-02-01"),
                   verdict("old-too", 1, "4b", "kept", "2026-01-01"))
    assert [(b["batch"], b["first_at"]) for b in page["batches"]] == [
        ("new", "2026-03-01"), ("twice", "2026-02-01"), ("old", "2026-01-01"), ("old-too", "2026-01-01"), ("none", "")]
    assert page["totals"]["last_verdict_at"] == "2026-03-01"
    assert [b["gates"] for b in page["batches"]][1] == {"4b": {"at": None, "kept": 2, "killed": 0},
                                                        "2nd": {"at": "2026-02-02", "kept": 1, "killed": 0}}


def test_the_first_value_wins_and_the_last_proposal(evals: FakeEvals) -> None:
    [batch] = page_of(
        evals, verdict("b", 1, "4b", "kept", None, slug="", brief=None, model="", source=None),
        verdict("b", 1, "4b", "killed", None, slug="first", variant="v", brief="first", model="m", source="late",
                proposal={"notes": "a", "segments": [{"why": "x"}, 5]}, matched=False, seconds=5),
        verdict("b", 1, "2nd", "killed", None, slug="second", variant="w", brief="second", model="n", matched=True,
                proposal={"segments": None}, seconds=6),
        verdict("b", 1, "2nd", "killed", None, proposal={}))["batches"]
    assert as_text(batch["clips"]) == as_text([
        {"clip_id": 1, "slug": "first", "title": None, "variant": "v", "seconds": 5, "segments": None,
         "verdicts": {"4b": "killed", "2nd": "killed"}, "matched": False, "notes": None, "why": [], "reasons": []}])
    assert (batch["brief"], batch["model"], batch["source"], batch["scored"]) == ("first", "m", None, False)
    assert batch["gates"] == {"4b": {"at": None, "kept": 1, "killed": 1}, "2nd": {"at": None, "kept": 0, "killed": 2}}


def test_what_the_totals_count(evals: FakeEvals) -> None:
    evals.put("evals/transcripts/a/chunks_90s.txt", "x")
    evals.put("evals/transcripts/b/plain.txt", "x")
    totals = page_of(
        evals, *(verdict("a", n, "4b", said, None, **MADE_BY) for n, said in ((1, "kept"), (2, "killed"), (3, "kept"))),
        verdict("a", 3, "2nd", "killed", None), verdict("a", 1, "4b", "kept", None),       # the same clip said twice
        verdict("b", 1, "4b", "killed", None), verdict("c", 1, "2nd", "killed", None),
        verdict("d", 1, "4b", "killed", None, matched=False), verdict("d", 2, "4b", "kept", None),
        reason("a", 1, "kept"), reason("a", 2, "x"), reason("a", 2, "y"), reason("a", 3, "z"), reason("d", 1, "w"),
        reason("gone", 1, "v"), missed("a", note="m"), missed("a", note="n"), missed("c", none=True),
        missed("d", note="o"), missed("gone", note="p"))["totals"]
    assert totals == {
        "lines": 20, "batches": 4, "scored_batches": 2, "judged": 4, "kept": 2, "killed_4b": 2, "killed_2nd": 1,
        "precision": 50.0, "recall": 60.0, "recall_batches": 2, "missed": 2, "replays": 0, "replayable": 1,
        "kills_with_reason": 3, "left_out": ["d"], "last_verdict_at": "2026-01-02T10:00:00"}      # the time of a miss


def test_the_page_never_changes_what_it_was_given(evals: FakeEvals, monkeypatch: pytest.MonkeyPatch) -> None:
    rows = json.loads(json.dumps(RECORD))
    monkeypatch.setattr(ce, "read_record", lambda: rows)
    page = ce.dashboard_data()
    assert rows == json.loads(json.dumps(RECORD))
    assert page["totals"]["lines"] == len(RECORD)
