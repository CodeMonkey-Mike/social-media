"""Pins the four nodes of batch_graph.py that are one segment of run.py each: intake, lane2_cut, lane2_tighten and
lane2_finish (Mike's order D3-1, roadmap D3): what each one starts, when it has nothing to do, and what on disk it goes
by, the same before and after that code is cut into a module.

Each test runs a node on a made-up batch, and compares all it returns and the whole text it prints, stand-ins included
(fake_batch.py): no segment runs. Every reading of progress.json is a line in that text too, so when a node looks at it
is pinned as well. A step's time ("at") is the one value not compared.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_batch_segments.py
"""
from __future__ import annotations

from collections.abc import Generator
from pathlib import Path
from typing import Any

import pytest

import batch_graph as bg
from fake_batch import Answer, FakeBatch, Row, built, fake_batch, failure, one_step, says, short, untimed

NODES = {"intake": bg.intake, "lane2_cut": bg.lane2_cut, "lane2_tighten": bg.lane2_tighten,
         "lane2_finish": bg.lane2_finish}
LOOKS = "<beat intake: checking intake artifacts>"
READS = "<reads progress.json>"
LONG, TAIL = "x" * 500 + "y" * 1200, "y" * 1200


@pytest.fixture(name="batch")
def made_up_batch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[FakeBatch]:
    read_text = Path.read_text

    with fake_batch(tmp_path) as batch:
        def noted(path: Path, encoding: str | None = None, errors: str | None = None) -> str:
            if path == batch.progress:
                print(READS)
            return read_text(path, encoding, errors)
        monkeypatch.setattr(Path, "read_text", noted)
        yield batch


def run(batch: FakeBatch, node: str, **extras: object) -> dict[str, Any]:
    state = batch.state(**extras)
    batch.given.clear()
    out = untimed(NODES[node](state))
    assert all(given is state for given in batch.given)
    assert batch.answers == []                      # every segment that was planned did run
    return out


def said(capsys: pytest.CaptureFixture[str]) -> list[str]:
    return capsys.readouterr().out.splitlines()


def segment(node: str, *args: str) -> str:
    return f"<{node} segment {list(args)}>"


def failed(node: str, error: str) -> str:
    """The text of a failed step, as lines."""
    return f"[batch] {node}: failed — {error}"


# ── the stub ────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("node", "args"), [
    ("intake", ["--source", "stub.mkv"]), ("lane2_cut", ["cut", "--batch", "kaspa"]),
    ("lane2_tighten", ["tighten", "--batch", "kaspa"]), ("lane2_finish", ["finish", "--batch", "kaspa"])])
def test_a_stub_only_runs_the_stub_segment(batch: FakeBatch, capsys: pytest.CaptureFixture[str], node: str,
                                           args: list[str]) -> None:
    batch.put_shorts(built(1), phase="6-transcribed")       # the three later ones would have nothing to do
    first = [LOOKS] if node == "intake" else []
    extras = {"source": "night.mkv", "min_sil": 0.8, "shorts_min_sil": 0.4, "skip_longform": True}     # none is used
    batch.answers = [says(0, "STUB ok")]
    assert run(batch, node, stub="ok", **extras) == one_step(node, "stub")
    assert said(capsys) == [*first, segment(node, *args), f"[batch] {node}: stub"]
    batch.answers = [says(1, "STUB fail")]
    assert run(batch, node, stub="fail", **extras) == failure(node, "STUB fail")
    assert said(capsys) == [*first, segment(node, *args), failed(node, "STUB fail")]


# ── intake ──────────────────────────────────────────────────────────────────────────────────────────────────────────
ARTIFACTS = ("video", "text", "words", "longs")
NO_SOURCE = "intake artifacts are missing and no --source was given; pass the recording path to run the intake graph"


def make(batch: FakeBatch, *artifacts: str, folder: str = "kaspa") -> None:
    """The intake's artifacts, for a recording in media/<folder>."""
    name = f"{folder} LOW BPS VERTICAL"
    files: dict[str, tuple[Path, object]] = {
        "video": (batch.root / "media" / folder / f"{name}.mp4", "video"),
        "text": (batch.root / "transcripts" / name / f"{name}_plain.txt", "text"),
        "words": (batch.root / "transcripts" / name / f"{name}.json", "words"),
        "longs": (batch.longs, {"longs": [{"id": "long-1", "batch": "kaspa"}]})}
    for artifact in artifacts:
        batch.put(*files[artifact])


