"""Pins batch_graph.py's publishing step, lane2_publish, which stages a batch's built shorts in the posting queue: what
is staged, what the publish-meta-author is asked, letter for letter, and under which date (Mike's order D3-1, roadmap
D3): the same before and after that code is cut into a module.

Each test runs the node on a made-up batch, and compares all it returns and the whole text it prints, stand-ins included
(fake_batch.py): no agent and no publish segment runs, and the real queue is never opened. A step's time ("at") is the
one value not compared.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_batch_publish.py
"""
from __future__ import annotations

from collections.abc import Generator
from pathlib import Path
from typing import Any

import pytest

import batch_graph as bg
from fake_batch import Answer, FakeBatch, Row, built, fake_batch, failure, one_step, says, short, untimed

NODE = "lane2_publish"
STUB_SEGMENT = "<lane2_publish segment ['publish', '--batch', 'kaspa']>"
AGENT = ["<beat lane2_publish: publish-meta-author drafting hooks/captions/tags>",
         "<lane2_publish agent publish-meta-author, log agent-publish-meta-kaspa.log, marker None>"]


@pytest.fixture(name="batch")
def made_up_batch(tmp_path: Path) -> Generator[FakeBatch]:
    with fake_batch(tmp_path) as batch:
        yield batch


def publish(batch: FakeBatch, **extras: object) -> dict[str, Any]:
    state = batch.state(**extras)
    batch.given.clear()
    out = untimed(bg.lane2_publish(state))
    assert all(given is state for given in batch.given)
    assert batch.answers == []                      # every agent and segment that was planned did run
    return out


def said(capsys: pytest.CaptureFixture[str]) -> list[str]:
    return capsys.readouterr().out.splitlines()


def segment(date: str) -> str:
    return f"<lane2_publish segment ['publish', '--batch', 'kaspa', '--date', '{date}']>"


def meta(*slugs: object) -> dict[str, Any]:
    return {"clips": [{"slug": slug, "title": "Más 🚀"} for slug in slugs]}


def stages(batch: FakeBatch, *slugs: str, rc: int = 0, text: str = "", ident: str = "short-20260910-1") -> Answer:
    """A publish segment after which these shorts are in the posting queue."""
    def run() -> tuple[int, str]:
        batch.put_queue(*slugs, ident=ident)
        return rc, text
    return run


def writes_meta(batch: FakeBatch, data: object, rc: int = 0, text: str = "written") -> Answer:
    def run() -> tuple[int, str]:
        batch.put(batch.meta, data)
        return rc, text
    return run


# ── the stub ────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_stub_only_runs_the_stub_segment(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put_shorts(built(1))
    batch.answers = [says(0, "STUB ok")]
    assert publish(batch, stub="ok") == one_step(NODE, "stub")
    assert said(capsys) == [STUB_SEGMENT, "[batch] lane2_publish: stub"]
    batch.answers = [says(1, "STUB fail publish")]
    assert publish(batch, stub="fail") == failure(NODE, "STUB fail publish")
    assert said(capsys) == [STUB_SEGMENT, "[batch] lane2_publish: failed — STUB fail publish"]


# ── what is new to stage ────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("rows", "queued", "count"), [
    ([built(1), built(2)], ["clip-1", "clip-2", "clip-9"], 3),
    ([built(1), short(2), short(3, "7-built", gate="FAIL")], ["clip-1"], 1),
    ([short(1)], [], 0),
    ([], [], 0),
])
def test_with_nothing_new_the_step_is_skipped(batch: FakeBatch, capsys: pytest.CaptureFixture[str], rows: list[Row],
                                              queued: list[str], count: int) -> None:
    if rows:
        batch.put_shorts(*rows)
        batch.put_queue(*queued)
    detail = f"{count} queued, nothing new to stage"
    assert publish(batch) == one_step(NODE, "skipped", detail)
    assert said(capsys) == [f"[batch] lane2_publish: skipped — {detail}"]


