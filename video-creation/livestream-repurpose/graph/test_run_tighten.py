"""Pins `run.py tighten` (Mike's order D3-1, roadmap D3): its options, the state it hands the graph, what it prints, what
it writes and how it ends, the same before and after its code is cut into modules.

Every call goes through run.py's table of subcommands, in a made-up repo with stand-ins for all it reaches outside
(fake_segments.py). The checks of the tighten plan and its measures are tighten_clips.py's own, for real.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_run_tighten.py
"""
from __future__ import annotations

import os
from collections.abc import Generator
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest

from fake_segments import FakeSegments, fake_segments, one_state

RULE = "-" * 60 + "\n"
USUAL = ("min-sil not given -> canonical shorts 5B default 0.25s (250 ms, video-creation/SKILL.md §Phase 5B). Pass "
         "--min-sil to deviate.\n")
NEEDS_A_PLAN = ("! The tighten-strategists' plan must land on disk BEFORE the tighten segment runs (the agent-handoff "
                "gate: the plan IS the gate artifact).\n")
SMALL_MASTER = ("! WARNING: master geometry 720x1280 != 1080x1920 — a real batch master should be the verified "
                "VERTICAL.\n")
PROBES = "<ffprobe: the length of kaspa VERTICAL.mp4>\n<ffprobe: the size of kaspa VERTICAL.mp4>\n"
CLIP_PLAN: dict[str, Any] = {
    "source_vertical": "media/kaspa VERTICAL.mp4", "clips": [
        {"clip_id": 1, "slug": "halving", "segments": [{"start": 10, "end": 30}]},
        {"clip_id": 4, "slug": "etf", "segments": [{"start": 100, "end": 140.5}]}]}
PLAN: dict[str, Any] = {"clips": [
    {"n": 1, "id": "halving", "removals": [{"start": 15.1234, "end": 16}]}, {"n": 4, "id": "etf", "removals": []}]}
WORDS = {"segments": [{"start": 0, "end": 200, "words": [{"start": 11, "end": 15.5}, {"start": 17.00021, "end": 29}]},
                      {"start": 200, "end": 300, "words": [{"start": 101, "end": 139}]}]}
EXPECTED = [{"n": 1, "slug": "halving", "tight_s": 19.123, "kept_voiced_s": 16.123},
            {"n": 4, "slug": "etf", "tight_s": 40.5, "kept_voiced_s": 38.0}]
SUMMARY: dict[str, Any] = {
    "batch": "kaspa", "clips": 2, "min_sil": 0.25, "total_s": 58.1, "clip_durations": {"halving": 18.04, "etf": 40.0},
    "dashboard": "video-creation/shorts/kaspa/dashboard.html"}
