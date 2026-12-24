"""Pins what `cover_runs.py --step qa` does with the 16:9 FINAL, while the script is cut into modules (Mike's order D3-1,
roadmap D3): the frames it asks for, the pictures it leaves in _qa/ (the contact sheet and the face proof) and the words on
them, and the leak check with its exit code. It runs `cover_runs.main()` on a made-up project at 10 frames a second, with
every program replaced (fake_cover_runs.py). The words are recorded, not drawn, so no picture hangs on the font. The leak
check asks for its frames four at a time, so they are compared as a set.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/card-overlays/test_cover_runs_qa.py
"""
from __future__ import annotations

from pathlib import Path

import pytest

from fake_cover_runs import CROP, Demo, Grab, flat, grab_command, line, pictures, probe_command, run_of, scene, seg, words_drawn

LEAK_SIZE = (480, 270)


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    demo = Demo(tmp_path, monkeypatch)
    demo.touch(demo.root / "demo FINAL-v2.mp4")
    demo.write_json("cards.json", {"out": "../demo FINAL-v2.mp4"})
    demo.outside.picture = lambda g: flat()(g) if (g.w, g.h) == LEAK_SIZE else scene(g)
    return demo


def final(demo: Demo) -> Path:
    return demo.root / "demo FINAL-v2.mp4"


def one_change(demo: Demo) -> None:
    """One run of 40 frames, from 1.0 s, whose card changes at its frame 20: 7 frames for the leak check."""
    demo.cues(run_of("run-01", [5], seg("kpi", 1.0, 3.0), seg("flow", 3.0, 5.0, state="b", kind="chart-still")))


def everything(demo: Demo) -> None:
    """Two runs, two spliced clips and two face scenes: seven tiles, on two rows."""
    demo.cues(run_of("run-01", [5], seg("kpi", 1.0, 3.0), seg("flow", 3.0, 5.0, state="b", kind="chart-still")),
              run_of("run-02", [9], seg("kpi", 10.0, 12.4)),
              lines=[line(5, 1.0, 5.0), line(7, 5.0, 10.0, tag="SCREENSHARE"), line(9, 10.0, 12.4), line(12, 20.0, 24.0, tag="FACE")],
              inserts=[{"id": "CLIP-BOTTOM", "at": 12.4, "dur": 4.0,
                        "clips": [{"start": 12.4, "dur": 2.0}, {"start": 14.4, "dur": 2.0}]}],
              face_windows=[[20.0, 24.0], [26.0, 28.5]])


# ---------------------------------------------------------------- the pictures Mike opens


def test_the_frames_the_pictures_are_made_of(demo: Demo) -> None:
    """One tile per card window, per spliced clip and per face scene. A face scene is asked for three times: as recorded, in
    the FINAL beside it, and as a tile."""
    everything(demo)
    assert demo.main("--step", "qa") == 0
    tile, wide, video, spine = "scale=384:216", "scale=960:540", final(demo), demo.spine
    asked = [c for c in demo.outside.commands[2:] if "scale=480:270" not in c[-6]]
    assert asked == [
        grab_command(video, "2.0000", tile), grab_command(video, "4.0000", tile), grab_command(video, "11.2000", tile),
        grab_command(video, "13.4000", tile), grab_command(video, "15.4000", tile),
        probe_command("stream=width,height", spine),
        grab_command(spine, "22.0000", wide), grab_command(video, "22.0000", wide), grab_command(video, "22.0000", tile),
        grab_command(spine, "27.2500", wide), grab_command(video, "27.2500", wide), grab_command(video, "27.2500", tile)]
    assert demo.outside.options[-1] == {"capture_output": True}


def test_the_pictures(demo: Demo) -> None:
    everything(demo)
    demo.write_json("face-reframe.json", {"crop": CROP})
    drawn = words_drawn(demo.monkeypatch)
    assert demo.main("--step", "qa") == 0
    assert drawn == [
        ("run-01 kpi 2.00s", (6, 4), "white"), ("run-01 flow.b 4.00s", (6, 4), "white"), ("run-02 kpi 11.20s", (6, 4), "white"),
        ("CLIP-BOTTOM clip 1 13.40s", (6, 4), "orange"), ("CLIP-BOTTOM clip 2 15.40s", (6, 4), "orange"),
        ("face 1: 20.00-24.00 s", (8, 6), "yellow"), ("face 1 22.00s", (6, 4), "lime"),
        ("face 2: 26.00-28.50 s", (8, 6), "yellow"), ("face 2 27.25s", (6, 4), "lime")]
    assert pictures(demo.root / "_qa") == {
        "demo-FINAL-v2-cover-cards-sheet.png": (5 * 384, 2 * 216, "696e4b17236599f8"),
        "demo-FINAL-v2-face-proof.png": (960 + 12 + 960, 2 * 540, "b9409fd1b79c6027")}
    assert demo.printed == [
        f"face proof -> {demo.root / '_qa' / 'demo-FINAL-v2-face-proof.png'} (the crop on the recording, and the frame it "
        "makes, per face window)",
        f"qa sheet -> {demo.root / '_qa' / 'demo-FINAL-v2-cover-cards-sheet.png'} (3 card window(s) + 4 screen-share / face "
        "scene(s))",
        "LEAK-CHECK PASS samples=7 min_psnr=99.0"]


