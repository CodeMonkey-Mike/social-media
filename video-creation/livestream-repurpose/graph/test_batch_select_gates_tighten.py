"""Pins four Lane 2 steps of batch_graph.py: the clip selection, the tighten plan and Mike's two review gates (Mike's
order D3-1, roadmap D3): the same before and after that code is cut into modules of its own.

Every call goes through batch_graph's own names. The `fakes` fixture runs before each test: it points every path into
pytest's temp folder, stops the clock's date, replaces the agents and the dashboard heartbeat, and puts stand-ins where
the steps import the cutter's validator, the tightener's validator and the evals record. So no agent, no ffprobe, and
the real evals/clip-verdicts.jsonl is never opened. What the gates write into a real record is pinned by
skills/clip-evals/test_clip_evals.py. A step's time ("at") and the other time stamps are the values not compared.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_batch_select_gates_tighten.py
"""
from __future__ import annotations

import json
import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from types import ModuleType
from typing import Any, Self, cast

import pytest
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

import batch_graph as bg

NAME = "kaspa LOW BPS VERTICAL"
CLIPS = {"clips": [{"clip_id": 1, "slug": "a"}, {"clip_id": 2, "slug": "b"}]}


class FixedDate(date):
    @classmethod
    def today(cls) -> Self:
        return cls(2026, 12, 23)


@dataclass
class Fakes:
    """What the stand-ins answer, and what they were asked."""
    root: Path
    answers: list[Callable[[], tuple[int, str]]] = field(default_factory=list[Callable[[], tuple[int, str]]])
    agents: list[tuple[str, str, str, str]] = field(default_factory=list[tuple[str, str, str, str]])
    beats: list[str] = field(default_factory=list[str])
    evals: list[object] = field(default_factory=list[object])           # what the evals record was given
    validated: list[object] = field(default_factory=list[object])       # what the two validators were given
    refuse: str = ""                                                    # not empty: a validator stops with this text
    fell_back: bool = False                                             # the agent ran out of Fable, finished on Opus
    evals_break: str = ""                                               # not empty: the evals record raises it
    already: int = 0                                                    # verdicts the record says it has already

    def spawn_agent(self, state: Mapping[str, object], node: str, agent: str, prompt: str, log_name: str,
                    marker: Path | None = None) -> tuple[int, str]:
        self.agents.append((node, agent, prompt, log_name))
        assert self.answers, f"no answer was planned for {agent}"
        return self.answers.pop(0)()

    def beat(self, state: object, node: str, event: str) -> None:
        self.beats.append(f"{node}: {event}")

    # ── the modules the steps import when they run ──
    def validate_plan(self, plan: object, master: str) -> float:
        self.validated.append((plan, master))
        if self.refuse:
            raise SystemExit(self.refuse)
        return 2700.4

    def dur(self, video: str) -> str:
        return f"length of {video}"

    def load_words(self, file: str) -> str:
        return f"words of {file}"

    def validate_tighten_plan(self, plan: object, clip_plan: object, master_len: object, words: object) -> None:
        self.validated.append((plan, clip_plan, master_len, words))
        if self.refuse:
            raise SystemExit(self.refuse)

    def record_fell_back(self, log: Path, offset: int, limit_re: object) -> bool:
        assert limit_re is bg.FABLE_LIMIT_RE
        self.evals.append((log, offset))
        return self.fell_back

    def stamp_selection(self, *args: object, **kwargs: object) -> str:
        self.evals.append((args, kwargs))
        if self.evals_break:
            raise RuntimeError(self.evals_break)
        return "abc123def456"

    def record_gate(self, batch: str, gate: str, plan: dict[str, Any], missed: str | None = None) -> dict[str, int]:
        self.evals.append((batch, gate, plan, missed))
        if self.evals_break:
            raise RuntimeError(self.evals_break)
        killed = [row for row in plan.get("deleted_at_gate", []) if row["gate"] == gate]
        return {"kept": len(plan.get("clips", [])), "killed": len(killed), "missed": 3, "already": self.already}