DONE = {"status": "done", "tighten": SUMMARY}
HELP = """\
usage: run.py tighten [-h] [--batch BATCH] [--min-sil MIN_SIL] [--plan PLAN]
                      [--clip-plan CLIP_PLAN] [--master MASTER] [--transcript TRANSCRIPT]
                      [--out-base OUT_BASE] [--title TITLE] [--subtitle SUBTITLE] [--force]
                      [--thread THREAD] [--resume] [--stub {ok,fail}]
                      [--test-sandbox TEST_SANDBOX]

Run the Lane 2 TIGHTEN segment (Phase 5 exec + 5B desilence) through LangGraph.

options:
  -h, --help            show this help message and exit
  --batch BATCH
  --min-sil MIN_SIL     5B min-silence seconds. Omit for the CANONICAL shorts default 0.25 (the
                        250 ms in video-creation/SKILL.md §5B). Any other value is a per-batch
                        DEVIATION that must be Mike's call (tutorial ran 0.95 once, for a
                        captions-only batch)
  --plan PLAN           tighten-plan.json
  --clip-plan CLIP_PLAN
  --master MASTER
  --transcript TRANSCRIPT
  --out-base OUT_BASE
  --title TITLE
  --subtitle SUBTITLE
  --force               let finalize reset progress entries already past 5B
  --thread THREAD
  --resume
  --stub {ok,fail}
  --test-sandbox TEST_SANDBOX
"""
USAGE = "".join(f"! {line}\n" for line in HELP.splitlines()[:5])
BEFORE_THE_GRAPH = f"""\
{USUAL}{PROBES}<the heartbeat is kaspa's>
<tighten graph built>
Tighten graph | kaspa | 2 clips | min-sil 0.25s | master 1080x1920
thread: tighten-kaspa-20261224 | checkpoints: graph_checkpoints.sqlite
{RULE}<tighten graph runs>
<lane_progress.json: node_done>
"""
FOOTER = """\
  --------------------------------------------------------------------
  BATCH LANES · kaspa
    lane 1 longform : PENDING
    lane 2 shorts   : PENDING (no clip-plan)
    lane 3 repurpose: done
  ** STILL PENDING: lane1, lane2 — the batch is NOT done. `run.py batch --batch kaspa --resume` drives every lane to the end.
  --------------------------------------------------------------------
"""
GOOD_RUN = f"""\
{BEFORE_THE_GRAPH}{RULE}<lane_runs.json: done>
<lane_progress.json: done>
GRAPH DONE
  batch: kaspa · 2 clips tightened+desilenced (min-sil 0.25s) · 58.1s total
    - halving: 18.0s
    - etf: 40.0s
  dashboard: video-creation/shorts/kaspa/dashboard.html · progress at the 2nd-review gate
  next: Mike's 2nd review of the tightened clips on the dashboard; then 5C (optional) -> captions (6) -> remotion-builder \
(7) -> publish (8).
"""


@pytest.fixture(name="repo")
def made_up_repo(tmp_path: Path) -> Generator[FakeSegments]:
    """The batch `kaspa` with both plans, its master and its transcript, not registered, and a graph that ends well."""
    with fake_segments(tmp_path) as repo:
        repo.put_file(repo.shorts / "clip-plan.json", CLIP_PLAN)
        repo.put_file(repo.shorts / "tighten-plan.json", PLAN)
        repo.put_file(transcript(repo), WORDS)
        repo.final = DONE
        yield repo


def transcript(repo: FakeSegments, stem: str = "kaspa VERTICAL") -> Path:
    return repo.repo / "video-creation" / "livestream-repurpose" / "transcripts" / stem / f"{stem}.json"


def real_state(repo: FakeSegments, **other: object) -> dict[str, object]:
    """What a real run hands the graph, but for what an option changes."""
    return {"batch": "kaspa", "plan_path": str(repo.shorts / "tighten-plan.json"),
            "clip_plan_path": str(repo.shorts / "clip-plan.json"), "master": str(repo.master),
            "transcript": str(transcript(repo)), "out_base": str(repo.shorts), "min_sil": 0.25, "title": None,
            "subtitle": None, "force": False, "test_sandbox": "", "stub": "", "expected": EXPECTED,
            "master_geometry": "1080x1920", "status": "running", **other}


def stub_state(**other: object) -> dict[str, object]:
    return {"batch": "stub-batch", "plan_path": "stub-tighten-plan.json", "clip_plan_path": "stub-clip-plan.json",
            "master": "stub.mp4", "transcript": "stub-words.json", "out_base": "stub-out", "min_sil": 0.25, "title": None,
            "subtitle": None, "force": False, "test_sandbox": "", "stub": "ok",
            "expected": [{"n": 1, "slug": "stub-clip", "tight_s": 42.0, "kept_voiced_s": 30.0},
                         {"n": 2, "slug": "stub-clip-b", "tight_s": 21.0, "kept_voiced_s": 15.0}],
            "master_geometry": "1080x1920", "status": "running", **other}


# ── its options ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_help(repo: FakeSegments) -> None:
    call = repo.call("tighten", "--help")
    assert (call.said, call.code, call.crash) == (HELP, 0, None)


