"""transition_samples.py: makes the made-up transition plans, and the made-up video they are for, that the tests of the longform
graph's transitions node work on.

A video of 70 seconds in which Mike is visible four times, a clean plan for each face style and face mode, and a library of a
few ids: the real one has hundreds and grows. `cover_plan_samples.changed()` breaks a plan in named places. The strategist, the
programs and ffprobe are blueprint_samples.py's stand-ins; `stand_in` adds what this node needs. Only tests import this module:
no graph does.
"""
from __future__ import annotations

import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import blueprint_samples
import common as C
import longform_graph as G
import pytest
from blueprint_samples import LINT_TRANSITIONS, SPINE, Outside, put
from test_music_plan_node import run_state

Plan = dict[str, Any]

PLAN = "TRANSITION-PLAN.json"
MEASURED = f"length of {SPINE}"
STRATEGIST = "transition-strategist"
LIBRARY_READ = "library.json"   # in Outside.asked: the node read the library
PROGRAMS = ["usage_ledger.py", "render_transitions.py", "lint_transitions.py"]
SCRIPTS = [C.REPO_ROOT / "video-creation" / "skills" / "usage-ledger" / "usage_ledger.py",
           LINT_TRANSITIONS.with_name("render_transitions.py"), LINT_TRANSITIONS]
SAYS = {   # {a program: its exit code, what it prints}, when all goes well
    "usage_ledger.py": (0, "WARN  two melts\nUSAGE-LINT PASS what=transitions fails=0 warns=1 previous=none project=x\n"),
    "render_transitions.py": (0, "TRANSITION-PLAN rows=11 melt=1 spin=1\nPROGRESS 100%\n"),
    "lint_transitions.py": (0, "TRANSITIONS-LINT PASS rows=11 fails=0 warns=0\n")}
WRITTEN = ("ran", "TRANSITION-PLAN.json ok (11 scene changes), variety PASS (0 fails, 1 warns), TRANSITIONS.md rendered, lint PASS")

# ── the library ─────────────────────────────────────────────────────────────────────────────────────────────────────
LIBRARY = C.REPO_ROOT / "video-creation" / "assets" / "transitions" / "library.json"   # the real one, that no test reads
IDS = ("melt-rgb-1", "spin-3d-side-ease", "blocks-max-1", "blocks-max-2", "lightleaks-1", "lightleaks-2", "glitchoffset-1",
       "split-swinging-offset-1", "zoom-optics-in", "zoom-optics-out")


def library_of(outside: Outside) -> Path:
    """The made-up library's file, that a test may change or delete."""
    return outside.project.parent / "made-up-library.json"


def _put_library(monkeypatch: pytest.MonkeyPatch, outside: Outside) -> None:
    """Whoever reads the real library's file reads the made-up one."""
    rows: list[object] = [*({"id": i, "durationSeconds": 0.5} for i in IDS), {"name": "a row without an id"}, "a note"]
    library_of(outside).write_text(json.dumps({"$doc": "the library", "transitions": rows}), encoding="utf-8")
    really_read = Path.read_text

    def read_text(path: Path, *args: Any, **options: Any) -> str:
        if path == LIBRARY:
            outside.asked.append(LIBRARY_READ)
            path = library_of(outside)
        return really_read(path, *args, **options)

    monkeypatch.setattr(Path, "read_text", read_text)


# ── the windows ─────────────────────────────────────────────────────────────────────────────────────────────────────
WINDOWS = ((0.0, 4.0), (20.0, 26.0), (44.0, 48.5), (55.25, 58.0))
SCREEN_SHARES = WINDOWS[2:]   # in a mixed video
JUMPCUTS = "spine/jumpcuts-final.json"


def as_recorded(kinds: Sequence[str]) -> str:
    """AS-RECORDED.md with the kind of each window, as a mixed video has it."""
    rows = "".join(f"| {n} | {a:.2f}-{z:.2f} | `[{kind}]` a beat |\n" for n, ((a, z), kind) in enumerate(zip(WINDOWS, kinds), 1))
    return f"# AS-RECORDED\n\n## FACE windows\n| # | window | beat |\n| --- | --- | --- |\n{rows}\n## Flags\n"


def _kinds(mode: str) -> list[str]:
    return ["FACE" if mode == "gated" or (mode == "mixed" and w not in SCREEN_SHARES) else "SCREENSHARE" for w in WINDOWS]


