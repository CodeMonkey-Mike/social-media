"""Pins how the longform graph asks ffprobe about a media file, while longform_graph.py is split into one module per stage
(Mike's order D3-1, roadmap D3): the command it runs, and what it makes of the answer. `subprocess.run` is replaced, so
no ffprobe starts and no media file is needed.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_media_probe.py
"""
from __future__ import annotations

import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import longform_graph as G  # noqa: E402
import media_probe  # noqa: E402

FILM = Path("raw") / "ALL.mkv"
# by the name the graph's own code calls it
ffprobe: Callable[..., list[str]] = media_probe.ffprobe_values


class FakeRun:
    """subprocess.run: keeps each call, and answers with `answer` or raises it."""

    def __init__(self, answer: str | Exception) -> None:
        self.answer = answer
        self.commands: list[list[str]] = []
        self.options: list[dict[str, object]] = []

    def __call__(self, cmd: list[str], **options: object) -> subprocess.CompletedProcess[str]:
        self.commands.append(cmd)
        self.options.append(options)
        if isinstance(self.answer, Exception):
            raise self.answer
        return subprocess.CompletedProcess(cmd, 0, self.answer, "")


def answer_with(monkeypatch: pytest.MonkeyPatch, answer: str | Exception) -> FakeRun:
    fake = FakeRun(answer)
    monkeypatch.setattr(subprocess, "run", fake)
    return fake


@pytest.mark.parametrize(("entries", "joined"), [
    (["format=duration"], "format=duration"),
    (["stream=start_time,duration", "format=duration"], "stream=start_time,duration,format=duration"),
])
def test_the_command(monkeypatch: pytest.MonkeyPatch, entries: list[str], joined: str) -> None:
    run = answer_with(monkeypatch, "")
    ffprobe(FILM, *entries)
    assert run.commands == [["ffprobe", "-v", "error", "-show_entries", joined,
                             "-of", "default=noprint_wrappers=1:nokey=1", str(FILM)]]
    assert run.options == [{"capture_output": True, "text": True, "encoding": "utf-8", "errors": "replace",
                            "timeout": 120}]


def test_the_answer_is_its_lines_without_the_empty_ones(monkeypatch: pytest.MonkeyPatch) -> None:
    answer_with(monkeypatch, "0.000000\n\n  12.480000 \n")
    assert ffprobe(FILM, "stream=start_time,duration") == ["0.000000", "12.480000"]


def test_a_raising_ffprobe_is_no_answer(monkeypatch: pytest.MonkeyPatch) -> None:
    answer_with(monkeypatch, FileNotFoundError("ffprobe"))
    assert ffprobe(FILM, "format=duration") == []


def test_probe_duration_asks_for_the_duration(monkeypatch: pytest.MonkeyPatch) -> None:
    run = answer_with(monkeypatch, "754.321000\n")
    assert G.probe_duration(FILM) == 754.321
    assert run.commands == [["ffprobe", "-v", "error", "-show_entries", "format=duration",
                             "-of", "default=noprint_wrappers=1:nokey=1", str(FILM)]]


@pytest.mark.parametrize("answer", ["", "\n", "N/A\n", FileNotFoundError("ffprobe"),
                                    subprocess.TimeoutExpired("ffprobe", 120)])
def test_probe_duration_is_none_without_a_number(monkeypatch: pytest.MonkeyPatch, answer: str | Exception) -> None:
    answer_with(monkeypatch, answer)
    assert G.probe_duration(FILM) is None


# ── how many pictures a whiteboard clip has ─────────────────────────────────────────────────────────────────────────
frames: Callable[[Path], int | None] = getattr(G, "_wb_frames")   # by the name the whiteboard lane calls it


def test_the_command_that_counts_the_frames(monkeypatch: pytest.MonkeyPatch) -> None:
    run = answer_with(monkeypatch, "600\n")
    assert frames(FILM) == 600
    assert run.commands == [["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                             "stream=nb_read_packets", "-of", "csv=p=0", str(FILM)]]
    assert run.options == [{"capture_output": True, "text": True}]


@pytest.mark.parametrize(("answer", "count"), [
    ("599", 599), (" 12 \n7\n", 12), ("0\n", 0), ("", None), ("\n", None), ("N/A\n", None), ("600,\n", None), ("6.0", None)])
def test_the_frames_are_the_first_line(monkeypatch: pytest.MonkeyPatch, answer: str, count: int | None) -> None:
    answer_with(monkeypatch, answer)
    assert frames(FILM) == count


def test_an_ffprobe_that_cant_start_crashes_the_count(monkeypatch: pytest.MonkeyPatch) -> None:
    """As it is today: only the command of ffprobe_values catches it."""
    answer_with(monkeypatch, FileNotFoundError("ffprobe"))
    with pytest.raises(FileNotFoundError):
        frames(FILM)


# ── whether a film has sound ────────────────────────────────────────────────────────────────────────────────────────
def test_the_command_that_asks_for_sound(monkeypatch: pytest.MonkeyPatch) -> None:
    run = answer_with(monkeypatch, "audio\n")
    assert media_probe.carries_audio(FILM) is True
    assert run.commands == [["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type",
                             "-of", "csv=p=0", str(FILM)]]
    assert run.options == [{"capture_output": True, "text": True}]


@pytest.mark.parametrize(("answer", "sound"), [("audio\naudio\n", True), ("", False), ("\n", False), ("video\n", False)])
def test_a_film_carries_audio(monkeypatch: pytest.MonkeyPatch, answer: str, sound: bool) -> None:
    answer_with(monkeypatch, answer)
    assert media_probe.carries_audio(FILM) is sound
