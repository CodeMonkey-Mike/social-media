"""Pins what the longform graph's captions node does around its builder, while longform_graph.py is split into one module per stage
(Mike's order D3-1, roadmap D3): when it builds and when it takes the captions on the disk, the builder's command, a video without
captions, and the detail of its step. What it says of captions it can't use is pinned in test_captions_check.py.

Nothing real runs, and the made-up project and the made-up Remotion repo are in pytest's temp folder: pause_samples.py has the
stand-ins.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_captions_node.py
"""
from __future__ import annotations

import json
import os
import sys
from collections.abc import Iterator, Sequence
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import longform_graph as G  # noqa: E402
from blueprint_samples import files, halted, step  # noqa: E402
from pause_samples import (  # noqa: E402
    BUILD_CAPTIONS, CAPTIONS_SIDE, SPINE, WINDOWS, Outside, caption_files, command, give_captions, no_heartbeat, settle, stand_in)
from test_music_plan_node import run_state  # noqa: E402

NODE = "captions"
BUILT = ("ran", "3 caption groups over 2 window(s) (FACE holds > 5 s) -> PauseVideoCaptions.ts")
OFF = ("ran", "captions OFF for this video (scope none) -> empty PauseVideoCaptions.ts")
STILL_OFF = ("skipped", "captions OFF for this video (scope none)")
BUILDER_FAILED = ("build_project_captions.py failed (no FACE hold over 5 s? pass --caption-windows a-b for a cold-open exception)"
                  "\nFATAL: no caption window\n")


@pytest.fixture
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Outside]:
    """The builder writes good captions."""
    fake = stand_in(monkeypatch, tmp_path)
    fake.does["build_project_captions.py"] = lambda _cmd: give_captions(fake)
    yield fake
    assert no_heartbeat(), "the node wrote the real dashboard heartbeat"


def built(outside: Outside, *options: str, scope: str = "ALL") -> list[list[str]]:
    return [command(BUILD_CAPTIONS, outside.project, "--scope", scope, *options)]


@pytest.mark.parametrize("stub", ["ok", "fail"])
def test_a_stub_reads_nothing(tmp_path: Path, outside: Outside, stub: str) -> None:
    update = G.captions({"project": "no-video", "project_dir": str(tmp_path / "no-video"), "stub": stub, "until": ""})
    assert step(update, NODE) == ("stub", "")
    assert outside.asked == []


# ── the builder ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_captions_are_built(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    before = files(outside.project)
    assert step(G.captions(run_state(outside.project)), NODE) == BUILT
    assert outside.commands == built(outside)
    assert files(outside.project) == {**before, CAPTIONS_SIDE: files(outside.project)[CAPTIONS_SIDE]}   # what writes them is the builder
    assert capsys.readouterr().out == f"CAPTIONS-BUILT groups=3 windows=2\n[longform] captions: ran — {BUILT[1]}\n"


def test_captions_on_the_disk_are_not_built_again(outside: Outside) -> None:
    give_captions(outside)
    assert step(G.captions(run_state(outside.project, "card_pauses")), NODE) == BUILT   # another node's --redo
    assert outside.asked == []


def test_a_redo_builds_them_again(outside: Outside) -> None:
    give_captions(outside, groups=99)
    assert step(G.captions(run_state(outside.project, NODE)), NODE) == BUILT
    assert outside.commands == built(outside)


def test_a_builder_that_fails(outside: Outside) -> None:
    outside.says["build_project_captions.py"] = (1, "FATAL: no caption window\n")
    assert halted(G.captions(run_state(outside.project)), NODE) == BUILDER_FAILED
    assert CAPTIONS_SIDE not in files(outside.project)


def test_a_builder_that_leaves_no_sidecar(outside: Outside) -> None:
    outside.does.clear()
    with pytest.raises(FileNotFoundError):
        G.captions(run_state(outside.project))


@pytest.mark.parametrize(("scope", "options"), [
    (None, []), ([], []), (["all-faces"], ["--all-faces"]), (["envato"], ["--over-envato"]),
    (["envato", "a word", "all-faces"], ["--all-faces", "--over-envato"]), ("all-faces", [])])   # in this order, whatever the setting's
def test_the_scope_of_the_captions(outside: Outside, scope: object, options: Sequence[str]) -> None:
    settle(outside.project, {"caption_scope": scope})
    assert step(G.captions(run_state(outside.project)), NODE) == BUILT
    assert outside.commands == built(outside, *options)


