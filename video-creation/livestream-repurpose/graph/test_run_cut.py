"""Pins `run.py cut` (Mike's order D3-1, roadmap D3): its options, the state it hands the graph, what it prints, what it
writes and how it ends, the same before and after its code is cut into modules.

Every call goes through run.py's table of subcommands, in a made-up repo with stand-ins for all it reaches outside
(fake_segments.py). The checks of the clip plan are cut_topics.py's own, for real.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_run_cut.py
"""
from __future__ import annotations

import json
import os
from collections.abc import Generator
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest

from fake_segments import FakeSegments, fake_segments, one_state

RULE = "-" * 60 + "\n"
NEEDS_A_PLAN = ("! The clip-strategist's plan must land on disk BEFORE the cut segment runs (the agent-handoff gate: the "
                "plan IS the gate artifact).\n")
SMALL_MASTER = ("! WARNING: master geometry 720x1280 != 1080x1920 — a real batch master should be the verified "
                "VERTICAL.\n")
PROBES = "<ffprobe: the length of kaspa VERTICAL.mp4>\n<ffprobe: the size of kaspa VERTICAL.mp4>\n"
PLAN: dict[str, Any] = {
    "source_vertical": "media/kaspa VERTICAL.mp4", "topics": [{"topic_id": "t1", "hook_summary": "why"}],
    "clips": [{"clip_id": 1, "slug": "halving", "title": "The halving", "topic_id": "t1",
               "segments": [{"start": 10.1234, "end": 20.6666}, {"start": 100, "end": 130}]},
              {"clip_id": 4, "slug": "etf", "title": "The ETF", "topic_id": "t1",
               "segments": [{"start": 0, "end": 42}]}]}
EXPECTED = [{"n": 1, "slug": "halving", "sum_s": 40.543}, {"n": 4, "slug": "etf", "sum_s": 42.0}]
SUMMARY: dict[str, Any] = {
    "batch": "kaspa", "clips": 2, "total_s": 82.5, "clip_durations": {"halving": 40.54, "etf": 42.0},
    "dashboard": "video-creation/shorts/kaspa/dashboard.html", "registered": True}
DONE = {"status": "done", "cut": SUMMARY}
HELP = """\
usage: run.py cut [-h] [--batch BATCH] [--plan PLAN] [--master MASTER] [--out-base OUT_BASE]
                  [--registry-root REGISTRY_ROOT] [--date DATE] [--note NOTE] [--no-register]
                  [--force] [--thread THREAD] [--resume] [--stub {ok,fail}]
                  [--test-sandbox TEST_SANDBOX]

Run the Lane 2 CUT segment (Phase 4 exec) through LangGraph.

options:
  -h, --help            show this help message and exit
  --batch BATCH
  --plan PLAN
  --master MASTER
  --out-base OUT_BASE
  --registry-root REGISTRY_ROOT
  --date DATE
  --note NOTE
  --no-register
  --force               let finalize overwrite a progress.json already past the cut phase
  --thread THREAD
  --resume
  --stub {ok,fail}
  --test-sandbox TEST_SANDBOX
"""
USAGE = "".join(f"! {line}\n" for line in HELP.splitlines()[:4])
BEFORE_THE_GRAPH = f"""\
{PROBES}<the heartbeat is kaspa's>
<cut graph built>
Cut graph | kaspa | 2 clips | master 1080x1920
thread: cut-kaspa-20261224 | checkpoints: graph_checkpoints.sqlite
{RULE}<cut graph runs>
<lane_progress.json: node_done>
"""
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
GOOD_RUN = f"""\
{BEFORE_THE_GRAPH}{RULE}<lane_runs.json: done>
<lane_progress.json: done>
GRAPH DONE
  batch: kaspa · 2 clips · 82.5s total
    - halving: 40.5s
    - etf: 42.0s
  dashboard:  video-creation/shorts/kaspa/dashboard.html
  registered: yes (active) · progress.json at the 4b gate
  next: Mike's Phase 4b review on the dashboard (delete calls by clip number); then tighten-strategists per survivor -> \
`run.py tighten --batch <b> --min-sil N`.
"""


