"""The stand-in browser of the posters' tests keeps its promises (fake_browser.py; order D3-2, 2026-12-27): nothing
reaches out while its guard is in force, the journal holds every call the way the poster wrote it, and a question the
test did not answer fails the test. The posters post for real, so what is refused here is tried for real.

Run: python -m pytest -q -p no:cacheprovider schedule-tweets/scripts/lib/test_fake_browser.py
"""
from __future__ import annotations

import importlib
import os
import random
import re
import shutil
import socket
import subprocess
import sys
import time
from collections.abc import Callable, Generator
from contextlib import contextmanager
from datetime import datetime
from functools import partial
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from fake_browser import SCRIPTS, FakeBrowser, fake_browser
from fake_playwright import Chromium, Context, Error, Locator, Page, PageResponse, Part, Timeout
from fake_requests import HttpResponse
from fake_scenario import Refused
from fake_world import CHANGES_A_FOLDER, REACHES_OUT

POPEN: type[subprocess.Popen[bytes]] = subprocess.Popen     # the real one, under a name no guard can change
REMOVE = os.remove
NO_PROGRAM = [sys.executable, "-c", ""]
LOCAL = ("127.0.0.1", 9)


@pytest.fixture(name="browser")
def stand_in(tmp_path: Path) -> Generator[FakeBrowser]:
    (tmp_path / "test").mkdir()
    with fake_browser(tmp_path / "test") as browser:
        yield browser


@contextmanager
def refusal(browser: FakeBrowser, *says: str) -> Generator[None]:
    """The block is refused, with these words. An `except Exception` doesn't catch it."""
    with pytest.raises(Refused) as stop:
        try:
            yield
        except Exception as error:      # what a poster has around its steps
            pytest.fail(f"a poster would have swallowed it: {error!r}")
    assert browser.refused == [str(stop.value)]
    assert [word for word in says if word not in str(stop.value)] == []
    browser.refused.clear()             # this one was meant to be


# ── the guard ───────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("reach_out", [
    lambda: socket.socket().connect(LOCAL), lambda: socket.socket().connect_ex(LOCAL),
    lambda: socket.create_connection(LOCAL, timeout=0.6), lambda: socket.socket().bind(("127.0.0.1", 0)),
    lambda: subprocess.run(NO_PROGRAM, check=False), lambda: subprocess.Popen(NO_PROGRAM), lambda: POPEN(NO_PROGRAM),
    lambda: subprocess.check_call(NO_PROGRAM), *(partial(sys.audit, event, None) for event in sorted(REACHES_OUT))],
    ids=["connect", "connect_ex", "create_connection", "listen", "run", "Popen", "Popen by another name", "check_call",
         *sorted(REACHES_OUT)])
def test_no_connection_and_no_process(browser: FakeBrowser, reach_out: Callable[[], object]) -> None:
    with refusal(browser):
        reach_out()


def test_no_file_is_changed_outside_the_tests_folder(browser: FakeBrowser, tmp_path: Path) -> None:
    outside = tmp_path / "outside.txt"
    changes: list[Callable[[], object]] = [
        lambda: outside.write_text("x", encoding="utf-8"), lambda: open(outside, "a", encoding="utf-8"),
        lambda: (tmp_path / "new").mkdir(), lambda: REMOVE(outside), lambda: outside.rename(browser.folder / "moved"),
        lambda: shutil.copy(browser.folder / "in.txt", outside),
        *(partial(sys.audit, event, str(outside)) for event in CHANGES_A_FOLDER)]
    (browser.folder / "in.txt").write_text("x", encoding="utf-8")
    for change in changes:
        with refusal(browser, str(tmp_path)[-20:]):
            change()
    assert [path.name for path in tmp_path.iterdir()] == ["test"]


@pytest.mark.parametrize("mode", ["r", "w"])
def test_a_real_queue_is_not_even_read(browser: FakeBrowser, mode: str) -> None:
    with refusal(browser, "a real queue", "shorts.json"):
        open(SCRIPTS.parent / "data" / "shorts.json", mode)


