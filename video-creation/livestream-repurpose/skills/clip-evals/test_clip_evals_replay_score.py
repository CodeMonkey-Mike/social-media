"""Pins how clip_evals.py scores the replays of old transcripts (order D3-1): which files of the replays' folder count,
each pick against Mike's verdicts, the sums per prompt version and model, and how far the replays of one prompt agree.
Made-up replays in a temp folder (fake_evals.py, fake_record.py).

Run: python -m pytest -q -p no:cacheprovider \
         video-creation/livestream-repurpose/skills/clip-evals/test_clip_evals_replay_score.py
"""
from __future__ import annotations

import json
from collections.abc import Generator
from pathlib import Path
from typing import Any

import pytest

import clip_evals as ce
from fake_evals import FakeEvals, Row, clip, fake_evals
from fake_record import RECORD, REPLAYS, missed, put_record, put_replays, replay, verdict

NEW = "no verdict on record (new territory)"
JUDGED = [verdict("b", 1, "4b", "kept", None, slug="one", segments=[[0, 60]]),
          verdict("b", 1, "2nd", "killed", None),        # a 2nd gate kill may judge the edit: the choice stays kept
          verdict("b", 2, "4b", "killed", None, slug="two", segments=[[100, 160]]),
          verdict("b", 3, "4b", "killed", None, slug="three", segments=[[200, 240], [300, 320]]),
          verdict("b", 4, "2nd", "kept", None, slug="four", segments=[[500, 560]]),
          verdict("b", 5, "4b", "killed", None, slug="five", segments=[[600, 660]], matched=False),
          verdict("other", 6, "4b", "kept", None, slug="six", segments=[[700, 760]])]


@pytest.fixture(autouse=True)
def evals(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[FakeEvals]:
    with fake_evals(monkeypatch, tmp_path) as made_up:
        yield made_up


def score(replayed: Row, lines: list[Row]) -> Row:
    return ce.score_replay(replayed, ce.clip_table(lines), ce.miss_table(lines))


# ── the files ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_replays_are_read_by_name_and_only_a_plan_counts(
        evals: FakeEvals, capsys: pytest.CaptureFixture[str]) -> None:
    assert ce.load_replays() == [] and not (evals.root / "evals").exists()
    put_replays(evals, REPLAYS)
    evals.put("evals/replays/broken.json", "not json")
    evals.put("evals/replays/old.invalid.json", '{"batch": "demo", "plan": {"clips": []}, "file": "said by the file"}')
    evals.put("evals/replays/deeper/demo.json", '{"batch": "demo", "plan": {"clips": []}}')
    names = ["demo--bbbbbbbbbbbb--r1.json", "demo--bbbbbbbbbbbb--r2.json", "demo--unknown--r1.json"]
    loaded = ce.load_replays()
    assert [r["file"] for r in loaded] == [*names, "late--bbbbbbbbbbbb--r1.json", "nowhere--bbbbbbbbbbbb--r1.json",
                                           "old.invalid.json"]
    assert json.dumps(loaded[0]) == json.dumps({**json.loads(json.dumps(REPLAYS[names[0]])), "file": names[0]})
    assert capsys.readouterr() == ("", "[clip-evals] WARNING: broken.json is not JSON, skipped\n")
    assert [r["file"] for r in ce.load_replays("demo")] == [*names, "old.invalid.json"]
    assert ce.load_replays("gone") == [] and evals.watch.files() == set()


# ── one replay ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_replay_is_scored_pick_by_pick() -> None:
    replayed = {**replay("b", "v", clip(1, "a", (0, 50), (100, 115)), clip(2, "b", (110, 160), (205, 215)),
                         clip(3, "c", (0, 0)), clip(4, "d", (500, 560)), clip(5, "e", (600, 660)),
                         clip(6, "f", (700, 760))), "file": "x.json"}
    result = score(replayed, JUDGED)
    details = [{"slug": slug, "title": f"{slug} title", "seconds": seconds, "segments": segments, "kind": kind,
                "match": match, "reuses_killed": reused, "result": text}
               for slug, seconds, segments, kind, match, reused, text in (
        ("a", 65.0, [[0.0, 50.0], [100.0, 115.0]], "hit", 1, [{"clip_id": 2, "seconds": 15.0}],
         "matches kept clip 1 (one); also reuses 15 s of killed clip 2"),
        ("b", 60.0, [[110.0, 160.0], [205.0, 215.0]], "bad", 2, [{"clip_id": 3, "seconds": 10.0}],
         "re-picks KILLED clip 2 (two); also reuses 10 s of killed clip 3"),
        ("d", 60.0, [[500.0, 560.0]], "unjudged", None, [], NEW), ("e", 60.0, [[600.0, 660.0]], "unjudged", None, [], NEW),
        ("f", 60.0, [[700.0, 760.0]], "unjudged", None, [], NEW))]
    expected = {"file": "x.json", "batch": "b", "prompt_version": "v", "model": "fable/max", "picks": 5, "hit": 1,
                "bad": 1, "found_miss": 0, "unjudged": 3, "kept_total": 1, "killed_total": 2, "kept_refound": {1},
                "killed_repicked": {2}, "reuses_killed": 2, "detail": details}
    assert list(result.items()) == list(expected.items())
    assert json.dumps(result["detail"]) == json.dumps(details)


