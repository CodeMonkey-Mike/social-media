"""Pins the `images` node of batch_graph.py's per-short build subgraph (clip_images: one round of making a short's
images) and what it does with the image worklist, broll-images.json (Mike's order D3-1, roadmap D3): the same before and
after that code is cut into modules.

Most tests compare the whole text a visit prints, stand-ins included (fake_clip_build.py), so the order of everything it
does is pinned: the failed images moved aside, the agent, the worklist put back, the heartbeat, the ChatGPT turn, the
stage lock, the generator. test_clip_images.py covers a fix round whose worklist is missing, broken or emptied, and
scripts/check-lane2-build.py the whole build step. Nothing live runs.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_clip_build_images.py
"""
from __future__ import annotations

import json
from collections.abc import Generator
from pathlib import Path

import pytest

import batch_graph as bg
from fake_clip_build import NOTE, FakeShort, fake_short, report_text

HEAD = "x clip 1 `clip-1`: b-roll visual QA"
AGENT = "<lane2_build agent image-gen, log agent-image-gen-B-1.log, marker .building.pid: "
GENERATOR = "<lane2_build generator, clip 1, "


@pytest.fixture(name="short")
def made_up_short(tmp_path: Path) -> Generator[FakeShort]:
    with fake_short(tmp_path) as short:
        yield short


def enters(detail: str) -> str:
    return f"[batch] lane2_build: clip 1 -> images ({detail})"


def browser(missing: int, seen: str, remake: bool) -> list[str]:
    """The ChatGPT browser's part of a round: in the short's turn, under the lock, both given back."""
    return ["<beat lane2_build: clip 1: waiting for the ChatGPT browser" + (" (remake, goes first)" if remake else "")
            + ">", f"<turn, remake {remake}>", "<lock acquire chatgpt B-clip-1-images>",
            f"{GENERATOR}{missing} missing, marker .building.pid: {seen}>",
            "<lock release chatgpt B-clip-1-images>", "<turn over>"]


def fix_round(short: FakeShort) -> bg.ClipBuildState:
    """What the image check hands back after round 1 failed image b."""
    return short.state(round=1, remake=True, verdict="FAIL", items=short.items())


# ── the first visit of a run: what the files on disk say ────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("worklist", "images", "report", "detail", "notes"), [
    (None, "", None, "no images to make", ""),
    ("", "", report_text("FAIL"), "no images to make", ""),
    ("ab", "ab", report_text("PASS"), "passed on disk, skipped", ""),
    ("ab", "ab", report_text("PASS", f"{HEAD}, round 2"), "passed on disk, skipped", ""),
    ("ab", "ab", report_text("PASS", "no round in this heading"), "passed on disk, skipped", ""),
    ("ab", "ab", report_text("FAIL", f"{HEAD}, round 2"), "2 rounds on disk, none left",
     NOTE.format(rounds=2, verdict="FAIL")),
    ("ab", "ab", report_text("FAIL", f"{HEAD}, round 13"), "13 rounds on disk, none left",
     NOTE.format(rounds=13, verdict="FAIL")),
    ("ab", "ab", report_text(None, f"{HEAD}, round 2"), "2 rounds on disk, none left",
     NOTE.format(rounds=2, verdict="with no verdict")),
])
def test_a_first_visit_with_the_images_settled_goes_on_to_the_build(
        short: FakeShort, capsys: pytest.CaptureFixture[str], worklist: str | None, images: str, report: str | None,
        detail: str, notes: str) -> None:
    short.put(None if worklist is None else short.items(worklist), images, report)
    out = bg.clip_images(short.state(remake=True, verdict="FAIL"))
    assert out == {"images_done": True, "notes": notes}
    assert short.said(capsys) == [enters(detail)]


