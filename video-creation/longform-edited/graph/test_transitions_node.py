"""Pins what the longform graph's transitions node does around its agent and its checks, while longform_graph.py is split into
one module per stage (Mike's order D3-1, roadmap D3): when it sends the transition-strategist and when it takes the plan on the
disk, what counts as an answer, the ids that get their prefix, the three programs after the checks, what it prints, and each
sentence it halts a video with. The prompt is pinned in test_transition_prompt.py, and what the node says of a bad plan in
test_transition_plan_check.py and test_face_style_check.py.

Nothing real runs, and the made-up project is in pytest's temp folder: transition_samples.py has the stand-ins.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_transitions_node.py
"""
from __future__ import annotations

import json
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402
from blueprint_samples import SPINE, Outside, files, halted, no_heartbeat, put, step  # noqa: E402
from cover_plan_samples import Changes, changed  # noqa: E402
from test_music_plan_node import run_state  # noqa: E402
from transition_samples import (  # noqa: E402
    LIBRARY_READ, MEASURED, PLAN, PROGRAMS, SAYS, STRATEGIST, WRITTEN, clean, commands, put_transitions, run, stand_in)

CHECKED = [LIBRARY_READ, *PROGRAMS]
NO_PLAN = "transition-strategist returned no usable TRANSITION-PLAN.json (rc {})"
REPEATS = ("TRANSITION-PLAN.json repeats the previous video's card / melt / spin look (see the USAGE FAIL lines above): pick another "
           "(--redo transitions), or record Mike's waiver as `usage_waivers` in the plan")
FAILS_ITS_LINT = "TRANSITIONS.md fails lint_transitions.py (see FAIL lines above)"
LINT_IN_FULL = ("\nlint_transitions — blueprint-video\n" + "-" * 64 + "\n"   # all it prints: its title, its remarks, its result
                "  warn  lib:blocks-max is a FAMILY shorthand in prose (fine); the per-cut rows must carry exact ids\n" + "-" * 64 + "\n"
                "TRANSITIONS-LINT PASS rows=11 fails=0 warns=1\n")


@pytest.fixture
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Outside]:
    yield stand_in(monkeypatch, tmp_path)
    assert no_heartbeat(), "the node wrote the real dashboard heartbeat"


def laid_out(plan: object) -> str:
    """The plan as C.write_json_atomic writes it."""
    return json.dumps(plan, indent=2, ensure_ascii=False)


# ── when the strategist is sent ─────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("stub", ["ok", "fail"])
def test_a_stub_reads_nothing(tmp_path: Path, outside: Outside, stub: str) -> None:
    update = G.transitions({"project": "no-video", "project_dir": str(tmp_path / "no-video"), "stub": stub, "until": ""})
    assert step(update, "transitions") == ("stub", "")
    assert outside.asked == []


def test_the_strategist_writes_the_plan(outside: Outside) -> None:
    outside.agent_writes = {PLAN: json.dumps(clean())}
    assert step(G.transitions(run_state(outside.project)), "transitions") == WRITTEN
    assert outside.asked == [MEASURED, STRATEGIST, *CHECKED]
    assert outside.commands == commands(outside.project)
    assert files(outside.project) == {SPINE: "", PLAN: json.dumps(clean())}   # the node itself writes nothing


def test_a_plan_on_the_disk_needs_no_strategist(outside: Outside) -> None:
    """The spine is measured all the same."""
    put(outside.project, PLAN, json.dumps(clean()))
    before = files(outside.project)
    state = run_state(outside.project, "edit_plan", "music_plan")   # other nodes' --redo
    assert step(G.transitions(state), "transitions") == WRITTEN
    assert outside.asked == [MEASURED, *CHECKED]
    assert outside.commands == commands(outside.project)
    assert files(outside.project) == before


def test_redo_sends_the_strategist_and_has_the_document_written_over(outside: Outside) -> None:
    put_transitions(outside.project, clean())
    new = changed(clean(), {"consistency_check": "the new one"})
    outside.agent_writes = {PLAN: json.dumps(new)}
    assert step(G.transitions(run_state(outside.project, "transitions")), "transitions") == WRITTEN
    assert outside.asked == [MEASURED, STRATEGIST, *CHECKED]
    assert outside.commands == commands(outside.project, render=["--force"])
    assert files(outside.project)[PLAN] == json.dumps(new)