@pytest.mark.parametrize(("segments", "kind", "text"), [
    (((100, 129),), "bad", "re-picks KILLED clip 2 (two)"),
    (((100, 110), (900, 960)), "unjudged", NEW + "; also reuses 10 s of killed clip 2"),
    (((100, 109.99), (900, 960)), "unjudged", NEW),
    (((149.5, 160), (229.4, 240), (900, 960)), "unjudged", NEW + "; also reuses 10 s of killed clip 2, 11 s of killed clip 3"),
    (((0, 60), (100, 160)), "hit", "matches kept clip 1 (one); also reuses 60 s of killed clip 2"),
    (((0, 15), (100, 160)), "bad", "re-picks KILLED clip 2 (two)"),       # clip 1 was killed at the 2nd gate only
])
def test_ten_seconds_of_a_killed_clip_are_flagged_whatever_the_pick_is(
        segments: tuple[tuple[float, float], ...], kind: str, text: str) -> None:
    result = score(replay("b", "v", clip(1, "x", *segments)), JUDGED)
    assert [(d["kind"], d["result"]) for d in result["detail"]] == [(kind, text)]
    assert result["reuses_killed"] == int("reuses" in text) and result[kind] == 1


def test_the_seconds_of_a_killed_clip_have_one_decimal() -> None:
    result = score(replay("b", "v", clip(1, "x", (100, 112.36), (900, 960))), JUDGED)
    assert result["detail"][0]["reuses_killed"] == [{"clip_id": 2, "seconds": 12.4}]


SPOT, STRETCHES = missed("b", start=1000.0, note="spot"), missed("b", spans=[[2000, 2100], [3000, 3010]], note="long")


@pytest.mark.parametrize(("pick", "note"), [
    ((1030, 1060), "spot"), ((1030.01, 1060), None), ((900, 970), "spot"), ((900, 969.99), None),   # 30 s around a time
    ((1990, 2010), "long"),                       # 10 s in common
    ((1950, 2009.9), None),                       # under 10 s, and under 0.3 of the shorter one
    ((1995, 2006), "long"),                       # 6 s of a pick of 11 s
    ((2997, 3003), "long"), ((2900, 3002.99), None), ((2900, 3003), "long"),   # 0.3 of a stretch of 10 s
])
def test_a_pick_finds_a_miss_near_its_time_or_in_one_of_its_stretches(pick: tuple[float, float], note: str | None) -> None:
    result = score(replay("b", "v", clip(1, "x", pick)), [SPOT, STRETCHES, missed("b", none=False, note="no time")])
    [found] = result["detail"]
    assert (found["kind"], found["result"], found["match"]) == (
        ("found_miss", f"finds a recorded miss ({note})", None) if note else ("unjudged", NEW, None))
    assert (result["found_miss"], result["unjudged"]) == ((1, 0) if note else (0, 1))


def test_the_first_miss_that_is_found_is_named_and_a_verdict_goes_before_a_miss() -> None:
    lines = [missed("b", start=1000.0), missed("b", start=1000.0, note="second"), *JUDGED, missed("b", start=10.0, note="z")]
    result = score(replay("b", "v", clip(1, "x", (1000, 1030)), clip(2, "y", (0, 60))), lines)
    assert [d["result"] for d in result["detail"]] == ["finds a recorded miss (no note)", "matches kept clip 1 (one)"]


@pytest.mark.parametrize(("replayed", "picks"), [
    ({}, 0), ({"plan": None}, 0), ({"plan": {"clips": None}}, 0), ({"plan": {"clips": [None, {}, {"segments": [[2, 1]]}]}}, 0),
    ({"batch": ["a list"], "plan": {"clips": [{"segments": []}]}}, 0), ({"plan": {"clips": [{"segments": [[1, 2]]}]}}, 1)])
