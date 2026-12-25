"""Pins the tighten graph of Lane 2 (Mike's order D3-1, roadmap D3): what it starts, how it reads what the script prints,
the text of every failure, its summary, and how a stopped run goes on, the same before and after it has a module of its
own.

The graph comes from shorts_graph.py's builder, and each node out of the graph. tighten_clips.py and ffprobe are
stand-ins (fake_shorts.py): nothing is started, and the batch's folder is a made-up one.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_tighten_graph.py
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
from shorts_graph import build_tighten_graph

SCRIPT = str(Path(__file__).resolve().parents[1] / "scripts" / "tighten_clips.py")
TIGHT, DESIL = "halving-2028/halving-2028-tightened.mp4", "halving-2028/halving-2028-tightened-desilenced.mp4"
ETF_TIGHT, ETF_DESIL = "etf/etf-tightened.mp4", "etf/etf-tightened-desilenced.mp4"
TIGHTEN_SAID = """\
NOTE halving-2028: only 2.1% of voiced content removed (the strategist must have justified this explicitly in the plan notes).
TIGHT n=1 slug=halving-2028 cuts=3 tight=40.100 desil=30.500
PROGRESS 50% clip 1/2
TIGHT n=12 slug=etf cuts=0 tight=21 desil=20.125 (unchanged, reusing existing render)
PROGRESS 100% clip 2/2
LOG=C:\\Users\\Mike Smith\\shorts\\kaspa\\tighten_log.json
STAGE-DONE tighten
"""
LOG_PATH = "C:\\Users\\Mike Smith\\shorts\\kaspa\\tighten_log.json"
TIGHTS = [{"n": 1, "slug": "halving-2028", "cuts": 3, "tight_s": 40.1, "desil_s": 30.5},
          {"n": 12, "slug": "etf", "cuts": 0, "tight_s": 21.0, "desil_s": 20.125}]
FINALIZE_SAID = """\
DASHBOARD=C:\\Users\\Mike Smith\\shorts\\kaspa\\dashboard.html
PROGRESSFILE=C:\\Users\\Mike Smith\\shorts\\kaspa\\progress.json
STAGE-DONE finalize
"""
PAGE = f"tightened+desilenced <b>Clip 1</b> {DESIL} <b>Clip 12</b> {ETF_DESIL}"
AT_2ND = {"phase": "5B-desilenced", "gate": "awaiting-2nd-review"}
LOG = {"tighten_log.json": [{"slug": "halving-2028"}, {"slug": "etf"}]}
FINALIZED: dict[str, object] = {
    "dashboard.html": PAGE,
    "progress.json": {"batch": "kaspa", "phase": "5B-desilenced", "clips": [
        {"n": 1, "slug": "halving-2028", **AT_2ND}, {"n": 5, "slug": "deleted at 4b", "phase": "cut"},
        {"n": 12, "slug": "etf", **AT_2ND}]}}


@pytest.fixture(name="world")
def made_up_batch(tmp_path: Path) -> Generator[FakeShorts]:
    """A batch the tighten graph has no complaint about."""
    with fake_shorts(tmp_path) as world:
        world.says = {"tighten": (0, TIGHTEN_SAID), "finalize": (0, FINALIZE_SAID)}
        world.leaves = {"tighten": LOG, "finalize": FINALIZED}
        world.lengths = {TIGHT: 40.1, DESIL: 30.52, ETF_TIGHT: 21.0, ETF_DESIL: 20.1}
        world.sizes = {DESIL: (1080, 1920, "1:1"), ETF_DESIL: (1080, 1920, "1:1")}
        yield world


def tighten_state(world: FakeShorts, **changes: object) -> dict[str, Any]:
    return {"batch": "kaspa", "plan_path": "plans/tighten-plan.json", "clip_plan_path": "plans/clip-plan.json",
            "master": "media/kaspa VERTICAL.mp4", "transcript": "words/kaspa VERTICAL.json",
            "out_base": str(world.folder), "min_sil": 0.25, "title": None, "subtitle": None, "force": False,
            "test_sandbox": "", "stub": "",
            "expected": [{"n": 1, "slug": "halving-2028", "tight_s": 40.0, "kept_voiced_s": 29.0},
                         {"n": 12, "slug": "etf", "tight_s": 21.0, "kept_voiced_s": 18.0}],
            "master_geometry": "1080x1920", "status": "running", **changes}


def after_tighten(world: FakeShorts, **changes: object) -> dict[str, Any]:
    """The state verify_tighten gets."""
    return tighten_state(world, **{
        "tighten_out": {"clips_tightened": 2, "tights": TIGHTS, "log": LOG_PATH, "output_tail": "tail"}, **changes})


def call(name: str, state: dict[str, Any]) -> dict[str, Any]:
    return node(build_tighten_graph(), name)(state)


# ── the command ─────────────────────────────────────────────────────────────────────────────────────────────────────
def command(world: FakeShorts, stage: str, *options: str, min_sil: str = "0.25") -> list[str]:
    return [sys.executable, "-u", SCRIPT, "--batch", "kaspa", "--stage", stage, "--plan", "plans/tighten-plan.json",
            "--clip-plan", "plans/clip-plan.json", "--master", "media/kaspa VERTICAL.mp4",
            "--transcript", "words/kaspa VERTICAL.json", "--out-base", str(world.folder), "--min-sil", min_sil, *options]


@pytest.mark.parametrize("stage", ["tighten", "finalize"])
@pytest.mark.parametrize(("changes", "options"), [
    ({}, []),
    ({"title": "Kaspa, tightened"}, ["--title", "Kaspa, tightened"]),
    ({"subtitle": "second try"}, ["--subtitle", "second try"]),
    ({"title": "", "subtitle": ""}, []),
    ({"force": True}, ["--force"]),
    ({"force": True, "subtitle": "s", "title": "t"}, ["--title", "t", "--subtitle", "s", "--force"]),
])
def test_what_is_started(world: FakeShorts, stage: str, changes: dict[str, object], options: list[str]) -> None:
    call(stage, tighten_state(world, **changes))
    assert world.starts == [Start(command(world, stage, *options), 3, stage, "")]


@pytest.mark.parametrize("stage", ["tighten", "finalize"])
@pytest.mark.parametrize(("min_sil", "word"), [(0.95, "0.95"), (1, "1"), (1.0, "1.0"), (1e-05, "1e-05"), (None, "None")])
def test_the_silence_is_written_as_str_gives_it(world: FakeShorts, stage: str, min_sil: object, word: str) -> None:
    call(stage, tighten_state(world, min_sil=min_sil))
    assert world.starts == [Start(command(world, stage, min_sil=word), 3, stage, "")]


@pytest.mark.parametrize("stage", ["tighten", "finalize"])
def test_the_options_may_be_missing_from_the_state(world: FakeShorts, stage: str) -> None:
    call(stage, without(tighten_state(world), "title", "subtitle", "force", "stub"))
    assert world.starts == [Start(command(world, stage), 3, stage, "")]


@pytest.mark.parametrize("stub", ["", "ok", "fail"])
@pytest.mark.parametrize("key", ["batch", "plan_path", "clip_plan_path", "master", "transcript", "out_base", "min_sil"])
def test_a_state_without_a_key_of_the_command_breaks(world: FakeShorts, key: str, stub: str) -> None:
    """In a stub too: the real command is worked out before the stub's takes its place."""
    for stage in ("tighten", "finalize"):
        with pytest.raises(KeyError, match=f"^'{key}'$"):
            call(stage, without(tighten_state(world, stub=stub), key))
    assert world.starts == []


