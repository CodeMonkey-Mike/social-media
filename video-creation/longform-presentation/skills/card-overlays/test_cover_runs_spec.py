"""Pins the files cover_runs.py leaves for card_overlays.py, while the script is cut into modules (Mike's order D3-1, roadmap
D3): `cards.json` byte for byte (its keys keep their order), when a run meets its neighbour with a hard cut, and the measured
face crop in `face-reframe.json`. It runs `cover_runs.main()` on a made-up project at 10 frames a second, with every
program and the face measurement replaced (fake_cover_runs.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/card-overlays/test_cover_runs_spec.py
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pytest

from fake_cover_runs import CROP, Demo, line, run_of, seg


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    demo = Demo(tmp_path, monkeypatch)
    demo.still("kpi.png", 1)
    return demo


def built(demo: Demo) -> dict[str, Any]:
    """A build -> the cards.json it wrote."""
    assert demo.main("--step", "build") == 0, demo.printed
    return json.loads((demo.overlays / "cards.json").read_text(encoding="utf-8"))


def kpi_run(t_in: float, t_out: float, n: int = 1) -> dict[str, Any]:
    return run_of(f"run-{n:02d}", [n], seg("kpi", t_in, t_out))


def edges(demo: Demo, n: int = 0) -> list[tuple[str, Any]]:
    """The fade keys of the n-th run in cards.json, in the order they stand there."""
    return [(k, v) for k, v in built(demo)["cards"][n].items() if k.startswith("fade")]


# ---------------------------------------------------------------- cards.json


def test_the_spec_of_a_first_build(demo: Demo) -> None:
    demo.still("kpi-b.png", 2)
    long = "The first line he says is longer than seventy characters, so it is cut at seventy."
    last = "And of the last line only the last fifty characters are kept, up to its end."
    demo.cues(run_of("run-01", [4, 5, 6], seg("kpi", 0.0, 1.5), seg("kpi", 1.5, 3.0, state="b")), kpi_run(5.0, 7.4, 9),
              lines=[line(4, 0.0, 1.0, heard=long), line(5, 1.0, 1.5), line(6, 1.5, 3.0, heard=last), line(9, 5.0, 7.4)])
    assert demo.main("--step", "build") == 0
    assert (demo.overlays / "cards.json").read_bytes().decode("utf-8") == """{
 "deck": "../demo.html",
 "spine": "../spine/demo EDIT.mp4",
 "out": "../demo FINAL-v1.mp4",
 "cards": [
  {
   "id": "run-01",
   "in": 0.0,
   "out": 3.0,
   "say": "The first line he says is longer than seventy characters, so it is cut ... the last fifty characters are kept, up to its end.",
   "kind": "clip",
   "src": "runs/run-01.mp4",
   "cover_cards": [
    "kpi",
    "kpi.b"
   ],
   "fade_in": false
  },
  {
   "id": "run-09",
   "in": 5.0,
   "out": 7.4,
   "say": "line 9",
   "kind": "clip",
   "src": "runs/run-09.mp4",
   "cover_cards": [
    "kpi"
   ]
  }
 ]
}
"""
    assert demo.printed[-2] == f"WROTE {demo.overlays / 'cards.json'} (2 run(s))"


def test_the_spec_keeps_what_others_wrote_in_it(demo: Demo) -> None:
    """The old spec's other keys come first, as they stood; its cards that are no run stay, sorted in by time; the runs, the
    region and the shapes this script writes are its own."""
    demo.write_json("cards.json", {
        "out": "../demo FINAL-v3.mp4", "note": "déjà vu", "region": {"x": 0}, "face_reframe": {"crop": {}}, "layout": {"w": 1},
        "deck": "../deck/talk.html", "spine": "../old.mp4", "crf": 18,
        "cards": [{"id": "share-2", "in": 9.0, "out": 9.5, "zoom": 1.5}, {"id": "run-07", "in": 0.0, "out": 30.0},
                  {"in": 4.5, "out": 5.0, "say": "a card with no id"}]})
    demo.cues(kpi_run(5.0, 7.4))
    assert demo.main("--step", "build") == 0
    assert (demo.overlays / "cards.json").read_bytes().decode("utf-8") == """{
 "note": "déjà vu",
 "crf": 18,
 "deck": "../deck/talk.html",
 "spine": "../spine/demo EDIT.mp4",
 "out": "../demo FINAL-v3.mp4",
 "cards": [
  {
   "in": 4.5,
   "out": 5.0,
   "say": "a card with no id"
  },
  {
   "id": "run-01",
   "in": 5.0,
   "out": 7.4,
   "say": "line 1",
   "kind": "clip",
   "src": "runs/run-01.mp4",
   "cover_cards": [
    "kpi"
   ]
  },
  {
   "id": "share-2",
   "in": 9.0,
   "out": 9.5,
   "zoom": 1.5
  }
 ]
}
"""
    assert demo.printed[-2] == f"WROTE {demo.overlays / 'cards.json'} (1 run(s) + 2 other card(s))"


def test_a_card_that_overlaps_a_run_stops_before_anything_is_written(demo: Demo) -> None:
    old = demo.write_json("cards.json", {"cards": [{"id": "share-2", "in": 7.3, "out": 9.0}]}).read_bytes()
    demo.cues(kpi_run(5.0, 7.4), face_windows=[[12.0, 15.0]])
    assert demo.main("--step", "build") == "cards.json card share-2 (7.3-9.0) overlaps a cover run: move it or drop it"
    assert (demo.overlays / "cards.json").read_bytes() == old
    assert demo.outside.measured == [] and not (demo.root / "_qa").exists()


# ---------------------------------------------------------------- a run and its neighbours: a fade or a hard cut


@pytest.mark.parametrize(("t_in", "t_out", "expected"), [
    (0.0, 3.0, [("fade_in", False)]),
    (0.04, 3.0, [("fade_in", False)]),                       # its first frame is the video's first
    (0.06, 3.0, []),
    (26.0, 30.0, [("fade_out", False)]),
    (26.0, 29.96, [("fade_out", False)]),
    (26.0, 29.94, []),
    (0.0, 31.0, [("fade_in", False), ("fade_out", False)]),
])
def test_the_ends_of_the_video_have_no_recording_to_fade_to(demo: Demo, t_in: float, t_out: float,
                                                            expected: list[tuple[str, Any]]) -> None:
    demo.cues(kpi_run(t_in, t_out))
    assert edges(demo) == expected


@pytest.mark.parametrize(("windows", "t_in", "t_out", "expected"), [
    ([[7.8, 10.0]], 5.0, 7.8, [("fade_out", False)]),        # the run ended 0.4 s early: it now ends where the face starts
    ([[7.95, 10.0]], 5.0, 7.4, []),
    ([[7.3, 10.0]], 5.0, 7.4, []),                           # a face scene that starts under the run is no neighbour
    ([[1.0, 4.6]], 4.6, 7.4, [("fade_in", False)]),
    ([[1.0, 4.5]], 5.0, 7.4, []),                            # half a second away is not a neighbour
    ([[1.0, 4.6], [7.5, 9.0]], 4.6, 7.5, [("fade_in", False), ("fade_out", False)]),
    ([[7.5, 9.0], [1.0, 4.6]], 4.6, 7.5, [("fade_out", False), ("fade_in", False)]),
])
def test_a_face_scene_is_met_exactly_with_a_hard_cut(demo: Demo, windows: list[list[float]], t_in: float, t_out: float,
                                                     expected: list[tuple[str, Any]]) -> None:
    demo.cues(kpi_run(5.0, 7.4), face_windows=windows)
    card = built(demo)["cards"][0]
    assert (card["in"], card["out"]) == (t_in, t_out)
    assert [(k, v) for k, v in card.items() if k.startswith("fade")] == expected
    assert demo.outside.encoders[0].frames == round(t_out * 10) - round(t_in * 10)


@pytest.mark.parametrize(("inserts", "expected"), [
    ([(7.4, 6.0)], [("fade_out", False)]),
    ([(7.44, 6.0)], [("fade_out", False)]),
    ([(7.46, 6.0)], []),
    ([(2.0, 3.0)], [("fade_in", False)]),
    ([(2.0, 3.04)], [("fade_in", False)]),
    ([(2.0, 2.94)], []),
    ([(7.4, 6.0), (2.0, 3.0)], [("fade_out", False), ("fade_in", False)]),
])
def test_a_spliced_clip_is_met_with_a_hard_cut(demo: Demo, inserts: list[tuple[float, float]], expected: list[tuple[str, Any]]) -> None:
    demo.cues(kpi_run(5.0, 7.4), inserts=[{"at": at, "dur": dur} for at, dur in inserts])
    assert edges(demo) == expected


@pytest.mark.parametrize(("t_in", "t_out", "face_windows", "expected"), [
    (27.0, 30.0, [], [("fade_out", False), ("fade_in", False)]),                 # the video's end, then the clips before the run
    (5.0, 7.4, [[7.4, 9.0]], [("fade_out", False), ("fade_in", False)]),         # the face scene after it, then the clips
])
def test_the_edges_are_named_in_the_order_the_rules_fire(demo: Demo, t_in: float, t_out: float, face_windows: list[list[float]],
                                                         expected: list[tuple[str, Any]]) -> None:
    """The ends of the video are looked at first, then the face scenes, then the spliced clips."""
    demo.cues(kpi_run(t_in, t_out), face_windows=face_windows, inserts=[{"at": t_in - 3.0, "dur": 3.0}])
    assert edges(demo) == expected


# ---------------------------------------------------------------- the face crop


def with_a_face(demo: Demo) -> None:
    demo.cues(lines=[line(3, 12.0, 15.0, tag="FACE")], face_windows=[[12.0, 15.5], [20.0, 22.0]])


def face_json(demo: Demo, windows: str = "", **key: object) -> str:
    """face-reframe.json as the script leaves it: the stand-in's answer, then the key it was measured for."""
    spine = json.dumps(key.get("spine", str(demo.spine)))
    windows = windows or "[\n   [\n    12.0,\n    15.5\n   ],\n   [\n    20.0,\n    22.0\n   ]\n  ]"
    return ('{\n "crop": {\n  "x": 100,\n  "y": 50,\n  "w": 1600,\n  "h": 900\n },\n "scale": 1.2,\n "centered": true,\n'
            f' "note": "\\u00e9",\n "key": {{\n  "spine": {spine},\n  "mtime": {key.get("mtime", 1_700_000_000)},\n'
            f'  "windows": {windows},\n  "out": [\n   1920,\n   1080\n  ]\n }},\n'
            f' "windows": {windows.replace(chr(10) + " ", chr(10))}\n}}\n')


