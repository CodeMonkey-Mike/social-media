"""Pins what the nodes of the publish graph find wrong, letter for letter, and what they look at before they say so (Mike's
order D3-1, roadmap D3), the same before and after that graph has modules of its own. What the graph starts and how a run
goes: test_publish_graph.py.

Each node is taken out of the graph of shorts_graph.py's builder. ffprobe is a stand-in (fake_shorts.py), and the batch,
its renders and its queue are made-up ones (fake_publish.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_publish_checks.py
"""
from __future__ import annotations

import builtins
import hashlib
import sys
from collections.abc import Generator
from io import StringIO
from pathlib import Path
from typing import Any

import pytest

from fake_publish import (ENTRIES, ETF_CLIP, ETF_ENTRY, ETF_ID, ETF_RENDER, ETF_STAGED, FRONTIER, FRONTIER_LINES, HALVING_CLIP,
                          HALVING_ENTRY, HALVING_ID, META, PENDING, PROGRESS, QUEUE, RENDER, STAGED, STAGED_FILES,
                          after_the_scripts, batch_that_is_built, call, publish_state, queue)
from fake_shorts import GONE, Broken, FakeShorts, as_text, by_error, without

RENDER_MD5, OLDER_MD5 = "af1d46f8fb23535d1d2e5bd847b20dfe", "b68a6d9a4d0f32c857321b86654a1c8d"


@pytest.fixture(name="world")
def made_up_batch(tmp_path: Path) -> Generator[FakeShorts]:
    """The files of a run that went well: both shorts are staged, and both entries stand in the queue."""
    with batch_that_is_built(tmp_path) as world:
        world.put(STAGED_FILES)
        yield world


def is_wrong(world: FakeShorts, name: str, broken: Broken) -> None:
    """The node ends with nothing but this error, and has asked ffprobe no more than `broken` says."""
    world.break_it(broken)
    said = {key: world.tidied(holds) for key, holds in call(name, after_the_scripts(world, **broken.state)).items()}
    assert as_text(said) == as_text({"status": "failed", "error": broken.error})
    assert broken.asked in (None, world.asked)


def clips(*rows: object) -> dict[str, object]:
    return {PROGRESS: {"clips": [*rows]}}


# ── frontier ────────────────────────────────────────────────────────────────────────────────────────────────────────
class Screen(StringIO):
    """Keeps what stood on it each time it was flushed."""
    def __init__(self) -> None:
        super().__init__()
        self.flushed: list[str] = []

    def flush(self) -> None:
        self.flushed.append(self.getvalue())


def test_a_good_frontier(world: FakeShorts, monkeypatch: pytest.MonkeyPatch) -> None:
    """The clip that is held back is passed over: this run doesn't stage it. Each good one's line is out at once."""
    screen = Screen()
    monkeypatch.setattr(sys, "stdout", screen)
    assert as_text(call("frontier", publish_state(world))) == as_text({"frontier_out": FRONTIER, "status": "running"})
    assert screen.flushed == [FRONTIER_LINES.splitlines(keepends=True)[0], FRONTIER_LINES]


def test_a_frontier_with_nothing_expected(world: FakeShorts, capsys: pytest.CaptureFixture[str]) -> None:
    assert as_text(call("frontier", without(publish_state(world), "expected"))) == as_text(
        {"frontier_out": {"clips": [], "frontier": True}, "status": "running"})
    assert capsys.readouterr().out == ""


def test_a_clip_without_a_number_is_found_by_none(world: FakeShorts, capsys: pytest.CaptureFixture[str]) -> None:
    world.put(clips(without(ETF_CLIP, "n")))
    expected = [{**publish_state(world)["expected"][1], "n": None}]
    assert call("frontier", publish_state(world, expected=expected))["frontier_out"]["clips"] == [
        {"n": None, "slug": "etf", "phase": "7-built"}]
    assert capsys.readouterr().out == "FRONTIER n=None slug=etf phase=7-built gate=PASS render=ok\n"