@pytest.fixture(name="repo")
def made_up_repo(tmp_path: Path) -> Generator[FakeSegments]:
    """The batch `kaspa` with its clip plan and its master, not registered, and a graph that ends well."""
    with fake_segments(tmp_path) as repo:
        repo.put_file(repo.shorts / "clip-plan.json", PLAN)
        repo.final = DONE
        yield repo


def real_state(repo: FakeSegments, **other: object) -> dict[str, object]:
    """What a real run hands the graph, but for what an option changes."""
    return {"batch": "kaspa", "plan_path": str(repo.shorts / "clip-plan.json"), "master": str(repo.master),
            "out_base": str(repo.shorts), "registry_root": str(repo.repo), "run_date": "2026-12-24", "note": None,
            "no_register": False, "force": False, "test_sandbox": "", "stub": "", "expected": EXPECTED,
            "master_geometry": "1080x1920", "status": "running", **other}


def stub_state(**other: object) -> dict[str, object]:
    return {"batch": "stub-batch", "plan_path": "stub-plan.json", "master": "stub.mp4", "out_base": "stub-out",
            "registry_root": "stub-root", "run_date": "2026-12-24", "note": None, "no_register": False, "force": False,
            "test_sandbox": "", "stub": "ok",
            "expected": [{"n": 1, "slug": "stub-clip", "sum_s": 42.0}, {"n": 2, "slug": "stub-clip-b", "sum_s": 21.0}],
            "master_geometry": "1080x1920", "status": "running", **other}


# ── its options ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_help(repo: FakeSegments) -> None:
    call = repo.call("cut", "--help")
    assert (call.said, call.code, call.crash) == (HELP, 0, None)


@pytest.mark.parametrize(("options", "error"), [
    (["--stub", "maybe"], "argument --stub: invalid choice: 'maybe' (choose from "),
    (["--batch"], "argument --batch: expected one argument\n"),
    (["--batch", "kaspa", "--min-sil", "0.3"], "unrecognized arguments: --min-sil 0.3\n")])
def test_an_option_argparse_refuses(repo: FakeSegments, options: list[str], error: str) -> None:
    call = repo.call("cut", *options)
    assert call.said.startswith(f"{USAGE}! run.py cut: error: {error}")     # Python words the choices its own way
    assert call.code == 2


# ── a stub run ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_stub_run(repo: FakeSegments) -> None:
    repo.batch.put_lane3("pending")
    repo.final = {"status": "done", "cut": {"batch": "kaspa", "stub": True, "clips": 2}}
    call = repo.call("cut", "--stub", "ok")
    assert call.said == f"""\
<cut graph built>
Cut graph | STUB MODE: ok
thread: cut-stub-20261224-093000 | checkpoints: graph_checkpoints.sqlite
{RULE}<cut graph runs>
<lane_progress.json: node_done>
{RULE}<lane_runs.json: done>
<lane_progress.json: done>
GRAPH DONE
  batch: kaspa (stub) · 2 clips
"""
    assert (call.code, call.crash) == (0, None)
    invoked, = repo.invoked
    assert invoked.given == stub_state()
    assert invoked.config == {"configurable": {"thread_id": "cut-stub-20261224-093000"}}
    assert invoked.checkpoints.samefile(repo.checkpoints)
    record, = repo.records()
    assert (record["stub"], record["requested"]) == ("ok", "stub")


def test_a_stub_run_that_fails(repo: FakeSegments) -> None:
    repo.final = {"status": "failed", "error": "cut exit code 3"}
    call = repo.call("cut", "--stub", "fail", "--batch", "kaspa", "--date", "2026-01-02", "--note", "n", "--force",
                     "--no-register", "--thread", "mine", "--test-sandbox", "box")
    assert call.said.startswith("<cut graph built>\nCut graph | STUB MODE: fail\nthread: mine | checkpoints: ")
    assert call.said.endswith("GRAPH FAILED\n  cut exit code 3\n")
    assert call.code == 1
    assert one_state(repo) == stub_state(run_date="2026-01-02", stub="fail")
    record, = repo.records()
    assert (record["stub"], record["requested"], record["error"]) == ("fail", "stub", "cut exit code 3")
    assert repo.files(repo.here) == []


