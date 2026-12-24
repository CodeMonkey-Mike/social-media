"""pause_samples.py: makes the made-up video, and stands in for everything outside, that the tests of the longform graph's
card_pauses and captions nodes work on.

A film here is a text file that starts with its length, so ffprobe reads a copy as long as what it was copied from. The bakers
leave a film and its sidecar as the real ones do, with each pause SNAP seconds before the planned second. The Remotion repo is a
folder beside the project: no test writes into the real one. Only tests import this module: no graph does.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

import captions_off
import common as C
import pytest
from blueprint_samples import LENGTH, put
from test_music_plan_node import Process

Sidecar = dict[str, Any]

NAME = "pause-video"
SPINE = "spine/ALL.d.desilenced.mp4"
CARDS_FILM, ALL_FILM = "spine/ALL.e.paused.mp4", "spine/ALL.f.paused.mp4"
BUILD_SPINE = "assets/spine.mp4"   # what the nodes after card_pauses read
SECONDS = 70.0
SNAP = 0.02
CLIP_SECONDS = 4.0

TRACK = C.REPO_ROOT / "video-creation" / "longform-edited"
BAKE_CARDS, BAKE_CLIPS = TRACK / "scripts" / "bake_card_pauses.py", TRACK / "scripts" / "bake_clip_insert.py"
LINT_SILENCE = TRACK / "skills" / "comp-build" / "lint-pause-silence.py"
CHECK_FPS = TRACK / "skills" / "comp-build" / "check_spine_fps.py"
CHECK_WORDS = TRACK / "scripts" / "check_card_words.py"
BUILD_CAPTIONS = TRACK / "scripts" / "build_project_captions.py"
GATES = ["lint-pause-silence.py", "check_spine_fps.py", f"length of {SPINE}", f"length of {CARDS_FILM}", "check_card_words.py"]
SAYS = {   # {a program: its exit code, what it prints}, when all goes well
    "bake_card_pauses.py": (0, "PAUSE-SNAP a card\nPROGRESS 100%\n"), "bake_clip_insert.py": (0, "INSERT-SNAP a clip\n"),
    "lint-pause-silence.py": (0, "PAUSE-SILENCE PASS\n"), "check_spine_fps.py": (0, "SPINE-FPS PASS\n"),
    "check_card_words.py": (0, "CARD-WORDS PASS\n"), "build_project_captions.py": (0, "CAPTIONS-BUILT groups=3 windows=2\n")}

# ── the video's documents ───────────────────────────────────────────────────────────────────────────────────────────
HEADERS = ('### CH1 - THE HOOK (0.00-20.00) · card OFF · Bed A\n'
           '### CH2 - THE DUMP (20.00-45.50) · card ON "WHY IT DUMPED" · Bed B\n'
           '### CH3 - THE END (45.50-70.00) · card ON "SO, WHAT NOW" · Bed C\n')
CARDS = "20.0:WHY IT DUMPED,45.5:SO, WHAT NOW"
EVENTS = ("# EDIT-PLAN\n\n0:12.5  [BRAAM] after the line · spine pause 1.25 s\n0:30.0  [SAY] the next line\n"
          "1:00.0  [SFX] a hit,\n        then [BRAAM] and spine pause 2 s at 59.75\n")
BEATS = "12.5@1.25:BRAAM-1,59.75@2.0:BRAAM-2"
CLIPS = [{"id": "CLIP-2", "splice_at": 50}, {"id": "CLIP-1", "splice_at": "33.5"}]
CLIP_FILES = ("assets/clip-inserts/CLIP-1-a-judge.mp4", "assets/clip-inserts/CLIP-2.mov")


def film(project: Path, name: str, seconds: float = SECONDS, note: str = "") -> None:
    put(project, name, f"{seconds:.6f} {note}")


def give_cards(project: Path, headers: str = HEADERS) -> None:
    put(project, "AS-RECORDED.md", f"# AS-RECORDED\n\n{headers}")


def give_beats(project: Path, events: str = EVENTS) -> None:
    put(project, "EDIT-PLAN.md", events)


def give_clips(project: Path, clips: object = CLIPS) -> None:
    put(project, "COVER-PLAN.json", json.dumps({"clip_inserts": clips}))
    for name in CLIP_FILES:
        film(project, name, CLIP_SECONDS)


GIVE: dict[str, Callable[[Path], None]] = {"cards": give_cards, "beats": give_beats, "clips": give_clips}


# ── the programs ────────────────────────────────────────────────────────────────────────────────────────────────────
def option(cmd: Sequence[str], name: str) -> str:
    return cmd[cmd.index(name) + 1]


def pause(at: float, seconds: float, **kind: str) -> Sidecar:
    """One row of a sidecar. `kind` is what the bakers call it: card=, beat=, or clip= with a label=."""
    return {"at": at, "planned": at, "dur": seconds, **kind}


def _snapped(t: str) -> float:
    """The second a pause gets: a waived one ("20.0!") exactly the planned one."""
    return float(t[:-1]) if t.endswith("!") else round(float(t) - SNAP, 3)


def _card_or_beat(entry: str, card_seconds: str) -> Sidecar:
    planned, _, label = entry.partition(":")
    t, _, own = planned.partition("@")
    return pause(_snapped(t), float(own), beat=label) if own else pause(_snapped(t), float(card_seconds), card=label)


def _clip(entry: str) -> Sidecar:
    planned, _, rest = entry.partition(":")
    path, _, label = rest.rpartition(":")
    return pause(_snapped(planned), CLIP_SECONDS, clip=path, label=label)


def _leave(cmd: Sequence[str], pauses: Sequence[Sidecar], note: str) -> None:
    """A baker's film, as long as its spine and every pause, and its sidecar."""
    source, out = Path(cmd[3]), Path(option(cmd, "--out"))
    seconds = float(source.read_text(encoding="utf-8").split()[0]) + sum(p["dur"] for p in pauses)
    film(out.parent, out.name, seconds, note)
    put(out.parent, Path(option(cmd, "--json")).name, json.dumps({"pauses": pauses, "pause_s": 1.5, "source": str(source)}))


