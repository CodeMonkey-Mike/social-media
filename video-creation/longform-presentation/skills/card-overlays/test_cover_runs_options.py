"""Pins cover_runs.py's command line while the script is cut into modules (Mike's order D3-1, roadmap D3): its help, how it
finds the spine, the deliverable, the deck and the card folders, which steps a `--step` runs, the render's command and the last
line that names the extras still owed. It runs `cover_runs.main()` on a made-up project with every program replaced
(fake_cover_runs.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/card-overlays/test_cover_runs_options.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pytest

import cover_runs
from fake_cover_runs import HERE, Demo, probe_command, run_of, seg

NO_SPINE = "no spine: pass --spine <final spine.mp4> (or run cue_script.py with --spine)"
HELP = """\
usage: cover_runs.py [-h] [--step {check,build,render,qa,all}] [--spine SPINE] [--out OUT] [--deck DECK] [--cards-dir CARDS_DIR] [--crf CRF] [--vertical] [--deck-rect DECK_RECT] [--cam-rect CAM_RECT] [--bg BG] cues

Build the cover runs of a scripted standard presentation video.

positional arguments:
  cues                  media/standard/<project>/overlays/cues.json (from cue_script.py)

options:
  -h, --help            show this help message and exit
  --step {check,build,render,qa,all}
  --spine SPINE         the FINAL spine (default: the one cue_script.py recorded)
  --out OUT             the deliverable, relative to overlays/ (default "../<project> FINAL-v1.mp4")
  --deck DECK           the deck HTML, relative to overlays/ (default "../<project>.html")
  --cards-dir CARDS_DIR
                        where the card stills / chart pages live (repeatable)
  --crf CRF             run clips are an intermediate: near-lossless by default
  --vertical            build the VERTICAL cut (1080x1920) from the same cues: the card set in assets/vertical/, the run clips in overlays/runs-v/, the spec overlays/cards-v.json, the deliverable '<project> VERTICAL-v1.mp4'
  --deck-rect DECK_RECT
                        --vertical: the slide area of the recording, x,y,w,h in spine pixels (default 0,0,1464,1080)
  --cam-rect CAM_RECT   --vertical: the webcam in the recording, x,y,w,h (default 1466,400,454,680), or `none`
  --bg BG               --vertical: the frame colour around the stacked recording (default 0x0a0c10)
"""


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    demo = Demo(tmp_path, monkeypatch)
    demo.cues()
    return demo


def spec(demo: Demo, *options: str, name: str = "cards.json") -> dict[str, Any]:
    """A build of no run -> the spec it wrote."""
    assert demo.main("--step", "build", *options) == 0
    return json.loads((demo.overlays / name).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- the options


def test_the_help(demo: Demo) -> None:
    demo.monkeypatch.setenv("COLUMNS", "250")
    assert demo.main("--help") == 0
    assert "\n".join(demo.printed) + "\n" == HELP


@pytest.mark.parametrize("option", ["--deck-rect", "--cam-rect", "--bg"])
def test_the_vertical_options_belong_to_the_vertical_cut(demo: Demo, option: str) -> None:
    assert demo.main(option, "none") == "--deck-rect / --cam-rect / --bg belong to --vertical"
    assert demo.outside.commands == []


def test_the_vertical_layout_is_taken_from_the_script_by_its_name() -> None:
    """longest-bear's `_previews/build_vertical.py` imports cover_runs for this one function."""
    assert cover_runs.stacked_panes({"x": 0, "y": 0, "w": 1464, "h": 1080}, {"x": 1472, "y": 400, "w": 448, "h": 680}) == [
        {"name": "deck", "src": {"x": 0, "y": 0, "w": 1464, "h": 1080}, "dst": {"x": 0, "y": 60, "w": 1080, "h": 796}},
        {"name": "webcam", "src": {"x": 1472, "y": 400, "w": 448, "h": 680}, "dst": {"x": 210, "y": 880, "w": 658, "h": 1000}}]


# ---------------------------------------------------------------- the spine


@pytest.mark.parametrize(("option", "cues", "saved", "expected"), [
    (True, True, True, "option.mp4"),
    (False, True, True, "cues.mp4"),
    (False, False, True, "saved.mp4"),
])
def test_the_spine_is_the_option_then_the_cues_then_the_old_spec(demo: Demo, option: bool, cues: bool, saved: bool,
                                                                 expected: str) -> None:
    """--spine is read from the folder the command runs in, the old spec's from overlays/."""
    here = demo.root / "somewhere"
    paths = {"option.mp4": here / "option.mp4", "cues.mp4": demo.root / "cues.mp4", "saved.mp4": demo.overlays / "saved.mp4"}
    for path in paths.values():
        demo.touch(path)
    demo.monkeypatch.chdir(here)
    demo.cues(spine=str(paths["cues.mp4"]) if cues else None)
    if saved:
        demo.write_json("cards.json", {"spine": "saved.mp4"})
    assert demo.main("--step", "check", *(["--spine", "option.mp4"] if option else [])) == 0
    assert demo.outside.commands == [probe_command("stream=r_frame_rate", paths[expected]),
                                     probe_command("format=duration", paths[expected], stream=False)]