# ── a real run ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_good_run(repo: FakeSegments) -> None:
    repo.batch.put_lane3("pending")
    call = repo.call("cut", "--batch", "kaspa")
    assert (call.said, call.code, call.crash) == (GOOD_RUN + FOOTER, 0, None)
    invoked, = repo.invoked
    assert invoked.given == real_state(repo)
    assert invoked.config == {"configurable": {"thread_id": "cut-kaspa-20261224"}}
    assert invoked.checkpoints.samefile(repo.checkpoints)


def test_the_record_and_the_heartbeat_of_a_good_run(repo: FakeSegments) -> None:
    repo.call("cut", "--batch", "kaspa")
    assert repo.records() == [{
        "run_id": "cut-kaspa-20261224@2026-12-24T09:30:00", "lane": 2, "lane_name": "cut",
        "thread": "cut-kaspa-20261224", "started_at": "2026-12-24T09:30:00", "ended_at": "2026-12-24T09:31:30",
        "duration_s": 90.3, "status": "done", "stub": "", "dry_run": False, "requested": "kaspa", "summary": SUMMARY,
        "error": None}]
    assert repo.heartbeat() == {"lane_name": "cut", "batch": "kaspa", "status": "done",
                                "updated_at": "2026-12-24T09:31:30"}


def test_a_failed_run(repo: FakeSegments) -> None:
    repo.batch.put_lane3("pending")
    repo.final = {"status": "failed", "error": "cut exit code 1; output tail:\nABORT: no"}
    call = repo.call("cut", "--batch", "kaspa")
    assert call.said == f"""\
{BEFORE_THE_GRAPH}{RULE}<lane_runs.json: failed>
<lane_progress.json: failed>
GRAPH FAILED
  cut exit code 1; output tail:
ABORT: no
"""
    assert (call.code, call.crash) == (1, None)
    record, = repo.records()
    assert (record["status"], record["summary"], record["error"]) == (
        "failed", None, "cut exit code 1; output tail:\nABORT: no")
    assert repo.heartbeat() == {"lane_name": "cut", "batch": "kaspa", "status": "failed",
                                "updated_at": "2026-12-24T09:31:30",
                                "error": "cut exit code 1; output tail:\nABORT: no"}


def test_a_run_that_says_nothing_of_how_it_ended(repo: FakeSegments) -> None:
    repo.final = {}
    call = repo.call("cut", "--batch", "kaspa")
    assert call.said.endswith("<lane_runs.json: unknown>\n<lane_progress.json: unknown>\nGRAPH ?\n  no error detail\n")
    assert call.code == 1


@pytest.mark.parametrize("crash", [ValueError("no such column"), KeyboardInterrupt()])
def test_a_crash_ends_the_heartbeat_and_leaves_no_record(repo: FakeSegments, crash: BaseException) -> None:
    repo.batch.put_lane3("pending")
    repo.final = crash
    call = repo.call("cut", "--batch", "kaspa")
    assert call.crash is crash
    assert call.said == BEFORE_THE_GRAPH + "<lane_progress.json: crashed>\n"
    assert repo.records() == []
    assert repo.heartbeat() == {"lane_name": "cut", "batch": "kaspa", "status": "crashed",
                                "updated_at": "2026-12-24T09:31:30", "error": f"{type(crash).__name__}: {crash}"}


def test_a_crash_of_a_resumed_run_says_what_a_resume_needs(repo: FakeSegments) -> None:
    repo.final = ValueError("no checkpoint")
    call = repo.call("cut", "--batch", "kaspa", "--resume")
    assert call.crash is repo.final
    assert call.said.endswith("<lane_progress.json: crashed>\n! \n! (--resume needs a thread that already has a "
                              "checkpoint; run without --resume for a fresh batch.)\n")


