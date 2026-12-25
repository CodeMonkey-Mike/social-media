"""`discussion.py tabs <session> --check` pinned: every line it can say about a tab, the problems it counts, and what it
asks of the throwaway browser (order D3-1, ticket T25, 2026-12-24).

Every case runs the command line (main) on a made-up session in a temp folder. No browser starts: Playwright is a made-up
module put into sys.modules, whose pages answer from the case's table (the checks' environment has no Playwright). A
process that would start fails the test.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-discussion/scripts/test_discussion_tab_check.py
"""
import json
import shutil
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType
from typing import Self

import pytest

import discussion
from discussion_types import Json

URL = "https://example.com/"
READ_VIDEO = ("() => { const v = document.querySelector('video'); return v ? {w: v.videoWidth, err: v.error && v.error.code, "
              "dur: v.duration, paused: v.paused} : null; }")
GOOD: Json = {"w": 1920, "err": None, "dur": 15.5, "paused": True}


@dataclass
class Page:
    """What one address answers. status None: goto gives no response at all, as for a file."""
    status: int | None = 200
    body: str | None = "What the page says"
    title: str = "A page"
    video: Json | None = None
    broken: tuple[str, ...] = ()        # the steps that throw


@dataclass
class Browser:
    """Playwright's stand-in: the launcher, the context and its one page. An address the case didn't name answers 200."""
    pages: dict[str, Page] = field(default_factory=dict[str, Page])
    asked: list[object] = field(default_factory=list[object])       # every call after the launch, in order
    launched: dict[str, object] = field(default_factory=dict[str, object])
    profile: Path = Path("not launched")
    on_start: Callable[[], None] = lambda: None
    here: Page = field(default_factory=Page)

    @property
    def chromium(self) -> Self:
        return self

    def __enter__(self) -> Self:
        self.on_start()
        return self

    def __exit__(self, *_: object) -> None:
        self.asked.append("stopped")

    def launch_persistent_context(self, profile: str, **options: object) -> Self:
        self.profile, self.launched = Path(profile), options
        assert self.profile.is_dir() and list(self.profile.iterdir()) == []
        return self

    def new_page(self) -> Self:
        self.asked.append("new page")
        return self

    def step(self, name: str, *how: object) -> None:
        self.asked.append((name, *how))
        if name in self.here.broken:
            raise TimeoutError(f"{name} took too long")

    def goto(self, url: str, **options: object) -> Page | None:
        self.here = self.pages.get(url, Page())
        self.step("goto", url, options)
        return self.here if self.here.status is not None else None

    def wait_for_timeout(self, ms: int) -> None:
        self.step("wait", ms)

    def evaluate(self, js: str) -> Json | None:
        self.step("evaluate", js)
        return self.here.video

    def locator(self, selector: str) -> Self:
        self.step("locator", selector)
        return self

    def inner_text(self, **options: object) -> str | None:
        self.step("inner_text", options)
        return self.here.body

    def screenshot(self, **options: object) -> None:
        self.step("screenshot", options)

    def title(self) -> str:
        self.step("title")
        return self.here.title

    def close(self) -> None:
        self.asked.append("closed")


def chart(label: str = "KAS", url: str = URL + "kas") -> Json:
    return {"kind": "chart", "label": label, "url": url}


