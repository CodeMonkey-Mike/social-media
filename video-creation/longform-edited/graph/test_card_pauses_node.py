"""Pins what the longform graph's card_pauses node does around its bakers and its gates, while longform_graph.py is split into one
module per stage (Mike's order D3-1, roadmap D3): a video with nothing to pause, what halts it before anything runs, the paused
spine on the disk that is used again, the copy for the build, what it prints, and the detail of its step.

What goes into a bake is pinned in test_card_pauses_bake.py, and what judges the baked spine in test_card_pauses_gates.py.

Nothing real runs, and the made-up project is in pytest's temp folder: pause_samples.py has the stand-ins.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_card_pauses_node.py
"""
from __future__ import annotations

import json
import sys
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any, cast

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402
from blueprint_samples import files, halted, put, step  # noqa: E402
from pause_samples import (  # noqa: E402
    ALL_FILM, BUILD_SPINE, CARDS_FILM, CHECK_FPS, CLIPS, GATES, GIVE, SAYS, SECONDS, SPINE, Outside, Sidecar, command, film, gate_commands,
    give_beats, give_cards, give_clips, no_heartbeat, pause, settle, stand_in)
from test_music_plan_node import run_state  # noqa: E402

NODE = "card_pauses"
NOTHING = ("ran", "nothing to bake (no card ON, no clip insert, no beat pause): ALL.e.paused.mp4 = ALL.d.desilenced.mp4 (70.00s), "
                  "copied to assets/spine.mp4")
TWO_CARDS = ("ran", "2 card pause(s) x 1.5s + 0 beat pause(s) + 0 clip insert(s) baked -> ALL.e.paused.mp4 (73.00s), gate PASS, "
                    "copied to assets/spine.mp4")
IDENTITY = [CHECK_FPS.name]
CARDS_SIDE, ALL_SIDE = "spine/ALL.e.paused.json", "spine/ALL.f.paused.json"


@pytest.fixture
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Outside]:
    yield stand_in(monkeypatch, tmp_path)
    assert no_heartbeat(), "the node wrote the real dashboard heartbeat"


def names(project: Path) -> list[str]:
    """The project's files but the inputs of a test."""
    return sorted(name for name in files(project) if name.startswith(("spine/", "assets/spine", "GRAPH")))


# ── before anything runs ────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("stub", ["ok", "fail"])
def test_a_stub_reads_nothing(tmp_path: Path, outside: Outside, stub: str) -> None:
    update = G.card_pauses({"project": "no-video", "project_dir": str(tmp_path / "no-video"), "stub": stub, "until": ""})
    assert step(update, NODE) == ("stub", "")
    assert outside.asked == []


@pytest.mark.parametrize("headers", ["", '### CH2 - THE DUMP (20.00-45.50) · card ON "" · Bed B\n'])
def test_no_final_spine(outside: Outside, headers: str) -> None:
    """It is named first, when a title is missing too. A paused spine is no final spine."""
    (outside.project / SPINE).rename(outside.project / CARDS_FILM)
    give_cards(outside.project, headers)
    assert halted(G.card_pauses(run_state(outside.project)), NODE) == "final spine missing"


def test_the_headers_are_read_without_a_spine_too(outside: Outside) -> None:
    (outside.project / SPINE).unlink()
    (outside.project / "AS-RECORDED.md").write_bytes(b"\xff")
    with pytest.raises(UnicodeDecodeError):
        G.card_pauses(run_state(outside.project))


def test_cards_without_a_title(outside: Outside) -> None:
    give_cards(outside.project, '### CH2 - THE DUMP (20.00-45.50) · card ON “WHY” · Bed B\n### CH3 - THE END (45.5-70.0) · card ON\n')
    assert halted(G.card_pauses(run_state(outside.project)), NODE) == (
        'card ON without a title in straight quotes (write card ON "THE TITLE") in AS-RECORDED.md: CH2, CH3')
    assert outside.asked == []