def put(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture(autouse=True)
def fakes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Fakes:
    """The made-up repo: an empty folder that batch_graph takes for the real one until the test is over."""
    fake = Fakes(tmp_path)
    swaps: dict[str, object] = {
        "REPO_ROOT": tmp_path, "BATCHES": tmp_path / "batches.json", "SHORTS": tmp_path / "shorts",
        "DATA": tmp_path / "data", "MEDIA": tmp_path / "media", "TRANSCRIPTS": tmp_path / "transcripts",
        "date": FixedDate, "_beat": fake.beat, "spawn_agent": fake.spawn_agent}
    for name, value in swaps.items():
        monkeypatch.setattr(bg, name, value)
    stand_ins: dict[str, dict[str, object]] = {
        "cut_topics": {"validate_plan": fake.validate_plan},
        "tighten_clips": {"dur": fake.dur, "load_words": fake.load_words,
                          "validate_tighten_plan": fake.validate_tighten_plan},
        "clip_evals": {"fell_back": fake.record_fell_back, "stamp_selection": fake.stamp_selection,
                       "record_gate": fake.record_gate}}
    for name, functions in stand_ins.items():
        module = ModuleType(name)
        vars(module).update(functions)
        monkeypatch.setitem(sys.modules, name, module)
    monkeypatch.setattr(sys, "path", list(sys.path))      # the steps add folders to it
    (tmp_path / "shorts" / "kaspa").mkdir(parents=True)
    return fake


def state(**extras: object) -> bg.BatchState:
    return cast(bg.BatchState, {"batch": "kaspa", "source": None, **extras})


def step(out: Mapping[str, Any], node: str) -> tuple[str, str]:
    """The status and detail of the one step a node wrote."""
    assert list(out["steps"]) == [node]
    assert list(out["steps"][node]) == ["status", "detail", "at"]
    return out["steps"][node]["status"], out["steps"][node]["detail"]


def assert_failed(out: Mapping[str, Any], node: str, error: str) -> None:
    assert (list(out), out["status"], out["error"]) == (["status", "error", "steps"], "failed", error)
    assert step(out, node) == ("failed", error)


def says(rc: int, text: str) -> Callable[[], tuple[int, str]]:
    return lambda: (rc, text)


# ── lane2_select ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_selected_plan_is_saved_checked_by_the_cutter_and_stamped(fakes: Fakes,
                                                                    capsys: pytest.CaptureFixture[str]) -> None:
    put(fakes.root / "batches.json", {"batches": [{"batch": "kaspa", "briefs": {"clips": "4 clips"}}]})
    fakes.answers = [says(0, f"```json\n{json.dumps(CLIPS)}\n```")]
    prompt = getattr(bg, "_clip_prompt")(state())
    out = bg.lane2_select(state())
    assert list(out) == ["steps"]
    assert step(out, "lane2_select") == ("ran", "2 clips planned; evals: prompt abc123def456")
    plan = fakes.root / "shorts" / "kaspa" / "clip-plan.json"
    assert capsys.readouterr().out == (
        f"[batch] persisted agent-returned JSON -> {plan}\n"
        "[batch] lane2_select: ran — 2 clips planned; evals: prompt abc123def456\n")
    assert load(plan) == CLIPS
    assert fakes.agents == [("lane2_select", "clip-strategist", prompt, "agent-clip-strategist-kaspa.log")]
    assert fakes.beats == ["lane2_select: clip-strategist selecting clips"]
    assert fakes.validated == [(CLIPS, str(fakes.root / "media" / "kaspa" / f"{NAME}.mp4"))]
    texts = fakes.root / "transcripts" / NAME
    assert fakes.evals == [
        (fakes.root / "data" / "agent-clip-strategist-kaspa.log", 0),
        (("kaspa", plan, bg.clip_prompt_template(), "4 clips",
          {"chunks": texts / f"{NAME}_chunks_90s.txt", "plain": texts / f"{NAME}_plain.txt",
           "words": texts / f"{NAME}_words.txt"}), {"master_seconds": 2700.4, "fallback_model": None})]
    # the two folders the real validator and the real evals record are imported from
    assert {str(bg.SCRIPTS), str(bg.LSR / "skills" / "clip-evals")} <= set(sys.path)