# ── the stub ────────────────────────────────────────────────────────────────────────────────────────────────────────
STUB_FAILS = """\
import sys
print("stub: pretending to tighten")
print("FATAL: stub failure", file=sys.stderr)
sys.exit(3)"""
STUB_TIGHTEN = """\
print("TIGHT n=1 slug=stub-clip cuts=3 tight=42.000 desil=39.500")
print("PROGRESS 50% clip 1/2")
print("TIGHT n=2 slug=stub-clip-b cuts=1 tight=21.000 desil=20.100")
print("PROGRESS 100% clip 2/2")
print("LOG=stub_tighten_log.json")
print("STAGE-DONE tighten")"""
STUB_FINALIZE = """\
print("DASHBOARD=stub-dashboard.html")
print("PROGRESSFILE=stub-progress.json")
print("STAGE-DONE finalize")"""


@pytest.mark.parametrize(("stage", "stub", "script"), [
    ("tighten", "ok", STUB_TIGHTEN), ("finalize", "ok", STUB_FINALIZE), ("tighten", "fail", STUB_FAILS),
    ("finalize", "fail", STUB_FAILS), ("tighten", "any other word", STUB_TIGHTEN)])
def test_a_stub_starts_a_script_of_its_own(world: FakeShorts, stage: str, stub: str, script: str) -> None:
    call(stage, tighten_state(world, stub=stub))
    assert world.starts == [Start([sys.executable, "-c", script], 3, stage, stub)]