def test_the_face_crop_is_measured_and_kept(demo: Demo) -> None:
    with_a_face(demo)
    spec = built(demo)
    windows, qa_dir = [[12.0, 15.5], [20.0, 22.0]], demo.root / "_qa"
    assert demo.outside.measured == [(demo.spine, windows, 1920, 1080, {"qa_dir": qa_dir})] and qa_dir.is_dir()
    assert (demo.overlays / "face-reframe.json").read_bytes().decode("ascii") == face_json(demo)
    assert list(spec) == ["deck", "spine", "out", "face_reframe", "cards"]
    assert spec["face_reframe"] == {"crop": CROP, "windows": windows}
    assert demo.printed == [
        "  measuring the face crop on 2 face window(s) (1920x1080)",
        "  face crop 1600x900 at 100,50 (x1.2), centred: yes",
        f"WROTE {demo.overlays / 'cards.json'} (0 run(s))",
        "COVER-RUNS PASS runs=0 cards=0 frames=0 faces=2"]


def test_a_crop_that_could_not_be_centred_says_so(demo: Demo) -> None:
    with_a_face(demo)
    demo.outside.crop = {"crop": CROP, "scale": 1.6, "centered": False}
    built(demo)
    assert demo.printed[1] == "  face crop 1600x900 at 100,50 (x1.6), centred: NO, the zoom cap was hit"


