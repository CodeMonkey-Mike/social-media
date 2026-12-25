"""Pins the finish graph of Lane 2 (Mike's order D3-1, roadmap D3): what it starts, how it reads what the script prints,
and how a run goes, fails, stops and goes on, the same before and after it has a module of its own. What its verify nodes
find wrong: test_finish_checks.py.

The graph comes from shorts_graph.py's builder, and each node out of the graph. finish_batch.py, ffprobe and
setup_render_assets.py are stand-ins (fake_shorts.py): nothing is started, and the batch is a made-up one
(fake_finish.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_finish_graph.py
"""
from __future__ import annotations

import sqlite3
import sys
from collections.abc import Generator
from contextlib import closing
from pathlib import Path

import pytest
from langgraph.checkpoint.sqlite import SqliteSaver

from fake_finish import (ASSETS_SAID, FILLERS, FILLERS_SAID, FINALIZE_SAID, FINALIZED, LOG_PATH, SPINES, STAGED,
                         TRANSCRIBE_SAID, WORDS, after_the_scripts, batch_after_the_2nd_review, call, finish_state,
                         summary)
from fake_shorts import FakeShorts, Start, as_text, run_graph, run_here, without
from shorts_graph import build_finish_graph

SCRIPT = str(Path(__file__).resolve().parents[1] / "scripts" / "finish_batch.py")
STAGES = ["fillers", "transcribe", "assets", "finalize"]
NODES = ["fillers", "verify_fillers", "transcribe", "verify_transcribe", "assets", "verify_assets", "finalize",
         "verify_finalize"]
EACH_STAGE = pytest.mark.parametrize("stage", STAGES)


@pytest.fixture(name="world")
def made_up_batch(tmp_path: Path) -> Generator[FakeShorts]:
    with batch_after_the_2nd_review(tmp_path) as world:
        yield world


# ── the command ─────────────────────────────────────────────────────────────────────────────────────────────────────
def command(world: FakeShorts, stage: str, *options: str, model: str = "medium") -> list[str]:
    return [sys.executable, "-u", SCRIPT, "--batch", "kaspa", "--stage", stage, "--out-base", str(world.folder),
            "--model", model, *options]


@EACH_STAGE
@pytest.mark.parametrize(("changes", "options"), [
    ({}, []),
    ({"plan_path": "plans/filler-plan.json"}, ["--plan", "plans/filler-plan.json"]),
    ({"assets_root": "sandbox/my assets"}, ["--assets-root", "sandbox/my assets"]),
    ({"title": "Kaspa, final"}, ["--title", "Kaspa, final"]),
    ({"subtitle": "second try"}, ["--subtitle", "second try"]),
    ({"force": True}, ["--force"]),
    ({"title": "", "subtitle": ""}, []),
    ({"force": True, "subtitle": "s", "title": "t", "assets_root": "a", "plan_path": "p"},
     ["--plan", "p", "--assets-root", "a", "--title", "t", "--subtitle", "s", "--force"]),
])
def test_what_is_started(world: FakeShorts, stage: str, changes: dict[str, object], options: list[str]) -> None:
    call(stage, finish_state(world, **{"plan_path": "", **changes}))
    assert world.starts == [Start(command(world, stage, *options), 4, stage, "")]


@EACH_STAGE
@pytest.mark.parametrize(("model", "word"), [("large-v3", "large-v3"), ("", "medium"), (None, "medium")])
def test_the_whisper_model(world: FakeShorts, stage: str, model: str | None, word: str) -> None:
    call(stage, finish_state(world, plan_path="", model=model))
    assert world.starts == [Start(command(world, stage, model=word), 4, stage, "")]


@EACH_STAGE
def test_the_options_may_be_missing_from_the_state(world: FakeShorts, stage: str) -> None:
    call(stage, without(finish_state(world), "plan_path", "assets_root", "model", "title", "subtitle", "force", "stub"))
    assert world.starts == [Start(command(world, stage), 4, stage, "")]


