"""Pins `clip_evals.py replay` step by step (order D3-1): an old batch's transcript goes to the clip-strategist under the
prompt as it is now, and its picks are scored. The prompt is held letter for letter, and so are the saved replay, every
message and every exit code.

No agent runs: a stand-in takes batch_graph's place (fake_strategist.py). Everything is in a temp folder (fake_evals.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/skills/clip-evals/test_clip_evals_replay.py
"""
from __future__ import annotations

import ast
import io
import json
import sys
from collections.abc import Callable, Generator
from functools import partial
from pathlib import Path
from typing import Any

import pytest

import clip_evals as ce
from fake_evals import FakeEvals, clip, command, fake_evals, set_prompt_files
from fake_record import RECORD, put_record, verdict
from fake_strategist import FakeGraph, fake_strategist

PARTS = {          # what `git hash-object` gives for the made-up agent file below, and the sha1 of INSTRUCTION
    "agent": "46fbf398b42fe4b8ca0735f7bc8e932e750219a9", "topic_finding": None, "template": "f14d62d6337ba92cc5b002062986e9074c7b0bb4"}
VERSION = "df526c96396d"         # the first 12 of the sha1 of "agent=...|template=...|topic_finding=None"
Run = Callable[..., tuple[int, str, str]]
PLAN = {"clips": [clip(1, "one-again", (2, 58)), clip(2, "ü", (105, 158), (2030, 2050))]}
META = {"v": 1, "master_seconds": 3600.4, "last_word_seconds": 3500.6, "brief": "3 clips"}
NOTE = (
    "\n\nREPLAY FOR EVALUATION, NOT A PRODUCTION RUN. Nothing will be cut from this plan. The vertical master is NOT on "
    "disk: {}. Do not run ffmpeg, ffprobe or cut_topics.py. Work ONLY from the three transcript files listed above, and "
    "from nothing else about this batch: do not open any earlier plan for it, and do not read anything else under "
    "`video-creation/livestream-repurpose/evals/` (that folder holds the answer key). Write ONLY the plan file named "
    "above, in the same schema, then finish.")


