"""Stand-ins for the tests that pin analyze-music.py (Mike's order D3-2, roadmap D3): a made-up video-creation folder with a
music catalog and track folders in a temp folder, and everything the script asks outside itself. No ffprobe or ffmpeg runs, no
real sound is read, and the real catalog is never opened.

- `analyze_music` is the script, loaded from its path: its name has a hyphen, so `import` can't name it. Once it is loaded its
  two folders point at nothing and it can start no program, so a test that forgets to use `Music` fails instead of reaching the
  real catalog or a real sound.
- `Music` is the made-up folder: it writes the catalog and the sound files, and runs the script's `main()` the way the command
  line does, or its `analyze_track` on one track. What has no order of its own, or gets one from Windows, comes from the back
  here (`backwards`, `Backwards`), so a script that forgot to sort it is never right by luck.
- `Outside` answers ffprobe and ffmpeg on the `subprocess` module itself, so it still answers after the code that asks has moved.
- `steps`, `levels` and `hits` make the sounds, with numpy: a file in a track folder holds a few made-up bytes, and its samples
  are what `Outside` answers for it.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import runpy
import shutil
import subprocess
import sys
from collections.abc import Callable, Iterator
from datetime import datetime, timezone, tzinfo
from pathlib import Path
from types import SimpleNamespace
from typing import Any  # a numpy audio array: the type checker's environment has no numpy

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
SR = 22050                                                   # the script's own sample rate


def load() -> Any:
    """The script as a module, with its folder first on sys.path as when Python runs it by path."""
    sys.path.insert(0, str(HERE))
    spec = importlib.util.spec_from_file_location("analyze_music", HERE / "analyze-music.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


analyze_music = load()
REAL_ROOT, REAL_LIBRARY = analyze_music.VC_ROOT, analyze_music.LIBRARY
analyze_music.VC_ROOT = HERE / "no-such-folder"
analyze_music.LIBRARY = HERE / "no-such-folder" / "library.json"
REAL_RUN, REAL_ITERDIR = subprocess.run, Path.iterdir


def only_replaced(cmd: list[str], **options: Any) -> Any:
    """`subprocess.run` as the script gets it: nothing starts before a test has put a stand-in there."""
    assert subprocess.run is not REAL_RUN, f"this test forgot to use Music: {cmd}"
    return subprocess.run(cmd, **options)


analyze_music.subprocess = SimpleNamespace(run=only_replaced)


# ---------------------------------------------------------------- the sounds


def levels(*parts: tuple[float, float]) -> Any:
    """A mono sound of constant levels: (dB, seconds) one after another. A constant level has no drum hits in it."""
    return np.concatenate([np.full(round(seconds * SR), 10 ** (db / 20), dtype=np.float32) for db, seconds in parts])


def steps(env: str) -> Any:
    """The sound whose envelope reads `env`: 2 s for each digit, at the middle of the 3 dB that digit stands for."""
    return levels(*[(3 * int(digit) - 34.5, 2.0) for digit in env])


def hits(sound: Any, count: int) -> Any:
    """The sound with `count` drum hits spread over it. A hit turns every other sample upside down for 0.05 s: the level
    stays as it was, but the sound jumps from sample to sample."""
    struck = sound.copy()
    for k in range(count):
        start = int((k + 0.5) * len(sound) / count)
        struck[start:start + SR // 20:2] *= -1
    return struck


# ---------------------------------------------------------------- the programs and the clock


def channels_command(path: Path | str) -> list[str]:
    return ["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels", "-of", "csv=p=0", str(path)]


def samples_command(path: Path | str) -> list[str]:
    return ["ffmpeg", "-v", "error", "-i", str(path), "-ar", "22050", "-f", "f32le", "-"]


class Outside:
    """ffprobe and ffmpeg. A command or a file it doesn't know fails the test."""

    def __init__(self) -> None:
        self.commands: list[list[str]] = []
        self.options: list[dict[str, Any]] = []
        self.sounds: dict[str, tuple[str, bytes]] = {}       # path -> (the channel count ffprobe prints, the raw samples)
        self.broken: set[str] = set()                        # the paths ffprobe can't read

    def run(self, cmd: list[str], **options: Any) -> subprocess.CompletedProcess[Any]:
        self.commands.append(cmd)
        self.options.append(options)
        assert cmd[0] in ("ffprobe", "ffmpeg"), cmd
        path = cmd[-1] if cmd[0] == "ffprobe" else cmd[cmd.index("-i") + 1]
        if path in self.broken and options.get("check"):
            raise subprocess.CalledProcessError(1, cmd)
        channels, samples = self.sounds[path]
        return subprocess.CompletedProcess(cmd, 0, channels if cmd[0] == "ffprobe" else samples, "")


def no_program(cmd: object, **options: object) -> None:
    raise AssertionError(f"analyze-music.py started a program on its own: {cmd}")


class Clock(datetime):
    """Nine tenths past 14:36:09 on 2026-07-22, for whoever asks for UTC."""

    @classmethod
    def now(cls, tz: tzinfo | None = None) -> Clock:
        assert tz is timezone.utc
        return cls(2026, 7, 22, 14, 36, 9, 900000, tzinfo=tz)