@pytest.mark.parametrize(("options", "error"), [
    (["--stub", "maybe"], "argument --stub: invalid choice: 'maybe' (choose from "),
    (["--min-sil", "short"], "argument --min-sil: invalid float value: 'short'\n"),
    (["--batch", "kaspa", "--note", "n"], "unrecognized arguments: --note n\n")])
def test_an_option_argparse_refuses(repo: FakeSegments, options: list[str], error: str) -> None:
    call = repo.call("tighten", *options)
    assert call.said.startswith(f"{USAGE}! run.py tighten: error: {error}")     # Python words the choices its own way
    assert call.code == 2


# ── a stub run ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_stub_run(repo: FakeSegments) -> None:
    repo.batch.put_lane3("done")
    repo.final = {"status": "done", "tighten": {"batch": "kaspa", "stub": True, "clips": 2}}
    call = repo.call("tighten", "--stub", "ok")
    assert call.said == f"""\
<tighten graph built>
Tighten graph | STUB MODE: ok
thread: tighten-stub-20261224-093000 | checkpoints: graph_checkpoints.sqlite
{RULE}<tighten graph runs>
<lane_progress.json: node_done>
{RULE}<lane_runs.json: done>
<lane_progress.json: done>
GRAPH DONE
  batch: kaspa (stub) · 2 clips
"""
    assert (call.code, call.crash) == (0, None)
    invoked, = repo.invoked
    assert invoked.given == stub_state()
    assert invoked.config == {"configurable": {"thread_id": "tighten-stub-20261224-093000"}}
    assert invoked.checkpoints.samefile(repo.checkpoints)
    record, = repo.records()
    assert (record["stub"], record["requested"]) == ("ok", "stub")


def test_a_stub_run_that_fails(repo: FakeSegments) -> None:
    repo.final = {"status": "failed", "error": "tighten exit code 3"}
    call = repo.call("tighten", "--stub", "fail", "--batch", "kaspa", "--min-sil", "9", "--title", "t", "--subtitle",
                     "s", "--force", "--thread", "mine", "--test-sandbox", "box")
    assert call.said.startswith("<tighten graph built>\nTighten graph | STUB MODE: fail\nthread: mine | checkpoints: ")
    assert call.said.endswith("GRAPH FAILED\n  tighten exit code 3\n")
    assert call.code == 1
    assert one_state(repo) == stub_state(stub="fail")
    record, = repo.records()
    assert (record["stub"], record["requested"], record["error"]) == ("fail", "stub", "tighten exit code 3")
    assert repo.files(repo.here) == []


# ── a real run ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_good_run(repo: FakeSegments) -> None:
    repo.batch.put_lane3("done")
    call = repo.call("tighten", "--batch", "kaspa")
    assert (call.said, call.code, call.crash) == (GOOD_RUN + FOOTER, 0, None)
    invoked, = repo.invoked
    assert invoked.given == real_state(repo)
    assert invoked.config == {"configurable": {"thread_id": "tighten-kaspa-20261224"}}
    assert invoked.checkpoints.samefile(repo.checkpoints)


def test_the_record_and_the_heartbeat_of_a_good_run(repo: FakeSegments) -> None:
    repo.call("tighten", "--batch", "kaspa")
    assert repo.records() == [{
        "run_id": "tighten-kaspa-20261224@2026-12-24T09:30:00", "lane": 3, "lane_name": "tighten",
        "thread": "tighten-kaspa-20261224", "started_at": "2026-12-24T09:30:00", "ended_at": "2026-12-24T09:31:30",
        "duration_s": 90.3, "status": "done", "stub": "", "dry_run": False, "requested": "kaspa", "summary": SUMMARY,
        "error": None}]
    assert repo.heartbeat() == {"lane_name": "tighten", "batch": "kaspa", "status": "done",
                                "updated_at": "2026-12-24T09:31:30"}


