"""Pins `run.py finish` (Mike's order D3-1, roadmap D3): its options, the state it hands the graph, what it prints, what it
writes and how it ends, the same before and after its code is cut into modules. What it refuses: test_run_finish_refusals.py.

Every call goes through run.py's table of subcommands, in a made-up repo with stand-ins for all it reaches outside
(fake_segments.py). The checks of the clips and of the filler plan are finish_batch.py's own, for real.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_run_finish.py
"""
from __future__ import annotations

import os
import sys
from collections.abc import Generator
from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest

from fake_segments import REAL_REPO, FakeSegments, fake_segments, one_state

TOOLING = REAL_REPO / "video-creation" / "shorts" / "_tooling"
RULE = "-" * 60 + "\n"
PROBES = "<ffprobe: the length of halving-tightened-desilenced.mp4>\n<ffprobe: the length of etf-tightened.mp4>\n"
KEPT: list[dict[str, Any]] = [
    {"n": 1, "slug": "halving", "phase": "5B-desilenced", "gate": "awaiting-2nd-review"},
    {"n": 4, "slug": "etf", "phase": "5C-final", "output_mp4": "etf/etf-tightened.mp4"}]
# Two clips Mike deleted at a gate, and one without a slug: none of them is finished.
PROGRESS = {"phase": "5B-desilenced", "clips": [
    KEPT[0], {"n": 2, "slug": "rates", "phase": "cut", "gate": "deleted-4b"}, {"n": 3, "phase": "cut"},
    {"n": 5, "slug": "", "phase": "cut"}, {"n": 6, "slug": "mining", "gate": "deleted-2nd"}, KEPT[1]]}
FILLERS = {"clips": [{"slug": "halving", "spans": [{"start": 1, "end": 2.3456}, {"start": 5.5, "end": 6}]}]}
EXPECTED = [{"n": 1, "slug": "halving", "base_s": 40.123, "removed_s": 1.846, "n_spans": 2},
            {"n": 4, "slug": "etf", "base_s": 21.5, "removed_s": 0.0, "n_spans": 0}]
PASSED_THROUGH = [{**EXPECTED[0], "removed_s": 0.0, "n_spans": 0}, EXPECTED[1]]
STATE_KEYS = ["batch", "plan_path", "out_base", "assets_root", "model", "title", "subtitle", "force", "test_sandbox", "stub",
              "expected", "status", "only_slugs"]
SUMMARY: dict[str, Any] = {
    "batch": "kaspa", "clips": 2, "filler_cuts": 1, "total_s": 59.7, "clip_durations": {"halving": 38.27, "etf": 21.5},
    "words": {"halving": 123}, "dashboard": "video-creation/shorts/kaspa/dashboard.html"}