def bake_cards(cmd: Sequence[str]) -> None:
    entries = re.split(r",\s*(?=\d+(?:\.\d+)?(?:!|@\d+(?:\.\d+)?)?:)", option(cmd, "--cards"))   # as the real one splits it
    _leave(cmd, [_card_or_beat(e, option(cmd, "--pause")) for e in entries], "with cards")


def bake_clips(cmd: Sequence[str]) -> None:
    before = json.loads(Path(option(cmd, "--cards-json")).read_text(encoding="utf-8"))["pauses"]
    clips = [_clip(entry) for entry, name in zip(cmd[1:], cmd) if name == "--insert"]
    _leave(cmd, sorted([*before, *clips], key=lambda p: p["at"]), "with cards and clips")


# ── the outside ─────────────────────────────────────────────────────────────────────────────────────────────────────
class Outside:
    """The programs and ffprobe: what each was asked, in order, and what it does. A program that fails leaves no file."""

    def __init__(self, folder: Path) -> None:
        self.project, self.remotion = folder / NAME, folder / "remotion"
        self.asked: list[str] = []
        self.commands: list[list[str]] = []
        self.says = dict(SAYS)
        self.does: dict[str, Callable[[Sequence[str]], None]] = {"bake_card_pauses.py": bake_cards, "bake_clip_insert.py": bake_clips}

    def run(self, cmd: list[str], **_options: object) -> subprocess.CompletedProcess[str]:
        """ffprobe."""
        assert cmd[:-1] == LENGTH
        path = Path(cmd[-1])
        self.asked.append(f"length of {path.relative_to(self.project).as_posix()}")
        said = path.read_text(encoding="utf-8").split()[:1] if path.is_file() else []
        return subprocess.CompletedProcess(cmd, 0, "".join(f"{s}\n" for s in said), "")

    def popen(self, cmd: list[str], **_options: object) -> Process:
        name = Path(cmd[2]).name
        self.asked.append(name)
        self.commands.append(cmd)
        rc, said = self.says[name]
        if rc == 0 and name in self.does:
            self.does[name](cmd)
        return Process(rc, said)