@pytest.fixture(autouse=True)
def evals(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[FakeEvals]:
    with fake_evals(monkeypatch, tmp_path) as made_up:
        agent = made_up.put("repo/agent.md", "---\nmodel: fable\neffort: max\n---\n")
        set_prompt_files(monkeypatch, agent, {"agent": agent, "topic_finding": tmp_path / "gone.md"})
        put_record(made_up, RECORD)
        made_up.put("evals/transcripts/demo/chunks_90s.txt", "[00:01.00] hi\n")
        made_up.put("evals/transcripts/demo/meta.json", json.dumps(META))
        yield made_up


@pytest.fixture(autouse=True)
def graph(evals: FakeEvals, monkeypatch: pytest.MonkeyPatch) -> FakeGraph:
    """The stand-in. Unless a test says otherwise its agent writes PLAN into the file it is given."""
    made_up = fake_strategist(monkeypatch, evals.root / "logs")
    made_up.writes = json.dumps(PLAN)
    return made_up


@pytest.fixture
def run(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> Run:
    return partial(command, monkeypatch, capsys, "replay", "--batch")


def saved(evals: FakeEvals, n: int = 1) -> str:
    return f"evals/replays/demo--{VERSION}--r{n}.json"


def prompt_sent(graph: FakeGraph) -> str:
    [(_, _, _, prompt, _)] = [c for c in graph.calls if isinstance(c, tuple) and len(c) == 5]
    return prompt


# ── a replay that works ─────────────────────────────────────────────────────────────────────────────────────────────
def test_a_replay_asks_saves_and_scores(run: Run, evals: FakeEvals, graph: FakeGraph) -> None:
    name = f"demo--{VERSION}--r1.json"
    assert run("demo") == (0, (
        f"[clip-evals] replaying demo under prompt {VERSION} -> {name}\n"
        f"\n{name}: 2 picks | 1 match a kept clip | 1 re-pick a killed clip | 0 find a recorded miss | 0 have no verdict\n"
        "    56.0s  one-again                                      matches kept clip 1 (one)\n"
        "    73.0s  ü                                              re-picks KILLED clip 2 (two)\n"
        "\nfull table: python video-creation/livestream-repurpose/skills/clip-evals/clip_evals.py score\n"), "")
    kept = evals.root / "evals" / "transcripts" / "demo"
    prompt = (f"PICK CLIPS OF demo FROM {kept / 'chunks_90s.txt'} AND {kept / 'plain.txt'} AND {kept / 'words.txt'}, "
              f"MASTER NOT ON DISK (evaluation replay), INTO {evals.root / 'evals' / 'replays' / name}, BRIEF 3 clips"
              + NOTE.format("it is 3600 s long, so no segment may end after that"))
    assert graph.calls == [
        ({"batch": "demo", "no_heartbeat": True}, "evals_replay", "clip-strategist", prompt,
         "agent-clip-strategist-replay-demo.log"),
        ("persist", "", name, "clips")]
    info = {"prompt_version": VERSION, "prompt_parts": PARTS, "model": "fable/max"}
    assert evals.text(saved(evals)) == json.dumps(
        {"v": 1, "batch": "demo", **info, "brief": "3 clips", "replayed_at": "tick 1", "plan": PLAN},
        indent=2, ensure_ascii=False)
    assert evals.watch.files() == {saved(evals), saved(evals) + ".tmp"}


def test_the_plan_the_agent_only_said_is_saved_too(run: Run, evals: FakeEvals, graph: FakeGraph) -> None:
    graph.writes, graph.says = None, (1, json.dumps(PLAN))
    code, printed, said = run("demo")
    assert (code, said) == (0, "") and "2 picks" in printed
    assert graph.calls[1] == ("persist", json.dumps(PLAN), f"demo--{VERSION}--r1.json", "clips")
    assert json.loads(evals.text(saved(evals)))["plan"] == PLAN


def test_a_replay_is_dated_when_its_agent_is_done(
        run: Run, evals: FakeEvals, graph: FakeGraph, monkeypatch: pytest.MonkeyPatch) -> None:
    spawn = graph.spawn_agent

    def take_a_second(*args: Any) -> tuple[int, str]:
        ce.now_iso()
        return spawn(*args)
    monkeypatch.setattr(graph, "spawn_agent", take_a_second)
    assert run("demo")[0] == 0
    assert json.loads(evals.text(saved(evals)))["replayed_at"] == "tick 2"


def test_a_gate_approved_while_the_agent_runs_counts(
        run: Run, evals: FakeEvals, graph: FakeGraph, monkeypatch: pytest.MonkeyPatch) -> None:
    spawn = graph.spawn_agent
    graph.writes = json.dumps({"clips": [clip(1, "new", (1500, 1560))]})

    def approve_meanwhile(*args: Any) -> tuple[int, str]:
        put_record(evals, [*RECORD, verdict("demo", 9, "4b", "kept", None, slug="meanwhile", segments=[[1500, 1560]])])
        return spawn(*args)
    monkeypatch.setattr(graph, "spawn_agent", approve_meanwhile)
    assert run("demo")[1].splitlines()[3] == (
        "    60.0s  new                                            matches kept clip 9 (meanwhile)")


def test_a_pick_with_a_long_name_and_one_without_any(run: Run, graph: FakeGraph) -> None:
    graph.writes = json.dumps({"clips": [
        clip(1, "one-and-some-of-two-with-a-name-longer-than-its-column", (0, 50), (100, 115)), {"segments": [[1500, 1510]]}]})
    assert run("demo")[1].splitlines()[3:5] == [
        "    65.0s  one-and-some-of-two-with-a-name-longer-than-it matches kept clip 1 (one); also reuses 15 s of killed "
        "clip 2", "    10.0s  None                                           no verdict on record (new territory)"]


def test_a_replay_is_numbered_by_the_files_of_its_prompt_version(run: Run, evals: FakeEvals) -> None:
    for name in (f"demo--{VERSION}--r1.invalid.json", f"demo--{VERSION}--r7.json", "demo--other--r1.json",
                 f"demo-two--{VERSION}--r1.json", f"demo--{VERSION}--r1.txt"):
        evals.put(f"evals/replays/{name}", "{}")
    assert f"-> demo--{VERSION}--r3.json\n" in run("demo")[1]
    assert f"-> demo--{VERSION}--r4.json\n" in run("demo")[1]


@pytest.mark.parametrize(("args", "meta", "asked", "kept"), [
    ((), "3 clips", "3 clips", "3 clips"), (("--brief", "one"), "3 clips", "one", "one"),
    (("--brief", ""), "3 clips", "none", ""), ((), None, "none", None), ((), "", "none", "")])
def test_the_brief_is_the_batchs_own_unless_another_is_given(
        args: tuple[str, ...], meta: str | None, asked: str, kept: str | None, run: Run, evals: FakeEvals,
        graph: FakeGraph) -> None:
    evals.put("evals/transcripts/demo/meta.json", json.dumps({**META, "brief": meta}))
    assert run("demo", *args)[0] == 0
    assert f", BRIEF {asked}\n\nREPLAY FOR EVALUATION" in prompt_sent(graph)
    assert json.loads(evals.text(saved(evals)))["brief"] == kept


ENDS = clip(9, "ends", (0, 2130.5))


@pytest.mark.parametrize(("meta", "words", "limit"), [
    ({"master_seconds": 2130, "last_word_seconds": 9}, "it is 2130 s long, so no segment may end after that", None),
    ({"master_seconds": 2129.9, "last_word_seconds": 9}, "it is 2130 s long, so no segment may end after that", 2130),
    ({"master_seconds": None, "last_word_seconds": 2100.5},
     "the last word is spoken at 2100 s, so no segment may end after that", None),
    ({"master_seconds": 0, "last_word_seconds": 2100.4},
     "the last word is spoken at 2100 s, so no segment may end after that", 2130),
    ({}, "no segment may end after the last word of the transcript", None),
    (None, "no segment may end after the last word of the transcript", None),       # no meta.json at all
])
def test_the_length_of_the_recording_in_the_prompt_and_as_the_limit(
        meta: dict[str, object] | None, words: str, limit: int | None, run: Run, evals: FakeEvals, graph: FakeGraph) -> None:
    (evals.root / "evals/transcripts/demo/meta.json").unlink()
    if meta is not None:
        evals.put("evals/transcripts/demo/meta.json", json.dumps(meta))
    graph.writes = json.dumps({"clips": [ENDS]})
    code, _, said = run("demo")
    assert prompt_sent(graph).endswith(", BRIEF none" + NOTE.format(words))
    assert (code, said) == ((0, "") if limit is None else (1, (
        f"replay plan INVALID (clip 'ends' ends after the recording ({limit}s)); kept as "
        f"demo--{VERSION}--r1.invalid.json, not scored\n")))


@pytest.mark.parametrize(("before", "added", "model"), [
    ("", "", "fable/max"), ("", "a Fable limit was hit\n", "opus (Fable fallback)"),
    ("Fable limit of an earlier run ü\n", "fine\n", "fable/max"),
    ("Fable limit\n", "Fable limit\n", "opus (Fable fallback)")])
def test_a_run_that_fell_back_is_saved_under_the_other_model(
        before: str, added: str, model: str, run: Run, evals: FakeEvals, graph: FakeGraph) -> None:
    if before:
        evals.put("logs/agent-clip-strategist-replay-demo.log", before)
    graph.logs = added
    assert run("demo")[0] == 0
    assert json.loads(evals.text(saved(evals)))["model"] == model


# ── a replay that does not ──────────────────────────────────────────────────────────────────────────────────────────
def test_without_a_saved_transcript_nothing_is_made(run: Run, evals: FakeEvals, graph: FakeGraph) -> None:
    evals.put("evals/transcripts/half/plain.txt", "x")
    for batch in ("gone", "half"):
        path = evals.root / "evals" / "transcripts" / batch / "chunks_90s.txt"
        assert run(batch) == (1, "", f"no saved transcript for {batch} ({path}); it cannot be replayed\n")
    assert graph.calls == [] and evals.watch.files() == set() and not (evals.root / "evals/replays").exists()
    assert str(ce.LSR / "graph") != sys.path[0]


def test_an_agent_that_gives_no_plan(run: Run, evals: FakeEvals, graph: FakeGraph) -> None:
    graph.writes, graph.says = None, (3, "a" * 500 + "ü" * 799 + "z")
    assert run("demo") == (
        1, f"[clip-evals] replaying demo under prompt {VERSION} -> demo--{VERSION}--r1.json\n",
        "replay failed: clip-strategist exit 3 and no plan was written. tail:\n" + "ü" * 799 + "z\n")
    assert evals.watch.files() == set() and list((evals.root / "evals/replays").iterdir()) == []


def test_a_plan_that_cannot_be_used_is_kept_aside_and_not_scored(run: Run, evals: FakeEvals, graph: FakeGraph) -> None:
    graph.writes = '{"clips": [{"slug": "x"}]}'
    assert run("demo") == (
        1, f"[clip-evals] replaying demo under prompt {VERSION} -> demo--{VERSION}--r1.json\n",
        f"replay plan INVALID (clip 'x' has a missing or bad segment); kept as demo--{VERSION}--r1.invalid.json, "
        "not scored\n")
    aside = f"evals/replays/demo--{VERSION}--r1.invalid.json"
    assert evals.text(aside) == graph.writes and not (evals.root / saved(evals)).exists()
    assert f"-> demo--{VERSION}--r2.json\n" in run("demo")[1], "a plan kept aside takes up its number"


NO_CLIPS, BAD = "the plan has no clips[]", "clip 'x' has a missing or bad segment"


@pytest.mark.parametrize(("plan", "limit", "problem"), [
    (None, None, NO_CLIPS), ([PLAN], None, NO_CLIPS), ({}, None, NO_CLIPS), ({"clips": []}, None, NO_CLIPS),
    ({"clips": {"a": 1}}, None, NO_CLIPS), ({"clips": [{"slug": "x", "segments": []}]}, None, BAD),
    ({"clips": [{"slug": "x", "segments": [[0, 5], [7, 6]]}]}, None, BAD),
    ({"clips": [{}]}, None, "clip None has a missing or bad segment"),
    ({"clips": [clip(1, "ok", (0, 5)), clip(2, "x", (0, 5), (7, 100.02), (8, 9))]}, 100.0,
     "clip 'x' ends after the recording (100s)"),
    ({"clips": [clip(1, "x", (0, 100))]}, 100.0, None), ({"clips": [clip(1, "x", (0, 1e6))]}, 0, None), (PLAN, None, None)])
def test_what_makes_a_plan_unusable(plan: object, limit: float | None, problem: str | None) -> None:
    assert ce.check_replay_plan(plan, limit) == problem


@pytest.mark.parametrize(("meta", "error", "folder"), [
    ("not json", ValueError, False), ("[1]", AttributeError, True), ('{"master_seconds": "60"}', TypeError, True)])
def test_a_malformed_meta_breaks_the_replay_before_the_agent_starts(
        meta: str, error: type[Exception], folder: bool, run: Run, evals: FakeEvals, graph: FakeGraph) -> None:
    evals.put("evals/transcripts/demo/meta.json", meta)
    with pytest.raises(error):
        run("demo")
    assert graph.calls == [] and (evals.root / "evals/replays").is_dir() is folder


def test_a_record_that_cannot_be_scored_breaks_after_the_replay_was_saved(run: Run, evals: FakeEvals) -> None:
    evals.put("evals/clip-verdicts.jsonl", '{"type": "verdict"}\n')
    with pytest.raises(KeyError, match="batch"):
        run("demo")
    assert json.loads(evals.text(saved(evals)))["replayed_at"] == "tick 1"


# ── where batch_graph comes in ──────────────────────────────────────────────────────────────────────────────────────
def test_the_message_is_out_before_the_agent_starts(
        graph: FakeGraph, monkeypatch: pytest.MonkeyPatch, evals: FakeEvals) -> None:
    """An agent runs for minutes: a message that waits in a buffer would come after it."""
    out: list[str] = []
    seen: list[str] = []
    printed = io.StringIO()
    monkeypatch.setattr(printed, "flush", lambda: out.append(printed.getvalue()))
    monkeypatch.setattr(sys, "stdout", printed)
    monkeypatch.setattr(sys, "argv", ["clip_evals.py", "replay", "--batch", "demo"])
    spawn = graph.spawn_agent

    def look_first(*args: Any) -> tuple[int, str]:
        seen.extend(out)
        return spawn(*args)
    monkeypatch.setattr(graph, "spawn_agent", look_first)
    assert ce.main() == 0
    assert seen == [f"[clip-evals] replaying demo under prompt {VERSION} -> demo--{VERSION}--r1.json\n"]
    assert not evals.watch.refused


def test_only_a_replay_loads_batch_graph(monkeypatch: pytest.MonkeyPatch, evals: FakeEvals, run: Run) -> None:
    """The gates, the scores and the dashboard run without it. None in sys.modules makes its import fail."""
    before = [*sys.path]
    monkeypatch.setitem(sys.modules, "batch_graph", None)
    ce.dashboard_data()
    for args in (["score"], ["list"], ["missed", "--batch", "demo", "none"], ["why", "--batch", "demo", "2: x"]):
        monkeypatch.setattr(sys, "argv", ["clip_evals.py", *args])
        assert ce.main() == 0
    assert sys.path == before
    with pytest.raises(ImportError):
        run("demo")
    assert sys.path == [str(ce.LSR / "graph"), *before] and not (evals.root / "evals/replays").exists()


def test_no_file_beside_clip_evals_imports_batch_graph_at_its_top() -> None:
    folder = Path(__file__).resolve().parent
    for path in folder.glob("*.py"):
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else (
                [node.module] if isinstance(node, ast.ImportFrom) else [])
            assert "batch_graph" not in names, f"{path.name}:{node.lineno}"
