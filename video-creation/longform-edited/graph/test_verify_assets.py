"""Pins the longform graph's verify_assets node, which compares a video's assets folder with its cover plan, while
longform_graph.py is split into one module per stage (Mike's order D3-1, roadmap D3): every problem it can find, letter for
letter, their order, and what it asks ffprobe, in order. The node halts the video on them, and the files are mended by them.

Each project is made up, in pytest's temp folder: asset_samples.py makes a clean one, and a test breaks it in one place. No
ffprobe starts: `subprocess.run` is replaced, and answers from a table by the name of the file.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_verify_assets.py
"""
from __future__ import annotations

import json
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402
from asset_samples import FILES, VIDEOS, Media, full_plan, judge, make_project, put, verdict, write_json  # noqa: E402
from cover_plan_samples import GONE, Changes, changed  # noqa: E402

CLEAN = "12 ids / 15 files reconciled, zero orphans, visual-qa clean"
CLIP, BOARD, FILM = "CLIP-1-judge.mp4", "WB1.mp4", "BR-1.mp4"
STRIP = "{} still carries an audio stream (strip it: ffmpeg -c copy -an)"
SILENT = ("CLIP-1-judge.mp4 has NO audio stream (a clip insert plays with its own voice; recapture with "
          "capture_clip_insert.py)")
NOISY = "WB1.mp4 carries an audio stream (whiteboard beats render with --no-audio)"
FRAMES = "WB1.mp4 has {} frames, its window is 600 (50.00-70.00s)"
QUESTIONS: dict[tuple[str, ...], str] = {   # the command, without the file at its end: which of the three questions it is
    ("ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type", "-of", "csv=p=0"): "sound",
    ("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1"): "seconds",
    ("ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of",
     "csv=p=0"): "frames"}


# ── the stand-in ────────────────────────────────────────────────────────────────────────────────────────────────────
class Ffprobe:
    """subprocess.run. It knows the three commands word for word and keeps what it was asked, in order."""

    def __init__(self, project: Path) -> None:
        self.project = project
        self.videos = dict(VIDEOS)   # any other file is silent, and of no length
        self.asked: list[str] = []

    def __call__(self, cmd: list[str], **options: object) -> subprocess.CompletedProcess[str]:
        path, question = Path(cmd[-1]), QUESTIONS[tuple(cmd[:-1])]
        assert path.is_relative_to(self.project / "assets") and path.is_file()
        assert question == "seconds" or options == {"capture_output": True, "text": True}   # test_media_probe.py has the other's
        self.asked.append(f"{question} of {path.name}")
        video = self.videos.get(path.name, Media())
        answers = {"sound": "audio\n" if video.sound else "", "seconds": video.seconds, "frames": video.frames}
        return subprocess.CompletedProcess(cmd, 0, answers[question], "")


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return make_project(tmp_path / "a-video")


@pytest.fixture(autouse=True)
def ffprobe(monkeypatch: pytest.MonkeyPatch, project: Path) -> Ffprobe:
    fake = Ffprobe(project)
    monkeypatch.setattr(subprocess, "run", fake)
    return fake


def verify(project: Path) -> C.NodeUpdate:
    return G.verify_assets({"project": project.name, "project_dir": str(project), "stub": "", "until": ""})


def detail(update: C.NodeUpdate) -> str:
    """The step's detail, of a node that found nothing wrong."""
    assert "status" not in update and "error" not in update
    step = update.get("steps", {})["verify_assets"]
    assert step["status"] == "ran"
    return step["detail"]


def problems(project: Path) -> list[str]:
    """What the node halts the video on, or nothing. Its step and its error say the same."""
    update = verify(project)
    if "error" not in update:
        assert detail(update)
        return []
    step = update.get("steps", {})["verify_assets"]
    assert (update.get("status"), step["status"]) == ("failed", "failed")
    assert update["error"] == f"verify_assets: {step['detail']}"
    count, _, said = step["detail"].partition(" reconcile problem(s): ")
    assert int(count) == len(said.split(" | "))
    return said.split(" | ")


def replan(project: Path, changes: Changes) -> None:
    write_json(project / "COVER-PLAN.json", changed(full_plan(), changes))


def remove(project: Path, *names: str) -> None:
    for name in names:
        (project / "assets" / name).unlink()


