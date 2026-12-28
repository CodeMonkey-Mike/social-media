"""fake_bearmarkets.py: a made-up transitions folder for the tests of _build-bearmarkets-rows.py and of the modules cut
from it only (order D3-2): nothing else imports it.

The script's name has hyphens, so it is loaded here from its path, once, as `B`. Its default run rewrites the real
library.json and every run starts ffprobe and ffmpeg on the real plate, so no test runs it as a script, and
World.set_up points it at pytest's temp folder before a test calls anything that reads or writes:
- HERE, LIB_JSON, SHAKE_DIR and PUMPKIN are paths under that folder;
- run is `Outside`, which answers for ffprobe and ffmpeg and keeps every command. Starting a real process fails the test.

The made-up numbers: a shake's four corners each move on a wave of their own (`corner_xy`), and the pumpkin's alpha is
an opaque block in the top left of every frame (`opaque_block`), so the share of the picture it covers can be counted.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, NoReturn

import numpy as np
import pytest

FOLDER = Path(__file__).resolve().parent
FAIL = "BEAR MARKETS BUILD FAIL: "
KEYS = 1500                                      # the keys of a 60 s master, one every 0.04 s
CORNERS = {"ul": (0, 0), "ur": (1, 0), "ll": (0, 1), "lr": (1, 1)}   # of the frame, in frame fractions
OUTSIDE = {"2x": 0.05, "3x": 0.06}               # how far the pinned picture reaches past the frame on every side
WAVE = {"ul": 7, "ur": 11, "ll": 13, "lr": 17}   # each corner steps through its waves at its own pace
EXPORT_NAME = {"ul": "upper_left", "ur": "upper_right", "ll": "lower_left", "lr": "lower_right"}
LENS = {"2x": 2, "3x": 3.5}
PRESET = {"2x": "Motion Shake Optics - 2x", "3x": "Motion Shake Optics - 3x"}
FRAME_W, FRAME_H = 480, 270                      # the size the alpha is measured at
FRAMES = 306
PLATE_BYTES = b"made-up plate" * 100_000         # 1.3 MB

Row = dict[str, Any]


def load_script() -> Any:
    if str(FOLDER) not in sys.path:
        sys.path.insert(0, str(FOLDER))
    spec = importlib.util.spec_from_file_location("build_bearmarkets_rows", FOLDER / "_build-bearmarkets-rows.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


B = load_script()


def beside(function: Any, name: str) -> Any:
    """`name` in the module `function` was written in: the script itself, or the one the script takes it from."""
    return getattr(sys.modules[function.__module__], name)


def stopped(capsys: pytest.CaptureFixture[str], call: Callable[..., object], *args: object, printed: str = "") -> str:
    """The message `call` stops with: on stderr, after the build's own words, with exit code 1. `printed` is all it
    says on stdout before that."""
    capsys.readouterr()
    with pytest.raises(SystemExit) as stop:
        call(*args)
    said = capsys.readouterr()
    assert (stop.value.code, said.out) == (1, printed)
    assert said.err.startswith(FAIL) and said.err.endswith("\n")
    return said.err[len(FAIL):-1]


# ---------------------------------------------------------------- the shakes


def at_rest(corner: str, outside: float) -> tuple[float, float]:
    x, y = CORNERS[corner]
    return x + outside * (2 * x - 1), y + outside * (2 * y - 1)


def corner_xy(n: str, corner: str, i: int) -> tuple[float, float]:
    """Where a corner is on key i, in frame fractions: past the frame, and up to 0.5 % across and 0.6 % down
    off its rest (2x; twice that at 3x). The two shakes start at different points of their waves, so their worst keys
    differ."""
    x, y = at_rest(corner, OUTSIDE[n])
    size, start = {"2x": (1, 40), "3x": (2, 10)}[n]
    step = (i + start) * WAVE[corner]
    return round(x + size * (step % 101 - 50) / 10000, 6), round(y + size * (step % 61 - 30) / 5000, 6)


def shake_master(n: str) -> Row:
    """The keys measure_shake reads of a master in lib/shake/."""
    corners = {c: [list(corner_xy(n, c, i)) for i in range(KEYS)] for c in CORNERS}
    return {"keys": KEYS, "keyStep": 0.04, "durationSeconds": 59.96, "lensCurvature": float(LENS[n]), **corners}


def shake_export(n: str) -> Row:
    """A Corner Pin export: every key is [t, x, y], here with a seventh decimal the master drops."""
    corners = {name: [[i * 0.04, x + 3e-7, y - 3e-7] for i in range(KEYS) for x, y in [corner_xy(n, c, i)]]
               for c, name in EXPORT_NAME.items()}
    return {"preset": PRESET[n], "lens_curvature": LENS[n], "corner_data_md5": f"md5 · {n}", **corners}


def shake_row_2s(n: str) -> Row:
    """The 2 s library row a master extends: the first 53 keys, one of them 0.0001 off."""
    params: Row = {"mode": "corner"}
    for c in CORNERS:
        keys = [corner_xy(n, c, i) for i in range(53)]
        params[c] = [{"t": round(i * 0.04, 2), "x": x, "y": y} for i, (x, y) in enumerate(keys)]
    params["ur"][20]["y"] = round(params["ur"][20]["y"] + 1e-4, 6)
    params["lensK"] = LENS[n]
    return {"id": f"motion-shake-optics-{n}", "category": "MOTION", "engine": "MotionShake", "params": params}


# ---------------------------------------------------------------- the pumpkin plate


def opaque_block(f: int) -> tuple[int, int]:
    """How many columns and rows, from the top left, are opaque on frame f. The block grows to frame 280, is a little
    smaller from there to the window's end, and fills the frame on 305, the one frame after the window."""
    if f == 305:
        return FRAME_W, FRAME_H
    return min(FRAME_W, 40 + 2 * f), (40 + 3 * f // 4 if f <= 280 else 232)


def alpha_frames(count: int = FRAMES, block: Callable[[int], tuple[int, int]] = opaque_block) -> Any:
    """The plate's alpha as ffmpeg hands it over. 243 is the least that counts as opaque (> 0.95 * 255), 242 the most
    that doesn't; one pixel each of 9 and 251 are the ends of the range."""
    frames = np.full((count, FRAME_H, FRAME_W), 242, dtype=np.uint8)
    for f in range(count):
        columns, rows = block(f)
        frames[f, :rows, :columns] = 243
    frames[0, 100, 300], frames[1, 0, 0] = 9, 251
    return frames


def covered_share(columns: int, rows: int) -> float:
    """The share of the picture a block covers once the plate is laid at 113 %, 15 px of 1080 lower (3.75 of 270)."""
    wide = sum((x + 0.5 - 240) / 1.13 + 240 < columns for x in range(FRAME_W))
    high = sum((y + 0.5 - 135 - 3.75) / 1.13 + 135 < rows for y in range(FRAME_H))
    return wide * high / (FRAME_W * FRAME_H)


def plate_stream(**changes: object) -> Row:
    """What ffprobe says of the plate's one stream."""
    return {"codec_type": "video", "codec_name": "vp9", "width": 1920, "height": 1080, "r_frame_rate": "30/1",
            "tags": {"alpha_mode": "1"}} | changes


@dataclass
class Outside:
    """The script's `run`: ffprobe says `streams`, ffmpeg hands over `alpha`, or writes the plate it was asked for."""
    streams: list[Row] = field(default_factory=lambda: [plate_stream()])
    alpha: bytes = b""
    commands: list[tuple[list[str], bool]] = field(default_factory=list[tuple[list[str], bool]])

    def __call__(self, cmd: list[str], binary: bool = False) -> str | bytes:
        self.commands.append((cmd, binary))
        if cmd[0] == "ffprobe":
            return json.dumps({"streams": self.streams, "format": {}})
        assert cmd[0] == "ffmpeg"
        if binary:
            return self.alpha
        Path(cmd[-1]).write_bytes(PLATE_BYTES)
        return ""


def no_process(*args: object, **kwargs: object) -> NoReturn:
    pytest.fail(f"a test started a real process: {args}")


# ---------------------------------------------------------------- the folder


def catalog_rows() -> list[Row]:
    """A small library.json: what the build reads, and rows it doesn't own around it."""
    return [
        {"id": "zoom-in-1", "category": "ZOOM", "engine": "Zoom", "params": {"amount": 0.00002}},
        shake_row_2s("2x"),
        shake_row_2s("3x"),
        {"id": "motion-shake-optics-6x", "category": "MOTION", "engine": "MotionShake", "params": {"lensK": 6}},
        {"id": "motion-last", "category": "MOTION", "engine": "Motion", "params": {}},
        {"id": "scary-6", "category": "SCARY", "engine": "StingerPlate", "durationSeconds": 1.24,
         "params": {"plate": "transitions/lib/scary/scary-6.mp4", "plateFps": 25, "cut": 0.4583, "blend": "screen",
                    "visible": [2, 24]},
         "sfx": "transitions/lib/sfx-scary-6.mp3"},
        {"id": "scary-7", "category": "SCARY", "engine": "StingerPlate", "params": {}},
        {"id": "light-1", "category": "LIGHT", "engine": "Light", "label": "Light · 1", "params": {}},
    ]


@dataclass
class World:
    """The made-up transitions folder, and the script pointed at it."""
    root: Path
    outside: Outside = field(default_factory=Outside)

    @classmethod
    def set_up(cls, monkeypatch: pytest.MonkeyPatch, root: Path) -> World:
        world = cls(root)
        for name, value in {"HERE": root, "LIB_JSON": world.library, "SHAKE_DIR": world.shake_dir,
                            "PUMPKIN": world.plate, "run": world.outside}.items():
            monkeypatch.setattr(B, name, value)
        monkeypatch.setattr(subprocess, "Popen", no_process)
        return world

    @property
    def library(self) -> Path:
        return self.root / "library.json"

    @property
    def shake_dir(self) -> Path:
        return self.root / "lib" / "shake"

    @property
    def plate(self) -> Path:
        return self.root / "lib" / "scary" / "scary-pumpkin-fire.webm"

    def master_path(self, n: str) -> Path:
        return self.shake_dir / f"motion-shake-optics-{n}-60s.json"

    def write_library(self, rows: list[Row], doc: str = "The catalog.") -> bytes:
        text = B.js_dump({"$doc": doc, "$schema_note": "made up", "transitions": rows})
        self.library.write_bytes(text.encode("utf-8"))
        return self.library.read_bytes()

    def library_rows(self) -> list[Row]:
        return json.loads(self.library.read_text(encoding="utf-8"))["transitions"]

    def write_master(self, n: str, master: Row) -> Path:
        self.shake_dir.mkdir(parents=True, exist_ok=True)
        self.master_path(n).write_text(json.dumps(master), encoding="utf-8")
        return self.master_path(n)

    def write_export(self, n: str, export: Row) -> Path:
        """Into a study folder beside the made-up library, which is what --ingest-shake is given."""
        folder = self.root / "study"
        folder.mkdir(exist_ok=True)
        path = folder / f"motion-shake-optics-{n}-60s-cornerpin.json"
        path.write_text(json.dumps(export), encoding="utf-8")
        return path

    def write_plate(self, alpha: bytes) -> None:
        self.plate.parent.mkdir(parents=True, exist_ok=True)
        self.plate.write_bytes(PLATE_BYTES)
        self.outside.alpha = alpha

    def ready_to_build(self) -> bytes:
        """Everything the default run reads: the catalog, both masters and the plate. The catalog's bytes."""
        for n in PRESET:
            self.write_master(n, shake_master(n))
        self.write_plate(alpha_frames().tobytes())
        return self.write_library(catalog_rows())


def run_main(monkeypatch: pytest.MonkeyPatch, *options: str) -> None:
    """The script's main() with a command line, in this process."""
    monkeypatch.setattr(sys, "argv", ["_build-bearmarkets-rows.py", *options])
    B.main()
