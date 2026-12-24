"""Pins what the longform graph's card_pauses node bakes, while longform_graph.py is split into one module per stage (Mike's order
D3-1, roadmap D3): the pauses it finds in the video's documents (the title cards of AS-RECORDED.md, the beat pauses of EDIT-PLAN.md,
the clips of COVER-PLAN.json), the title cards Mike waived, and the commands of the two bakers with their files.

Nothing real runs, and the made-up project is in pytest's temp folder: pause_samples.py has the stand-ins.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_card_pauses_bake.py
"""
from __future__ import annotations

import json
import sys
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import longform_graph as G  # noqa: E402
from blueprint_samples import files, halted, put, step  # noqa: E402
from pause_samples import (  # noqa: E402
    ALL_FILM, BAKE_CARDS, BAKE_CLIPS, BEATS, CARDS, CARDS_FILM, CLIP_FILES, GIVE, SPINE, Outside, command, film, gate_commands,
    give_beats, give_cards, give_clips, no_heartbeat, option, settle, stand_in)
from test_music_plan_node import run_state  # noqa: E402

NODE = "card_pauses"
NO_CARDS_SIDE = "spine/ALL.e.cards.json"
NO_TROUGH = "bake_card_pauses.py failed (a boundary with no silence trough: move that card per comp-build §5, as kaspa 30bps did)"
NO_SPLICE = ("bake_clip_insert.py failed (a splice point with no silence trough, or a clip without its own audio: see above; move "
             "splice_at in COVER-PLAN.json or recapture the clip, then re-drive)")


@pytest.fixture
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Outside]:
    yield stand_in(monkeypatch, tmp_path)
    assert no_heartbeat(), "the node wrote the real dashboard heartbeat"


def card_bake(project: Path, entries: str, pause: str = "1.5") -> list[str]:
    out = project / CARDS_FILM
    return command(BAKE_CARDS, project / SPINE, "--cards", entries, "--pause", pause, "--out", out, "--json", out.with_suffix(".json"))


def clip_bake(project: Path, cards_side: str, out: str) -> list[str]:
    judge, cat = (project / name for name in CLIP_FILES)
    return command(BAKE_CLIPS, project / SPINE, "--cards-json", project / cards_side, "--out", project / out,
                   "--json", (project / out).with_suffix(".json"), "--insert", f"33.5:{judge}:CLIP-1", "--insert", f"50.0:{cat}:CLIP-2")


def baked(outside: Outside) -> str:
    """The `--cards` the node gave on a video it could bake."""
    step(G.card_pauses(run_state(outside.project)), NODE)
    assert Path(outside.commands[0][2]) == BAKE_CARDS
    return option(outside.commands[0], "--cards")


# ── the two bakers ──────────────────────────────────────────────────────────────────────────────────────────────────
def test_title_cards(outside: Outside) -> None:
    give_cards(outside.project)
    step(G.card_pauses(run_state(outside.project)), NODE)
    assert outside.commands == [card_bake(outside.project, CARDS), *gate_commands(outside.project, "19.98:1.5,45.48:1.5")]


def test_another_length_for_the_cards(outside: Outside) -> None:
    give_cards(outside.project)
    state = run_state(outside.project)
    state["card_pause"] = 2
    detail = step(G.card_pauses(state), NODE)[1]
    assert outside.commands[0] == card_bake(outside.project, CARDS, pause="2.0")
    assert detail.startswith("2 card pause(s) x 2.0s + ") and "(74.00s)" in detail


def test_beat_pauses(outside: Outside) -> None:
    """They go where the cards go."""
    give_beats(outside.project)
    step(G.card_pauses(run_state(outside.project)), NODE)
    assert outside.commands == [card_bake(outside.project, BEATS), *gate_commands(outside.project, "12.48:1.25,59.73:2.0")]


def test_clips(outside: Outside) -> None:
    """Without a card, the clip baker gets a card sidecar with no pause in it."""
    give_clips(outside.project)
    step(G.card_pauses(run_state(outside.project)), NODE)
    assert outside.commands == [clip_bake(outside.project, NO_CARDS_SIDE, CARDS_FILM), *gate_commands(outside.project, "33.48:4.0,49.98:4.0")]
    assert files(outside.project)[NO_CARDS_SIDE] == json.dumps(
        {"pauses": [], "pause_s": 1.5, "source": str(outside.project / SPINE),
         "note": "no chapter card ON; written so bake_clip_insert.py can bake the clip inserts"}, indent=2)


def test_cards_and_clips_are_two_films(outside: Outside) -> None:
    """The clips' film is one letter further. The first film stays on the disk."""
    for kind in GIVE.values():
        kind(outside.project)
    step(G.card_pauses(run_state(outside.project)), NODE)
    cards_side = CARDS_FILM.replace(".mp4", ".json")
    assert outside.commands == [
        card_bake(outside.project, f"{CARDS},{BEATS}"), clip_bake(outside.project, cards_side, ALL_FILM),
        *gate_commands(outside.project, "12.48:1.25,19.98:1.5,33.48:4.0,45.48:1.5,49.98:4.0,59.73:2.0", paused=ALL_FILM)]
    after = files(outside.project)
    assert after[CARDS_FILM] == "76.250000 with cards" and after[ALL_FILM] == "84.250000 with cards and clips"
    assert NO_CARDS_SIDE not in after