def test_a_card_pause_that_is_no_number(outside: Outside) -> None:
    """It ends the run before the cover plan is read: this one would raise something else."""
    put(outside.project, "COVER-PLAN.json", '{"clip_inserts": ["no row"]}')
    state = cast(G.LongformState, {**run_state(outside.project), "card_pause": "long"})
    with pytest.raises(ValueError, match="could not convert string to float: 'long'"):
        G.card_pauses(state)


def test_a_clip_that_is_not_there(outside: Outside) -> None:
    """The halt comes before anything is baked, and names every one."""
    give_cards(outside.project)
    give_clips(outside.project, [*CLIPS, {"id": "CLIP-7", "splice_at": 9}, {"splice_at": 60}])
    assert halted(G.card_pauses(run_state(outside.project)), NODE) == (
        "clip insert file(s) missing in assets/clip-inserts/: CLIP-7, None (the assets node captures them with "
        "capture_clip_insert.py; re-drive from assets)")
    assert outside.asked == []
    assert names(outside.project) == [SPINE]


# ── nothing to pause ────────────────────────────────────────────────────────────────────────────────────────────────
def identity(project: Path, pause_s: float = 1.5, length: float = 70.0) -> str:
    """The sidecar of a spine without a pause, as C.write_json_atomic lays it out."""
    return json.dumps({
        "pauses": [], "pause_s": pause_s, "source": str(project / SPINE), "output": str(project / CARDS_FILM),
        "output_duration_s": length, "fps": 30.0,
        "note": "no card ON, no clip insert, no beat pause: an identity copy of the final spine, so sh(t) = t"}, indent=2)