def stub_run(world: FakeShorts, stage: str, stub: str) -> tuple[str, str, object]:
    """The stub's script run inside this process: what it printed on each stream, and its exit code."""
    call(stage, tighten_state(world, stub=stub))
    out, err, code = StringIO(), StringIO(), None
    with redirect_stdout(out), redirect_stderr(err):
        try:
            exec(world.starts[-1].cmd[-1], {})
        except SystemExit as stop:
            code = stop.code
    return out.getvalue(), err.getvalue(), code


def test_what_a_stub_prints(world: FakeShorts) -> None:
    assert stub_run(world, "tighten", "ok") == (
        "TIGHT n=1 slug=stub-clip cuts=3 tight=42.000 desil=39.500\nPROGRESS 50% clip 1/2\n"
        "TIGHT n=2 slug=stub-clip-b cuts=1 tight=21.000 desil=20.100\nPROGRESS 100% clip 2/2\n"
        "LOG=stub_tighten_log.json\nSTAGE-DONE tighten\n", "", None)
    assert stub_run(world, "finalize", "ok") == (
        "DASHBOARD=stub-dashboard.html\nPROGRESSFILE=stub-progress.json\nSTAGE-DONE finalize\n", "", None)
    assert stub_run(world, "tighten", "fail") == ("stub: pretending to tighten\n", "FATAL: stub failure\n", 3)


def test_in_a_stub_the_verify_nodes_look_at_nothing(world: FakeShorts) -> None:
    state = after_tighten(world, stub="ok")
    assert as_text(call("verify_tighten", state)) == as_text({"tighten_out": {
        "clips_tightened": 2, "tights": TIGHTS, "log": LOG_PATH, "output_tail": "tail", "verified": "(stub - skipped)"},
        "status": "running"})
    assert as_text(call("verify_finalize", state)) == as_text(
        {"tighten": {"batch": "kaspa", "stub": True, "clips": 2}, "status": "done"})
    bare = without(state, "tighten_out", "batch", "out_base")
    assert as_text(call("verify_tighten", bare)) == as_text(
        {"tighten_out": {"verified": "(stub - skipped)"}, "status": "running"})
    assert as_text(call("verify_finalize", bare)) == as_text(
        {"tighten": {"batch": None, "stub": True, "clips": 0}, "status": "done"})
    assert world.asked == []


# ── tighten ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_tighten_reads_what_the_script_says(world: FakeShorts) -> None:
    assert as_text(call("tighten", tighten_state(world))) == as_text({"tighten_out": {
        "clips_tightened": 2, "tights": TIGHTS, "log": LOG_PATH, "output_tail": TIGHTEN_SAID}, "status": "running"})


@pytest.mark.parametrize("line", [
    " TIGHT n=3 slug=etf cuts=1 tight=3.0 desil=2.0", "TIGHTEN n=3 slug=etf cuts=1 tight=3.0 desil=2.0",
    "TIGHT n=3 slug=etf cuts=1 tight=3.0", "TIGHT n=3 slug=etf cuts=1 desil=2.0 tight=3.0",
    "TIGHT n=3 slug=etf cuts=? tight=3.0 desil=2.0", "TIGHT n=3 slug=two words cuts=1 tight=3.0 desil=2.0",
    " LOG=a space in front.json", "THE LOG=in front.json", "LOGS=only alike.json", "LOG=", "log=small.json"])
def test_a_line_that_only_looks_alike_is_not_read(world: FakeShorts, line: str) -> None:
    world.says["tighten"] = (0, f"{line}\n")
    assert as_text(call("tighten", tighten_state(world))) == as_text(
        {"tighten_out": {"clips_tightened": 0, "tights": [], "log": None, "output_tail": f"{line}\n"},
         "status": "running"})