# ── a project with nothing wrong ────────────────────────────────────────────────────────────────────────────────────
def test_a_clean_project(project: Path, ffprobe: Ffprobe) -> None:
    """Only the films of `envato`, `chatgpt`, the clip inserts and the whiteboards are asked about, not a receipt's."""
    before = {p: p.stat().st_mtime_ns for p in project.rglob("*")}
    assert detail(verify(project)) == CLEAN
    assert ffprobe.asked == ["sound of BR-1.mp4", "sound of BR-10-fog.mov", "sound of IMG-1-desk-slowmo.mp4",
                             f"sound of {CLIP}", f"seconds of {CLIP}", f"sound of {BOARD}", f"frames of {BOARD}"]
    assert {p: p.stat().st_mtime_ns for p in project.rglob("*")} == before, "the node wrote something"


@pytest.mark.parametrize("stub", ["ok", "fail"])
def test_a_stub_reads_nothing(tmp_path: Path, ffprobe: Ffprobe, stub: str) -> None:
    update = G.verify_assets({"project": "no-video", "project_dir": str(tmp_path / "no-video"), "stub": stub, "until": ""})
    assert "error" not in update and update.get("steps", {})["verify_assets"]["status"] == "stub"
    assert ffprobe.asked == []


def test_a_project_without_a_plan(project: Path) -> None:
    (project / "COVER-PLAN.json").unlink()
    with pytest.raises(FileNotFoundError):
        verify(project)


def test_a_plan_that_commits_to_nothing(tmp_path: Path) -> None:
    empty = tmp_path / "empty"
    (empty / "assets").mkdir(parents=True)
    write_json(empty / "COVER-PLAN.json", {})
    assert problems(empty) == ["assets/VISUAL-QA.json missing (visual-qa never ran)"]
    write_json(empty / "assets" / "VISUAL-QA.json", {})
    assert detail(verify(empty)) == "0 ids / 0 files reconciled, zero orphans, visual-qa clean"


# ── files that are missing, and files that are nobody's ─────────────────────────────────────────────────────────────
def test_ids_without_a_file_come_in_the_plans_order(project: Path) -> None:
    remove(project, "whiteboard/WB1.mp4", "receipts/R2_fees.webp", "vid/BR-10-fog.mov", "title-slides/title-card-ch3.png")
    assert problems(project) == ["BR-10 has no file in assets/vid/", "R2 has no file in assets/receipts/",
                                 "WB1 has no file in assets/whiteboard/", "title-card-ch3 has no file in assets/title-slides/"]


def test_a_file_of_the_wrong_type_is_no_file_and_an_orphan(project: Path) -> None:
    (project / "assets" / "diagrams" / "D1.jpeg").rename(project / "assets" / "diagrams" / "D1.mp4")
    assert problems(project) == ["D1 has no file in assets/diagrams/", "orphan renderable not in the plan: assets/diagrams/D1.mp4"]


def test_orphans_come_folder_by_folder(project: Path) -> None:
    """Each folder's files by their names. A file that is no picture and no film, and a folder, is no orphan."""
    for name in ("whiteboard/WB2.mp4", "vid/BR-2.mov", "vid/BR-11.webm", "img/IMG-10.JPG", "card-slides/C10.webp",
                 "clip-inserts/CLIP-10.mp4", "charts/A2.jpeg", "receipts/BR-1.mp4", "title-slides/title-ch22.png",
                 "vid/BR-2.mkv", "vid/BR-2.gif", "vid/old.mp4/BR-3.mp4"):
        put(project, name)
    assert problems(project) == [f"orphan renderable not in the plan: assets/{name}" for name in (
        "card-slides/C10.webp", "charts/A2.jpeg", "clip-inserts/CLIP-10.mp4", "img/IMG-10.JPG", "receipts/BR-1.mp4",
        "title-slides/title-ch22.png", "vid/BR-11.webm", "vid/BR-2.mov", "whiteboard/WB2.mp4")]


def test_a_folder_that_is_not_there(project: Path) -> None:
    remove(project, "card-slides/C1.jpg")
    (project / "assets" / "card-slides").rmdir()
    assert problems(project) == ["C1 has no file in assets/card-slides/"]


# ── the b-roll: the same film twice, and sound ──────────────────────────────────────────────────────────────────────
def test_the_same_content_twice(project: Path) -> None:
    """The last file with it is the one named, and a picture counts like a film."""
    for name in ("vid/BR-1.mp4", "vid/BR-10-fog.mov", "img/IMG-1-desk.png"):
        put(project, name, b"the same")
    assert problems(project) == ["byte-duplicate b-roll: BR-10-fog.mov == BR-1.mp4 (house rule #12)",
                                 "byte-duplicate b-roll: IMG-1-desk.png == BR-10-fog.mov (house rule #12)"]


