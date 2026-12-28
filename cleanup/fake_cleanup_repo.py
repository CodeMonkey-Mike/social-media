"""fake_cleanup_repo.py: a made-up repo in a temp folder, with a made-up Remotion repo beside it and a clock that stands
still, for the tests of what a cleanup target plans (order D3-2, ticket T24). Nothing here is Mike's: no real folder is
listed, no real queue is read, and a plan moves nothing.

Paths are written from the made-up repo's root with forward slashes ("video-creation/shorts/kaspa"). The Remotion repo is
"../remotion", which is how cleanup.py shows it.
"""
import json
import os
import time
from pathlib import Path

import pytest

from targets import video_creation        # first: it puts scripts/ on the path, for sibling_repos
from targets.cleanup_types import Entry
import sibling_repos

DAY = 86400
SECOND = 1 / DAY       # one second, in days
# When every test runs. It is long past on purpose: a folder a test gave no age was written after it, so it is never old.
NOW = 1_700_000_000


def stop_the_clock(patch: pytest.MonkeyPatch) -> None:
    patch.setattr(time, "time", lambda: float(NOW))


def hide_the_real_remotion(patch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Until a FakeRepo names its own, asking where the Remotion repo is fails the test. Code that got the look-up some
    other way finds a folder that isn't there."""
    def not_named() -> Path:
        raise AssertionError("this test names no Remotion folder, and the real one is never listed")
    for module in (sibling_repos, video_creation):
        patch.setattr(module, "remotion_dir", not_named)
    patch.setenv("REMOTION_DIR", str(tmp_path / "no-remotion-here"))


class FakeRepo:
    def __init__(self, tmp_path: Path, patch: pytest.MonkeyPatch) -> None:
        self.root = str(tmp_path / "repo")
        os.mkdir(self.root)
        stop_the_clock(patch)
        hide_the_real_remotion(patch, tmp_path)
        # Not in its shortest form, on purpose: a plan that compares it with a batch's folders has to shorten it first.
        remotion = tmp_path / "repo" / ".." / "remotion"
        for module in (sibling_repos, video_creation):
            patch.setattr(module, "remotion_dir", lambda: remotion)

    def path(self, rel: str) -> str:
        return os.path.normpath(os.path.join(self.root, rel))

    def write(self, rel: str, days: float = 0, text: str = "x") -> None:
        """A file last written `days` days ago."""
        os.makedirs(os.path.dirname(self.path(rel)), exist_ok=True)
        with open(self.path(rel), "w", encoding="utf-8") as f:
            f.write(text)
        self.age(rel, days)

    def write_all(self, *rels: str, days: float = 0) -> None:
        for rel in rels:
            self.write(rel, days)

    def folder(self, rel: str) -> None:
        os.makedirs(self.path(rel), exist_ok=True)

    def age(self, rel: str, days: float) -> None:
        when = (NOW - round(days * DAY)) * 10**9
        os.utime(self.path(rel), ns=(when, when))

    def age_all(self, *rels: str, days: float) -> None:
        """Each of these with everything in it, last written `days` days ago. A folder a rule keeps gets this after its
        last file is written: only an old one shows that it is the rule that keeps it, and not its age."""
        for rel in rels:
            self.age(rel, days)
            for folder, folders, files in os.walk(self.path(rel)):
                for name in folders + files:
                    self.age(os.path.join(folder, name), days)

    def link(self, rel: str, to: str) -> None:
        """A junction (a folder link Windows makes without asking for rights) at `rel`."""
        import _winapi
        os.makedirs(os.path.dirname(self.path(rel)), exist_ok=True)
        _winapi.CreateJunction(self.path(to), self.path(rel))

    def json(self, rel: str, data: object) -> None:
        self.write(rel, text=json.dumps(data))

    def batches(self, *rows: object) -> None:
        self.json("batches.json", {"batches": list(rows)})

    def shown(self, entries: list[Entry]) -> list[tuple[str, str]]:
        """A plan's entries as (path from the repo's root, reason), in the plan's order. Each path is written in full in
        the plan, in Windows' own form."""
        out: list[tuple[str, str]] = []
        for e in entries:
            assert set(e) == {"path", "reason"} and e["path"] == self.path(e["path"]), e
            out.append((self.shown_path(e["path"]), e["reason"]))
        return out

    def shown_path(self, path: str) -> str:
        return os.path.relpath(path, self.root).replace("\\", "/")