@pytest.mark.parametrize("queue", ["schedule-tweets/data/longs.json", "x-reply-guy/data/replies_to_post.json"])
def test_every_folder_with_real_queues_is_shut(browser: FakeBrowser, queue: str) -> None:
    with refusal(browser, "a real queue", Path(queue).name):
        open(SCRIPTS.parents[1] / queue)


def test_a_refusal_the_poster_swallows_fails_the_test_all_the_same(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="subprocess"):
        with fake_browser(tmp_path):
            try:
                subprocess.run(NO_PROGRAM)
            except BaseException:
                pass


def test_only_the_made_up_playwright_can_be_imported(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    names = ("playwright", "playwright.sync_api", "playwright.async_api", "requests")
    real = {name: ModuleType(name) for name in names}
    for name, module in real.items():       # imported before the test by somebody else
        monkeypatch.setitem(sys.modules, name, module)
    with fake_browser(tmp_path) as browser:
        with importlib.import_module("playwright.sync_api").sync_playwright() as p:
            assert isinstance(p.chromium, Chromium)
        with pytest.raises(ModuleNotFoundError):
            importlib.import_module("playwright.async_api")
        browser.answer("requests.get('https://x.com')", HttpResponse(404))
        assert importlib.import_module("requests").get("https://x.com", timeout=10).status_code == 404
    assert {name: sys.modules[name] for name in real} == real


def test_the_world_is_put_back_afterwards(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def world() -> list[object]:
        return [subprocess.run, subprocess.Popen, socket.create_connection, vars(socket.socket).get("connect"),
                time.sleep, time.time, time.monotonic, random.randint, os.mkdir, Path.write_text, print, list(sys.path),
                sys.dont_write_bytecode, importlib.import_module("datetime").datetime, set(sys.modules)]
    monkeypatch.setattr(sys, "dont_write_bytecode", False)      # `python -B` sets it for the whole run
    before = world()
    (tmp_path / "test").mkdir()
    with fake_browser(tmp_path / "test") as browser:
        browser.load("strip_hashtags")
        assert [now for now, then in zip(world(), before, strict=True) if now == then] == []
    assert world() == before
    (tmp_path / "outside.txt").write_text("and the guard is off", encoding="utf-8")
    assert POPEN(NO_PROGRAM).wait() == 0


# ── the journal ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_every_call_is_written_the_way_the_poster_wrote_it(browser: FakeBrowser) -> None:
    browser.answer("page.locator('a').filter(has_text=re.compile('^Post$')).nth(1).is_visible()", True)
    browser.answer("page.get_by_role('link', name='Post').or_(page.get_by_text('Post', exact=True)).last.count()", 2)
    page = browser.page
    page.goto("https://x.com", wait_until="load")
    page.locator("#file").first.set_input_files(["a.png", "b.png"])
    page.keyboard.type('"')
    page.mouse.click(1.5, 2)
    page.screenshot(path="a.png", full_page=False)
    assert page.locator("a").filter(has_text=re.compile("^Post$")).nth(1).is_visible(timeout=500) is True
    assert page.get_by_role("link", name="Post").or_(page.get_by_text("Post", exact=True)).last.count() == 2
    page.locator("video").click()
    page.context.close()
    assert browser.journal == [
        "page.goto('https://x.com', wait_until='load')",
        "page.locator('#file').first.set_input_files(['a.png', 'b.png'])",
        "page.keyboard.type('\"')", "page.mouse.click(1.5, 2)", "page.screenshot(path='a.png', full_page=False)",
        "page.locator('a').filter(has_text=re.compile('^Post$')).nth(1).is_visible(timeout=500)",
        "page.get_by_role('link', name='Post').or_(page.get_by_text('Post', exact=True)).last.count()",
        "page.locator('video').click()", "context.close()"]


def test_prints_pauses_and_writes_stand_in_between(browser: FakeBrowser, capsys: pytest.CaptureFixture[str]) -> None:
    print("\nPosted:", 3, flush=True)
    browser.page.wait_for_timeout(random.randint(60, 151))
    print("Failed", file=sys.stderr)
    for text in ("a ✓", "b"):
        (browser.folder / "queue.json").write_text(text, encoding="utf-8")
    assert browser.journal == ["stdout: \nPosted: 3", "random.randint(60, 151)", "page.wait_for_timeout(105)",
                               "stderr: Failed", "write queue.json (utf-8)", "write queue.json (utf-8)"]
    assert browser.written == {"queue.json": ["a ✓", "b"]}
    assert (browser.folder / "queue.json").read_text(encoding="utf-8") == "b"
    assert capsys.readouterr() == ("\nPosted: 3\n", "Failed\n")


def test_waiting_takes_no_time_and_moves_the_clock(browser: FakeBrowser) -> None:
    started, real = time.monotonic(), time.perf_counter()
    time.sleep(3600)
    browser.page.wait_for_timeout(250)
    assert time.monotonic() - started == 3600.25
    assert time.perf_counter() - real < 60
    assert browser.journal == ["time.sleep(3600)", "page.wait_for_timeout(250)"]
    clock: type[datetime] = importlib.import_module("datetime").datetime
    utc = clock.now(importlib.import_module("datetime").timezone.utc)
    assert utc.isoformat() == "2026-01-02T03:04:05.678000+00:00"
    assert clock.now().isoformat() == "2026-01-02T10:04:05.678000"
    assert time.time() == utc.timestamp()


# ── the answers ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_an_answer_is_the_same_every_time_or_one_of_several_in_turn(browser: FakeBrowser) -> None:
    browser.answer("page.locator('a').count()", 3)
    browser.answer("page.url", "https://x.com/login", "https://x.com/home")
    assert [browser.page.locator("a").count() for _ in range(3)] == [3, 3, 3]
    assert [browser.page.url, browser.page.url] == ["https://x.com/login", "https://x.com/home"]
    assert browser.journal == [*["page.locator('a').count()"] * 3, "page.url", "page.url"]
    with refusal(browser, "more often", "page.url"):
        print(browser.page.url)


def test_an_exception_is_raised_and_a_function_is_called(browser: FakeBrowser) -> None:
    def runs(script: str, arg: int) -> str:
        return f"{script} {arg}"
    browser.answer("page.locator('a').wait_for()", None, Timeout("Timeout 5000ms exceeded."))
    browser.answer("page.evaluate('a => a', 7)", runs)
    browser.page.locator("a").wait_for(state="visible")
    with pytest.raises(Error, match="5000ms") as stop:
        browser.page.locator("a").wait_for(state="visible")
    assert type(stop.value).__name__ == "TimeoutError"
    assert browser.page.evaluate("a => a", 7) == "a => a 7"
    with pytest.raises(AssertionError, match="not its class"):
        browser.answer("page.url", Timeout)


def test_an_answer_for_the_whole_call_goes_before_one_without_its_keywords(browser: FakeBrowser) -> None:
    browser.answer("page.locator('a').wait_for(state='hidden')", Timeout("it stays"))
    browser.answer("page.locator('a').wait_for()", None)
    browser.page.locator("a").wait_for(state="visible")
    with pytest.raises(Timeout, match="it stays"):
        browser.page.locator("a").wait_for(state="hidden")


QUESTIONS = [(kind, name, takes) for kind in (Page, Locator) for name, takes in kind.questions.items()]


@pytest.mark.parametrize(("kind", "name", "takes"), [
    *QUESTIONS, (Page, "wait_for_function", 1)], ids=lambda value: getattr(value, "__name__", str(value)))
def test_a_question_without_an_answer_is_refused(browser: FakeBrowser, kind: type[Part], name: str, takes: int) -> None:
    part = browser.page if kind is Page else browser.page.locator("a")
    with refusal(browser, "no answer", f".{name}("):
        getattr(part, name)(*["x"] * takes, timeout=1)


def test_nothing_else_is_answered_by_luck_either(browser: FakeBrowser) -> None:
    page = browser.page
    looks: list[Callable[[], object]] = [
        lambda: page.url, lambda: bool(page.goto("https://x.com")), lambda: page.goto("https://x.com").status,
        lambda: page.context.request.get("u"), lambda: page.context.new_cdp_session(page).send("DOM.getDocument"),
        lambda: importlib.import_module("requests").get("https://x.com")]
    for look in looks:
        with refusal(browser):
            look()


def test_a_call_playwright_doesnt_have_is_refused(browser: FakeBrowser) -> None:
    with refusal(browser, "page.clik"):
        browser.page.clik("a")
    with refusal(browser, "0 arguments by position"):
        browser.page.locator("a").click(5000)
    with pytest.raises(TypeError):          # its arg is a keyword there too (post_yt_poll.py, 2026-08-30)
        getattr(browser.page, "wait_for_function")("() => 1", 7)


# ── the ways a poster gets to its page ──────────────────────────────────────────────────────────────────────────────
def pages_of(context: Context) -> Page:
    return context.pages[0] if context.pages else context.new_page()


def test_chrome_opens_with_a_profile(browser: FakeBrowser) -> None:
    with importlib.import_module("playwright.sync_api").sync_playwright() as p:
        context = p.chromium.launch_persistent_context("C:/profile", channel="chrome", args=["--x"])
        context.add_init_script("1")
        assert pages_of(context) is browser.page
        context.pages.clear()
        assert repr(pages_of(context)) == "page2"
    assert browser.journal == ["playwright starts",
                               "chromium.launch_persistent_context('C:/profile', channel='chrome', args=['--x'])",
                               "context.add_init_script('1')", "context.new_page()", "playwright stops"]


def test_a_poster_starts_chrome_by_itself_and_attaches_to_it(browser: FakeBrowser) -> None:
    browser.answer("socket.create_connection(('127.0.0.1', 9222))", ConnectionRefusedError(), None)
    browser.answer("socket.connect(('127.0.0.1', 9222))", None)
    browser.answer("subprocess.Popen(['chrome.exe', '--port'])", None)
    browser.answer("cdp.send('DOM.getDocument')", {"root": {"nodeId": 1}})

    def start() -> subprocess.Popen[bytes] | None:      # the posters' own type, read while the guard is in force
        return subprocess.Popen(["chrome.exe", "--port"], stdin=subprocess.DEVNULL)
    with pytest.raises(ConnectionRefusedError):
        socket.create_connection(("127.0.0.1", 9222), timeout=0.6)
    chrome = start()
    with socket.create_connection(("127.0.0.1", 9222), timeout=0.6):
        socket.socket().connect(("127.0.0.1", 9222))
    with importlib.import_module("playwright.sync_api").sync_playwright() as p:
        attached = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        cdp = attached.contexts[0].new_cdp_session(pages_of(attached.contexts[0]))
        assert cdp.send("DOM.getDocument")["root"]["nodeId"] == 1
        cdp.detach()
        attached.close()
    assert chrome
    chrome.kill()
    assert browser.journal == [
        "socket.create_connection(('127.0.0.1', 9222), timeout=0.6)",
        "subprocess.Popen(['chrome.exe', '--port'], stdin=-3)",
        "socket.create_connection(('127.0.0.1', 9222), timeout=0.6)", "socket.connect(('127.0.0.1', 9222))",
        "playwright starts", "chromium.connect_over_cdp('http://127.0.0.1:9222')", "context.new_cdp_session(page)",
        "cdp.send('DOM.getDocument')", "cdp.detach()", "browser.close()", "playwright stops", "process.kill()"]


def test_a_popup_and_a_file_chooser_come_after_the_click(browser: FakeBrowser) -> None:
    browser.answer("context.expect_page()", browser.another_page())
    browser.answer("page.expect_file_chooser()", browser.file_chooser, Timeout("no chooser"))
    with browser.page.context.expect_page(timeout=15000) as opened:
        browser.page.locator("a").click()
    opened.value.wait_for_load_state("domcontentloaded")
    with browser.page.expect_file_chooser(timeout=5000) as chooser:
        browser.page.locator("b").click()
    chooser.value.set_files("clip.mp4")
    assert browser.journal == [
        "context.expect_page(timeout=15000)", "page.locator('a').click()",
        "page2.wait_for_load_state('domcontentloaded')",
        "page.expect_file_chooser(timeout=5000)", "page.locator('b').click()", "file_chooser.set_files('clip.mp4')"]
    with pytest.raises(Timeout, match="no chooser"), browser.page.expect_file_chooser():
        browser.page.locator("b").click()


def test_what_a_page_a_request_and_a_function_give_back(browser: FakeBrowser) -> None:
    browser.answer("page.goto('https://x.com')", PageResponse(200))
    browser.answer("context.request.get('https://x.com')", PageResponse(404, "<title>gone"))
    browser.answer("page.wait_for_function('() => 1')", {"x": 1})
    browser.answer("requests.put('https://up')", HttpResponse(201, data={"id": "v1"}, headers={"Location": "u"}))
    assert browser.page.goto("https://x.com", timeout=30000).status == 200
    live = browser.page.context.request.get("https://x.com", timeout=20000, headers={"User-Agent": "x"})
    assert (live.status, live.text()) == (404, "<title>gone")
    assert browser.page.wait_for_function("() => 1", timeout=5).json_value() == {"x": 1}
    sent = importlib.import_module("requests").put("https://up", data=Error, timeout=None)
    assert (sent.status_code, sent.json(), sent.headers["Location"], sent.text) == (201, {"id": "v1"}, "u", "")


# ── importing a poster ──────────────────────────────────────────────────────────────────────────────────────────────
POSTERS = sorted(path.stem for pattern in ("post_*.py", "upload_*.py", "re*.py") for path in SCRIPTS.glob(pattern))


@pytest.mark.parametrize("name", POSTERS)
def test_every_poster_can_be_imported_and_does_nothing_yet(browser: FakeBrowser, name: str) -> None:
    poster: Any = browser.load(name)
    assert callable(poster.main)
    # The folder for its debug files is a real one in Mike's checkout.
    assert [line for line in browser.journal if not re.fullmatch(r"mkdir .+: not made", line)] == []
    assert list(browser.folder.iterdir()) == []


def test_a_debug_folder_made_during_the_import_is_only_written_down(browser: FakeBrowser, tmp_path: Path) -> None:
    real = tmp_path / "debug"
    (browser.folder / "made_up_poster.py").write_text(f"import os\nos.makedirs({str(real)!r})\n", encoding="utf-8")
    sys.path.insert(0, str(browser.folder))
    browser.load("made_up_poster")
    del sys.modules["made_up_poster"]
    assert browser.journal[1:] == [f"mkdir {real}: not made"]
    assert not real.exists()


def test_a_poster_and_its_helpers_are_new_in_each_test(tmp_path: Path) -> None:
    loaded: list[tuple[object, object]] = []
    for _ in range(2):
        with fake_browser(tmp_path) as browser:
            poster = browser.load("post_tiktok_short")
            loaded.append((poster, sys.modules["strip_hashtags"]))
            assert poster.requests.get.args == ("requests.get",)
            assert poster.requests.get.func.__self__ is browser
    assert loaded[0][0] is not loaded[1][0] and loaded[0][1] is not loaded[1][1]


REPLY_GUY = SCRIPTS.parents[1] / "x-reply-guy/scripts"
REPLIERS = ["auto_reply_post", "auto_reply_scan", "post_image_reply", "post_replies", "scrape_feed"]


@pytest.mark.parametrize("name", REPLIERS)
def test_a_poster_of_another_folder_can_be_imported_and_does_nothing_yet(tmp_path: Path, name: str) -> None:
    with fake_browser(tmp_path, scripts=REPLY_GUY) as browser:
        assert browser.load(name).__file__ == str(REPLY_GUY / f"{name}.py")
        assert browser.journal == []
    assert list(tmp_path.iterdir()) == []


def test_a_poster_of_another_folder_and_its_helpers_are_new_in_each_test_too(tmp_path: Path) -> None:
    loaded: list[tuple[object, object]] = []
    for _ in range(2):
        with fake_browser(tmp_path, scripts=REPLY_GUY) as browser:
            loaded.append((browser.load("auto_reply_post"), sys.modules["post_replies"]))
    assert loaded[0][0] is not loaded[1][0] and loaded[0][1] is not loaded[1][1]
    assert not {"auto_reply_post", "post_replies"} & set(sys.modules)