def test_a_plan_the_agent_wrote_itself_counts_and_a_fallback_to_opus_is_stamped(fakes: Fakes) -> None:
    def write_plan() -> tuple[int, str]:
        put(fakes.root / "shorts" / "kaspa" / "clip-plan.json", CLIPS)
        return 1, "written"
    log = fakes.root / "data" / "agent-clip-strategist-kaspa.log"
    log.parent.mkdir()
    log.write_bytes(b"an older run\n")
    fakes.answers, fakes.fell_back = [write_plan], True
    assert step(bg.lane2_select(state()), "lane2_select") == ("ran", "2 clips planned; evals: prompt abc123def456")
    (seen_log, offset), (args, kwargs) = cast(list[tuple[Any, Any]], fakes.evals)
    assert (seen_log, offset, args[3]) == (log, 13, None)
    assert kwargs == {"master_seconds": 2700.4, "fallback_model": bg.FABLE_FALLBACK_MODEL}


@pytest.mark.parametrize("broken", [{}, {"clips": []}, None])
def test_a_plan_on_disk_is_kept_and_one_without_clips_is_made_again(fakes: Fakes, broken: object) -> None:
    plan = fakes.root / "shorts" / "kaspa" / "clip-plan.json"
    put(plan, CLIPS)
    assert step(bg.lane2_select(state()), "lane2_select") == ("skipped", "clip-plan.json on disk")
    assert (fakes.agents, fakes.beats, fakes.validated, fakes.evals) == ([], [], [], [])
    put(plan, broken)
    fakes.answers = [says(0, json.dumps(CLIPS))]
    assert step(bg.lane2_select(state()), "lane2_select")[0] == "ran"


def test_no_plan_from_the_strategist_fails_the_selection_with_the_end_of_its_text(fakes: Fakes) -> None:
    fakes.answers = [says(7, "x" * 500 + "y" * 1000)]
    assert_failed(bg.lane2_select(state()), "lane2_select",
                  "clip-strategist exit 7; clip-plan.json missing/empty. tail:\n" + "y" * 1000)
    assert (fakes.validated, fakes.evals) == ([], [])


def test_a_plan_the_cutter_refuses_fails_the_selection_and_stays_on_disk(fakes: Fakes) -> None:
    fakes.answers, fakes.refuse = [says(0, json.dumps(CLIPS))], "clip b: no segments[]"
    assert_failed(bg.lane2_select(state()), "lane2_select", "clip-plan.json INVALID: clip b: no segments[]")
    assert fakes.evals == []
    assert load(fakes.root / "shorts" / "kaspa" / "clip-plan.json") == CLIPS


def test_a_stamp_that_cannot_be_written_never_breaks_the_selection(fakes: Fakes,
                                                                   capsys: pytest.CaptureFixture[str]) -> None:
    fakes.answers, fakes.evals_break = [says(0, json.dumps(CLIPS))], "disk full"
    assert step(bg.lane2_select(state()), "lane2_select") == (
        "ran", "2 clips planned; evals: NOT STAMPED (RuntimeError('disk full'))")
    assert ("[batch] EVALS WARNING: the prompt version / transcripts were NOT saved for kaspa: "
            "RuntimeError('disk full')\n") in capsys.readouterr().out


def test_paths_that_cannot_be_read_never_break_the_stamp(fakes: Fakes) -> None:
    put(fakes.root / "batches.json", {"batches": ["not an entry"]})
    note = getattr(bg, "_evals_selected")(state(), 1.0, fakes.root / "a.log", 0)
    assert note == "evals: NOT STAMPED (AttributeError(\"'str' object has no attribute 'get'\"))"


