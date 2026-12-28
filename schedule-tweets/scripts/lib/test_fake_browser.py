"""The stand-in browser of the posters' tests keeps its promises (fake_browser.py; order D3-2, 2026-12-27): the journal
holds every call the way the poster wrote it, a question the test did not answer fails the test, and a poster is new in
each test. What the guard keeps out is in test_fake_world.py, a patch that stays too long in test_fake_patch.py.

Run: python -m pytest -q -p no:cacheprovider schedule-tweets/scripts/lib/test_fake_browser.py
"""
from __future__ import annotations

import importlib
import random
import re
import socket
import subprocess
import sys
from collections.abc import Callable, Generator
from contextlib import contextmanager
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from fake_browser import SCRIPTS, FakeBrowser, fake_browser
from fake_playwright import Chromium, Context, Error, Page, PageResponse, Timeout
from fake_requests import HttpResponse
from fake_scenario import Refused

NO_PROGRAM = [sys.executable, "-c", ""]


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


# ── a refusal, and the made-up modules ─────────────────────────────────────────────────────────────────────────────────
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
        given = importlib.import_module("playwright.sync_api")
        assert (given.Error, given.TimeoutError) == (Error, Timeout) and issubclass(Timeout, Error)
        with pytest.raises(ModuleNotFoundError):
            importlib.import_module("playwright.async_api")
        browser.answer("requests.get('https://x.com')", HttpResponse(404))
        assert importlib.import_module("requests").get("https://x.com", timeout=10).status_code == 404
    assert {name: sys.modules[name] for name in real} == real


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
    def runs(script: str, arg: int, **options: object) -> str:
        return f"{script} {arg} {options}"
    browser.answer("page.locator('a').wait_for()", None, Timeout("Timeout 5000ms exceeded."))
    browser.answer("page.evaluate('a => a', 7)", runs)
    browser.answer("page.locator('a').evaluate('a => a', 7)", runs)
    browser.page.locator("a").wait_for(state="visible")
    with pytest.raises(Error, match="5000ms") as stop:
        browser.page.locator("a").wait_for(state="visible")
    assert type(stop.value).__name__ == "TimeoutError"
    assert browser.page.evaluate("a => a", 7) == "a => a 7 {}"
    assert browser.page.locator("a").evaluate("a => a", 7, timeout=500) == "a => a 7 {'timeout': 500}"
    browser.answer("page.goto('https://x.com')", Error("net::ERR_FAILED"))
    with pytest.raises(Error, match="ERR_FAILED"):
        browser.page.goto("https://x.com")
    assert browser.journal == [*["page.locator('a').wait_for(state='visible')"] * 2, "page.evaluate('a => a', 7)",
                               "page.locator('a').evaluate('a => a', 7, timeout=500)", "page.goto('https://x.com')"]
    with pytest.raises(AssertionError, match="not its class"):
        browser.answer("page.url", Timeout)


def test_an_answer_for_the_whole_call_goes_before_one_without_its_keywords(browser: FakeBrowser) -> None:
    browser.answer("page.locator('a').wait_for(state='hidden')", Timeout("it stays"))
    browser.answer("page.locator('a').wait_for()", None)
    browser.page.locator("a").wait_for(state="visible")
    with pytest.raises(Timeout, match="it stays"):
        browser.page.locator("a").wait_for(state="hidden")


# Every call that must not go by without an answer, with how many arguments it takes by position. They are written out
# here once more: one that is moved to the steps must show, and so must a new one that isn't tried here.
MUST_BE_ANSWERED = {
    "page": {
        "wait_for_selector": 1, "wait_for_url": 1, "evaluate": 2, "eval_on_selector": 3, "eval_on_selector_all": 3,
        "title": 0, "content": 0, "is_visible": 1, "is_checked": 1, "is_closed": 0, "get_attribute": 2, "inner_text": 1,
        "input_value": 1},
    "page.locator('a')": {
        "wait_for": 0, "evaluate": 2, "evaluate_all": 2, "count": 0, "bounding_box": 0, "is_visible": 0, "is_hidden": 0,
        "is_checked": 0, "is_enabled": 0, "is_disabled": 0, "get_attribute": 1, "inner_text": 0, "text_content": 0,
        "input_value": 0, "inner_html": 0, "all_text_contents": 0, "all_inner_texts": 0},
    "context.request": {"get": 1, "post": 1, "put": 1, "head": 1},
    "cdp": {"send": 2}}
ARRIVALS = {"page": {"expect_file_chooser": 1, "expect_popup": 1}, "context": {"expect_page": 1}}
REQUESTS = {"get": 1, "post": 1, "put": 1, "head": 1}
ASKED = {**MUST_BE_ANSWERED, "requests": REQUESTS}


def everything_with_calls(browser: FakeBrowser) -> dict[str, Any]:
    """Each part a poster can get hold of, by the name the journal gives it."""
    page, context = browser.page, browser.context
    with importlib.import_module("playwright.sync_api").sync_playwright() as p:
        parts = [page, page.locator("a"), page.keyboard, page.mouse, context, context.request, browser.file_chooser,
                 context.new_cdp_session(page), p, p.chromium, p.chromium.connect_over_cdp("http://127.0.0.1:9222")]
    return {repr(part): part for part in parts}


