"""Pins the cut graph of Lane 2 (Mike's order D3-1, roadmap D3): what it starts, how it reads what the script prints, the
text of every failure, its summary, and how a stopped run goes on, the same before and after it has a module of its own.

The graph comes from shorts_graph.py's builder, and each node out of the graph. cut_topics.py and ffprobe are stand-ins
(fake_shorts.py): nothing is started, and the batch's folder is a made-up one.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_cut_graph.py
"""
from __future__ import annotations

import sqlite3
import sys
from collections.abc import Generator
from contextlib import closing, redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from typing import Any

import pytest
from langgraph.checkpoint.sqlite import SqliteSaver

from fake_shorts import GONE, Broken, FakeShorts, Start, as_text, fake_shorts, node, run_graph, without
from shorts_graph import build_cut_graph

SCRIPT = str(Path(__file__).resolve().parents[1] / "scripts" / "cut_topics.py")
FULL, ETF = "halving-2028/halving-2028-full.mp4", "etf/etf-full.mp4"
CUT_SAID = """\
CUT n=1 slug=halving-2028 segs=2 dur=42.123
PROGRESS 50% clip 1/2
CUT n=12 slug=etf segs=1 dur=21
PROGRESS 100% clip 2/2
RESULTS=C:\\Users\\Mike Smith\\shorts\\kaspa\\_cut_results.json
STAGE-DONE cut
"""
CUTS = [{"n": 1, "slug": "halving-2028", "segs": 2, "dur": 42.123}, {"n": 12, "slug": "etf", "segs": 1, "dur": 21.0}]
FINALIZE_SAID = """\
DASHBOARD=C:\\Users\\Mike Smith\\shorts\\kaspa\\dashboard.html
REGISTERED=kaspa
PROGRESSFILE=C:\\Users\\Mike Smith\\shorts\\kaspa\\progress.json
STAGE-DONE finalize
"""
PAGE = "<b>Clip 1</b> halving-2028/halving-2028-full.mp4 <b>Clip 12</b> etf/etf-full.mp4"
AT_4B = {"phase": "cut", "gate": "awaiting-4b-review"}
RESULTS = {"_cut_results.json": [{"slug": "halving-2028"}, {"slug": "etf"}]}
FINALIZED: dict[str, object] = {
    "dashboard.html": PAGE,
    "batches.json": {"batches": [{"batch": "nvidia", "status": "done"}, {"batch": "kaspa", "status": "active"}]},
    "progress.json": {"batch": "kaspa", "clips": [{"n": 1, "slug": "halving-2028", **AT_4B},
                                                  {"n": 12, "slug": "etf", **AT_4B}]}}


@pytest.fixture(name="world")
def made_up_batch(tmp_path: Path) -> Generator[FakeShorts]:
    """A batch the cut graph has no complaint about."""
    with fake_shorts(tmp_path) as world:
        world.says = {"cut": (0, CUT_SAID), "finalize": (0, FINALIZE_SAID)}
        world.leaves = {"cut": RESULTS, "finalize": FINALIZED}
        world.lengths = {FULL: 42.4, ETF: 20.6}
        world.sizes = {FULL: (1080, 1920, "1:1"), ETF: (1080, 1920, "1:1")}
        yield world


def cut_state(world: FakeShorts, **changes: object) -> dict[str, Any]:
    return {"batch": "kaspa", "plan_path": "plans/clip-plan.json", "master": "media/kaspa VERTICAL.mp4",
            "out_base": str(world.folder), "registry_root": str(world.folder), "run_date": "2026-12-24", "note": None,
            "no_register": False, "force": False, "test_sandbox": "", "stub": "",
            "expected": [{"n": 1, "slug": "halving-2028", "sum_s": 42.0}, {"n": 12, "slug": "etf", "sum_s": 21.0}],
            "master_geometry": "1080x1920", "status": "running", **changes}


def after_cut(world: FakeShorts, **changes: object) -> dict[str, Any]:
    """The state verify_cut gets."""
    return cut_state(world, **{"cut_out": {"clips_cut": 2, "cuts": CUTS, "output_tail": "tail"}, **changes})


