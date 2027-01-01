"""Pins what cover_runs.py says is wrong with a plan before anything is built, while the script is cut into modules (Mike's
order D3-1, roadmap D3): the text of every FAIL and FLAG, their order (flags first), and the machine line and exit code
after them. It runs `cover_runs.main()` on a made-up project at 10 frames a second, with every program replaced
(fake_cover_runs.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/card-overlays/test_cover_runs_check.py
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from fake_cover_runs import Demo, line, probe_command, run_of, seg

NO_FACE_WINDOWS = "the script has `[FACE]` lines but cues.json has no face windows: re-run cue_script.py with --spine"
NO_FACE_SCENE = ("the script has `[FACE]` lines but the spine has no full-camera scene (cue_script.py found none): "
                 "was the take recorded without switching OBS to the full-camera scene?")
VERTICAL_SET = (" (the VERTICAL card set: every card is rebuilt native 1080x1920 by its builder, never a scaled or cropped "
                "16:9 card; script.md 'The extras')")


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    return Demo(tmp_path, monkeypatch)


def said(demo: Demo, *options: str) -> tuple[int | str, list[str]]:
    """`--step check` -> its exit code and what it printed."""
    return demo.main("--step", "check", *options), demo.printed


def one_beat(demo: Demo, seconds: float) -> None:
    demo.cues(run_of("run-01", [5], seg("horse", 1.0, 1.0 + seconds, kind="whiteboard")))


def test_a_plan_with_nothing_wrong(demo: Demo) -> None:
    demo.still("kpi.png", 1)
    demo.cues(run_of("run-01", [5], seg("kpi", 1.0, 3.4)), run_of("run-02", [7], seg("kpi", 3.4, 6.0)))
    assert said(demo) == (0, ["COVER-RUNS PASS runs=2 cards=2 frames=50 faces=0"])
    assert demo.outside.commands == [probe_command("stream=r_frame_rate", demo.spine),
                                     probe_command("format=duration", demo.spine, stream=False)]


def test_everything_that_can_be_wrong_in_its_order(demo: Demo) -> None:
    """The flags come first, then the failures: the script lines, then run by run and card by card, then the face scenes. A
    card with no file is one failure, and nothing more is said about it: run-01's `gone.b` has a short window too."""
    demo.still("small.png", 1, size=(1464, 1080))
    demo.page("still-page.html", text="<p>no clock</p>")
    demo.beat("tall.mp4", 3, size="1080\n1920\n")
    demo.beat("long.mp4", 60)
    lines = [line(3, None, None), line(4, None, None), line(5, 1.0, 9.0), line(6, 8.0, 10.2), line(7, 12.0, 13.0),
             line(8, 13.0, 14.0, tag="SCREENSHARE"), line(9, None, None, tag="SCREENSHARE"), line(10, 14.0, 15.0, tag="FACE")]
    demo.cues(run_of("run-01", [5], seg("small", 1.0, 3.0), seg("gone", 3.0, 4.0), seg("gone", 4.0, 4.5, state="b"),
                     seg("gone", 4.5, 6.0, kind="animated-chart"), seg("gone", 6.0, 7.0, kind="whiteboard"),
                     seg("still-page", 7.0, 9.0, kind="animated-chart")),
              run_of("run-02", [6], seg("tall", 8.0, 8.5, kind="whiteboard"), seg("long", 8.5, 8.5, kind="whiteboard"),
                     seg("long", 8.5, 10.2, kind="whiteboard")), lines=lines)
    folders = ", ".join(str(demo.root / "assets" / d) for d in ("cards", "diagrams", "charts", "whiteboard"))
    cut = "it is cut at the window (re-time the beat to the cue)"
    assert said(demo) == (1, [
        "  FLAG  run-02: whiteboard beat tall is 0.3 s, its window 0.5 s: the last drawn frame is held (re-time the beat to "
        "the cue, CUE-REPORT.md section 6)",
        "  FLAG  run-02: card tall is up for only 0.50 s",
        f"  FLAG  run-02: whiteboard beat long is 6.0 s, its window 0.0 s: {cut}",
        "  FLAG  run-02: card long is up for only 0.00 s",
        f"  FLAG  run-02: whiteboard beat long is 6.0 s, its window 1.7 s: {cut}",
        "  FAIL  `[COVER]` script line(s) 3, 4 have no window (cue_script.py failed on them)",
        "  FAIL  script line 7 is a `[COVER]` line with a window but sits in no run",
        "  FAIL  run-01: small.png is 1464x1080, a cover is the full frame 1920x1080 (build it at that size)",
        f"  FAIL  run-01: no file `gone.png` for card gone in {folders}",
        f"  FAIL  run-01: no file `gone-b.png` for card gone.b in {folders}",
        f"  FAIL  run-01: no file `gone.html` for card gone in {folders}",
        f"  FAIL  run-01: no file `gone.mp4` for card gone in {folders}",
        "  FAIL  run-01: still-page.html has no window.setT(t): an animated chart is a TIME-DRIVEN page (card-overlays.md, "
        "kind clip)",
        "  FAIL  run-02 starts at 8.0 before the previous run ends (9.0)",
        "  FAIL  run-02 is 22 frames; card_overlays.py needs at least 24 (entrance + exit + 1 s). Make the line a "
        "screen-share line or merge it into a neighbour",
        "  FAIL  run-02: its card windows do not add up to the run ([5, 0, 17] vs 22)",
        "  FAIL  run-02: tall.mp4 is 1080x1920, a cover is the full frame 1920x1080 (render the beat at that size)",
        f"  FAIL  {NO_FACE_WINDOWS}",
        "COVER-RUNS FAIL runs=2 cards=9 frames=102 faces=0"])


