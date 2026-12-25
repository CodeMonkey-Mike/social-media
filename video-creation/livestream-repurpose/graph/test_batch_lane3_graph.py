"""Pins lane 3's own graph in batch_graph.py: l3_draft (the agent that writes the plan), l3_repurpose (the segment that
makes the images and fills the queues), l3_visual_qa (the agent that looks at the images), and build_lane3_graph around
them, with the route maker it shares with the batch graph (Mike's order D3-1, roadmap D3): the same before and after
that code is cut into modules.

Each test runs a node, or the graph, on a made-up batch, and compares all it returns and the whole text it prints,
stand-ins included (fake_batch.py): no agent and no segment runs. The prompts are here letter for letter. The plan is
checked by the real queue_writer.validate_lane3_plan on made-up plans, with its queue and image folders in the temp
folder. The times ("at", and the one in a saved report) are the only values not compared.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_batch_lane3_graph.py
"""
from __future__ import annotations

import importlib
import json
import re
import sqlite3
import sys
from collections.abc import Callable, Generator, Mapping
from contextlib import closing
from pathlib import Path
from typing import Any, cast

import pytest
from langgraph.checkpoint.sqlite import SqliteSaver

import batch_graph as bg
from batch_state import BatchState, Lane3State
from fake_batch import NAME, Answer, FakeBatch, fake_batch, failure, one_step, says, untimed

after = getattr(bg, "_after")
PLAN: dict[str, object] = {"batch": NAME, "date": "2026-12-01", "source_transcript": "transcripts/kaspa_plain.txt"}
IMAGE = {"purpose": "yt-posts", "image_id": "0a1b2c3d", "slug": "slide-one", "prompt": "a slide"}
SEGMENT = "<repurpose segment ['repurpose', '--batch', 'kaspa']>"      # never with --resume
DRAFTER = "<draft agent lane3-drafter, log agent-lane3-drafter-kaspa.log, marker None>"
CHECKER = "<visual_qa agent visual-qa, log agent-visual-qa-kaspa.log, marker None>"
NO_ROWS = ('{"x-tweets": 0, "x-threads": 0, "x-polls": 0, "yt-posts": 0, "yt-text-polls": 0, '
           '"ig-single-image": 0}')


@pytest.fixture(name="batch")
def made_up_batch(tmp_path: Path) -> Generator[FakeBatch]:
    with fake_batch(tmp_path) as batch, pytest.MonkeyPatch.context() as patch:
        writer = importlib.import_module("queue_writer")
        patch.setattr(writer, "DATA_DIR_DEFAULT", tmp_path / "schedule-tweets" / "data")
        patch.setattr(writer, "IMAGES_BASE_DEFAULT", tmp_path / "schedule-tweets" / "images")
        yield batch


def run(node: Callable[[Lane3State], Mapping[str, Any]], batch: FakeBatch, *answers: Answer,
        **extras: object) -> dict[str, Any]:
    state = cast(Lane3State, {"batch": NAME, **extras})
    batch.answers = [*answers]
    batch.given.clear()
    out = untimed(node(state))
    assert all(given is state for given in batch.given)
    assert batch.answers == []                      # every agent and segment that was planned did run
    return out


def said(capsys: pytest.CaptureFixture[str]) -> list[str]:
    return capsys.readouterr().out.splitlines()


# ── l3_draft ────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_stub_draft_reads_nothing(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put(batch.registry, {"batches": ["not an entry"]})
    assert run(bg.l3_draft, batch, stub="fail") == one_step("draft", "stub")
    assert said(capsys) == ["[batch] draft: stub"]


@pytest.mark.parametrize(("flag", "plan", "detail"), [
    ("done", {"batch": "nvidia"}, "lane 3 already done"), ("partial", PLAN, "valid plan on disk"),
    ("pending", {**PLAN, "images": [IMAGE]}, "valid plan on disk")])