# ── what each option does ───────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("options", "changed"), [
    (["--note", "a note"], {"note": "a note"}), (["--date", "2026-01-02"], {"run_date": "2026-01-02"}),
    (["--no-register"], {"no_register": True}), (["--force"], {"force": True}),
    (["--registry-root", "elsewhere"], {"registry_root": "elsewhere"})])
def test_an_option_that_only_goes_into_the_state(repo: FakeSegments, options: list[str],
                                                 changed: dict[str, object]) -> None:
    call = repo.call("cut", "--batch", "kaspa", *options)
    assert (call.said, call.code) == (GOOD_RUN, 0)
    assert one_state(repo) == real_state(repo, **changed)


def test_the_date_is_the_day_the_run_starts(repo: FakeSegments) -> None:
    repo.now += timedelta(days=9)
    call = repo.call("cut", "--batch", "kaspa")
    assert "\nthread: cut-kaspa-20270102 | " in call.said
    assert one_state(repo) == real_state(repo, run_date="2027-01-02")


def test_a_thread_of_its_own(repo: FakeSegments) -> None:
    call = repo.call("cut", "--batch", "kaspa", "--thread", "mine")
    assert "\nthread: mine | checkpoints: graph_checkpoints.sqlite\n" in call.said
    invoked, = repo.invoked
    assert invoked.config == {"configurable": {"thread_id": "mine"}}


def test_a_resumed_run_hands_the_graph_no_state(repo: FakeSegments) -> None:
    call = repo.call("cut", "--batch", "kaspa", "--resume")
    assert call.said == GOOD_RUN.replace("graph_checkpoints.sqlite\n", "graph_checkpoints.sqlite | RESUME\n")
    invoked, = repo.invoked
    assert (invoked.given, invoked.config) == (None, {"configurable": {"thread_id": "cut-kaspa-20261224"}})


def test_an_out_base_stays_as_given_and_the_plan_is_looked_for_in_it(repo: FakeSegments) -> None:
    repo.put_file(repo.here / "out" / "clip-plan.json", {**PLAN, "clips": PLAN["clips"][1:]})
    call = repo.call("cut", "--batch", "kaspa", "--out-base", "out")
    assert "\nCut graph | kaspa | 1 clips | master 1080x1920\n" in call.said
    assert one_state(repo) == real_state(repo, out_base="out", plan_path=os.path.join("out", "clip-plan.json"),
                                         expected=EXPECTED[1:])


def test_a_plan_and_a_master_of_its_own_hang_on_the_current_folder(repo: FakeSegments) -> None:
    plan = repo.put_file(repo.here / "my-plan.json", {**PLAN, "source_vertical": None})
    master = repo.put_file(repo.here / "mine.mp4", "no real video")
    call = repo.call("cut", "--batch", "kaspa", "--plan", "my-plan.json", "--master", "mine.mp4")
    assert call.said.startswith("<ffprobe: the length of mine.mp4>\n<ffprobe: the size of mine.mp4>\n")
    assert one_state(repo) == real_state(repo, plan_path=str(plan), master=str(master))


def test_an_absolute_source_vertical_is_taken_as_it_is(repo: FakeSegments) -> None:
    master = repo.put_file(repo.root / "elsewhere" / "m.mp4", "no real video")
    repo.put_file(repo.shorts / "clip-plan.json", {**PLAN, "source_vertical": str(master)})
    repo.call("cut", "--batch", "kaspa")
    assert one_state(repo) == real_state(repo, master=str(master))


def test_an_empty_option_is_as_good_as_none(repo: FakeSegments) -> None:
    empty = [word for option in ("--plan", "--master", "--out-base", "--registry-root", "--thread", "--test-sandbox")
             for word in (option, "")]
    call = repo.call("cut", "--batch", "kaspa", *empty)
    assert (call.said, call.code) == (GOOD_RUN, 0)
    assert one_state(repo) == real_state(repo)