@pytest.mark.parametrize("stub", ["", "ok", "fail"])
@pytest.mark.parametrize("key", ["batch", "out_base"])
def test_a_state_without_a_key_of_the_command_breaks(world: FakeShorts, key: str, stub: str) -> None:
    """In a stub too: the real command is worked out before the stub's takes its place."""
    for stage in STAGES:
        with pytest.raises(KeyError, match=f"^'{key}'$"):
            call(stage, without(finish_state(world, stub=stub), key))
    assert world.starts == []


# ── the stub ────────────────────────────────────────────────────────────────────────────────────────────────────────
STUB_FAILS = """\
import sys
print("stub: pretending to finish")
print("FATAL: stub failure", file=sys.stderr)
sys.exit(3)"""
STUB_PRINTS = {
    "fillers": """\
print("FILLER n=1 slug=stub-clip mode=cut removed=1.20 out=40.800")
print("PROGRESS 50% clip 1/2")
print("FILLER n=2 slug=stub-clip-b mode=passthrough removed=0.00 out=21.000")
print("PROGRESS 100% clip 2/2")
print("LOG=stub_filler_log.json")
print("STAGE-DONE fillers")""",
    "transcribe": """\
print("  n=1 stub-clip: transcribing stub-clip-final.mp4 ...")
print("     -> 123 words, 1s -> whisper-words.json")
print("STAGE-DONE transcribe")""",
    "assets": """\
print("RENDER-ASSETS=stub-render-assets")
print("SPINE slug=stub-clip src=stub-clip-final.mp4 dur=40.800")
print("SPINE slug=stub-clip-b src=stub-clip-b-final.mp4 dur=21.000")
print("STAGE-DONE assets")""",
    "finalize": """\
print("DASHBOARD=stub-dashboard.html")
print("PROGRESSFILE=stub-progress.json")
print("STAGE-DONE finalize")"""}


@EACH_STAGE
def test_a_stub_starts_a_script_of_its_own(world: FakeShorts, stage: str) -> None:
    for stub, script in (("ok", STUB_PRINTS[stage]), ("fail", STUB_FAILS), ("any other word", STUB_PRINTS[stage])):
        call(stage, finish_state(world, stub=stub))
        assert world.starts.pop() == Start([sys.executable, "-c", script], 4, stage, stub)


@pytest.mark.parametrize(("stage", "stub", "printed"), [
    ("fillers", "ok", (
        "FILLER n=1 slug=stub-clip mode=cut removed=1.20 out=40.800\nPROGRESS 50% clip 1/2\n"
        "FILLER n=2 slug=stub-clip-b mode=passthrough removed=0.00 out=21.000\nPROGRESS 100% clip 2/2\n"
        "LOG=stub_filler_log.json\nSTAGE-DONE fillers\n", "", None)),
    ("transcribe", "ok", ("  n=1 stub-clip: transcribing stub-clip-final.mp4 ...\n"
                          "     -> 123 words, 1s -> whisper-words.json\nSTAGE-DONE transcribe\n", "", None)),
    ("assets", "ok", ("RENDER-ASSETS=stub-render-assets\nSPINE slug=stub-clip src=stub-clip-final.mp4 dur=40.800\n"
                      "SPINE slug=stub-clip-b src=stub-clip-b-final.mp4 dur=21.000\nSTAGE-DONE assets\n", "", None)),
    ("finalize", "ok", ("DASHBOARD=stub-dashboard.html\nPROGRESSFILE=stub-progress.json\nSTAGE-DONE finalize\n", "", None)),
    ("assets", "fail", ("stub: pretending to finish\n", "FATAL: stub failure\n", 3)),
])
def test_what_a_stub_prints(world: FakeShorts, stage: str, stub: str, printed: tuple[str, str, object]) -> None:
    call(stage, finish_state(world, stub=stub))
    assert run_here(world.starts[0]) == printed