def test_a_failed_run(repo: FakeSegments) -> None:
    repo.batch.put_lane3("done")
    repo.final = {"status": "failed", "error": "tighten exit code 1; output tail:\nABORT: no"}
    call = repo.call("tighten", "--batch", "kaspa")
    assert call.said == f"""\
{BEFORE_THE_GRAPH}{RULE}<lane_runs.json: failed>
<lane_progress.json: failed>
GRAPH FAILED
  tighten exit code 1; output tail:
ABORT: no
"""
    assert (call.code, call.crash) == (1, None)
    record, = repo.records()
    assert (record["status"], record["summary"], record["error"]) == (
        "failed", None, "tighten exit code 1; output tail:\nABORT: no")
    assert repo.heartbeat() == {"lane_name": "tighten", "batch": "kaspa", "status": "failed",
                                "updated_at": "2026-12-24T09:31:30",
                                "error": "tighten exit code 1; output tail:\nABORT: no"}


@pytest.mark.parametrize("crash", [ValueError("no such column"), KeyboardInterrupt()])
def test_a_crash_ends_the_heartbeat_and_leaves_no_record(repo: FakeSegments, crash: BaseException) -> None:
    repo.batch.put_lane3("done")
    repo.final = crash
    call = repo.call("tighten", "--batch", "kaspa")
    assert call.crash is crash
    assert call.said == BEFORE_THE_GRAPH + "<lane_progress.json: crashed>\n"
    assert repo.records() == []
    assert repo.heartbeat() == {"lane_name": "tighten", "batch": "kaspa", "status": "crashed",
                                "updated_at": "2026-12-24T09:31:30", "error": f"{type(crash).__name__}: {crash}"}


def test_a_crash_of_a_resumed_run_says_what_a_resume_needs(repo: FakeSegments) -> None:
    repo.final = ValueError("no checkpoint")
    call = repo.call("tighten", "--batch", "kaspa", "--resume")
    assert call.crash is repo.final
    assert call.said.endswith("<lane_progress.json: crashed>\n! \n! (--resume needs a thread that already has a "
                              "checkpoint; run without --resume for a fresh batch.)\n")


# ── what each option does ───────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("options", "changed"), [
    (["--title", "a title"], {"title": "a title"}), (["--subtitle", "more"], {"subtitle": "more"}),
    (["--force"], {"force": True})])
def test_an_option_that_only_goes_into_the_state(repo: FakeSegments, options: list[str],
                                                 changed: dict[str, object]) -> None:
    call = repo.call("tighten", "--batch", "kaspa", *options)
    assert (call.said, call.code) == (GOOD_RUN, 0)
    assert one_state(repo) == real_state(repo, **changed)


@pytest.mark.parametrize(("given", "said"), [
    ("0.25", ""), ("0.2500000001", ""),
    ("0.15", "min-sil DEVIATION: 0.15s (canonical shorts default is 0.25s). A deviation is Mike's explicit per-batch call; "
     "this banner is its record (e.g. tutorial ran 0.95 for a captions-only batch, 2026-08-09).\n"),
    ("0.45", "min-sil DEVIATION: 0.45s (canonical shorts default is 0.25s). A deviation is Mike's explicit per-batch call; "
     "this banner is its record (e.g. tutorial ran 0.95 for a captions-only batch, 2026-08-09).\n"),
    ("2", "min-sil DEVIATION: 2.0s (canonical shorts default is 0.25s). A deviation is Mike's explicit per-batch call; "
     "this banner is its record (e.g. tutorial ran 0.95 for a captions-only batch, 2026-08-09).\n")])
def test_a_min_sil_of_its_own(repo: FakeSegments, given: str, said: str) -> None:
    call = repo.call("tighten", "--batch", "kaspa", "--min-sil", given)
    assert call.said == GOOD_RUN.replace(USUAL, said).replace("| min-sil 0.25s |", f"| min-sil {float(given)}s |")
    assert one_state(repo) == real_state(repo, min_sil=float(given))


