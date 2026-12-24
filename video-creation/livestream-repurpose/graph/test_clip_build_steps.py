"""Pins the `plan`, `image_check` and `build` nodes of batch_graph.py's per-short build subgraph (clip_plan,
clip_image_check, clip_build_short) and what counts as a valid image worklist (Mike's order D3-1, roadmap D3): the same
before and after that code is cut into modules.

Each test runs a node on a made-up short, and compares what it returns and the whole text it prints, stand-ins included
(fake_clip_build.py). The prompts are in test_clip_build_prompts.py. The report's time is the one value not compared.
Nothing live runs.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_clip_build_steps.py
"""
from __future__ import annotations

import json
import re
from collections.abc import Callable, Generator
from pathlib import Path

import pytest

import batch_graph as bg
from fake_clip_build import NOTE, FakeShort, fake_short, report_text

BUILDER = "<lane2_build agent remotion-builder, log agent-remotion-builder-B-1.log, marker .building.pid: "
CHECKER = "<lane2_build agent visual-qa, log agent-visual-qa-B-clip1.log, marker .building.pid: "


@pytest.fixture(name="short")
def made_up_short(tmp_path: Path) -> Generator[FakeShort]:
    with fake_short(tmp_path) as short:
        yield short


def answers(rc: int, text: str) -> Callable[[], tuple[int, str]]:
    return lambda: (rc, text)


def breaks() -> tuple[int, str]:
    raise OSError("claude is not installed")


# ── plan ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_plan_on_disk_is_kept(short: FakeShort, capsys: pytest.CaptureFixture[str]) -> None:
    short.plan.write_text("", encoding="utf-8")
    short.put("[]")
    assert bg.clip_plan(short.state()) == {}
    assert short.said(capsys) == ["[batch] lane2_build: clip 1 -> plan (on disk, skipped)"]


def test_the_builder_plans_when_only_one_of_the_two_files_is_there(short: FakeShort,
                                                                   capsys: pytest.CaptureFixture[str]) -> None:
    def write_plan() -> tuple[int, str]:
        short.plan.write_text("| beat | image |", encoding="utf-8")
        short.put(short.items())
        return 1, "its exit code is not looked at"
    short.agent = write_plan
    short.put(short.items("a"))                         # a worklist, no plan
    assert bg.clip_plan(short.state()) == {}
    assert short.said(capsys) == ["[batch] lane2_build: clip 1 -> plan", f"{BUILDER}images [] worklist [a]>"]
    short.worklist.unlink()                             # a plan, no worklist
    assert bg.clip_plan(short.state()) == {}
    assert short.said(capsys) == ["[batch] lane2_build: clip 1 -> plan", f"{BUILDER}images [] worklist [broken]>"]


@pytest.mark.parametrize(("plan", "worklist"), [(True, None), (True, "{cut off"), (False, "[]")])
def test_a_builder_that_leaves_no_valid_plan_fails_the_short(short: FakeShort, plan: bool,
                                                             worklist: str | None) -> None:
    if plan:
        short.plan.write_text("| beat | image |", encoding="utf-8")
    short.put(worklist)
    assert bg.clip_plan(short.state()) == short.failed(
        f"clip 1: the builder's plan stage left no valid BROLL-PLAN.md + broll-images.json in {short.folder} "
        f"(log agent-remotion-builder-{short.batch}-1.log)")


def test_an_agent_that_breaks_fails_the_short_in_every_step(short: FakeShort) -> None:
    short.agent = breaks
    failed = short.failed("clip 1: OSError: claude is not installed")
    assert bg.clip_plan(short.state()) == failed
    short.put(short.items(), "ab")
    assert bg.clip_image_check(short.state(round=1)) == failed
    assert bg.clip_build_short(short.state()) == failed


def test_no_step_catches_a_process_being_stopped(short: FakeShort) -> None:
    def stopped() -> tuple[int, str]:
        raise KeyboardInterrupt
    short.agent = stopped
    short.put(short.items(), "ab")
    for step in (bg.clip_plan, bg.clip_image_check, bg.clip_build_short):
        with pytest.raises(KeyboardInterrupt):
            step(short.state())


# ── a valid worklist ────────────────────────────────────────────────────────────────────────────────────────────────
ROW = {"file": "C:/shorts/broll-a.png", "prompt": "a white cat"}