NO_PROGRESS = f"progress.json missing/empty: <folder>/{PROGRESS}"
NEAR_MISS = "(a builder wrote a near-miss label? normalize it — the publish front door requires the exact string)"
HALF_BUILT = {**HALVING_CLIP, "phase": "6-transcribed"}
NOT_BUILT = [
    Broken(NO_PROGRESS, {PROGRESS: GONE}),
    Broken(NO_PROGRESS, {PROGRESS: "not JSON"}),
    Broken(NO_PROGRESS, {PROGRESS: "null"}),
    Broken(NO_PROGRESS, {PROGRESS: [HALVING_CLIP]}),
    Broken(NO_PROGRESS, {PROGRESS: {}}),
    Broken(NO_PROGRESS, {PROGRESS: {"clips": []}}),
    Broken(NO_PROGRESS, {PROGRESS: {"clips": None}}),
    Broken("clip 1 (halving-2028): no progress.json entry", clips(ETF_CLIP)),
    Broken("clip 1 (halving-2028): no progress.json entry", clips(without(HALVING_CLIP, "slug"), ETF_CLIP)),
    Broken("clip 1 (halving-2028): no progress.json entry", clips({**HALVING_CLIP, "slug": ""}, ETF_CLIP)),
    Broken("clip 1 (halving-2028): no progress.json entry", clips({**HALVING_CLIP, "n": "1"}, ETF_CLIP)),
    Broken(f"clip 1 (halving-2028): phase '6-transcribed' != '7-built' {NEAR_MISS}",
           {**clips({**HALF_BUILT, "gate": "BLOCKED"}), RENDER: GONE}),
    Broken(f"clip 1 (halving-2028): phase '7-built ' != '7-built' {NEAR_MISS}", clips({**HALVING_CLIP, "phase": "7-built "})),
    Broken(f"clip 1 (halving-2028): phase '' != '7-built' {NEAR_MISS}", clips(without(HALVING_CLIP, "phase"))),
    Broken(f"clip 1 (halving-2028): phase 'None' != '7-built' {NEAR_MISS}", clips({**HALVING_CLIP, "phase": None})),
    Broken(f"clip 1 (halving-2028): phase '6-transcribed' != '7-built' {NEAR_MISS}",
           clips(HALVING_CLIP, HALF_BUILT, ETF_CLIP)),
    Broken("clip 1 (halving-2028): gate 'BLOCKED: b-roll' carries no PASS",
           {**clips({**HALVING_CLIP, "gate": "BLOCKED: b-roll"}), RENDER: GONE}),
    Broken("clip 1 (halving-2028): gate 'pass' carries no PASS", clips({**HALVING_CLIP, "gate": "pass"})),
    Broken("clip 1 (halving-2028): gate '' carries no PASS", clips(without(HALVING_CLIP, "gate"))),
    Broken(f"clip 1 (halving-2028): render missing: <folder>/{RENDER}", {**clips(HALVING_CLIP), RENDER: GONE}),
]


@pytest.mark.parametrize("broken", NOT_BUILT, ids=by_error)
def test_what_is_wrong_at_the_frontier(world: FakeShorts, broken: Broken, capsys: pytest.CaptureFixture[str]) -> None:
    is_wrong(world, "frontier", broken)
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("broken", [
    Broken("clip 12 (etf): no progress.json entry", clips(HALVING_CLIP)),
    Broken("clip 12 (etf): gate 'BLOCKED' carries no PASS", clips({**ETF_CLIP, "gate": "BLOCKED"}, HALVING_CLIP)),
    Broken(f"clip 12 (etf): render missing: <folder>/{ETF_RENDER}", {ETF_RENDER: GONE})], ids=by_error)
def test_the_good_clip_before_it_was_said(world: FakeShorts, broken: Broken, capsys: pytest.CaptureFixture[str]) -> None:
    is_wrong(world, "frontier", broken)
    assert capsys.readouterr().out == FRONTIER_LINES.splitlines(keepends=True)[0]


# ── verify_frontier ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_frontier_that_still_holds(world: FakeShorts, capsys: pytest.CaptureFixture[str]) -> None:
    assert as_text(call("verify_frontier", after_the_scripts(world))) == as_text(
        {"frontier_out": {**FRONTIER, "verified": True}, "status": "running"})
    world.put({PROGRESS: GONE})
    assert call("verify_frontier", after_the_scripts(world, expected=[], frontier_out={"frontier": True})) == {
        "frontier_out": {"frontier": True, "verified": True}, "status": "running"}
    assert capsys.readouterr().out == ""


NO_LONGER = "(progress.json or a render changed mid-run)"
HALVING_CHANGED = f"clip 1 (halving-2028): frontier no longer holds on re-check {NO_LONGER}"