def test_in_a_stub_the_verify_nodes_look_at_nothing(world: FakeShorts, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "setup_render_assets", None)       # an import of it now breaks
    folders = [*sys.path]
    state = after_the_scripts(world, stub="ok")
    for name in ("fillers", "transcribe", "assets"):
        key = f"{name}_out"
        assert as_text(call(f"verify_{name}", state)) == as_text(
            {key: {**state[key], "verified": "(stub - skipped)"}, "status": "running"})
        assert as_text(call(f"verify_{name}", without(state, key, "out_base", "expected"))) == as_text(
            {key: {"verified": "(stub - skipped)"}, "status": "running"})
    assert as_text(call("verify_finalize", state)) == as_text(
        {"finish": {"batch": "kaspa", "stub": True, "clips": 2}, "status": "done"})
    assert as_text(call("verify_finalize", without(state, "fillers_out", "batch", "out_base"))) == as_text(
        {"finish": {"batch": None, "stub": True, "clips": 0}, "status": "done"})
    assert (world.asked, sys.path) == ([], folders)


# ── fillers ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_fillers_reads_what_the_script_says(world: FakeShorts) -> None:
    assert as_text(call("fillers", finish_state(world))) == as_text({"fillers_out": {
        "clips_finished": 2, "fillers": FILLERS, "log": LOG_PATH, "output_tail": FILLERS_SAID}, "status": "running"})


@pytest.mark.parametrize("line", [
    " FILLER n=3 slug=etf mode=cut removed=1.0 out=2.0", "FILLERS n=3 slug=etf mode=cut removed=1.0 out=2.0",
    "FILLER n=3 slug=etf mode=cut removed=1.0", "FILLER n=3 slug=etf mode=cut out=2.0 removed=1.0",
    "FILLER n=None slug=etf mode=cut removed=1.0 out=2.0", "FILLER n=3 slug=two words mode=cut removed=1.0 out=2.0",
    "FILLER n=3 slug=etf mode= removed=1.0 out=2.0", " LOG=a space in front.json", "LOGS=only alike.json", "LOG="])
def test_a_line_that_only_looks_alike_is_not_read(world: FakeShorts, line: str) -> None:
    world.says["fillers"] = (0, f"{line}\n")
    assert as_text(call("fillers", finish_state(world))) == as_text(
        {"fillers_out": {"clips_finished": 0, "fillers": [], "log": None, "output_tail": f"{line}\n"},
         "status": "running"})


def test_every_filler_line_counts_and_the_first_log_line(world: FakeShorts) -> None:
    said = ("FILLER n=3 slug=etf mode=cut removed=1 out=3.5 and more\r\nLOG=first log.json\r\n"
            "FILLER n=3 slug=etf mode=any-word removed=.5 out=3\r\nLOG=second log.json")
    world.says["fillers"] = (0, said)
    assert call("fillers", finish_state(world))["fillers_out"] == {
        "clips_finished": 2, "log": "first log.json", "output_tail": said,
        "fillers": [{"n": 3, "slug": "etf", "mode": "cut", "removed_s": 1.0, "out_s": 3.5},
                    {"n": 3, "slug": "etf", "mode": "any-word", "removed_s": 0.5, "out_s": 3.0}]}


def test_a_length_that_is_no_number_breaks_the_node(world: FakeShorts) -> None:
    world.says["fillers"] = (0, "FILLER n=3 slug=etf mode=cut removed=1.0 out=...\n")
    world.says["assets"] = (0, "SPINE slug=etf src=etf-final.mp4 dur=1.2.3\n")
    with pytest.raises(ValueError, match=r"could not convert string to float: '\.\.\.'"):
        call("fillers", finish_state(world))
    with pytest.raises(ValueError, match=r"could not convert string to float: '1\.2\.3'"):
        call("assets", finish_state(world))


# ── transcribe ──────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("said", [TRANSCRIBE_SAID, ""])
def test_transcribe_keeps_what_the_script_says(world: FakeShorts, said: str) -> None:
    world.says["transcribe"] = (0, said)
    assert as_text(call("transcribe", finish_state(world))) == as_text(
        {"transcribe_out": {"output_tail": said}, "status": "running"})


# ── assets ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_assets_reads_what_the_script_says(world: FakeShorts) -> None:
    assert as_text(call("assets", finish_state(world))) == as_text(
        {"assets_out": {"spines": SPINES, "output_tail": ASSETS_SAID}, "status": "running"})