def test_every_tight_line_counts_and_the_first_log_line(world: FakeShorts) -> None:
    said = ("TIGHT n=3 slug=etf cuts=1 tight=3.5 desil=3\r\nLOG=first log.json\r\n"
            "TIGHT n=3 slug=etf cuts=2 tight=3 desil=2.75\r\nLOG=second log.json")
    world.says["tighten"] = (0, said)
    assert call("tighten", tighten_state(world))["tighten_out"] == {
        "clips_tightened": 2, "log": "first log.json", "output_tail": said,
        "tights": [{"n": 3, "slug": "etf", "cuts": 1, "tight_s": 3.5, "desil_s": 3.0},
                   {"n": 3, "slug": "etf", "cuts": 2, "tight_s": 3.0, "desil_s": 2.75}]}


def test_a_length_that_is_no_number_breaks_the_node(world: FakeShorts) -> None:
    world.says["tighten"] = (0, "TIGHT n=3 slug=etf cuts=1 tight=3.0 desil=...\n")
    with pytest.raises(ValueError, match=r"could not convert string to float: '\.\.\.'"):
        call("tighten", tighten_state(world))


def test_a_tighten_that_failed(world: FakeShorts) -> None:
    world.says["tighten"] = (3, "TIGHT n=12 slug=etf cuts=0 tight=21 desil=20.125\n" + "a" * 1000 + "b" * 500 + "c" * 1500)
    assert as_text(call("tighten", tighten_state(world))) == as_text({
        "tighten_out": {"clips_tightened": 1, "tights": [TIGHTS[1]], "log": None, "output_tail": "b" * 500 + "c" * 1500},
        "status": "failed", "error": "tighten_clips.py --stage tighten exit code 3; output tail:\n" + "c" * 1500})


# ── verify_tighten ──────────────────────────────────────────────────────────────────────────────────────────────────
ALL_ASKED = [f"length of {TIGHT}", f"length of {DESIL}", f"size of {DESIL}",
             f"length of {ETF_TIGHT}", f"length of {ETF_DESIL}", f"size of {ETF_DESIL}"]


def test_a_good_tighten(world: FakeShorts) -> None:
    world.put(LOG)
    assert as_text(call("verify_tighten", after_tighten(world))) == as_text({"tighten_out": {
        "clips_tightened": 2, "tights": TIGHTS, "log": LOG_PATH, "output_tail": "tail", "total_s": 50.6},
        "status": "running"})
    assert world.asked == ALL_ASKED


@pytest.mark.parametrize(("tight", "desil"), [(41.0, 30.0), (39.0, 30.0), (40.0, 40.5), (40.0, 14.0)])
def test_on_a_limit_is_still_good(world: FakeShorts, tight: float, desil: float) -> None:
    """A second off the plan either way, half a second longer than the tightened clip, 35% of it."""
    world.put(LOG)
    world.lengths |= {TIGHT: tight, DESIL: desil}
    assert call("verify_tighten", after_tighten(world))["status"] == "running"


def test_no_clip_planned_and_none_tightened(world: FakeShorts) -> None:
    world.put({"tighten_log.json": []})
    assert as_text(call("verify_tighten", without(after_tighten(world), "expected", "tighten_out"))) == as_text(
        {"tighten_out": {"total_s": 0.0}, "status": "running"})


NO_LOG = "tighten_log.json missing or has no entries for 2 planned clips"
UNREPORTED = {"tighten_out": {"tights": [TIGHTS[1]]}}