def test_a_replay_that_says_little_is_scored_as_far_as_it_goes(replayed: Row, picks: int) -> None:
    result = score(replayed, JUDGED)
    assert (result["picks"], result["unjudged"], len(result["detail"]), result["file"]) == (picks, picks, picks, None)


@pytest.mark.parametrize(("replayed", "error"), [
    ({"plan": [1]}, AttributeError), ({"plan": {"clips": ["a text"]}}, AttributeError), ({"plan": {"clips": 5}}, TypeError),
    ({"batch": ["a list"], "plan": {"clips": [{"segments": [[1, 2]]}]}}, TypeError)])
def test_a_malformed_replay_breaks_its_score(replayed: Row, error: type[Exception]) -> None:
    with pytest.raises(error):
        score(replayed, JUDGED)


# ── all replays ─────────────────────────────────────────────────────────────────────────────────────────────────────
SUMS = [{"group": "bbbbbbbbbbbb | fable/max", "replays": 4, "picks": 9, "hit": 3, "bad": 1, "found_miss": 3, "unjudged": 2,
         "kept_total": 7, "killed_total": 2, "kept_refound": 3, "killed_repicked": 1, "reuses_killed": 1,
         "precision_on_judged": 85.7, "kept_refound_pct": 42.9, "killed_repicked_pct": 50.0},
        {"group": "unknown | unknown", "replays": 1, "picks": 2, "hit": 1, "bad": 0, "found_miss": 0, "unjudged": 1,
         "kept_total": 3, "killed_total": 1, "kept_refound": 1, "killed_repicked": 0, "reuses_killed": 0,
         "precision_on_judged": 100.0, "kept_refound_pct": 33.3, "killed_repicked_pct": 0.0}]


def test_the_replays_are_summed_per_prompt_version_and_model(evals: FakeEvals) -> None:
    put_replays(evals, REPLAYS)
    scored = ce.score_replays(RECORD)
    assert list(scored) == ["rows", "replays"]
    assert json.dumps(scored["rows"]) == json.dumps(SUMS)
    assert [(r["file"], r["kept_refound"], r["killed_repicked"]) for r in scored["replays"]] == [
        ("demo--bbbbbbbbbbbb--r1.json", [1], [2]), ("demo--bbbbbbbbbbbb--r2.json", [1], []),
        ("demo--unknown--r1.json", [3], []), ("late--bbbbbbbbbbbb--r1.json", [1], []),
        ("nowhere--bbbbbbbbbbbb--r1.json", [], [])]
    [late] = ce.score_replays(RECORD, "late")["replays"]
    assert late == scored["replays"][3]
    [no_picks] = ce.score_replays(RECORD, "gone")["rows"] or [None]
    assert no_picks is None


def test_the_sums_are_sorted_and_not_in_the_order_of_the_files(evals: FakeEvals) -> None:
    put_replays(evals, {"1.json": replay("b", "v2"), "2.json": replay("b", "v3"), "3.json": replay("b", "v1")})
    assert [g["group"] for g in ce.score_replays([])["rows"]] == ["v1 | fable/max", "v2 | fable/max", "v3 | fable/max"]


def test_clips_found_again_are_sorted_lists_in_the_sum_of_all_replays(evals: FakeEvals) -> None:
    lines = [verdict("b", n, "4b", "kept" if n % 2 else "killed", None, segments=[[n * 100, n * 100 + 60]])
             for n in range(1, 8)]
    picks = [clip(n, "x", (n * 100, n * 100 + 60)) for n in (7, 2, 5, 6, 1, 7)]
    put_replays(evals, {"r.json": replay("b", "v", *picks)})
    assert score(replay("b", "v", *picks), lines)["kept_refound"] == {1, 5, 7}
    [result] = ce.score_replays(lines)["replays"]
    assert (result["hit"], result["kept_refound"], result["killed_repicked"]) == (4, [1, 5, 7], [2, 6])
    put_replays(evals, {"none.json": replay("b", "empty")})
    assert [(g["precision_on_judged"], g["kept_refound_pct"]) for g in ce.score_replays(lines)["rows"]] == [
        (None, 0.0), (66.7, 75.0)]


