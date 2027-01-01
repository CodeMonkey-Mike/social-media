"""Pins `run.py publish` (Mike's order D3-1, roadmap D3): its options, the state it hands the graph, what it prints, what
it writes and how it ends, the same before and after its code is cut into modules. What it refuses:
test_run_publish_refusals.py.

Every call goes through run.py's table of subcommands, in a made-up repo with stand-ins for all it reaches outside
(fake_segments.py). The checks of publish-meta.json, the id's prefix and the number of a slug are publish-shorts.py's own,
for real. That script is loaded, never run: a run of it fills Mike's posting queue.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_run_publish.py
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

from fake_segments import FakeSegments, fake_segments, one_state

RULE = "-" * 60 + "\n"
BLOCK = "  " + "-" * 68 + "\n"
ASKED = "<the Remotion repo is asked for>\n"
HALVING: dict[str, Any] = {"n": 1, "slug": "halving", "phase": "7-built", "gate": "self-QA PASS"}
ETF: dict[str, Any] = {"n": 4, "slug": "04-etf", "phase": "7-built", "gate": "PASS"}        # a number in front of its slug
RATES: dict[str, Any] = {"n": 2, "slug": "rates", "phase": "6-transcribed", "gate": "ready-for-build"}
MINING: dict[str, Any] = {"n": 3, "slug": "mining", "phase": "7-built", "gate": "BLOCKED: b-roll"}
PROGRESS = {"batch": "kaspa", "clips": [HALVING, RATES, ETF, MINING]}
WORDS: dict[str, Any] = {"hook": "a hook", "caption": "a caption", "tags": ["kaspa"]}
META = {"batch": "kaspa", "clips": [{"slug": "halving", **WORDS}, {"slug": "04-etf", **WORDS}]}
STATE_KEYS = ["batch", "run_date", "meta_path", "out_root", "dest_root", "shorts_json", "progress_path", "id_prefix",
              "test_sandbox", "stub", "expected", "status", "only_slugs"]
SUMMARY: dict[str, Any] = {
    "batch": "kaspa", "date": "2026-12-24", "clips": 2, "added": 1, "skipped": 1, "queue_total": 90, "lint": "clean",
    "dest_dir": "schedule-tweets/shorts/kaspa-2026-12-24"}
HELP = """\
usage: run.py publish [-h] [--batch BATCH] [--date DATE] [--meta META] [--id-prefix ID_PREFIX]
                      [--out-root OUT_ROOT] [--dest-root DEST_ROOT] [--shorts-json SHORTS_JSON]
                      [--progress-json PROGRESS_JSON] [--thread THREAD] [--resume]
                      [--stub {ok,fail}] [--test-sandbox TEST_SANDBOX]

Run the Lane 2 PUBLISH segment (Phase 8 exec) through LangGraph. Run AS SOON AS every clip is
7-built with a PASS gate — staging IS Mike's review handoff (2026-08-07); an authorization note
gates POSTING only. The judgment fields land in publish-meta.json BEFORE the run. Stages the queue
only — POSTING stays Mike-gated.

options:
  -h, --help            show this help message and exit
  --batch BATCH
  --date DATE           publish date — MUST match the batch's first publish run (a different date
                        re-queues everything under new ids)
  --meta META           publish-meta.json (default shorts/<batch>/publish-meta.json)
  --id-prefix ID_PREFIX
  --out-root OUT_ROOT
  --dest-root DEST_ROOT
  --shorts-json SHORTS_JSON
  --progress-json PROGRESS_JSON
  --thread THREAD
  --resume
  --stub {ok,fail}
  --test-sandbox TEST_SANDBOX