def makes(batch: FakeBatch, *artifacts: str, rc: int = 0, text: str = "", folder: str = "kaspa") -> Answer:
    """An intake segment that leaves these artifacts."""
    def segment_ran() -> tuple[int, str]:
        make(batch, *artifacts, folder=folder)
        return rc, text
    return segment_ran


@pytest.mark.parametrize(("there", "extras"), [
    (ARTIFACTS, {}), (ARTIFACTS, {"source": "elsewhere/raw.mkv", "media_dir": "media/kaspa"}),
    (ARTIFACTS[:3], {"skip_longform": True})])
def test_an_intake_with_its_artifacts_on_disk_is_skipped(batch: FakeBatch, capsys: pytest.CaptureFixture[str],
                                                         there: tuple[str, ...], extras: dict[str, object]) -> None:
    make(batch, *there)
    if "media_dir" in extras:
        extras = {**extras, "media_dir": str(batch.root / "media" / "kaspa")}
    assert run(batch, "intake", **extras) == one_step("intake", "skipped", "artifacts on disk")
    assert said(capsys) == [LOOKS, "[batch] intake: skipped — artifacts on disk"]


@pytest.mark.parametrize("missing", ARTIFACTS)
@pytest.mark.parametrize("source", [None, ""])
def test_with_one_artifact_missing_and_no_recording_the_intake_fails(
        batch: FakeBatch, capsys: pytest.CaptureFixture[str], missing: str, source: str | None) -> None:
    make(batch, *(a for a in ARTIFACTS if a != missing))
    assert run(batch, "intake", source=source) == failure("intake", NO_SOURCE)
    assert said(capsys) == [LOOKS, failed("intake", NO_SOURCE)]


@pytest.mark.parametrize(("extras", "options", "makes_what"), [
    ({}, ["--min-sil", "0.5"], ARTIFACTS),
    ({"min_sil": 0.8, "skip_longform": False}, ["--min-sil", "0.8"], ARTIFACTS),
    ({"skip_longform": True}, ["--min-sil", "0.5", "--skip-longform"], ARTIFACTS[:3])])
def test_the_intake_of_a_recording_ends_with_its_artifacts_on_disk(
        batch: FakeBatch, capsys: pytest.CaptureFixture[str], extras: dict[str, object], options: list[str],
        makes_what: tuple[str, ...]) -> None:
    source = str(batch.root / "media" / "Kaspa Night" / "raw.mkv")
    make(batch, *ARTIFACTS[:3])                     # another folder's: this recording has none yet
    batch.answers = [makes(batch, *makes_what, folder="Kaspa Night")]
    assert run(batch, "intake", source=source, **extras) == one_step("intake", "ran")
    assert said(capsys) == [LOOKS, segment("intake", "--source", source, *options), "[batch] intake: ran"]


@pytest.mark.parametrize(("rc", "leaves"), [(3, ARTIFACTS), (0, ()), (0, ARTIFACTS[:3]), (0, ARTIFACTS[1:])])
def test_an_intake_that_fails_or_leaves_an_artifact_out_stops_the_run(
        batch: FakeBatch, capsys: pytest.CaptureFixture[str], rc: int, leaves: tuple[str, ...]) -> None:
    source = str(batch.root / "media" / "kaspa" / "raw.mkv")
    batch.answers = [makes(batch, *leaves, rc=rc, text=LONG)]
    error = f"intake graph exit {rc} or artifacts still missing; tail:\n{TAIL}"
    assert run(batch, "intake", source=source) == failure("intake", error)
    assert said(capsys) == [LOOKS, segment("intake", "--source", source, "--min-sil", "0.5"),
                            *failed("intake", error).splitlines()]


# ── the three that go by progress.json ──────────────────────────────────────────────────────────────────────────────
def writes(batch: FakeBatch, *rows: Row, rc: int = 0, text: str = "", **extras: object) -> Answer:
    """A segment that leaves progress.json like this."""
    def segment_ran() -> tuple[int, str]:
        batch.put_shorts(*rows, **extras)
        return rc, text
    return segment_ran


@pytest.mark.parametrize(("node", "rows", "extras", "reads", "detail"), [
    ("lane2_cut", [short(1, "4-cut")], {}, 1, "progress.json past cut"),
    ("lane2_tighten", [short(1)], {"phase": "5B-desilenced"}, 2, "phase 5B-desilenced"),
    ("lane2_tighten", [], {"phase": "6-transcribed"}, 2, "phase 6-transcribed"),
    ("lane2_tighten", [short(1), built(2)], {"phase": "4-cut"}, 3, "phase 4-cut"),
    ("lane2_tighten", [short(1, "7-render")], {}, 3, "phase None"),
    ("lane2_finish", [short(1)], {"phase": "6-transcribed"}, 2, "phase 6-transcribed"),
    ("lane2_finish", [short(1, "7-render"), short(2)], {"phase": "5B-desilenced"}, 3, "phase 5B-desilenced")])
