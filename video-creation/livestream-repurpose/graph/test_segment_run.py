"""Tests what segment_run.py does with the values in which run.py's segments differ (Mike's order D3-1, roadmap D3): the
lane, what a resumed run that breaks says, and a record that asks for something else than its batch. test_run_cut.py and
test_run_tighten.py pin the rest, through run.py.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_segment_run.py
"""
from __future__ import annotations

from collections.abc import Generator, Mapping
from pathlib import Path
from typing import Any

import pytest

from fake_segments import FakeSegments, fake_segments
from segment_run import run_to_exit
from segment_start import SegmentStart

START = SegmentStart(state={"platform": "rumble"}, thread="post-long-1-rumble", banner="Post graph", batch="kaspa",
                     requested="long-1:rumble")


@pytest.fixture(name="repo")
def made_up_repo(tmp_path: Path) -> Generator[FakeSegments]:
    with fake_segments(tmp_path) as repo:
        yield repo


def report(final: Mapping[str, Any]) -> int:
    print(f"<report of {final['status']}>")
    return 5


def run(repo: FakeSegments, *, lane: int = 7, resume: bool = False, afresh: str | None = "batch") -> object:
    """The exit code."""
    with pytest.raises(SystemExit) as stop:
        run_to_exit(START, lane=lane, build_graph=repo.builder("post"), report=report, resume=resume, afresh=afresh)
    return stop.value.code


def test_the_record_has_the_lane_and_what_was_asked_for(repo: FakeSegments) -> None:
    repo.final = {"status": "done", "intake": {"slug": "kaspa"}, "post": {"platform": "rumble"}}
    assert run(repo, lane=7) == 5
    assert run(repo, lane=1) == 5
    post, intake = repo.records()
    assert (post["lane_name"], post["requested"], post["summary"]) == ("post", "long-1:rumble", {"platform": "rumble"})
    assert (intake["lane_name"], intake["requested"], intake["summary"]) == ("intake", "long-1:rumble", {"slug": "kaspa"})
    assert [invoked.given for invoked in repo.invoked] == [{"platform": "rumble"}] * 2


@pytest.mark.parametrize(("resume", "afresh", "hint"), [
    (True, "stream", "\n(--resume needs a thread that already has a checkpoint; run without --resume for a fresh stream.)\n"),
    (True, None, ""), (False, "stream", "")])
def test_what_a_run_that_breaks_says(repo: FakeSegments, capsys: pytest.CaptureFixture[str], resume: bool,
                                     afresh: str | None, hint: str) -> None:
    repo.final = ValueError("no checkpoint")
    with pytest.raises(ValueError, match="no checkpoint"):
        run(repo, resume=resume, afresh=afresh)
    assert capsys.readouterr().err == hint
    assert repo.records() == []
