"""Pins `cover_runs.py --vertical`, the 1080x1920 cut from the same cues, while the script is cut into modules (Mike's order
D3-1, roadmap D3): how the screen-share scenes are re-stacked, the run clips, the spec and the pictures of the vertical cut,
and that none of it touches the 16:9 files. It runs `cover_runs.main()` on a made-up project at 10 frames a second, with
every program replaced (fake_cover_runs.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/card-overlays/test_cover_runs_vertical.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pytest

from fake_cover_runs import CROP, HERE, Demo, Grab, flat, grab_command, line, pictures, probe_command, run_of, scene, seg, words_drawn

DECK, CAM = {"x": 0, "y": 0, "w": 1464, "h": 1080}, {"x": 1466, "y": 400, "w": 454, "h": 680}
STANDARD = [{"name": "deck", "src": DECK, "dst": {"x": 0, "y": 60, "w": 1080, "h": 796}},
            {"name": "webcam", "src": CAM, "dst": {"x": 206, "y": 880, "w": 668, "h": 1000}}]


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    demo = Demo(tmp_path, monkeypatch)
    demo.cues()
    return demo


def layout(demo: Demo, *options: str) -> dict[str, Any]:
    """A vertical build of no run -> the layout in the spec it wrote."""
    assert demo.main("--vertical", "--step", "build", *options) == 0
    return json.loads((demo.overlays / "cards-v.json").read_text(encoding="utf-8"))["layout"]


def pane(name: str, src: tuple[int, int, int, int], dst: tuple[int, int, int, int]) -> dict[str, Any]:
    return {"name": name, "src": dict(zip("xywh", src)), "dst": dict(zip("xywh", dst))}


# ---------------------------------------------------------------- the layout


def test_the_standard_layout(demo: Demo) -> None:
    assert layout(demo) == {"w": 1080, "h": 1920, "bg": "0x0a0c10", "panes": STANDARD}
    assert demo.outside.commands == [probe_command("stream=r_frame_rate", demo.spine),
                                     probe_command("format=duration", demo.spine, stream=False),
                                     probe_command("stream=width,height", demo.spine)]


@pytest.mark.parametrize(("options", "panes"), [
    (["--deck-rect", "0, 0, 1370, 1080", "--cam-rect", "1372,400,548,680"],
     [pane("deck", (0, 0, 1370, 1080), (0, 60, 1080, 850)), pane("webcam", (1372, 400, 548, 680), (158, 934, 762, 946))]),
    (["--cam-rect", "1500,700,200,200"], [STANDARD[0], pane("webcam", (1500, 700, 200, 200), (390, 880, 300, 300))]),  # 1.5x
    (["--cam-rect", "0,880,1000,200"], [STANDARD[0], pane("webcam", (0, 880, 1000, 200), (0, 880, 1080, 216))]),    # its width
    (["--cam-rect", "none"], STANDARD[:1]), (["--cam-rect", " NONE "], STANDARD[:1]),
])
def test_the_rectangles_of_another_recording(demo: Demo, options: list[str], panes: list[dict[str, Any]]) -> None:
    assert layout(demo, *options)["panes"] == panes


def test_a_saved_layout_is_used_again(demo: Demo) -> None:
    layout(demo, "--deck-rect", "0,0,1370,1080", "--cam-rect", "1372,400,548,680", "--bg", "0x123456")
    first = json.loads((demo.overlays / "cards-v.json").read_text(encoding="utf-8"))["layout"]
    assert first["bg"] == "0x123456" and layout(demo) == first
    assert layout(demo, "--bg", "white", "--cam-rect", "none") == {**first, "bg": "white", "panes": first["panes"][:1]}


def test_a_layout_saved_without_a_webcam_stays_without_one(demo: Demo) -> None:
    layout(demo, "--cam-rect", "none")
    assert layout(demo)["panes"] == STANDARD[:1]
    assert layout(demo, "--cam-rect", "1466,400,454,680")["panes"] == STANDARD


@pytest.mark.parametrize(("saved", "webcam"), [({}, True), (None, True), ({"bg": "red"}, False), ({"bg": "red", "panes": []}, False)])
def test_an_empty_layout_is_no_layout(demo: Demo, saved: dict[str, Any] | None, webcam: bool) -> None:
    demo.write_json("cards-v.json", {"layout": saved})
    written = layout(demo)
    assert written["panes"] == STANDARD[:2 if webcam else 1]
    assert written["bg"] == ("red" if saved else "0x0a0c10")


@pytest.mark.parametrize("option", ["--deck-rect", "--cam-rect"])
@pytest.mark.parametrize("text", ["0,0,1464", "0,0,14.5,10", "a deck", "1,2,3,4,5"])
def test_a_rectangle_is_four_numbers(demo: Demo, option: str, text: str) -> None:
    """It stops before the spine's size is asked for."""
    assert demo.main("--vertical", option, text) == f"a rectangle is x,y,w,h in spine pixels, got '{text}'"
    assert len(demo.outside.commands) == 2