def put_windows(project: Path, mode: str) -> None:
    """The windows of a video of this face mode, in both documents that list them."""
    kinds = _kinds(mode)
    put(project, "AS-RECORDED.md", as_recorded(kinds))
    rows = [{"n": n, "window_s": [*w], "kind": kind.lower()} for n, (w, kind) in enumerate(zip(WINDOWS, kinds), 1)]
    put(project, JUMPCUTS, json.dumps({"fps": 30, "face_windows": rows}))


def settle(project: Path, **settings: str | None) -> None:
    """The settings `run.py --face-style / --face-mode` leaves; None for one that was never given."""
    for key, value in settings.items():
        if value is not None:
            C.set_setting(project, key, value)


# ── a clean plan ────────────────────────────────────────────────────────────────────────────────────────────────────
CUT_INS = {   # {a face style: the ids of its cut-ins, in turn}
    "leak": ("lib:blocks-max-1",), "glitch": ("lib:split-swinging-offset-1",),
    "optics": ("lib:zoom-optics-in", "lib:zoom-optics-out")}
PUNCHES = {"leak": ("punch-leak", "lib:lightleaks-1"), "glitch": ("punch-glitch", "lib:glitchoffset-1"),
           "optics": ("punch-leak", "lib:lightleaks-2")}
FACE_CUT, PUNCH, MELT, SPIN = 1, 3, 7, 8   # the places of some of its rows


def _cut_in(style: str, mode: str, n: int) -> str:
    """The id of the n-th cut-in. A screen share's is the plain face pick."""
    if _kinds(mode)[n] == "SCREENSHARE":
        return "lib:blocks-max-2"
    return CUT_INS[style][n % len(CUT_INS[style])]


def clean(style: str = "leak", mode: str = "gated") -> Plan:
    """A plan without a fault. The one of a video that is all screen share has no punch row."""
    role, punch = PUNCHES[style]
    rows: list[Plan] = [
        {"tc": 10.0, "role": "card", "id": "rmn:cube"}, {"tc": 20.0, "role": "face-cut", "id": _cut_in(style, mode, 1)},
        {"tc": 26.0, "role": "face-cut", "id": "lib:blocks-max-2"}, {"tc": 23.5, "role": role, "id": punch},
        {"tc": 44.0, "role": "face-cut", "id": _cut_in(style, mode, 2)}, {"tc": 48.5, "role": "face-cut", "id": "hand:film-burn"},
        {"tc": 55.25, "role": "face-cut", "id": _cut_in(style, mode, 3)},
        {"tc": 62.0, "role": "MELT-transform", "id": "lib:melt-rgb-1", "sfx_duck": True, "why": "TRANSFORM: the same chart"},
        {"tc": 66.0, "role": "SPIN-newfacet", "id": "lib:spin-3d-side-ease", "sfx_duck": True, "why": "a NEW FACET"},
        {"tc": "68.5", "role": "broll", "id": "hand:fade"}, {"tc": 70, "role": "broll", "id": "hand:fade"}]
    if mode == "screenshare":
        del rows[PUNCH]
    return {"card_pick": {"id": "rmn:cube", "why": "the board turns"}, "face_glitch_pick": {"id": "lib:blocks-max"},
            "transitions": rows, "melt_spin_budget": {"melt_used": 1, "spin_used": 1}, "consistency_check": "one look each"}


# ── the outside, and a run ──────────────────────────────────────────────────────────────────────────────────────────
def stand_in(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Outside:
    """The strategist writes nothing until a test tells it to."""
    outside = blueprint_samples.stand_in(monkeypatch, tmp_path)
    outside.agent_writes = {}
    outside.says = dict(SAYS)
    _put_library(monkeypatch, outside)
    return outside


def put_transitions(project: Path, plan: object) -> None:
    """The strategist's plan on the disk, laid out as C.write_json_atomic does it."""
    put(project, PLAN, json.dumps(plan, indent=2, ensure_ascii=False))


def commands(project: Path, render: Sequence[str] = ()) -> list[list[str]]:
    """The node's three, in order. `render` is what render_transitions.py is told besides the project."""
    told: Mapping[str, Sequence[str]] = {
        "usage_ledger.py": ("check", "--project", str(project), "--what", "transitions"),
        "render_transitions.py": (str(project), *render), "lint_transitions.py": (str(project),)}
    return [[sys.executable, "-u", str(script), *told[script.name]] for script in SCRIPTS]


def run(outside: Outside, plan: object) -> C.NodeUpdate:
    """The node on a video with this plan on the disk."""
    put_transitions(outside.project, plan)
    return G.transitions(run_state(outside.project))