@pytest.mark.parametrize(("images", "report"), [
    ("ab", None),
    ("", None),
    ("a", report_text("PASS")),                                   # passed, and an image is gone since
    ("a", report_text("FAIL")),
    ("a", report_text("FAIL", f"{HEAD}, round 2")),               # out of rounds, and an image is gone since
    ("ab", report_text(None)),                                    # no verdict: look again
    ("ab", report_text("FAIL", "no round in this heading")),
    ("ab", report_text("FAIL", f"no round here\n{HEAD}, round 1")),   # only the first line counts
    ("ab", report_text("FAIL", f"{HEAD}, round 0")),
    ("ab", ""),
])
def test_a_first_visit_starts_round_one_and_makes_what_is_missing(
        short: FakeShort, capsys: pytest.CaptureFixture[str], images: str, report: str | None) -> None:
    short.put(short.items(), images, report)
    out = bg.clip_images(short.state(remake=True, verdict="FAIL"))
    assert out == {"round": 1, "remake": False, "verdict": None, "items": short.items(), "images_done": False}
    missing = 2 - len(images)
    made = browser(missing, f"images [{images}] worklist [ab]", remake=False) if missing else []
    assert short.said(capsys) == [enters("round 1"), *made]


def test_a_failed_round_on_disk_goes_straight_to_the_fix_round(short: FakeShort,
                                                               capsys: pytest.CaptureFixture[str]) -> None:
    short.put(short.items(), "ab", report_text("FAIL"))
    out = bg.clip_images(short.state())
    assert out == {"round": 2, "remake": True, "verdict": None, "items": short.items(), "images_done": False}
    assert short.said(capsys) == [
        enters("round 2, remake"), f"{AGENT}images [a] worklist [ab]>",
        *browser(1, "images [a] worklist [ab]", remake=True)]


def test_a_broken_worklist_on_a_first_visit_goes_on_with_the_last_good_one(short: FakeShort,
                                                                           capsys: pytest.CaptureFixture[str]) -> None:
    short.put("[]")
    assert bg.clip_images(short.state(items=short.items("a"))).get("round") == 1
    assert short.said(capsys)[:2] == [enters("round 1"), "[batch] lane2_build: clip-1: worklist missing, malformed or "
                                                         "emptied, last good list back"]
    assert (short.rejected / "broll-images.rejected-1.json").read_text(encoding="utf-8") == "[]"


# ── a later round ───────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("started", "verdict"), [(1, "PASS"), (1, None), (4, "FAIL")])
def test_a_round_that_is_no_remake_only_makes_the_missing_images(
        short: FakeShort, capsys: pytest.CaptureFixture[str], started: int, verdict: str | None) -> None:
    short.put(short.items(), "b", report_text("FAIL"))
    out = bg.clip_images(short.state(round=started, remake=False, verdict=verdict))
    assert out == {"round": started + 1, "remake": False, "verdict": verdict, "items": short.items(),
                   "images_done": False}
    assert short.said(capsys) == [enters(f"round {started + 1}"),
                                  *browser(1, "images [b] worklist [ab]", remake=False)]
    assert not short.rejected.exists()


def test_a_fix_round_moves_the_failed_image_aside_then_asks_then_makes_it_again(
        short: FakeShort, capsys: pytest.CaptureFixture[str]) -> None:
    short.put("[]", "ab", report_text("FAIL"))
    out = bg.clip_images(fix_round(short))
    assert out == {"round": 2, "remake": True, "verdict": "FAIL", "items": short.items(), "images_done": False}
    assert short.said(capsys) == [
        enters("round 2, remake"), f"{AGENT}images [a] worklist []>",
        "[batch] lane2_build: clip-1: worklist missing, malformed or emptied, last good list back",
        *browser(1, "images [a] worklist [ab]", remake=True)]
    assert (short.rejected / "broll-b.rejected-2.png").read_bytes() == b"png b"
    assert (short.rejected / "broll-images.rejected-2.json").read_text(encoding="utf-8") == "[]"
    assert short.image("b").read_bytes() == b"png, made again"