def test_the_report_says_the_min_sil_of_the_summary(repo: FakeSegments) -> None:
    repo.final = {"status": "done", "tighten": {**SUMMARY, "min_sil": 0.45}}
    assert repo.call("tighten", "--batch", "kaspa").said == GOOD_RUN.replace("(min-sil 0.25s)", "(min-sil 0.45s)")


def test_a_thread_is_named_after_the_day_or_as_given(repo: FakeSegments) -> None:
    repo.now += timedelta(days=9)
    repo.call("tighten", "--batch", "kaspa")
    repo.call("tighten", "--batch", "kaspa", "--thread", "mine")
    assert [invoked.config for invoked in repo.invoked] == [
        {"configurable": {"thread_id": "tighten-kaspa-20270102"}}, {"configurable": {"thread_id": "mine"}}]


def test_a_resumed_run_hands_the_graph_no_state(repo: FakeSegments) -> None:
    call = repo.call("tighten", "--batch", "kaspa", "--resume")
    assert call.said == GOOD_RUN.replace("graph_checkpoints.sqlite\n", "graph_checkpoints.sqlite | RESUME\n")
    invoked, = repo.invoked
    assert (invoked.given, invoked.config) == (None, {"configurable": {"thread_id": "tighten-kaspa-20261224"}})


def test_an_out_base_stays_as_given_and_both_plans_are_looked_for_in_it(repo: FakeSegments) -> None:
    repo.put_file(repo.here / "out" / "clip-plan.json", CLIP_PLAN)
    repo.put_file(repo.here / "out" / "tighten-plan.json", {"clips": PLAN["clips"][1:]})
    call = repo.call("tighten", "--batch", "kaspa", "--out-base", "out")
    assert "\nTighten graph | kaspa | 1 clips | min-sil 0.25s | master 1080x1920\n" in call.said
    assert one_state(repo) == real_state(repo, out_base="out", plan_path=os.path.join("out", "tighten-plan.json"),
                                         clip_plan_path=os.path.join("out", "clip-plan.json"), expected=EXPECTED[1:])


def test_files_of_its_own_hang_on_the_current_folder(repo: FakeSegments) -> None:
    plan = repo.put_file(repo.here / "t.json", {"clips": PLAN["clips"][:1]})
    clip_plan = repo.put_file(repo.here / "c.json", {**CLIP_PLAN, "source_vertical": None})
    master = repo.put_file(repo.here / "mine.mp4", "no real video")
    words = repo.put_file(repo.here / "w.json", WORDS)
    call = repo.call("tighten", "--batch", "kaspa", "--plan", "t.json", "--clip-plan", "c.json", "--master", "mine.mp4",
                     "--transcript", "w.json")
    assert call.said.startswith(f"{USUAL}<ffprobe: the length of mine.mp4>\n<ffprobe: the size of mine.mp4>\n")
    assert one_state(repo) == real_state(repo, plan_path=str(plan), clip_plan_path=str(clip_plan), master=str(master),
                                         transcript=str(words), expected=EXPECTED[:1])


def test_the_transcript_is_the_one_named_after_the_master(repo: FakeSegments) -> None:
    master = repo.put_file(repo.root / "elsewhere" / "m.mp4", "no real video")
    repo.put_file(repo.shorts / "clip-plan.json", {**CLIP_PLAN, "source_vertical": str(master)})
    words = repo.put_file(transcript(repo, "m"), WORDS)
    repo.call("tighten", "--batch", "kaspa")
    assert one_state(repo) == real_state(repo, master=str(master), transcript=str(words))


def test_a_master_of_another_size_is_warned_of(repo: FakeSegments) -> None:
    repo.size = b"720,1280\n"
    call = repo.call("tighten", "--batch", "kaspa")
    assert call.said == GOOD_RUN.replace(PROBES, PROBES + SMALL_MASTER).replace("master 1080x1920", "master 720x1280")
    assert one_state(repo) == real_state(repo, master_geometry="720x1280")


