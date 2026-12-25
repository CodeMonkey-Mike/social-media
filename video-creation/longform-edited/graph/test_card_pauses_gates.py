"""Pins how the longform graph's card_pauses node judges a baked spine, while longform_graph.py is split into one module per stage
(Mike's order D3-1, roadmap D3): what each gate is asked, in which order, what it halts the video with, the pauses Mike waived, and
how long the paused spine must be.

Nothing real runs, and the made-up project is in pytest's temp folder: pause_samples.py has the stand-ins.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_card_pauses_gates.py
"""
from __future__ import annotations

import json
import sys
from collections.abc import Iterator, Sequence
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402
from blueprint_samples import files, halted, put, step  # noqa: E402
from pause_samples import (  # noqa: E402
    BUILD_SPINE, CARDS_FILM, GATES, SPINE, Outside, film, gate_commands, give_cards, no_heartbeat, option, pause, settle, stand_in)
from test_music_plan_node import run_state  # noqa: E402

NODE = "card_pauses"
IN_SPEECH = "lint-pause-silence.py FAILED on the snapped insert points (see above)"
WRONG_SPEED = "paused spine fps != 30 (check_spine_fps.py)"
SPLIT_WORD = ("a chapter card splits a word or sits after the voice (check_card_words.py): set that chapter's AS-RECORDED header start "
              "to the first word's TRUE onset (RMS, not Whisper) and re-drive with --redo card_pauses")
ONE_CARD = [pause(20.0, 1.5, card="WHY IT DUMPED")]


@pytest.fixture
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Outside]:
    """A video with cards that has a paused spine from before."""
    fake = stand_in(monkeypatch, tmp_path)
    give_cards(fake.project)
    judged(fake.project, ONE_CARD, 71.5)
    yield fake
    assert no_heartbeat(), "the node wrote the real dashboard heartbeat"


def judged(project: Path, pauses: object, seconds: float, **more: object) -> None:
    """The paused spine that is judged, and its sidecar."""
    film(project, CARDS_FILM, seconds)
    sidecar = {"pauses": pauses, "pause_s": 1.5, "source": str(project / SPINE), **more}
    put(project, CARDS_FILM.replace(".mp4", ".json"), json.dumps(sidecar))


def points(outside: Outside) -> str:
    """What the silence lint was asked about."""
    assert outside.asked[0] == "lint-pause-silence.py"
    return option(outside.commands[0], "--inserts")


# ── the four gates ──────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_gates_in_order(outside: Outside) -> None:
    assert step(G.card_pauses(run_state(outside.project)), NODE)[0] == "ran"
    assert outside.asked == GATES
    assert outside.commands == gate_commands(outside.project, "20.0:1.5")


@pytest.mark.parametrize(("gate", "why", "asked"), [
    ("lint-pause-silence.py", IN_SPEECH, GATES[:1]), ("check_spine_fps.py", WRONG_SPEED, GATES[:2]),
    ("check_card_words.py", SPLIT_WORD, GATES)])
@pytest.mark.parametrize("answer", [(1, "FAIL  at 20.0\n"), (2, "")])
def test_a_gate_that_refuses(outside: Outside, gate: str, why: str, asked: Sequence[str], answer: tuple[int, str]) -> None:
    """It ends the look, what it printed is in the halt, and the build gets nothing."""
    outside.says[gate] = answer
    said = f"\n{answer[1]}" if answer[1] else ""
    assert halted(G.card_pauses(run_state(outside.project)), NODE) == why + said
    assert outside.asked == asked
    assert BUILD_SPINE not in files(outside.project)
    assert not C.manual_done(outside.project, NODE)


@pytest.mark.parametrize("seconds", [71.36, 71.64])
def test_a_length_that_is_near_enough(outside: Outside, seconds: float) -> None:
    judged(outside.project, ONE_CARD, seconds)
    assert step(G.card_pauses(run_state(outside.project)), NODE)[1].startswith(
        f"2 card pause(s) x 1.5s + 0 beat pause(s) + 0 clip insert(s) baked -> ALL.e.paused.mp4 ({seconds:.2f}s)")


@pytest.mark.parametrize(("seconds", "said"), [(71.34, "71.340"), (71.66, "71.660")])
def test_another_length(outside: Outside, seconds: float, said: str) -> None:
    judged(outside.project, ONE_CARD, seconds)
    assert halted(G.card_pauses(run_state(outside.project)), NODE) == f"paused spine is {said}s, expected 71.500s"
    assert outside.asked == GATES[:4]
    assert BUILD_SPINE not in files(outside.project)


def test_a_spine_ffprobe_cant_measure(outside: Outside) -> None:
    put(outside.project, SPINE)
    assert halted(G.card_pauses(run_state(outside.project)), NODE) == "paused spine is 71.500s, expected 1.500s"


def test_a_paused_spine_ffprobe_cant_measure(outside: Outside) -> None:
    put(outside.project, CARDS_FILM)
    assert halted(G.card_pauses(run_state(outside.project)), NODE) == "paused spine is 0.000s, expected 71.500s"


