"""Pins batch_graph.py's final check, verify_batch, which says whether a batch is complete (Mike's order D3-1, roadmap
D3): the same before and after that code is cut into a module.

Each test runs the node on a made-up batch: its shorts, the posting queues, its registry entry and its Lane 3 plan are
files in pytest's temp folder (fake_batch.py). It compares all the node returns and prints. A step's time ("at") is the
one value not compared. Nothing live runs.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_batch_verify.py
"""
from __future__ import annotations

import json
from collections.abc import Generator
from pathlib import Path
from typing import Any

import pytest

import batch_graph as bg
from fake_batch import FakeBatch, Row, built, fake_batch, one_step, short, untimed

NODE = "verify_batch"
NO_ROWS = {"x-tweets": 0, "x-threads": 0, "x-polls": 0, "yt-posts": 0, "yt-text-polls": 0, "ig-single-image": 0}


@pytest.fixture(name="batch")
def made_up_batch(tmp_path: Path) -> Generator[FakeBatch]:
    with fake_batch(tmp_path) as batch:
        yield batch


def put_lanes(batch: FakeBatch, pipelines: dict[str, object], longform: bool = True) -> None:
    """The batch's registry entry, and its longform video in the queue."""
    batch.put(batch.registry, {"batches": [{"batch": "kaspa", "pipelines": pipelines}]})
    batch.put(batch.longs, {"longs": [{"id": "long-1", "batch": "kaspa" if longform else "nvidia"}]})


def verify(batch: FakeBatch, **extras: object) -> dict[str, Any]:
    return untimed(bg.verify_batch(batch.state(**extras)))


# ── the whole answer ────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_stub_reads_nothing(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put(batch.registry, {"batches": ["not an entry"]})
    assert verify(batch, stub="ok") == {"status": "done", "summary": {"stub": True}, **one_step(NODE, "stub")}
    assert capsys.readouterr().out == "[batch] verify_batch: stub\n"


def test_a_batch_with_all_three_lanes_home_is_done(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    put_lanes(batch, {"repurpose": "done"})
    batch.put_shorts(built(1), short(2, gate="deleted-4b"), built(3))
    batch.put_queue("clip-1", "clip-3")
    data = batch.root / "schedule-tweets" / "data"
    batch.put(data / "x-tweets.json", {"tweets": [{"batch": "kaspa"}, {"batch": "nvidia"}, {"batch": "kaspa"}]})
    batch.put(data / "ig-single-image.json", {"posts": [{"batch": "kaspa"}]})
    lanes = {"batch": "kaspa", "lane1_longform": "queued", "lane2_shorts": "published", "lane2_clips": 2,
             "lane3_repurpose": "done", "lane3_queued": {**NO_ROWS, "x-tweets": 2, "ig-single-image": 1}, "until": ""}
    assert verify(batch) == {"status": "done", "summary": lanes, **one_step(NODE, "ran")}
    assert capsys.readouterr().out == "[batch] verify_batch: ran\n"


def test_a_batch_that_is_not_complete_fails_with_the_whole_summary(batch: FakeBatch,
                                                                   capsys: pytest.CaptureFixture[str]) -> None:
    in_words = ('{"batch": "kaspa", "lane1_longform": "MISSING", "lane2_shorts": "not started", "lane2_clips": 0, '
                '"lane3_repurpose": "MISSING", "lane3_queued": {"x-tweets": 0, "x-threads": 0, "x-polls": 0, '
                '"yt-posts": 0, "yt-text-polls": 0, "ig-single-image": 0}, "until": ""}')
    error = f"batch NOT complete: {in_words}"
    assert verify(batch) == {"status": "failed", "error": error, "summary": json.loads(in_words),
                             **one_step(NODE, "failed", error)}
    assert capsys.readouterr().out == f"[batch] verify_batch: failed — {error}\n"


# ── lane 2 ──────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("rows", "queued", "phase", "stage", "clips"), [
    ([built(1), built(2)], ["clip-1", "clip-2"], "6-transcribed", "published", 2),
    ([short(1)], ["clip-1"], "2-cut", "published", 1),
    ([built(1), short(2, gate="deleted-2nd")], ["clip-1"], "6-transcribed", "published", 1),
    ([built(1), built(2), short(3)], ["clip-1"], "6-transcribed", "partially published (1/3 staged)", 3),
    ([built(1), built(2)], ["clip-9"], "6-transcribed", "partially published (0/2 staged)", 2),
    ([], ["clip-9"], "6-transcribed", "partially published (0/0 staged)", 0),
    ([built(1), built(2)], [], "6-transcribed", "built", 2),
    ([built(1), short(2)], [], "6-transcribed", "6-transcribed", 2),
    ([built(1), short(2)], [], None, "cut", 2),
    ([], [], "5B-desilenced", "5B-desilenced", 0),
    ([], [], "", "not started", 0),
    ([short(1, gate="deleted-4b")], [], None, "not started", 0),
])
def test_where_lane_two_stands(batch: FakeBatch, rows: list[Row], queued: list[str], phase: str | None, stage: str,
                               clips: int) -> None:
    put_lanes(batch, {"repurpose": "done"})
    batch.put_shorts(*rows, phase=phase)
    if queued:
        batch.put_queue(*queued)
    out = verify(batch)
    assert (out["summary"]["lane2_shorts"], out["summary"]["lane2_clips"]) == (stage, clips)
    assert out["status"] == ("done" if stage == "published" else "failed")