def test_a_master_of_another_size_is_warned_of(repo: FakeSegments) -> None:
    repo.size = b"720,1280\n"
    call = repo.call("cut", "--batch", "kaspa")
    assert call.said == GOOD_RUN.replace(PROBES, PROBES + SMALL_MASTER).replace("master 1080x1920", "master 720x1280")
    assert one_state(repo) == real_state(repo, master_geometry="720x1280")


# ── a sandbox ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_sandbox_run(repo: FakeSegments) -> None:
    repo.batch.put_lane3("pending")
    box = repo.here / "box"
    plan = repo.put_file(box / "shorts" / "kaspa" / "clip-plan.json", PLAN)
    repo.size = b"720,1280\n"
    repo.final = {"status": "done", "cut": {**SUMMARY, "sandbox": True, "registered": False, "total_s": 0}}
    call = repo.call("cut", "--batch", "kaspa", "--test-sandbox", "box", "--out-base", "x", "--registry-root", "y")
    assert call.said == f"""\
{PROBES}<the heartbeat is kaspa's>
<cut graph built>
Cut graph | kaspa | 2 clips | master 720x1280 | TEST SANDBOX box
thread: cut-kaspa-20261224 | checkpoints: graph_checkpoints.sqlite
{RULE}<cut graph runs>
<lane_progress.json: node_done>
{RULE}<lane_runs.json: done>
<lane_progress.json: done>
GRAPH DONE
  ** TEST SANDBOX RUN — nothing was written to production paths **
  batch: kaspa · 2 clips · ?s total
    - halving: 40.5s
    - etf: 42.0s
  dashboard:  video-creation/shorts/kaspa/dashboard.html
  registered: SKIPPED (--no-register) · progress.json at the 4b gate
  next: Mike's Phase 4b review on the dashboard (delete calls by clip number); then tighten-strategists per survivor -> \
`run.py tighten --batch <b> --min-sil N`.
"""
    assert one_state(repo) == real_state(repo, out_base=str(box / "shorts" / "kaspa"), registry_root=str(box),
                                         plan_path=str(plan), test_sandbox="box", master_geometry="720x1280")
    assert (box / "batches.json").read_text(encoding="utf-8") == (
        '{\n  "$note": "TEST SANDBOX batches.json \\u2014 not production",\n  "batches": []\n}')


def test_a_new_sandbox_is_made_before_its_plan_is_missed(repo: FakeSegments) -> None:
    call = repo.call("cut", "--batch", "kaspa", "--test-sandbox", "box")
    assert (call.said, call.code) == (
        f"! clip-plan.json not found: <root>/here/box/shorts/kaspa/clip-plan.json\n{NEEDS_A_PLAN}", 1)
    assert repo.files(repo.here) == ["box", "box/batches.json", "box/shorts", "box/shorts/kaspa"]


def test_a_sandbox_keeps_the_registry_it_has(repo: FakeSegments) -> None:
    registry = repo.put_file(repo.here / "box" / "batches.json", "as it was")
    repo.call("cut", "--batch", "kaspa", "--test-sandbox", str(repo.here / "box"))
    assert registry.read_text(encoding="utf-8") == "as it was"


# ── what it refuses ─────────────────────────────────────────────────────────────────────────────────────────────────
def without(key: str) -> dict[str, Any]:
    return {k: v for k, v in PLAN.items() if k != key}