"""
USAGE = "".join(f"! {line}\n" for line in HELP.splitlines()[:4])
HELD_BACK = f"""\
{BLOCK}  INCREMENTAL PUBLISH - staging 2 ready clip(s); 2 NOT publishable yet and deliberately held back:
    - rates: phase=6-transcribed gate=ready-for-build
    - mining: phase=7-built gate=BLOCKED: b-roll
  Re-run this SAME command (same --date 2026-12-24) as each lands; already-staged clips are skipped.
{BLOCK}"""
BEFORE_THE_GRAPH = f"""\
{ASKED}{HELD_BACK}<the heartbeat is kaspa's>
<publish graph built>
Publish graph | kaspa | 2 of 4 clips | date 2026-12-24
thread: publish-kaspa-20261224 | checkpoints: graph_checkpoints.sqlite
{RULE}<publish graph runs>
<lane_progress.json: node_done>
"""
NEXT = """\
  All staged copies md5-verified against their CURRENT renders; entries complete; all 7 platforms pending.
  next: Mike reviews on the :8766 dashboard. POSTING stays his — sequential, one poster at a time, never parallel.
"""
GOOD_RUN = f"""\
{BEFORE_THE_GRAPH}{RULE}<lane_runs.json: done>
<lane_progress.json: done>
GRAPH DONE
  batch: kaspa · date 2026-12-24 · 2 clips · 1 added / 1 already present
  dest:  schedule-tweets/shorts/kaspa-2026-12-24 · queue total 90 · lint clean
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


@contextmanager
def batch_to_publish(root: Path) -> Generator[FakeSegments]:
    """The batch `kaspa` with two shorts that are ready and two that aren't, not registered, and a graph that ends well."""
    with fake_segments(root) as repo:
        repo.copy_real("scripts/publish-shorts.py", "scripts/sibling_repos.py")
        repo.put_file(repo.shorts / "progress.json", PROGRESS)
        repo.put_file(repo.shorts / "publish-meta.json", META)
        for render in ("1-halving.mp4", "3-mining.mp4", "4-etf.mp4"):       # mining's is there too, and proves nothing
            repo.put_file(repo.renders / render, "no real video")
        repo.final = {"status": "done", "publish": SUMMARY}
        yield repo


@pytest.fixture(name="repo")
def made_up_repo(tmp_path: Path) -> Generator[FakeSegments]:
    with batch_to_publish(tmp_path) as repo:
        yield repo


def ready_clips(renders: str, day: str = "20261224", prefix: str = "k") -> list[dict[str, object]]:
    return [{"n": n, "slug": slug, "id": f"{prefix}-{day}-{slug}", "render": os.path.join(renders, f"{n}-{slug}.mp4"),
             "staged_name": f"{n}-{slug}.mp4"} for n, slug in ((1, "halving"), (4, "etf"))]


def real_state(repo: FakeSegments, **other: object) -> dict[str, object]:
    """What a real run hands the graph, but for what an option changes."""
    posts = repo.repo / "schedule-tweets"
    return {"batch": "kaspa", "run_date": "2026-12-24", "meta_path": str(repo.shorts / "publish-meta.json"),
            "out_root": str(repo.renders.parent), "dest_root": str(posts / "shorts"),
            "shorts_json": str(posts / "data" / "shorts.json"), "progress_path": str(repo.shorts / "progress.json"),
            "id_prefix": "", "test_sandbox": "", "stub": "", "expected": ready_clips(str(repo.renders)),
            "status": "running", "only_slugs": "halving,etf", **other}


def stub_state(stub: str, run_date: str = "2026-12-24") -> dict[str, object]:
    return {"batch": "stub-batch", "run_date": run_date, "meta_path": "stub-meta.json", "out_root": "stub-out",
            "dest_root": "stub-dest", "shorts_json": "stub-shorts.json", "progress_path": "stub-progress.json",
            "id_prefix": "", "test_sandbox": "", "stub": stub,
            "expected": [{"n": 1, "slug": "stub-clip", "id": "sb-20260101-stub-clip",
                          "render": "stub-out/stub-batch/1-stub-clip.mp4", "staged_name": "1-stub-clip.mp4"}],
            "status": "running"}


# ── its options ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_help(repo: FakeSegments) -> None:
    call = repo.call("publish", "--help")
    assert (call.said, call.code, call.crash) == (HELP, 0, None)


@pytest.mark.parametrize(("options", "error"), [
    (["--stub", "maybe"], "argument --stub: invalid choice: 'maybe' (choose from "),
    (["--date"], "argument --date: expected one argument\n"),
    (["--batch", "kaspa", "--force"], "unrecognized arguments: --force\n")])