def test_a_late_short_is_staged_after_the_others_and_needs_no_agent_when_the_meta_file_has_it(
        batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put_shorts(built(1), built(2), short(3), built(4))
    batch.put_queue("clip-1", "clip-4")
    batch.put(batch.meta, {"clips": ["no entry", {"title": "no slug"}, *meta("clip-2")["clips"]]})
    batch.answers = [stages(batch, "clip-1", "clip-2", "clip-4")]
    detail = "staged 1 clip(s) under date 2026-09-10; 3 queued total"
    assert publish(batch) == one_step(NODE, "ran", detail)
    assert said(capsys) == [segment("2026-09-10"), f"[batch] lane2_publish: ran — {detail}"]


# ── the publish-meta-author ─────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("before", [None, "{cut off", "null", "", {}, {"clips": None}, {"clips": []}, meta("clip-1")])
def test_the_author_is_asked_once_when_the_meta_file_lacks_a_new_short(
        batch: FakeBatch, capsys: pytest.CaptureFixture[str], before: object) -> None:
    batch.put_shorts(built(1), built(2))
    if before is not None:
        batch.put(batch.meta, before)
    batch.answers = [writes_meta(batch, meta("clip-1", "clip-2"), rc=1), stages(batch, "clip-1", "clip-2")]
    detail = "staged 2 clip(s) under date 2026-12-23; 2 queued total"
    assert publish(batch) == one_step(NODE, "ran", detail)      # the agent's exit code is not looked at, the file is
    assert said(capsys) == [*AGENT, segment("2026-12-23"), f"[batch] lane2_publish: ran — {detail}"]


def test_the_authors_prompt_letter_for_letter(batch: FakeBatch) -> None:
    batch.put_shorts(built(1))
    batch.answers = [writes_meta(batch, meta("clip-1")), stages(batch, "clip-1")]
    publish(batch)
    folder = batch.root / "shorts" / "kaspa"
    assert batch.prompts == [
        f"Author or EXTEND `{folder}\\publish-meta.json` for batch `kaspa` per `video-creation/PUBLISH-SHORTS.md`: an "
        "entry (slug, title, hook, caption, tags) for EVERY clip that is 7-built with a PASS gate in "
        f"`{folder}\\progress.json`. Keep existing entries exactly as they are. No em dashes."]


@pytest.mark.parametrize(("after", "lacking"), [
    (None, "['clip-1', 'clip-3']"), ("{cut off", "['clip-1', 'clip-3']"), ("null", "['clip-1', 'clip-3']"),
    (meta("clip-1", "clip-2"), "['clip-3']")])
def test_a_meta_file_that_still_lacks_a_short_fails_the_step_and_nothing_is_staged(
        batch: FakeBatch, capsys: pytest.CaptureFixture[str], after: object, lacking: str) -> None:
    batch.put_shorts(built(1), built(2), built(3))
    batch.put_queue("clip-2")
    text = "x" * 500 + "y" * 800
    batch.answers = [says(7, text) if after is None else writes_meta(batch, after, 7, text)]
    error = (f"publish-meta-author exit 7; publish-meta.json still lacks {lacking}. tail: " + "y" * 800)
    assert publish(batch) == failure(NODE, error)
    assert said(capsys) == [*AGENT, f"[batch] lane2_publish: failed — {error}"]


def test_a_meta_file_that_is_a_list_stops_the_run(batch: FakeBatch) -> None:
    batch.put_shorts(built(1))
    batch.put(batch.meta, [{"slug": "clip-1"}])
    with pytest.raises(AttributeError, match="'list' object has no attribute 'get'"):
        bg.lane2_publish(batch.state())


# ── the date ────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("ident", "given", "used"), [
    ("short-20260910-1", "2026-10-01", "2026-09-10"),
    ("no date in here", "2026-10-01", "2026-10-01"),
    (None, "2026-10-01", "2026-10-01"),
    (None, "", "2026-12-23"),
    (None, None, "2026-12-23"),
])
def test_the_date_is_the_first_one_staged_then_the_given_one_then_today(
        batch: FakeBatch, capsys: pytest.CaptureFixture[str], ident: str | None, given: str | None, used: str) -> None:
    batch.put_shorts(short(1), built(2))
    batch.put(batch.meta, meta("clip-2"))
    if ident is not None:
        batch.put_queue("clip-1", ident=ident)      # staged before, whatever its row says now
    # the segment stages under an id of its own: the date was read before it ran
    batch.answers = [stages(batch, "clip-1", "clip-2", ident="short-20300101-1")]
    detail = f"staged 1 clip(s) under date {used}; 2 queued total"
    assert publish(batch, publish_date=given) == one_step(NODE, "ran", detail)
    assert said(capsys)[0] == segment(used)


def test_today_is_the_day_the_author_is_done(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put_shorts(built(1))

    def past_midnight() -> tuple[int, str]:
        batch.day = "2026-12-24"
        batch.put(batch.meta, meta("clip-1"))
        return 0, "written"
    batch.answers = [past_midnight, stages(batch, "clip-1")]
    publish(batch)
    assert segment("2026-12-24") in said(capsys)


# ── the segment ─────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("rc", "staged", "missing"), [
    (1, ["clip-1", "clip-2"], "[]"), (0, ["clip-2"], "['clip-1']"), (0, [], "['clip-1', 'clip-2']"),
    (3, [], "['clip-1', 'clip-2']")])
def test_a_segment_that_fails_or_stages_too_little_fails_the_step(
        batch: FakeBatch, capsys: pytest.CaptureFixture[str], rc: int, staged: list[str], missing: str) -> None:
    batch.put_shorts(built(1), built(2))
    batch.put(batch.meta, meta("clip-1", "clip-2"))
    batch.answers = [stages(batch, *staged, rc=rc, text="x" * 500 + "y" * 1200)]
    error = f"publish graph exit {rc}; not staged: {missing}; tail: " + "y" * 1200
    assert publish(batch) == failure(NODE, error)
    assert said(capsys) == [segment("2026-12-23"), f"[batch] lane2_publish: failed — {error}"]