@pytest.mark.parametrize("broken", [
    Broken("frontier node reported no frontier", {PROGRESS: GONE, META: GONE}, state={"frontier_out": {}}),
    Broken("frontier node reported no frontier", state={"frontier_out": {"clips": FRONTIER["clips"]}}),
    *(Broken(HALVING_CHANGED, broken.files) for broken in NOT_BUILT if broken.files not in (
        {PROGRESS: [HALVING_CLIP]}, {PROGRESS: {"clips": None}})),
    Broken(f"clip 12 (etf): frontier no longer holds on re-check {NO_LONGER}", {ETF_RENDER: GONE, META: GONE}),
    Broken(f"publish-meta.json vanished mid-run: <folder>/{META}", {META: GONE}),
], ids=by_error)
def test_what_is_wrong_at_the_second_look(world: FakeShorts, broken: Broken) -> None:
    is_wrong(world, "verify_frontier", broken)


@pytest.mark.parametrize(("name", "holds", "crash"), [
    ("verify_frontier", [HALVING_CLIP], "'list' object has no attribute 'get'"),
    ("verify_frontier", {"clips": None}, "'NoneType' object is not iterable"),
    ("verify_frontier", {"clips": ["halving-2028"]}, "'str' object has no attribute 'get'"),
    ("frontier", {"clips": ["halving-2028"]}, "'str' object has no attribute 'get'")])
def test_a_progress_of_another_shape_breaks_the_node(world: FakeShorts, name: str, holds: object, crash: str) -> None:
    world.put({PROGRESS: holds})
    with pytest.raises((AttributeError, TypeError)) as raised:
        call(name, after_the_scripts(world))
    assert str(raised.value) == crash


# ── verify_publish: the staged copy ─────────────────────────────────────────────────────────────────────────────────
ASKED = [f"length of {STAGED}", f"length of {ETF_STAGED}"]
RE_COPY = "the render changed after staging (post-QA re-render?); re-copy and re-run"


def test_a_good_publish(world: FakeShorts) -> None:
    """The entry an earlier run added is posted already, with a dash in what the poster wrote down: neither is wrong."""
    assert as_text(call("verify_publish", after_the_scripts(world))) == as_text({"publish_out": {
        "entries": ENTRIES, "added": 1, "skipped": 1, "output_tail": "tail", "verified": True}, "status": "running"})
    assert world.asked == ASKED
    assert as_text(call("verify_publish", without(after_the_scripts(world), "expected", "publish_out"))) == as_text(
        {"publish_out": {"verified": True}, "status": "running"})


def unreadable(monkeypatch: pytest.MonkeyPatch, *paths: Path) -> list[Path]:
    """open() refuses these. What it was asked for is in the list it gives back."""
    opened: list[Path] = []
    real_open = open

    def refusing(file: Path, mode: str) -> Any:             # Any: what open() gives back depends on the mode
        opened.append(file)
        if file in paths:
            raise PermissionError(f"another program holds {file}")
        return real_open(file, mode)
    monkeypatch.setattr(builtins, "open", refusing)
    return opened


@pytest.mark.parametrize(("held", "error"), [
    ([RENDER], f"halving-2028: render unreadable: <folder>/{RENDER}"),
    ([RENDER, STAGED], f"halving-2028: render unreadable: <folder>/{RENDER}"),
    ([STAGED], f"halving-2028: staged md5 None != render md5 {RENDER_MD5} — {RE_COPY}")])
def test_a_short_another_program_holds(world: FakeShorts, monkeypatch: pytest.MonkeyPatch, held: list[str],
                                       error: str) -> None:
    """Both files are read, the render first, before anything is said of either."""
    opened = unreadable(monkeypatch, *(world.folder / name for name in held))
    is_wrong(world, "verify_publish", Broken(error, asked=[]))
    assert opened == [world.folder / RENDER, world.folder / STAGED]


def test_a_short_is_compared_to_its_last_byte(world: FakeShorts) -> None:
    long = "a video of more than a megabyte " * 40_000
    world.put({RENDER: long + "a", STAGED: long + "b"})
    render_md5, staged_md5 = (hashlib.md5((long + end).encode()).hexdigest() for end in "ab")
    is_wrong(world, "verify_publish", Broken(
        f"halving-2028: staged md5 {staged_md5} != render md5 {render_md5} — {RE_COPY}", asked=[]))


