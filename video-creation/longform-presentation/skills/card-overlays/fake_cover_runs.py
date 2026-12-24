"""Stand-ins for the tests that pin cover_runs.py (Mike's order D3-1, roadmap D3): a made-up project in a temp folder, and
everything the script starts outside itself. No ffprobe, ffmpeg, html_clip.py, card_overlays.py or browser runs.

- `Demo` is the project: it writes cues.json, the cards, the chart pages and the beats, and runs `cover_runs.main()` the
  way the command line does.
- `Outside` answers for the programs, on the `subprocess` module itself, so it still answers after the code that starts them
  has moved. It keeps every command in the order it was started. A frame at full size is 6 MB, so the frames sent to the
  encoder are never kept: only a short print of each, and how many times it came in a row.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import re
import subprocess
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from PIL import Image, ImageDraw

import cover_runs

HERE = Path(__file__).resolve().parent
PAGE = "<script>window.setT = t => {}</script>"
CROP = {"x": 100, "y": 50, "w": 1600, "h": 900}


# ---------------------------------------------------------------- the programs


@dataclass(frozen=True)
class Grab:
    """One frame asked of ffmpeg: which file, when, at what size, cut from which part."""
    path: Path
    t: str
    crop: str
    w: int
    h: int


@dataclass
class Encoder:
    """The ffmpeg that reads raw frames: `held` is each frame's short print and how many times it came in a row."""
    out: Path
    code: int
    held: list[tuple[str, int]] = field(default_factory=list[tuple[str, int]])
    sizes: set[int] = field(default_factory=set[int])
    closed: bool = False
    last: bytes = b""

    @property
    def stdin(self) -> Encoder:
        return self

    def write(self, buf: bytes) -> int:
        name = self.held[-1][0] if buf is self.last else hashlib.sha256(buf).hexdigest()[:8]
        self.last = buf
        if self.held and self.held[-1][0] == name:
            self.held[-1] = (name, self.held[-1][1] + 1)
        else:
            self.held.append((name, 1))
        self.sizes.add(len(buf))
        return len(buf)

    def close(self) -> None:
        self.closed = True

    def wait(self) -> int:
        assert self.closed, "the encoder's input was never closed"
        self.out.write_text("a run clip", encoding="utf-8")
        return self.code

    @property
    def frames(self) -> int:
        return sum(n for _, n in self.held)

    @property
    def counts(self) -> list[int]:
        return [n for _, n in self.held]

    @property
    def print(self) -> str:
        """One short print of the whole clip: every frame, in order, with its count."""
        return hashlib.sha256(json.dumps(self.held).encode()).hexdigest()[:16]


@dataclass
class Decoder:
    """The ffmpeg that plays a clip as raw frames: `length` of them, each with its own two shades."""
    clip: Path
    length: int
    read_frames: int = 0
    closed: bool = False
    waited: bool = False

    @property
    def stdout(self) -> Decoder:
        return self

    def read(self, size: int) -> bytes:
        if self.read_frames >= self.length:
            return b""
        i = self.read_frames
        self.read_frames += 1
        half = size // 2
        shade = sum(self.clip.name.encode()) + 9 * i
        return bytes([shade % 256]) * half + bytes([(shade + 90) % 256]) * (size - half)

    def close(self) -> None:
        self.closed = True

    def wait(self) -> int:
        self.waited = self.closed
        return 0


def flat(shade: int = 40) -> Callable[[Grab], bytes]:
    """A video that is one grey from its first frame to its last."""
    return lambda g: bytes([shade]) * (g.w * g.h * 3)


def scene(g: Grab) -> bytes:
    """A video whose picture changes with the second, with the file, and from edge to edge."""
    picture: Any = np.empty((g.h, g.w, 3), dtype=np.uint8)
    picture[:, :, 0] = int(float(g.t) * 8) % 256
    picture[:, :, 1] = np.arange(g.w) * 200 // g.w
    picture[:, :, 2] = np.arange(g.h)[:, None] * 100 // g.h + 5 * len(g.path.name)
    return picture.tobytes()