def call(name: str, state: dict[str, Any]) -> dict[str, Any]:
    return node(build_cut_graph(), name)(state)


# ── the command ─────────────────────────────────────────────────────────────────────────────────────────────────────
def command(world: FakeShorts, stage: str, *options: str) -> list[str]:
    return [sys.executable, "-u", SCRIPT, "--batch", "kaspa", "--stage", stage, "--plan", "plans/clip-plan.json",
            "--master", "media/kaspa VERTICAL.mp4", "--out-base", str(world.folder),
            "--registry-root", str(world.folder), "--date", "2026-12-24", *options]


@pytest.mark.parametrize("stage", ["cut", "finalize"])
@pytest.mark.parametrize(("changes", "options"), [
    ({}, []),
    ({"note": "Mike's second try"}, ["--note", "Mike's second try"]),
    ({"note": ""}, []),
    ({"no_register": True}, ["--no-register"]),
    ({"force": True}, ["--force"]),
    ({"force": True, "no_register": True, "note": "x"}, ["--note", "x", "--no-register", "--force"]),
])
def test_what_is_started(world: FakeShorts, stage: str, changes: dict[str, object], options: list[str]) -> None:
    call(stage, cut_state(world, **changes))
    assert world.starts == [Start(command(world, stage, *options), 2, stage, "")]


@pytest.mark.parametrize("stage", ["cut", "finalize"])
def test_the_options_may_be_missing_from_the_state(world: FakeShorts, stage: str) -> None:
    call(stage, without(cut_state(world), "note", "no_register", "force", "stub"))
    assert world.starts == [Start(command(world, stage), 2, stage, "")]


@pytest.mark.parametrize("stub", ["", "ok", "fail"])
@pytest.mark.parametrize("key", ["batch", "plan_path", "master", "out_base", "registry_root", "run_date"])
def test_a_state_without_a_key_of_the_command_breaks(world: FakeShorts, key: str, stub: str) -> None:
    """In a stub too: the real command is worked out before the stub's takes its place."""
    for stage in ("cut", "finalize"):
        with pytest.raises(KeyError, match=f"^'{key}'$"):
            call(stage, without(cut_state(world, stub=stub), key))
    assert world.starts == []


# ── the stub ────────────────────────────────────────────────────────────────────────────────────────────────────────
STUB_FAILS = """\
import sys
print("stub: pretending to cut")
print("FATAL: stub failure", file=sys.stderr)
sys.exit(3)"""
STUB_CUT = """\
print("CUT n=1 slug=stub-clip segs=2 dur=42.000")
print("PROGRESS 50% clip 1/2")
print("CUT n=2 slug=stub-clip-b segs=1 dur=21.000")
print("PROGRESS 100% clip 2/2")
print("RESULTS=stub_cut_results.json")
print("STAGE-DONE cut")"""
STUB_FINALIZE = """\
print("DASHBOARD=stub-dashboard.html")
print("REGISTERED=stub-batch")
print("PROGRESSFILE=stub-progress.json")
print("STAGE-DONE finalize")"""


@pytest.mark.parametrize(("stage", "stub", "script"), [
    ("cut", "ok", STUB_CUT), ("finalize", "ok", STUB_FINALIZE), ("cut", "fail", STUB_FAILS),
    ("finalize", "fail", STUB_FAILS), ("cut", "any other word", STUB_CUT)])
def test_a_stub_starts_a_script_of_its_own(world: FakeShorts, stage: str, stub: str, script: str) -> None:
    call(stage, cut_state(world, stub=stub))
    assert world.starts == [Start([sys.executable, "-c", script], 2, stage, stub)]


def stub_run(world: FakeShorts, stage: str, stub: str) -> tuple[str, str, object]:
    """The stub's script run inside this process: what it printed on each stream, and its exit code."""
    call(stage, cut_state(world, stub=stub))
    out, err, code = StringIO(), StringIO(), None
    with redirect_stdout(out), redirect_stderr(err):
        try:
            exec(world.starts[-1].cmd[-1], {})
        except SystemExit as stop:
            code = stop.code
    return out.getvalue(), err.getvalue(), code