def test_a_segment_whose_work_is_on_disk_is_skipped(
        batch: FakeBatch, capsys: pytest.CaptureFixture[str], node: str, rows: list[Row], extras: dict[str, object],
        reads: int, detail: str) -> None:
    batch.put_shorts(*rows, **extras)
    assert run(batch, node) == one_step(node, "skipped", detail)
    assert said(capsys) == [*[READS] * reads, f"[batch] {node}: skipped — {detail}"]


def test_the_cut_leaves_its_clips_in_progress_json(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put_shorts()                              # a file with no clips in it: not cut yet
    batch.answers = [writes(batch, short(1), short(2), short(3))]
    assert run(batch, "lane2_cut") == one_step("lane2_cut", "ran", "3 clips cut")
    assert said(capsys) == [READS, segment("lane2_cut", "cut", "--batch", "kaspa"), READS, READS,
                            "[batch] lane2_cut: ran — 3 clips cut"]


@pytest.mark.parametrize(("node", "extras", "args", "before", "after", "detail"), [
    ("lane2_tighten", {}, ["tighten", "--batch", "kaspa", "--min-sil", "0.25"], "4-cut", "5B-desilenced",
     "5B-desilenced"),
    ("lane2_tighten", {"shorts_min_sil": 0.4, "min_sil": 0.8}, ["tighten", "--batch", "kaspa", "--min-sil", "0.4"],
     "7-built", "5B-desilenced", "5B-desilenced"),
    ("lane2_finish", {"shorts_min_sil": 0.4}, ["finish", "--batch", "kaspa"], "5B-desilenced", "6-transcribed",
     "6-transcribed, render-assets staged")])
def test_a_segment_is_done_when_progress_json_has_its_phase(
        batch: FakeBatch, capsys: pytest.CaptureFixture[str], node: str, extras: dict[str, object], args: list[str],
        before: str, after: str, detail: str) -> None:
    batch.put_shorts(short(1), short(2, "5B-desilenced", gate="PASS"), phase=before)    # only the phase of a clip counts
    batch.answers = [writes(batch, short(1), phase=after)]
    assert run(batch, node, **extras) == one_step(node, "ran", detail)
    assert said(capsys) == [READS, READS, segment(node, *args), READS, f"[batch] {node}: ran — {detail}"]


@pytest.mark.parametrize(("node", "args", "rc", "rows", "after", "reads", "says_what"), [
    ("lane2_cut", ["cut", "--batch", "kaspa"], 2, [short(1)], {}, 0, "cut graph exit 2; tail:"),
    ("lane2_cut", ["cut", "--batch", "kaspa"], 0, [], {}, 1, "cut graph exit 0; tail:"),
    ("lane2_tighten", ["tighten", "--batch", "kaspa", "--min-sil", "0.25"], 1, [short(1)], {"phase": "5B-desilenced"},
     1, "tighten graph exit 1; phase '5B-desilenced'; tail:"),
    ("lane2_tighten", ["tighten", "--batch", "kaspa", "--min-sil", "0.25"], 0, [built(1)], {"phase": "6-transcribed"},
     2, "tighten graph exit 0; phase '6-transcribed'; tail:"),
    ("lane2_finish", ["finish", "--batch", "kaspa"], 1, [short(1)], {"phase": "6-transcribed"}, 1,
     "finish graph exit 1; phase '6-transcribed'; tail:"),
    ("lane2_finish", ["finish", "--batch", "kaspa"], 0, [built(1)], {}, 2, "finish graph exit 0; phase None; tail:")])
def test_a_segment_that_fails_or_leaves_nothing_on_disk_stops_the_run(
        batch: FakeBatch, capsys: pytest.CaptureFixture[str], node: str, args: list[str], rc: int, rows: list[Row],
        after: dict[str, object], reads: int, says_what: str) -> None:
    batch.answers = [writes(batch, *rows, rc=rc, text=LONG, **after)]       # nor is there a progress.json before it
    error = f"{says_what}\n{TAIL}"
    assert run(batch, node) == failure(node, error)
    looks_first = [READS] if node == "lane2_cut" else [READS, READS]
    assert said(capsys) == [*looks_first, segment(node, *args), *[READS] * reads, *failed(node, error).splitlines()]
