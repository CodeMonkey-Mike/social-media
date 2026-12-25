"""Pins the publish graph of Lane 2 (Mike's order D3-1, roadmap D3): what it starts, how it reads what the script prints,
and how a run goes, fails, stops and goes on, the same before and after it has a module of its own. What its nodes find
wrong: test_publish_checks.py.

The graph comes from shorts_graph.py's builder, and each node out of the graph. publish-shorts.py, persona-lint.py and
ffprobe are stand-ins (fake_shorts.py): nothing is started, and the batch and its queue are made-up ones
(fake_publish.py). A real run of publish-shorts.py fills Mike's posting queue.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_publish_graph.py
"""
from __future__ import annotations

import sqlite3
import sys
from collections.abc import Generator
from contextlib import closing
from pathlib import Path

import pytest
from langgraph.checkpoint.sqlite import SqliteSaver

from fake_publish import (ENTRIES, ETF_ENTRY, ETF_STAGED, FRONTIER, FRONTIER_LINES, HALVING_ENTRY, LINT_SAID, META,
                          PROGRESS, PUBLISH_SAID, QUEUE, STAGED, STAGED_FILES, after_the_scripts, batch_that_is_built,
                          call, publish_state, queue, summary)
from fake_shorts import GONE, FakeShorts, Start, as_text, run_graph, run_here, without
from shorts_graph import build_publish_graph

SCRIPTS = Path(__file__).resolve().parents[3] / "scripts"
NODES = ["frontier", "verify_frontier", "publish", "verify_publish", "lint", "verify_lint"]
LINT_FAILED = "persona-lint.py (queue violations — fix them, then re-run) exit code 1; output tail:\n"


@pytest.fixture(name="world")
def made_up_batch(tmp_path: Path) -> Generator[FakeShorts]:
    with batch_that_is_built(tmp_path) as world:
        yield world


# ── the commands ────────────────────────────────────────────────────────────────────────────────────────────────────
def publish_command(world: FakeShorts, *options: str) -> list[str]:
    folder = world.folder
    return [sys.executable, "-u", str(SCRIPTS / "publish-shorts.py"), "kaspa", "--date", "2026-12-24",
            "--meta", str(folder / META), "--out-root", str(folder / "renders"), "--dest-root", str(folder / "staged"),
            "--shorts-json", str(folder / QUEUE), "--progress-json", str(folder / PROGRESS), *options]


@pytest.mark.parametrize(("changes", "options"), [
    ({}, []),
    ({"only_slugs": "halving-2028,etf"}, ["--only-slugs", "halving-2028,etf"]),
    ({"id_prefix": "kas"}, ["--id-prefix", "kas"]),
    ({"id_prefix": None, "only_slugs": None}, []),
    ({"id_prefix": "kas", "only_slugs": "etf"}, ["--only-slugs", "etf", "--id-prefix", "kas"]),
])
def test_what_publish_starts(world: FakeShorts, changes: dict[str, object], options: list[str]) -> None:
    call("publish", publish_state(world, **{"only_slugs": "", **changes}))
    assert world.starts == [Start(publish_command(world, *options), 5, "publish", "")]


def test_the_options_may_be_missing_from_the_state(world: FakeShorts) -> None:
    state = without(publish_state(world), "only_slugs", "id_prefix", "stub")
    call("publish", state)
    call("lint", state)
    assert world.starts == [Start(publish_command(world), 5, "publish", ""), Start(
        [sys.executable, "-u", str(SCRIPTS / "persona-lint.py"), "--file", str(world.folder / QUEUE)], 5, "lint", "")]


@pytest.mark.parametrize("stub", ["", "ok", "fail"])
@pytest.mark.parametrize("key", ["batch", "run_date", "meta_path", "out_root", "dest_root", "shorts_json",
                                 "progress_path"])