@pytest.mark.parametrize(("own", "expected"), [(True, "own.mp4"), (False, "wide.mp4")])
def test_the_vertical_cut_finds_the_spine_in_its_own_spec_then_in_the_16_9_one(demo: Demo, own: bool, expected: str) -> None:
    for name in ("own.mp4", "wide.mp4"):
        demo.touch(demo.overlays / name)
    demo.cues(spine=None)
    demo.write_json("cards.json", {"spine": "wide.mp4"})
    demo.write_json("cards-v.json", {"spine": "own.mp4"} if own else {"note": "a spec with no spine yet"})
    assert demo.main("--step", "check", "--vertical") == 0
    assert demo.outside.commands[0] == probe_command("stream=r_frame_rate", demo.overlays / expected)


@pytest.mark.parametrize("why", ["nowhere", "only in the vertical spec", "the option is no file", "the old spec names no file"])
def test_no_spine(demo: Demo, why: str) -> None:
    demo.cues(spine=None)
    if why == "only in the vertical spec":
        demo.write_json("cards-v.json", {"spine": "../spine/demo EDIT.mp4"})
    if why == "the old spec names no file":
        demo.write_json("cards.json", {"spine": "../gone.mp4"})
    options = ["--spine", str(demo.root / "gone.mp4")] if why == "the option is no file" else []
    if options:
        demo.cues()                                          # the cues have a spine, and the option still wins
    assert demo.main(*options) == NO_SPINE
    assert demo.outside.commands == []


def test_a_spine_outside_the_project_is_written_with_its_whole_path(demo: Demo) -> None:
    spine = demo.touch(demo.root.parent / "shared" / "spine.mp4")
    assert spec(demo, "--spine", str(spine))["spine"] == str(spine).replace("\\", "/")


@pytest.mark.parametrize(("rate", "frames"), [("30/1", 72), ("30000/1001", 72), ("25/1", 60), ("60000/1001", 144)])
def test_the_frame_rate_is_a_whole_number(demo: Demo, rate: str, frames: int) -> None:
    demo.outside.rate = f"{rate}\n"
    demo.still("kpi.png", 1)
    demo.cues(run_of("run-01", [5], seg("kpi", 1.0, 3.4)))
    demo.main("--step", "check")
    assert demo.printed[-1] == f"COVER-RUNS PASS runs=1 cards=1 frames={frames} faces=0"


def test_a_run_ends_with_the_spine_at_the_latest(demo: Demo) -> None:
    demo.outside.duration = "3.000000\n"
    demo.still("kpi.png", 1)
    demo.cues(run_of("run-01", [5], seg("kpi", 0.5, 3.4)))
    demo.main("--step", "check")
    assert demo.printed[-1] == "COVER-RUNS PASS runs=1 cards=1 frames=25 faces=0"


# ---------------------------------------------------------------- the deliverable, the deck, the card folders


@pytest.mark.parametrize(("options", "old", "wide", "out", "deck"), [
    ([], None, None, "../demo FINAL-v1.mp4", "../demo.html"),
    ([], {"out": "../demo FINAL-v4.mp4", "deck": "../talk.html"}, None, "../demo FINAL-v4.mp4", "../talk.html"),
    (["--out", "../x.mp4", "--deck", "../y.html"], {"out": "../demo FINAL-v4.mp4", "deck": "../talk.html"}, None,
     "../x.mp4", "../y.html"),
    (["--vertical"], None, None, "../demo VERTICAL-v1.mp4", "../demo.html"),
    (["--vertical"], None, {"out": "../demo FINAL-v4.mp4", "deck": "../talk.html"}, "../demo VERTICAL-v1.mp4", "../talk.html"),
    (["--vertical"], {"out": "../demo VERTICAL-v2.mp4", "deck": "../tall.html"}, {"deck": "../talk.html"},
     "../demo VERTICAL-v2.mp4", "../tall.html"),
])
def test_the_deliverable_and_the_deck(demo: Demo, options: list[str], old: dict[str, str] | None, wide: dict[str, str] | None,
                                      out: str, deck: str) -> None:
    """The option, then the spec of the same cut, then (the deck alone) the 16:9 spec, then the project's name."""
    name = "cards-v.json" if "--vertical" in options else "cards.json"
    if wide:
        demo.write_json("cards.json", wide)
    if old:
        demo.write_json(name, old)
    written = spec(demo, *options, name=name)
    assert (written["out"], written["deck"]) == (out, deck)