def test_what_a_stub_prints(world: FakeShorts) -> None:
    assert stub_run(world, "cut", "ok") == (
        "CUT n=1 slug=stub-clip segs=2 dur=42.000\nPROGRESS 50% clip 1/2\n"
        "CUT n=2 slug=stub-clip-b segs=1 dur=21.000\nPROGRESS 100% clip 2/2\n"
        "RESULTS=stub_cut_results.json\nSTAGE-DONE cut\n", "", None)
    assert stub_run(world, "finalize", "ok") == (
        "DASHBOARD=stub-dashboard.html\nREGISTERED=stub-batch\nPROGRESSFILE=stub-progress.json\nSTAGE-DONE finalize\n",
        "", None)
    assert stub_run(world, "cut", "fail") == ("stub: pretending to cut\n", "FATAL: stub failure\n", 3)


def test_in_a_stub_the_verify_nodes_look_at_nothing(world: FakeShorts) -> None:
    state = after_cut(world, stub="ok")
    assert as_text(call("verify_cut", state)) == as_text(
        {"cut_out": {"clips_cut": 2, "cuts": CUTS, "output_tail": "tail", "verified": "(stub - skipped)"},
         "status": "running"})
    assert as_text(call("verify_finalize", state)) == as_text(
        {"cut": {"batch": "kaspa", "stub": True, "clips": 2}, "status": "done"})
    bare = without(state, "cut_out", "batch", "out_base")
    assert as_text(call("verify_cut", bare)) == as_text(
        {"cut_out": {"verified": "(stub - skipped)"}, "status": "running"})
    assert as_text(call("verify_finalize", bare)) == as_text(
        {"cut": {"batch": None, "stub": True, "clips": 0}, "status": "done"})
    assert world.asked == []


# ── cut ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_cut_reads_what_the_script_says(world: FakeShorts) -> None:
    assert as_text(call("cut", cut_state(world))) == as_text(
        {"cut_out": {"clips_cut": 2, "cuts": CUTS, "output_tail": CUT_SAID}, "status": "running"})


@pytest.mark.parametrize("line", [
    " CUT n=3 slug=etf segs=1 dur=3.0", "RECUT n=3 slug=etf segs=1 dur=3.0", "CUTS n=3 slug=etf segs=1 dur=3.0",
    "CUT n=three slug=etf segs=1 dur=3.0", "CUT n=3 slug=two words segs=1 dur=3.0", "CUT n=3 slug= segs=1 dur=3.0",
    "CUT n=3 slug=etf segs=1 dur=", "CUT n=3 slug=etf dur=3.0", "cut n=3 slug=etf segs=1 dur=3.0", "CUT n=3", ""])
def test_a_line_that_only_looks_like_a_cut_is_not_read(world: FakeShorts, line: str) -> None:
    world.says["cut"] = (0, f"{line}\n")
    assert as_text(call("cut", cut_state(world))) == as_text(
        {"cut_out": {"clips_cut": 0, "cuts": [], "output_tail": f"{line}\n"}, "status": "running"})


def test_two_cuts_of_one_clip_are_both_read(world: FakeShorts) -> None:
    said = "CUT n=3 slug=etf segs=1 dur=3.5 (again)\r\nCUT n=3 slug=etf segs=1 dur=4"
    world.says["cut"] = (0, said)
    assert call("cut", cut_state(world))["cut_out"] == {
        "clips_cut": 2, "output_tail": said,
        "cuts": [{"n": 3, "slug": "etf", "segs": 1, "dur": 3.5}, {"n": 3, "slug": "etf", "segs": 1, "dur": 4.0}]}


def test_a_length_that_is_no_number_breaks_the_node(world: FakeShorts) -> None:
    world.says["cut"] = (0, "CUT n=3 slug=etf segs=1 dur=1.2.3\n")
    with pytest.raises(ValueError, match="could not convert string to float: '1.2.3'"):
        call("cut", cut_state(world))