def test_a_redo_of_a_missing_plan_is_a_redo_too(outside: Outside) -> None:
    outside.agent_writes = {PLAN: json.dumps(clean())}
    assert step(G.transitions(run_state(outside.project, "transitions")), "transitions") == WRITTEN
    assert outside.commands == commands(outside.project, render=["--force"])


def test_the_scope_of_the_run(outside: Outside) -> None:
    put(outside.project, "spine/CH1-CH3.e.enhanced.mp4")
    put_transitions(outside.project, clean())
    assert step(G.transitions(run_state(outside.project, scope="CH1-CH3")), "transitions") == WRITTEN
    assert outside.asked == ["length of spine/CH1-CH3.e.enhanced.mp4", *CHECKED]


def test_a_run_without_a_scope(outside: Outside) -> None:
    put_transitions(outside.project, clean())
    assert step(G.transitions({"project": "blueprint-video", "project_dir": str(outside.project), "stub": "", "until": ""}),
                "transitions") == WRITTEN
    assert outside.asked == [MEASURED, *CHECKED]


# ── what counts as an answer ────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("answer", ["{}", "Here it is:\n```json\n{}\n```\nI could not save it.", "The plan is {} and that is it."])
def test_a_plan_only_in_the_strategists_text(outside: Outside, capsys: pytest.CaptureFixture[str], answer: str) -> None:
    outside.agent_answer = (1, answer.replace("{}", json.dumps(clean())))   # its exit code doesn't count
    assert step(G.transitions(run_state(outside.project)), "transitions") == WRITTEN
    assert outside.asked == [MEASURED, STRATEGIST, *CHECKED]
    assert files(outside.project) == {SPINE: "", PLAN: laid_out(clean())}
    assert capsys.readouterr().out.startswith(f"[longform] persisted agent-returned JSON -> {outside.project / PLAN}\n")


@pytest.mark.parametrize(("writes", "answer", "said"), [
    (None, (3, "I could not do it"), "\nI could not do it"), (None, (0, ""), ""), (None, (1, '{"transitions": []}'), '\n{"transitions": []}'),
    ("not JSON", (0, "saved"), "\nsaved"), ("[]", (0, ""), ""), ('{"transitions": null}', (0, ""), ""),
    (None, (0, "x" * 2000), "\n" + "x" * 1500)])
def test_no_usable_answer(outside: Outside, writes: str | None, answer: tuple[int, str], said: str) -> None:
    outside.agent_writes = {} if writes is None else {PLAN: writes}
    outside.agent_answer = answer
    assert halted(G.transitions(run_state(outside.project)), "transitions") == NO_PLAN.format(answer[0]) + said
    assert outside.asked == [MEASURED, STRATEGIST]
    assert files(outside.project).get(PLAN) == writes


def test_a_redo_with_a_strategist_that_writes_nothing_goes_on_with_the_old_plan(outside: Outside) -> None:
    """As it is today: the node can't tell an old plan from a new one."""
    put_transitions(outside.project, clean())
    outside.agent_answer = (1, json.dumps(changed(clean(), {"consistency_check": "the new one"})))
    assert step(G.transitions(run_state(outside.project, "transitions")), "transitions") == WRITTEN
    assert files(outside.project)[PLAN] == laid_out(clean())


@pytest.mark.parametrize(("text", "why"), [
    ("", "Expecting value: line 1 column 1 (char 0)"), ('{"transitions": [}', "Expecting value: line 1 column 18 (char 17)")])
def test_a_plan_on_the_disk_that_is_no_json(outside: Outside, text: str, why: str) -> None:
    put(outside.project, PLAN, text)
    assert halted(G.transitions(run_state(outside.project)), "transitions") == f"TRANSITION-PLAN.json invalid JSON: {why}"
    assert outside.asked == [MEASURED]