@pytest.mark.parametrize(("worklist", "valid"), [
    ([], True),
    ([ROW], True),
    ([{**ROW, "file": "C:\\shorts\\BROLL-A.PNG", "ref": "C:/coin.webp"}], True),
    ([{**ROW, "prompt": 7}], True),
    ({"images": [ROW]}, False),
    ("null", False),
    ("not json", False),
    ([ROW, "a row that is no object"], False),
    ([ROW, {"file": ROW["file"]}], False),
    ([{**ROW, "prompt": None}], False),
    ([{**ROW, "prompt": " \n"}], False),
    ([{"prompt": "a white cat"}], False),
    ([{**ROW, "file": None}], False),
    ([{**ROW, "file": "shorts/broll-a.png"}], False),
    ([{**ROW, "file": "C:/shorts/broll-a.jpg"}], False),
    ([{**ROW, "file": "C:/shorts/broll-a.png.webp"}], False),
])
def test_what_counts_as_a_valid_worklist(short: FakeShort, worklist: object, valid: bool) -> None:
    short.plan.write_text("| beat | image |", encoding="utf-8")
    short.put(worklist)
    assert (bg.clip_plan(short.state()) == {}) is valid


# ── image_check ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_check_that_passes_every_image_sends_the_short_to_its_build(short: FakeShort,
                                                                      capsys: pytest.CaptureFixture[str]) -> None:
    short.put(short.items(), "ab")
    short.agent = answers(0, "PASS: broll-a.png\nmás 🚀\nVERDICT: PASS\n")
    assert bg.clip_image_check(short.state(round=1)) == {"verdict": "PASS", "images_done": True, "notes": ""}
    assert short.said(capsys) == [
        "[batch] lane2_build: clip 1 -> image_check (round 1)", f"{CHECKER}images [ab] worklist [ab]>",
        "[batch] lane2_build: clip 1 image check round 1: PASS"]
    heading, blank, *body = short.report.read_text(encoding="utf-8").split("\n")
    assert re.fullmatch(rf"# {short.batch} clip 1 `clip-1`: b-roll visual QA, round 1 "
                        r"\(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\)", heading)
    assert (blank, body) == ("", ["PASS: broll-a.png", "más 🚀", "VERDICT: PASS", ""])


@pytest.mark.parametrize(("rnd", "images", "answer", "remake"), [
    (1, "ab", (0, "VERDICT: FAIL"), True),
    (1, "a", (0, "VERDICT: FAIL"), True),
    (1, "a", (0, "VERDICT: PASS"), False),
    (1, "a", (0, "no verdict in here"), False),
    (1, "a", (0, ""), False),
    (1, "a", (1, "VERDICT: FAIL"), False),              # the agent failed and left no report to act on
    (None, "ab", (0, "VERDICT: FAIL"), True),
])
def test_a_check_with_something_to_do_again_goes_back_to_the_images(
        short: FakeShort, capsys: pytest.CaptureFixture[str], rnd: int | None, images: str, answer: tuple[int, str],
        remake: bool) -> None:
    short.put(short.items(), images)
    short.agent = answers(*answer)
    verdict = answer[1][-4:] if answer[1].startswith("VERDICT") else None
    assert bg.clip_image_check(short.state(**{} if rnd is None else {"round": rnd})) == {
        "verdict": verdict, "remake": remake, "items": short.items(), "images_done": False}
    assert short.said(capsys)[-1] == f"[batch] lane2_build: clip 1 image check round 1: {verdict or 'no verdict'}"


@pytest.mark.parametrize(("rnd", "images", "answer", "ending"), [
    (2, "ab", (0, "VERDICT: FAIL"), "FAIL"),
    (3, "ab", (0, "VERDICT: FAIL"), "FAIL"),
    (2, "a", (0, "VERDICT: FAIL"), "FAIL and these images are missing: ['broll-b.png']"),
    (2, "a", (0, "VERDICT: PASS"), "PASS and these images are missing: ['broll-b.png']"),
    (2, "b", (0, "no verdict in here"), "with no verdict and these images are missing: ['broll-a.png']"),
    (1, "ab", (0, "no verdict in here"), "with no verdict"),
    (1, "ab", (1, ""), "with no verdict"),
    (1, "ab", (1, "VERDICT: FAIL"), "FAIL"),            # the agent failed and left no report to act on
])
def test_a_check_with_nothing_left_to_do_sends_the_short_to_its_build_with_a_note(
        short: FakeShort, rnd: int, images: str, answer: tuple[int, str], ending: str) -> None:
    short.put(short.items(), images)
    short.agent = answers(*answer)
    verdict = answer[1][-4:] if answer[1].startswith("VERDICT") else None
    assert bg.clip_image_check(short.state(round=rnd)) == {
        "verdict": verdict, "images_done": True, "notes": NOTE.format(rounds=2, verdict=ending)}