def test_an_option_argparse_refuses(repo: FakeSegments, options: list[str], error: str) -> None:
    call = repo.call("publish", *options)
    assert call.said.startswith(f"{USAGE}! run.py publish: error: {error}")     # Python words the choices its own way
    assert call.code == 2


# ── a stub run ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_stub_run(repo: FakeSegments) -> None:
    repo.batch.put_lane3("pending")
    repo.final = {"status": "done", "publish": {"batch": "kaspa", "stub": True, "added": 1}}
    call = repo.call("publish", "--stub", "ok")
    assert call.said == f"""\
<publish graph built>
Publish graph | STUB MODE: ok
thread: publish-stub-20261224-093000 | checkpoints: graph_checkpoints.sqlite
{RULE}<publish graph runs>
<lane_progress.json: node_done>
{RULE}<lane_runs.json: done>
<lane_progress.json: done>
GRAPH DONE
  batch: kaspa (stub) · 1 added
"""
    assert (call.code, call.crash) == (0, None)
    invoked, = repo.invoked
    assert invoked.given == stub_state("ok")
    assert [*invoked.given] == STATE_KEYS[:-1]
    assert invoked.config == {"configurable": {"thread_id": "publish-stub-20261224-093000"}}
    assert invoked.checkpoints.samefile(repo.checkpoints)
    record, = repo.records()
    assert (record["lane"], record["stub"], record["requested"]) == (5, "ok", "stub")


def test_a_stub_run_takes_the_date_and_looks_at_nothing_else(repo: FakeSegments) -> None:
    repo.final = {"status": "failed", "error": "publish exit code 3"}
    call = repo.call("publish", "--stub", "fail", "--batch", "kaspa", "--date", "2026-01-02", "--meta", "m", "--id-prefix",
                     "x", "--out-root", "o", "--dest-root", "d", "--shorts-json", "s", "--progress-json", "p", "--thread",
                     "mine", "--test-sandbox", "box")
    assert call.said.startswith("<publish graph built>\nPublish graph | STUB MODE: fail\nthread: mine | checkpoints: ")
    assert call.said.endswith("GRAPH FAILED\n  publish exit code 3\n")
    assert (call.code, one_state(repo), repo.files(repo.here)) == (1, stub_state("fail", "2026-01-02"), [])


# ── a real run ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_good_run(repo: FakeSegments) -> None:
    repo.batch.put_lane3("pending")
    call = repo.call("publish", "--batch", "kaspa")
    assert (call.said, call.code, call.crash) == (GOOD_RUN + FOOTER, 0, None)
    invoked, = repo.invoked
    assert invoked.given == real_state(repo)
    assert [*invoked.given] == STATE_KEYS
    assert [[*clip] for clip in invoked.given["expected"]] == [["n", "slug", "id", "render", "staged_name"]] * 2
    assert invoked.config == {"configurable": {"thread_id": "publish-kaspa-20261224"}}
    assert invoked.checkpoints.samefile(repo.checkpoints)


def test_it_stages_nothing_by_itself(repo: FakeSegments, monkeypatch: pytest.MonkeyPatch) -> None:
    """The graph does that: here nothing is written but the run record, the heartbeat and the checkpoints."""
    monkeypatch.setattr(sys, "dont_write_bytecode", True)       # Python's own cache of publish-shorts.py
    before, folders = repo.contents(), repo.files(repo.repo)
    assert repo.call("publish", "--batch", "kaspa").code == 0
    after = repo.contents()
    made = {name for name in after if name not in before}
    assert made == {"graph-data/graph_checkpoints.sqlite", "graph-data/lane_progress.json", "graph-data/lane_runs.json"}
    assert {name: data for name, data in after.items() if name not in made} == before
    assert (repo.files(repo.repo), repo.files(repo.here)) == (folders, [])