def test_a_plan_that_is_no_utf8(outside: Outside) -> None:
    (outside.project / PLAN).write_bytes(b"\xff")
    assert halted(G.transitions(run_state(outside.project)), "transitions") == (
        "TRANSITION-PLAN.json invalid JSON: 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte")


def test_a_plan_another_program_has_locked(outside: Outside, monkeypatch: pytest.MonkeyPatch) -> None:
    """The file is there, and Windows lets nobody read it."""
    put_transitions(outside.project, clean())
    plan, really_read = outside.project / PLAN, Path.read_text

    def read_text(path: Path, *args: Any, **options: Any) -> str:
        if path == plan:
            raise PermissionError(13, "Permission denied", str(path))
        return really_read(path, *args, **options)

    monkeypatch.setattr(Path, "read_text", read_text)
    assert halted(G.transitions(run_state(outside.project)), "transitions") == (
        f"TRANSITION-PLAN.json invalid JSON: [Errno 13] Permission denied: {str(plan)!r}")
    assert outside.asked == [MEASURED]


# ── the ids that get their prefix ───────────────────────────────────────────────────────────────────────────────────
BARE: Changes = {"transitions/0/id": "cube", "transitions/0/source": "rmn", "transitions/2/id": "blocks-max-2",
                 "transitions/2/source": " LIB ", "transitions/9/id": "fade", "transitions/9/source": "hand"}


def test_a_bare_id_gets_its_source_and_the_file_is_written_again(outside: Outside) -> None:
    put(outside.project, PLAN, json.dumps(changed(clean(), BARE)))
    assert step(G.transitions(run_state(outside.project)), "transitions") == WRITTEN
    whole = {**BARE, "transitions/0/id": "rmn:cube", "transitions/2/id": "lib:blocks-max-2", "transitions/9/id": "hand:fade"}
    assert files(outside.project) == {SPINE: "", PLAN: laid_out(changed(clean(), whole))}


@pytest.mark.parametrize("changes", [
    {}, {"transitions/0/source": "lib"}, {"transitions/9/id": "rmn:fade", "transitions/9/source": "hand"},   # it has one: the row's id counts
    {"card_pick/source": "rmn", "a note": "→ é"},
    {"transitions/2/id": "lib:blocks-max-2", "transitions/2/source": "lib"},   # the strategist gives both, as its schema has it
    {"transitions/9/id": "hand:fade", "transitions/9/source": "hand"}])
def test_a_plan_whose_ids_have_theirs_is_left_alone(outside: Outside, changes: Changes) -> None:
    text = json.dumps(changed(clean(), changes))
    put(outside.project, PLAN, text)
    assert step(G.transitions(run_state(outside.project)), "transitions") == WRITTEN
    assert files(outside.project)[PLAN] == text


@pytest.mark.parametrize(("tid", "source", "said"), [
    ("fade", "remotion", "'fade'"), ("fade", None, "'fade'"), ("", "hand", "''"), ("Hand:fade", "", "'Hand:fade'")])
def test_an_id_nobody_knows_the_source_of(outside: Outside, tid: str, source: object, said: str) -> None:
    text = json.dumps(changed(clean(), {"transitions/9/id": tid, "transitions/9/source": source}))
    put(outside.project, PLAN, text)
    assert halted(G.transitions(run_state(outside.project)), "transitions") == (
        f"TRANSITION-PLAN.json failed verification: row at 68.50s has no source prefix on its id: {said} (fix the plan and re-drive; "
        "--redo transitions re-runs the strategist)")
    assert files(outside.project)[PLAN] == text


def test_the_prefixes_are_written_when_the_plan_is_refused_too(outside: Outside) -> None:
    plan = changed(clean(), {"transitions/0/id": 3, "transitions/0/source": "lib", "transitions/9/tc": 99})
    assert halted(run(outside, plan), "transitions").startswith(
        "TRANSITION-PLAN.json failed verification: row at 10.00s: lib:3 does not resolve in the transition library (")
    assert json.loads(files(outside.project)[PLAN])["transitions"][0]["id"] == "lib:3"