HELP = """\
usage: run.py finish [-h] [--batch BATCH] [--plan PLAN] [--out-base OUT_BASE] [--model MODEL]
                     [--title TITLE] [--subtitle SUBTITLE] [--force] [--thread THREAD] [--resume]
                     [--stub {ok,fail}] [--test-sandbox TEST_SANDBOX]

Run the Lane 2 FINISH segment (Phase 5C fillers + Phase 6 caption source + render-assets) through
LangGraph. Run ONLY after Mike's 2nd review — the invocation IS his approval record.

options:
  -h, --help            show this help message and exit
  --batch BATCH
  --plan PLAN           filler-plan.json (default shorts/<batch>/filler-plan.json; absent = no
                        approved 5C spans = all passthrough)
  --out-base OUT_BASE
  --model MODEL
  --title TITLE
  --subtitle SUBTITLE
  --force               let finalize reset progress entries already past this stage
  --thread THREAD
  --resume
  --stub {ok,fail}
  --test-sandbox TEST_SANDBOX
"""
USAGE = "".join(f"! {line}\n" for line in HELP.splitlines()[:3])
BEFORE_THE_GRAPH = f"""\
{PROBES}<the heartbeat is kaspa's>
<finish graph built>
Finish graph | kaspa | 2 clips | 1 with 5C spans | whisper medium
thread: finish-kaspa-20261224 | checkpoints: graph_checkpoints.sqlite
{RULE}<finish graph runs>
<lane_progress.json: node_done>
"""
NEXT = """\
  dashboard: video-creation/shorts/kaspa/dashboard.html · progress at the ready-for-build gate
  next: remotion-builder (7) per clip — builder b-roll runs the canonical gen_batch.py (the chatgpt-image plugin in \
claude-toolkit); then `run.py publish` THE MOMENT every builder reports 7-built PASS (staging IS Mike's review handoff — \
he reviews from the queue; only POSTING is his gate).
"""
GOOD_RUN = f"""\
{BEFORE_THE_GRAPH}{RULE}<lane_runs.json: done>
<lane_progress.json: done>
GRAPH DONE
  batch: kaspa · 2 clips finished (1 with 5C cuts) · 59.7s total
    - halving: 38.3s · 123 words
    - etf: 21.5s · ? words
{NEXT}"""
FOOTER = """\
  --------------------------------------------------------------------
  BATCH LANES · kaspa
    lane 1 longform : PENDING
    lane 2 shorts   : PENDING (no clip-plan)
    lane 3 repurpose: PENDING (no plan)
  ** STILL PENDING: lane1, lane2, lane3 — the batch is NOT done. `run.py batch --batch kaspa --resume` drives every lane \
to the end.
  --------------------------------------------------------------------
"""


def put_batch(repo: FakeSegments, folder: Path) -> None:
    """The batch `kaspa` after Mike's 2nd review, with the spines of its two clips."""
    repo.put_file(folder / "progress.json", PROGRESS)
    repo.put_file(folder / "filler-plan.json", FILLERS)
    for spine in ("halving/halving-tightened-desilenced.mp4", "halving/halving-tightened.mp4", "etf/etf-tightened.mp4"):
        repo.put_file(folder / spine, "no real video")


@contextmanager
def batch_to_finish(root: Path) -> Generator[FakeSegments]:
    """That batch, not registered, and a graph that ends well."""
    with fake_segments(root) as repo:
        sys.path.insert(0, str(TOOLING))        # clip_directives.py is this repo's own; fake_segments puts the path back
        put_batch(repo, repo.shorts)
        repo.lengths = {"halving-tightened-desilenced.mp4": b"40.12345\r\n", "etf-tightened.mp4": b"21.5\n"}
        repo.final = {"status": "done", "finish": SUMMARY}
        yield repo


@pytest.fixture(name="repo")
def made_up_repo(tmp_path: Path) -> Generator[FakeSegments]:
    with batch_to_finish(tmp_path) as repo:
        yield repo


def real_state(repo: FakeSegments, **other: object) -> dict[str, object]:
    """What a real run hands the graph, but for what an option changes."""
    return {"batch": "kaspa", "plan_path": str(repo.shorts / "filler-plan.json"), "out_base": str(repo.shorts),
            "assets_root": "", "model": "medium", "title": None, "subtitle": None, "force": False, "test_sandbox": "",
            "stub": "", "expected": EXPECTED, "status": "running", "only_slugs": "halving,etf", **other}


def stub_state(stub: str) -> dict[str, object]:
    return {"batch": "stub-batch", "plan_path": "", "out_base": "stub-out", "assets_root": "", "model": "medium",
            "title": None, "subtitle": None, "force": False, "test_sandbox": "", "stub": stub,
            "expected": [{"n": 1, "slug": "stub-clip", "base_s": 42.0, "removed_s": 1.2, "n_spans": 2},
                         {"n": 2, "slug": "stub-clip-b", "base_s": 21.0, "removed_s": 0.0, "n_spans": 0}],
            "status": "running"}


# ── its options ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_help(repo: FakeSegments) -> None:
    call = repo.call("finish", "--help")
    assert (call.said, call.code, call.crash) == (HELP, 0, None)


