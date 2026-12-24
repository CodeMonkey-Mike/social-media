"""Pins how cover_runs.py renders a run of covers as one clip, 16:9, while the script is cut into modules (Mike's order D3-1,
roadmap D3): every command as a list, in order; the frames it sends to the encoder; the signature that lets a later build
keep the run; and each stop. It runs `cover_runs.main()` on a made-up project with every program replaced
(fake_cover_runs.py), so nothing is rendered. At 10 frames a second a run needs 11 + 3 + 10 frames.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/card-overlays/test_cover_runs_build.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

from fake_cover_runs import HERE, Demo, probe_command, run_of, seg


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    return Demo(tmp_path, monkeypatch)


def every_move(demo: Demo) -> None:
    """One run with every way to go from card to card: 89 frames."""
    demo.still("kpi.png", 1)
    demo.still("kpi-second.png", 2)
    demo.still("flow.png", 3, folder="assets/diagrams")
    demo.page("curve.html")
    demo.beat("horse.mp4", 9)
    demo.beat("whale.mp4", 20)
    demo.still("close.png", 4, mode="RGBA")
    demo.still("close-b.png", 5)
    demo.cues(run_of("run-01", [5, 6, 7, 8, 9, 10, 11, 12],
                     seg("kpi", 1.0, 2.2), seg("kpi", 2.2, 3.0, state="second"),
                     seg("flow", 3.0, 4.5, kind="chart-still"), seg("curve", 4.5, 6.0, kind="animated-chart"),
                     seg("horse", 6.0, 7.5, kind="whiteboard"), seg("whale", 7.5, 9.0, kind="whiteboard"),
                     seg("close", 9.0, 9.5), seg("close", 9.5, 9.9, state="b")))


@pytest.fixture(scope="module")
def moves(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Demo]:
    """`every_move`, built once for the tests that only look at what came out."""
    with pytest.MonkeyPatch.context() as monkeypatch:
        demo = Demo(tmp_path_factory.mktemp("moves"), monkeypatch)
        every_move(demo)
        assert demo.main("--step", "build") == 0
        yield demo


def one_card(demo: Demo) -> None:
    """The shortest run there may be: one still, 24 frames."""
    demo.still("kpi.png", 1)
    demo.cues(run_of("run-01", [5], seg("kpi", 1.0, 3.4)))


def one_chart(demo: Demo) -> Path:
    """One animated chart for 24 frames -> its page."""
    demo.cues(run_of("run-01", [5], seg("curve", 1.0, 3.4, kind="animated-chart")))
    return demo.page("curve.html")


def encoder_command(out: Path, size: str = "1920x1080", crf: str = "10") -> list[str]:
    return ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", size, "-r", "10",
            "-i", "-", "-an", "-c:v", "libx264", "-crf", crf, "-preset", "fast", "-pix_fmt", "yuv444p",
            "-g", "5", str(out)]


def decoder_command(clip: Path) -> list[str]:
    return ["ffmpeg", "-v", "error", "-i", str(clip), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]


def html_clip_command(page: Path, clip: Path, frames: int) -> list[str]:
    return [sys.executable, "-u", str(HERE / "html_clip.py"), str(page), "--frames", str(frames), "--fps", "10",
            "--size", "1920x1080", "--crf", "10", "--out", str(clip)]


def test_the_commands_of_a_build(moves: Demo) -> None:
    runs, beats = moves.overlays / "runs", moves.root / "assets" / "whiteboard"
    chart = runs / "_run-01-03-curve.mp4"
    assert moves.outside.commands == [
        probe_command("stream=r_frame_rate", moves.spine), probe_command("format=duration", moves.spine, stream=False),
        probe_command("stream=width,height", beats / "horse.mp4"), probe_command("stream=nb_frames", beats / "horse.mp4"),
        probe_command("stream=width,height", beats / "whale.mp4"), probe_command("stream=nb_frames", beats / "whale.mp4"),
        encoder_command(runs / "run-01.mp4"),
        html_clip_command(moves.root / "assets" / "charts" / "curve.html", chart, 15), decoder_command(chart),
        decoder_command(beats / "horse.mp4"), decoder_command(beats / "whale.mp4"),
        probe_command("stream=nb_frames", runs / "run-01.mp4")]
    assert moves.outside.options == [{"capture_output": True, "text": True}] * 6 + [{"stdin": subprocess.PIPE}, {}] \
        + [{"stdout": subprocess.PIPE, "stderr": subprocess.DEVNULL}] * 3 + [{"capture_output": True, "text": True}]
    assert moves.printed[-4:] == [
        "  run-01: 89 frames, 8 card window(s): kpi > kpi.second > flow > curve > horse > whale > close > close.b",
        "  run-01: rendering animated chart curve (15 frames) through html_clip.py",
        f"WROTE {moves.overlays / 'cards.json'} (1 run(s))",
        "COVER-RUNS PASS runs=1 cards=8 frames=89 faces=0"]


def test_the_frames_of_every_move(moves: Demo) -> None:
    """How many times each picture is sent. The first still is held; its next state cross-fades over 6 frames and a new card
    enters over 11 (the last picture of a move is the card itself, so it counts with the hold). Every clip eases in over 11
    frames and plays: the short one, 9 frames for a window of 15, holds its last frame; the long one is closed at its
    window. A window shorter than its move gets a shorter move."""
    (encoder,) = moves.outside.encoders
    held, state, new, clip, short_clip = [12], [1] * 5 + [3], [1] * 10 + [5], [1] * 15, [1] * 8 + [7]
    assert encoder.counts == held + state + new + clip + short_clip + clip + [1] * 5 + [1] * 4
    assert encoder.frames == 89 and encoder.sizes == {1920 * 1080 * 3}
    assert encoder.print == "cf7eb9df23766d93"
    assert [(d.clip.name, d.read_frames, d.closed, d.waited) for d in moves.outside.decoders] == [
        ("_run-01-03-curve.mp4", 15, True, True), ("horse.mp4", 9, True, True), ("whale.mp4", 15, True, True)]


def test_a_run_that_starts_on_a_clip_does_not_ease_it_in(demo: Demo) -> None:
    """Nothing is before it to ease from. The still after it is a state of the same card: a cross-fade from its last frame."""
    demo.beat("horse.mp4", 14)
    demo.still("horse-end.png", 6)
    demo.cues(run_of("run-01", [5], seg("horse", 1.0, 2.4, kind="whiteboard"), seg("horse", 2.4, 3.6, state="end")))
    assert demo.main("--step", "build") == 0
    (encoder,) = demo.outside.encoders
    assert encoder.counts == [1] * 14 + [1] * 5 + [7]
    assert encoder.print == "9e4f6e84af88e9fe"


def test_the_encoder_starts_before_the_first_card_is_opened(demo: Demo) -> None:
    one_card(demo)
    card = demo.root / "assets" / "cards" / "kpi.png"
    card.write_bytes(card.read_bytes()[:2000])               # its size still reads, its picture does not
    with pytest.raises(OSError):
        demo.main("--step", "build")
    assert demo.outside.commands[-1] == encoder_command(demo.overlays / "runs" / "run-01.mp4")


def test_two_runs_are_two_clips(demo: Demo) -> None:
    demo.still("kpi.png", 1)
    demo.cues(run_of("run-01", [5], seg("kpi", 1.0, 3.4)), run_of("run-02", [9], seg("kpi", 5.0, 7.5)))
    assert demo.main("--step", "build", "--crf", "14") == 0
    runs = demo.overlays / "runs"
    assert [e.counts for e in demo.outside.encoders] == [[24], [25]]
    assert demo.outside.commands[2:] == [
        encoder_command(runs / "run-01.mp4", crf="14"), probe_command("stream=nb_frames", runs / "run-01.mp4"),
        encoder_command(runs / "run-02.mp4", crf="14"), probe_command("stream=nb_frames", runs / "run-02.mp4")]
    assert demo.printed[-1] == "COVER-RUNS PASS runs=2 cards=2 frames=49 faces=0"


# ---------------------------------------------------------------- the signature: what an old run left must still be kept


def signature(demo: Demo) -> str:
    """run-01.json of `every_move`, letter for letter as the script wrote it before it was cut into modules."""
    def at(folder: str, name: str) -> str:
        path = demo.root / "assets" / folder / name
        return f"{json.dumps(str(path))}, {path.stat().st_size}"
    return ('{"v": 2, "frames": 89, "fps": 10, "size": [1920, 1080], "crf": 10, "segments": ['
            f'["kpi", 12, {at("cards", "kpi.png")}, 1700000001], '
            f'["kpi.second", 8, {at("cards", "kpi-second.png")}, 1700000002], '
            f'["flow", 15, {at("diagrams", "flow.png")}, 1700000003], '
            f'["curve", 15, {at("charts", "curve.html")}, 1700000100], '
            f'["horse", 15, {at("whiteboard", "horse.mp4")}, 1700000200], '
            f'["whale", 15, {at("whiteboard", "whale.mp4")}, 1700000200], '
            f'["close", 5, {at("cards", "close.png")}, 1700000004], '
            f'["close.b", 4, {at("cards", "close-b.png")}, 1700000005]]}}')


def test_the_signature_a_run_leaves(moves: Demo) -> None:
    assert (moves.overlays / "runs" / "run-01.json").read_text(encoding="utf-8") == signature(moves)


def test_a_run_an_old_build_left_is_kept(demo: Demo) -> None:
    every_move(demo)
    demo.touch(demo.overlays / "runs" / "run-01.mp4")
    demo.touch(demo.overlays / "runs" / "run-01.json", signature(demo))
    assert demo.main("--step", "build") == 0
    assert demo.outside.encoders == [] and demo.outside.decoders == []
    assert demo.printed[-3:] == [
        "  run-01: unchanged, kept (89 frames)", f"WROTE {demo.overlays / 'cards.json'} (1 run(s))",
        "COVER-RUNS PASS runs=1 cards=8 frames=89 faces=0"]


@pytest.mark.parametrize("change", ["no clip", "no signature", "crf", "a card's date", "a card's size", "a longer window"])
def test_a_run_is_rendered_again_when(demo: Demo, change: str) -> None:
    one_card(demo)
    assert demo.main("--step", "build") == 0
    runs, options, kpi = demo.overlays / "runs", ["--step", "build"], demo.root / "assets" / "cards" / "kpi.png"
    if change == "no clip":
        (runs / "run-01.mp4").unlink()
    elif change == "no signature":
        (runs / "run-01.json").unlink()
    elif change == "crf":
        options += ["--crf", "12"]
    elif change == "a card's date":
        os.utime(kpi, (1_800_000_000, 1_800_000_000))
    elif change == "a card's size":
        kpi.write_bytes(kpi.read_bytes() + b"\0")
        os.utime(kpi, (1_700_000_001, 1_700_000_001))
    else:
        demo.cues(run_of("run-01", [5], seg("kpi", 1.0, 3.5)))
    assert demo.main(*options) == 0
    assert len(demo.outside.encoders) == 2


def test_a_run_is_rendered_again_when_a_file_its_chart_loads_is_newer(demo: Demo) -> None:
    one_chart(demo)
    demo.main("--step", "build")
    demo.touch(demo.root / "assets" / "charts" / "curve-data.js", "data", 1_700_000_101)
    demo.main("--step", "build")
    assert len(demo.outside.encoders) == 2


def test_a_file_beside_the_chart_that_it_does_not_load_changes_nothing(demo: Demo) -> None:
    one_chart(demo)
    demo.main("--step", "build")
    demo.touch(demo.root / "assets" / "charts" / "notes.md", "notes", 1_900_000_000)
    demo.main("--step", "build")
    assert len(demo.outside.encoders) == 1


# ---------------------------------------------------------------- the animated chart's clip


@pytest.mark.parametrize(("beside", "clip_date", "frames", "again"), [
    (None, 1_700_000_100, 24, False),                        # as new as its page, and as long as its window
    (None, 1_700_000_099, 24, True),
    ("chart-data.js", 1_700_000_150, 24, True),
    ("chart-base.css", 1_700_000_150, 24, True),
    ("chart-data.json", 1_700_000_150, 24, True),
    ("another.html", 1_700_000_150, 24, True),
    ("notes.md", 1_700_000_150, 24, False),
    ("chart-data.js", 1_700_000_160, 24, False),
    (None, 1_700_000_100, 23, True),
    (None, 1_700_000_100, None, True),                       # ffprobe can't count its frames
])
def test_a_chart_clip_is_rendered_again_when_it_is_old_or_another_length(demo: Demo, beside: str | None, clip_date: int,
                                                                         frames: int | None, again: bool) -> None:
    page = one_chart(demo)
    if beside:
        demo.touch(page.parent / beside, "data", 1_700_000_160)
    clip = demo.touch(demo.overlays / "runs" / "_run-01-00-curve.mp4", "a chart clip", clip_date)
    if frames is not None:
        demo.outside.length[clip] = frames
    assert demo.main("--step", "build") == 0
    asked = [probe_command("stream=nb_frames", clip)] if clip_date >= (1_700_000_160 if beside and beside != "notes.md" else 1_700_000_100) else []
    rendered = [html_clip_command(page, clip, 24)] if again else []
    assert demo.outside.commands[2:] == [
        encoder_command(demo.overlays / "runs" / "run-01.mp4"), *asked, *rendered, decoder_command(clip),
        probe_command("stream=nb_frames", demo.overlays / "runs" / "run-01.mp4")]


# ---------------------------------------------------------------- the stops


def test_html_clip_that_fails_stops_the_build(demo: Demo) -> None:
    page = one_chart(demo)
    demo.outside.codes["html_clip.py"] = 3
    assert demo.main("--step", "build") == f"html_clip.py failed on {page}"
    assert demo.outside.decoders == [] and not (demo.overlays / "cards.json").exists()


def test_html_clip_that_writes_nothing_stops_the_build(demo: Demo) -> None:
    page = one_chart(demo)
    demo.outside.html_writes = False
    assert demo.main("--step", "build") == f"html_clip.py failed on {page}"


def test_a_clip_with_no_frame_stops_the_build(demo: Demo) -> None:
    beat = demo.beat("horse.mp4", 0)
    demo.cues(run_of("run-01", [5], seg("horse", 1.0, 3.4, kind="whiteboard")))
    assert demo.main("--step", "build") == f"{beat} holds no frame"


def test_an_encoder_that_fails_stops_the_build(demo: Demo) -> None:
    one_card(demo)
    demo.outside.codes["ffmpeg"] = 1
    out = demo.overlays / "runs" / "run-01.mp4"
    assert demo.main("--step", "build") == f"ffmpeg failed encoding {out}"
    assert demo.outside.commands[-1] == encoder_command(out) and not out.with_suffix(".json").exists()


@pytest.mark.parametrize("encoded", [23, 25])
def test_a_clip_with_another_length_than_its_window_stops_the_build(demo: Demo, encoded: int) -> None:
    one_card(demo)
    demo.outside.encoded["run-01.mp4"] = encoded
    assert demo.main("--step", "build") == f"run-01.mp4: {encoded} frames encoded (24 written), the window is 24"
    assert not (demo.overlays / "runs" / "run-01.json").exists() and not (demo.overlays / "cards.json").exists()