@pytest.mark.parametrize("broken", [
    Broken(f"shorts.json unreadable: <folder>/{QUEUE}", {QUEUE: GONE, STAGED: GONE}, asked=[]),
    Broken(f"shorts.json unreadable: <folder>/{QUEUE}", {QUEUE: "not JSON"}),
    Broken(f"shorts.json unreadable: <folder>/{QUEUE}", {QUEUE: "null"}),
    Broken(f"shorts.json unreadable: <folder>/{QUEUE}", {QUEUE: [HALVING_ENTRY, ETF_ENTRY]}),
    Broken(f"shorts.json unreadable: <folder>/{QUEUE}", {QUEUE: {"tweets": []}}),
    Broken(f"halving-2028: staged copy missing: <folder>/{STAGED}", {STAGED: GONE, RENDER: GONE, **queue()}, asked=[]),
    Broken(f"etf: staged copy missing: <folder>/{ETF_STAGED}", {ETF_STAGED: GONE}, asked=ASKED[:1]),
    Broken(f"halving-2028: render unreadable: <folder>/{RENDER}", {RENDER: GONE, **queue()}, asked=[]),
    Broken(f"halving-2028: staged md5 {OLDER_MD5} != render md5 {RENDER_MD5} — {RE_COPY}",
           {STAGED: "an older render", **queue()}, asked=[]),
    Broken(f"halving-2028: staged md5 {RENDER_MD5} != render md5 {OLDER_MD5} — {RE_COPY}", {RENDER: "an older render"}),
    Broken(f"halving-2028: no shorts.json entry {HALVING_ID}", queue(ETF_ENTRY), asked=[]),
    Broken(f"etf: no shorts.json entry {ETF_ID}", queue(HALVING_ENTRY), asked=ASKED[:1]),
], ids=by_error)
def test_what_is_wrong_with_a_staged_short(world: FakeShorts, broken: Broken) -> None:
    is_wrong(world, "verify_publish", broken)


# ── verify_publish: the entry ───────────────────────────────────────────────────────────────────────────────────────
def entry(**changes: object) -> dict[str, object]:
    """The queue with these changes to the entry this run added."""
    return queue({**HALVING_ENTRY, **changes}, ETF_ENTRY)


def without_the(field: str) -> dict[str, object]:
    return queue(without(HALVING_ENTRY, field), ETF_ENTRY)


DASH = f"{HALVING_ID}: em/en dash in the queue entry copy"
HASHTAG = f"{HALVING_ID}: hashtag in caption (captions are stored hashtag-free)"
NOT_PENDING = f"{HALVING_ID}: platform block(s) not pending:"
PATH = f"!= '{HALVING_ENTRY['video_path']}'"


@pytest.mark.parametrize("broken", [
    Broken(DASH, entry(title="Kaspa — the halving"), asked=[]),
    Broken(DASH, entry(hook="2024–2028")),
    Broken(DASH, entry(caption="Mark the date — or don't", title="", tags=[], platforms={})),
    Broken(DASH, entry(tags=["kaspa", "proof–of–work"])),
    Broken(f"{HALVING_ID}: empty title", entry(title="", hook="", caption="", tags=[]), asked=[]),
    Broken(f"{HALVING_ID}: empty hook", entry(hook="", caption="", tags=[])),
    Broken(f"{HALVING_ID}: empty caption", entry(caption="", tags=[])),
    Broken(f"{HALVING_ID}: empty title", entry(title=None)),
    Broken(f"{HALVING_ID}: empty hook", without_the("hook")),
    Broken(f"{HALVING_ID}: empty caption", without_the("caption")),
    Broken(HASHTAG, entry(caption="Mark the date #kaspa", tags=[]), asked=[]),
    Broken(f"{HALVING_ID}: empty tags[]", entry(tags=[], platforms={}), {STAGED: None}, asked=[]),
    Broken(f"{HALVING_ID}: empty tags[]", entry(tags=None)),
    Broken(f"{HALVING_ID}: empty tags[]", without_the("tags")),
    Broken(f"{NOT_PENDING} ['yt_shorts', 'ig_reels', 'x', 'tiktok', 'facebook', 'rumble', 'bitchute']",
           entry(platforms={}), {STAGED: None}, asked=[]),
    Broken(f"{NOT_PENDING} ['yt_shorts', 'ig_reels', 'x', 'tiktok', 'facebook', 'rumble', 'bitchute']",
           without_the("platforms")),
    Broken(f"{NOT_PENDING} ['ig_reels', 'x', 'bitchute']", entry(platforms={
        **PENDING, "bitchute": {}, "x": {"status": "posted"}, "ig_reels": {"status": None}, "threads": {}})),
    Broken(f"{HALVING_ID}: duration_seconds 40.81 != staged None (±0.2s)", entry(video_path="another"), {STAGED: None},
           asked=ASKED[:1]),
    Broken(f"{HALVING_ID}: duration_seconds None != staged 40.8 (±0.2s)", entry(duration_seconds=None)),
    Broken(f"{HALVING_ID}: duration_seconds None != staged 40.8 (±0.2s)", without_the("duration_seconds")),
    Broken(f"{HALVING_ID}: duration_seconds forty != staged None (±0.2s)", entry(duration_seconds="forty"), {STAGED: None}),
    Broken(f"{HALVING_ID}: duration_seconds 41 != staged 40.799 (±0.2s)", entry(duration_seconds=41), {STAGED: 40.799}),
    Broken(f"{HALVING_ID}: duration_seconds 40.0 != staged 40.201 (±0.2s)", entry(duration_seconds=40.0), {STAGED: 40.201}),
    Broken(f"{HALVING_ID}: video_path 'shorts/kaspa-2026-12-23/1-halving-2028.mp4' {PATH}",
           entry(video_path="shorts/kaspa-2026-12-23/1-halving-2028.mp4"), asked=ASKED[:1]),
    Broken(f"{HALVING_ID}: video_path None {PATH}", without_the("video_path")),
    Broken(f"{HALVING_ID}: empty title", queue(HALVING_ENTRY, ETF_ENTRY, {**HALVING_ENTRY, "title": ""})),
    Broken(f"{ETF_ID}: empty tags[]", queue(HALVING_ENTRY, {**ETF_ENTRY, "tags": []}), asked=ASKED[:1]),
], ids=by_error)
def test_what_is_wrong_with_an_entry(world: FakeShorts, broken: Broken) -> None:
    is_wrong(world, "verify_publish", broken)


