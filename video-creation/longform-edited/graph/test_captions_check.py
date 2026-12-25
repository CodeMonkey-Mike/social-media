"""Pins what the longform graph's captions node says of captions it can't use, while longform_graph.py is split into one module per
stage (Mike's order D3-1, roadmap D3): each rule with its words, its edges, and which of two faults is named.

The captions are on the disk already, so no program runs: the node checks them all the same. pause_samples.py has the made-up
project and the made-up Remotion repo, both in pytest's temp folder.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_captions_check.py
"""
from __future__ import annotations

import json
import sys
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import longform_graph as G  # noqa: E402
from blueprint_samples import halted, put, step  # noqa: E402
from pause_samples import (  # noqa: E402
    CAPTIONS_SIDE, WINDOWS, Outside, caption_files, give_captions, no_heartbeat, settle, stand_in)
from test_music_plan_node import run_state  # noqa: E402

NODE = "captions"
TOO_OLD = "FACE MODE = mixed but assets/captions.json predates the mixed build (no screenshare_windows): --redo captions"


@pytest.fixture
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Outside]:
    fake = stand_in(monkeypatch, tmp_path)
    yield fake
    assert fake.asked == []
    assert no_heartbeat(), "the node wrote the real dashboard heartbeat"


def refused(outside: Outside) -> str:
    return halted(G.captions(run_state(outside.project)), NODE)


def accepted(outside: Outside) -> bool:
    return step(G.captions(run_state(outside.project)), NODE)[0] == "ran"


def at(*seconds: str) -> str:
    """A captions module with a group at each of these seconds."""
    return "\n".join(f"  {{ t: {t}, h: 'in the' }}," for t in seconds)


def outside_every_window(t: str) -> str:
    return f"caption group at {t}s lies outside every caption window"


def on_a_screen_share(t: str) -> str:
    return f"caption group at {t}s lands in a SCREENSHARE window (FACE MODE = mixed: captions on the gated FACE windows only)"


# ── the file and its groups ─────────────────────────────────────────────────────────────────────────────────────────
def test_a_module_that_is_gone(outside: Outside) -> None:
    give_captions(outside)
    ts = caption_files(outside)[0]
    ts.unlink()
    assert refused(outside) == f"captions file missing: {ts}"


def test_a_sidecar_that_names_no_module(outside: Outside) -> None:
    """It is the current folder then, and that is no file."""
    put(outside.project, CAPTIONS_SIDE, json.dumps({"groups": 3, "windows": WINDOWS}))
    assert refused(outside) == "captions file missing: ."


@pytest.mark.parametrize(("groups", "said"), [(4, "4"), (0, "0"), ("2", "2")])
def test_another_count(outside: Outside, groups: object, said: str) -> None:
    give_captions(outside, groups=groups)
    assert refused(outside) == f"captions file carries 3 groups, sidecar says {said}"


def test_no_count(outside: Outside) -> None:
    ts = caption_files(outside)[0]
    put(outside.remotion, "src/PauseVideoCaptions.ts", at("1.0"))
    put(outside.project, CAPTIONS_SIDE, json.dumps({"file": str(ts), "windows": WINDOWS}))
    assert refused(outside) == "captions file carries 1 groups, sidecar says None"


def test_no_groups(outside: Outside) -> None:
    """A module without any is refused when the sidecar says so too."""
    give_captions(outside, text="export const ZCAPTIONS = [];", groups=0)
    assert refused(outside) == "captions file carries 0 groups, sidecar says 0"


@pytest.mark.parametrize(("text", "groups"), [
    (r"{ t: 1.5, h: 'you\'ll see' }", 1), ("{t:1.5,h:''}", 1), ("{ t:\n  1.5 ,\n h: 'x' ,", 1), ('{ t: 1.5, h: "x" }', 0),
    ("{ t: -1.5, h: 'x' }", 0), ("{ h: 'x', t: 1.5 }", 0), (r"{ t: 1.5, h: 'open\' }", 0), ("{ t: 1.5, h: 'a' }, { t: 2, h: 'b' }", 2)])
def test_what_is_a_group(outside: Outside, text: str, groups: int) -> None:
    give_captions(outside, text=text, groups=7)
    assert refused(outside) == f"captions file carries {groups} groups, sidecar says 7"


@pytest.mark.parametrize(("changes", "error"), [
    ({"groups": None}, TypeError), ({"groups": "many"}, ValueError), ({"windows": [[0]]}, ValueError), ({"windows": [["a", 2]]}, ValueError),
    ({"windows": 3}, TypeError), ({"file": None}, TypeError)])
def test_a_sidecar_that_ends_the_run(outside: Outside, changes: Mapping[str, Any], error: type[Exception]) -> None:
    give_captions(outside, **changes)
    with pytest.raises(error):
        G.captions(run_state(outside.project))


def test_the_count_is_asked_before_the_windows_are_read(outside: Outside) -> None:
    give_captions(outside, groups=4, windows=[["a", 2]])
    assert refused(outside) == "captions file carries 3 groups, sidecar says 4"