@pytest.mark.parametrize("answer", [(1, "VERDICT: FAIL"), (0, ""), (0, " \n")])
def test_only_an_agent_that_ended_well_and_said_something_writes_a_report(short: FakeShort,
                                                                          answer: tuple[int, str]) -> None:
    short.put(short.items(), "ab")
    short.agent = answers(*answer)
    bg.clip_image_check(short.state(round=1))
    assert not short.report.exists()
    short.put(report="an older report")
    out = bg.clip_image_check(short.state(round=1))
    assert short.report.read_text(encoding="utf-8") == "an older report"
    assert out.get("remake") is (True if answer[0] else None)       # a FAIL acts on the older report, as it is


@pytest.mark.parametrize(("answer", "verdict"), [
    ("VERDICT: PASS", "PASS"),
    ("**VERDICT:  fail**", "FAIL"),
    ("verdict: pass", "PASS"),
    ("VERDICT: FAIL\nOn a second look:\n> VERDICT: PASS\nThat is all.", "PASS"),
    ("My VERDICT: PASS", None),
    ("VERDICT: PASSED", None),
    ("VERDICT PASS", None),
])
def test_the_last_verdict_line_counts(short: FakeShort, answer: str, verdict: str | None) -> None:
    short.put(short.items(), "ab")
    short.agent = answers(0, answer)
    assert bg.clip_image_check(short.state(round=1)).get("verdict") == verdict


def test_a_check_with_no_image_at_all_fails_the_short_without_an_agent(short: FakeShort,
                                                                       capsys: pytest.CaptureFixture[str]) -> None:
    log = f"(log gen-{short.batch}-1.log)"
    for worklist, items, count in ((short.items(), None, 2), ("{cut off", short.items("abc"), 3), ("[]", None, 0)):
        short.put(worklist)
        assert bg.clip_image_check(short.state(round=2, items=items)) == short.failed(
            f"clip 1: RuntimeError: the generator produced none of the {count} images {log}")
    assert short.said(capsys) == ["[batch] lane2_build: clip 1 -> image_check (round 2)"] * 3


def test_the_check_goes_on_with_the_last_good_worklist(short: FakeShort) -> None:
    short.agent = answers(0, report_text("FAIL"))
    for worklist, items in ((None, short.items()), ("[]", short.items()), (short.items("ab", "newer"), None)):
        short.put(worklist, "ab")
        assert bg.clip_image_check(short.state(round=1, items=short.items())).get("items") == (
            items or short.items("ab", "newer"))


# ── build ───────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("rc", [0, 1])
def test_a_build_hands_back_the_shorts_row(short: FakeShort, capsys: pytest.CaptureFixture[str], rc: int) -> None:
    """The builder's exit code is not looked at: lane2_build_join reads progress.json."""
    short.agent = answers(rc, "built")
    assert bg.clip_build_short(short.state()) == {"clip_results": [{"n": 1, "slug": "clip-1", "error": None}]}
    assert short.said(capsys) == [
        "[batch] lane2_build: clip 1 images done; queued for build", "[batch] lane2_build: clip 1 -> build",
        f"{BUILDER}images [] worklist [broken]>"]


def test_the_worklist_of_another_short_is_not_touched(short: FakeShort) -> None:
    other = FakeShort(short.root, batch=short.batch, n=2, slug="clip-2")
    other.put(other.items())
    short.put("[]", "b", report_text("FAIL", bad="a"))
    bg.clip_images(short.state(round=1, remake=True, verdict="FAIL", items=short.items()))
    assert json.loads(other.worklist.read_text(encoding="utf-8")) == other.items()
    assert [p.name for p in other.folder.iterdir()] == ["broll-images.json"]


def test_a_slug_no_path_can_be_made_of_fails_the_short_in_every_step(
        short: FakeShort, capsys: pytest.CaptureFixture[str]) -> None:
    state = short.state(clip={"n": 1, "slug": None})
    error = "clip 1: TypeError: unsupported operand type(s) for /: 'WindowsPath' and 'NoneType'"
    for step in (bg.clip_plan, bg.clip_images, bg.clip_image_check, bg.clip_build_short):
        assert step(state) == {"error": error, "clip_results": [{"n": 1, "slug": None, "error": error}]}
    assert short.said(capsys) == [
        "[batch] lane2_build: clip 1 -> image_check (round 1)",
        "[batch] lane2_build: clip 1 images done; queued for build", "[batch] lane2_build: clip 1 -> build"]
