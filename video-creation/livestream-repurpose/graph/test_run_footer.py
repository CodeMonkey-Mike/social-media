"""Pins the BATCH LANES footer at the end of six of run.py's reports (Mike's order D3-1, roadmap D3): when it comes, and that
it never changes how a run ends. The same before and after the code is cut into modules.

A finished run of a real batch ends in it, so a lane that is still pending is seen at the end of every subcommand. Each
report is called as run.py calls it, with the final state of a run that failed late: its shortest report that has a
summary.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_run_footer.py
"""
from __future__ import annotations

from collections.abc import Generator, Mapping
from pathlib import Path

import pytest

import run
from fake_batch import FakeBatch, fake_batch

FAILED = "GRAPH FAILED\n  too late\n"
FOOTER = """\
  --------------------------------------------------------------------
  BATCH LANES · kaspa
    lane 1 longform : PENDING
    lane 2 shorts   : PENDING (no clip-plan)
    lane 3 repurpose: done
  ** STILL PENDING: lane1, lane2 — the batch is NOT done. `run.py batch --batch kaspa --resume` drives every lane to the end.
  --------------------------------------------------------------------
"""
# Each report with a footer: the key of its summary in the final state, and the summary's key for the batch.
REPORTS = [("intake", "slug"), ("cut", "batch"), ("tighten", "batch"), ("finish", "batch"), ("publish", "batch"),
           ("repurpose", "batch")]


@pytest.fixture(name="batch")
def made_up_batch(tmp_path: Path) -> Generator[FakeBatch]:
    with fake_batch(tmp_path) as batch:
        batch.put_lane3("done")
        yield batch


def report(segment: str, summary: object, capsys: pytest.CaptureFixture[str]) -> tuple[int, str]:
    """The exit code and the text of a report of a run that failed."""
    final: Mapping[str, object] = {"status": "failed", "error": "too late", segment: summary}
    code = getattr(run, f"report_{segment}")(final)
    return code, capsys.readouterr().out


@pytest.mark.parametrize(("segment", "key"), REPORTS)
def test_the_footer_of_a_registered_batch(batch: FakeBatch, capsys: pytest.CaptureFixture[str], segment: str,
                                          key: str) -> None:
    assert report(segment, {key: "kaspa"}, capsys) == (1, FAILED + FOOTER)


@pytest.mark.parametrize(("segment", "key"), REPORTS)
def test_no_footer_after_a_stub_a_sandbox_or_an_unknown_batch(batch: FakeBatch, capsys: pytest.CaptureFixture[str],
                                                              segment: str, key: str) -> None:
    other = "batch" if key == "slug" else "slug"
    for summary in ({key: "kaspa", "stub": True}, {key: "kaspa", "sandbox": True}, {key: "monero"}, {key: ""}, {}, None,
                    {other: "kaspa"}):
        assert report(segment, summary, capsys) == (1, FAILED)


def test_an_error_on_the_way_to_the_footer_changes_nothing(batch: FakeBatch,
                                                           capsys: pytest.CaptureFixture[str]) -> None:
    assert report("cut", "no summary", capsys) == (1, FAILED)
    batch.put(batch.registry, {"batches": ["no entry"]})
    assert report("cut", {"batch": "kaspa"}, capsys) == (1, FAILED)
    batch.put_lane3("done")
    batch.put(batch.progress, {"clips": ["no short"]})      # what the footer itself needs is broken: it says so
    code, said = report("cut", {"batch": "kaspa"}, capsys)
    assert code == 1
    assert said.startswith(FAILED + "  (lanes footer unavailable: ")


def test_a_post_has_no_footer(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    code, said = report("post", {"batch": "kaspa"}, capsys)
    assert code == 1
    assert "BATCH LANES" not in said