def test_the_settings_are_read_last(outside: Outside) -> None:
    """After the count and the windows. These ones end the run."""
    put(outside.project, "GRAPH-PROGRESS.json", '{"settings": ["no settings"]}')
    give_captions(outside, groups=4)
    assert refused(outside) == "captions file carries 3 groups, sidecar says 4"
    give_captions(outside, windows=[["a", 2]])
    with pytest.raises(ValueError):
        G.captions(run_state(outside.project))
    give_captions(outside)
    with pytest.raises(AttributeError):
        G.captions(run_state(outside.project))


# ── the windows ─────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("t", ["0", "4.0", "19.95", "26.00"])
def test_a_group_in_a_window(outside: Outside, t: str) -> None:
    """The windows are 0-4 and 20-26. A group may start a little before one, never after it."""
    give_captions(outside, text=at(t), groups=1)
    assert accepted(outside)


@pytest.mark.parametrize("t", ["4.01", "19.94", "26.01", "1000"])
def test_a_group_outside_every_window(outside: Outside, t: str) -> None:
    give_captions(outside, text=at("1.0", t, "50"), groups=3)   # the first one is named
    assert refused(outside) == outside_every_window(t)


@pytest.mark.parametrize("windows", [[], None])
def test_captions_without_a_window(outside: Outside, windows: object) -> None:
    """Nobody asks whether the second is a number then."""
    give_captions(outside, text=at("1.2.3"), groups=1, windows=windows)
    assert refused(outside) == outside_every_window("1.2.3")


def test_a_second_that_is_no_number(outside: Outside) -> None:
    give_captions(outside, text=at("1.2.3"), groups=1)
    with pytest.raises(ValueError):
        G.captions(run_state(outside.project))


# ── the screen shares ───────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("t", "ok"), [("20.05", True), ("20.06", False), ("23.94", False), ("23.95", True), ("25", True)])
def test_a_mixed_video(outside: Outside, t: str, ok: bool) -> None:
    """Here Mike shares his screen from 20 to 24. A group may touch either end."""
    settle(outside.project, {"face_mode": "mixed"})
    give_captions(outside, text=at(t), groups=1, screenshare_windows=[[60, 70], [20, "24"]])
    if ok:
        assert accepted(outside)
    else:
        assert refused(outside) == on_a_screen_share(t)


def test_a_group_on_a_screen_share_and_outside_every_window(outside: Outside) -> None:
    settle(outside.project, {"face_mode": "mixed"})
    give_captions(outside, text=at("65"), groups=1, screenshare_windows=[[60, 70]])
    assert refused(outside) == outside_every_window("65")


@pytest.mark.parametrize("mode", [None, "gated", "screenshare"])
def test_the_other_face_modes_have_no_such_rule(outside: Outside, mode: str | None) -> None:
    settle(outside.project, {"face_mode": mode})
    give_captions(outside, text=at("21"), groups=1, screenshare_windows=[[20, 24]])
    assert accepted(outside)


def test_a_mixed_video_with_captions_from_before(outside: Outside) -> None:
    """The count is asked first, the groups after it."""
    settle(outside.project, {"face_mode": "mixed"})
    give_captions(outside, text=at("50"), groups=1)
    assert refused(outside) == TOO_OLD
    give_captions(outside, text=at("50"), groups=2)
    assert refused(outside) == "captions file carries 1 groups, sidecar says 2"


def test_a_mixed_video_without_a_screen_share(outside: Outside) -> None:
    settle(outside.project, {"face_mode": "mixed"})
    give_captions(outside, screenshare_windows=[])
    assert accepted(outside)


# ── the words ───────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("words", ["casper", "the CASPER\\'s", "wait \u2014 what", "\u2014"])
def test_a_mishear_or_an_em_dash(outside: Outside, words: str) -> None:
    give_captions(outside, text=f"{{ t: 1, h: '{words}' }}", groups=1)
    assert refused(outside) == f"caption text still carries a brand mishear / em dash: {words!r}"


@pytest.mark.parametrize("words", ["caspers", "a \u2013 b", "kaspa"])
def test_words_that_are_fine(outside: Outside, words: str) -> None:
    give_captions(outside, text=f"{{ t: 1, h: '{words}' }}", groups=1)
    assert accepted(outside)


@pytest.mark.parametrize(("groups", "said"), [
    (["1|casper", "50|in the"], "caption text still carries a brand mishear / em dash: 'casper'"),
    (["1|in the", "21|casper"], on_a_screen_share("21")), (["50|casper"], outside_every_window("50"))])
def test_the_fault_that_is_named(outside: Outside, groups: Sequence[str], said: str) -> None:
    """One group after the other, and of one group: its window, a screen share, its words."""
    settle(outside.project, {"face_mode": "mixed"})
    rows = [g.split("|") for g in groups]
    give_captions(outside, text="\n".join(f"{{ t: {t}, h: '{h}' }}," for t, h in rows), groups=len(rows), screenshare_windows=[[20, 24]])
    assert refused(outside) == said