# ── a sandbox ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_sandbox_run(repo: FakeSegments) -> None:
    repo.batch.put_lane3("done")
    folder = repo.here / "box" / "shorts" / "kaspa"
    plan = repo.put_file(folder / "tighten-plan.json", PLAN)
    clip_plan = repo.put_file(folder / "clip-plan.json", CLIP_PLAN)
    repo.size = b"720,1280\n"
    repo.final = {"status": "done", "tighten": {**SUMMARY, "sandbox": True, "total_s": None, "clip_durations": None}}
    call = repo.call("tighten", "--batch", "kaspa", "--test-sandbox", "box", "--out-base", "x")
    assert call.said == f"""\
{USUAL}{PROBES}<the heartbeat is kaspa's>
<tighten graph built>
Tighten graph | kaspa | 2 clips | min-sil 0.25s | master 720x1280 | TEST SANDBOX box
thread: tighten-kaspa-20261224 | checkpoints: graph_checkpoints.sqlite
{RULE}<tighten graph runs>
<lane_progress.json: node_done>
{RULE}<lane_runs.json: done>
<lane_progress.json: done>
GRAPH DONE
  ** TEST SANDBOX RUN — nothing was written to production paths **
  batch: kaspa · 2 clips tightened+desilenced (min-sil 0.25s) · ?s total
  dashboard: video-creation/shorts/kaspa/dashboard.html · progress at the 2nd-review gate
  next: Mike's 2nd review of the tightened clips on the dashboard; then 5C (optional) -> captions (6) -> remotion-builder \
(7) -> publish (8).
"""
    assert one_state(repo) == real_state(repo, out_base=str(folder), plan_path=str(plan), clip_plan_path=str(clip_plan),
                                         test_sandbox="box", master_geometry="720x1280")
    assert repo.files(repo.here) == ["box", "box/shorts", "box/shorts/kaspa", "box/shorts/kaspa/clip-plan.json",
                                     "box/shorts/kaspa/tighten-plan.json"]


def test_a_new_sandbox_is_made_before_its_plan_is_missed(repo: FakeSegments) -> None:
    call = repo.call("tighten", "--batch", "kaspa", "--test-sandbox", "box")
    assert (call.said, call.code) == (f"{USUAL}! tighten-plan.json not found: "
                                      f"<root>/here/box/shorts/kaspa/tighten-plan.json\n{NEEDS_A_PLAN}", 1)
    assert repo.files(repo.here) == ["box", "box/shorts", "box/shorts/kaspa"]


# ── what it refuses ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_no_batch_is_refused_before_the_min_sil_is_said(repo: FakeSegments) -> None:
    call = repo.call("tighten", "--min-sil", "9")
    assert (call.said, call.code) == ("! --batch is required for a real run.\n", 1)


@pytest.mark.parametrize(("given", "shown"), [("0.1499", "0.1499"), ("2.01", "2.01"), ("-1", "-1.0"), ("inf", "inf")])
def test_a_min_sil_out_of_range_is_refused_before_a_sandbox_is_made(repo: FakeSegments, given: str, shown: str) -> None:
    call = repo.call("tighten", "--batch", "kaspa", f"--min-sil={given}", "--test-sandbox", "box")
    assert call.said.startswith(f"min-sil DEVIATION: {shown}s (canonical")
    assert call.said.endswith(f", 2026-08-09).\n! --min-sil {shown}s is outside the sane 0.15-2.0s range.\n")
    assert (call.code, repo.files(repo.here)) == (1, [])