@pytest.mark.parametrize(("flag", "marker", "rows", "stage", "status"), [
    (True, "active", [], "skipped", "done"),
    (False, "skip", [], "skipped", "done"),
    (True, "skip", [short(1, gate="deleted-4b")], "skipped", "done"),
    (False, "active", [], "not started", "failed"),
    (True, "skip", [short(1)], "cut", "failed"),                # there are shorts all the same
    (True, "skip", [built(1)], "built", "failed"),
])
def test_shorts_are_skipped_by_the_flag_or_the_registry_when_there_are_none(
        batch: FakeBatch, flag: bool, marker: str, rows: list[Row], stage: str, status: str) -> None:
    put_lanes(batch, {"repurpose": "done", "shorts": marker})
    batch.put_shorts(*rows)
    out = verify(batch, skip_shorts=flag)
    assert (out["summary"]["lane2_shorts"], out["status"]) == (stage, status)


@pytest.mark.parametrize(("until", "said", "status"), [
    ("2nd", "2nd", "done"), ("", "", "failed"), (None, "", "failed")])
def test_a_run_scoped_with_until_need_not_finish_lane_two(batch: FakeBatch, until: str | None, said: str,
                                                          status: str) -> None:
    put_lanes(batch, {"repurpose": "done"})
    batch.put_shorts(short(1))
    out = verify(batch, until=until)
    assert (out["summary"]["until"], out["summary"]["lane2_shorts"], out["status"]) == (said, "cut", status)


# ── lanes 1 and 3 ───────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("queued", "skip", "stage", "status"), [
    (True, False, "queued", "done"), (True, True, "queued", "done"), (False, True, "skipped", "done"),
    (False, False, "MISSING", "failed"), (False, None, "MISSING", "failed")])
def test_lane_one_is_queued_or_skipped(batch: FakeBatch, queued: bool, skip: bool | None, stage: str,
                                       status: str) -> None:
    put_lanes(batch, {"repurpose": "done"}, longform=queued)
    out = verify(batch, until="2nd", skip_longform=skip)
    assert (out["summary"]["lane1_longform"], out["status"]) == (stage, status)


@pytest.mark.parametrize(("pipelines", "stage", "status"), [
    ({"repurpose": "done"}, "done", "done"), ({"repurpose": "partial"}, "partial", "failed"),
    ({"repurpose": None}, None, "failed"), ({}, "MISSING", "failed")])
def test_lane_three_must_be_done_whatever_the_scope(batch: FakeBatch, pipelines: dict[str, object], stage: str | None,
                                                    status: str) -> None:
    put_lanes(batch, pipelines)
    out = verify(batch, until="2nd")
    assert (out["summary"]["lane3_repurpose"], out["status"]) == (stage, status)
