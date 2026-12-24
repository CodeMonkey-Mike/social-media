"""`discussion.py tabs <session> [--open]` pinned: what each kind of tab opens, and the commands that open them for Mike,
letter for letter and in order (order D3-1, ticket T25, 2026-12-24). `--check` has a file of its own beside this one, and
test_discussion_tabs.py proves that each tab's target is worked out once.

Every case runs the command line (main) on a made-up session in a temp folder. No Chrome and no VS Code starts:
subprocess.Popen records the command, subprocess.run fails the test, and where Chrome is installed (Path.is_file) and what
is on the PATH (shutil.which) come from the case.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-discussion/scripts/test_discussion_tab_open.py
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import discussion
from discussion_types import Json

REPO = Path(__file__).resolve().parents[3]
CHROMES = [Path("C:/Program Files/Google/Chrome/Application/chrome.exe"), Path("C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"),
           Path.home() / "AppData/Local/Google/Chrome/Application/chrome.exe"]
CHROME, CODE = str(CHROMES[0]), "C:/made-up/code.cmd"
NOT_READY = "(not ready: no local file yet)"
KAS, DECK = "https://example.com/kas", "file:///C:/made-up/slides/one.html"
CHART: Json = {"kind": "chart", "label": "KAS weekly", "url": KAS}
CODE_TAB: Json = {"kind": "code", "label": "The graph", "path": "video-creation/made-up/graph.py", "line": 12, "url": "vscode://file/C:/made-up/graph.py:12"}


def topic(tid: int, *tabs: Json, status: str = "APPROVED", title: str = "Full blocks") -> Json:
    return {"id": tid, "title": title, "status": status, "tabs": list(tabs)}


class Desk:
    """One session's folder, the command line run on it, and the programs this made-up machine has."""
    def __init__(self, patch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], folder: Path) -> None:
        self.patch, self.capsys, self.folder = patch, capsys, folder
        self.installed = {CHROME}                       # Chrome's own places that have it
        self.on_path: dict[str, str] = {"code": CODE}
        self.started: list[list[str]] = []

    def which(self, name: str) -> str | None:
        return self.on_path.get(name)

    def start(self, cmd: list[str]) -> None:
        self.started.append(cmd)

    def clip(self, cid: str, *, captured: bool = True) -> Json:
        """A clip tab whose file is there, or was there once."""
        mp4 = self.folder / f"{cid}.mp4"
        if captured:
            mp4.write_bytes(b"")
        return {"kind": "clip", "label": f"The founder, {cid}", "id": cid, "url": "https://example.com/v", "file": str(mp4)}

    def tabs(self, topics: list[Json], *argv: str) -> tuple[int, list[str]]:
        """`discussion.py tabs demo <argv>` on these topics, in this order -> (its exit code, the lines it printed)."""
        s = {"session": "demo", "order": [t["id"] for t in topics], "topics": topics}
        (self.folder / "TOPICS.json").write_text(json.dumps(s), encoding="utf-8")
        self.patch.setattr(sys, "argv", ["discussion.py", "tabs", "demo", *argv])
        rc = discussion.main()
        assert json.loads((self.folder / "TOPICS.json").read_text(encoding="utf-8")) == s
        return rc, self.capsys.readouterr().out.splitlines()

    def targets(self, *tabs: Json) -> list[str]:
        """What the listing says each tab opens."""
        rc, lines = self.tabs([topic(1, *tabs)])
        assert rc == 0 and len(lines) == len(tabs)
        return [line.split(" :: ", 2)[2] for line in lines]