def test_nothing_to_pause(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    """The final spine under the next letter, and only one of the gates."""
    project = outside.project
    assert step(G.card_pauses(run_state(project)), NODE) == NOTHING
    assert outside.asked == [f"length of {CARDS_FILM}", *IDENTITY]
    assert outside.commands == [command(CHECK_FPS, project / CARDS_FILM, "30")]
    after = files(project)
    assert after[CARDS_FILM] == after[BUILD_SPINE] == after[SPINE]
    assert after[CARDS_SIDE] == identity(project)
    assert names(project) == ["GRAPH-PROGRESS.json", BUILD_SPINE, SPINE, CARDS_SIDE, CARDS_FILM]
    assert C.manual_done(project, NODE)
    assert capsys.readouterr().out == f"SPINE-FPS PASS\n[longform] card_pauses: ran — {NOTHING[1]}\n"


def test_what_lies_there_of_the_same_size_is_kept(outside: Outside) -> None:
    """The sidecar is written every time, with what ffprobe says of the kept film."""
    project = outside.project
    for name, seconds in ((CARDS_FILM, 71.23456), (BUILD_SPINE, 60.0)):
        film(project, name, seconds)
    put(project, CARDS_SIDE, "old")
    state = run_state(project)
    state["card_pause"] = 2
    assert step(G.card_pauses(state), NODE)[1] == NOTHING[1].replace("70.00s", "71.23s")
    after = files(project)
    assert after[CARDS_FILM].startswith("71.23456") and after[BUILD_SPINE].startswith("60.0")
    assert after[CARDS_SIDE] == identity(project, pause_s=2.0, length=71.235)


def test_what_lies_there_of_another_size_is_replaced(outside: Outside) -> None:
    for name in (CARDS_FILM, BUILD_SPINE):
        film(outside.project, name, 60.0, "an older one")
    assert step(G.card_pauses(run_state(outside.project)), NODE) == NOTHING
    after = files(outside.project)
    assert after[CARDS_FILM] == after[BUILD_SPINE] == after[SPINE]


def test_a_film_ffprobe_cant_measure(outside: Outside) -> None:
    put(outside.project, SPINE)
    assert step(G.card_pauses(run_state(outside.project)), NODE)[1] == NOTHING[1].replace("70.00s", "0.00s")
    assert files(outside.project)[CARDS_SIDE] == identity(outside.project, length=0.0)


def test_nothing_to_pause_at_another_speed(outside: Outside) -> None:
    """The paused spine and its sidecar are left, but nothing for the build."""
    outside.says[CHECK_FPS.name] = (1, "SPINE-FPS FAIL 29.97\n")
    assert halted(G.card_pauses(run_state(outside.project)), NODE) == (
        "paused spine fps != 30 (check_spine_fps.py)\nSPINE-FPS FAIL 29.97\n")
    assert names(outside.project) == [SPINE, CARDS_SIDE, CARDS_FILM]


@pytest.mark.parametrize(("spine", "scope", "paused"), [
    ("ALL.c.desilenced", "ALL", "ALL.d.paused"), ("ALL.e.enhanced", "ALL", "ALL.f.paused"), ("CH1-CH3.g.cut", "CH1-CH3", "CH1-CH3.h.paused"),
    ("CH1+CH3.d.desilenced", "CH1+CH3", "CH1+CH3.e.paused"),
    ("ALL.~.desilenced", "ALL", "ALL.g.paused")])   # a spine without a letter of its own: g
def test_the_paused_spine_has_the_next_letter(outside: Outside, spine: str, scope: str, paused: str) -> None:
    (outside.project / SPINE).rename(outside.project / f"spine/{spine}.mp4")
    assert step(G.card_pauses(run_state(outside.project, scope=scope)), NODE)[0] == "ran"
    assert f"spine/{paused}.mp4" in files(outside.project)


def test_a_run_without_a_scope(outside: Outside) -> None:
    assert step(G.card_pauses({"project": "pause-video", "project_dir": str(outside.project), "stub": "", "until": ""}), NODE) == NOTHING


# ── a bake ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_bake(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    give_cards(outside.project)
    assert step(G.card_pauses(run_state(outside.project)), NODE) == TWO_CARDS
    assert outside.asked == ["bake_card_pauses.py", *GATES]
    after = files(outside.project)
    assert after[BUILD_SPINE] == after[CARDS_FILM] == "73.000000 with cards"
    assert names(outside.project) == ["GRAPH-PROGRESS.json", BUILD_SPINE, SPINE, CARDS_SIDE, CARDS_FILM]
    assert C.prog(outside.project)["manual_done"][NODE]["note"] == ""
    printed = "".join(SAYS[name][1] for name in outside.asked if name in SAYS)
    assert capsys.readouterr().out == f"{printed}[longform] card_pauses: ran — {TWO_CARDS[1]}\n"


@pytest.mark.parametrize(("given", "detail"), [
    (("cards", "beats", "clips"), "2 card pause(s) x 1.5s + 2 beat pause(s) + 2 clip insert(s) baked -> ALL.f.paused.mp4 (84.25s)"),
    (("beats",), "0 card pause(s) x 1.5s + 2 beat pause(s) + 0 clip insert(s) baked -> ALL.e.paused.mp4 (73.25s)"),
    (("clips",), "0 card pause(s) x 1.5s + 0 beat pause(s) + 2 clip insert(s) baked -> ALL.e.paused.mp4 (78.00s)")])
def test_the_detail_counts_each_kind(outside: Outside, given: tuple[str, ...], detail: str) -> None:
    for kind in given:
        GIVE[kind](outside.project)
    assert step(G.card_pauses(run_state(outside.project)), NODE) == ("ran", f"{detail}, gate PASS, copied to assets/spine.mp4")


def test_the_detail_counts_the_cards_of_the_plan_and_the_others_of_the_sidecar(outside: Outside) -> None:
    """As it is today: a reused spine's cards are not looked at."""
    give_cards(outside.project)
    settled(outside.project, [pause(30.0, 2.0, card="AN OLDER ONE")], seconds=72.0)
    assert step(G.card_pauses(run_state(outside.project)), NODE)[1] == TWO_CARDS[1].replace("73.00s", "72.00s")
    assert "bake_card_pauses.py" not in outside.asked


@pytest.mark.parametrize(("seconds", "note", "copied"), [(73.0, "WITH CARDS", False), (73.0, "a longer note", True)])
def test_the_copy_for_the_build(outside: Outside, seconds: float, note: str, copied: bool) -> None:
    """One of the same size is taken for the same film."""
    give_cards(outside.project)
    film(outside.project, BUILD_SPINE, seconds, note)
    assert step(G.card_pauses(run_state(outside.project)), NODE) == TWO_CARDS
    assert files(outside.project)[BUILD_SPINE] == ("73.000000 with cards" if copied else f"73.000000 {note}")


@pytest.mark.parametrize("given", [(), ("cards",)])
def test_a_progress_file_that_ends_the_run(outside: Outside, given: tuple[str, ...]) -> None:
    """The build has its copy by then."""
    put(outside.project, "GRAPH-PROGRESS.json", '{"manual_done": [1]}')
    for kind in given:
        GIVE[kind](outside.project)
    with pytest.raises(TypeError):
        G.card_pauses(run_state(outside.project))
    assert files(outside.project)[BUILD_SPINE] == files(outside.project)[CARDS_FILM]


# ── the paused spine on the disk ────────────────────────────────────────────────────────────────────────────────────
def settled(project: Path, pauses: object, paused: str = CARDS_FILM, seconds: float = SECONDS, **more: object) -> None:
    """A paused spine from an earlier run and its sidecar."""
    film(project, paused, seconds, "from before")
    sidecar = {"pauses": pauses, "pause_s": 1.5, "source": str(project / SPINE), **more}
    put(project, paused.replace(".mp4", ".json"), json.dumps(sidecar))


OLD_BEATS = [pause(12.4, 1.25, beat="BRAAM-1"), pause(59.7, 2.0, beat="BRAAM-2")]
OLD_CLIPS = [pause(33.4, 4.0, clip="C:/a.mp4", label="CLIP-1"), pause(49.9, 4.0, clip="C:/b.mp4", label="CLIP-2")]


def test_a_paused_spine_that_still_fits_is_used_again(outside: Outside) -> None:
    """The highest letter of them, whatever this bake's name would be. It is judged all the same."""
    project = outside.project
    give_beats(project)
    give_clips(project)
    settled(project, [])
    settled(project, [*reversed(OLD_CLIPS), *reversed(OLD_BEATS)], paused="spine/ALL.k.paused.mp4", seconds=81.25)
    detail = "0 card pause(s) x 1.5s + 2 beat pause(s) + 2 clip insert(s) baked -> ALL.k.paused.mp4 (81.25s), gate PASS, copied to assets/spine.mp4"
    assert step(G.card_pauses(run_state(project, "captions")), NODE) == ("ran", detail)   # another node's --redo
    assert outside.commands == gate_commands(project, "49.9:4.0,33.4:4.0,59.7:2.0,12.4:1.25", paused="spine/ALL.k.paused.mp4")
    assert files(project)[BUILD_SPINE] == "81.250000 from before"


def test_a_redo_bakes_again(outside: Outside) -> None:
    give_cards(outside.project)
    settled(outside.project, [pause(19.9, 1.5, card="WHY IT DUMPED"), pause(45.4, 1.5, card="SO, WHAT NOW")])
    assert step(G.card_pauses(run_state(outside.project, NODE)), NODE) == TWO_CARDS
    assert outside.asked == ["bake_card_pauses.py", *GATES]
    assert files(outside.project)[CARDS_FILM] == "73.000000 with cards"


SHORTER: Sidecar = {**OLD_BEATS[1], "dur": 2.004}   # 2.0 at two decimals
FITS: list[tuple[object, Mapping[str, Any], bool]] = [
    ([*OLD_BEATS, *OLD_CLIPS], {}, True),
    ([OLD_BEATS[0], SHORTER, *OLD_CLIPS], {}, True),
    ([OLD_BEATS[0], {**OLD_BEATS[1], "dur": 2.1}, *OLD_CLIPS], {}, False),
    ([OLD_BEATS[0], {**OLD_BEATS[1], "beat": "BRAAM-3"}, *OLD_CLIPS], {}, False),
    ([OLD_BEATS[0], *OLD_CLIPS], {}, False),
    ([*OLD_BEATS, OLD_CLIPS[0]], {}, False),
    ([*OLD_BEATS, OLD_CLIPS[0], {**OLD_CLIPS[1], "label": "CLIP-3"}], {}, False),
    ([*OLD_BEATS, OLD_CLIPS[0], {**OLD_CLIPS[1], "label": None}], {}, False),
    ([*OLD_BEATS, *OLD_CLIPS, pause(20.0, 1.5, card="A CARD NOBODY ASKED FOR")], {}, True),
    ([*OLD_BEATS, *OLD_CLIPS, {"at": 3.0, "dur": 1.0, "label": "NO CLIP"}], {}, True),
    ([*OLD_BEATS, *OLD_CLIPS], {"source": "D:/moved/ALL.d.desilenced.mp4"}, True),   # the name of the file is asked, not its folder
    ([*OLD_BEATS, *OLD_CLIPS], {"source": "spine/ALL.c.desilenced.mp4"}, False),
    ([*OLD_BEATS, *OLD_CLIPS], {"source": None}, False),
    ([*OLD_BEATS, *OLD_CLIPS, "no row"], {}, False),              # from here on it can't be read: never an error
    ([{"beat": "BRAAM-1"}, OLD_BEATS[1], *OLD_CLIPS], {}, False),
    ([{**OLD_BEATS[0], "dur": "long"}, OLD_BEATS[1], *OLD_CLIPS], {}, False),
    (3, {}, False)]


@pytest.mark.parametrize(("pauses", "more", "fits"), FITS)
def test_what_fits(outside: Outside, pauses: object, more: Mapping[str, Any], fits: bool) -> None:
    give_beats(outside.project)
    give_clips(outside.project)
    settled(outside.project, pauses, **more)
    G.card_pauses(run_state(outside.project))
    assert ("bake_card_pauses.py" not in outside.asked) == fits
    assert ("bake_clip_insert.py" not in outside.asked) == fits


def test_the_length_of_a_beat_is_compared_at_two_decimals(outside: Outside) -> None:
    give_beats(outside.project, "0:12.5 [BRAAM] spine pause 1.254 s\n")
    settled(outside.project, [pause(12.4, 1.25, beat="BRAAM-1")], seconds=71.25)
    assert step(G.card_pauses(run_state(outside.project)), NODE)[0] == "ran"
    assert outside.asked == GATES


def test_a_clip_without_an_id_is_never_there_from_before(outside: Outside) -> None:
    """The plan calls it None, a sidecar has no name for it."""
    give_clips(outside.project, [{"splice_at": 33.5}])
    film(outside.project, "assets/clip-inserts/None.mp4", 4.0)
    settled(outside.project, [pause(33.4, 4.0, clip="C:/a.mp4")], seconds=74.0)
    assert step(G.card_pauses(run_state(outside.project)), NODE)[0] == "ran"
    assert outside.asked == ["bake_clip_insert.py", *GATES]


@pytest.mark.parametrize("sidecar", [None, "", "[]", "{"])
def test_a_sidecar_that_is_missing_or_unreadable(outside: Outside, sidecar: str | None) -> None:
    give_cards(outside.project)
    film(outside.project, CARDS_FILM, 73.0)
    if sidecar is not None:
        put(outside.project, CARDS_SIDE, sidecar)
    assert step(G.card_pauses(run_state(outside.project)), NODE) == TWO_CARDS
    assert outside.asked[0] == "bake_card_pauses.py"


def test_the_settings_of_the_project_are_kept(outside: Outside) -> None:
    settle(outside.project, {"face_mode": "mixed"})
    G.card_pauses(run_state(outside.project))
    kept = C.prog(outside.project)
    assert kept["settings"] == {"face_mode": "mixed"}
    assert list(kept["manual_done"]) == [NODE]
    assert ALL_FILM not in files(outside.project) and ALL_SIDE not in files(outside.project)