@pytest.mark.parametrize("broken", [
    Broken(NO_LOG, {"tighten_log.json": GONE}, asked=[]),
    Broken(NO_LOG, {"tighten_log.json": ""}),
    Broken(NO_LOG, {"tighten_log.json": "not JSON"}),
    Broken(NO_LOG, {"tighten_log.json": "null"}),
    Broken(NO_LOG, {"tighten_log.json": {"slug": 1, "n": 2}}),
    Broken("tighten_log.json missing or has 1 entries for 2 planned clips", {"tighten_log.json": [{}]}),
    Broken("tighten_log.json missing or has 3 entries for 2 planned clips", {"tighten_log.json": [1, 2, 3]}),
    Broken("halving-2028: no tighten_log.json entry", {"tighten_log.json": [{"slug": "etf"}, {}]}, {TIGHT: None},
           state=UNREPORTED, asked=[]),
    Broken("halving-2028: on disk but never reported by the tightener (output parsing broke?)", lengths={TIGHT: None},
           state=UNREPORTED, asked=[]),
    Broken("halving-2028: on disk but never reported by the tightener (output parsing broke?)", state={"tighten_out": {}}),
    Broken("etf: no tighten_log.json entry", {"tighten_log.json": [{"slug": "halving-2028"}, {}]}, asked=ALL_ASKED[:3]),
    Broken(f"tightened clip missing/unreadable: <folder>/{TIGHT}", lengths={TIGHT: None, DESIL: None},
           asked=ALL_ASKED[:1]),
    Broken("halving-2028: tightened duration 41.01s != plan keep-span sum 40.00s (>1s off — wrong spans cut?)",
           lengths={TIGHT: 41.0101, DESIL: None}, asked=ALL_ASKED[:1]),
    Broken("etf: tightened duration 19.99s != plan keep-span sum 21.00s (>1s off — wrong spans cut?)",
           lengths={ETF_TIGHT: 19.9949}, asked=ALL_ASKED[:4]),
    Broken("halving-2028: tightened duration 0.00s != plan keep-span sum 40.00s (>1s off — wrong spans cut?)",
           lengths={TIGHT: 0.0}),
    Broken(f"desilenced clip missing/unreadable: <folder>/{DESIL}", lengths={DESIL: None}, sizes={DESIL: None},
           asked=ALL_ASKED[:2]),
    Broken("halving-2028: desilenced 40.51s LONGER than tightened 40.00s", lengths={TIGHT: 40.0, DESIL: 40.51},
           sizes={DESIL: None}, asked=ALL_ASKED[:2]),
    Broken("halving-2028: desilenced 13.99s is under 35% of the tightened 40.00s — the desilencer ate speech (swallow "
           "guard)", lengths={TIGHT: 40.0, DESIL: 13.99}, sizes={DESIL: None}, asked=ALL_ASKED[:2]),
    Broken("halving-2028: geometry 720x1280 != master 1080x1920 — tightened from the wrong file?",
           sizes={DESIL: (720, 1280, "1:1")}, lengths={ETF_TIGHT: None}, asked=ALL_ASKED[:3]),
    Broken("etf: geometry ? != master 1080x1920 — tightened from the wrong file?", sizes={ETF_DESIL: None},
           asked=ALL_ASKED),
    Broken("halving-2028: geometry 1080x1920 != master None — tightened from the wrong file?",
           state={"master_geometry": None}),
], ids=lambda broken: broken.error[:60])
def test_what_is_wrong_with_a_tighten(world: FakeShorts, broken: Broken) -> None:
    world.put(LOG)
    world.break_it(broken)
    update = call("verify_tighten", after_tighten(world, **broken.state))
    assert as_text(update) == as_text({"status": "failed", "error": update["error"]})
    assert world.tidied(update["error"]) == broken.error
    assert broken.asked in (None, world.asked)


def test_a_log_of_another_shape_breaks_the_node(world: FakeShorts) -> None:
    world.put({"tighten_log.json": ["halving-2028", "etf"]})
    with pytest.raises(AttributeError, match="'str' object has no attribute 'get'"):
        call("verify_tighten", after_tighten(world))


# ── finalize ────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_finalize_reads_what_the_script_says(world: FakeShorts) -> None:
    assert as_text(call("finalize", tighten_state(world))) == as_text({"finalize_out": {
        "dashboard": "C:\\Users\\Mike Smith\\shorts\\kaspa\\dashboard.html",
        "progress_file": "C:\\Users\\Mike Smith\\shorts\\kaspa\\progress.json", "output_tail": FINALIZE_SAID},
        "status": "running"})


def test_the_first_line_of_a_kind_counts_and_a_look_alike_does_not(world: FakeShorts) -> None:
    said = ("DASHBOARDS=only alike\n PROGRESSFILE=a space in front\nPROGRESSFILE=the first one.json\n"
            "PROGRESSFILE=the second one.json\nREGISTERED=kaspa\n")
    world.says["finalize"] = (0, said)
    assert as_text(call("finalize", tighten_state(world))) == as_text({"finalize_out": {
        "dashboard": None, "progress_file": "the first one.json", "output_tail": said}, "status": "running"})


def test_a_finalize_that_failed(world: FakeShorts) -> None:
    world.says["finalize"] = (1, "DASHBOARD=d.html\n" + "a" * 100 + "b" * 1500)
    assert as_text(call("finalize", tighten_state(world))) == as_text({"finalize_out": {
        "dashboard": "d.html", "progress_file": None, "output_tail": "b" * 1500}, "status": "failed",
        "error": "tighten_clips.py --stage finalize exit code 1; output tail:\n" + "b" * 1500})


