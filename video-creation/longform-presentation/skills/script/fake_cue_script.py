"""Stand-ins for the tests that pin cue_script.py (Mike's order D3-1, roadmap D3): a made-up project in a temp folder, and the
two questions the script asks outside itself. No ffprobe, ffmpeg or face detection runs, and no real project is read.

- `Demo` is the project: it writes SCRIPT.md, the words JSON and inserts.json, and runs `cue_script.main()` the way the command
  line does.
- `Outside` answers ffprobe on the `subprocess` module itself and the face detection on the `face_scenes` module, so it still
  answers after the code that asks has moved. It keeps what was asked, in order.
- The small functions write one line of a script, or the words he said and when.
"""
from __future__ import annotations

import contextlib
import io
import json
import subprocess
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest

import cue_script

FIRST = 4                          # the line number of the first line `Demo.script` is given
HEAD = "# demo\n| project | demo |\n## CH1 - THE DEMO\n"
CARDS = ("## CARDS\n| price | card | the price | low, high | |\n| flow | animated-chart | the flow | | |\n"
         "| map | chart-still | the map | | |\n")
NO_CUES = "SCRIPT-CUE FAIL lines=0 kept=0 changed=0 missing=0 adlibs=0 number_mismatches=0 runs=0 faces=0"


# ---------------------------------------------------------------- the lines of a script


def cover(text: str) -> str:
    return f"`[COVER]` {text}"


def show(card: str) -> str:
    return f"`[SHOW]` {card}: what it shows"


def share(text: str) -> str:
    return f"`[SCREENSHARE]` {text}"


def face(text: str) -> str:
    return f"`[FACE]` {text}"


CLIPS = "`[INSERT]` CLIP-MONTAGE: two clips"


# ---------------------------------------------------------------- what he said


def spoken(*phrases: tuple[float, str]) -> list[dict[str, Any]]:
    """Each phrase from its second on: a word every 0.4 s, 0.3 s long, written the way Whisper writes them (" word")."""
    return [{"word": f" {word}", "start": round(at + 0.4 * i, 2), "end": round(at + 0.4 * i + 0.3, 2)}
            for at, text in phrases for i, word in enumerate(text.split())]


def names(prefix: str, count: int) -> str:
    """`count` words no other prefix has: "a0 a1 a2"."""
    return " ".join(f"{prefix}{i}" for i in range(count))


# ---------------------------------------------------------------- the outside


class Outside:
    """ffprobe, asked for the spine's length, and face_scenes.detect, asked for the full-camera windows."""

    def __init__(self) -> None:
        self.asked: list[str] = []                           # "length" and "faces", in the order they were asked
        self.commands: list[list[str]] = []
        self.options: list[dict[str, Any]] = []
        self.videos: list[object] = []
        self.length = "60.000000\n"
        self.faces: list[tuple[float, float]] = []

    def run(self, cmd: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        assert cmd[0] == "ffprobe", cmd
        self.asked.append("length")
        self.commands.append(cmd)
        self.options.append(options)
        return subprocess.CompletedProcess(cmd, 0, self.length, "")

    def popen(self, cmd: list[str], **options: Any) -> None:
        raise AssertionError(f"cue_script.py started a program: {cmd}")

    def detect(self, video: object) -> list[tuple[float, float]]:
        self.asked.append("faces")
        self.videos.append(video)
        return list(self.faces)


# ---------------------------------------------------------------- the project


class Demo:
    """A made-up scripted video, media/standard/demo, with a spine that is only a name."""

    def __init__(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.monkeypatch = monkeypatch
        self.root = tmp_path / "media" / "standard" / "demo"
        self.overlays = self.root / "overlays"
        self.script_path = self.root / "SCRIPT.md"
        self.spine = self.root / "spine" / "demo EDIT.mp4"
        self.words_path = self.root / "spine" / "demo EDIT.medium-words.json"
        self.spine.parent.mkdir(parents=True)
        self.printed: list[str] = []                         # the lines the last run printed
        self.outside = Outside()
        monkeypatch.setattr(subprocess, "run", self.outside.run)
        monkeypatch.setattr(subprocess, "Popen", self.outside.popen)
        monkeypatch.setattr("face_scenes.detect", self.outside.detect)

    # what is there before the run
    def script(self, *lines: str, cards: str = CARDS) -> None:
        """SCRIPT.md: the first of `lines` is line 4 of the file (FIRST), the cards come last."""
        self.script_path.write_text(HEAD + "\n".join(lines) + "\n" + cards, encoding="utf-8")

    def said(self, *phrases: tuple[float, str]) -> None:
        self.words(spoken(*phrases))

    def words(self, words: list[dict[str, Any]]) -> None:
        """The words JSON as the transcriber writes it, half of the words in each of two segments."""
        half = len(words) // 2
        self.words_path.write_text(json.dumps({"text": "", "segments": [{"words": words[:half]}, {"words": words[half:]}]}),
                                   encoding="utf-8")

    def inserts(self, *clips: dict[str, Any], **more: Any) -> None:
        """inserts.json, as `clip_insert.py bake` leaves it in overlays/."""
        self.write_json("inserts.json", {"words": str(self.words_path), "spine": str(self.spine), "inserts": list(clips), **more})

    def write_json(self, name: str, data: object) -> None:
        self.overlays.mkdir(exist_ok=True)
        (self.overlays / name).write_text(json.dumps(data), encoding="utf-8")

    # the run
    def main(self, *options: str, script: str | None = None) -> object:
        """`cue_script.py SCRIPT.md --words <words> <options>` -> its exit code. The script always ends by exiting."""
        self.monkeypatch.setattr("sys.argv", ["cue_script.py", script or str(self.script_path), "--words", str(self.words_path), *options])
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                cue_script.main()
        except SystemExit as e:
            return e.code
        finally:
            self.printed = out.getvalue().splitlines()
        raise AssertionError("cue_script.main() came back instead of exiting")

    def cues(self, *options: str) -> dict[str, Any]:
        """Run it -> the cues.json it wrote."""
        self.main(*options)
        return json.loads(self.text("cues.json"))

    # what the run left
    def text(self, name: str) -> str:
        """A file of overlays/, its line ends as they are."""
        return (self.overlays / name).read_bytes().decode("utf-8")

    def section(self, number: str) -> list[str]:
        """The lines of one section of CUE-REPORT.md, its heading and the empty lines left out."""
        parts = self.text("CUE-REPORT.md").split("\n## ")
        return [x for x in next(p for p in parts if p.startswith(f"{number}. ")).split("\n")[1:] if x]


def clip(at: float, dur: float, *, after: int, line: int, clips: Sequence[str] = ("one", "two")) -> dict[str, Any]:
    """One entry of inserts.json."""
    return {"id": "CLIP-MONTAGE", "after_line": after, "line": line, "at": at, "dur": dur, "clips": [{"file": c} for c in clips]}


def windows(cues: dict[str, Any]) -> dict[int, tuple[float, float]]:
    """Every line that has a window: script line -> (from, to)."""
    return {r["n"]: (r["tIn"], r["tOut"]) for r in cues["lines"] if r["tIn"] is not None}