def _write_only_in(monkeypatch: pytest.MonkeyPatch, folder: Path) -> None:
    """A text written anywhere else fails the test before it is on the disk."""
    really_write = Path.write_text

    def write_text(path: Path, *args: Any, **options: Any) -> int:
        assert path.is_relative_to(folder), f"a test wrote {path}"
        return really_write(path, *args, **options)

    monkeypatch.setattr(Path, "write_text", write_text)


def stand_in(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Outside:
    """Makes the video, puts every stand-in in its place, and stops the dashboard heartbeat: C.write_progress gives up when it
    can't make the C.DATA folder, and nobody can make a folder inside a file (as in test_longform_stub_run.py)."""
    fake = Outside(tmp_path)
    film(fake.project, SPINE)
    put(fake.remotion, "src/Root.tsx")
    put(tmp_path, "a-file")
    monkeypatch.setattr(C, "DATA", tmp_path / "a-file" / "data")
    monkeypatch.setattr(captions_off, "REMOTION", fake.remotion)
    monkeypatch.setattr(subprocess, "run", fake.run)
    monkeypatch.setattr(subprocess, "Popen", fake.popen)
    _write_only_in(monkeypatch, tmp_path)
    return fake


def no_heartbeat() -> bool:
    """Whether the node left the real dashboard alone."""
    return not (C.LANE_PROGRESS_DIR / f"{NAME}.json").exists()


# ── what the nodes ask ──────────────────────────────────────────────────────────────────────────────────────────────
def command(script: Path, *args: object) -> list[str]:
    return [sys.executable, "-u", str(script), *map(str, args)]


def gate_commands(project: Path, points: str, paused: str = CARDS_FILM, spine: str = SPINE) -> list[list[str]]:
    """The three programs that judge the paused spine. `points` is what the silence lint is asked about."""
    sidecar = (project / paused).with_suffix(".json")
    return [command(LINT_SILENCE, "--inserts", points, project / spine), command(CHECK_FPS, project / paused, "30"),
            command(CHECK_WORDS, project, "--paused", project / paused, "--sidecar", sidecar)]


def settle(project: Path, settings: Mapping[str, object]) -> None:
    put(project, "GRAPH-PROGRESS.json", json.dumps({"settings": settings}))


# ── the captions ────────────────────────────────────────────────────────────────────────────────────────────────────
CAPTIONS_SIDE = "assets/captions.json"
WINDOWS = [[0.0, 4.0], [20.0, 26.0]]
GROUPS = "export const ZCAPTIONS = [\n  { t:    0.00, h: 'in the' },\n  { t:    3.50, h: 'first week' },\n  { t:   20.25, h: 'you\\'ll' },\n];\n"


def caption_files(outside: Outside) -> tuple[Path, Path]:
    """The module for the composition, and the sidecar."""
    return outside.remotion / "src" / "PauseVideoCaptions.ts", outside.project / CAPTIONS_SIDE


def give_captions(outside: Outside, text: str = GROUPS, **changes: object) -> None:
    """Both, as the builder leaves them. `changes` go into the sidecar."""
    ts = caption_files(outside)[0]
    put(outside.remotion, "src/PauseVideoCaptions.ts", text)
    put(outside.project, CAPTIONS_SIDE, json.dumps({"file": str(ts), "windows": WINDOWS, "groups": 3, "all_faces": False, **changes}))