# ── verify_finalize ─────────────────────────────────────────────────────────────────────────────────────────────────
def summary(world: FakeShorts, **changes: object) -> dict[str, object]:
    return {"batch": "kaspa", "sandbox": False, "clips": 2, "total_s": None, "min_sil": 0.25,
            "dashboard": str(world.folder / "dashboard.html"),
            "clip_durations": {"halving-2028": 30.5, "etf": 20.125}, **changes}


def test_a_good_finalize(world: FakeShorts) -> None:
    """The clip deleted at 4b still stands in progress.json, at another phase: only the planned ones are looked at."""
    world.put(FINALIZED)
    assert as_text(call("verify_finalize", after_tighten(world))) == as_text({"tighten": summary(world), "status": "done"})
    known = without(after_tighten(world, tighten_out={"total_s": 50.6}, test_sandbox="scratch"), "min_sil")
    assert as_text(call("verify_finalize", known)) == as_text(
        {"tighten": summary(world, sandbox=True, total_s=50.6, min_sil=None, clip_durations={}), "status": "done"})


NO_PAGE = "dashboard missing/empty: <folder>/dashboard.html"
NO_PROGRESS = "progress.json missing/unparseable in <folder>"
NOTHING: dict[str, object] = {"progress.json": GONE}


def rows(*clips: dict[str, object], phase: str = "5B-desilenced") -> dict[str, object]:
    return {"progress.json": {"phase": phase, "clips": [*clips]}}


@pytest.mark.parametrize("broken", [
    Broken(NO_PAGE, {**NOTHING, "dashboard.html": GONE}),
    Broken(NO_PAGE, {**NOTHING, "dashboard.html": ""}),
    Broken("dashboard.html carries no 'tightened+desilenced' status — rebuilt from the wrong stage?",
           {**NOTHING, "dashboard.html": f"Clip 1 {DESIL} Clip 12 {ETF_DESIL} tightened + desilenced"}),
    Broken("dashboard.html does not reference halving-2028's tightened-desilenced render",
           {**NOTHING, "dashboard.html": f"tightened+desilenced {TIGHT}"}),
    Broken("dashboard.html does not reference etf's tightened-desilenced render",
           {**NOTHING, "dashboard.html": f"tightened+desilenced {DESIL} Clip 1"}),
    Broken("dashboard.html has no 'Clip 1' chip (numbering broke?)",
           {**NOTHING, "dashboard.html": f"tightened+desilenced {DESIL}"}),
    Broken("dashboard.html has no 'Clip 12' chip (numbering broke?)",
           {**NOTHING, "dashboard.html": f"tightened+desilenced {DESIL} {ETF_DESIL} Clip 1 Clip 2"}),
    Broken(NO_PROGRESS, {"progress.json": GONE}),
    Broken(NO_PROGRESS, {"progress.json": ""}),
    Broken(NO_PROGRESS, {"progress.json": "not JSON"}),
    Broken(NO_PROGRESS, {"progress.json": "null"}),
    Broken(NO_PROGRESS, {"progress.json": [{"phase": "5B-desilenced"}]}),
    Broken("progress.json phase None != '5B-desilenced'", {"progress.json": {"clips": []}}),
    Broken("progress.json phase 'cut' != '5B-desilenced'", rows(phase="cut")),
    Broken("progress.json clips not at the 2nd-review gate: ['halving-2028', 'etf']",
           {"progress.json": {"phase": "5B-desilenced"}}),
    Broken("progress.json clips not at the 2nd-review gate: ['etf']",
           rows({"slug": "halving-2028", **AT_2ND}, {"slug": "etf", **AT_2ND}, {"slug": "etf", **AT_2ND, "phase": "cut"})),
    Broken("progress.json clips not at the 2nd-review gate: ['halving-2028']",
           rows({"slug": "halving-2028", **AT_2ND, "gate": "ready-for-build"}, {"slug": "etf", **AT_2ND})),
], ids=lambda broken: broken.error[:60])
def test_what_is_wrong_with_a_finalize(world: FakeShorts, broken: Broken) -> None:
    world.put(FINALIZED)
    world.break_it(broken)
    update = call("verify_finalize", after_tighten(world, **broken.state))
    assert as_text(update) == as_text({"status": "failed", "error": update["error"]})
    assert world.tidied(update["error"]) == broken.error