def test_a_state_without_a_key_of_the_command_breaks(world: FakeShorts, key: str, stub: str) -> None:
    """In a stub too: the real command is worked out before the stub's takes its place."""
    with pytest.raises(KeyError, match=f"^'{key}'$"):
        call("publish", without(publish_state(world, stub=stub), key))
    with pytest.raises(KeyError, match="^'shorts_json'$"):
        call("lint", without(publish_state(world, stub=stub), "shorts_json"))
    assert world.starts == []


# ── the stub ────────────────────────────────────────────────────────────────────────────────────────────────────────
STUB_FAILS = """\
import sys
print("stub: pretending to publish")
print("FATAL: stub failure", file=sys.stderr)
sys.exit(3)"""
STUB_PUBLISH = """\
print("  copied            : 1-stub-clip.mp4 -> shorts/stub/1-stub-clip.mp4")
print("  entry ADDED       : sb-20260101-stub-clip  (title='stub', dur=42.0)")
print("Done. added 1, skipped 0 existing, copied 1 file(s).")"""
STUB_LINT = 'print("persona-lint: all clean")'


@pytest.mark.parametrize(("name", "stub", "script"), [
    ("publish", "ok", STUB_PUBLISH), ("publish", "fail", STUB_FAILS), ("publish", "any other word", STUB_PUBLISH),
    ("lint", "ok", STUB_LINT), ("lint", "fail", STUB_FAILS)])
def test_a_stub_starts_a_script_of_its_own(world: FakeShorts, name: str, stub: str, script: str) -> None:
    call(name, publish_state(world, stub=stub))
    assert world.starts == [Start([sys.executable, "-c", script], 5, name, stub)]


@pytest.mark.parametrize(("name", "stub", "printed"), [
    ("publish", "ok", ("  copied            : 1-stub-clip.mp4 -> shorts/stub/1-stub-clip.mp4\n"
                       "  entry ADDED       : sb-20260101-stub-clip  (title='stub', dur=42.0)\n"
                       "Done. added 1, skipped 0 existing, copied 1 file(s).\n", "", None)),
    ("lint", "ok", ("persona-lint: all clean\n", "", None)),
    ("lint", "fail", ("stub: pretending to publish\n", "FATAL: stub failure\n", 3))])
def test_what_a_stub_prints(world: FakeShorts, name: str, stub: str, printed: tuple[str, str, object]) -> None:
    call(name, publish_state(world, stub=stub))
    assert run_here(world.starts[0]) == printed


def test_in_a_stub_the_other_nodes_look_at_nothing(world: FakeShorts, capsys: pytest.CaptureFixture[str]) -> None:
    world.put({PROGRESS: GONE, META: GONE})
    state = after_the_scripts(world, stub="ok")
    assert as_text(call("frontier", state)) == as_text({"frontier_out": {"stub": True}, "status": "running"})
    assert as_text(call("verify_frontier", state)) == as_text(
        {"frontier_out": {**FRONTIER, "verified": "(stub - skipped)"}, "status": "running"})
    assert as_text(call("verify_publish", state)) == as_text({"publish_out": {
        "entries": ENTRIES, "added": 1, "skipped": 1, "output_tail": "tail", "verified": "(stub - skipped)"},
        "status": "running"})
    assert as_text(call("verify_lint", state)) == as_text(
        {"publish": {"batch": "kaspa", "stub": True, "added": 1}, "status": "done"})
    bare = {"stub": "ok"}
    assert as_text(call("verify_frontier", bare)) == as_text(
        {"frontier_out": {"verified": "(stub - skipped)"}, "status": "running"})
    assert as_text(call("verify_publish", bare)) == as_text(
        {"publish_out": {"verified": "(stub - skipped)"}, "status": "running"})
    assert as_text(call("verify_lint", bare)) == as_text(
        {"publish": {"batch": None, "stub": True, "added": 0}, "status": "done"})
    assert (world.asked, capsys.readouterr().out) == ([], "")


# ── publish ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_publish_reads_what_the_script_says(world: FakeShorts) -> None:
    assert as_text(call("publish", publish_state(world))) == as_text({"publish_out": {
        "entries": ENTRIES, "added": 1, "skipped": 1, "output_tail": PUBLISH_SAID}, "status": "running"})