@pytest.mark.parametrize(("cards", "rows"), [(4, 1), (5, 1), (6, 2)])
def test_a_row_of_the_sheet_holds_five_tiles(demo: Demo, cards: int, rows: int) -> None:
    demo.cues(run_of("run-01", [5], *[seg(f"c{i}", 1.0 + i, 2.0 + i) for i in range(cards)]))
    assert demo.main("--step", "qa") == 0
    assert pictures(demo.root / "_qa")["demo-FINAL-v2-cover-cards-sheet.png"][:2] == (5 * 384, rows * 216)


def test_the_face_proof_without_a_measured_crop_has_no_rectangle(demo: Demo) -> None:
    demo.cues(face_windows=[[20.0, 24.0]])
    words_drawn(demo.monkeypatch)
    assert demo.main("--step", "qa") == 0
    assert pictures(demo.root / "_qa")["demo-FINAL-v2-face-proof.png"] == (1932, 540, "ffc94b66ca2affd2")


def test_a_frame_that_can_not_be_read_is_a_black_tile_with_its_words(demo: Demo) -> None:
    one_change(demo)
    demo.outside.picture = lambda g: b"\1\2" if g.t == "2.0000" else scene(g) if g.w == 384 else flat()(g)
    drawn = words_drawn(demo.monkeypatch)
    assert demo.main("--step", "qa") == 0
    assert [w for w, _, _ in drawn] == ["run-01 kpi 2.00s", "run-01 flow.b 4.00s"]
    assert pictures(demo.root / "_qa") == {"demo-FINAL-v2-cover-cards-sheet.png": (5 * 384, 216, "e2c13af1e954a7c3")}
    assert demo.printed[0].endswith("(2 card window(s))")


def test_a_face_scene_that_can_not_be_read_is_left_out(demo: Demo) -> None:
    """Of the recording or of the FINAL: no proof row and no tile. With none left there is no proof at all."""
    demo.cues(face_windows=[[20.0, 24.0], [26.0, 28.5]])
    drawn = words_drawn(demo.monkeypatch)
    demo.outside.picture = lambda g: b"" if g.path == demo.spine and g.t == "22.0000" else scene(g)
    assert demo.main("--step", "qa") == 0
    assert [w for w, _, _ in drawn] == ["face 2: 26.00-28.50 s", "face 2 27.25s"]
    assert pictures(demo.root / "_qa")["demo-FINAL-v2-face-proof.png"][:2] == (1932, 540)
    demo.outside.picture = lambda g: b"" if g.path == final(demo) else scene(g)
    assert demo.main("--step", "qa") == 0
    assert demo.printed == ["LEAK-CHECK PASS samples=0 min_psnr=99.0"]


def test_a_recording_of_another_shape_keeps_its_shape_in_the_proof(demo: Demo) -> None:
    demo.outside.size[demo.spine] = "1280\n800\n"
    demo.cues(face_windows=[[20.0, 24.0]])
    demo.write_json("face-reframe.json", {"crop": CROP})
    words_drawn(demo.monkeypatch)
    assert demo.main("--step", "qa") == 0
    assert pictures(demo.root / "_qa")["demo-FINAL-v2-face-proof.png"] == (960 + 12 + 1067, 600, "1555e3f73f142b97")


def test_no_final_to_look_at(demo: Demo) -> None:
    """The FINAL is the one the spec names, whatever --out says."""
    one_change(demo)
    final(demo).unlink()
    demo.touch(demo.root / "other.mp4")
    assert demo.main("--step", "qa", "--out", "../other.mp4") == f"no FINAL to QA: {final(demo)}"
    assert not (demo.root / "_qa").exists()


# ---------------------------------------------------------------- the leak check


def leak_grabs(demo: Demo) -> list[Grab]:
    return [g for g in demo.outside.grabs if (g.w, g.h) == LEAK_SIZE]


def test_the_frames_the_leak_check_compares(demo: Demo) -> None:
    """The middle of each card window and the frames round a card change, but not the run's own fade in (13 frames) and fade
    out (5): the FINAL, cut to the cover's area, against the run's clip."""
    one_change(demo)
    assert demo.main("--step", "qa") == 0
    clip, frames = demo.overlays / "runs" / "run-01.mp4", (19, 20, 21, 23, 26, 30, 31)
    grabs = leak_grabs(demo)
    assert len(grabs) == 14
    assert set(grabs) == {Grab(final(demo), f"{(10 + i + 0.5) / 10:.4f}", "1920:1080:0:0", 480, 270) for i in frames} \
        | {Grab(clip, f"{(i + 0.5) / 10:.4f}", "", 480, 270) for i in frames}
    assert demo.printed[-1] == "LEAK-CHECK PASS samples=7 min_psnr=99.0"