@pytest.mark.parametrize(("pauses", "pause_s", "expected"), [
    ([{"at": 20.0, "dur": 0}, {"at": 45.0, "dur": 2}], 3, "75.000"), ([{"at": 20.0, "dur": None}], 0, "72.500"),
    ([{"at": 20.0, "dur": "4"}], 3, "74.000"), ([], 3, "70.000"), (None, 3, "70.000")])
def test_the_length_of_each_pause(outside: Outside, pauses: object, pause_s: float, expected: str) -> None:
    """Its own, or the sidecar's, or the one of this run."""
    judged(outside.project, pauses, 1.0, pause_s=pause_s)
    state = run_state(outside.project)
    state["card_pause"] = 2.5
    assert halted(G.card_pauses(state), NODE) == f"paused spine is 1.000s, expected {expected}s"


# ── the source of the sidecar ───────────────────────────────────────────────────────────────────────────────────────
def test_the_source_the_sidecar_names_is_judged(outside: Outside) -> None:
    """It has the name of the final spine, but it may be in another folder."""
    other = outside.project / "before" / "ALL.d.desilenced.mp4"
    film(other.parent, other.name, 80.0)
    judged(outside.project, ONE_CARD, 81.5, source=str(other))
    assert step(G.card_pauses(run_state(outside.project)), NODE)[0] == "ran"
    assert outside.commands == gate_commands(outside.project, "20.0:1.5", spine="before/ALL.d.desilenced.mp4")
    assert outside.asked[2:4] == ["length of before/ALL.d.desilenced.mp4", f"length of {CARDS_FILM}"]


def test_a_baker_that_names_no_source(outside: Outside) -> None:
    """The final spine is judged."""
    outside.does["bake_card_pauses.py"] = lambda _cmd: judged(outside.project, ONE_CARD, 71.5, source=None)
    assert step(G.card_pauses(run_state(outside.project, NODE)), NODE)[0] == "ran"
    assert outside.commands[1:] == gate_commands(outside.project, "20.0:1.5")


def test_a_baker_that_leaves_no_sidecar(outside: Outside) -> None:
    (outside.project / CARDS_FILM).with_suffix(".json").unlink()
    outside.does.clear()
    with pytest.raises(FileNotFoundError):
        G.card_pauses(run_state(outside.project))
    assert outside.asked == ["bake_card_pauses.py"]


@pytest.mark.parametrize(("pauses", "error"), [
    ([{"dur": 1.5}], KeyError), ([{"at": 20.0}], KeyError), ([{"at": "early", "dur": 1.5}], ValueError), ("20.0", TypeError)])
def test_a_sidecar_that_ends_the_run(outside: Outside, pauses: object, error: type[Exception]) -> None:
    outside.does["bake_card_pauses.py"] = lambda _cmd: judged(outside.project, pauses, 71.5)
    with pytest.raises(error):
        G.card_pauses(run_state(outside.project, NODE))
    assert outside.asked == ["bake_card_pauses.py"]


# ── the cards Mike waived ───────────────────────────────────────────────────────────────────────────────────────────
WAIVERS = {"SO, WHAT NOW": {"at": 45.1234, "why": "he accepted the cut"}, "OLD": {"at": "12.0"}, "NOT HERE": {"at": 3, "why": "gone"}}


def test_a_waived_pause_is_printed_and_not_judged_for_silence(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    """The seconds are compared at three decimals. Its length counts all the same, and so do the other gates."""
    settle(outside.project, {"card_cut_waivers": WAIVERS})
    judged(outside.project, [{"at": 12, "dur": 1}, {"at": 20.0, "dur": 1.5}, {"at": 45.12303, "dur": 1.5}, {"at": "45.124", "dur": 1}], 75.0)
    assert step(G.card_pauses(run_state(outside.project)), NODE)[0] == "ran"
    assert points(outside) == "20.0:1.5,45.124:1"
    assert outside.asked == GATES
    assert capsys.readouterr().out.startswith(
        "  WAIVED  card OLD at 12: \n  WAIVED  card SO, WHAT NOW at 45.12303: he accepted the cut\nPAUSE-SILENCE PASS\n")


def test_when_every_pause_is_waived(outside: Outside) -> None:
    """The lint runs with nothing to look at."""
    settle(outside.project, {"card_cut_waivers": {"WHY IT DUMPED": {"at": 20}}})
    assert step(G.card_pauses(run_state(outside.project)), NODE)[0] == "ran"
    assert outside.commands == gate_commands(outside.project, "")


def test_the_waived_ones_are_printed_before_a_row_ends_the_run(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    settle(outside.project, {"card_cut_waivers": {"WHY IT DUMPED": {"at": 20, "why": "yes"}}})
    judged(outside.project, [{"at": 20.0}, {"dur": 1.5}], 71.5)
    with pytest.raises(KeyError, match="at"):
        G.card_pauses(run_state(outside.project))
    assert capsys.readouterr().out == "  WAIVED  card WHY IT DUMPED at 20.0: yes\n"