@pytest.mark.parametrize(("options", "error"), [
    (["--stub", "maybe"], "argument --stub: invalid choice: 'maybe' (choose from "),
    (["--model"], "argument --model: expected one argument\n"),
    (["--batch", "kaspa", "--date", "2026-01-02"], "unrecognized arguments: --date 2026-01-02\n")])
def test_an_option_argparse_refuses(repo: FakeSegments, options: list[str], error: str) -> None:
    call = repo.call("finish", *options)
    assert call.said.startswith(f"{USAGE}! run.py finish: error: {error}")     # Python words the choices its own way
    assert call.code == 2


# ── a stub run ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_stub_run(repo: FakeSegments) -> None:
    repo.batch.put_lane3("pending")
    repo.final = {"status": "done", "finish": {"batch": "kaspa", "stub": True, "clips": 2}}
    call = repo.call("finish", "--stub", "ok")
    assert call.said == f"""\
<finish graph built>
Finish graph | STUB MODE: ok
thread: finish-stub-20261224-093000 | checkpoints: graph_checkpoints.sqlite
{RULE}<finish graph runs>
<lane_progress.json: node_done>
{RULE}<lane_runs.json: done>
<lane_progress.json: done>
GRAPH DONE
  batch: kaspa (stub) · 2 clips
"""
    assert (call.code, call.crash) == (0, None)
    invoked, = repo.invoked
    assert invoked.given == stub_state("ok")
    assert [*invoked.given] == STATE_KEYS[:-1]
    assert invoked.config == {"configurable": {"thread_id": "finish-stub-20261224-093000"}}
    assert invoked.checkpoints.samefile(repo.checkpoints)
    record, = repo.records()
    assert (record["lane"], record["stub"], record["requested"]) == (4, "ok", "stub")


def test_a_stub_run_looks_at_nothing_else(repo: FakeSegments) -> None:
    repo.final = {"status": "failed", "error": "fillers exit code 3"}
    call = repo.call("finish", "--stub", "fail", "--batch", "kaspa", "--plan", "no.json", "--model", "tiny", "--title", "t",
                     "--subtitle", "s", "--force", "--out-base", "o", "--thread", "mine", "--test-sandbox", "box")
    assert call.said.startswith("<finish graph built>\nFinish graph | STUB MODE: fail\nthread: mine | checkpoints: ")
    assert call.said.endswith("GRAPH FAILED\n  fillers exit code 3\n")
    assert (call.code, one_state(repo), repo.files(repo.here)) == (1, stub_state("fail"), [])


# ── a real run ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_good_run(repo: FakeSegments) -> None:
    repo.batch.put_lane3("pending")
    call = repo.call("finish", "--batch", "kaspa")
    assert (call.said, call.code, call.crash) == (GOOD_RUN + FOOTER, 0, None)
    invoked, = repo.invoked
    assert invoked.given == real_state(repo)
    assert [*invoked.given] == STATE_KEYS
    assert [[*clip] for clip in invoked.given["expected"]] == [["n", "slug", "base_s", "removed_s", "n_spans"]] * 2
    assert invoked.config == {"configurable": {"thread_id": "finish-kaspa-20261224"}}
    assert invoked.checkpoints.samefile(repo.checkpoints)


def test_it_writes_nothing_but_the_record_the_heartbeat_and_the_checkpoints(repo: FakeSegments) -> None:
    before = repo.contents()
    assert repo.call("finish", "--batch", "kaspa").code == 0
    after = repo.contents()
    assert {name: after.pop(name)[:0] for name in [*after] if name not in before} == {
        "graph-data/graph_checkpoints.sqlite": b"", "graph-data/lane_progress.json": b"", "graph-data/lane_runs.json": b""}
    assert after == before


