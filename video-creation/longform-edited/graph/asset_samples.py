"""asset_samples.py: makes the made-up cover plan, and the made-up project with its asset files on the disk, that the tests of
the assets stage work on.

A plan with every kind of asset in it, and a project folder where each of them is there, well named and cleared by visual-qa.
`cover_plan_samples.changed()` breaks a plan in named places. Only tests import this module: no graph does.
"""
import json
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any, NamedTuple

from asset_folders import ASSET_FOLDERS

Plan = dict[str, Any]


class Media(NamedTuple):
    """What ffprobe says of a video: whether it has sound, its length, and how many pictures it has."""
    sound: bool = False
    seconds: str = ""
    frames: str = ""


# every file a clean project has in its assets folder, claimed by an id of full_plan()
FILES = ("vid/BR-1.mp4", "vid/BR-10-fog.mov", "img/IMG-1-desk.png", "img/IMG-1-desk-slowmo.mp4", "receipts/R1.png",
         "receipts/R1-scroll.webm", "receipts/R2_fees.webp", "clip-inserts/CLIP-1-judge.mp4", "charts/A1-mid.png",
         "charts/A1-start.png", "diagrams/D1.jpeg", "title-slides/title-ch2.png", "title-slides/title-card-ch3.png",
         "card-slides/C1.jpg", "whiteboard/WB1.mp4")
# and the files that are nobody's: no picture and no film, or not in a folder of the plan's
OTHER_FILES = ("charts/A1.html", "whiteboard/WB1.brief.md", "slide-sources/containers.png", "vertical/vid/BR-1.mp4", "thumb.png")

VIDEOS = {"CLIP-1-judge.mp4": Media(sound=True, seconds="8.500000\n"), "WB1.mp4": Media(frames="600\n")}


def full_plan() -> Plan:
    """A plan that asks for every kind of asset: twelve ids. CH2's title has a container, CH3's has none."""
    return {
        "envato_list": [{"n": 1, "query": "a slow clock", "beat": "CH1@10.0", "seconds": 4.5, "lead": True},
                        {"n": 10, "query": "fog on a street", "beat": "CH2@44.0", "seconds": 5}],
        "chatgpt_list": [{"n": 1, "prompt_concept": "an empty desk", "reference": "none exists (generic approved)",
                          "beat": "CH1@16.0"}],
        "receipts": [{"id": "R1", "claim": "the supply is capped", "capture": "the docs page", "verify": True},
                     {"id": "R2", "claim": "fees fell", "capture": "the fee chart"}],
        "clip_inserts": [{"id": "CLIP-1", "who": "a judge", "says": "it is not a security", "source": "https://example.com/talk",
                          "start": "1:02.0", "end": "1:10.5", "seconds": 8.5, "caption": "A judge, 2024",
                          "expect": "not a security"}],
        "containers": [{"id": "A1", "kind": "animated-chart", "shows": "the price", "beats": ["CH1@20.0", "CH1@24.0"]},
                       {"id": "D1", "kind": "diagram", "shows": "two layers", "beats": ["CH2@50.0"]},
                       {"id": "title-ch2", "kind": "title", "shows": "THE DUMP", "beats": ["CH2@40.0"]},
                       {"id": "C1", "kind": "card", "shows": "three rules", "beats": []}],
        "whiteboards": [{"id": "WB1", "pen": "paper-pastel", "canvas": "1920x1080", "tIn": 50.0, "tOut": 70.0,
                         "scene": "a box, then an arrow"}],
        "cover_beats": [{"tIn": 10.0, "cover_type": "envato-video", "chapter": "CH1", "asset": "BR-1"},
                        {"tIn": 40.0, "cover_type": "title", "chapter": "CH2", "asset": "title-ch2"},
                        {"tIn": 70.0, "cover_type": "title", "chapter": "CH3", "asset": "title-card-ch3", "what": "THE END"}]}


def put(project: Path, name: str, content: bytes | None = None) -> Path:
    """Makes one file in the assets folder. Without a `content` it has its own name in it, so no two are the same."""
    path = project / "assets" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(name.encode() if content is None else content)
    return path


def verdict(name: str, says: str = "PASS") -> dict[str, object]:
    """visual-qa's entry for a file: a video is judged by the picture from its middle."""
    path = Path(name)
    if path.suffix.lower() in (".mp4", ".mov", ".webm"):
        return {"path": f"_previews/qa/assets/{path.stem}.mid.png", "verdict": says}
    return {"path": f"C:/made-up/assets/{name}", "verdict": says}


def judge(project: Path, *entries: Mapping[str, object]) -> None:
    """Writes visual-qa's verdicts: PASS for every file of a clean project, then `entries`. A later one counts."""
    write_json(project / "assets" / "VISUAL-QA.json", {"assets": [*map(verdict, FILES), *entries]})


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value), encoding="utf-8")


def make_project(folder: Path, files: Iterable[str] = (*FILES, *OTHER_FILES)) -> Path:
    """A project with nothing wrong in it: the plan, a folder for each kind of asset, `files`, and visual-qa's verdicts."""
    for sub in ASSET_FOLDERS.values():
        (folder / "assets" / sub).mkdir(parents=True)
    write_json(folder / "COVER-PLAN.json", full_plan())
    for name in files:
        put(folder, name)
    judge(folder)
    return folder