# ── lane2_tighten_plan ──────────────────────────────────────────────────────────────────────────────────────────────
def nine_clips(fakes: Fakes) -> list[dict[str, Any]]:
    clips = [{"clip_id": n, "slug": f"clip-{n}"} for n in range(1, 10)]
    put(fakes.root / "shorts" / "kaspa" / "clip-plan.json", {"clips": clips})
    return clips


def row(*ids: int) -> list[dict[str, Any]]:
    return [{"id": f"clip-{n}", "n": n, "removals": [], "why": "más 🚀"} for n in ids]


def test_nine_clips_go_to_the_tighten_strategist_in_groups_of_four(fakes: Fakes) -> None:
    clips = nine_clips(fakes)
    folder = fakes.root / "shorts" / "kaspa"
    parts = [folder / f"tighten-plan.part{k}.json" for k in (1, 2, 3)]

    def write_part_two() -> tuple[int, str]:
        put(parts[1], {"note": "a dict around the list", "clips": row(5, 6, 7, 8)})
        return 0, "written"
    fakes.answers = [says(0, json.dumps(row(1, 2, 3, 4))), write_part_two, says(0, f"```\n{json.dumps(row(9))}\n```")]
    prompts = [getattr(bg, "_tighten_prompt")(state(), group, part)
               for group, part in zip((clips[:4], clips[4:8], clips[8:]), parts)]
    out = bg.lane2_tighten_plan(state())
    assert list(out) == ["steps"]
    assert step(out, "lane2_tighten_plan") == ("ran", "9 clips planned from 3 part(s)")
    log = "agent-tighten-strategist-kaspa.log"
    assert fakes.agents == [("lane2_tighten_plan", "tighten-strategist", prompt, log) for prompt in prompts]
    assert fakes.beats == [f"lane2_tighten_plan: tighten-strategist group {k}/3" for k in (1, 2, 3)]
    plan = {"batch": "kaspa", "authored_by": "tighten-strategist agents via batch orchestrator 2026-12-23",
            "clips": row(1, 2, 3, 4, 5, 6, 7, 8, 9)}
    assert (folder / "tighten-plan.json").read_text(encoding="utf-8") == json.dumps(plan, indent=2, ensure_ascii=False)
    video, words = fakes.root / "media" / "kaspa" / f"{NAME}.mp4", fakes.root / "transcripts" / NAME / f"{NAME}.json"
    assert fakes.validated == [(plan, {"clips": clips}, f"length of {video}", f"words of {words}")]
    assert str(bg.SCRIPTS) in sys.path      # the folder the real validator is imported from


def test_a_part_already_on_disk_is_not_asked_for_again(fakes: Fakes) -> None:
    nine_clips(fakes)
    folder = fakes.root / "shorts" / "kaspa"
    put(folder / "tighten-plan.part1.json", row(1, 2, 3, 4))
    put(folder / "tighten-plan.part3.json", [])
    fakes.answers = [says(0, json.dumps(row(5)))]
    assert step(bg.lane2_tighten_plan(state()), "lane2_tighten_plan") == ("ran", "5 clips planned from 3 part(s)")
    assert fakes.beats == ["lane2_tighten_plan: tighten-strategist group 2/3"]
    assert [c["n"] for c in load(folder / "tighten-plan.json")["clips"]] == [1, 2, 3, 4, 5]


def test_an_agent_that_leaves_no_part_stops_the_tighten_plan(fakes: Fakes) -> None:
    nine_clips(fakes)
    fakes.answers = [says(0, json.dumps(row(1))), says(3, "x" * 500 + "y" * 800)]
    assert_failed(bg.lane2_tighten_plan(state()), "lane2_tighten_plan",
                  "tighten-strategist group 2 exit 3; tighten-plan.part2.json missing. tail:\n" + "y" * 800)
    assert len(fakes.agents) == 2           # group 3 is never asked
    names = sorted(p.name for p in (fakes.root / "shorts" / "kaspa").iterdir())
    assert names == ["clip-plan.json", "tighten-plan.part1.json"]