def test_the_questions_about_a_beat(demo: Demo) -> None:
    beat = demo.beat("horse.mp4", 24)
    one_beat(demo, 2.4)
    assert said(demo)[0] == 0
    assert demo.outside.commands[2:] == [probe_command("stream=width,height", beat), probe_command("stream=nb_frames", beat)]


@pytest.mark.parametrize(("frames", "flags"), [
    (23, ["  FLAG  run-01: whiteboard beat horse is 2.3 s, its window 2.4 s: the last drawn frame is held (re-time the beat to "
          "the cue, CUE-REPORT.md section 6)"]),
    (24, []), (26, []),
    (27, ["  FLAG  run-01: whiteboard beat horse is 2.7 s, its window 2.4 s: it is cut at the window (re-time the beat to the "
          "cue)"])])
def test_a_beat_may_be_two_frames_longer_than_its_window(demo: Demo, frames: int, flags: list[str]) -> None:
    demo.beat("horse.mp4", frames)
    one_beat(demo, 2.4)
    assert said(demo) == (0, [*flags, "COVER-RUNS PASS runs=1 cards=1 frames=24 faces=0"])


def test_a_beat_ffprobe_can_not_count_has_no_frame(demo: Demo) -> None:
    del demo.outside.length[demo.beat("horse.mp4", 24)]
    one_beat(demo, 2.4)
    assert said(demo)[1][0].startswith("  FLAG  run-01: whiteboard beat horse is 0.0 s, its window 2.4 s: the last drawn")


@pytest.mark.parametrize(("t_out", "code"), [(3.4, 0), (3.34, 1)])
def test_a_run_holds_an_entrance_an_exit_and_a_second(demo: Demo, t_out: float, code: int) -> None:
    demo.still("kpi.png", 1)
    demo.cues(run_of("run-01", [5], seg("kpi", 1.0, t_out)))
    assert said(demo)[0] == code


@pytest.mark.parametrize(("change_at", "flags"), [(4.0, []), (3.9, ["  FLAG  run-01: card flow.b is up for only 0.90 s"])])
def test_a_card_is_up_for_a_second_at_least(demo: Demo, change_at: float, flags: list[str]) -> None:
    demo.still("kpi.png", 1)
    demo.still("flow-b.png", 2)
    demo.cues(run_of("run-01", [5], seg("flow", 3.0, change_at, state="b"), seg("kpi", change_at, 6.0)))
    assert said(demo) == (0, [*flags, "COVER-RUNS PASS runs=1 cards=2 frames=30 faces=0"])


@pytest.mark.parametrize("kind", ["card", "chart-still", "a kind of next year", None])
def test_a_card_of_any_other_kind_is_a_still(demo: Demo, kind: str | None) -> None:
    demo.still("kpi.png", 1)
    window = seg("kpi", 1.0, 3.4, kind=kind or "")
    if kind is None:
        del window["kind"]                                   # cues written before a card had a kind
    demo.cues(run_of("run-01", [5], window))
    assert said(demo) == (0, ["COVER-RUNS PASS runs=1 cards=1 frames=24 faces=0"])


def test_a_missing_line_may_be_allowed(demo: Demo) -> None:
    demo.still("kpi.png", 1)
    run = run_of("run-01", [5], seg("kpi", 1.0, 3.4))
    demo.cues(run, lines=[line(3, None, None), line(5, 1.0, 3.4)], allow_missing=True)
    assert said(demo) == (0, ["COVER-RUNS PASS runs=1 cards=1 frames=24 faces=0"])