def test_a_cut_that_failed(world: FakeShorts) -> None:
    said = "CUT n=12 slug=etf segs=1 dur=21.000\n" + "a" * 1000 + "b" * 500 + "c" * 1500
    world.says["cut"] = (3, said)
    assert as_text(call("cut", cut_state(world))) == as_text({
        "cut_out": {"clips_cut": 1, "cuts": [CUTS[1]], "output_tail": "b" * 500 + "c" * 1500}, "status": "failed",
        "error": "cut_topics.py --stage cut exit code 3; output tail:\n" + "c" * 1500})


# ── verify_cut ──────────────────────────────────────────────────────────────────────────────────────────────────────
ALL_ASKED = [f"length of {FULL}", f"size of {FULL}", f"length of {ETF}", f"size of {ETF}"]


def test_a_good_cut(world: FakeShorts) -> None:
    world.put(RESULTS)
    assert as_text(call("verify_cut", after_cut(world))) == as_text(
        {"cut_out": {"clips_cut": 2, "cuts": CUTS, "output_tail": "tail", "total_s": 63.0}, "status": "running"})
    assert world.asked == ALL_ASKED


@pytest.mark.parametrize("length", [41.0, 43.0])
def test_a_second_off_is_still_the_plans_length(world: FakeShorts, length: float) -> None:
    world.put(RESULTS)
    world.lengths[FULL] = length
    assert call("verify_cut", after_cut(world))["status"] == "running"


def test_no_clip_planned_and_none_cut(world: FakeShorts) -> None:
    world.put({"_cut_results.json": []})
    assert as_text(call("verify_cut", without(after_cut(world), "expected", "cut_out"))) == as_text(
        {"cut_out": {"total_s": 0.0}, "status": "running"})


NO_RESULTS = "_cut_results.json missing or has no entries for 2 planned clips"
UNREPORTED = {"cut_out": {"cuts": [CUTS[1]]}}


@pytest.mark.parametrize("broken", [
    Broken(NO_RESULTS, {"_cut_results.json": GONE}, asked=[]),
    Broken(NO_RESULTS, {"_cut_results.json": ""}),
    Broken(NO_RESULTS, {"_cut_results.json": "not JSON"}),
    Broken(NO_RESULTS, {"_cut_results.json": "null"}),
    Broken(NO_RESULTS, {"_cut_results.json": {"slug": 1, "n": 2}}),
    Broken("_cut_results.json missing or has 1 entries for 2 planned clips", {"_cut_results.json": [{}]}, {FULL: None}),
    Broken("_cut_results.json missing or has 3 entries for 2 planned clips", {"_cut_results.json": [1, 2, 3]}),
    Broken(f"cut clip missing/unreadable: <folder>/{FULL}", lengths={FULL: None}, asked=ALL_ASKED[:1]),
    Broken(f"cut clip missing/unreadable: <folder>/{ETF}", lengths={ETF: None}, asked=ALL_ASKED[:3]),
    Broken("halving-2028: duration 43.01s != plan segment sum 42.00s (>1s off — wrong segments cut?)",
           lengths={FULL: 43.0101}, asked=ALL_ASKED[:1]),
    Broken("etf: duration 19.99s != plan segment sum 21.00s (>1s off — wrong segments cut?)", lengths={ETF: 19.9949}),
    Broken("halving-2028: duration 0.00s != plan segment sum 42.00s (>1s off — wrong segments cut?)",
           lengths={FULL: 0.0}, sizes={FULL: None}, asked=ALL_ASKED[:1]),
    Broken("halving-2028: geometry 1920x1080 != master 1080x1920 — cut from the wrong file?",
           sizes={FULL: (1920, 1080, "1:1")}, asked=ALL_ASKED[:2]),
    Broken("etf: geometry ? != master 1080x1920 — cut from the wrong file?", sizes={ETF: None}, asked=ALL_ASKED),
    Broken("halving-2028: geometry 1080x1920 != master None — cut from the wrong file?", state={"master_geometry": None}),
    Broken("halving-2028: geometry 0x0 != master 1080x1920 — cut from the wrong file?", sizes={FULL: (0, 0, "?")},
           state=UNREPORTED),
    Broken("halving-2028: on disk but never reported by the cutter (output parsing broke?)", lengths={ETF: None},
           state=UNREPORTED, asked=ALL_ASKED[:2]),
    Broken("halving-2028: on disk but never reported by the cutter (output parsing broke?)", state={"cut_out": {}}),
], ids=lambda broken: broken.error[:60])
def test_what_is_wrong_with_a_cut(world: FakeShorts, broken: Broken) -> None:
    world.put(RESULTS)
    world.break_it(broken)
    update = call("verify_cut", after_cut(world, **broken.state))
    assert as_text(update) == as_text({"status": "failed", "error": update["error"]})
    assert world.tidied(update["error"]) == broken.error
    assert broken.asked in (None, world.asked)