def test_the_record_and_the_heartbeat_of_a_good_run(repo: FakeSegments) -> None:
    repo.call("publish", "--batch", "kaspa")
    assert repo.records() == [{
        "run_id": "publish-kaspa-20261224@2026-12-24T09:30:00", "lane": 5, "lane_name": "publish",
        "thread": "publish-kaspa-20261224", "started_at": "2026-12-24T09:30:00", "ended_at": "2026-12-24T09:31:30",
        "duration_s": 90.3, "status": "done", "stub": "", "dry_run": False, "requested": "kaspa", "summary": SUMMARY,
        "error": None}]
    assert repo.heartbeat() == {"lane_name": "publish", "batch": "kaspa", "status": "done",
                                "updated_at": "2026-12-24T09:31:30"}


def test_a_failed_run(repo: FakeSegments) -> None:
    repo.batch.put_lane3("pending")
    repo.final = {"status": "failed", "error": "publish exit code 1; output tail:\nERROR: no"}
    call = repo.call("publish", "--batch", "kaspa")
    assert call.said == f"""\
{BEFORE_THE_GRAPH}{RULE}<lane_runs.json: failed>
<lane_progress.json: failed>
GRAPH FAILED
  publish exit code 1; output tail:
ERROR: no
"""
    assert (call.code, call.crash) == (1, None)
    record, = repo.records()
    assert (record["status"], record["summary"], record["error"]) == (
        "failed", None, "publish exit code 1; output tail:\nERROR: no")


def test_a_run_that_says_nothing_of_how_it_ended(repo: FakeSegments) -> None:
    repo.final = {}
    call = repo.call("publish", "--batch", "kaspa")
    assert call.said.endswith("<lane_runs.json: unknown>\n<lane_progress.json: unknown>\nGRAPH ?\n  no error detail\n")
    assert call.code == 1


def test_the_report_of_a_summary_with_gaps(repo: FakeSegments) -> None:
    repo.final = {"status": "done", "publish": {"batch": "monero"}}
    call = repo.call("publish", "--batch", "kaspa")
    assert call.said.endswith(
        "GRAPH DONE\n  batch: monero · date None · None clips · None added / None already present\n"
        f"  dest:  None · queue total None · lint None\n{NEXT}")
    assert call.code == 0


@pytest.mark.parametrize("crash", [ValueError("no such column"), KeyboardInterrupt()])
def test_a_crash_ends_the_heartbeat_and_leaves_no_record(repo: FakeSegments, crash: BaseException) -> None:
    repo.batch.put_lane3("pending")
    repo.final = crash
    call = repo.call("publish", "--batch", "kaspa")
    assert call.crash is crash
    assert call.said == BEFORE_THE_GRAPH + "<lane_progress.json: crashed>\n"
    assert repo.records() == []
    assert repo.heartbeat() == {"lane_name": "publish", "batch": "kaspa", "status": "crashed",
                                "updated_at": "2026-12-24T09:31:30", "error": f"{type(crash).__name__}: {crash}"}


def test_a_crash_of_a_resumed_run_says_what_a_resume_needs(repo: FakeSegments) -> None:
    repo.final = ValueError("no checkpoint")
    call = repo.call("publish", "--batch", "kaspa", "--resume")
    assert call.crash is repo.final
    assert call.said.endswith("<lane_progress.json: crashed>\n! \n! (--resume needs a thread that already has a "
                              "checkpoint; run without --resume for a fresh batch.)\n")


# ── what each option does ───────────────────────────────────────────────────────────────────────────────────────────
def test_a_date_of_its_own(repo: FakeSegments) -> None:
    call = repo.call("publish", "--batch", "kaspa", "--date", "2026-01-02")
    assert "(same --date 2026-01-02) as each lands" in call.said
    assert "\nPublish graph | kaspa | 2 of 4 clips | date 2026-01-02\nthread: publish-kaspa-20260102 | " in call.said
    assert one_state(repo) == real_state(repo, run_date="2026-01-02", expected=ready_clips(str(repo.renders), "20260102"))