@pytest.mark.parametrize(("cues", "wrong"), [
    ({}, [f"  FAIL  {NO_FACE_WINDOWS}"]),
    ({"face_windows": []}, [f"  FAIL  {NO_FACE_SCENE}"]),
    ({"face_windows": [[2.0, 5.0]]}, [])])
def test_face_lines_need_a_face_window(demo: Demo, cues: dict[str, Any], wrong: list[str]) -> None:
    """A line he did not say still counts as a face line."""
    demo.cues(lines=[line(5, None, None, tag="FACE")], **cues)
    verdict = f"COVER-RUNS {'FAIL' if wrong else 'PASS'} runs=0 cards=0 frames=0 faces={len(cues.get('face_windows', []))}"
    assert said(demo) == (1 if wrong else 0, [*wrong, verdict])


def circle_clip(demo: Demo, t_in: float, t_out: float) -> None:
    """What face_circle.py leaves behind for one circle."""
    folder = demo.root / "assets" / "face-circles"
    folder.mkdir(parents=True)
    (folder / "face-circle-1.mp4").write_text("a clip", encoding="utf-8")
    (folder / "face-circles.json").write_text(json.dumps({"circles": [{"file": "face-circle-1.mp4", "tIn": t_in, "tOut": t_out}]}), encoding="utf-8")


@pytest.mark.parametrize("cut_at", [None, (1.0, 3.0)])
def test_a_face_circle_without_the_clip_that_follows_him_fails(demo: Demo, cut_at: tuple[float, float] | None) -> None:
    """Never cut, or cut before the spine or the cues changed."""
    if cut_at:
        circle_clip(demo, *cut_at)
    demo.cues(lines=[line(5, 1.0, 4.0, tag="SCREENSHARE")], face_circles=[{"tIn": 1.0, "tOut": 4.0, "lines": [5]}])
    code, printed = said(demo)
    assert printed[1].startswith("  FAIL  script line(s) 5: no clip that follows his face from 1.00 to 4.00 s")
    assert (code, printed[-1]) == (1, "COVER-RUNS FAIL runs=0 cards=0 frames=0 faces=0")


def test_a_face_circle_is_said_because_nothing_here_draws_it(demo: Demo) -> None:
    circle_clip(demo, 1.0, 4.0)
    demo.cues(lines=[line(5, 1.0, 4.0, tag="SCREENSHARE")], face_circles=[{"tIn": 1.0, "tOut": 4.0, "lines": [5, 6]}])
    code, (flag, verdict) = said(demo)
    assert flag.startswith("  FLAG  script line(s) 5, 6: his face is in the circle from 1.00 to 4.00 s, and cover_runs.py doesn't draw it")
    assert (code, verdict) == (0, "COVER-RUNS PASS runs=0 cards=0 frames=0 faces=0")


def test_a_face_window_without_a_face_line_is_fine(demo: Demo) -> None:
    demo.cues(lines=[line(5, 1.0, 4.0, tag="SCREENSHARE")], face_windows=[])
    assert said(demo) == (0, ["COVER-RUNS PASS runs=0 cards=0 frames=0 faces=0"])


def test_the_vertical_cards_are_a_set_of_their_own(demo: Demo) -> None:
    demo.still("kpi.png", 1)                                 # the 16:9 card is no answer for the vertical cut
    demo.still("flow.png", 2, folder="assets/vertical/cards")
    demo.beat("horse.mp4", 24, folder="assets/vertical/whiteboard")
    demo.cues(run_of("run-01", [5], seg("kpi", 1.0, 3.0), seg("flow", 3.0, 5.0), seg("horse", 5.0, 7.4, kind="whiteboard")))
    folders = ", ".join(str(demo.root / "assets" / "vertical" / d) for d in ("cards", "diagrams", "charts", "whiteboard"))
    assert said(demo, "--vertical") == (1, [
        f"  FAIL  run-01: no file `kpi.png` for card kpi in {folders}{VERTICAL_SET}",
        "  FAIL  run-01: flow.png is 1920x1080, a cover is the full frame 1080x1920 (build it at that size)",
        "  FAIL  run-01: horse.mp4 is 1920x1080, a cover is the full frame 1080x1920 (render the beat at that size)",
        "COVER-RUNS FAIL runs=1 cards=3 frames=64 faces=0"])


def test_nothing_is_built_from_a_plan_that_fails(demo: Demo) -> None:
    demo.cues(run_of("run-01", [5], seg("gone", 1.0, 3.4)))
    for options in ([], ["--step", "build"], ["--step", "all"]):
        assert demo.main(*options) == 1
    assert [p.name for p in demo.overlays.iterdir()] == ["cues.json"] and not (demo.root / "_qa").exists()