# ── the three programs ──────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("answer", [
    (1, "FAIL  the melt look again\nUSAGE-LINT FAIL what=transitions fails=1 warns=0\n"), (0, "USAGE-LINT FAIL what=transitions fails=1 warns=0\n"),
    (1, SAYS["usage_ledger.py"][1]), (0, "nothing to say\n"), (0, "")])
def test_a_plan_that_repeats_the_video_before(outside: Outside, answer: tuple[int, str]) -> None:
    """What the check printed is not in the halt: it only stands above it."""
    outside.says["usage_ledger.py"] = answer
    assert halted(run(outside, clean()), "transitions") == REPEATS
    assert outside.asked == [MEASURED, *CHECKED[:2]]


@pytest.mark.parametrize("answer", [(2, "FATAL: no chapters\n"), (1, ""), (-15, "PROGRESS 40%\n")])   # the last was stopped
def test_a_document_that_isnt_written(outside: Outside, answer: tuple[int, str]) -> None:
    outside.says["render_transitions.py"] = answer
    said = f"\n{answer[1]}" if answer[1] else ""
    assert halted(run(outside, clean()), "transitions") == "render_transitions.py failed" + said
    assert outside.asked == [MEASURED, *CHECKED[:3]]


@pytest.mark.parametrize("answer", [
    (1, "  FAIL  no card row\nTRANSITIONS-LINT FAIL rows=11 fails=1 warns=0\n"), (0, "TRANSITIONS-LINT FAIL rows=11 fails=1 warns=0\n"),
    (1, SAYS["lint_transitions.py"][1]), (0, "nothing to say\n"), (0, ""), (0, " TRANSITIONS-LINT PASS rows=11 fails=0 warns=0\n"),
    (0, "TRANSITIONS-LINT PASS\n"), (-15, SAYS["lint_transitions.py"][1])])
def test_a_document_that_fails_its_lint(outside: Outside, answer: tuple[int, str]) -> None:
    """Exit code 0 without the result line fails it too."""
    outside.says["lint_transitions.py"] = answer
    said = f"\n{answer[1]}" if answer[1] else ""
    assert halted(run(outside, clean()), "transitions") == FAILS_ITS_LINT + said
    assert outside.asked == [MEASURED, *CHECKED]


def test_a_document_that_passes_its_lint(outside: Outside) -> None:
    """The result is not the first line the lint prints."""
    outside.says["lint_transitions.py"] = (0, LINT_IN_FULL)
    assert step(run(outside, clean()), "transitions") == WRITTEN


def test_what_the_programs_say_goes_into_the_step(outside: Outside) -> None:
    """The first result line of the lint counts, whatever number of rows the plan has."""
    outside.says["usage_ledger.py"] = (0, "USAGE-LINT PASS what=transitions fails=2 warns=3\n")
    outside.says["lint_transitions.py"] = (0, "".join(f"TRANSITIONS-LINT PASS rows={n} fails=0 warns=0\n" for n in (7, 8)))
    assert step(run(outside, clean()), "transitions") == (
        "ran", "TRANSITION-PLAN.json ok (7 scene changes), variety PASS (2 fails, 3 warns), TRANSITIONS.md rendered, lint PASS")


# ── what is printed ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_what_the_node_prints(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    """What the programs say as they say it, then the step."""
    run(outside, clean())
    programs = "".join(SAYS[name][1] for name in PROGRAMS)
    assert capsys.readouterr().out == f"{programs}[longform] transitions: ran — {WRITTEN[1]}\n"


def test_what_the_node_prints_when_it_halts(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    outside.says["usage_ledger.py"] = (1, "FAIL  cube again\n")
    run(outside, clean())
    assert capsys.readouterr().out == (f"FAIL  cube again\n[longform] transitions: FAILED — {REPEATS}\n"
                                       f"[longform] transitions: failed — {REPEATS}\n")


def test_the_steps_before_stay(outside: Outside) -> None:
    put_transitions(outside.project, clean())
    state = run_state(outside.project)
    state["steps"] = {"edit_plan": {"status": "ran", "detail": "", "at": "2026-12-24T08:00:00"}}
    assert list(G.transitions(state).get("steps", {})) == ["edit_plan", "transitions"]
    assert C.STAGE_OF["transitions"] == 3