@pytest.mark.parametrize("line", [
    "  entry [dry-run]   : k-20261224-etf  (title='The ETF', dur=21.0)", "  entries ADDED     : k-20261224-etf",
    "  entry SKIPPED     : k-20261224-etf", "  entry SKIP        : k-20261224-etf", "  entry ADDED",
    "  the entry ADDED   : k-20261224-etf", "  entry added       : k-20261224-etf", "  entry ADDED       :   ",
    "  copy SKIP (exists): 12-etf.mp4"])
def test_a_line_that_is_no_entry(world: FakeShorts, line: str) -> None:
    world.says["publish"] = (0, line)
    assert as_text(call("publish", publish_state(world))) == as_text(
        {"publish_out": {"entries": [], "added": 0, "skipped": 0, "output_tail": line}, "status": "running"})


def test_every_entry_line_counts(world: FakeShorts) -> None:
    said = "entry ADDED:a and more\r\n\tentry SKIP (present)\t:\tb\r\n  entry ADDED       : a\r\nentry ADDED : c-1"
    world.says["publish"] = (0, said)
    assert call("publish", publish_state(world))["publish_out"] == {
        "entries": [{"action": "ADDED", "id": "a"}, {"action": "SKIP (present)", "id": "b"},
                    {"action": "ADDED", "id": "a"}, {"action": "ADDED", "id": "c-1"}],
        "added": 3, "skipped": 1, "output_tail": said}


def test_a_publish_that_failed(world: FakeShorts) -> None:
    world.says["publish"] = (2, "  entry SKIP (present): b\n" + "a" * 1000 + "b" * 500 + "c" * 1500)
    assert as_text(call("publish", publish_state(world))) == as_text({"publish_out": {
        "entries": [{"action": "SKIP (present)", "id": "b"}], "added": 0, "skipped": 1,
        "output_tail": "b" * 500 + "c" * 1500}, "status": "failed",
        "error": "publish-shorts.py exit code 2; output tail:\n" + "c" * 1500})


# ── lint ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_clean_lint(world: FakeShorts) -> None:
    world.says["lint"] = (0, "a" + "b" * 2000)
    assert as_text(call("lint", publish_state(world))) == as_text(
        {"lint_out": {"output_tail": "b" * 2000, "clean": True}, "status": "running"})


def test_a_lint_that_found_something(world: FakeShorts) -> None:
    world.says["lint"] = (1, "a" * 1000 + "b" * 500 + "c" * 1500)
    assert as_text(call("lint", publish_state(world))) == as_text(
        {"lint_out": {"output_tail": "b" * 500 + "c" * 1500}, "status": "failed", "error": LINT_FAILED + "c" * 1500})


# ── verify_lint ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_summary(world: FakeShorts) -> None:
    world.put(queue(HALVING_ENTRY, ETF_ENTRY))
    assert as_text(call("verify_lint", after_the_scripts(world))) == as_text({"publish": summary(world), "status": "done"})


@pytest.mark.parametrize(("holds", "total"), [
    (GONE, 0), ("not JSON", 0), ({}, 0), ({"shorts": []}, 0), ({"shorts": [1, 2]}, 2), ([1, 2], None), ("null", None)])
def test_the_summary_with_another_queue(world: FakeShorts, holds: object, total: int | None) -> None:
    world.put({QUEUE: holds})
    said_nothing = without(after_the_scripts(world, test_sandbox="scratch"), "publish_out", "expected")
    assert as_text(call("verify_lint", said_nothing)) == as_text({"publish": summary(
        world, sandbox=True, clips=0, added=None, skipped=None, queue_total=total), "status": "done"})


@pytest.mark.parametrize("key", ["shorts_json", "dest_root", "batch", "run_date"])
def test_a_summary_without_a_key_it_needs_breaks(world: FakeShorts, key: str) -> None:
    with pytest.raises(KeyError, match=f"^'{key}'$"):
        call("verify_lint", without(after_the_scripts(world), key))


