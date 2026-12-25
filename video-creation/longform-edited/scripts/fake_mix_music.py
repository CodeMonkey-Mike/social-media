"""Stand-ins for the tests that pin mix_music.py (Mike's order D3-1, roadmap D3): a made-up longform-edited project in a temp
folder, and everything the script asks outside itself. No ffprobe or ffmpeg runs, and no real project or sound is read.

- `Demo` is the project: it writes MUSIC-PLAN.json, the paused sidecar, EDIT-PLAN.md, TRANSITION-PLAN.json, the transition
  library and the sounds, and runs `mix_music.main()` the way the command line does.
- `Outside` answers ffprobe's and ffmpeg's measuring questions from tables by file name, on the `subprocess` module itself, so
  it still answers after the code that asks has moved. It keeps every command, in order, and the filter text of the mix, read
  where the command says it is.
- `FOLDERS` says which module holds the script's three asset folders: the one thing the cut into modules may change here.
"""
from __future__ import annotations

import contextlib
import io
import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

import mix_music

FOLDERS = {"SFX_ROOT": "sound_files", "TR_ROOT": "sound_files", "LIB": "mix_files"}
REPO = Path(__file__).resolve().parents[3]
OPTIONS = {"capture_output": True, "text": True}             # how every program is started
Meter = tuple[str | None, str | None]                        # integrated loudness and peak, as ffmpeg prints them


# ---------------------------------------------------------------- the programs


def length_command(path: Path | str) -> list[str]:
    return ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]


def loudness_command(path: Path | str) -> list[str]:
    return ["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"]


def window_command(path: Path | str, start: str, end: str) -> list[str]:
    return ["ffmpeg", "-hide_banner", "-nostats", "-ss", start, "-to", end, "-i", str(path), "-vn", "-af", "ebur128", "-f", "null", "-"]


def without_command(path: Path | str, windows: str) -> list[str]:
    """The loudness of the file with some windows left out; `windows` as the filter names them."""
    return ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af",
            f"aselect='not({windows})',asetpts=N/SR/TB,ebur128", "-f", "null", "-"]


def mix_command(inputs: list[str], out: Path) -> list[str]:
    return ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-/filter_complex", str(out.with_suffix(".filtergraph.txt")),
            "-map", "0:v", "-c:v", "copy", "-map", "[ao]", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]


def reading(loudness: str | None, peak: str | None) -> str:
    """What ebur128 prints: a line as it goes, then the summary, which is the one that counts. None = it measured nothing."""
    lines = ["[Parsed_ebur128_0 @ 0001] t: 0.4  M: -40.1 S:-120.7     I: -70.0 LUFS       LRA:   0.0 LU"] if loudness else []
    lines += [f"    I:         {loudness} LUFS", "    Threshold: -33.9 LUFS"] if loudness else []
    lines += ["    Peak:       -60.0 dBFS", f"    Peak:       {peak} dBFS"] if peak else []
    return "\n".join(["Input #0, mov,mp4", *lines, ""])