class Desk:
    """One session's folder, the command line run on it, and the made-up browser."""
    def __init__(self, patch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], folder: Path) -> None:
        self.patch, self.capsys, self.folder, self.shots = patch, capsys, folder, folder / "_tab-check"
        self.browser = Browser()
        self.started: list[list[str]] = []

    def start(self, cmd: list[str]) -> None:
        self.started.append(cmd)

    def clip(self, cid: str) -> tuple[Json, str]:
        """A captured clip's tab, and the address of the player page it opens."""
        mp4 = self.folder / f"{cid}.mp4"
        mp4.write_bytes(b"")
        return ({"kind": "clip", "label": f"The founder, {cid}", "id": cid, "url": URL, "file": str(mp4)},
                mp4.with_suffix(".html").resolve().as_uri())

    def code(self, line: int, *anchors: Json) -> Json:
        """A code tab on a two-line file: "def go" is on its line 2."""
        f = self.folder / "graph.py"
        f.write_text("import os\ndef go():\n", encoding="utf-8")
        return {"kind": "code", "label": "The graph", "path": f.as_posix(), "line": line, "anchor": "def go", "anchors": list(anchors),
                "url": f"vscode://file/{f.as_posix()}:{line}"}

    def check(self, *tabs: Json, also: tuple[str, ...] = ()) -> tuple[int, list[str], str]:
        """`discussion.py tabs demo --check` on these tabs -> (its exit code, the lines about each tab, its last line)."""
        s = {"session": "demo", "order": [1], "topics": [{"id": 1, "title": "Full blocks", "status": "APPROVED", "tabs": list(tabs)}]}
        (self.folder / "TOPICS.json").write_text(json.dumps(s), encoding="utf-8")
        self.patch.setattr(sys, "argv", ["discussion.py", "tabs", "demo", "--check", *also])
        rc = discussion.main()
        lines = self.capsys.readouterr().out.splitlines()
        assert [line[:4] for line in lines[:len(tabs)]] == [f"{n:>2}. " for n in range(1, len(tabs) + 1)]    # the listing is first
        return rc, lines[len(tabs):-1], lines[-1]

    def summary(self, problems: int) -> str:
        return f"TABS-CHECK {f'{problems} problem(s)' if problems else 'PASS'} screenshots={self.shots}"