@pytest.mark.parametrize("line", [
    " SPINE slug=etf src=etf-final.mp4 dur=21.0", "SPINES slug=etf src=etf-final.mp4 dur=21.0",
    "SPINE slug=etf src=etf-final.mp4", "SPINE src=etf-final.mp4 slug=etf dur=21.0",
    "SPINE slug=etf src=my spine.mp4 dur=21.0", "SPINE slug=etf src=etf-final.mp4 dur=None"])
def test_a_line_that_is_no_spine(world: FakeShorts, line: str) -> None:
    world.says["assets"] = (0, line)
    assert call("assets", finish_state(world)) == {"assets_out": {"spines": [], "output_tail": line}, "status": "running"}


# ── finalize ────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_finalize_reads_what_the_script_says(world: FakeShorts) -> None:
    assert as_text(call("finalize", finish_state(world))) == as_text({"finalize_out": {
        "dashboard": "C:\\Users\\Mike Smith\\shorts\\kaspa\\dashboard.html",
        "progress_file": "C:\\Users\\Mike Smith\\shorts\\kaspa\\progress.json", "output_tail": FINALIZE_SAID},
        "status": "running"})


def test_the_first_line_of_a_kind_counts_and_a_look_alike_does_not(world: FakeShorts) -> None:
    said = ("DASHBOARDS=only alike\n PROGRESSFILE=a space in front\nPROGRESSFILE=the first one.json\n"
            "PROGRESSFILE=the second one.json\n")
    world.says["finalize"] = (0, said)
    assert as_text(call("finalize", finish_state(world))) == as_text({"finalize_out": {
        "dashboard": None, "progress_file": "the first one.json", "output_tail": said}, "status": "running"})


# ── a script that failed ────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("stage", "line", "read", "kept"), [
    ("fillers", "FILLER n=12 slug=etf mode=passthrough removed=0.00 out=21\n",
     {"clips_finished": 1, "fillers": [FILLERS[1]], "log": None}, 2000),
    ("transcribe", "", {}, 2000),
    ("assets", "SPINE slug=etf src=etf-final.mp4 dur=21\n", {"spines": [SPINES[0]]}, 2000),
    ("finalize", "DASHBOARD=d.html\n", {"dashboard": "d.html", "progress_file": None}, 1500),
])
def test_a_script_that_failed(world: FakeShorts, stage: str, line: str, read: dict[str, object], kept: int) -> None:
    """Of what it said the error has the last 1,500 letters, and the state the last 2,000 (of finalize 1,500)."""
    world.says[stage] = (3, line + "a" * 1000 + "b" * 500 + "c" * 1500)
    assert as_text(call(stage, finish_state(world))) == as_text({
        f"{stage}_out": {**read, "output_tail": ("b" * 500 + "c" * 1500)[-kept:]}, "status": "failed",
        "error": f"finish_batch.py --stage {stage} exit code 3; output tail:\n" + "c" * 1500})


# ── the whole graph ─────────────────────────────────────────────────────────────────────────────────────────────────
WORDS_PER = {"halving-2028": 3, "etf": 1}


def test_a_good_run(world: FakeShorts) -> None:
    """run.py hands over one key more, `only_slugs`: the finish graph has no such key, and leaves it out."""
    ran = run_graph(build_finish_graph(), finish_state(world, only_slugs="halving-2028,etf"))
    assert ran.nodes == NODES
    assert [start.node for start in world.starts] == STAGES
    assert as_text(ran.final) == as_text({
        **without(finish_state(world), "status"),
        "fillers_out": {"clips_finished": 2, "fillers": FILLERS, "log": LOG_PATH, "output_tail": FILLERS_SAID,
                        "total_s": 61.8},
        "transcribe_out": {"output_tail": TRANSCRIBE_SAID, "words": WORDS_PER},
        "assets_out": {"spines": SPINES, "output_tail": ASSETS_SAID, "verified": True},
        "finalize_out": {"dashboard": "C:\\Users\\Mike Smith\\shorts\\kaspa\\dashboard.html",
                         "progress_file": "C:\\Users\\Mike Smith\\shorts\\kaspa\\progress.json",
                         "output_tail": FINALIZE_SAID},
        "finish": summary(world, total_s=61.8, words=WORDS_PER), "status": "done"})