def test_the_date_is_the_day_the_run_starts(repo: FakeSegments) -> None:
    repo.now += timedelta(days=9)
    call = repo.call("publish", "--batch", "kaspa")
    assert "| date 2027-01-02\nthread: publish-kaspa-20270102 | " in call.said
    assert one_state(repo) == real_state(repo, run_date="2027-01-02", expected=ready_clips(str(repo.renders), "20270102"))


def test_an_empty_date_stays_empty(repo: FakeSegments) -> None:
    call = repo.call("publish", "--batch", "kaspa", "--date", "")
    assert "| 2 of 4 clips | date \nthread: publish-kaspa- | " in call.said
    assert one_state(repo) == real_state(repo, run_date="", expected=ready_clips(str(repo.renders), ""))


def test_a_prefix_of_its_own(repo: FakeSegments) -> None:
    repo.call("publish", "--batch", "kaspa", "--id-prefix", "xy")
    assert one_state(repo) == real_state(repo, id_prefix="xy", expected=ready_clips(str(repo.renders), prefix="xy"))


def test_a_thread_of_its_own(repo: FakeSegments) -> None:
    call = repo.call("publish", "--batch", "kaspa", "--thread", "mine")
    assert "\nthread: mine | checkpoints: graph_checkpoints.sqlite\n" in call.said
    invoked, = repo.invoked
    assert invoked.config == {"configurable": {"thread_id": "mine"}}


def test_a_resumed_run_hands_the_graph_no_state(repo: FakeSegments) -> None:
    call = repo.call("publish", "--batch", "kaspa", "--resume")
    assert call.said == GOOD_RUN.replace("graph_checkpoints.sqlite\n", "graph_checkpoints.sqlite | RESUME\n")
    invoked, = repo.invoked
    assert (invoked.given, invoked.config) == (None, {"configurable": {"thread_id": "publish-kaspa-20261224"}})


def test_an_empty_option_is_as_good_as_none(repo: FakeSegments) -> None:
    empty = [word for option in ("--meta", "--id-prefix", "--out-root", "--dest-root", "--shorts-json", "--progress-json",
                                 "--thread", "--test-sandbox") for word in (option, "")]
    call = repo.call("publish", "--batch", "kaspa", *empty)
    assert (call.said, call.code) == (GOOD_RUN, 0)
    assert one_state(repo) == real_state(repo)


def test_a_place_of_its_own_stays_as_given_but_for_the_meta(repo: FakeSegments) -> None:
    """All from the current folder. The Remotion repo isn't asked for when --out-root is there."""
    repo.put_file(repo.here / "p.json", {"clips": [ETF]})
    meta = repo.put_file(repo.here / "m.json", META)
    repo.put_file(repo.here / "o" / "kaspa" / "4-etf.mp4", "no real video")
    call = repo.call("publish", "--batch", "kaspa", "--out-root", "o", "--dest-root", "d", "--shorts-json", "s.json",
                     "--progress-json", "p.json", "--meta", "m.json")
    assert call.said.startswith("<the heartbeat is kaspa's>\n<publish graph built>\nPublish graph | kaspa | 1 of 1 clips |")
    assert one_state(repo) == real_state(repo, out_root="o", dest_root="d", shorts_json="s.json", progress_path="p.json",
                                         meta_path=str(meta), only_slugs="etf",
                                         expected=ready_clips(os.path.join("o", "kaspa"))[1:])
    assert not (repo.here / "d").exists()


def test_the_places_are_named_after_the_batch(repo: FakeSegments) -> None:
    folder = repo.shorts.parent / "meme-coins"
    progress = repo.put_file(folder / "progress.json", {"clips": [HALVING]})
    meta = repo.put_file(folder / "publish-meta.json", META)
    render = repo.put_file(repo.renders.parent / "meme-coins" / "1-halving.mp4", "no real video")
    call = repo.call("publish", "--batch", "meme-coins")
    assert "\nthread: publish-meme-coins-20261224 | " in call.said
    clip = {**ready_clips("", prefix="mc")[0], "render": str(render)}
    assert one_state(repo) == real_state(repo, batch="meme-coins", progress_path=str(progress), meta_path=str(meta),
                                         expected=[clip], only_slugs="halving")