def test_a_crop_already_measured_is_used_again(demo: Demo) -> None:
    """The file an old build left, whatever Mike changed in it by hand, as long as its key is the same."""
    with_a_face(demo)
    kept = face_json(demo).replace('"x": 100', '"x": 88')
    (demo.overlays / "face-reframe.json").write_text(kept, encoding="utf-8")
    assert built(demo)["face_reframe"]["crop"] == {**CROP, "x": 88}
    assert demo.outside.measured == [] and not (demo.root / "_qa").exists()
    assert (demo.overlays / "face-reframe.json").read_text(encoding="utf-8") == kept
    assert demo.printed[0] == f"WROTE {demo.overlays / 'cards.json'} (0 run(s))"


@pytest.mark.parametrize("change", ["another spine", "a newer spine", "other windows", "no crop"])
def test_the_crop_is_measured_again_when(demo: Demo, change: str) -> None:
    with_a_face(demo)
    kept = face_json(demo)
    if change == "another spine":
        kept = face_json(demo, spine="C:/old.mp4")
    elif change == "a newer spine":
        os.utime(demo.spine, (1_800_000_000, 1_800_000_000))
    elif change == "other windows":
        demo.cues(face_windows=[[12.0, 15.6]])
    else:
        kept = kept.replace('"x": 100,\n  "y": 50,\n  "w": 1600,\n  "h": 900\n', "")
    (demo.overlays / "face-reframe.json").write_text(kept, encoding="utf-8")
    built(demo)
    assert len(demo.outside.measured) == 1


def test_no_face_found_stops_the_build(demo: Demo) -> None:
    with_a_face(demo)
    demo.outside.crop = None
    assert demo.main("--step", "build") == ("no face found in the face windows: check them in CUE-REPORT.md section 5b "
                                            "(and the spine's picture)")
    assert not (demo.overlays / "cards.json").exists() and not (demo.overlays / "face-reframe.json").exists()