@pytest.fixture
def desk(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> Desk:
    def refuse(*cmd: object, **_: object) -> None:
        raise AssertionError(f"a real process was about to start: {cmd}")
    folder = tmp_path / "media" / "demo"
    folder.mkdir(parents=True)
    made, on_disk = Desk(monkeypatch, capsys, folder), Path.is_file

    def is_file(path: Path) -> bool:
        return str(path) in made.installed if path.name == "chrome.exe" else on_disk(path)
    monkeypatch.setattr(discussion, "MEDIA", tmp_path / "media")
    monkeypatch.setattr(Path, "is_file", is_file)
    monkeypatch.setattr(shutil, "which", made.which)
    monkeypatch.setattr(subprocess, "Popen", made.start)
    monkeypatch.setattr(subprocess, "run", refuse)
    return made


# ── the listing ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_listing(desk: Desk) -> None:
    """Every tab of every approved topic in his order, numbered through. The topic's title is cut at 38 characters."""
    long = "Full blocks on a chain that was said to have none"
    first = topic(3, CHART, {**CHART, "label": "Gone", "dropped": True}, *({**CHART, "label": f"Chart {n}"} for n in range(2, 10)), title=long)
    assert desk.tabs([first, topic(2, CHART, status="PROPOSED"), topic(1, {**CHART, "kind": "x-post"}, title="Short")]) == (0, [
        f" 1. [chart] Full blocks on a chain that was said t :: KAS weekly :: {KAS}",
        *(f" {n}. [chart] Full blocks on a chain that was said t :: Chart {n} :: {KAS}" for n in range(2, 10)),
        f"10. [x-post] Short :: KAS weekly :: {KAS}"])
    assert desk.started == []


def test_what_each_kind_of_tab_opens(desk: Desk) -> None:
    """Its URL. A chart of our own that isn't built yet opens nothing, whatever its kind is called."""
    kinds = [{"kind": kind, "label": kind, "url": f"https://example.com/{kind}"} for kind in ("article", "chart", "x-post", "odds")]
    assert desk.targets(*kinds, CODE_TAB) == [k["url"] for k in kinds] + [CODE_TAB["url"]]
    local = {"kind": "local", "label": "Our own chart"}
    assert desk.targets({**local, "url": DECK}, {**local, "url": "pending: after approval"}, {**CHART, "url": "pending"}) == [
        DECK, NOT_READY, NOT_READY]


def test_a_clip_opens_its_player_page(desk: Desk) -> None:
    """Written again each time it is listed. A clip whose file was never captured, or is gone, opens nothing."""
    clip = desk.clip("CLIP-1")
    page = desk.folder / "CLIP-1.html"
    page.write_text("an old page", encoding="utf-8")
    never = {k: v for k, v in clip.items() if k != "file"}
    assert desk.targets(clip, never, {**clip, "file": ""}, desk.clip("CLIP-2", captured=False)) == [
        page.resolve().as_uri(), NOT_READY, NOT_READY, NOT_READY]
    text = page.read_text(encoding="utf-8")
    assert "<title>The founder, CLIP-1</title>" in text and '<video src="CLIP-1.mp4" controls preload="auto">' in text
    assert not (desk.folder / "CLIP-2.html").exists()


# ── opening them ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_open_makes_one_chrome_window_then_the_files_in_vs_code(desk: Desk) -> None:
    clip, other = desk.clip("CLIP-1"), {**CODE_TAB, "label": "Another repo", "path": (desk.folder / "x.py").as_posix(), "line": 3}
    rc, lines = desk.tabs([topic(1, CODE_TAB, CHART, clip), topic(2, other, {**CHART, "url": DECK})], "--open")
    assert desk.started == [[CHROME, "--new-window", KAS, (desk.folder / "CLIP-1.html").resolve().as_uri(), DECK],
                            [CODE, "--goto", f"{REPO / 'video-creation/made-up/graph.py'}:12"],
                            [CODE, "--goto", f"{desk.folder / 'x.py'}:3"]]
    assert rc == 0 and len(lines) == 6 and lines[5] == "OPENED 3 tabs in a new Chrome window and 2 files in VS Code"


def test_open_without_code_tabs_needs_no_vs_code(desk: Desk) -> None:
    desk.on_path = {}
    rc, lines = desk.tabs([topic(1, CHART)], "--open")
    assert (rc, lines[1:]) == (0, ["OPENED 1 tabs in a new Chrome window"])
    assert desk.started == [[CHROME, "--new-window", KAS]]


def test_open_with_code_tabs_alone(desk: Desk) -> None:
    """As it is: the Chrome window opens all the same, with no tab in it."""
    rc, lines = desk.tabs([topic(1, CODE_TAB)], "--open")
    assert (rc, lines[1:]) == (0, ["OPENED 0 tabs in a new Chrome window and 1 files in VS Code"])
    assert desk.started == [[CHROME, "--new-window"], [CODE, "--goto", f"{REPO / 'video-creation/made-up/graph.py'}:12"]]


def test_open_starts_nothing_when_anything_is_missing(desk: Desk) -> None:
    """A tab that isn't ready is said first, then Chrome, then VS Code."""
    pending = {**CHART, "label": "Our own chart", "url": "pending"}
    ready, not_ready = [topic(1, CODE_TAB, CHART)], [topic(1, CODE_TAB, CHART, pending, desk.clip("CLIP-1", captured=False))]
    no_code = "FAIL not opening: VS Code's `code` command is not on PATH, and this session has code tabs"
    labels = "FAIL not opening, not ready: ['Our own chart', 'The founder, CLIP-1']"

    def said(topics: list[Json]) -> tuple[int, str]:
        rc, lines = desk.tabs(topics, "--open")
        assert len(lines) == len(topics[0]["tabs"]) + 1 and desk.started == []
        return rc, lines[-1]
    assert said(not_ready) == (1, labels)
    desk.on_path = {}
    assert said(ready) == (1, no_code)
    assert said(not_ready) == (1, labels)
    desk.installed = set()
    assert said(ready) == (1, "FAIL Chrome not found")
    assert said(not_ready) == (1, labels)


def test_where_chrome_is_looked_for(desk: Desk) -> None:
    """Its three own places first, in this order, then the PATH."""
    def opened_with() -> str:
        desk.started.clear()
        assert desk.tabs([topic(1, CHART)], "--open")[0] == 0
        return desk.started[0][0]
    desk.on_path = {"chrome": "C:/on/the/path/chrome.exe"}
    places = [str(p) for p in CHROMES]
    for n, place in enumerate(places):
        desk.installed = set(places[n:])
        assert opened_with() == place
    desk.installed = set()
    assert opened_with() == "C:/on/the/path/chrome.exe"