def test_a_good_stub_run(world: FakeShorts) -> None:
    world.says = {stage: (0, "") for stage in STAGES}
    ran = run_graph(build_finish_graph(), finish_state(world, stub="ok"))
    assert ran.nodes == NODES
    assert (ran.final["status"], ran.final["finish"]) == ("done", {"batch": "kaspa", "stub": True, "clips": 0})


def exit_of(stage: str) -> str:
    return f"finish_batch.py --stage {stage} exit code 1; output tail:\nboom"


@pytest.mark.parametrize(("nodes", "says", "files", "error"), [
    (1, {"fillers": (1, "boom")}, {}, exit_of("fillers")),
    (2, {"fillers": (0, "")}, {}, "halving-2028: on disk but never reported by finish_batch (output parsing broke?)"),
    (3, {"transcribe": (1, "boom")}, {}, exit_of("transcribe")),
    (4, {}, {WORDS: "null"}, "halving-2028: whisper-words.json unparseable"),
    (5, {"assets": (1, "boom")}, {}, exit_of("assets")),
    (6, {"assets": (0, "")}, {}, "halving-2028: no SPINE line reported (staging skipped it?)"),
    (7, {"finalize": (1, "boom")}, {}, exit_of("finalize")),
    (8, {}, {"dashboard.html": ""}, "dashboard missing/empty: <folder>/dashboard.html"),
])
def test_a_failure_ends_the_run_where_it_is(world: FakeShorts, nodes: int, says: dict[str, tuple[int, str]],
                                            files: dict[str, object], error: str) -> None:
    world.says.update(says)
    for stage in ("transcribe", "finalize"):
        world.leaves[stage] = {name: files.get(name, holds) for name, holds in world.leaves[stage].items()}
    ran = run_graph(build_finish_graph(), finish_state(world))
    assert ran.nodes == NODES[:nodes]
    assert (ran.final["status"], world.tidied(ran.final["error"])) == ("failed", error)
    assert "finish" not in ran.final


def test_a_stopped_run_goes_on_where_it_stopped(world: FakeShorts, tmp_path: Path) -> None:
    """With LangGraph's own SqliteSaver. The second half has a graph and a connection of its own."""
    world.says["assets"] = RuntimeError("the PC went down")
    with closing(sqlite3.connect(tmp_path / "runs.sqlite", check_same_thread=False)) as connection:
        app = build_finish_graph(checkpointer=SqliteSaver(connection))
        with pytest.raises(RuntimeError, match="the PC went down"):
            run_graph(app, finish_state(world), "finish-kaspa-20261224")
        kept = app.checkpointer.get({"configurable": {"thread_id": "finish-kaspa-20261224"}})["channel_values"]
    assert kept == {**finish_state(world), "branch:to:assets": None,
                    "fillers_out": {"clips_finished": 2, "fillers": FILLERS, "log": LOG_PATH,
                                    "output_tail": FILLERS_SAID, "total_s": 61.8},
                    "transcribe_out": {"output_tail": TRANSCRIBE_SAID, "words": WORDS_PER}}
    world.says["assets"] = (0, ASSETS_SAID)
    asked = len(world.asked)
    with closing(sqlite3.connect(tmp_path / "runs.sqlite", check_same_thread=False)) as connection:
        ran = run_graph(build_finish_graph(checkpointer=SqliteSaver(connection)), None, "finish-kaspa-20261224")
    assert ran.nodes == ["assets", "verify_assets", "finalize", "verify_finalize"]
    assert [start.node for start in world.starts] == ["fillers", "transcribe", "assets", "assets", "finalize"]
    assert world.asked[asked] == f"length of {STAGED}"
    assert (ran.final["status"], ran.final["finish"]) == ("done", summary(world, total_s=61.8, words=WORDS_PER))


def test_the_state_of_the_summary_when_nothing_was_said(world: FakeShorts) -> None:
    """A run whose scripts said nothing at all can't come this far; the summary would still be put together."""
    world.put(FINALIZED)
    assert as_text(call("verify_finalize", without(finish_state(world, test_sandbox="scratch"), "batch"))) == as_text(
        {"finish": summary(world, batch=None, sandbox=True, filler_cuts=0, clip_durations={}), "status": "done"})