class Outside:
    """Every program cover_runs.py starts, by what it is asked. A command it doesn't know fails the test."""

    def __init__(self) -> None:
        self.commands: list[list[str]] = []
        self.options: list[dict[str, Any]] = []
        self.rate, self.duration = "10/1\n", "30.000000\n"
        self.size: dict[Path, str] = {}                      # a file's "width\nheight\n"; 1920x1080 when not named
        self.length: dict[Path, int] = {}                    # a clip's frames
        self.encoded: dict[str, int] = {}                    # frames ffprobe counts in a finished run clip, when not all
        self.codes: dict[str, int] = {}                      # exit code of "ffmpeg", "html_clip.py", "card_overlays.py"
        self.html_writes = True
        self.picture: Callable[[Grab], bytes] = flat()
        self.encoders: list[Encoder] = []
        self.decoders: list[Decoder] = []
        self.measured: list[tuple[Any, ...]] = []
        self.crop: dict[str, Any] | None = {"crop": dict(CROP), "scale": 1.2, "centered": True, "note": "é"}

    # what the subprocess module's own two names are replaced with
    def run(self, cmd: list[str], **options: Any) -> subprocess.CompletedProcess[Any]:
        self._keep(cmd, options)
        if cmd[0] == "ffprobe":
            return subprocess.CompletedProcess(cmd, 0, self._facts(cmd), "")
        if cmd[0] == "ffmpeg":
            return subprocess.CompletedProcess(cmd, 0, self.picture(grab(cmd)), b"")
        tool = Path(cmd[2]).name
        if tool == "html_clip.py" and self.html_writes:
            clip = Path(cmd[cmd.index("--out") + 1])
            clip.write_text("a chart clip", encoding="utf-8")
            self.length[clip] = int(cmd[cmd.index("--frames") + 1])
        assert tool in ("html_clip.py", "card_overlays.py"), cmd
        return subprocess.CompletedProcess(cmd, self.codes.get(tool, 0))

    def popen(self, cmd: list[str], **options: Any) -> Encoder | Decoder:
        self._keep(cmd, options)
        assert cmd[0] == "ffmpeg", cmd
        if cmd[-1] == "-":
            clip = Path(cmd[cmd.index("-i") + 1])
            self.decoders.append(Decoder(clip, self.length.get(clip, 0)))
            return self.decoders[-1]
        self.encoders.append(Encoder(Path(cmd[-1]), self.codes.get("ffmpeg", 0)))
        return self.encoders[-1]

    def measure(self, *args: Any, **options: Any) -> dict[str, Any] | None:
        """face_scenes.measure, the measured face crop."""
        self.measured.append((*args, options))
        return None if self.crop is None else dict(self.crop)

    def _keep(self, cmd: list[str], options: dict[str, Any]) -> None:
        self.commands.append(cmd)
        self.options.append(options)

    def _facts(self, cmd: list[str]) -> str:
        path, asked = Path(cmd[-1]), cmd[cmd.index("-show_entries") + 1]
        done = next((e for e in reversed(self.encoders) if e.out == path), None)
        length = self.encoded.get(path.name, done.frames) if done else self.length.get(path)
        answers = {"stream=r_frame_rate": self.rate, "format=duration": self.duration,
                   "stream=width,height": self.size.get(path, "1920\n1080\n"),
                   "stream=nb_frames": "" if length is None else f"{length}\n"}
        return answers[asked]

    # what a test asks of the record
    def started(self, *, without: Sequence[str] = ()) -> list[list[str]]:
        """The commands in order, those with one of the words in `without` left out."""
        return [c for c in self.commands if not any(w in c for w in without)]

    @property
    def grabs(self) -> list[Grab]:
        return [grab(c) for c in self.commands if is_grab(c)]


def is_grab(cmd: list[str]) -> bool:
    return cmd[0] == "ffmpeg" and "-frames:v" in cmd


def grab(cmd: list[str]) -> Grab:
    m = re.fullmatch(r"(?:crop=([\d:]+),)?scale=(\d+):(\d+)", cmd[cmd.index("-vf") + 1])
    assert m is not None, cmd
    return Grab(Path(cmd[cmd.index("-i") + 1]), cmd[cmd.index("-ss") + 1], m[1] or "", int(m[2]), int(m[3]))


def probe_command(entries: str, path: Path, *, stream: bool = True) -> list[str]:
    return ["ffprobe", "-v", "error", *(["-select_streams", "v:0"] if stream else []), "-show_entries", entries,
            "-of", "default=nw=1:nk=1", str(path)]


def grab_command(path: Path, t: str, vf: str) -> list[str]:
    return ["ffmpeg", "-v", "error", "-ss", t, "-i", str(path), "-frames:v", "1", "-vf", vf,
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]


# ---------------------------------------------------------------- the pictures


def words_drawn(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, tuple[float, float], str]]:
    """The words written on pictures from now on: (words, place, colour). They are not drawn, so a picture's print doesn't
    hang on the font."""
    drawn: list[tuple[str, tuple[float, float], str]] = []

    def text(self: object, xy: tuple[float, float], words: str, fill: str) -> None:
        drawn.append((words, xy, fill))
    monkeypatch.setattr(ImageDraw.ImageDraw, "text", text)
    return drawn