def test_the_same_content_elsewhere_is_no_problem(project: Path) -> None:
    for name in ("receipts/R1.png", "receipts/R2_fees.webp", "charts/A1-mid.png", "vid/BR-1.mp4"):
        put(project, name, b"the same")
    assert problems(project) == []


def test_an_id_that_is_in_the_plan_twice(project: Path) -> None:
    """As it is today: its file is compared with itself."""
    replan(project, {"envato_list/1/n": 1})
    remove(project, "vid/BR-10-fog.mov")
    assert problems(project) == ["byte-duplicate b-roll: BR-1.mp4 == BR-1.mp4 (house rule #12)"]


def test_b_roll_with_sound(project: Path, ffprobe: Ffprobe) -> None:
    """The motion version of a still too. For one file the duplicate comes before the sound."""
    put(project, "vid/BR-10-fog.mov", b"vid/BR-1.mp4")
    ffprobe.videos |= {name: Media(sound=True) for name in (FILM, "BR-10-fog.mov", "IMG-1-desk-slowmo.mp4", "R1-scroll.webm")}
    assert problems(project) == [STRIP.format(FILM), "byte-duplicate b-roll: BR-10-fog.mov == BR-1.mp4 (house rule #12)",
                                 STRIP.format("BR-10-fog.mov"), STRIP.format("IMG-1-desk-slowmo.mp4")]


# ── the clip inserts ────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_clip_insert_without_its_voice(project: Path, ffprobe: Ffprobe) -> None:
    """Its length isn't asked for."""
    ffprobe.videos[CLIP] = Media(seconds="2.0")
    assert problems(project) == [SILENT]
    assert f"seconds of {CLIP}" not in ffprobe.asked


@pytest.mark.parametrize(("planned", "measured", "said"), [
    (8.5, "8.79", None), (8.5, "8.21", None), (0.5, "0.2", None),     # 0.3 s to the letter
    (8.5, "8.81", "8.81s, the plan says 8.50s"), (8.5, "8.19", "8.19s, the plan says 8.50s"),
    (8.5, "8.8", "8.80s, the plan says 8.50s"),                       # a hair over 0.3 as the machine counts
    ("8.5", "10.126", "10.13s, the plan says 8.50s"), (8.5, "", "0.00s, the plan says 8.50s"),
    (8.5, "N/A", "0.00s, the plan says 8.50s")])
def test_the_length_of_a_clip_insert(project: Path, ffprobe: Ffprobe, planned: object, measured: str, said: str | None) -> None:
    """A wrong one is measured a second time, for the message."""
    replan(project, {"clip_inserts/0/seconds": planned})
    ffprobe.videos[CLIP] = Media(sound=True, seconds=measured)
    assert problems(project) == ([f"{CLIP} is {said}"] if said else [])
    assert ffprobe.asked[3:-2] == [f"sound of {CLIP}", *[f"seconds of {CLIP}"] * (2 if said else 1)]


@pytest.mark.parametrize("planned", [0, None, "", GONE])
def test_a_clip_insert_without_a_planned_length_is_not_measured(project: Path, ffprobe: Ffprobe, planned: object) -> None:
    replan(project, {"clip_inserts/0/seconds": planned})
    assert problems(project) == []
    assert f"seconds of {CLIP}" not in ffprobe.asked


def test_two_rows_with_one_clip_inserts_id(project: Path, ffprobe: Ffprobe) -> None:
    """As it is today: the last row's length counts, and the file is checked for each row."""
    replan(project, {"clip_inserts/+": {"id": "CLIP-1", "seconds": 20}})
    assert problems(project) == [f"{CLIP} is 8.50s, the plan says 20.00s"] * 2
    assert ffprobe.asked[3:-2] == [f"sound of {CLIP}", f"seconds of {CLIP}", f"seconds of {CLIP}"] * 2


# ── the whiteboard beats ────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("name", ["WB1-v2.mp4", "WB1_a.mov", "WB1.webm", "WB1.MP4"])
def test_a_whiteboard_clip_with_another_name(project: Path, ffprobe: Ffprobe, name: str) -> None:
    """Nothing else is asked about it."""
    remove(project, "whiteboard/WB1.mp4")
    put(project, f"whiteboard/{name}")
    judge(project, verdict(name))
    assert problems(project) == [f"{name}: a whiteboard clip is assets/whiteboard/WB1.mp4, nothing else"]
    assert ffprobe.asked[-1] == f"seconds of {CLIP}"