@pytest.mark.parametrize(("options", "wrong"), [
    (["--deck-rect", "0,0,1922,1080"], "deck rectangle {'x': 0, 'y': 0, 'w': 1922, 'h': 1080}"),
    (["--deck-rect", "0,2,1920,1080"], "deck rectangle {'x': 0, 'y': 2, 'w': 1920, 'h': 1080}"),
    (["--deck-rect", "0,0,0,1080"], "deck rectangle {'x': 0, 'y': 0, 'w': 0, 'h': 1080}"),
    (["--cam-rect=-2,0,100,100"], "webcam rectangle {'x': -2, 'y': 0, 'w': 100, 'h': 100}"),
    (["--cam-rect", "0,0,100,0"], "webcam rectangle {'x': 0, 'y': 0, 'w': 100, 'h': 0}"),
    (["--deck-rect", "0,0,1922,1080", "--cam-rect", "0,0,100,0"], "deck rectangle {'x': 0, 'y': 0, 'w': 1922, 'h': 1080}")])
def test_a_rectangle_fits_the_spine(demo: Demo, options: list[str], wrong: str) -> None:
    assert demo.main("--vertical", *options) == f"the {wrong} does not fit the 1920x1080 spine"
    assert len(demo.outside.commands) == 3


# ---------------------------------------------------------------- the build


