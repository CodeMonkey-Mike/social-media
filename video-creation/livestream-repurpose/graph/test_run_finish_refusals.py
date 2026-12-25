"""Pins what `run.py finish` refuses (Mike's order D3-1, roadmap D3): each refusal's words, its stream, its exit code, and
which of two faults it tells of. And when it loads the scripts with the checks. The same before and after its code is cut
into modules.

The batch is test_run_finish.py's. The checks are finish_batch.py's and clip_directives.py's own, for real.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_run_finish_refusals.py
"""
from __future__ import annotations

import importlib
import shutil
import sys
from collections.abc import Generator
from pathlib import Path
from types import ModuleType

import pytest

import run
from fake_segments import GRAPH, FakeSegments, one_state
from test_run_finish import FILLERS, GOOD_RUN, KEPT, PROBES, TOOLING, batch_to_finish

FOLDER = "<root>/repo/video-creation/shorts/kaspa"
NO_JSON = "Expecting value: line 1 column 11 (char 10)"
NO_SCOPE = ("has no applies_to; scope it or the Phase 7 handoff cannot be composed. (Do NOT widen an existing directive's "
            "applies_to to silence this.)")
RUN_TIGHTEN = "Run the tighten segment first (or --force if you mean to re-finish)."
UNSCOPED = {"four_b_verdicts": {"build_directives": [
    {"id": "look", "directive": "no b-roll"}, {"id": "end", "applies_to": [1], "directive": "hard out"},
    "captions only"]}}


@pytest.fixture(name="repo")
def made_up_repo(tmp_path: Path) -> Generator[FakeSegments]:
    with batch_to_finish(tmp_path) as repo:
        yield repo


# ── each refusal ────────────────────────────────────────────────────────────────────────────────────────────────────
def spans(slug: str, *spans: tuple[float, float]) -> dict[str, object]:
    return {"slug": slug, "spans": [{"start": a, "end": b} for a, b in spans]}


@pytest.mark.parametrize(("on_disk", "said", "code"), [
    ({"progress.json": None}, f"! FATAL: progress.json not found: {FOLDER}/progress.json (the finish stage runs on a batch "
     "the cut/tighten graphs already initialized)\n", 2),
    ({"progress.json": '{"clips": '}, f"! FATAL: progress.json unparseable: {NO_JSON}\n", 2),
    ({"progress.json": {}}, "! progress.json has no surviving clips.\n", 1),
    ({"progress.json": {"clips": []}}, "! progress.json has no surviving clips.\n", 1),
    ({"progress.json": {"clips": [{**KEPT[0], "gate": "deleted-2nd"}, {"n": 2}, {**KEPT[1], "slug": None}]}},
     "! progress.json has no surviving clips.\n", 1),
    ({"progress.json": {"clips": [{**KEPT[0], "phase": "tightened"}, KEPT[1], {"slug": "rates"}]}},
     "! clips not at the post-2nd-review frontier (phase 5B-desilenced): ['halving', 'rates']\n"
     f"! {RUN_TIGHTEN}\n", 1),
    ({"filler-plan.json": '{"clips": '}, f"! filler-plan.json is not valid JSON: {NO_JSON}\n", 1),
    ({"clip-plan.json": UNSCOPED},
     f"! build_directives 'look' {NO_SCOPE}\n! build_directives 'unscoped-3' {NO_SCOPE}\n", 1),
    ({"etf/etf-tightened.mp4": None}, "<ffprobe: the length of halving-tightened-desilenced.mp4>\n"
     f"! FATAL: etf: no tightened spine found under {FOLDER}/etf\n", 2),
    ({"filler-plan.json": {"clips": [spans("rates")]}},
     f"{PROBES}! FATAL: filler-plan.json names unknown clip 'rates' (not in progress.json)\n", 2),
    ({"filler-plan.json": {"clips": [spans("halving", (0, 2), (3, 4.5))]}},
     f"{PROBES}! FATAL: halving: plan removes 8.7% (ceiling 8%) — review the span list\n", 2),
    ({"filler-plan.json": {"clips": [spans("etf", (21, 22))]}},
     f"{PROBES}! FATAL: etf: span 21.00-22.00 outside the clip (0-21.50s)\n", 2)])
def test_a_refusal(repo: FakeSegments, on_disk: dict[str, object], said: str, code: int) -> None:
    put(repo, on_disk)
    call = repo.call("finish", "--batch", "kaspa")
    assert (call.said, call.code, call.crash) == (said, code, None)
    assert (repo.invoked, repo.data.exists(), repo.files(repo.here)) == ([], False, [])


def put(repo: FakeSegments, on_disk: dict[str, object]) -> None:
    """None: the file isn't there."""
    for name, data in on_disk.items():
        if data is None:
            (repo.shorts / name).unlink()
        else:
            repo.put_file(repo.shorts / name, data)


@pytest.mark.parametrize("options", [[], ["--batch", ""], ["--test-sandbox", "box"]])
def test_a_real_run_needs_a_batch(repo: FakeSegments, options: list[str]) -> None:
    call = repo.call("finish", *options)
    assert (call.said, call.code) == ("! --batch is required for a real run.\n", 1)
    assert repo.files(repo.here) == []                      # the sandbox isn't made either


