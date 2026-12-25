"""fake_evals.py: a made-up evals folder with a clock of its own, and a watch over every file that is written. For the
tests of clip_evals.py and of the modules cut from it only (order D3-1): nothing else imports it.

fake_evals(monkeypatch, folder) sets clip_evals.EVALS and clip_evals.SHORTS to folders in pytest's temp folder and the
clock to one that ticks a second each time it is read, for the length of a `with`, with the watch on. command(...) runs
one of clip_evals.py's commands in it, through main(), in this process.

THE WATCH. evals/clip-verdicts.jsonl is Mike's record of the clips he kept and killed, and there is no second copy of
its newest lines. only_written_in(folder) switches on an audit hook, which Python calls before it opens, moves or
removes a file: a change outside the folder, and any look into the real evals folder, is refused before it happens,
and fails the test even when the code under test swallows the refusal. So is the start of a process: `replay` starts a
real Claude agent, and every test of it puts a stand-in in its place (fake_strategist.py).
"""
from __future__ import annotations

import os
import sys
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass, field
from itertools import count
from pathlib import Path
from typing import Any

import pytest

import clip_evals as ce
import strategist_version

Row = dict[str, Any]
REAL_EVALS = Path(__file__).resolve().parents[2] / "evals"
WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_TRUNC
# The audit events that change a file or a folder without opening it, and how many of their arguments are paths.
PATHS_CHANGED = {"os.rename": 2, "os.link": 2, "os.symlink": 2, "os.mkdir": 1, "os.rmdir": 1, "os.remove": 1,
                 "os.truncate": 1, "os.chmod": 1, "os.utime": 1}
# The audit events of a process that is about to start.
STARTS = frozenset({"subprocess.Popen", "_winapi.CreateProcess", "os.system", "os.startfile", "os.startfile/2", "os.exec",
                    "os.spawn", "os.posix_spawn"})


@dataclass
class Watch:
    """What was written while the watch ran, and what it refused."""
    folder: Path
    _files: set[str] = field(default_factory=set[str])
    refused: list[str] = field(default_factory=list[str])

    def files(self) -> set[str]:
        """The files written since this was last asked, from the watched folder on."""
        files, self._files = self._files, set()
        return files

    def see(self, event: str, args: tuple[Any, ...]) -> None:
        if event in STARTS:
            self._refuse(f"starts a process: {event} {args}")
        if event == "open":
            self._opened(args[0], bool((args[2] or 0) & WRITE_FLAGS))
        for path in args[:PATHS_CHANGED.get(event, 0)]:
            self._changed(path, a_file=event == "os.rename")

    def _opened(self, name: Any, to_write: bool) -> None:
        if isinstance(name, int):          # a file that is open already
            return
        if to_write:
            self._changed(name, a_file=True)
        elif Path(os.path.abspath(os.fsdecode(name))).is_relative_to(REAL_EVALS):
            self._refuse(f"reads {name}")

    def _changed(self, name: Any, a_file: bool) -> None:
        path = Path(os.path.abspath(os.fsdecode(name)))
        if "__pycache__" in path.parts:    # Python keeping a compiled module
            return
        if not path.is_relative_to(self.folder) or path.is_relative_to(REAL_EVALS):
            self._refuse(f"writes {path}")
        if a_file:
            self._files.add(path.relative_to(self.folder).as_posix())

    def _refuse(self, what: str) -> None:
        self.refused.append(what)
        raise PermissionError(f"refused by the watch of fake_evals.py: {what}")


_running: list[Watch] = []


def _hook(event: str, args: tuple[Any, ...]) -> None:
    for watch in _running:
        watch.see(event, args)


sys.addaudithook(_hook)     # it can't be taken off again: with no watch running it does nothing


@contextmanager
def only_written_in(folder: Path) -> Generator[Watch]:
    """Every write goes to `folder`, for the length of a `with`."""
    watch = Watch(folder)
    _running.append(watch)
    try:
        yield watch
    finally:
        _running.remove(watch)
    assert watch.refused == []


# ── the made-up evals ───────────────────────────────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class FakeEvals:
    """The folders of a test, and what it wrote in them."""
    root: Path
    watch: Watch

    @property
    def record(self) -> Path:
        return self.root / "evals" / "clip-verdicts.jsonl"

    def put(self, name: str, text: str) -> Path:
        """A file that is there before the code under test runs, byte for byte as given."""
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
        self.watch.files()
        return path

    def text(self, name: str) -> str:
        """A file whole, with its line endings as they are."""
        return (self.root / name).read_bytes().decode("utf-8")


@contextmanager
def fake_evals(monkeypatch: pytest.MonkeyPatch, root: Path) -> Generator[FakeEvals]:
    ticks = count(1)
    monkeypatch.setattr(ce, "EVALS", root / "evals")
    monkeypatch.setattr(ce, "SHORTS", root / "shorts")
    monkeypatch.setattr(ce, "now_iso", lambda: f"tick {next(ticks)}")
    with only_written_in(root) as watch:
        yield FakeEvals(root, watch)


def command(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], *args: str) -> tuple[int, str, str]:
    """`python clip_evals.py <args>`: its exit code, what it printed, and what it said on the error stream."""
    monkeypatch.setattr(sys, "argv", ["clip_evals.py", *args])
    code = ce.main()
    out = capsys.readouterr()
    return code, out.out, out.err


def clip(cid: int, slug: str, *segments: tuple[float, float]) -> Row:
    """One clip as the strategist proposes it."""
    return {"clip_id": cid, "slug": slug, "title": f"{slug} title", "variant": "full",
            "segments": [{"start": a, "end": b, "why": "x"} for a, b in segments]}


def set_prompt_files(monkeypatch: pytest.MonkeyPatch, agent: Path, files: dict[str, Path]) -> None:
    """The agent file whose frontmatter names the model, and the files the prompt version is made of."""
    monkeypatch.setattr(strategist_version, "AGENT", agent)
    monkeypatch.setattr(strategist_version, "PROMPT_FILES", files)