def test_no_table_holds_a_question_that_isnt_tried_here(browser: FakeBrowser) -> None:
    parts = everything_with_calls(browser)
    assert {path: part.questions for path, part in parts.items() if part.questions} == MUST_BE_ANSWERED
    assert {path: part.arrivals for path, part in parts.items() if part.arrivals} == ARRIVALS
    requests = vars(importlib.import_module("requests"))
    assert {name for name in requests if not name.startswith("__")} == set(REQUESTS)


@pytest.mark.parametrize(("path", "name", "takes"), [
    ("page", "wait_for_function", 1), *((path, name, takes) for path in ASKED for name, takes in ASKED[path].items())])
def test_a_question_without_an_answer_is_refused(browser: FakeBrowser, path: str, name: str, takes: int) -> None:
    part = {**everything_with_calls(browser), "requests": importlib.import_module("requests")}[path]
    with refusal(browser, "no answer", f"{path}.{name}("):
        getattr(part, name)(*["x"] * takes, timeout=1)


@pytest.mark.parametrize(("path", "name"), [(path, name) for path in ARRIVALS for name in ARRIVALS[path]])
def test_what_should_open_and_has_no_answer_is_refused(browser: FakeBrowser, path: str, name: str) -> None:
    part = everything_with_calls(browser)[path]
    with refusal(browser, "no answer", f"{path}.{name}("), getattr(part, name)(timeout=1):
        browser.page.locator("a").click()


def test_nothing_else_is_answered_by_luck_either(browser: FakeBrowser) -> None:
    page = browser.page
    looks: list[Callable[[], object]] = [
        lambda: page.url, lambda: bool(page.goto("https://x.com")), lambda: page.goto("https://x.com").status]
    for look in looks:
        with refusal(browser):
            look()


def test_a_call_the_stand_in_doesnt_have_is_refused_until_the_test_sets_it(browser: FakeBrowser) -> None:
    requests: Any = importlib.import_module("requests")
    with refusal(browser, "page.clik"):
        browser.page.clik("a")
    with refusal(browser, "requests.delete"):
        requests.delete("https://x.com")
    with importlib.import_module("playwright.sync_api").sync_playwright() as p, refusal(browser, "playwright.firefox"):
        p.firefox.launch()
    heard: list[object] = []
    setattr(browser.page, "on", heard.append)
    browser.page.on("dialog")
    assert heard == ["dialog"]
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
        opened = pages_of(context)
        assert repr(opened) == "page2" and context.pages == [opened]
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


def test_a_popup_and_a_file_chooser_come_when_the_block_ends(browser: FakeBrowser) -> None:
    page, before_the_answer = browser.page, list[list[str]]()

    def opens(**_: object) -> Page:
        before_the_answer.append(browser.journal[-3:])
        return browser.another_page()
    browser.answer("context.expect_page()", opens)
    browser.answer("page.expect_popup()", opens)
    browser.answer("page.expect_file_chooser()", browser.file_chooser)
    with page.context.expect_page(timeout=15000) as opened:
        page.locator("a").click()
        assert not hasattr(opened, "value")
    with page.expect_popup() as popup:
        page.locator("b").click()
    assert [repr(info.value) for info in (opened, popup)] == ["page2", "page3"]
    opened.value.wait_for_load_state("domcontentloaded")
    with page.expect_file_chooser(timeout=5000) as chooser:
        page.locator("c").click()
    chooser.value.set_files("clip.mp4")
    first = ["context.expect_page(timeout=15000)", "page.locator('a').click()", "context.expect_page: the block ends"]
    second = ["page.expect_popup()", "page.locator('b').click()", "page.expect_popup: the block ends"]
    assert before_the_answer == [first, second]
    assert browser.journal == [
        *first, *second, "page2.wait_for_load_state('domcontentloaded')", "page.expect_file_chooser(timeout=5000)",
        "page.locator('c').click()", "page.expect_file_chooser: the block ends", "file_chooser.set_files('clip.mp4')"]


def test_a_popup_that_doesnt_come_and_a_click_that_fails(browser: FakeBrowser) -> None:
    browser.answer("page.expect_file_chooser()", Timeout("no chooser"))
    browser.answer("page.locator('b').click()", Error("covered"))
    with pytest.raises(Timeout, match="no chooser"), browser.page.expect_file_chooser():
        browser.page.locator("a").click()
    with pytest.raises(Error, match="covered"), browser.page.expect_file_chooser():
        browser.page.locator("b").click()
    assert browser.journal == ["page.expect_file_chooser()", "page.locator('a').click()",
                               "page.expect_file_chooser: the block ends",
                               "page.expect_file_chooser()", "page.locator('b').click()"]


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


def test_only_the_import_itself_is_let_off(browser: FakeBrowser, tmp_path: Path) -> None:
    browser.load("strip_hashtags")
    with refusal(browser, "outside the test's folder: os.mkdir("):
        (tmp_path / "debug").mkdir()
    with pytest.raises(ModuleNotFoundError):
        browser.load("no_such_poster")
    assert not browser.importing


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