# ── finalize ────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_finalize_reads_what_the_script_says(world: FakeShorts) -> None:
    assert as_text(call("finalize", cut_state(world))) == as_text({"finalize_out": {
        "dashboard": "C:\\Users\\Mike Smith\\shorts\\kaspa\\dashboard.html", "registered": "kaspa",
        "progress_file": "C:\\Users\\Mike Smith\\shorts\\kaspa\\progress.json", "output_tail": FINALIZE_SAID},
        "status": "running"})


def test_the_first_line_of_a_kind_counts_and_a_look_alike_does_not(world: FakeShorts) -> None:
    said = ("see DASHBOARD=in front\n DASHBOARD=a space in front\nDASHBOARD =a space behind\nDASHBOARDS=only alike\n"
            "DASHBOARD=\nDASHBOARD=the first one.html\nDASHBOARD=the second one.html\nUNREGISTERED=kaspa\n"
            "REGISTERED=(skipped --no-register)\nREGISTERED=kaspa\nPROGRESS 100% clip 2/2\nPROGRESSFILES=only alike\n")
    world.says["finalize"] = (0, said)
    assert as_text(call("finalize", cut_state(world))) == as_text({"finalize_out": {
        "dashboard": "the first one.html", "registered": "(skipped --no-register)", "progress_file": None,
        "output_tail": said}, "status": "running"})


def test_a_finalize_that_failed(world: FakeShorts) -> None:
    world.says["finalize"] = (1, "DASHBOARD=d.html\n" + "a" * 100 + "b" * 1500)
    assert as_text(call("finalize", cut_state(world))) == as_text({"finalize_out": {
        "dashboard": "d.html", "registered": None, "progress_file": None, "output_tail": "b" * 1500}, "status": "failed",
        "error": "cut_topics.py --stage finalize exit code 1; output tail:\n" + "b" * 1500})


# ── verify_finalize ─────────────────────────────────────────────────────────────────────────────────────────────────
def summary(world: FakeShorts, **changes: object) -> dict[str, object]:
    return {"batch": "kaspa", "sandbox": False, "clips": 2, "total_s": None,
            "dashboard": str(world.folder / "dashboard.html"), "registered": True,
            "clip_durations": {"halving-2028": 42.123, "etf": 21.0}, **changes}


def test_a_good_finalize(world: FakeShorts) -> None:
    world.put(FINALIZED)
    assert as_text(call("verify_finalize", after_cut(world))) == as_text({"cut": summary(world), "status": "done"})
    known = after_cut(world, cut_out={"total_s": 63.0}, test_sandbox="scratch")
    assert as_text(call("verify_finalize", known)) == as_text(
        {"cut": summary(world, sandbox=True, total_s=63.0, clip_durations={}), "status": "done"})


def test_without_a_registration_batches_json_is_not_read(world: FakeShorts) -> None:
    world.put({**FINALIZED, "batches.json": []})
    state = without(after_cut(world, no_register=True), "registry_root")
    assert as_text(call("verify_finalize", state)) == as_text({"cut": summary(world, registered=False), "status": "done"})


def test_a_page_is_searched_as_text(world: FakeShorts) -> None:
    """As it is today: `Clip 1` is found in `Clip 12` too, and a byte that is no UTF-8 is read past."""
    world.put(FINALIZED)
    (world.folder / "dashboard.html").write_bytes(b"\xff etf halving-2028 Clip 12")
    assert call("verify_finalize", after_cut(world))["status"] == "done"