class Outside:
    """ffprobe and ffmpeg. A command it doesn't know fails the test."""

    def __init__(self) -> None:
        self.commands: list[list[str]] = []
        self.options: list[dict[str, Any]] = []
        self.lengths: dict[str, str] = {}                    # file name -> what ffprobe prints; nothing when not named
        self.loud: dict[str, Meter] = {}                     # file name -> (loudness, peak)
        self.windows: dict[str, str | None] = {}             # "10.000-14.000" or "the rest" -> loudness
        self.filter = ""                                     # the filter text the last mix was given
        self.code = 0                                        # how the mix ends, and what ffmpeg says then
        self.error: str | None = ""                          # None = Python could not decode it

    def run(self, cmd: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        self.commands.append(cmd)
        self.options.append(options)
        name = Path(cmd[cmd.index("-i") + 1]).name if "-i" in cmd else Path(cmd[-1]).name
        if cmd[0] == "ffprobe":
            return subprocess.CompletedProcess(cmd, 0, self.lengths.get(name, ""), "")
        assert cmd[0] == "ffmpeg", cmd
        if "-/filter_complex" in cmd:
            return self._mix(cmd)
        if "-nostats" in cmd:
            window = f"{cmd[cmd.index('-ss') + 1]}-{cmd[cmd.index('-to') + 1]}" if "-ss" in cmd else "the rest"
            return subprocess.CompletedProcess(cmd, 0, "", reading(self.windows.get(window), None))
        assert "ebur128=peak=true" in cmd, cmd
        return subprocess.CompletedProcess(cmd, 0, "", reading(*self.loud.get(name, (None, None))))

    def _mix(self, cmd: list[str]) -> subprocess.CompletedProcess[str]:
        self.filter = Path(cmd[cmd.index("-/filter_complex") + 1]).read_bytes().decode("utf-8")
        if self.code == 0:
            Path(cmd[-1]).write_text("a mixed video", encoding="utf-8")
        return subprocess.CompletedProcess(cmd, self.code, "", self.error)

    def popen(self, cmd: list[str], **options: Any) -> None:
        raise AssertionError(f"mix_music.py started a program on its own: {cmd}")


# ---------------------------------------------------------------- the rows of a project


def bed(start: float, end: float, **more: Any) -> dict[str, Any]:
    """A bed of MUSIC-PLAN.json, its times in source-spine seconds."""
    return {"chapter": "CH1", "span": [start, end], "source_file": "music/one.mp3", "remotion_gain_db": -20.0, **more}


def dip(start: float, end: float, gain_db: float, **more: Any) -> dict[str, Any]:
    return {"window": [start, end], "gain_db": gain_db, **more}


def card(at: float, **more: Any) -> dict[str, Any]:
    return {"at": at, "card": "A CHAPTER", **more}


def beat(at: float, dur: float) -> dict[str, Any]:
    return {"at": at, "dur": dur, "beat": True}


def clip(at: float, dur: float) -> dict[str, Any]:
    return {"at": at, "dur": dur, "clip": "a clip.mp4"}


# ---------------------------------------------------------------- the project


class Demo:
    """A made-up video, media/demo, 60 s long, with its voice in assets/spine.mp4 and an empty paused sidecar."""

    def __init__(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.monkeypatch = monkeypatch
        self.root = tmp_path / "media" / "demo"
        self.video = self.root / "_previews" / "demo-draft-v1.mp4"
        self.out = self.root / "_previews" / "demo-draft-v1-mix.mp4"
        self.spine = self.root / "assets" / "spine.mp4"
        self.sounds, self.moves = tmp_path / "assets" / "sfx", tmp_path / "assets" / "transitions"
        self.printed, self.complained = "", ""               # stdout and stderr of the last run
        self.outside = Outside()
        for folder in (self.video.parent, self.spine.parent, self.root / "spine", self.sounds, self.moves):
            folder.mkdir(parents=True)
        self.a_file(self.video, "60.000000\n")
        self.a_file(self.spine, "60.000000\n")
        self.outside.loud = {self.spine.name: ("-20.0", "-3.0"), self.out.name: ("-16.5", "-1.6")}
        self.paused()
        monkeypatch.setattr(subprocess, "run", self.outside.run)
        monkeypatch.setattr(subprocess, "Popen", self.outside.popen)
        for name, where in (("SFX_ROOT", self.sounds), ("TR_ROOT", self.moves), ("LIB", self.moves / "library.json")):
            monkeypatch.setattr(f"{FOLDERS[name]}.{name}", where)

    # what is there before the run
    def a_file(self, path: Path, length: str = "") -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("media", encoding="utf-8")
        self.outside.lengths[path.name] = length
        return path

    def sound(self, rel: str, length: str = "1.000000\n", meter: Meter = (None, None)) -> str:
        """A sound of the sound library -> its path as the mix names it."""
        path = self.a_file(self.sounds / rel, length)
        self.outside.loud[path.name] = meter
        return str(path)

    def write_json(self, name: str, data: object) -> Path:
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def plan(self, *beds: dict[str, Any], **more: Any) -> None:
        self.write_json("MUSIC-PLAN.json", {"beds": list(beds), **more})

    def paused(self, *pauses: dict[str, Any], name: str = "ALL.g", **more: Any) -> None:
        self.write_json(f"spine/{name}.paused.json", {"pauses": list(pauses), "pause_s": 1.5, **more})

    def log(self, *lines: str) -> None:
        """EDIT-PLAN.md, the event log."""
        (self.root / "EDIT-PLAN.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def transitions(self, *rows: dict[str, Any]) -> None:
        self.write_json("TRANSITION-PLAN.json", {"transitions": list(rows)})

    def library(self, rows: object) -> None:
        (self.moves / "library.json").write_text(json.dumps(rows), encoding="utf-8")

    # the run
    def main(self, *options: str) -> object:
        """`mix_music.py media/demo --video <draft> <options>` -> its exit code, 0 when it ran to its end."""
        self.monkeypatch.setattr("sys.argv", ["mix_music.py", str(self.root), "--video", str(self.video), *options])
        self.outside.commands, self.outside.options, self.outside.filter = [], [], ""
        out, err = io.StringIO(), io.StringIO()
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                mix_music.main()
        except SystemExit as e:
            return 0 if e.code is None else e.code
        finally:
            self.printed, self.complained = out.getvalue(), err.getvalue()
        return 0

    def mixed(self, *options: str) -> dict[str, Any]:
        """Run it to its end -> the mix-audio.json it wrote."""
        assert self.main(*options) == 0, self.complained
        return json.loads(self.side())

    # what the run left
    def side(self) -> str:
        """mix-audio.json, letter for letter."""
        return (self.root / "mix-audio.json").read_bytes().decode("utf-8")

    @property
    def lines(self) -> list[str]:
        return self.printed.splitlines()

    @property
    def warnings(self) -> list[str]:
        """The `warn` and `WARN` lines, in order."""
        return [line for line in self.lines if "warn" in line.lower()]

    def chain(self, k: int) -> str:
        """The part of the filter text that starts at input `k`."""
        return next(c for c in self.outside.filter.split(";") if c.startswith(f"[{k}:a]"))

    @property
    def asked(self) -> list[str]:
        """Every command in a few words, the file by its name: "length one.mp3", "loudness spine.mp4", "window ...", "mix"."""
        return [in_words(cmd) for cmd in self.outside.commands]


def in_words(cmd: list[str]) -> str:
    if cmd[0] == "ffprobe":
        return f"length {Path(cmd[-1]).name}"
    if "-/filter_complex" in cmd:
        return "mix"
    name = Path(cmd[cmd.index("-i") + 1]).name
    if "-ss" in cmd:
        return f"window {name} {cmd[cmd.index('-ss') + 1]}-{cmd[cmd.index('-to') + 1]}"
    return f"rest {name}" if "-nostats" in cmd else f"loudness {name}"