def refusals() -> list[Any]:
    """What is on disk instead (None: nothing), the options, and the refusal."""
    both = {"tighten-plan.json": None, "clip-plan.json": None}
    folder = "<root>/repo/video-creation/shorts/kaspa"
    no_json = "! plan file is not valid JSON: Expecting value: line 1 column 11 (char 10)\n"
    no_source = {k: v for k, v in CLIP_PLAN.items() if k != "source_vertical"}
    return [
        (both, [], f"! tighten-plan.json not found: {folder}/tighten-plan.json\n{NEEDS_A_PLAN}"),
        ({}, ["--plan", "no.json"], f"! tighten-plan.json not found: <root>/here/no.json\n{NEEDS_A_PLAN}"),
        ({"clip-plan.json": None, "tighten-plan.json": "{"}, [], f"! clip-plan.json not found: {folder}/clip-plan.json\n"),
        ({}, ["--clip-plan", "no.json"], "! clip-plan.json not found: <root>/here/no.json\n"),
        ({"tighten-plan.json": '{"clips": '}, [], no_json), ({"clip-plan.json": '{"clips": '}, [], no_json),
        ({"clip-plan.json": no_source}, [], "! clip-plan.json has no source_vertical and no --master given.\n"),
        ({"clip-plan.json": {**CLIP_PLAN, "source_vertical": "media/no.mp4"}}, [],
         "! vertical master not found: <root>/repo/media/no.mp4\n"),
        ({}, ["--master", "no.mp4"], "! vertical master not found: <root>/here/no.mp4\n"),
        ({"clip-plan.json": {**CLIP_PLAN, "source_vertical": "media/other.mp4"}, "../../../media/other.mp4": "video"}, [],
         "! whisper transcript not found: <root>/repo/video-creation/livestream-repurpose/transcripts/other/other.json\n"),
        ({}, ["--transcript", "no.json"], "! whisper transcript not found: <root>/here/no.json\n"),
        ({"words.json": {"segments": [{"start": 0, "end": 1}]}},
         ["--transcript", "../repo/video-creation/shorts/kaspa/words.json"],
         f"! transcript has no word timestamps: {folder}/words.json\n"),
        ({"tighten-plan.json": {}}, [],
         "<ffprobe: the length of kaspa VERTICAL.mp4>\n! ABORT: tighten-plan.json has no clips[]\n")]


@pytest.mark.parametrize(("on_disk", "options", "said"), refusals())
def test_a_refusal(repo: FakeSegments, on_disk: dict[str, object], options: list[str], said: str) -> None:
    for name, data in on_disk.items():
        if data is None:
            (repo.shorts / name).unlink()
        else:
            repo.put_file(repo.shorts / name, data)
    call = repo.call("tighten", "--batch", "kaspa", *options)
    assert (call.said, call.code, call.crash) == (USUAL + said, 1, None)
    assert (repo.invoked, repo.data.exists(), repo.files(repo.here)) == ([], False, [])


def test_a_master_that_can_not_be_probed(repo: FakeSegments) -> None:
    repo.size = OSError("no ffprobe")
    call = repo.call("tighten", "--batch", "kaspa")
    assert (call.said, call.code) == (
        f"{USUAL}{PROBES}! cannot probe the master: <root>/repo/media/kaspa VERTICAL.mp4\n", 1)
    repo.length = OSError("no ffprobe")                 # tighten_clips.dur lets it out
    assert repo.call("tighten", "--batch", "kaspa").crash is repo.length
    assert repo.invoked == []


def test_a_clip_plan_that_is_no_object_breaks_where_it_is_first_read(repo: FakeSegments) -> None:
    repo.put_file(repo.shorts / "clip-plan.json", "[]")
    first = repo.call("tighten", "--batch", "kaspa")
    assert (first.said, type(first.crash)) == (USUAL, AttributeError)
    later = repo.call("tighten", "--batch", "kaspa", "--master", "no.mp4")      # its master is looked for before that
    assert (later.said, later.code) == (f"{USUAL}! vertical master not found: <root>/here/no.mp4\n", 1)


def test_no_footer_for_a_batch_that_is_not_in_the_registry(repo: FakeSegments) -> None:
    repo.put_file(repo.batch.registry, {"batches": []})
    call = repo.call("tighten", "--batch", "kaspa")
    assert (call.said, call.code) == (GOOD_RUN, 0)