NO_PAGE = "dashboard missing/empty: <folder>/dashboard.html"
NO_PROGRESS = "progress.json missing/unparseable in <folder>"
NO_ENTRY = "batches.json has no entry for kaspa after register"
NOTHING: dict[str, object] = {"batches.json": GONE, "progress.json": GONE}


def rows(*changes: dict[str, object]) -> dict[str, object]:
    """A progress.json whose clips are at the 4b gate but for these changes."""
    return {"progress.json": {"clips": [{"slug": f"clip-{i}", **AT_4B, **change} for i, change in enumerate(changes)]}}


@pytest.mark.parametrize("broken", [
    Broken(NO_PAGE, {**NOTHING, "dashboard.html": GONE}),
    Broken(NO_PAGE, {**NOTHING, "dashboard.html": ""}),
    Broken("dashboard.html does not reference clip halving-2028", {**NOTHING, "dashboard.html": " "}),
    Broken("dashboard.html does not reference clip etf", {**NOTHING, "dashboard.html": "halving-2028 Clip 1"}),
    Broken("dashboard.html has no 'Clip 1' chip (numbering broke?)", {**NOTHING, "dashboard.html": "halving-2028 clip 1"}),
    Broken("dashboard.html has no 'Clip 12' chip (numbering broke?)",
           {**NOTHING, "dashboard.html": "halving-2028 etf Clip 1 Clip 2"}),
    Broken(NO_ENTRY, NOTHING),
    Broken(NO_ENTRY, {"batches.json": "not JSON"}),
    Broken(NO_ENTRY, {"batches.json": {}}),
    Broken(NO_ENTRY, {"batches.json": {"batches": [{"batch": "kaspa-2", "status": "active"}, {}]}}),
    Broken("registered batch status 'done' != 'active' (cleanup would not protect it)",
           {"batches.json": {"batches": [{"batch": "kaspa", "status": "done"}, {"batch": "kaspa", "status": "active"}]},
            "progress.json": GONE}),
    Broken("registered batch status None != 'active' (cleanup would not protect it)",
           {"batches.json": {"batches": [{"batch": "kaspa"}]}}),
    Broken(NO_PROGRESS, {"progress.json": GONE}),
    Broken(NO_PROGRESS, {"progress.json": ""}),
    Broken(NO_PROGRESS, {"progress.json": "not JSON"}),
    Broken(NO_PROGRESS, {"progress.json": "null"}),
    Broken(NO_PROGRESS, {"progress.json": [{"slug": "etf"}]}),
    Broken(NO_PROGRESS, {"batches.json": GONE, "progress.json": GONE}, state={"no_register": True}),
    Broken("progress.json has 0 clips, plan has 2", {"progress.json": {}}),
    Broken("progress.json has 1 clips, plan has 2", rows({"phase": "7-built"})),
    Broken("progress.json has 3 clips, plan has 2", rows({}, {}, {})),
    Broken("progress.json clips not at the 4b gate: ['clip-1']", rows({}, {"phase": "5B-desilenced"})),
    Broken("progress.json clips not at the 4b gate: ['clip-0', None]",
           rows({"gate": "awaiting-2nd-review"}, {"slug": None, "phase": None})),
], ids=lambda broken: broken.error[:60])
def test_what_is_wrong_with_a_finalize(world: FakeShorts, broken: Broken) -> None:
    world.put(FINALIZED)
    world.break_it(broken)
    update = call("verify_finalize", after_cut(world, **broken.state))
    assert as_text(update) == as_text({"status": "failed", "error": update["error"]})
    assert world.tidied(update["error"]) == broken.error


@pytest.mark.parametrize(("files", "crash"), [
    ({"batches.json": []}, "'list' object has no attribute 'get'"),
    ({"batches.json": "null"}, "'NoneType' object has no attribute 'get'"),
    ({"batches.json": {"batches": None}}, "'NoneType' object is not iterable"),
    ({"batches.json": {"batches": ["kaspa"]}}, "'str' object has no attribute 'get'"),
    ({"progress.json": {"clips": None}}, "object of type 'NoneType' has no len()"),
    ({"progress.json": {"clips": ["halving-2028", "etf"]}}, "'str' object has no attribute 'get'"),
])
def test_a_file_of_another_shape_breaks_the_node(world: FakeShorts, files: dict[str, object], crash: str) -> None:
    world.put({**FINALIZED, **files})
    with pytest.raises((AttributeError, TypeError)) as raised:
        call("verify_finalize", after_cut(world))
    assert str(raised.value) == crash