def test_nothing_to_draft(batch: FakeBatch, capsys: pytest.CaptureFixture[str], flag: str, plan: dict[str, object],
                          detail: str) -> None:
    batch.put_lane3(flag)
    batch.put(batch.lane3_plan, plan)
    assert run(bg.l3_draft, batch) == one_step("draft", "skipped", detail)
    assert said(capsys) == [f"[batch] draft: skipped — {detail}"]


PROBLEMS: list[tuple[object, str]] = [
    (None, "plan file missing"),
    ("{not json", "unreadable: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)"),
    ([PLAN], "unreadable: 'list' object has no attribute 'get'"),
    ({**PLAN, "batch": "nvidia"}, "plan batch 'nvidia' != 'kaspa'"),
    ({"date": "2026-12-01"}, "plan batch None != 'kaspa'"),                         # before the validator's own rules
    ({"batch": NAME}, "INVALID: lane3-plan INVALID: missing 'date'"),
    ({**PLAN, "date": 20261201}, "unreadable: expected string or bytes-like object, got 'int'"),   # the validator broke
    ({**PLAN, "images": [{**IMAGE, "image_id": "ffffffff"}]},
     "INVALID: lane3-plan INVALID: image_id ffffffff is ALREADY USED (queue or images dir) — every image is unique, "
     "mint a fresh id"),
]


@pytest.mark.parametrize(("plan", "problem"), PROBLEMS)
def test_a_plan_that_is_no_good_is_drafted(batch: FakeBatch, capsys: pytest.CaptureFixture[str], plan: object,
                                           problem: str) -> None:
    batch.put(batch.root / "schedule-tweets" / "images" / "yt" / "yt-posts-ffffffff-older.png", "a picture")
    if plan is not None:
        batch.put(batch.lane3_plan, plan)

    def write_plan() -> tuple[int, str]:
        batch.put(batch.lane3_plan, PLAN)
        return 3, "its exit code is not looked at"
    assert run(bg.l3_draft, batch, write_plan) == one_step("draft", "ran", "plan validated")
    assert said(capsys) == [f"[lane3] draft needed ({problem})", DRAFTER, "[batch] draft: ran — plan validated"]
    assert batch.prompts == [
        "Draft Lane 3 for livestream batch `kaspa`. Load its entry in batches.json and honor briefs.lane3 in full if "
        "present. Write and validate `repurpose/output/kaspa-lane3-plan.json` per your instructions, then report."]


@pytest.mark.parametrize(("plan", "problem"), PROBLEMS)
def test_a_plan_that_is_still_no_good_fails_the_step(batch: FakeBatch, capsys: pytest.CaptureFixture[str], plan: object,
                                                     problem: str) -> None:
    batch.put(batch.root / "schedule-tweets" / "images" / "yt" / "yt-posts-ffffffff-older.png", "a picture")

    def write_plan() -> tuple[int, str]:
        if plan is not None:
            batch.put(batch.lane3_plan, plan)
        return 0, "a" + "b" * 999 + "\n"
    error = f"lane3-drafter exit 0; plan {problem}. tail:\n{'b' * 999}\n"
    assert run(bg.l3_draft, batch, write_plan) == failure("draft", error)
    assert capsys.readouterr().out == (
        f"[lane3] draft needed (plan file missing)\n{DRAFTER}\n[batch] draft: failed — {error}\n")


def test_the_plan_is_checked_by_the_repos_own_validator(batch: FakeBatch, monkeypatch: pytest.MonkeyPatch,
                                                        capsys: pytest.CaptureFixture[str]) -> None:
    """The one in <repo root>/repurpose/scripts, whatever other queue_writer the path has, and only when there is a plan
    to check."""
    scripts = batch.root / "repurpose" / "scripts"
    batch.put(scripts / "queue_writer.py",
              "def validate_lane3_plan(plan):\n    raise SystemExit(f'not {sorted(plan)}')\n")
    monkeypatch.delitem(sys.modules, "queue_writer")
    with pytest.raises(AssertionError, match="no answer was planned for lane3-drafter"):
        run(bg.l3_draft, batch)
    assert str(scripts) not in sys.path
    batch.put(batch.lane3_plan, {"batch": NAME})
    with pytest.raises(AssertionError, match="no answer was planned for lane3-drafter"):
        run(bg.l3_draft, batch)
    assert sys.path[0] == str(scripts)
    assert said(capsys) == ["[lane3] draft needed (plan file missing)", DRAFTER,
                            "[lane3] draft needed (INVALID: not ['batch'])", DRAFTER]