@pytest.mark.parametrize(("clips", "crash"), [
    (None, "'NoneType' object is not iterable"), (["halving-2028"], "'str' object has no attribute 'get'"),
    ([{"slug": []}], "unhashable type: 'list'")])
def test_a_progress_of_another_shape_breaks_the_node(world: FakeShorts, clips: object, crash: str) -> None:
    world.put({**FINALIZED, "progress.json": {"phase": "5B-desilenced", "clips": clips}})
    with pytest.raises((AttributeError, TypeError)) as raised:
        call("verify_finalize", after_tighten(world))
    assert str(raised.value) == crash


# ── the whole graph ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_good_run(world: FakeShorts) -> None:
    ran = run_graph(build_tighten_graph(), tighten_state(world))
    assert ran.nodes == ["tighten", "verify_tighten", "finalize", "verify_finalize"]
    assert [start.node for start in world.starts] == ["tighten", "finalize"]
    assert as_text(ran.final) == as_text({
        **without(tighten_state(world), "status"),
        "tighten_out": {"clips_tightened": 2, "tights": TIGHTS, "log": LOG_PATH, "output_tail": TIGHTEN_SAID,
                        "total_s": 50.6},
        "finalize_out": {"dashboard": "C:\\Users\\Mike Smith\\shorts\\kaspa\\dashboard.html",
                         "progress_file": "C:\\Users\\Mike Smith\\shorts\\kaspa\\progress.json",
                         "output_tail": FINALIZE_SAID},
        "tighten": summary(world, total_s=50.6), "status": "done"})


@pytest.mark.parametrize(("says", "files", "nodes", "error"), [
    ({"tighten": (3, "boom")}, {}, ["tighten"], "tighten_clips.py --stage tighten exit code 3; output tail:\nboom"),
    ({"tighten": (0, "")}, {}, ["tighten", "verify_tighten"],
     "halving-2028: on disk but never reported by the tightener (output parsing broke?)"),
    ({"finalize": (1, "boom")}, {}, ["tighten", "verify_tighten", "finalize"],
     "tighten_clips.py --stage finalize exit code 1; output tail:\nboom"),
    ({}, {"dashboard.html": ""}, ["tighten", "verify_tighten", "finalize", "verify_finalize"], NO_PAGE),
])
def test_a_failure_ends_the_run_where_it_is(world: FakeShorts, says: dict[str, tuple[int, str]], files: dict[str, object],
                                            nodes: list[str], error: str) -> None:
    world.says.update(says)
    world.leaves["finalize"] = {**FINALIZED, **files}
    ran = run_graph(build_tighten_graph(), tighten_state(world))
    assert ran.nodes == nodes
    assert (ran.final["status"], world.tidied(ran.final["error"])) == ("failed", error)
    assert "tighten" not in ran.final


def test_a_stopped_run_goes_on_where_it_stopped(world: FakeShorts, tmp_path: Path) -> None:
    """With LangGraph's own SqliteSaver. The second half has a graph and a connection of its own."""
    world.says["finalize"] = RuntimeError("the PC went down")
    with closing(sqlite3.connect(tmp_path / "runs.sqlite", check_same_thread=False)) as connection:
        app = build_tighten_graph(checkpointer=SqliteSaver(connection))
        with pytest.raises(RuntimeError, match="the PC went down"):
            run_graph(app, tighten_state(world), "tighten-kaspa-20261224")
        kept = app.checkpointer.get({"configurable": {"thread_id": "tighten-kaspa-20261224"}})["channel_values"]
    assert kept == {**tighten_state(world), "branch:to:finalize": None,
                    "tighten_out": {"clips_tightened": 2, "tights": TIGHTS, "log": LOG_PATH, "output_tail": TIGHTEN_SAID,
                                    "total_s": 50.6}}
    world.says["finalize"] = (0, FINALIZE_SAID)
    with closing(sqlite3.connect(tmp_path / "runs.sqlite", check_same_thread=False)) as connection:
        ran = run_graph(build_tighten_graph(checkpointer=SqliteSaver(connection)), None, "tighten-kaspa-20261224")
    assert ran.nodes == ["finalize", "verify_finalize"]
    assert [start.node for start in world.starts] == ["tighten", "finalize", "finalize"]
    assert (ran.final["status"], ran.final["tighten"]) == ("done", summary(world, total_s=50.6))