# ── the whole graph ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_good_run(world: FakeShorts) -> None:
    ran = run_graph(build_cut_graph(), cut_state(world))
    assert ran.nodes == ["cut", "verify_cut", "finalize", "verify_finalize"]
    assert [start.node for start in world.starts] == ["cut", "finalize"]
    assert as_text(ran.final) == as_text({
        **without(cut_state(world), "status"),
        "cut_out": {"clips_cut": 2, "cuts": CUTS, "output_tail": CUT_SAID, "total_s": 63.0},
        "finalize_out": {"dashboard": "C:\\Users\\Mike Smith\\shorts\\kaspa\\dashboard.html", "registered": "kaspa",
                         "progress_file": "C:\\Users\\Mike Smith\\shorts\\kaspa\\progress.json",
                         "output_tail": FINALIZE_SAID},
        "cut": summary(world, total_s=63.0), "status": "done"})


@pytest.mark.parametrize(("says", "files", "nodes", "error"), [
    ({"cut": (3, "boom")}, {}, ["cut"], "cut_topics.py --stage cut exit code 3; output tail:\nboom"),
    ({"cut": (0, "")}, {}, ["cut", "verify_cut"],
     "halving-2028: on disk but never reported by the cutter (output parsing broke?)"),
    ({"finalize": (1, "boom")}, {}, ["cut", "verify_cut", "finalize"],
     "cut_topics.py --stage finalize exit code 1; output tail:\nboom"),
    ({}, {"dashboard.html": ""}, ["cut", "verify_cut", "finalize", "verify_finalize"], NO_PAGE),
])
def test_a_failure_ends_the_run_where_it_is(world: FakeShorts, says: dict[str, tuple[int, str]], files: dict[str, object],
                                            nodes: list[str], error: str) -> None:
    world.says.update(says)
    world.leaves["finalize"] = {**FINALIZED, **files}
    ran = run_graph(build_cut_graph(), cut_state(world))
    assert ran.nodes == nodes
    assert (ran.final["status"], world.tidied(ran.final["error"])) == ("failed", error)
    assert "cut" not in ran.final


def test_a_stopped_run_goes_on_where_it_stopped(world: FakeShorts, tmp_path: Path) -> None:
    """With LangGraph's own SqliteSaver. The second half has a graph and a connection of its own."""
    world.says["finalize"] = RuntimeError("the PC went down")
    with closing(sqlite3.connect(tmp_path / "runs.sqlite", check_same_thread=False)) as connection:
        app = build_cut_graph(checkpointer=SqliteSaver(connection))
        with pytest.raises(RuntimeError, match="the PC went down"):
            run_graph(app, cut_state(world), "cut-kaspa-20261224")
        kept = app.checkpointer.get({"configurable": {"thread_id": "cut-kaspa-20261224"}})["channel_values"]
    assert kept == {**cut_state(world), "branch:to:finalize": None,
                    "cut_out": {"clips_cut": 2, "cuts": CUTS, "output_tail": CUT_SAID, "total_s": 63.0}}
    assert [start.node for start in world.starts] == ["cut", "finalize"]
    world.says["finalize"] = (0, FINALIZE_SAID)
    with closing(sqlite3.connect(tmp_path / "runs.sqlite", check_same_thread=False)) as connection:
        ran = run_graph(build_cut_graph(checkpointer=SqliteSaver(connection)), None, "cut-kaspa-20261224")
    assert ran.nodes == ["finalize", "verify_finalize"]
    assert [start.node for start in world.starts] == ["cut", "finalize", "finalize"]
    assert (ran.final["status"], ran.final["cut"]) == ("done", summary(world, total_s=63.0))