def test_a_vertical_run(demo: Demo) -> None:
    """The same moves at 1080x1920, from the vertical card set, in files of their own."""
    cards = "assets/vertical/cards"
    for name, seed in (("kpi.png", 1), ("kpi-b.png", 2), ("flow.png", 3)):
        demo.still(name, seed, folder=cards, size=(1080, 1920))
    page = demo.page("curve.html", folder="assets/vertical/charts")
    beat = demo.beat("horse.mp4", 8, folder="assets/vertical/whiteboard", size="1080\n1920\n")
    demo.cues(run_of("run-01", [5], seg("kpi", 1.0, 2.0), seg("kpi", 2.0, 3.0, state="b"), seg("flow", 3.0, 4.5),
                     seg("curve", 4.5, 6.0, kind="animated-chart"), seg("horse", 6.0, 7.0, kind="whiteboard")))
    wide = demo.write_json("cards.json", {"out": "../demo FINAL-v2.mp4", "deck": "../talk.html"}).read_bytes()
    assert demo.main("--vertical", "--step", "build") == 0
    runs = demo.overlays / "runs-v"
    out, chart = runs / "run-01.mp4", runs / "_run-01-03-curve.mp4"
    assert demo.outside.commands[2:] == [
        probe_command("stream=width,height", demo.spine), probe_command("stream=width,height", beat), probe_command("stream=nb_frames", beat),
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "10", "-i", "-", "-an",
         "-c:v", "libx264", "-crf", "10", "-preset", "fast", "-pix_fmt", "yuv444p", "-g", "5", str(out)],
        [sys.executable, "-u", str(HERE / "html_clip.py"), str(page), "--frames", "15", "--fps", "10", "--size", "1080x1920",
         "--crf", "10", "--out", str(chart)],
        ["ffmpeg", "-v", "error", "-i", str(chart), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        ["ffmpeg", "-v", "error", "-i", str(beat), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        probe_command("stream=nb_frames", out)]
    (encoder,) = demo.outside.encoders
    assert (encoder.frames, encoder.sizes) == (60, {1080 * 1920 * 3}) and encoder.print == "0ee22a2b8c62ad14"
    assert '"fps": 10, "size": [1080, 1920], "crf": 10' in (runs / "run-01.json").read_text(encoding="utf-8")
    assert not (demo.overlays / "runs").exists() and (demo.overlays / "cards.json").read_bytes() == wide
    assert (demo.overlays / "cards-v.json").read_bytes().decode("utf-8").startswith("""{
 "deck": "../talk.html",
 "spine": "../spine/demo EDIT.mp4",
 "out": "../demo VERTICAL-v1.mp4",
 "layout": {
  "w": 1080,
  "h": 1920,
  "bg": "0x0a0c10",
  "panes": [
   {
    "name": "deck",
""")
    spec = json.loads((demo.overlays / "cards-v.json").read_text(encoding="utf-8"))
    assert list(spec) == ["deck", "spine", "out", "layout", "cards"] and spec["cards"][0]["src"] == "runs-v/run-01.mp4"


def test_the_vertical_face_crop_is_its_own(demo: Demo) -> None:
    demo.cues(lines=[line(3, 12.0, 15.0, tag="FACE")], face_windows=[[12.0, 15.5]])
    wide = demo.write_json("face-reframe.json", {"crop": {"x": 1}}).read_bytes()
    assert demo.main("--vertical", "--step", "build") == 0
    assert demo.outside.measured == [(demo.spine, [[12.0, 15.5]], 1080, 1920, {"qa_dir": demo.root / "_qa"})]
    assert (demo.overlays / "face-reframe.json").read_bytes() == wide
    assert json.loads((demo.overlays / "face-reframe-v.json").read_text(encoding="utf-8"))["key"]["out"] == [1080, 1920]
    spec = json.loads((demo.overlays / "cards-v.json").read_text(encoding="utf-8"))
    assert list(spec) == ["deck", "spine", "out", "layout", "face_reframe", "cards"] and spec["face_reframe"]["crop"] == CROP
    assert demo.printed[0] == "  measuring the face crop on 1 face window(s) (1080x1920)"


def test_the_vertical_render_reads_the_vertical_spec(demo: Demo) -> None:
    assert demo.main("--vertical", "--step", "render") == 0
    assert demo.outside.commands[3:] == [
        [sys.executable, "-u", str(HERE / "card_overlays.py"), str(demo.overlays / "cards-v.json"), "--step", "render"]]


# ---------------------------------------------------------------- the QA


def a_vertical_to_look_at(demo: Demo) -> Path:
    """One run, two screen-share scenes, one never said, a spliced clip and a face scene; every frame can be read."""
    demo.cues(run_of("run-01", [5], seg("kpi", 1.0, 3.0), seg("flow", 3.0, 5.0)),
              lines=[line(5, 1.0, 5.0), line(6, 5.0, 8.0, tag="SCREENSHARE"), line(7, None, None, tag="SCREENSHARE"),
                     line(8, 9.0, 10.5, tag="SCREENSHARE"), line(9, 20.0, 24.0, tag="FACE")],
              inserts=[{"id": "CLIP-BOTTOM", "at": 10.5, "dur": 2.0, "clips": [{"start": 10.5, "dur": 2.0}]}],
              face_windows=[[20.0, 24.0]])
    demo.write_json("cards-v.json", {"out": "../demo VERTICAL-v1.mp4", "layout": {"panes": STANDARD}})
    demo.write_json("face-reframe-v.json", {"crop": {"x": 700, "y": 0, "w": 608, "h": 1080}})
    demo.outside.picture = lambda g: flat()(g) if (g.w, g.h) in ((270, 480), (480, 270)) else scene(g)
    return demo.touch(demo.root / "demo VERTICAL-v1.mp4")


def test_the_frames_of_the_vertical_qa(demo: Demo) -> None:
    video = a_vertical_to_look_at(demo)
    assert demo.main("--vertical", "--step", "qa") == 0
    tile, spine = "scale=216:384", demo.spine
    asked = [c for c in demo.outside.commands[3:] if "scale=270:480" not in c[-6]]
    assert asked == [
        grab_command(video, "2.0000", tile), grab_command(video, "4.0000", tile),
        grab_command(video, "6.5000", tile), grab_command(video, "9.7500", tile),
        probe_command("stream=width,height", spine), grab_command(spine, "6.5000", "scale=960:540"), grab_command(video, "6.5000", "scale=304:540"),
        grab_command(video, "11.5000", tile),
        probe_command("stream=width,height", spine), grab_command(spine, "22.0000", "scale=960:540"),
        grab_command(video, "22.0000", "scale=304:540"), grab_command(video, "22.0000", tile)]
    leaks = [g for g in demo.outside.grabs if (g.w, g.h) == (270, 480)]
    assert len(leaks) == 14 and {g.crop for g in leaks if g.path == video} == {"1080:1920:0:0"}
    assert {g for g in leaks if g.path != video} == {
        Grab(demo.overlays / "runs-v" / "run-01.mp4", f"{(i + 0.5) / 10:.4f}", "", 270, 480) for i in (19, 20, 21, 23, 26, 30, 31)}


def test_the_pictures_of_the_vertical_qa(demo: Demo) -> None:
    a_vertical_to_look_at(demo)
    drawn = words_drawn(demo.monkeypatch)
    assert demo.main("--vertical", "--step", "qa") == 0
    assert drawn == [
        ("run-01 kpi 2.00s", (6, 4), "white"), ("run-01 flow 4.00s", (6, 4), "white"),
        ("screen-share L6 6.50s", (6, 4), "yellow"), ("screen-share L8 9.75s", (6, 4), "yellow"),
        ("deck", (8.0, 6.0), "lime"), ("webcam", (741.0, 206.0), "yellow"),
        ("CLIP-BOTTOM clip 1 11.50s", (6, 4), "orange"),
        ("face 1: 20.00-24.00 s", (8, 6), "yellow"), ("face 1 22.00s", (6, 4), "lime")]
    assert pictures(demo.root / "_qa") == {
        "demo-VERTICAL-v1-cover-cards-sheet.png": (8 * 216, 384, "7d88e6fb4e0388ab"),
        "demo-VERTICAL-v1-face-proof.png": (960 + 12 + 304, 540, "55c0e9a6459969fa"),
        "demo-VERTICAL-v1-layout-proof.png": (960 + 12 + 304, 540, "b3df00d028f662bf")}
    qa = demo.root / "_qa"
    assert demo.printed == [
        f"layout proof -> {qa / 'demo-VERTICAL-v1-layout-proof.png'} (the rectangles on the recording at 6.50 s, and the "
        "vertical frame they make)",
        f"face proof -> {qa / 'demo-VERTICAL-v1-face-proof.png'} (the crop on the recording, and the frame it makes, per "
        "face window)",
        f"qa sheet -> {qa / 'demo-VERTICAL-v1-cover-cards-sheet.png'} (2 card window(s) + 4 screen-share / face scene(s))",
        "LEAK-CHECK PASS samples=7 min_psnr=99.0"]


@pytest.mark.parametrize("unread", ["the recording", "the vertical"])
def test_a_layout_proof_that_can_not_be_read_is_left_out(demo: Demo, unread: str) -> None:
    video = a_vertical_to_look_at(demo)
    readable, gone = demo.outside.picture, demo.spine if unread == "the recording" else video
    demo.outside.picture = lambda g: b"" if g.path == gone and g.h == 540 else readable(g)
    assert demo.main("--vertical", "--step", "qa") == 0
    assert list(pictures(demo.root / "_qa")) == ["demo-VERTICAL-v1-cover-cards-sheet.png"]


def test_the_16_9_qa_has_no_layout_proof_and_no_screen_share_tile(demo: Demo) -> None:
    a_vertical_to_look_at(demo)
    demo.touch(demo.root / "demo FINAL-v1.mp4")
    demo.write_json("cards.json", {"out": "../demo FINAL-v1.mp4"})
    assert demo.main("--step", "qa") == 0
    assert sorted(pictures(demo.root / "_qa")) == ["demo-FINAL-v1-cover-cards-sheet.png", "demo-FINAL-v1-face-proof.png"]
    assert demo.printed[1].endswith("(2 card window(s) + 2 screen-share / face scene(s))")