# ---------------------------------------------------------------- what comes from the back, and what is on the screen


def backwards(folder: Path) -> Iterator[Path]:
    """`Path.iterdir` from Z to A. Windows gives the files of a folder from A to Z by itself."""
    return iter(sorted(REAL_ITERDIR(folder), reverse=True))


class Backwards(set[Any]):
    """The script's `set()`, read from Z to A. The order of a real one changes from run to run."""

    def __iter__(self) -> Iterator[Any]:
        return iter(sorted(super().__iter__(), reverse=True))


class Screen(io.StringIO):
    """What a run prints; `shown` is what of it is on the screen already, because it was flushed."""
    shown = ""

    def flush(self) -> None:
        self.shown = self.getvalue()


# ---------------------------------------------------------------- the folder


class Music:
    """A made-up video-creation folder: assets/music with its catalog, library.json, and a folder for each track."""

    def __init__(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.monkeypatch = monkeypatch
        self.root = tmp_path / "video-creation"
        self.library = self.root / "assets" / "music" / "library.json"
        self.library.parent.mkdir(parents=True)
        self.printed = ""                                    # what the last run printed
        self.screen = Screen()                               # what this run prints
        self.outside = Outside()
        monkeypatch.setattr(subprocess, "run", self.outside.run)
        monkeypatch.setattr(subprocess, "Popen", no_program)
        monkeypatch.setattr(analyze_music, "VC_ROOT", self.root)
        monkeypatch.setattr(analyze_music, "LIBRARY", self.library)
        monkeypatch.setattr(analyze_music, "datetime", Clock)
        monkeypatch.setattr(analyze_music, "set", Backwards, raising=False)
        monkeypatch.setattr(Path, "iterdir", backwards)

    # what is there before the run
    def sound(self, rel: str, samples: Any, channels: str | None = None) -> Path:
        """A sound file of assets/music. `channels` is what ffprobe prints for it; left out, what the samples have."""
        path = self.library.parent / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"made up")
        count = samples.shape[1] if samples.ndim == 2 else 1
        self.outside.sounds[str(path)] = (f"{count}\n" if channels is None else channels, samples.astype("<f4").tobytes())
        return path

    def broken(self, rel: str) -> Path:
        """A sound file ffprobe can't read."""
        path = self.sound(rel, steps("5"))
        self.outside.broken.add(str(path))
        return path

    def song(self, name: str, **more: Any) -> dict[str, Any]:
        """A track not measured yet, 2 s long and alone in its folder -> its catalog entry."""
        self.sound(f"{name}/{name}.wav", steps("5"))
        return {"id": name, "folder": f"assets/music/{name}", "primary_file": f"{name}.wav", **more}

    def catalog(self, *tracks: dict[str, Any], **more: Any) -> None:
        """library.json, its tracks last."""
        self.library.write_text(json.dumps({**more, "tracks": list(tracks)}, ensure_ascii=False), encoding="utf-8")

    # the runs
    def captured(self, call: Callable[[], object]) -> object:
        """Call it, keep what it prints -> the exit code or text it ends with, 0 when it returns."""
        self.screen = Screen()
        try:
            with contextlib.redirect_stdout(self.screen):
                call()
        except SystemExit as e:
            return e.code
        finally:
            self.printed = self.screen.getvalue()
        return 0

    def main(self, *argv: str) -> object:
        """`analyze-music.py <argv>` -> how it ends: 0, or the text sys.exit prints on stderr with exit code 1. A `main` that has
        moved to a module with a LIBRARY of its own is stopped first: the made-up one doesn't reach it there."""
        found = analyze_music.main.__globals__["LIBRARY"]
        assert found == self.library, f"it would work on {found}"
        self.monkeypatch.setattr("sys.argv", ["analyze-music.py", *argv])
        return self.captured(analyze_music.main)

    def by_path(self, *argv: str) -> object:
        """The same as Python runs it by its path: a copy of it, in the made-up folder, so the catalog it finds is the made-up one.
        That is checked first, on the copy loaded without its `main()`: a copy that finds another catalog would rewrite it."""
        folder = self.root / "skills" / "music-sourcing" / "scripts"
        folder.mkdir(parents=True, exist_ok=True)
        copied = shutil.copy(HERE / "analyze-music.py", folder)
        found = runpy.run_path(str(copied))["LIBRARY"]
        assert found == self.library, f"it would work on {found}"
        self.monkeypatch.setattr("sys.argv", [str(copied), *argv])
        return self.captured(lambda: runpy.run_path(str(copied), run_name="__main__"))

    def measure(self, track: dict[str, Any], dry: bool = False) -> list[str]:
        """`analyze_track` on one track, which it changes -> the lines it prints."""
        self.captured(lambda: analyze_music.analyze_track(track, dry))
        return self.lines

    # what the run left
    @property
    def lines(self) -> list[str]:
        return self.printed.splitlines()

    def written(self) -> dict[str, Any]:
        return json.loads(self.library.read_bytes().decode("utf-8"))

    def tracks(self) -> dict[str, dict[str, Any]]:
        """The tracks of the written catalog by their id."""
        return {track["id"]: track for track in self.written()["tracks"]}