def test_a_spine_that_can_not_be_probed(repo: FakeSegments) -> None:
    repo.lengths["halving-tightened-desilenced.mp4"] = OSError("no ffprobe")
    call = repo.call("finish", "--batch", "kaspa")
    assert (call.said, call.code) == ("<ffprobe: the length of halving-tightened-desilenced.mp4>\n"
                                      "! halving: cannot probe the tightened spine\n", 1)      # etf isn't probed any more
    assert repo.invoked == []


def test_a_batch_that_is_all_there_but_the_phases_goes_through_with_force(repo: FakeSegments) -> None:
    put(repo, {"progress.json": {"clips": [{**clip, "phase": "tightened"} for clip in KEPT]}})
    assert repo.call("finish", "--batch", "kaspa").code == 1
    assert repo.call("finish", "--batch", "kaspa", "--force").said == GOOD_RUN


# ── the build directives ────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("plan", [
    {}, {"four_b_verdicts": "prose of an older batch"}, {"four_b_verdicts": {"build_directives": []}},
    {"four_b_verdicts": {"build_directives": [{"id": "look", "applies_to": "all"}, {"applies_to": [1, 4]}]}}])
def test_a_clip_plan_whose_directives_are_scoped(repo: FakeSegments, plan: object) -> None:
    put(repo, {"clip-plan.json": plan})
    call = repo.call("finish", "--batch", "kaspa")
    assert (call.said, call.code) == (GOOD_RUN, 0)


@pytest.mark.parametrize(("plan", "code", "crash"), [
    ('{"clips": ', None, "JSONDecodeError"), ("[]", None, "AttributeError"),
    ({"four_b_verdicts": {"build_directives": [7]}}, "build_directives[0] is neither a string nor an object: int", "NoneType")])
def test_a_clip_plan_clip_directives_can_not_read(repo: FakeSegments, plan: object, code: object, crash: str) -> None:
    put(repo, {"clip-plan.json": plan})
    call = repo.call("finish", "--batch", "kaspa")
    assert (call.said, call.code, type(call.crash).__name__) == ("", code, crash)
    assert repo.invoked == []


# ── which of two faults it tells of ─────────────────────────────────────────────────────────────────────────────────
Fault = tuple[dict[str, object], str]
AT_NO_PHASE: Fault = ({"progress.json": {"clips": [{"n": 1, "slug": "halving", "phase": "cut"}]}},
                      "! clips not at the post-2nd-review frontier (phase 5B-desilenced): ['halving']\n")
BROKEN_FILLERS: Fault = ({"filler-plan.json": "{"}, "! filler-plan.json is not valid JSON: ")
NOT_SCOPED: Fault = ({"clip-plan.json": UNSCOPED}, "! build_directives 'look' has no applies_to")
NO_SPINE: Fault = ({"halving/halving-tightened-desilenced.mp4": None, "halving/halving-tightened.mp4": None},
                   "! FATAL: halving: no tightened spine found")
UNKNOWN_CLIP: Fault = ({"filler-plan.json": {"clips": [spans("rates")]}},
                       f"{PROBES}! FATAL: filler-plan.json names unknown clip")


@pytest.mark.parametrize(("first", "second"), [
    (AT_NO_PHASE, BROKEN_FILLERS), (BROKEN_FILLERS, NOT_SCOPED), (NOT_SCOPED, NO_SPINE), (NO_SPINE, UNKNOWN_CLIP),
    (AT_NO_PHASE, NOT_SCOPED), (BROKEN_FILLERS, NO_SPINE), (NOT_SCOPED, UNKNOWN_CLIP)])
def test_the_first_fault_is_told(repo: FakeSegments, first: Fault, second: Fault) -> None:
    put(repo, second[0])
    assert repo.call("finish", "--batch", "kaspa").said.startswith(second[1])
    put(repo, first[0])
    assert repo.call("finish", "--batch", "kaspa").said.startswith(first[1])


def test_a_clip_with_no_length_is_told_before_the_next_one_with_no_spine(repo: FakeSegments) -> None:
    """Clip by clip: found and measured, then the next."""
    put(repo, NO_SPINE[0])
    repo.lengths["etf-tightened.mp4"] = b"no number"
    put(repo, {"progress.json": {"clips": [KEPT[1], KEPT[0]]}})
    call = repo.call("finish", "--batch", "kaspa")
    assert (call.said, call.code) == (
        "<ffprobe: the length of etf-tightened.mp4>\n! etf: cannot probe the tightened spine\n", 1)


# ── a progress file nobody would write ──────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("progress", "crash"), [
    ("[]", AttributeError), ({"clips": None}, TypeError), ({"clips": ["halving"]}, AttributeError),
    ({"clips": [{**KEPT[0], "slug": 7}]}, TypeError)])