def pictures(folder: Path) -> dict[str, tuple[int, int, str]]:
    """Every picture in a folder: its width, its height and a short print of its pixels."""
    found: dict[str, tuple[int, int, str]] = {}
    for path in sorted(folder.iterdir()):
        with Image.open(path) as im:
            found[path.name] = (*im.size, hashlib.sha256(im.tobytes()).hexdigest()[:16])
    return found


# ---------------------------------------------------------------- the cues


def line(n: int, t_in: float | None, t_out: float | None, *, tag: str = "COVER", heard: str = "", **more: Any) -> dict[str, Any]:
    """A line of cues.json, as cue_script.py writes it. No window = he didn't say it."""
    status = "MISSING" if t_in is None else "KEPT"
    return {"n": n, "tag": tag, "status": status, "tIn": t_in, "tOut": t_out, "heard": heard or f"line {n}", **more}


def seg(card: str, t_in: float, t_out: float, *, state: str | None = None, kind: str = "card") -> dict[str, Any]:
    """One card window of a run."""
    return {"card": card, "state": state, "kind": kind, "tIn": t_in, "tOut": t_out}


def run_of(run_id: str, lines: Sequence[int], *segments: dict[str, Any]) -> dict[str, Any]:
    return {"id": run_id, "tIn": segments[0]["tIn"], "tOut": segments[-1]["tOut"], "lines": list(lines), "segments": list(segments)}


# ---------------------------------------------------------------- the project


class Demo:
    """A made-up scripted video, media/standard/<name>, with a spine and nothing else."""

    def __init__(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str = "demo") -> None:
        self.monkeypatch = monkeypatch
        self.root = tmp_path / "media" / "standard" / name
        self.overlays = self.root / "overlays"
        self.cues_path = self.overlays / "cues.json"
        self.overlays.mkdir(parents=True)
        self.spine = self.touch(self.root / "spine" / f"{name} EDIT.mp4")
        self.printed: list[str] = []                         # the lines the last run printed
        self.outside = Outside()
        monkeypatch.setattr(subprocess, "run", self.outside.run)
        monkeypatch.setattr(subprocess, "Popen", self.outside.popen)
        monkeypatch.setattr("face_scenes.measure", self.outside.measure)

    def touch(self, path: Path, text: str = "a video", mtime: int = 1_700_000_000) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        os.utime(path, (mtime, mtime))
        return path

    def write_json(self, name: str, data: object) -> Path:
        """A JSON file in overlays/."""
        path = self.overlays / name
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return path

    def cues(self, *runs: dict[str, Any], lines: Sequence[dict[str, Any]] | None = None, **more: Any) -> None:
        """cues.json: a line for every run's lines unless the test brings its own, and the spine unless told otherwise."""
        if lines is None:
            lines = [line(n, r["tIn"], r["tOut"]) for r in runs for n in r["lines"]]
        self.write_json("cues.json", {"spine": str(self.spine), "lines": list(lines), "runs": list(runs), **more})

    def still(self, name: str, seed: int, *, folder: str = "assets/cards", size: tuple[int, int] = (1920, 1080),
              mode: str = "RGB") -> Path:
        """A card still with something on it everywhere, so a frame that is shifted, scaled or blended prints differently."""
        w, h = size
        x, y = np.arange(w), np.arange(h)[:, None]
        rgb: Any = np.empty((h, w, 3), dtype=np.uint8)
        rgb[:, :, 0], rgb[:, :, 1] = (x // 5 + 37 * seed) % 256, (y // 3 + 11 * seed) % 256
        rgb[:, :, 2] = (x // 60 + y // 60) % 2 * (30 * seed % 226)
        path = self.root / folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(rgb).convert(mode).save(path, compress_level=1)
        os.utime(path, (1_700_000_000 + seed, 1_700_000_000 + seed))
        return path

    def page(self, name: str, *, folder: str = "assets/charts", text: str = PAGE, mtime: int = 1_700_000_100) -> Path:
        return self.touch(self.root / folder / name, text, mtime)

    def beat(self, name: str, frames: int, *, folder: str = "assets/whiteboard", size: str = "1920\n1080\n") -> Path:
        path = self.touch(self.root / folder / name, "a beat", 1_700_000_200)
        self.outside.length[path], self.outside.size[path] = frames, size
        return path

    def main(self, *options: str, cues: str | None = None) -> int | str:
        """`cover_runs.py <cues.json> <options>` -> its exit code, or the message it stopped with. 0 = it ran to its end."""
        self.monkeypatch.setattr("sys.argv", ["cover_runs.py", cues or str(self.cues_path), *options])
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                cover_runs.main()
        except SystemExit as e:
            return 0 if e.code is None else e.code
        finally:
            self.printed = out.getvalue().splitlines()
        return 0