def test_the_agents_rewritten_prompts_are_the_ones_the_round_goes_on_with(short: FakeShort) -> None:
    short.put(short.items(), "ab", report_text("FAIL"))
    fixed = short.items(prompt="white ears, image")

    def rewrite() -> tuple[int, str]:
        short.put(fixed)
        return 1, "its exit code is not looked at"
    short.agent = rewrite
    assert bg.clip_images(fix_round(short)).get("items") == fixed
    assert json.loads(short.worklist.read_text(encoding="utf-8")) == fixed
    assert [p.name for p in short.rejected.iterdir()] == ["broll-b.rejected-2.png"]


def test_the_worklist_is_read_again_after_the_generator(short: FakeShort) -> None:
    changed = short.items("abc")
    for left, items in ((json.dumps(changed), changed), ("[]", short.items()), ("{cut off", short.items())):
        short.put(short.items())

        def generate(left: str = left) -> int:
            short.put(left)
            return 7        # its exit code is not looked at: the image check sees what is missing
        short.generator = generate
        assert bg.clip_images(short.state(round=1)) == {
            "round": 2, "remake": False, "verdict": None, "items": items, "images_done": False}


def test_a_broken_worklist_stays_as_it_is_while_no_image_is_missing(short: FakeShort) -> None:
    short.put("{cut off", "ab")
    assert bg.clip_images(short.state(round=1, items=short.items())).get("items") == short.items()
    assert short.worklist.read_text(encoding="utf-8") == "{cut off"
    assert not short.rejected.exists()


def test_a_missing_worklist_is_written_back_with_nothing_to_put_aside(short: FakeShort) -> None:
    short.put(images="a")
    bg.clip_images(short.state(round=1, items=short.items()))
    assert short.worklist.read_text(encoding="utf-8") == json.dumps(short.items(), indent=2, ensure_ascii=False)
    assert list(short.rejected.iterdir()) == []


def test_what_is_put_aside_twice_gets_the_next_free_number(short: FakeShort) -> None:
    short.rejected.mkdir(parents=True)
    for name in ("broll-b.rejected-2.png", "broll-b.rejected-3.png", "broll-images.rejected-2.json"):
        (short.rejected / name).write_text("older", encoding="utf-8")
    short.put("{cut off", "ab", report_text("FAIL"))
    bg.clip_images(fix_round(short))
    assert (short.rejected / "broll-b.rejected-4.png").read_bytes() == b"png b"
    assert (short.rejected / "broll-images.rejected-3.json").read_text(encoding="utf-8") == "{cut off"
    assert len(list(short.rejected.iterdir())) == 5
    assert (short.rejected / "broll-b.rejected-2.png").read_text(encoding="utf-8") == "older"


def test_a_failed_image_already_put_aside_is_left_out_of_the_move(short: FakeShort,
                                                                  capsys: pytest.CaptureFixture[str]) -> None:
    short.put(short.items(), "b", report_text("FAIL", bad="ab"))
    bg.clip_images(fix_round(short))
    assert [p.name for p in short.rejected.iterdir()] == ["broll-b.rejected-2.png"]
    assert "broll-a.png, broll-b.png" in short.asked[0].prompt      # both are named to the agent all the same
    assert f"{GENERATOR}2 missing, marker .building.pid: images [] worklist [ab]>" in short.said(capsys)