@pytest.mark.parametrize(("frames", "said"), [
    ("600", None), ("599\n", None), ("601\n600\n", None), (" 600 \n", None), ("598", "598"), ("602", "602"), ("0", "0"),
    ("", "None"), ("N/A\n", "None"), ("600,\n", "None")])
def test_the_frames_of_a_whiteboard_clip(project: Path, ffprobe: Ffprobe, frames: str, said: str | None) -> None:
    ffprobe.videos[BOARD] = Media(frames=frames)
    assert problems(project) == ([FRAMES.format(said)] if said else [])
    assert ffprobe.asked[-2:] == [f"sound of {BOARD}", f"frames of {BOARD}"]


@pytest.mark.parametrize(("t_out", "window", "to"), [(70.26, 608, "70.26"), ("65.5", 465, "65.50"), (50, 0, "50.00")])
def test_a_whiteboards_window(project: Path, ffprobe: Ffprobe, t_out: object, window: int, to: str) -> None:
    replan(project, {"whiteboards/0/tOut": t_out})
    ffprobe.videos[BOARD] = Media(frames="7000")
    assert problems(project) == [f"WB1.mp4 has 7000 frames, its window is {window} (50.00-{to}s)"]
    ffprobe.videos[BOARD] = Media(frames=str(window + 1))
    assert problems(project) == []


def test_a_whiteboard_clip_with_sound_and_the_wrong_length(project: Path, ffprobe: Ffprobe) -> None:
    ffprobe.videos[BOARD] = Media(sound=True, frames="12")
    assert problems(project) == [NOISY, FRAMES.format(12)]


# ── visual-qa's verdicts ────────────────────────────────────────────────────────────────────────────────────────────
def test_no_verdicts(project: Path) -> None:
    (project / "assets" / "VISUAL-QA.json").unlink()
    assert problems(project) == ["assets/VISUAL-QA.json missing (visual-qa never ran)"]


def test_files_that_visual_qa_never_opened(project: Path) -> None:
    """By the whole path, so folder by folder. A verdict on a file that is gone is no problem."""
    seen = {"BR-10-fog.mov", "IMG-1-desk.png", "R1-scroll.webm", "A1-mid.png", "title-ch2.png", BOARD}
    entries = [verdict(name) for name in (*FILES, "vid/BR-77.mp4") if Path(name).name in {*seen, "BR-77.mp4"}]
    write_json(project / "assets" / "VISUAL-QA.json", {"assets": entries})
    assert problems(project) == [f"{name} was never opened by visual-qa" for name in (
        "C1.jpg", "A1-start.png", CLIP, "D1.jpeg", "IMG-1-desk-slowmo.mp4", "R1.png", "R2_fees.webp", "title-card-ch3.png", FILM)]


@pytest.mark.parametrize("says", ["pass", "PASS", "Pass"])
def test_a_pass_in_any_letters(project: Path, says: str) -> None:
    judge(project, verdict("vid/BR-1.mp4", says))
    assert problems(project) == []


@pytest.mark.parametrize(("says", "said"), [("fail", "FAIL"), ("PASS ", "PASS "), (None, "NONE"), (7, "7")])
def test_anything_but_a_pass(project: Path, says: object, said: str) -> None:
    judge(project, {"path": "BR-1.mid.png", "verdict": says}, {"path": "R1.png", "verdict": says})
    assert problems(project) == [f"R1.png visual-qa {said}", f"BR-1.mp4 visual-qa {said}"]


@pytest.mark.parametrize("entry", [{}, {"verdict": ""}])
def test_an_empty_verdict(project: Path, entry: dict[str, object]) -> None:
    """As it is today: a picture with one counts as never opened, a film has an empty word."""
    judge(project, {"path": "BR-1.mid.png", **entry}, {"path": "R1.png", **entry})
    assert problems(project) == ["R1.png was never opened by visual-qa", "BR-1.mp4 visual-qa "]


@pytest.mark.parametrize(("path", "counts"), [
    ("R1.png", True), ("R1.mid.png", False),                      # by its own name first
    ("BR-1.mp4", True), ("x/BR-1.mid.png.mp4", True), ("BR-1.mid.png.png", False), ("BR-1.png", False), ("br-1.mid.png", False)])
def test_the_name_a_verdict_is_found_by(project: Path, path: str, counts: bool) -> None:
    """`.mid.png` is taken out wherever it is in the name."""
    judge(project, {"path": path, "verdict": "FAIL"})
    name = "R1.png" if path.startswith("R1") else FILM
    assert problems(project) == ([f"{name} visual-qa FAIL"] if counts else [])