@pytest.fixture
def desk(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> Desk:
    def refuse(*cmd: object, **_: object) -> None:
        raise AssertionError(f"a real process was about to start: {cmd}")
    folder = tmp_path / "media" / "demo"
    folder.mkdir(parents=True)
    made, playwright = Desk(monkeypatch, capsys, folder), ModuleType("playwright.sync_api")
    vars(playwright)["sync_playwright"] = lambda: made.browser
    monkeypatch.setitem(sys.modules, "playwright", ModuleType("playwright"))
    monkeypatch.setitem(sys.modules, "playwright.sync_api", playwright)
    monkeypatch.setattr(discussion, "MEDIA", tmp_path / "media")
    monkeypatch.setattr(subprocess, "Popen", refuse)
    monkeypatch.setattr(subprocess, "run", refuse)
    return made


# ── the browser ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_throwaway_browser(desk: Desk) -> None:
    """Chrome, headless, with an empty profile that is gone afterwards, and a normal User-Agent (CoinGlass refuses the
    headless one). One page visits the tabs in turn, and it is closed after the last."""
    clip, player = desk.clip("CLIP-1")
    desk.browser.pages[player] = Page(None, video=GOOD)
    assert desk.check(chart(), clip) == (0, ["TAB 1 OK 200 A page | https://example.com/kas", f"TAB 2 OK clip {GOOD}"], desk.summary(0))
    assert desk.browser.launched == {
        "channel": "chrome", "headless": True, "viewport": {"width": 1600, "height": 950},
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"}
    loading = {"wait_until": "domcontentloaded", "timeout": 45000}
    assert desk.browser.asked == [
        "new page", ("goto", URL + "kas", loading), ("wait", 5000), ("locator", "body"), ("inner_text", {"timeout": 5000}),
        ("screenshot", {"path": str(desk.shots / "tab-01.png")}), ("title",),
        ("goto", player, loading), ("wait", 5000), ("evaluate", READ_VIDEO), "closed", "stopped"]
    assert desk.shots.is_dir() and not desk.browser.profile.exists()


# ── tabs that need no browser page ────────────────────────────────────────────────────────────────────────────────────
def test_a_tab_that_is_not_ready(desk: Desk) -> None:
    """A problem. The tabs after it are still checked, under their own numbers."""
    never = {k: v for k, v in desk.clip("CLIP-1")[0].items() if k != "file"}
    assert desk.check({**chart("Our own chart"), "url": "pending: after approval"}, never, chart()) == (1, [
        "TAB 1 NOT-READY Our own chart: no local file yet", "TAB 2 NOT-READY The founder, CLIP-1: no local file yet",
        "TAB 3 OK 200 A page | https://example.com/kas"], desk.summary(2))
    assert ("screenshot", {"path": str(desk.shots / "tab-03.png")}) in desk.browser.asked


def test_a_code_tab(desk: Desk) -> None:
    """Its lines are read again from the file. Every stale one is said, and they count as one problem."""
    good, path = desk.code(2), (desk.folder / "graph.py").as_posix()
    stale = desk.code(1, {"line": 2, "text": "import os"})
    assert desk.check(good, stale) == (1, [
        f"TAB 1 OK code {path}:2",
        f"TAB 2 STALE tab 2: 'def go' is not on line 1 of {path} (it is on line 2 now); "
        f"tab 2: 'import os' is not on line 2 of {path} (it is on line 1 now) code {path}:1"], desk.summary(1))
    assert desk.browser.asked == ["new page", "closed", "stopped"]


def test_x_is_not_checked(desk: Desk) -> None:
    """No problem, and never loaded. As it is: any address with "x.com/" in it counts, okx.com among them."""
    post, okx = "https://x.com/kaspa/status/1", "https://www.okx.com/trade"
    assert desk.check({**chart(url=post), "kind": "x-post"}, chart(url=okx), chart(url="https://x.co/m")) == (0, [
        f"TAB 1 SKIP x.com needs your login, not checkable here: {post}", f"TAB 2 SKIP x.com needs your login, not checkable here: {okx}",
        "TAB 3 OK 200 A page | https://x.co/m"], desk.summary(0))
    assert [c[1] for c in desk.browser.asked if isinstance(c, tuple) and c[0] == "goto"] == ["https://x.co/m"]


# ── a captured clip ───────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_clip_s_player(desk: Desk) -> None:
    """Good when the video is there, decodes, has a picture and waits for Mike. No screenshot is taken of it."""
    answers = [GOOD, None, {**GOOD, "err": 4}, {**GOOD, "w": 0}, {**GOOD, "paused": False}, {**GOOD, "dur": None}]
    clips = [desk.clip(f"CLIP-{n}") for n in range(len(answers))]
    desk.browser.pages = {player: Page(None, video=v) for (_, player), v in zip(clips, answers)}
    rc, lines, last = desk.check(*(tab for tab, _ in clips))
    said = ["OK", "FAIL", "FAIL", "FAIL", "FAIL", "OK"]
    assert (rc, last) == (1, desk.summary(4))
    assert lines == [f"TAB {n} {state} clip {v}" for n, (state, v) in enumerate(zip(said, answers), 1)]
    assert list(desk.shots.iterdir()) == [] and not [c for c in desk.browser.asked if isinstance(c, tuple) and c[0] == "screenshot"]


def test_the_check_works_each_target_out_again(desk: Desk) -> None:
    """Between the listing and the check CLIP-1 lost its player page, which is written again, and CLIP-2 its file."""
    (one, page_1), (two, page_2) = desk.clip("CLIP-1"), desk.clip("CLIP-2")
    here = desk.folder / "CLIP-1.html"

    def meanwhile() -> None:
        here.unlink()
        (desk.folder / "CLIP-2.mp4").unlink()
    desk.browser.on_start, desk.browser.pages = meanwhile, {page_1: Page(None, video=GOOD)}
    desk.patch.setattr(shutil, "which", {"chrome": "C:/on/the/path/chrome.exe"}.get)
    desk.patch.setattr(subprocess, "Popen", desk.start)
    rc, lines, last = desk.check(one, two, also=("--open",))
    assert lines == [f"TAB 1 OK clip {GOOD}", "TAB 2 NOT-READY The founder, CLIP-2: no local file yet", desk.summary(1)]
    assert (rc, last) == (1, "OPENED 2 tabs in a new Chrome window")         # it opens what the listing said, and still answers 1
    assert here.is_file() and [cmd[1:] for cmd in desk.started] == [["--new-window", page_1, page_2]]


# ── a web page ────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_page_s_status(desk: Desk) -> None:
    """200 is good. A deck on this disk has no status and is good too, a web address without one isn't. A title is cut at 60."""
    deck = "file:///C:/made-up/slides/one.html"
    desk.browser.pages = {URL + "gone": Page(404), URL + "none": Page(None), deck: Page(None, title="One slide"),
                          URL + "long": Page(200, None, "t" * 70), URL + "moved": Page(206)}
    names = ("kas", "gone", "none", "long", "moved")
    assert desk.check(*(chart(url=URL + name) for name in names), chart(url=deck)) == (1, [
        f"TAB 1 OK 200 A page | {URL}kas", f"TAB 2 BAD 404 A page | {URL}gone", f"TAB 3 BAD local A page | {URL}none",
        f"TAB 4 OK 200 {'t' * 60} | {URL}long", f"TAB 5 BAD 206 A page | {URL}moved", f"TAB 6 OK local One slide | {deck}"],
        desk.summary(3))
    assert [c[1] for c in desk.browser.asked if isinstance(c, tuple) and c[0] == "screenshot"] == [
        {"path": str(desk.shots / f"tab-{n:02d}.png")} for n in range(1, 7)]


def test_a_page_behind_a_wall(desk: Desk) -> None:
    """The first wall words on the page, as the page writes them, whatever its status."""
    walls = ["Log in to unlock", "SIGN IN TO CONTINUE", "Subscribe to continue", "subscribe to read", "Verify you are human",
             "Access Denied", "unusual traffic"]
    pages = {f"{URL}{n}": Page(200, f"The headline.\nPlease {wall} today. Access denied.") for n, wall in enumerate(walls)}
    desk.browser.pages = {**pages, URL + "both": Page(403, "Access denied"), "file:///C:/deck.html": Page(None, "unusual traffic")}
    rc, lines, last = desk.check(*(chart(url=url) for url in desk.browser.pages))
    assert (rc, last) == (1, desk.summary(9))
    assert lines == [f'TAB {n + 1} WALL 200 "{wall}" A page | {URL}{n}' for n, wall in enumerate(walls)] + [
        f'TAB 8 WALL 403 "Access denied" A page | {URL}both', 'TAB 9 WALL local "unusual traffic" A page | file:///C:/deck.html']


def test_a_page_that_throws(desk: Desk) -> None:
    """At any step, it is one failed tab, and the next one is still checked."""
    clip, player = desk.clip("CLIP-1")
    steps = ["goto", "wait", "locator", "inner_text", "screenshot", "title"]
    desk.browser.pages = {URL + step: Page(broken=(step,)) for step in steps}
    desk.browser.pages[player] = Page(None, video=GOOD, broken=("evaluate",))
    rc, lines, last = desk.check(*(chart(url=URL + step) for step in steps), clip, chart())
    assert (rc, last) == (1, desk.summary(7))
    assert lines == [f"TAB {n} FAIL TimeoutError {URL}{step}" for n, step in enumerate(steps, 1)] + [
        f"TAB 7 FAIL TimeoutError {player}", f"TAB 8 OK 200 A page | {URL}kas"]


def test_a_player_that_answers_nonsense(desk: Desk) -> None:
    """Reading the answer is inside the net too: a video without its fields is a failed tab, not a stopped check."""
    clip, player = desk.clip("CLIP-1")
    desk.browser.pages[player] = Page(None, video={"w": 1920})
    assert desk.check(clip) == (1, [f"TAB 1 FAIL KeyError {player}"], desk.summary(1))