# ── which clips it takes ────────────────────────────────────────────────────────────────────────────────────────────
def test_nothing_is_said_when_every_clip_is_ready(repo: FakeSegments) -> None:
    repo.put_file(repo.shorts / "progress.json", {"clips": [HALVING, ETF]})
    call = repo.call("publish", "--batch", "kaspa")
    assert call.said == GOOD_RUN.replace(HELD_BACK, "").replace("2 of 4 clips", "2 of 2 clips")
    assert one_state(repo) == real_state(repo)


@pytest.mark.parametrize("clip", [
    {**HALVING, "phase": "7-build"}, {**HALVING, "phase": " 7-built"}, {**HALVING, "phase": None}, {**HALVING, "gate": "pass"},
    {**HALVING, "gate": None}, {"n": 1, "slug": "halving", "phase": "7-built"}])
def test_a_clip_that_is_not_ready_is_held_back(repo: FakeSegments, clip: dict[str, object]) -> None:
    repo.put_file(repo.shorts / "progress.json", {"clips": [clip, ETF]})
    call = repo.call("publish", "--batch", "kaspa")
    assert "staging 1 ready clip(s); 1 NOT publishable yet" in call.said
    assert f"\n    - halving: phase={clip['phase']} gate={clip.get('gate')}\n" in call.said
    assert one_state(repo)["only_slugs"] == "etf"


def test_a_ready_clip_without_a_number(repo: FakeSegments) -> None:
    render = repo.put_file(repo.renders / "None-halving.mp4", "no real video")
    repo.put_file(repo.shorts / "progress.json", {"clips": [{**HALVING, "n": None}]})
    assert repo.call("publish", "--batch", "kaspa").code == 0
    assert one_state(repo)["expected"] == [{"n": None, "slug": "halving", "id": "k-20261224-halving", "render": str(render),
                                            "staged_name": "None-halving.mp4"}]


def test_a_year_in_front_of_a_slug_is_part_of_its_name(repo: FakeSegments) -> None:
    """Only the clip's own number goes: 2026-bear-market-scoreboard was looked for as bear-market-scoreboard (2027-pumps)."""
    slug = "2026-bear-market"
    repo.put_file(repo.shorts / "progress.json", {"clips": [{**ETF, "slug": slug}]})
    repo.put_file(repo.shorts / "publish-meta.json", {"clips": [{"slug": slug, **WORDS}]})
    (repo.renders / "4-etf.mp4").rename(repo.renders / f"4-{slug}.mp4")
    repo.call("publish", "--batch", "kaspa")
    state = one_state(repo)
    assert [(e["slug"], e["staged_name"]) for e in state["expected"]] == [(slug, f"4-{slug}.mp4")]
    assert state["only_slugs"] == slug


def test_a_batch_that_is_partly_staged_goes_on_under_the_same_date(repo: FakeSegments) -> None:
    """Every ready clip is handed on again: publish-shorts.py skips what is in the queue."""
    staged = repo.repo / "schedule-tweets" / "shorts"
    repo.put_file(staged / "kaspa-2026-12-24" / "1-halving.mp4", "no real video")
    repo.put_file(staged / "kaspa-2026-12-01", "a file, no folder")
    (staged / "nvidia-2026-12-01").mkdir()
    (staged / "kaspax-2026-12-01").mkdir()                  # its name only begins alike
    call = repo.call("publish", "--batch", "kaspa")
    assert (call.said, call.code) == (GOOD_RUN, 0)
    assert one_state(repo) == real_state(repo)


# ── a sandbox ───────────────────────────────────────────────────────────────────────────────────────────────────────
def put_sandbox(repo: FakeSegments) -> Path:
    box = repo.here / "box"
    repo.put_file(box / "shorts" / "kaspa" / "progress.json", {"clips": [ETF]})
    repo.put_file(box / "shorts" / "kaspa" / "publish-meta.json", META)
    repo.put_file(box / "out" / "kaspa" / "4-etf.mp4", "no real video")
    return box