# ── l3_repurpose ────────────────────────────────────────────────────────────────────────────────────────────────────
def ends(batch: FakeBatch, rc: int, flag: object, text: str = "") -> Answer:
    """The repurpose segment ends with `rc`, and leaves `flag` in batches.json."""
    def answer() -> tuple[int, str]:
        batch.put_lane3(flag)
        return rc, text
    return answer


def test_a_stub_repurpose_asks_the_segment(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put_lane3("done")                         # not looked at
    assert run(bg.l3_repurpose, batch, says(0, "STUB ok"), stub="ok") == one_step("repurpose", "stub")
    assert run(bg.l3_repurpose, batch, says(1, "STUB fail"), stub="fail") == failure("repurpose", "STUB fail")
    assert said(capsys) == [SEGMENT, "[batch] repurpose: stub", SEGMENT, "[batch] repurpose: failed — STUB fail"]


def test_a_lane_that_is_done_is_not_run_again(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put_lane3("done")
    detail = "pipelines.repurpose already done"
    assert run(bg.l3_repurpose, batch) == one_step("repurpose", "skipped", detail)
    assert said(capsys) == [f"[batch] repurpose: skipped — {detail}"]


@pytest.mark.parametrize("before", ["pending", "partial"])
def test_a_lane_that_ends_done_says_what_is_queued(batch: FakeBatch, capsys: pytest.CaptureFixture[str],
                                                   before: str) -> None:
    batch.put_lane3(before)
    batch.put(batch.root / "schedule-tweets" / "data" / "x-tweets.json",
              {"tweets": [{"batch": NAME}, {"batch": "nvidia"}]})
    detail = NO_ROWS.replace('"x-tweets": 0', '"x-tweets": 1')
    assert run(bg.l3_repurpose, batch, ends(batch, 0, "done")) == one_step("repurpose", "ran", detail)
    assert said(capsys) == [SEGMENT, f"[batch] repurpose: ran — {detail}"]


def test_a_lane_that_held_some_entries_back_is_a_success(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    detail = "PARTIAL: some entries held back (see repurpose/output/<batch>-lane3-held.json)"
    assert run(bg.l3_repurpose, batch, ends(batch, 0, "partial")) == one_step("repurpose", "ran", detail)
    assert said(capsys) == [SEGMENT, f"[batch] repurpose: ran — {detail}"]


@pytest.mark.parametrize(("rc", "flag"), [
    (1, "done"), (1, "partial"), (-9, "done"), (0, "pending"), (0, "failed"), (0, None), (2, None)])
def test_a_lane_fails_by_its_exit_code_or_by_the_registry(batch: FakeBatch, capsys: pytest.CaptureFixture[str], rc: int,
                                                          flag: str | None) -> None:
    error = f"repurpose graph exit {rc}; pipelines.repurpose={flag!r}; tail:\n{'b' * 1499}\n"
    answer = ends(batch, rc, flag, "a" + "b" * 1499 + "\n")
    assert run(bg.l3_repurpose, batch, answer) == failure("repurpose", error)
    assert capsys.readouterr().out == f"{SEGMENT}\n[batch] repurpose: failed — {error}\n"


# ── l3_visual_qa ────────────────────────────────────────────────────────────────────────────────────────────────────
def report_of(batch: FakeBatch) -> Path:
    return batch.root / "lane3" / "kaspa-lane3-visual-qa.md"


def test_a_stub_check_reads_nothing(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put(batch.lane3_plan, ["not a plan"])
    assert run(bg.l3_visual_qa, batch, stub="fail") == one_step("visual_qa", "stub")
    assert said(capsys) == ["[batch] visual_qa: stub"]


def test_a_report_on_disk_is_kept(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put(report_of(batch), "")
    detail = "report exists kaspa-lane3-visual-qa.md"
    assert run(bg.l3_visual_qa, batch) == one_step("visual_qa", "skipped", detail)
    assert said(capsys) == [f"[batch] visual_qa: skipped — {detail}"]


def prompt_for(batch: FakeBatch, *files: str) -> str:
    images = batch.root / "schedule-tweets" / "images"
    return (f"Visual-QA every Lane 3 image of batch `kaspa` against its prompt in `{batch.lane3_plan}` and the house "
            "style (repurpose/SKILL.md image sections; carousel slides must match their version exemplar, no stray "
            "text, no chartreuse drift on V1, counters exactly once). Files:\n"
            + "\n".join(str(images / Path(file)) for file in files)
            + "\n\nWrite the per-asset PASS/FAIL report with specific defects and the fix to "
              f"`{report_of(batch)}`. Report only; change nothing.")


def test_the_checker_is_told_every_image_of_the_plan(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    purposes = ("x-tweets", "yt-posts", "ig-single", "ig-carousel")
    batch.put(batch.lane3_plan, {"images": [{"purpose": purpose, "image_id": f"0000000{i}", "slug": f"slug-{i}"}
                                            for i, purpose in enumerate(purposes)]})

    def write_report() -> tuple[int, str]:
        batch.put(report_of(batch), "3 PASS, 1 FAIL")
        return 0, "I wrote the report."
    assert run(bg.l3_visual_qa, batch, write_report) == one_step("visual_qa", "ran", "report written")
    assert said(capsys) == [CHECKER, "[batch] visual_qa: ran — report written"]
    assert batch.prompts == [prompt_for(
        batch, "x/x-tweets-00000000-slug-0.png", "yt/yt-posts-00000001-slug-1.png", "ig/ig-single-00000002-slug-2.png",
        "x/ig-carousel-00000003-slug-3.png")]       # as it is today; the images of that purpose are made in ig/
    assert report_of(batch).read_text(encoding="utf-8") == "3 PASS, 1 FAIL"


@pytest.mark.parametrize("plan", [None, "{not json", {}, {"images": []}])
def test_without_images_in_the_plan_the_list_is_empty(batch: FakeBatch, plan: object) -> None:
    if plan is not None:
        batch.put(batch.lane3_plan, plan)
    out = run(bg.l3_visual_qa, batch, says(1))
    assert out == one_step("visual_qa", "ran", "agent exit 1, no report (non-fatal)")
    assert batch.prompts == [prompt_for(batch)]


def test_a_report_that_was_only_said_is_saved(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    assert run(bg.l3_visual_qa, batch, says(0, " 17/17 PASS — fine\n")) == one_step("visual_qa", "ran", "report written")
    assert said(capsys) == [CHECKER, "[batch] visual_qa: ran — report written"]
    assert re.fullmatch(r"# kaspa — Lane 3 visual QA \(persisted from agent output \d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\)\n\n"
                        r" 17/17 PASS — fine\n", report_of(batch).read_text(encoding="utf-8"))


@pytest.mark.parametrize(("rc", "text"), [(1, "17/17 PASS"), (1, ""), (0, ""), (0, " \n")])
def test_a_check_without_a_report_never_fails_the_lane(batch: FakeBatch, capsys: pytest.CaptureFixture[str], rc: int,
                                                       text: str) -> None:
    detail = f"agent exit {rc}, no report (non-fatal)"
    assert run(bg.l3_visual_qa, batch, says(rc, text)) == one_step("visual_qa", "ran", detail)
    assert said(capsys) == [CHECKER, f"[batch] visual_qa: ran — {detail}"]
    assert not report_of(batch).exists()


# ── the graph around them ───────────────────────────────────────────────────────────────────────────────────────────
def begins(**extras: object) -> dict[str, object]:
    """What run.py starts the graph with (main_lane3)."""
    return {"batch": NAME, "stub": "", "steps": {}, "status": "running", **extras}


def statuses(final: Mapping[str, Any]) -> dict[str, str]:
    return {node: step["status"] for node, step in final["steps"].items()}


def test_its_nodes_edges_and_state_keys() -> None:
    graph = bg.build_lane3_graph().builder
    assert list(graph.nodes) == ["draft", "repurpose", "visual_qa"]
    assert {node.input_schema for node in graph.nodes.values()} == {Lane3State}
    assert graph.edges == {("__start__", "draft"), ("visual_qa", "__end__")}
    assert {node: list(branches) for node, branches in graph.branches.items()} == {
        "draft": ["route"], "repurpose": ["route"]}
    # Its routes are typed with the batch graph's state, so its checkpoints hold the batch graph's keys as well.
    assert set(graph.channels) == set(BatchState.__annotations__) | set(Lane3State.__annotations__)


@pytest.mark.parametrize(("until_key", "state", "goes_to"), [
    (None, {}, "next"), (None, {"status": "running", "until": "4b"}, "next"), (None, {"status": "failed"}, "__end__"),
    ("4b", {}, "next"), ("4b", {"until": ""}, "next"), ("4b", {"until": "2nd"}, "next"),
    ("4b", {"until": "4b"}, "join_lane3"), ("4b", {"until": "4b", "status": "failed"}, "__end__")])
def test_where_both_graphs_go_after_a_node(until_key: str | None, state: dict[str, str], goes_to: str) -> None:
    assert after("a_node", "next", until_key=until_key)({"batch": NAME, **state}) == goes_to


def test_a_stub_run_goes_through_all_three(batch: FakeBatch) -> None:
    batch.answers = [says(0)]
    final = bg.build_lane3_graph().invoke(begins(stub="ok"))
    assert statuses(final) == {"draft": "stub", "repurpose": "stub", "visual_qa": "stub"}
    assert {key: value for key, value in final.items() if key != "steps"} == {
        "batch": NAME, "stub": "ok", "status": "running"}


def test_a_failed_draft_ends_the_run(batch: FakeBatch) -> None:
    batch.answers = [says(1, "no plan today")]
    final = bg.build_lane3_graph().invoke(begins())
    assert statuses(final) == {"draft": "failed"}
    assert (final["status"], final["error"]) == (
        "failed", "lane3-drafter exit 1; plan plan file missing. tail:\nno plan today")


def test_a_failed_repurpose_ends_the_run(batch: FakeBatch) -> None:
    batch.answers = [says(1, "STUB fail")]
    final = bg.build_lane3_graph().invoke(begins(stub="fail"))
    assert statuses(final) == {"draft": "stub", "repurpose": "failed"}
    assert (final["status"], final["error"]) == ("failed", "STUB fail")


def test_a_run_that_was_lost_goes_on_from_its_checkpoint(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    config = {"configurable": {"thread_id": "lane3-kaspa"}, "recursion_limit": 50}
    batch.put(batch.lane3_plan, PLAN)

    def lost() -> tuple[int, str]:
        raise OSError("the PC went to sleep")

    def invoke(given: dict[str, object] | None, *answers: Answer) -> dict[str, Any]:
        """One process: a graph of its own on the checkpoints in the file."""
        batch.answers = [*answers]
        with closing(sqlite3.connect(str(batch.root / "checkpoints.sqlite"), check_same_thread=False)) as db:
            return bg.build_lane3_graph(checkpointer=SqliteSaver(db)).invoke(given, config)
    with pytest.raises(OSError, match="went to sleep"):
        invoke(begins(), lost)
    batch.put(batch.lane3_plan, "gone bad since")           # the draft is behind it: not looked at again
    final = invoke(None, ends(batch, 0, "done"), says(1))
    assert statuses(final) == {"draft": "skipped", "repurpose": "ran", "visual_qa": "ran"}
    assert final["status"] == "running"                     # run.py makes "done" of it
    assert said(capsys) == [
        "[batch] draft: skipped — valid plan on disk", SEGMENT, SEGMENT, f"[batch] repurpose: ran — {NO_ROWS}",
        CHECKER, "[batch] visual_qa: ran — agent exit 1, no report (non-fatal)"]
    assert json.loads(final["steps"]["repurpose"]["detail"])["x-tweets"] == 0