def test_the_record_and_the_heartbeat_of_a_good_run(repo: FakeSegments) -> None:
    repo.call("finish", "--batch", "kaspa")
    assert repo.records() == [{
        "run_id": "finish-kaspa-20261224@2026-12-24T09:30:00", "lane": 4, "lane_name": "finish",
        "thread": "finish-kaspa-20261224", "started_at": "2026-12-24T09:30:00", "ended_at": "2026-12-24T09:31:30",
        "duration_s": 90.3, "status": "done", "stub": "", "dry_run": False, "requested": "kaspa", "summary": SUMMARY,
        "error": None}]
    assert repo.heartbeat() == {"lane_name": "finish", "batch": "kaspa", "status": "done",
                                "updated_at": "2026-12-24T09:31:30"}


def test_a_failed_run(repo: FakeSegments) -> None:
    repo.batch.put_lane3("pending")
    repo.final = {"status": "failed", "error": "transcribe exit code 1; output tail:\nFATAL: no"}
    call = repo.call("finish", "--batch", "kaspa")
    assert call.said == f"""\
{BEFORE_THE_GRAPH}{RULE}<lane_runs.json: failed>
<lane_progress.json: failed>
GRAPH FAILED
  transcribe exit code 1; output tail:
FATAL: no
"""
    assert (call.code, call.crash) == (1, None)
    record, = repo.records()
    assert (record["status"], record["summary"], record["error"]) == (
        "failed", None, "transcribe exit code 1; output tail:\nFATAL: no")


def test_a_run_that_says_nothing_of_how_it_ended(repo: FakeSegments) -> None:
    repo.final = {}
    call = repo.call("finish", "--batch", "kaspa")
    assert call.said.endswith("<lane_runs.json: unknown>\n<lane_progress.json: unknown>\nGRAPH ?\n  no error detail\n")
    assert call.code == 1


def test_the_report_of_a_summary_with_gaps(repo: FakeSegments) -> None:
    repo.final = {"status": "done", "finish": {"batch": "monero", "clips": 3, "total_s": 0}}
    call = repo.call("finish", "--batch", "kaspa")
    assert call.said.endswith("GRAPH DONE\n  batch: monero · 3 clips finished (0 with 5C cuts) · ?s total\n"
                              + NEXT.replace("video-creation/shorts/kaspa/dashboard.html", "None"))
    assert call.code == 0


@pytest.mark.parametrize("crash", [ValueError("no such column"), KeyboardInterrupt()])
def test_a_crash_ends_the_heartbeat_and_leaves_no_record(repo: FakeSegments, crash: BaseException) -> None:
    repo.batch.put_lane3("pending")
    repo.final = crash
    call = repo.call("finish", "--batch", "kaspa")
    assert call.crash is crash
    assert call.said == BEFORE_THE_GRAPH + "<lane_progress.json: crashed>\n"
    assert repo.records() == []
    assert repo.heartbeat() == {"lane_name": "finish", "batch": "kaspa", "status": "crashed",
                                "updated_at": "2026-12-24T09:31:30", "error": f"{type(crash).__name__}: {crash}"}


def test_a_crash_of_a_resumed_run_says_what_a_resume_needs(repo: FakeSegments) -> None:
    repo.final = ValueError("no checkpoint")
    call = repo.call("finish", "--batch", "kaspa", "--resume")
    assert call.crash is repo.final
    assert call.said.endswith("<lane_progress.json: crashed>\n! \n! (--resume needs a thread that already has a "
                              "checkpoint; run without --resume for a fresh batch.)\n")


# ── what each option does ───────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("options", "changed"), [
    (["--title", "a title"], {"title": "a title"}), (["--subtitle", "b"], {"subtitle": "b"}), (["--force"], {"force": True}),
    (["--title", "", "--subtitle", ""], {"title": "", "subtitle": ""})])
def test_an_option_that_only_goes_into_the_state(repo: FakeSegments, options: list[str],
                                                 changed: dict[str, object]) -> None:
    call = repo.call("finish", "--batch", "kaspa", *options)
    assert (call.said, call.code) == (GOOD_RUN, 0)
    assert one_state(repo) == real_state(repo, **changed)