def test_beats_and_clips_without_a_card_are_the_same_film(outside: Outside) -> None:
    """As it is today: the clip baker reads the first baker's sidecar and writes over it and its film."""
    give_beats(outside.project)
    give_clips(outside.project)
    step(G.card_pauses(run_state(outside.project)), NODE)
    cards_side = CARDS_FILM.replace(".mp4", ".json")
    assert outside.commands[:2] == [card_bake(outside.project, BEATS), clip_bake(outside.project, cards_side, CARDS_FILM)]
    assert files(outside.project)[CARDS_FILM] == "81.250000 with cards and clips"
    assert ALL_FILM not in files(outside.project)


def test_a_card_bake_that_fails(outside: Outside) -> None:
    for kind in GIVE.values():
        kind(outside.project)
    outside.says["bake_card_pauses.py"] = (1, "FAIL  WHY IT DUMPED @20.0: no trough\n")
    assert halted(G.card_pauses(run_state(outside.project)), NODE) == f"{NO_TROUGH}\nFAIL  WHY IT DUMPED @20.0: no trough\n"
    assert outside.asked == ["bake_card_pauses.py"]


def test_a_clip_bake_that_fails(outside: Outside) -> None:
    give_clips(outside.project)
    outside.says["bake_clip_insert.py"] = (2, "FAIL  CLIP-1: NO audio stream\n")
    assert halted(G.card_pauses(run_state(outside.project)), NODE) == f"{NO_SPLICE}\nFAIL  CLIP-1: NO audio stream\n"
    assert outside.asked == ["bake_clip_insert.py"]
    assert NO_CARDS_SIDE in files(outside.project)


# ── the clips of the cover plan ─────────────────────────────────────────────────────────────────────────────────────
NOTHING_TO_BAKE = "nothing to bake (no card ON, no clip insert, no beat pause)"


@pytest.mark.parametrize("plan", [None, "", "{", "[]x", '{"clip_inserts": []}', '{"clip_inserts": null}', '{"beds": [1]}'])
def test_a_cover_plan_without_clips(outside: Outside, plan: str | None) -> None:
    if plan is not None:
        put(outside.project, "COVER-PLAN.json", plan)
    assert step(G.card_pauses(run_state(outside.project)), NODE)[1].startswith(NOTHING_TO_BAKE)


def test_a_clip_is_the_first_of_its_files(outside: Outside) -> None:
    """A clip without a second goes to the start, two of the same second stay in the plan's order, and a picture is no clip."""
    give_clips(outside.project, [{"id": "CLIP-2", "splice_at": 9}, {"id": "CLIP-1", "splice_at": 9.0}, {"id": 3, "splice_at": None}])
    for name in ("CLIP-1.webm", "CLIP-1-zebra.mp4", "CLIP-2.png", "CLIP-22.mp4", "3_x.mov"):
        film(outside.project, f"assets/clip-inserts/{name}", 4.0)
    step(G.card_pauses(run_state(outside.project)), NODE)
    folder = outside.project / "assets" / "clip-inserts"
    asked = [entry for entry, name in zip(outside.commands[0][1:], outside.commands[0]) if name == "--insert"]
    assert asked == [f"0.0:{folder / '3_x.mov'}:3", f"9.0:{folder / 'CLIP-2.mov'}:CLIP-2", f"9.0:{folder / 'CLIP-1-a-judge.mp4'}:CLIP-1"]


@pytest.mark.parametrize(("plan", "error"), [
    ('{"clip_inserts": ["CLIP-1"]}', AttributeError), ("[]", AttributeError), ('{"clip_inserts": 3}', TypeError),
    ('{"clip_inserts": [{"id": "CLIP-1", "splice_at": "at the start"}]}', ValueError)])
def test_a_cover_plan_that_ends_the_run(outside: Outside, plan: str, error: type[Exception]) -> None:
    put(outside.project, "COVER-PLAN.json", plan)
    with pytest.raises(error):
        G.card_pauses(run_state(outside.project))
    assert outside.asked == []


def test_the_cover_plan_is_read_before_the_edit_plan(outside: Outside) -> None:
    """Each of these ends the run."""
    put(outside.project, "COVER-PLAN.json", '{"clip_inserts": ["CLIP-1"]}')
    (outside.project / "EDIT-PLAN.md").write_bytes(b"\xff")
    with pytest.raises(AttributeError):
        G.card_pauses(run_state(outside.project))