def test_clips_found_again_are_sorted_by_number_not_as_a_set_holds_them(evals: FakeEvals) -> None:
    lines = [verdict("b", n, "4b", "kept", None, segments=[[n * 100, n * 100 + 60]]) for n in (8, 1, 16)]
    put_replays(evals, {"r.json": replay("b", "v", *(clip(n, "x", (n * 100, n * 100 + 60)) for n in (16, 8, 1)))})
    assert ce.score_replays(lines)["replays"][0]["kept_refound"] == [1, 8, 16]


def test_the_record_is_read_through_before_a_replay_file_is_opened(
        evals: FakeEvals, capsys: pytest.CaptureFixture[str]) -> None:
    evals.put("evals/replays/broken.json", "not json")
    with pytest.raises(KeyError, match="batch"):
        ce.score_replays([{"type": "verdict"}])
    assert capsys.readouterr().err == ""


# ── how far the replays of one prompt agree ─────────────────────────────────────────────────────────────────────────
def picks(*segments: tuple[float, float]) -> Row:
    return {"plan": {"clips": [clip(n, "x", s) for n, s in enumerate(segments)]}}


@pytest.mark.parametrize(("a", "b", "agreement"), [
    (picks((0, 60)), picks((0, 60)), 100.0), (picks((0, 60)), picks((100, 160)), 0.0),
    (picks((0, 60)), picks((30, 90)), 100.0),                        # half of the shorter one in common is enough
    (picks((0, 60)), picks(), None), ({}, picks((0, 60)), None), (picks((5, 5)), picks((0, 60)), None),
    ({"plan": None}, picks((0, 60)), None),
    (picks((100, 180)), picks((102, 178), (130, 150)), 66.7),        # a pick is paired once
    (picks((0, 100), (0, 40)), picks((0, 50), (0, 90)), 100.0),      # the closest pair first, not the first pair
    (picks((0, 60), (100, 160)), picks((5, 58), (300, 360), (5, 5)), 50.0),    # one without a segment is no pick
    (picks((0, 100), (0, 8)), picks((0, 30), (5, 105)), 100.0),       # the closest by IoU, not by the share in common
    (picks((0, 100), (0, 44)), picks((0, 45), (30, 130)), 100.0),     # the loosest pair would take both others' picks
])
def test_how_alike_the_picks_of_two_replays_are(a: Row, b: Row, agreement: float | None) -> None:
    assert (ce.pick_agreement(a, b), ce.pick_agreement(b, a)) == (agreement, agreement)


def run(batch: str, name: str, version: str | None, *segments: tuple[float, float]) -> Row:
    return {"batch": batch, "prompt_version": version, "model": "m", "file": name, **picks(*segments)}


def test_the_noise_is_one_row_per_batch_that_was_replayed_twice_under_one_prompt() -> None:
    runs = [run("b", "1", "v", (0, 60), (100, 160)), run("b", "2", "v", (5, 58), (300, 360), (5, 5)), run("b", "3", "v"),
            run("b", "4", "w", (0, 60)), run("a", "5", "v", (0, 60)), run("a", "6", "v", (0, 60)),
            run("a", "7", None), run("a", "8", None)]
    scored = [{"file": "1", "hit": 1, "bad": 1, "found_miss": 0}, {"file": "2", "hit": 0, "bad": 1, "found_miss": 2},
              {"file": "3", "hit": 0, "bad": 0, "found_miss": 0}, {"file": "5", "hit": 1, "bad": 0, "found_miss": 0}]
    rows = [("a", "v", "m", 2, [1, 1], 100.0, [100.0, None], None), ("a", None, "m", 2, [0, 0], None, [None, None], None),
            ("b", "v", "m", 3, [2, 3, 0], 50.0, [50.0, 66.7, None], 16.7)]
    keys = ("batch", "prompt_version", "model", "runs", "picks", "agreement", "precisions", "precision_spread")
    assert json.dumps(ce.noise_table(runs, scored)) == json.dumps([dict(zip(keys, row, strict=True)) for row in rows])
    assert ce.noise_table([], []) == ce.noise_table(runs[3:5], scored) == []


def test_a_noise_table_of_the_replays_on_disk(evals: FakeEvals) -> None:
    put_record(evals, RECORD)
    put_replays(evals, REPLAYS)
    row: dict[str, Any] = {
        "batch": "demo", "prompt_version": "bbbbbbbbbbbb", "model": "fable/max", "runs": 2, "picks": [6, 2],
        "agreement": 57.1, "precisions": [75.0, 100.0], "precision_spread": 25.0}
    assert ce.noise_table(ce.load_replays(), ce.score_replays(ce.read_record())["replays"]) == [row]