# ── the whole graph ─────────────────────────────────────────────────────────────────────────────────────────────────
PUBLISHED = {"entries": ENTRIES, "added": 1, "skipped": 1, "output_tail": PUBLISH_SAID}


def test_a_good_run(world: FakeShorts, capsys: pytest.CaptureFixture[str]) -> None:
    ran = run_graph(build_publish_graph(), publish_state(world))
    assert ran.nodes == NODES
    assert [start.node for start in world.starts] == ["publish", "lint"]
    assert world.asked == [f"length of {STAGED}", f"length of {ETF_STAGED}"]
    assert capsys.readouterr().out == FRONTIER_LINES
    given = publish_state(world)
    assert as_text(ran.final) == as_text({
        **{key: given[key] for key in ("batch", "run_date", "only_slugs", "meta_path", "out_root", "dest_root", "shorts_json",
                                       "progress_path", "id_prefix", "test_sandbox", "stub", "expected")},
        "frontier_out": {**FRONTIER, "verified": True}, "publish_out": {**PUBLISHED, "verified": True},
        "lint_out": {"output_tail": LINT_SAID, "clean": True}, "publish": summary(world), "status": "done"})


def test_a_good_stub_run(world: FakeShorts) -> None:
    world.leaves = {}
    ran = run_graph(build_publish_graph(), publish_state(world, stub="ok"))
    assert ran.nodes == NODES
    assert (ran.final["status"], ran.final["publish"]) == ("done", {"batch": "kaspa", "stub": True, "added": 1})


@pytest.mark.parametrize(("nodes", "says", "files", "error"), [
    (1, {}, {PROGRESS: GONE}, f"progress.json missing/empty: <folder>/{PROGRESS}"),
    (2, {}, {META: GONE}, f"publish-meta.json vanished mid-run: <folder>/{META}"),
    (3, {"publish": (1, "boom")}, {}, "publish-shorts.py exit code 1; output tail:\nboom"),
    (4, {}, {STAGED: GONE}, f"halving-2028: staged copy missing: <folder>/{STAGED}"),
    (5, {"lint": (1, "boom")}, {}, f"{LINT_FAILED}boom"),
])
def test_a_failure_ends_the_run_where_it_is(world: FakeShorts, nodes: int, says: dict[str, tuple[int, str]],
                                            files: dict[str, object], error: str) -> None:
    world.says.update(says)
    world.put(files)
    world.leaves["publish"] = {**STAGED_FILES, **files}
    ran = run_graph(build_publish_graph(), publish_state(world))
    assert ran.nodes == NODES[:nodes]
    assert (ran.final["status"], world.tidied(ran.final["error"])) == ("failed", error)
    assert "publish" not in ran.final


def test_a_stopped_run_goes_on_where_it_stopped(world: FakeShorts, tmp_path: Path) -> None:
    """With LangGraph's own SqliteSaver. The second half has a graph and a connection of its own."""
    world.says["publish"] = RuntimeError("the PC went down")
    with closing(sqlite3.connect(tmp_path / "runs.sqlite", check_same_thread=False)) as connection:
        app = build_publish_graph(checkpointer=SqliteSaver(connection))
        with pytest.raises(RuntimeError, match="the PC went down"):
            run_graph(app, publish_state(world), "publish-kaspa-20261224")
        kept = app.checkpointer.get({"configurable": {"thread_id": "publish-kaspa-20261224"}})["channel_values"]
    assert kept == {**publish_state(world), "branch:to:publish": None, "frontier_out": {**FRONTIER, "verified": True}}
    world.says["publish"] = (0, PUBLISH_SAID)
    with closing(sqlite3.connect(tmp_path / "runs.sqlite", check_same_thread=False)) as connection:
        ran = run_graph(build_publish_graph(checkpointer=SqliteSaver(connection)), None, "publish-kaspa-20261224")
    assert ran.nodes == ["publish", "verify_publish", "lint", "verify_lint"]
    assert [start.node for start in world.starts] == ["publish", "publish", "lint"]
    assert (ran.final["status"], ran.final["publish"]) == ("done", summary(world))