def test_the_first_and_the_last_frame_the_leak_check_may_take(demo: Demo) -> None:
    """Of a run of 24 frames, frame 13 and frame 18: the middle of a window of 14 from frame 6, and the frame 1 past a change
    at frame 17."""
    demo.cues(run_of("run-01", [5], seg("a", 1.0, 1.6), seg("b", 1.6, 3.0), seg("c", 3.0, 3.4)),
              run_of("run-02", [7], seg("a", 5.0, 6.7), seg("b", 6.7, 7.4)))
    demo.main("--step", "qa")
    runs = {n: sorted({int(float(g.t) * 10) for g in leak_grabs(demo) if g.path.name == f"run-{n}.mp4"}) for n in ("01", "02")}
    assert runs == {"01": [13, 17], "02": [16, 17, 18]}


def shades(share: float) -> bytes:
    """A frame in which that share of the values is 9 and the rest 8. Against black: 30.0 dB at a share of 0.0603."""
    n = 480 * 270 * 3
    nines = round(n * share)
    return bytes([9]) * nines + bytes([8]) * (n - nines)


@pytest.mark.parametrize(("share", "code", "lines"), [
    (0.0590, 0, ["LEAK-CHECK PASS samples=1 min_psnr=30.0"]),
    (0.0610, 1, ["  LEAK  run-01 frame 15 (2.50 s): 30.0 dB", "LEAK-CHECK FAIL samples=1 min_psnr=30.0"]),
    (0.1500, 1, ["  LEAK  run-01 frame 15 (2.50 s): 29.9 dB", "LEAK-CHECK FAIL samples=1 min_psnr=29.9"]),
])
def test_a_leak_starts_just_under_30_db(demo: Demo, share: float, code: int, lines: list[str]) -> None:
    demo.cues(run_of("run-01", [5], seg("kpi", 1.0, 4.0)))
    demo.outside.picture = lambda g: shades(share) if g.path == final(demo) and g.w == 480 else flat(0)(g)
    assert demo.main("--step", "qa") == code
    assert demo.printed[-len(lines):] == lines


@pytest.mark.parametrize(("matches", "asked", "code"), [
    ("1.5500", ["1.5500"], 0), ("1.4500", ["1.5500", "1.4500"], 0), ("1.6500", ["1.5500", "1.4500", "1.6500"], 0),
    ("1.7500", ["1.5500", "1.4500", "1.6500"], 1)])
def test_the_run_clip_may_be_one_frame_off(demo: Demo, matches: str, asked: list[str], code: int) -> None:
    """The same frame first, then the one before, then the one after; the first that matches ends the search."""
    demo.cues(run_of("run-01", [5], seg("kpi", 1.0, 4.0)))
    demo.outside.picture = lambda g: flat(0)(g) if g.path != final(demo) and g.t != matches else flat(200)(g)
    assert demo.main("--step", "qa") == code
    assert [g.t for g in leak_grabs(demo) if g.path != final(demo)] == asked


def test_frames_that_can_not_be_read(demo: Demo) -> None:
    """Of the FINAL: no sample. Of the run's clip: nothing matches, a leak at -1.0 dB."""
    demo.cues(run_of("run-01", [5], seg("kpi", 1.0, 4.0)))
    demo.outside.picture = lambda g: b"" if g.path == final(demo) else flat()(g)
    assert demo.main("--step", "qa") == 0
    assert demo.printed[-1] == "LEAK-CHECK PASS samples=0 min_psnr=99.0"
    demo.outside.picture = lambda g: flat()(g) if g.path == final(demo) else b""
    assert demo.main("--step", "qa") == 1
    assert demo.printed[-2:] == ["  LEAK  run-01 frame 15 (2.50 s): -1.0 dB", "LEAK-CHECK FAIL samples=1 min_psnr=-1.0"]


def test_at_most_twenty_leaks_are_named(demo: Demo) -> None:
    """In the order of the runs and the frames, though they are looked at four at a time; the count is of them all."""
    runs = [run_of(f"run-{n:02d}", [n], seg("kpi", 5.0 * n, 5.0 * n + 2), seg("flow", 5.0 * n + 2, 5.0 * n + 4)) for n in range(1, 5)]
    demo.cues(*runs, extras={"vertical": True})              # and what is still owed is not named after a leak
    demo.outside.picture = lambda g: flat(200)(g) if g.path == final(demo) else flat(0)(g)
    assert demo.main("--step", "qa") == 1
    leaks = [ln for ln in demo.printed if ln.startswith("  LEAK")]
    frames = [(n, i) for n in range(1, 5) for i in (19, 20, 21, 23, 26, 30, 31)]
    assert leaks == [f"  LEAK  run-{n:02d} frame {i} ({5 * n + i / 10:.2f} s): 2.1 dB" for n, i in frames[:20]]
    assert demo.printed[-1] == "LEAK-CHECK FAIL samples=28 min_psnr=2.1"