@pytest.mark.parametrize(("line", "named"), [
    ("FAIL: broll-b.png | pink ears | say white ears", True),
    ("- **FAIL:   broll-b.png   | pink ears", True),
    ("FAIL:broll-b.png|pink ears", True),
    ("FAIL: broll-b.png", False),                 # no defect named
    ("fail: broll-b.png | pink ears", False),
    ("I FAIL: broll-b.png | pink ears", False),
    ("FAIL: some-other-file.png | wrong subject", False),
    ("FAIL: assets/broll-b.png | pink ears", False),
])
def test_only_a_fail_line_naming_a_worklist_file_is_remade(
        short: FakeShort, capsys: pytest.CaptureFixture[str], line: str, named: bool) -> None:
    short.put(short.items(), "ab", f"PASS: broll-a.png\n{line}\nVERDICT: FAIL\n")
    out = bg.clip_images(fix_round(short))
    assert short.image("a").read_bytes() == b"png a"
    if named:
        assert (out.get("round"), out.get("images_done"), len(short.asked)) == (2, False, 1)
        return
    assert out == {"round": 2, "images_done": True, "notes": NOTE.format(rounds=2, verdict="FAIL")}
    assert short.said(capsys) == [
        enters("round 2, remake"), "[batch] lane2_build: clip 1 image check FAILED but names no worklist file; "
                                   "not regenerating blind"]


def test_the_note_after_a_fail_that_names_no_file_lists_what_is_missing(short: FakeShort) -> None:
    short.put(short.items(), "a", "VERDICT: FAIL")
    assert bg.clip_images(fix_round(short)).get("notes") == NOTE.format(
        rounds=2, verdict="FAIL and these images are missing: ['broll-b.png']")


def test_a_fail_on_disk_that_names_no_file_is_told_as_no_verdict(short: FakeShort) -> None:
    """A quirk, pinned as it is: the check on disk did end FAIL."""
    short.put(short.items(), "ab", f"# {HEAD}, round 1\n\nVERDICT: FAIL\n")
    assert bg.clip_images(short.state()) == {
        "round": 2, "images_done": True, "notes": NOTE.format(rounds=2, verdict="with no verdict")}


# ── when something breaks ───────────────────────────────────────────────────────────────────────────────────────────
class Killed(BaseException):
    """The process is stopped: not an Exception, so no node may catch it."""


def test_a_refused_stage_lock_fails_the_short_without_the_generator(short: FakeShort,
                                                                    capsys: pytest.CaptureFixture[str]) -> None:
    short.put(short.items())
    short.lock_answer = 3
    assert bg.clip_images(short.state()) == short.failed("clip 1: RuntimeError: could not take the chatgpt stage lock")
    assert short.said(capsys) == [
        enters("round 1"), "<beat lane2_build: clip 1: waiting for the ChatGPT browser>", "<turn, remake False>",
        "<lock acquire chatgpt B-clip-1-images>", "<turn over>"]


def test_a_generator_that_breaks_gives_the_lock_and_the_turn_back(short: FakeShort,
                                                                  capsys: pytest.CaptureFixture[str]) -> None:
    def breaks() -> int:
        raise ValueError("no python")
    short.put(short.items())
    short.generator = breaks
    assert bg.clip_images(short.state()) == short.failed("clip 1: ValueError: no python")
    assert short.said(capsys) == [enters("round 1"), *browser(2, "images [] worklist [ab]", remake=False)]

    def killed() -> int:
        raise Killed
    short.generator = killed
    with pytest.raises(Killed):
        bg.clip_images(short.state())
    assert short.said(capsys)[-2:] == ["<lock release chatgpt B-clip-1-images>", "<turn over>"]


def test_a_fix_agent_that_breaks_fails_the_short(short: FakeShort) -> None:
    def breaks() -> tuple[int, str]:
        raise OSError("claude is not installed")
    short.put(short.items(), "ab", report_text("FAIL"))
    short.agent = breaks
    assert bg.clip_images(fix_round(short)) == short.failed("clip 1: OSError: claude is not installed")


def test_a_fix_round_whose_report_is_gone_fails_the_short(short: FakeShort) -> None:
    short.put(short.items(), "ab")
    error = f"clip 1: FileNotFoundError: [Errno 2] No such file or directory: {str(short.report)!r}"
    assert bg.clip_images(fix_round(short)) == short.failed(error)