def test_a_model_of_its_own_is_in_the_banner_too(repo: FakeSegments) -> None:
    call = repo.call("finish", "--batch", "kaspa", "--model", "tiny")
    assert call.said == GOOD_RUN.replace("whisper medium", "whisper tiny")
    assert one_state(repo) == real_state(repo, model="tiny")


def test_a_thread_is_named_after_the_day_or_as_given(repo: FakeSegments) -> None:
    repo.now += timedelta(days=9)
    repo.call("finish", "--batch", "kaspa")
    repo.call("finish", "--batch", "kaspa", "--thread", "mine")
    assert [invoked.config for invoked in repo.invoked] == [
        {"configurable": {"thread_id": "finish-kaspa-20270102"}}, {"configurable": {"thread_id": "mine"}}]


def test_a_resumed_run_hands_the_graph_no_state(repo: FakeSegments) -> None:
    call = repo.call("finish", "--batch", "kaspa", "--resume")
    assert call.said == GOOD_RUN.replace("graph_checkpoints.sqlite\n", "graph_checkpoints.sqlite | RESUME\n")
    invoked, = repo.invoked
    assert (invoked.given, invoked.config) == (None, {"configurable": {"thread_id": "finish-kaspa-20261224"}})


def test_an_empty_option_is_as_good_as_none(repo: FakeSegments) -> None:
    empty = [word for option in ("--plan", "--out-base", "--thread", "--test-sandbox") for word in (option, "")]
    call = repo.call("finish", "--batch", "kaspa", *empty)
    assert (call.said, call.code) == (GOOD_RUN, 0)
    assert one_state(repo) == real_state(repo)


def test_an_out_base_stays_as_given_and_everything_is_looked_for_in_it(repo: FakeSegments) -> None:
    put_batch(repo, repo.here / "out")
    repo.put_file(repo.here / "out" / "progress.json", {"clips": KEPT[1:]})
    repo.put_file(repo.here / "out" / "filler-plan.json", {})
    call = repo.call("finish", "--batch", "kaspa", "--out-base", "out")
    assert "\nFinish graph | kaspa | 1 clips | 0 with 5C spans | whisper medium\n" in call.said
    assert one_state(repo) == real_state(repo, out_base="out", plan_path=os.path.join("out", "filler-plan.json"),
                                         expected=EXPECTED[1:], only_slugs="etf")


def test_an_out_base_is_named_after_the_batch(repo: FakeSegments) -> None:
    folder = repo.shorts.parent / "monero"
    put_batch(repo, folder)
    call = repo.call("finish", "--batch", "monero")
    assert "\nthread: finish-monero-20261224 | " in call.said
    assert one_state(repo) == real_state(repo, batch="monero", out_base=str(folder),
                                         plan_path=str(folder / "filler-plan.json"))
    record, = repo.records()
    assert record["requested"] == "monero"


# ── the filler plan ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_plan_of_its_own_hangs_on_the_current_folder(repo: FakeSegments) -> None:
    plan = repo.put_file(repo.here / "mine.json", {"clips": [{"slug": "etf", "spans": [{"start": 0, "end": 1}]}]})
    call = repo.call("finish", "--batch", "kaspa", "--plan", "mine.json")
    assert "| 1 with 5C spans |" in call.said
    assert one_state(repo) == real_state(repo, plan_path=str(plan), expected=[
        PASSED_THROUGH[0], {**EXPECTED[1], "removed_s": 1.0, "n_spans": 1}])


@pytest.mark.parametrize("options", [[], ["--plan", "no.json"], ["--plan", "."]])
def test_without_a_plan_every_clip_passes_through(repo: FakeSegments, options: list[str]) -> None:
    """Also when --plan names a file that isn't there: it says nothing of it."""
    if not options:
        (repo.shorts / "filler-plan.json").unlink()
    call = repo.call("finish", "--batch", "kaspa", *options)
    assert (call.said, call.code) == (GOOD_RUN.replace("| 1 with 5C spans |", "| 0 with 5C spans |"), 0)
    assert one_state(repo) == real_state(repo, plan_path="", expected=PASSED_THROUGH)