def test_with_an_empty_verdict_the_files_stem_counts(project: Path) -> None:
    judge(project, {"path": "R1.png"}, {"path": "R1.mid.png", "verdict": "PASS"}, {"path": "BR-1.mp4", "verdict": ""})
    assert problems(project) == []


# ── more than one problem ───────────────────────────────────────────────────────────────────────────────────────────
BREAKS: list[tuple[Callable[[Path, Ffprobe], object], str]] = [   # one of each kind, in the order they are told
    (lambda project, _: remove(project, "diagrams/D1.jpeg"), "D1 has no file in assets/diagrams/"),
    (lambda project, _: put(project, "charts/A9.png"), "orphan renderable not in the plan: assets/charts/A9.png"),
    (lambda project, _: put(project, "vid/BR-10-fog.mov", b"vid/BR-1.mp4"),
     "byte-duplicate b-roll: BR-10-fog.mov == BR-1.mp4 (house rule #12)"),
    (lambda _, ffprobe: ffprobe.videos.update({"IMG-1-desk-slowmo.mp4": Media(sound=True)}), STRIP.format("IMG-1-desk-slowmo.mp4")),
    (lambda _, ffprobe: ffprobe.videos.update({CLIP: Media()}), SILENT),
    (lambda _, ffprobe: ffprobe.videos.update({BOARD: Media(frames="1")}), FRAMES.format(1)),
    (lambda project, _: judge(project, verdict("card-slides/C1.jpg", "FAIL")), "C1.jpg visual-qa FAIL")]
PAIRS = [(first, second) for second in range(len(BREAKS)) for first in range(second)]


@pytest.mark.parametrize("broken", [*PAIRS, (0, 3, 6), (1, 2, 5), range(len(BREAKS))])
def test_the_order_of_the_problems(project: Path, ffprobe: Ffprobe, broken: tuple[int, ...]) -> None:
    for number in reversed(broken):
        BREAKS[number][0](project, ffprobe)
    assert problems(project) == [BREAKS[number][1] for number in broken]


def test_twelve_are_shown_and_all_are_counted(project: Path) -> None:
    for number in range(20, 33):
        put(project, f"vid/BR-{number}.mp4")
    shown = " | ".join(f"orphan renderable not in the plan: assets/vid/BR-{number}.mp4" for number in range(20, 32))
    assert verify(project).get("error") == f"verify_assets: 13 reconcile problem(s): {shown}"


# ── files that crash it, as they do today ───────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("changes", "error", "last_question"), [
    ({"receipts/0": 1}, AttributeError, None),                                       # before any file is looked at
    ({"clip_inserts/0/seconds": "long"}, ValueError, "sound of IMG-1-desk-slowmo.mp4"),    # when its turn comes
    ({"whiteboards/0/tIn": GONE}, KeyError, f"frames of {BOARD}"), ({"whiteboards/0/tOut": None}, TypeError, f"frames of {BOARD}")])
def test_a_malformed_plan(project: Path, ffprobe: Ffprobe, changes: Changes, error: type[Exception],
                          last_question: str | None) -> None:
    replan(project, changes)
    with pytest.raises(error):
        verify(project)
    assert ffprobe.asked[-1:] == ([last_question] if last_question else [])


@pytest.mark.parametrize(("text", "error"), [
    ("", json.JSONDecodeError), ("[]", AttributeError), ('{"assets": null}', TypeError), ('{"assets": ["R1.png"]}', AttributeError),
    ('{"assets": [{"path": null}]}', TypeError)])
def test_a_malformed_verdict_file(project: Path, ffprobe: Ffprobe, text: str, error: type[Exception]) -> None:
    (project / "assets" / "VISUAL-QA.json").write_text(text, encoding="utf-8")
    with pytest.raises(error):
        verify(project)
    assert ffprobe.asked[-1] == f"frames of {BOARD}"


# ── what the whiteboard lane shares with it ─────────────────────────────────────────────────────────────────────────
def test_the_frames_of_a_window() -> None:
    """The lane renders a beat at this length, and the node holds the clip to it. test_media_probe.py has the other half."""
    window: Callable[[dict[str, object]], int] = getattr(G, "_wb_window_frames")   # by the name the lane calls it
    assert window({"tIn": "1.0", "tOut": 16.51}) == 465
    assert [window({"tIn": 0, "tOut": seconds}) for seconds in (0.0166, 0.0168, 0.05, 20)] == [0, 1, 2, 600]