@pytest.mark.parametrize(("change", "length"), [
    ({"tags": ["#kaspa"]}, 40.8),                                           # only the caption is without hashtags
    ({"duration_seconds": 0}, 0.2), ({"duration_seconds": 0.2}, 0.0),       # on the limit
    ({"duration_seconds": "40.81"}, 40.8),
    ({"slug": "another — slug", "source_livestream": "kaspa — live", "thumbnail_path": "—"}, 40.8),
])
def test_an_entry_that_is_still_good(world: FakeShorts, change: dict[str, object], length: float) -> None:
    world.put(entry(**change))
    world.lengths[STAGED] = length
    assert call("verify_publish", after_the_scripts(world))["status"] == "running"


@pytest.mark.parametrize(("publish_out", "status"), [
    ({"entries": [{"action": "SKIP (present)", "id": HALVING_ID}]}, "running"), ({}, "running"),
    ({"entries": [{"action": "ADDED", "id": ETF_ID}]}, "running"),
    ({"entries": [{"action": "SKIP (present)", "id": HALVING_ID}, {"action": "ADDED", "id": HALVING_ID}]}, "failed")])
def test_only_what_this_run_added_must_be_pending(world: FakeShorts, publish_out: dict[str, object], status: str) -> None:
    world.put(queue({**HALVING_ENTRY, "platforms": {"x": {"status": "posted"}}}, {**ETF_ENTRY, "platforms": PENDING}))
    assert call("verify_publish", after_the_scripts(world, publish_out=publish_out))["status"] == status


@pytest.mark.parametrize(("files", "crash"), [
    ({QUEUE: {"shorts": None}}, "'NoneType' object is not iterable"),
    ({QUEUE: {"shorts": ["an id"]}}, "'str' object has no attribute 'get'"),
    (entry(id=["a", "list"]), "unhashable type: 'list'"),
    (entry(caption=7), "argument of type 'int' is not iterable"),
    (entry(platforms=None), "'NoneType' object has no attribute 'get'"),
    (entry(platforms={"yt_shorts": "pending"}), "'str' object has no attribute 'get'"),
    (entry(duration_seconds="forty"), "could not convert string to float: 'forty'")])
def test_an_entry_of_another_shape_breaks_the_node(world: FakeShorts, files: dict[str, object], crash: str) -> None:
    world.put(files)
    with pytest.raises((AttributeError, TypeError, ValueError)) as raised:
        call("verify_publish", after_the_scripts(world))
    assert str(raised.value) == crash


@pytest.mark.parametrize("key", ["dest_root", "batch", "run_date", "shorts_json"])
def test_a_state_without_a_key_it_needs_breaks(world: FakeShorts, key: str) -> None:
    with pytest.raises(KeyError, match=f"^'{key}'$"):
        call("verify_publish", without(after_the_scripts(world), key))