def test_a_progress_file_of_another_shape_breaks_before_the_graph(repo: FakeSegments, progress: object,
                                                                  crash: type[Exception]) -> None:
    put(repo, {"progress.json": progress})
    call = repo.call("finish", "--batch", "kaspa")
    assert (call.said, type(call.crash)) == ("", crash)
    assert (repo.invoked, repo.data.exists()) == ([], False)


# ── when the scripts are loaded ─────────────────────────────────────────────────────────────────────────────────────
def test_run_py_comes_without_the_scripts(monkeypatch: pytest.MonkeyPatch) -> None:
    """`run.py status` never loads them: run.py and every module beside it, loaded anew, doesn't."""
    scripts = {"finish_batch", "clip_directives"}
    monkeypatch.setattr(sys, "path", [*sys.path])
    for name, module in [*sys.modules.items()]:
        if name in scripts or Path(vars(module).get("__file__") or "").parent == GRAPH:
            monkeypatch.delitem(sys.modules, name)
    anew = importlib.import_module("run")
    assert anew is not run
    assert not sys.modules.keys() & scripts


@pytest.mark.parametrize("options", [["--help"], ["--stub", "ok"], []])
def test_its_script_is_loaded_before_it_reads_its_options(repo: FakeSegments, monkeypatch: pytest.MonkeyPatch,
                                                          options: list[str]) -> None:
    monkeypatch.setitem(sys.modules, "finish_batch", ModuleType("finish_batch"))        # one without the checks
    call = repo.call("finish", *options)
    assert (call.said, type(call.crash)) == ("", ImportError)
    assert sys.path[0] == str(GRAPH.parent / "scripts")


def test_the_directives_are_read_by_the_repos_own_script(repo: FakeSegments, monkeypatch: pytest.MonkeyPatch) -> None:
    """Loaded in every real run, also without a clip plan, once the filler plan has been read."""
    folder = repo.repo / "video-creation" / "shorts" / "_tooling"
    folder.mkdir()
    shutil.copyfile(TOOLING / "clip_directives.py", folder / "clip_directives.py")
    with (folder / "clip_directives.py").open("a", encoding="utf-8") as script:
        script.write("\nprint('<clip_directives.py loaded>')\n")
    monkeypatch.delitem(sys.modules, "clip_directives", raising=False)
    try:
        put(repo, {"filler-plan.json": "{"})
        assert "loaded" not in repo.call("finish", "--batch", "kaspa").said
        put(repo, {"filler-plan.json": FILLERS})
        assert repo.call("finish", "--batch", "kaspa").said == "<clip_directives.py loaded>\n" + GOOD_RUN
        assert sys.path[0] == str(folder)
    finally:
        sys.modules.pop("clip_directives", None)


def test_the_checks_are_the_scripts_own(repo: FakeSegments, monkeypatch: pytest.MonkeyPatch) -> None:
    """What the subcommand asks finish_batch.py and clip_directives.py, and with what."""
    asked: list[object] = []

    def load_progress(folder: object) -> dict[str, object]:
        asked.append(["load_progress", folder])
        return {"clips": KEPT}

    def resolve_spine(folder: object, clip: dict[str, object]) -> str:
        asked.append(["resolve_spine", folder, clip])
        return f"spine of {clip['slug']}"

    def dur(spine: object) -> float:
        asked.append(["dur", spine])
        return 1.23456

    def validate_filler_plan(plan: object, clips: object, lengths: dict[str, float]) -> dict[str, dict[str, object]]:
        asked.append(["validate_filler_plan", plan, clips, lengths])
        return {slug: {"base_s": length, "removed_s": 0.98765, "spans": "abc"} for slug, length in lengths.items()}

    def validate_directives(plan: object) -> list[object]:
        asked.append(["validate_directives", plan])
        return []
    finish_batch, clip_directives = ModuleType("finish_batch"), ModuleType("clip_directives")
    vars(finish_batch).update(load_progress=load_progress, resolve_spine=resolve_spine, dur=dur,
                              validate_filler_plan=validate_filler_plan)
    vars(clip_directives).update(validate_directives=validate_directives)
    monkeypatch.setitem(sys.modules, "finish_batch", finish_batch)
    monkeypatch.setitem(sys.modules, "clip_directives", clip_directives)
    put(repo, {"clip-plan.json": UNSCOPED})
    assert repo.call("finish", "--batch", "kaspa").said == GOOD_RUN.replace(PROBES, "").replace("| 1 with", "| 2 with")
    assert asked == [
        ["load_progress", repo.shorts], ["validate_directives", str(repo.shorts / "clip-plan.json")],
        ["resolve_spine", repo.shorts, KEPT[0]], ["dur", "spine of halving"],
        ["resolve_spine", repo.shorts, KEPT[1]], ["dur", "spine of etf"],
        ["validate_filler_plan", FILLERS, KEPT, {"halving": 1.23456, "etf": 1.23456}]]
    assert one_state(repo)["expected"] == [
        {"n": 1, "slug": "halving", "base_s": 1.235, "removed_s": 0.988, "n_spans": 3},
        {"n": 4, "slug": "etf", "base_s": 1.235, "removed_s": 0.988, "n_spans": 3}]