@pytest.mark.parametrize("part", [{"note": "no list"}, {"clips": "none"}, "words", None])
def test_a_part_that_is_not_a_list_stops_the_tighten_plan(fakes: Fakes, part: object) -> None:
    nine_clips(fakes)
    folder = fakes.root / "shorts" / "kaspa"
    for k, data in ((1, row(1)), (2, part), (3, "not reached")):
        put(folder / f"tighten-plan.part{k}.json", data)
    assert_failed(bg.lane2_tighten_plan(state()), "lane2_tighten_plan", "tighten-plan.part2.json is not a JSON list")
    assert (fakes.agents, fakes.validated, (folder / "tighten-plan.json").exists()) == ([], [], False)


def test_a_tighten_plan_the_tightener_refuses_is_not_written(fakes: Fakes) -> None:
    put(fakes.root / "shorts" / "kaspa" / "clip-plan.json", CLIPS)
    fakes.answers, fakes.refuse = [says(0, json.dumps(row(1)))], "clip-1: over the 15% ceiling"
    assert_failed(bg.lane2_tighten_plan(state()), "lane2_tighten_plan",
                  "merged tighten plan INVALID: clip-1: over the 15% ceiling")
    assert not (fakes.root / "shorts" / "kaspa" / "tighten-plan.json").exists()


@pytest.mark.parametrize("plan", [None, {}, {"clips": []}])
def test_without_a_surviving_clip_there_is_nothing_to_tighten(fakes: Fakes, plan: object) -> None:
    if plan is not None:
        put(fakes.root / "shorts" / "kaspa" / "clip-plan.json", plan)
    assert_failed(bg.lane2_tighten_plan(state()), "lane2_tighten_plan", "no surviving clips in clip-plan.json")


def test_a_tighten_plan_on_disk_is_kept(fakes: Fakes) -> None:
    (fakes.root / "shorts" / "kaspa" / "tighten-plan.json").write_text("not even read", encoding="utf-8")
    assert step(bg.lane2_tighten_plan(state()), "lane2_tighten_plan") == ("skipped", "tighten-plan.json on disk")
    assert (fakes.agents, fakes.beats) == ([], [])


def test_what_changed_on_disk_while_an_agent_worked_is_what_gets_checked(fakes: Fakes) -> None:
    folder = fakes.root / "shorts" / "kaspa"
    put(folder / "clip-plan.json", CLIPS)

    def meanwhile() -> tuple[int, str]:
        put(folder / "clip-plan.json", {"clips": [{"clip_id": 2, "slug": "b"}]})
        put(fakes.root / "batches.json", {"batches": [{"batch": "kaspa", "source_media": "moved.mp4"}]})
        return 0, json.dumps(row(2))
    fakes.answers = [meanwhile]
    assert step(bg.lane2_tighten_plan(state()), "lane2_tighten_plan") == ("ran", "1 clips planned from 1 part(s)")
    _, clip_plan, length, _ = cast(tuple[object, object, object, object], fakes.validated.pop())
    assert (clip_plan, length) == ({"clips": [{"clip_id": 2, "slug": "b"}]}, f"length of {fakes.root / 'moved.mp4'}")
    for file in (folder / "clip-plan.json", fakes.root / "batches.json"):
        file.unlink()
    fakes.answers = [meanwhile]
    assert step(bg.lane2_select(state()), "lane2_select")[0] == "ran"
    assert fakes.validated == [({"clips": [{"clip_id": 2, "slug": "b"}]}, str(fakes.root / "moved.mp4"))]


# ── the review gates ────────────────────────────────────────────────────────────────────────────────────────────────
def test_every_step_in_stub_mode_touches_nothing(fakes: Fakes) -> None:
    steps = {"lane2_select": bg.lane2_select, "gate_4b": bg.gate_4b, "lane2_tighten_plan": bg.lane2_tighten_plan,
             "gate_2nd": bg.gate_2nd}
    for node, run in steps.items():
        assert step(run(state(stub="ok", approve=["4b", "2nd"])), node) == ("stub", "")
    assert (fakes.agents, fakes.beats, fakes.evals) == ([], [], [])
    assert list((fakes.root / "shorts" / "kaspa").iterdir()) == []