@pytest.mark.parametrize("plan", ["null", {}, {"clips": []}, {"clips": [{"slug": "etf"}]}])
def test_a_plan_without_spans_is_still_a_plan(repo: FakeSegments, plan: object) -> None:
    repo.put_file(repo.shorts / "filler-plan.json", plan)
    repo.call("finish", "--batch", "kaspa")
    assert one_state(repo) == real_state(repo, expected=PASSED_THROUGH)


# ── which clips it takes ────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("phase", ["5B-desilenced", "5C-final", "6-transcribed"])
def test_a_clip_at_the_right_phase_is_taken(repo: FakeSegments, phase: str) -> None:
    repo.put_file(repo.shorts / "progress.json", {"clips": [{**KEPT[0], "phase": phase}]})
    assert repo.call("finish", "--batch", "kaspa").code == 0
    assert one_state(repo) == real_state(repo, expected=EXPECTED[:1], only_slugs="halving")


def test_force_takes_a_clip_at_another_phase(repo: FakeSegments) -> None:
    repo.put_file(repo.shorts / "progress.json", {"clips": [{**KEPT[0], "phase": "7-built"}, {"slug": "etf"}]})
    assert repo.call("finish", "--batch", "kaspa", "--force").said == GOOD_RUN
    assert one_state(repo) == real_state(repo, force=True, expected=[EXPECTED[0], {**EXPECTED[1], "n": None}])


# ── a sandbox ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_sandbox_run(repo: FakeSegments) -> None:
    repo.batch.put_lane3("pending")
    box = repo.here / "box"
    folder = box / "shorts" / "kaspa"
    put_batch(repo, folder)
    repo.final = {"status": "done", "finish": {**SUMMARY, "sandbox": True, "total_s": None, "clip_durations": None}}
    call = repo.call("finish", "--batch", "kaspa", "--test-sandbox", "box", "--out-base", "x")
    assert call.said == f"""\
{PROBES}<the heartbeat is kaspa's>
<finish graph built>
Finish graph | kaspa | 2 clips | 1 with 5C spans | whisper medium | TEST SANDBOX box
thread: finish-kaspa-20261224 | checkpoints: graph_checkpoints.sqlite
{RULE}<finish graph runs>
<lane_progress.json: node_done>
{RULE}<lane_runs.json: done>
<lane_progress.json: done>
GRAPH DONE
  ** TEST SANDBOX RUN — nothing was written to production paths **
  batch: kaspa · 2 clips finished (1 with 5C cuts) · ?s total
{NEXT}"""
    assert one_state(repo) == real_state(repo, out_base=str(folder), assets_root=str(box / "assets"), test_sandbox="box",
                                         plan_path=str(folder / "filler-plan.json"))
    assert (box / "assets").is_dir()


def test_a_sandbox_that_has_its_assets_folder_is_as_good(repo: FakeSegments) -> None:
    put_batch(repo, repo.here / "box" / "shorts" / "kaspa")
    kept = repo.put_file(repo.here / "box" / "assets" / "a.mp4", "as it was")
    assert repo.call("finish", "--batch", "kaspa", "--test-sandbox", str(repo.here / "box")).code == 0
    assert kept.read_text(encoding="utf-8") == "as it was"


def test_a_sandbox_without_its_batch_has_its_assets_folder_all_the_same(repo: FakeSegments) -> None:
    call = repo.call("finish", "--batch", "kaspa", "--test-sandbox", "box")
    assert (call.said, call.code) == (
        "! sandbox batch folder not found: <root>/here/box/shorts/kaspa (stage a scratch batch with progress.json + "
        "tightened spines first)\n", 1)
    assert repo.files(repo.here) == ["box", "box/assets"]