def test_the_windows_mike_adds(outside: Outside) -> None:
    """They come before what the scope asks for."""
    settle(outside.project, {"caption_scope": ["envato"]})
    state = run_state(outside.project, scope="CH1-CH3")
    state["caption_windows"] = " 0-4.5, 20-26 ,,3"
    assert step(G.captions(state), NODE) == BUILT
    windows = ["--window", "0-4.5", "--window", "20-26", "--window", "", "--window", "3"]
    assert outside.commands == built(outside, *windows, "--over-envato", scope="CH1-CH3")


def test_a_run_without_a_scope(outside: Outside) -> None:
    state: G.LongformState = {"project": "pause-video", "project_dir": str(outside.project), "stub": "", "until": "", "caption_windows": ""}
    assert step(G.captions(state), NODE) == BUILT
    assert outside.commands == built(outside)


# ── a video without captions ────────────────────────────────────────────────────────────────────────────────────────
EMPTY = ("// CAPTIONS OFF for this video (GRAPH-PROGRESS.json settings.caption_scope = none). Generated by the graph.\n"
         "export const ZCAPTIONS: { t: number; h: string }[] = [];\nexport const CAPTION_WINDOWS: [number, number][] = [];\n")


def on_disk(text: str) -> bytes:
    """As Path.write_text leaves it, with this system's line ends."""
    return text.replace("\n", os.linesep).encode()


def test_captions_off(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    """The composition's import finds a file with nothing in it, and the builder never runs."""
    settle(outside.project, {"caption_scope": ["envato", "none"]})
    ts, side = caption_files(outside)
    assert step(G.captions(run_state(outside.project)), NODE) == OFF
    assert outside.asked == []
    assert ts.read_bytes() == on_disk(EMPTY)
    assert side.read_bytes() == on_disk(json.dumps(
        {"file": str(ts), "windows": [], "groups": 0, "captions_none": True, "note": "captions OFF (per-video scope none)"}, indent=1))
    assert sorted(files(outside.project)) == ["GRAPH-PROGRESS.json", CAPTIONS_SIDE, SPINE]
    assert capsys.readouterr().out == f"[longform] captions: ran — {OFF[1]}\n"


@pytest.mark.parametrize(("redo", "said"), [((), STILL_OFF), ((NODE,), OFF)])
def test_captions_that_were_off_before(outside: Outside, redo: Sequence[str], said: tuple[str, str]) -> None:
    """Their module isn't looked for."""
    settle(outside.project, {"caption_scope": ["none"]})
    G.captions(run_state(outside.project))
    caption_files(outside)[0].unlink()
    assert step(G.captions(run_state(outside.project, *redo)), NODE) == said
    assert caption_files(outside)[0].is_file() == bool(redo)


def test_captions_that_are_off_only_in_the_settings(outside: Outside) -> None:
    """As it is today: captions on the disk stay until a redo."""
    give_captions(outside)
    settle(outside.project, {"caption_scope": ["none"]})
    assert step(G.captions(run_state(outside.project)), NODE) == BUILT


def test_captions_off_without_a_remotion_folder(outside: Outside) -> None:
    """The sidecar isn't written either."""
    settle(outside.project, {"caption_scope": ["none"]})
    (outside.remotion / "src" / "Root.tsx").unlink()
    (outside.remotion / "src").rmdir()
    with pytest.raises(FileNotFoundError):
        G.captions(run_state(outside.project))
    assert CAPTIONS_SIDE not in files(outside.project)


# ── the detail ──────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("all_faces", "covers", "said"), [
    (False, None, "(FACE holds > 5 s)"), (True, [], "(every FACE hold)"), (True, [[1, 2]], "(every FACE hold + 1 Envato beat(s))"),
    (None, [[1, 2], [3, 4]], "(FACE holds > 5 s + 2 Envato beat(s))")])
def test_the_detail(outside: Outside, all_faces: bool | None, covers: object, said: str) -> None:
    give_captions(outside, all_faces=all_faces, cover_windows=covers, windows=[*WINDOWS, [90, 95]])
    assert step(G.captions(run_state(outside.project)), NODE) == (
        "ran", f"3 caption groups over 3 window(s) {said} -> PauseVideoCaptions.ts")