def put_gate_batch(fakes: Fakes, **progress: object) -> Path:
    """A batch at a gate: three clips in its plan and in its progress.json."""
    folder = fakes.root / "shorts" / "kaspa"
    put(folder / "clip-plan.json", {"topics": ["t"], "clips": [{"clip_id": n, "slug": f"s{n}"} for n in (1, 2, 3)]})
    put(folder / "progress.json", {"clips": [{"n": n} for n in (1, 2, 3)], **progress})
    return folder


def untimed(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    assert all(r["at"] for r in rows)
    return [{k: v for k, v in r.items() if k != "at"} for r in rows]


def assert_deleted_and_approved(folder: Path, gate: str) -> None:
    """Clip 2 was deleted at `gate` and the gate is approved, in both files."""
    plan, progress = load(folder / "clip-plan.json"), load(folder / "progress.json")
    assert list(plan) == ["topics", "clips", "deleted_at_gate"]
    assert [c["clip_id"] for c in plan["clips"]] == [1, 3]
    assert untimed(plan["deleted_at_gate"]) == [
        {"gate": gate, "clip_id": 2, "slug": "s2", "clip": {"clip_id": 2, "slug": "s2"}}]
    assert progress["clips"] == [{"n": 1}, {"n": 2, "gate": f"deleted-{gate}"}, {"n": 3}]
    assert progress["gates"][gate]["approved_at"] and progress["gates"][gate]["deleted"] == [2]
    assert progress["last_updated"]


def test_an_approved_gate_is_skipped_with_its_time(fakes: Fakes) -> None:
    folder = put_gate_batch(fakes, gates={"4b": {"approved_at": "2026-12-22T10:00:00", "deleted": []}})
    before = (folder / "progress.json").read_bytes()
    out = bg.gate_4b(state(approve=["4b"], delete_4b=[1]))
    assert step(out, "gate_4b") == ("skipped", "approved 2026-12-22T10:00:00")
    assert ((folder / "progress.json").read_bytes(), fakes.evals, fakes.beats) == (before, [], [])


def test_the_2nd_gate_approved_by_flag_deletes_only_its_own_numbers(fakes: Fakes) -> None:
    folder = put_gate_batch(fakes)
    fakes.already = 2
    out = bg.gate_2nd(state(approve=["2nd"], delete_4b=[1], delete_2nd=[2, 9], missed="the rant", missed_gate="2nd"))
    assert step(out, "gate_2nd") == (
        "ran", "approved via flag; deleted [2]; evals: 2 kept, 1 killed, 3 missed (2 already on record)")
    assert_deleted_and_approved(folder, "2nd")
    assert fakes.evals == [("kaspa", "2nd", load(folder / "clip-plan.json"), "the rant")]
    assert fakes.beats == []


def test_a_miss_and_deletes_said_for_the_other_gate_are_not_used(fakes: Fakes) -> None:
    folder = put_gate_batch(fakes)
    before = (folder / "clip-plan.json").read_bytes()
    out = bg.gate_4b(state(approve=["4b", "2nd"], delete_2nd=[1], missed="the rant", missed_gate="2nd"))
    assert step(out, "gate_4b") == ("ran", "approved via flag; deleted []; evals: 3 kept, 0 killed")
    assert (folder / "clip-plan.json").read_bytes() == before
    assert fakes.evals == [("kaspa", "4b", load(folder / "clip-plan.json"), None)]


def test_a_delete_that_names_no_clip_leaves_the_plan_as_it_is(fakes: Fakes) -> None:
    folder = put_gate_batch(fakes)
    before, progress = (folder / "clip-plan.json").read_bytes(), (folder / "progress.json").read_bytes()
    assert getattr(bg, "_apply_deletes")("kaspa", "4b", []) == []
    assert (folder / "progress.json").read_bytes() == progress      # nothing to delete: not even written again
    assert getattr(bg, "_apply_deletes")("kaspa", "4b", [9]) == []
    assert (folder / "clip-plan.json").read_bytes() == before
    assert load(folder / "progress.json")["last_updated"]           # written again all the same
    (folder / "progress.json").unlink()
    assert getattr(bg, "_apply_deletes")("kaspa", "4b", [2]) == [2]
    assert getattr(bg, "_apply_deletes")("kaspa", "4b", []) == []
    assert not (folder / "progress.json").exists()                  # no file to mark: none is made


def test_an_approval_makes_a_progress_file_and_a_record_that_fails_says_how_to_repair_it(
        fakes: Fakes, capsys: pytest.CaptureFixture[str]) -> None:
    fakes.evals_break = "read only"
    assert getattr(bg, "_record_gate")("kaspa", "4b", []) == "evals: NOT RECORDED (RuntimeError('read only'))"
    assert capsys.readouterr().out == (
        "[batch] EVALS WARNING: gate 4b verdicts were NOT recorded for kaspa: RuntimeError('read only'). Repair: "
        "python video-creation/livestream-repurpose/skills/clip-evals/clip_evals.py record --batch kaspa --gate 4b\n")
    progress = load(fakes.root / "shorts" / "kaspa" / "progress.json")
    assert (list(progress), progress["gates"]["4b"]["deleted"]) == (["gates", "last_updated"], [])
    assert fakes.evals == [("kaspa", "4b", {}, None)]


def test_a_gate_with_no_approval_stops_the_run_and_goes_on_with_mikes_answer(fakes: Fakes) -> None:
    """The real interrupt, in a graph of this one node. run.py sends Mike's answer as `Command(resume=...)` too."""
    folder = put_gate_batch(fakes)
    graph = StateGraph(bg.BatchState)
    graph.add_node("gate_4b", bg.gate_4b)
    graph.add_edge(START, "gate_4b")
    graph.add_edge("gate_4b", END)
    app: Any = graph.compile(checkpointer=MemorySaver())
    config = {"configurable": {"thread_id": "t"}}
    stopped = app.invoke(state(approve=["2nd"], steps={}), config)
    assert [i.value for i in stopped["__interrupt__"]] == [{
        "gate": "4b", "batch": "kaspa", "dashboard": str(folder / "dashboard.html"),
        "resume": "python video-creation/livestream-repurpose/graph/run.py batch --batch kaspa --resume --approve 4b "
                  '[--delete N,N] [--missed "MM:SS-MM:SS what it should have found; ..." | --missed none]'}]
    assert list(stopped["__interrupt__"][0].value) == ["gate", "batch", "dashboard", "resume"]
    assert "gates" not in load(folder / "progress.json")
    assert fakes.beats == ["gate_4b: WAITING on Mike's 4b review"]
    out = app.invoke(Command(resume={"approve": "4b", "delete": ["2"], "missed": "none"}), config)
    assert step(out, "gate_4b") == ("ran", "approved on resume; deleted [2]; evals: 2 kept, 1 killed, 3 missed")
    assert_deleted_and_approved(folder, "4b")
    assert fakes.evals == [("kaspa", "4b", load(folder / "clip-plan.json"), "none")]


def test_an_answer_with_nothing_in_it_keeps_every_clip(fakes: Fakes) -> None:
    folder = put_gate_batch(fakes)
    graph = StateGraph(bg.BatchState)
    graph.add_node("gate_2nd", bg.gate_2nd)
    graph.add_edge(START, "gate_2nd")
    app: Any = graph.compile(checkpointer=MemorySaver())
    config = {"configurable": {"thread_id": "t"}}
    app.invoke(state(steps={}), config)
    out = app.invoke(Command(resume={"approve": "2nd"}), config)
    assert step(out, "gate_2nd") == ("ran", "approved on resume; deleted []; evals: 3 kept, 0 killed")
    assert [c["clip_id"] for c in load(folder / "clip-plan.json")["clips"]] == [1, 2, 3]