# ── the beat pauses of the edit plan ────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("events", "entries"), [
    ("0:12.5 [BRAAM] spine pause 1 s\n", "12.5@1.0:BRAAM-1"),
    ("12:07.5\t[BRAAM] SPINE PAUSE  2.25s AT 730\n", "730.0@2.25:BRAAM-1"),
    ("2:05.5 [BRAAM] spine pause 1 s\n", "125.5@1.0:BRAAM-1"),
    ("0:12.5 [BRAAM] spine pause 1 s, at 40\n", "12.5@1.0:BRAAM-1"),                       # not `at` its second: the row's own counts
    ("0:12.5 [BRAAM] spine pause 1 s at\n\t\n  40.5 s\n", "40.5@1.0:BRAAM-1"),            # it goes on after a line of blanks
    ("0:12.5 [BRAAM] a hit\nnot a row\n  spine pause 1 s\n", "12.5@1.0:BRAAM-1"),         # a line that is no row doesn't end one
    ("0:12.5 [BRAAM] a hit\n0:20.5 [SAY] a line\n  spine pause 1 s\n0:30.5 [BRAAM] spine pause 3 s\n", "30.5@3.0:BRAAM-1"),
    ("0:09.5 [BRAAM] no pause\n0:12.5 [BRAAM] spine pause 1 s\n0:14.5 [BRAAM]\n0:20.0 [BRAAM] spine pause 2 s\n",
     "12.5@1.0:BRAAM-1,20.0@2.0:BRAAM-2"),                                                # the ones without a pause have no number
    ("0:12.5 spine pause 9 s [BRAAM] spine pause 1 s [BRAAM] spine pause 2 s\n", "12.5@1.0:BRAAM-1"),
    ("0:50.5 [BRAAM] spine pause 1 s\n0:12.5 [BRAAM] spine pause 1 s at 0\n", "50.5@1.0:BRAAM-1,0.0@1.0:BRAAM-2")])
def test_the_beat_pauses(outside: Outside, events: str, entries: str) -> None:
    give_beats(outside.project, events)
    assert baked(outside) == entries


@pytest.mark.parametrize("events", [
    "", "  spine pause 1 s [BRAAM] spine pause 2 s\n", "0:12.50 [BRAAM] spine pause 1 s\n", "0:12 [BRAAM] spine pause 1 s\n", "0:12.5\n",
    "0:12.5[BRAAM] spine pause 1 s\n", "0:12.5 [BRAAM]\n\tspine pause 1 s\n", "0:12.5 [braam] spine pause 1 s\n",
    "0:12.5 [BRAAM] spine  pause 1 s\n", "0:12.5 [BRAAM] spine pause .5 s\n", " 0:12.5 [BRAAM] spine pause 1 s\n", "0:12.5 spine pause 1 s [BRAAM]\n"])
def test_an_edit_plan_without_a_beat_pause(outside: Outside, events: str) -> None:
    give_beats(outside.project, events)
    assert step(G.card_pauses(run_state(outside.project)), NODE)[1].startswith(NOTHING_TO_BAKE)


def test_an_edit_plan_that_is_no_text(outside: Outside) -> None:
    (outside.project / "EDIT-PLAN.md").write_bytes(b"\xff")
    with pytest.raises(UnicodeDecodeError):
        G.card_pauses(run_state(outside.project))


# ── the cards Mike waived ───────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("waivers", "entries"), [
    ({"SO, WHAT NOW": {"at": 45.123, "why": "no trough"}}, "20.0:WHY IT DUMPED,45.123!:SO, WHAT NOW"),
    ({"WHY IT DUMPED": {"at": 20}, "BRAAM-1": {"at": 12.4}, "AN OLD CARD": {"at": 3}}, "20!:WHY IT DUMPED,45.5:SO, WHAT NOW"),
    ({}, CARDS), (None, CARDS)])
def test_a_waived_card_is_baked_at_its_exact_second(outside: Outside, waivers: Mapping[str, object] | None, entries: str) -> None:
    """A beat pause can't be waived."""
    settle(outside.project, {"card_cut_waivers": waivers})
    give_cards(outside.project)
    give_beats(outside.project)
    assert baked(outside) == f"{entries},{BEATS}"


@pytest.mark.parametrize(("waivers", "error", "asked"), [
    ({"WHY IT DUMPED": {}}, KeyError, []), (["WHY IT DUMPED"], TypeError, []), ({"AN OLD CARD": {}}, KeyError, ["bake_card_pauses.py"]),
    ({"AN OLD CARD": {"at": "early"}}, ValueError, ["bake_card_pauses.py"]), (["AN OLD CARD"], AttributeError, ["bake_card_pauses.py"])])
def test_a_waiver_that_ends_the_run(outside: Outside, waivers: object, error: type[Exception], asked: Sequence[str]) -> None:
    """One for a card of this video before the bake, any other after it."""
    settle(outside.project, {"card_cut_waivers": waivers})
    give_cards(outside.project)
    with pytest.raises(error):
        G.card_pauses(run_state(outside.project))
    assert outside.asked == asked


@pytest.mark.parametrize(("kind", "asked"), [("cards", []), ("beats", []), ("clips", ["bake_clip_insert.py"])])
def test_settings_that_end_the_run(outside: Outside, kind: str, asked: Sequence[str]) -> None:
    """The waivers are read before a card is baked, and once more after the last bake."""
    put(outside.project, "GRAPH-PROGRESS.json", '{"settings": ["no settings"]}')
    GIVE[kind](outside.project)
    with pytest.raises(AttributeError):
        G.card_pauses(run_state(outside.project))
    assert outside.asked == asked