def test_a_card_is_looked_up_in_four_folders_in_order(demo: Demo) -> None:
    """The first folder that has the file wins. A page is as good in the first folder as in charts/."""
    demo.page("kpi.html", folder="assets/cards", text="no clock")
    demo.page("kpi.html", folder="assets/charts")
    demo.cues(run_of("run-01", [5], seg("kpi", 1.0, 3.4, kind="animated-chart")))
    assert demo.main("--step", "check") == 1
    (demo.root / "assets" / "cards" / "kpi.html").unlink()
    assert demo.main("--step", "check") == 0


def test_cards_dir_replaces_the_folders(demo: Demo) -> None:
    demo.still("kpi.png", 1)
    demo.cues(run_of("run-01", [5], seg("kpi", 1.0, 3.4)))
    demo.monkeypatch.chdir(demo.root)
    assert demo.main("--step", "check", "--cards-dir", "one", "--cards-dir", "two") == 1
    assert demo.printed[0] == f"  FAIL  run-01: no file `kpi.png` for card kpi in {demo.root / 'one'}, {demo.root / 'two'}"
    assert demo.main("--step", "check", "--cards-dir", "one", "--cards-dir", "assets/cards") == 0


# ---------------------------------------------------------------- the render, and what is still owed


def test_the_render_is_the_unchanged_card_overlays(demo: Demo) -> None:
    assert demo.main("--step", "render") == 0
    assert demo.outside.commands[2:] == [
        [sys.executable, "-u", str(HERE / "card_overlays.py"), str(demo.overlays / "cards.json"), "--step", "render"]]
    assert demo.outside.options[2:] == [{}] and demo.printed == []


def test_a_render_that_fails_passes_its_exit_code_on(demo: Demo) -> None:
    demo.outside.codes["card_overlays.py"] = 5
    assert demo.main("--step", "render") == 5


def test_all_the_steps_in_order(demo: Demo) -> None:
    """Without --step: check, build, the machine line, render, qa."""
    demo.touch(demo.root / "demo FINAL-v1.mp4")
    demo.still("kpi.png", 1)
    demo.cues(run_of("run-01", [5], seg("kpi", 1.0, 4.0)), extras={"yt_post": True})
    assert demo.main() == 0
    assert demo.printed == ["  run-01: 30 frames, 1 card window(s): kpi", f"WROTE {demo.overlays / 'cards.json'} (1 run(s))",
                            "COVER-RUNS PASS runs=1 cards=1 frames=30 faces=0",
                            f"qa sheet -> {demo.root / '_qa' / 'demo-FINAL-v1-cover-cards-sheet.png'} (1 card window(s))",
                            "LEAK-CHECK PASS samples=1 min_psnr=99.0",
                            f"EXTRAS named in the script header, still to make: {POST_OWED}"]
    tools = [Path(c[2]).name if c[0] == sys.executable else c[0] for c in demo.outside.commands]
    assert tools == ["ffprobe", "ffprobe", "ffmpeg", "ffprobe", "card_overlays.py", "ffmpeg", "ffmpeg", "ffmpeg"]


VERTICAL_OWED = "the VERTICAL cut (this command again with --vertical)"
SHORT_OWED = ("the 30 s SHORT, after the vertical (run.py short --project <this project folder> --seconds 30: script.md "
              "'The extras')")
POST_OWED = "the YT post, once the video is live (run.py ytpost --project <this project folder> --url <link>)"


@pytest.mark.parametrize(("extras", "owed"), [
    ({"vertical": True, "short": 30, "yt_post": True}, [VERTICAL_OWED, SHORT_OWED, POST_OWED]),
    ({"vertical": True, "short": 0, "yt_post": False}, [VERTICAL_OWED]),
    ({"yt_post": True}, [POST_OWED]),
    ({"short": 30}, [SHORT_OWED]),
    ({"vertical": False, "short": 0, "yt_post": False}, []),
    ({}, []), (None, []),
])
def test_the_extras_still_owed(demo: Demo, extras: dict[str, Any] | None, owed: list[str]) -> None:
    demo.cues(extras=extras)
    assert demo.main("--step", "render") == 0
    assert demo.printed == (["EXTRAS named in the script header, still to make: " + "; ".join(owed)] if owed else [])


@pytest.mark.parametrize(("options", "named"), [
    (["--step", "check"], False), (["--step", "build"], False), (["--step", "render"], True), (["--step", "qa"], True), ([], True),
    (["--step", "render", "--vertical"], False), (["--vertical"], False)])
def test_when_the_extras_are_named(demo: Demo, options: list[str], named: bool) -> None:
    """After a render or a QA of the 16:9 cut, never for the vertical one."""
    demo.cues(extras={"vertical": True})
    demo.touch(demo.root / "demo FINAL-v1.mp4")
    demo.touch(demo.root / "demo VERTICAL-v1.mp4")
    demo.write_json("cards.json", {"out": "../demo FINAL-v1.mp4"})
    demo.write_json("cards-v.json", {"out": "../demo VERTICAL-v1.mp4"})
    assert demo.main(*options) == 0
    assert (f"EXTRAS named in the script header, still to make: {VERTICAL_OWED}" in demo.printed) == named