@pytest.mark.parametrize(("plan", "options", "said"), [
    (PLAN, [], "! --batch is required for a real run.\n"),
    (PLAN, ["--batch", ""], "! --batch is required for a real run.\n"),
    (None, ["--batch", "kaspa"], "! clip-plan.json not found: <root>/repo/video-creation/shorts/kaspa/clip-plan.json\n"
     + NEEDS_A_PLAN),
    (PLAN, ["--batch", "kaspa", "--plan", "no.json"],
     "! clip-plan.json not found: <root>/here/no.json\n" + NEEDS_A_PLAN),
    (PLAN, ["--batch", "kaspa", "--plan", "."], "! clip-plan.json not found: <root>/here\n" + NEEDS_A_PLAN),   # a folder
    ('{"clips": ', ["--batch", "kaspa"],
     "! clip-plan.json is not valid JSON: Expecting value: line 1 column 11 (char 10)\n"),
    (without("source_vertical"), ["--batch", "kaspa"], "! clip-plan.json has no source_vertical and no --master given.\n"),
    ({**PLAN, "source_vertical": ""}, ["--batch", "kaspa"],
     "! clip-plan.json has no source_vertical and no --master given.\n"),
    ({**PLAN, "source_vertical": "media/no.mp4"}, ["--batch", "kaspa"],
     "! vertical master not found: <root>/repo/media/no.mp4\n"),
    (PLAN, ["--batch", "kaspa", "--master", "no.mp4"], "! vertical master not found: <root>/here/no.mp4\n"),
    (without("topics"), ["--batch", "kaspa"], "! ABORT: clip-plan.json has no topics[]\n")])
def test_a_refusal(repo: FakeSegments, plan: object, options: list[str], said: str) -> None:
    file = repo.shorts / "clip-plan.json"
    if plan is None:
        file.unlink()
    else:
        repo.put_file(file, plan)
    call = repo.call("cut", *options)
    assert (call.said, call.code, call.crash) == (said, 1, None)
    assert (repo.invoked, repo.data.exists(), repo.files(repo.here)) == ([], False, [])


def test_a_plan_that_is_not_utf_8_is_no_json(repo: FakeSegments) -> None:
    (repo.shorts / "clip-plan.json").write_bytes(b"\xff{}")
    call = repo.call("cut", "--batch", "kaspa")
    assert (call.said, call.code) == (
        "! clip-plan.json is not valid JSON: 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte\n", 1)


def test_a_master_that_can_not_be_probed(repo: FakeSegments) -> None:
    repo.size = OSError("no ffprobe")
    call = repo.call("cut", "--batch", "kaspa")
    assert (call.said, call.code) == (
        f"{PROBES}! cannot probe the master: <root>/repo/media/kaspa VERTICAL.mp4\n", 1)
    assert repo.invoked == []


def test_a_plan_that_is_no_object_breaks_where_it_is_first_read(repo: FakeSegments) -> None:
    repo.put_file(repo.shorts / "clip-plan.json", "[]")
    first = repo.call("cut", "--batch", "kaspa")
    assert (first.said, type(first.crash)) == ("", AttributeError)
    later = repo.call("cut", "--batch", "kaspa", "--master", "no.mp4")      # its master is looked for before that
    assert (later.said, later.code) == ("! vertical master not found: <root>/here/no.mp4\n", 1)


# ── the footer ──────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("registry", [
    {"batches": []}, {"batches": ["no object"]}, "no JSON"])
def test_no_footer_for_a_batch_that_is_not_in_the_registry(repo: FakeSegments, registry: object) -> None:
    repo.put_file(repo.batch.registry, registry)
    call = repo.call("cut", "--batch", "kaspa")
    assert (call.said, call.code) == (GOOD_RUN, 0)


def test_the_footer_is_about_the_batch_in_the_summary(repo: FakeSegments) -> None:
    repo.put_file(repo.batch.registry, {"batches": [{"batch": "nvidia", "pipelines": {"repurpose": "done"}}]})
    repo.final = {"status": "done", "cut": {**SUMMARY, "batch": "nvidia"}}
    call = repo.call("cut", "--batch", "kaspa")
    assert "\n  BATCH LANES · nvidia\n" in call.said
    assert "\n    lane 3 repurpose: done\n" in call.said


def test_the_registry_of_a_sandbox_is_plain_json(repo: FakeSegments) -> None:
    repo.call("cut", "--batch", "kaspa", "--test-sandbox", "box")
    registry = json.loads((repo.here / "box" / "batches.json").read_text(encoding="utf-8"))
    assert registry == {"$note": "TEST SANDBOX batches.json — not production", "batches": []}
    assert os.listdir(repo.here / "box" / "shorts" / "kaspa") == []