def test_a_sandbox_run(repo: FakeSegments) -> None:
    repo.batch.put_lane3("pending")
    box = put_sandbox(repo)
    repo.final = {"status": "done", "publish": {**SUMMARY, "sandbox": True}}
    call = repo.call("publish", "--batch", "kaspa", "--test-sandbox", "box")
    assert call.said == f"""\
<the heartbeat is kaspa's>
<publish graph built>
Publish graph | kaspa | 1 of 1 clips | date 2026-12-24 | TEST SANDBOX box
thread: publish-kaspa-20261224 | checkpoints: graph_checkpoints.sqlite
{RULE}<publish graph runs>
<lane_progress.json: node_done>
{RULE}<lane_runs.json: done>
<lane_progress.json: done>
GRAPH DONE
  ** TEST SANDBOX RUN — nothing was written to production paths **
  batch: kaspa · date 2026-12-24 · 2 clips · 1 added / 1 already present
  dest:  schedule-tweets/shorts/kaspa-2026-12-24 · queue total 90 · lint clean
{NEXT}"""
    folder = box / "shorts" / "kaspa"
    assert one_state(repo) == real_state(
        repo, out_root=str(box / "out"), dest_root=str(box / "shorts-dest"), shorts_json=str(box / "shorts.json"),
        progress_path=str(folder / "progress.json"), meta_path=str(folder / "publish-meta.json"), test_sandbox="box",
        expected=ready_clips(str(box / "out" / "kaspa"))[1:], only_slugs="etf")
    assert (box / "shorts-dest").is_dir()
    assert (box / "shorts.json").read_text(encoding="utf-8") == (
        '{\n  "$note": "TEST SANDBOX shorts.json - not production",\n  "shorts": []\n}')


def test_a_place_of_its_own_wins_in_a_sandbox_too(repo: FakeSegments) -> None:
    box = put_sandbox(repo)
    repo.put_file(repo.here / "p.json", {"clips": [HALVING]})
    meta = repo.put_file(repo.here / "m.json", META)
    repo.put_file(repo.here / "o" / "kaspa" / "1-halving.mp4", "no real video")
    call = repo.call("publish", "--batch", "kaspa", "--test-sandbox", str(box), "--out-root", "o", "--dest-root", "d",
                     "--shorts-json", "s.json", "--progress-json", "p.json", "--meta", "m.json")
    assert call.code == 0
    assert one_state(repo) == real_state(repo, out_root="o", dest_root="d", shorts_json="s.json", progress_path="p.json",
                                         meta_path=str(meta), test_sandbox=str(box), only_slugs="halving",
                                         expected=ready_clips(os.path.join("o", "kaspa"))[:1])
    assert (repo.here / "d").is_dir()
    assert (repo.here / "s.json").read_text(encoding="utf-8").startswith('{\n  "$note": "TEST SANDBOX shorts.json - ')
    assert not {"shorts-dest", "shorts.json"} & {*repo.files(box)}


def test_a_sandbox_keeps_the_queue_it_has(repo: FakeSegments) -> None:
    queue = repo.put_file(put_sandbox(repo) / "shorts.json", "as it was")
    repo.put_file(repo.here / "box" / "shorts-dest" / "kaspa-2026-12-24" / "a.mp4", "as it was")
    assert repo.call("publish", "--batch", "kaspa", "--test-sandbox", "box").code == 0
    assert queue.read_text(encoding="utf-8") == "as it was"


def test_a_sandbox_with_only_its_queue_gets_the_folder_too(repo: FakeSegments) -> None:
    repo.put_file(put_sandbox(repo) / "shorts.json", "as it was")
    assert repo.call("publish", "--batch", "kaspa", "--test-sandbox", "box").code == 0
    assert (repo.here / "box" / "shorts-dest").is_dir()


def test_a_new_sandbox_is_made_before_its_meta_is_missed(repo: FakeSegments) -> None:
    call = repo.call("publish", "--batch", "kaspa", "--test-sandbox", "box")
    assert call.said.startswith("! publish-meta.json not found: <root>/here/box/shorts/kaspa/publish-meta.json\n")
    assert (call.code, repo.files(repo.here)) == (1, ["box", "box/shorts-dest", "box/shorts.json"])
