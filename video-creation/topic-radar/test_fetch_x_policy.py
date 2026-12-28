"""What fetch-x-policy.py does on X, call by call, and what it keeps, prints and writes (order D3-2, ticket T28,
2026-12-28).

Nothing here opens Chrome or reads X. The script is loaded by its path with a stand-in for Playwright, and the made-up
page of fake_x_page.py answers it and keeps a journal of its calls. The two tracked files beside the script
(x-accounts.json, x-policy.json) are out of reach: once it is loaded, ACCOUNTS and OUT_FILE are guards that fail a test
that uses them, and `Desk.run_main` puts made-up accounts and a file in the temp folder there. A script that got the real
Playwright fails its test as soon as it is loaded.

Run: python -m pytest -q -p no:cacheprovider video-creation/topic-radar/test_fetch_x_policy.py
"""
import importlib.util
import io
import json
import os
import sys
from collections.abc import Callable
from datetime import datetime, timedelta, timezone, tzinfo
from pathlib import Path
from types import ModuleType
from typing import Any, NoReturn, Self      # Any: a value read from the loaded script

import pytest

from fake_x_page import CONTEXT, LIKE, LINK, TEXT, TIME, Browser, Element, Page, Screen, changed, post

FOLDER = Path(__file__).resolve().parent
CUTOFF = datetime(2026, 12, 23, 12, 0, tzinfo=timezone.utc)
OLD = "2026-11-01T10:00:00.000Z"
ANA = "https://x.com/ana"


# ---------------------------------------------------------------- the script, loaded


def no_browser() -> NoReturn:
    raise AssertionError("this test gave the script no browser")


class Guard:
    """Stands in the loaded script where the tracked x-accounts.json's entries and x-policy.json's path were."""

    def __iter__(self) -> NoReturn:
        raise AssertionError("this test gave the script no accounts")

    def write_text(self, *_text: object, **_options: object) -> NoReturn:
        raise AssertionError("this test gave the script no file to write")


class FixedClock(datetime):
    @classmethod
    def now(cls, tz: tzinfo | None = None) -> Self:
        return cls(2026, 12, 28, 9, 30, 15, 250000, tzinfo=tz)


class Desk:
    """Loads the script and runs it. The terminal it is given takes ASCII only: what the script prints in UTF-8 it prints
    through the stdout it makes itself when it is imported. pytest puts its own stdout back between a fixture and its test,
    so what a test reads with `printed` it must load itself."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        self.monkeypatch = monkeypatch
        self.out = tmp_path / "x-policy.json"
        self.screen = io.BytesIO()
        self.terminal = io.TextIOWrapper(self.screen, encoding="ascii")      # kept: dropping it would close the screen
        self.imported: dict[str, Any] = {}      # what the import read or worked out, before the lines below replaced it
        sync_api = ModuleType("playwright.sync_api")
        monkeypatch.setattr(sync_api, "sync_playwright", no_browser, raising=False)
        monkeypatch.setitem(sys.modules, "playwright.sync_api", sync_api)
        monkeypatch.syspath_prepend(str(FOLDER))

    def load(self, *options: str) -> ModuleType:
        self.monkeypatch.setattr(sys, "stdout", self.terminal)
        self.monkeypatch.setattr(sys, "argv", ["fetch-x-policy.py", *options])
        spec = importlib.util.spec_from_file_location("fetch_x_policy", FOLDER / "fetch-x-policy.py")
        assert spec is not None and spec.loader is not None
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        assert script.sync_playwright is no_browser, "the script got the real Playwright"
        for name, value in (("ACCOUNTS", Guard()), ("OUT_FILE", Guard()), ("CUTOFF", CUTOFF), ("datetime", FixedClock)):
            self.imported[name] = getattr(script, name)
            self.monkeypatch.setattr(script, name, value)
        return script

    def run_main(self, accounts: list[dict[str, str]], browser: Browser, *options: str) -> None:
        script = self.load(*options)
        self.monkeypatch.setattr(script, "ACCOUNTS", accounts)
        self.monkeypatch.setattr(script, "OUT_FILE", self.out)
        self.monkeypatch.setattr(script, "sync_playwright", lambda: browser)
        script.main()

    def printed(self) -> str:
        sys.stdout.flush()
        return self.screen.getvalue().decode("utf-8").replace(os.linesep, "\n")


@pytest.fixture
def desk(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Desk:
    return Desk(monkeypatch, tmp_path)


Posts = list[dict[str, object]]
Scrape = Callable[..., Posts]           # screens -> the posts kept


@pytest.fixture
def scrape(desk: Desk) -> Scrape:
    """scrape_account on these screens of @ana's page."""
    script = desk.load()

    def run(*screens: Screen) -> Posts:
        return script.scrape_account(Page({ANA: list(screens)}), "ana")
    return run


def texts(posts: Posts) -> list[object]:
    return [p["text"] for p in posts]


# ---------------------------------------------------------------- what importing it does


def test_the_import_reads_the_accounts_and_names_the_cache_beside_the_script(desk: Desk) -> None:
    desk.load()
    assert desk.imported["ACCOUNTS"] == json.loads((FOLDER / "x-accounts.json").read_text(encoding="utf-8"))
    assert desk.imported["OUT_FILE"] == FOLDER / "x-policy.json"


@pytest.mark.parametrize(("options", "days"), [((), 5), (("--days", "2"), 2), (("--days=3",), 5)])
def test_the_window_is_five_days_or_what_days_says(desk: Desk, options: tuple[str, ...], days: int) -> None:
    before = datetime.now(timezone.utc)
    script = desk.load(*options)
    assert script.days == days
    assert before <= desk.imported["CUTOFF"] + timedelta(days=days) <= datetime.now(timezone.utc)


@pytest.mark.parametrize(("options", "error"), [
    (("--days",), IndexError), (("--days", "soon"), ValueError), (("--days", "2.5"), ValueError)])
def test_days_without_a_whole_number_stops_the_import(desk: Desk, options: tuple[str, ...], error: type[Exception]) -> None:
    with pytest.raises(error):
        desk.load(*options)


def test_without_playwright_it_says_so_and_exits_1(desk: Desk, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "playwright.sync_api", None)
    with pytest.raises(SystemExit) as left:
        desk.load()
    assert left.value.code == 1
    assert desk.printed() == "ERROR: playwright not installed.  Run: pip install playwright\n"


def test_what_it_prints_is_utf8_with_a_question_mark_for_what_has_no_utf8(desk: Desk) -> None:
    desk.load()
    print("café \U0001f680 \ud83d")
    assert desk.printed() == "café \U0001f680 ?\n"


def test_what_a_test_doesnt_give_the_script_it_cant_use(desk: Desk) -> None:
    script = desk.load()
    assert isinstance(script.ACCOUNTS, Guard) and isinstance(script.OUT_FILE, Guard)
    for use in (script.sync_playwright, lambda: iter(script.ACCOUNTS), lambda: script.OUT_FILE.write_text("")):
        with pytest.raises(AssertionError, match="this test gave the script no"):
            use()


# ---------------------------------------------------------------- the like count


@pytest.mark.parametrize(("label", "count"), [
    ("", 0), (None, 0), ("Like", 0), ("0 Likes. Like", 0), ("918 Likes. Like", 918), ("1,383 Likes. Liked", 1383),
    ("12.5K Likes. Like", 12_500), ("3 k", 3_000), ("2 thousand likes", 2_000), ("1.2349K", 1_234), ("1.2M Likes", 1_200_000),
    ("4m", 4_000_000), ("1.5 Million likes", 1_500_000), ("7 B", 7),
    ("5 more", 5_000_000),              # any word with an m or a k first counts as millions or thousands
])
def test_parse_count(desk: Desk, label: str | None, count: int) -> None:
    found = desk.load().parse_count(label)
    assert (found, type(found)) == (count, int)


def test_parse_count_fails_on_a_dot_before_the_number(desk: Desk) -> None:
    with pytest.raises(ValueError, match="could not convert"):
        desk.load().parse_count("Like. 5 Likes")


# ---------------------------------------------------------------- one account: the calls


def test_every_call_on_the_page_in_order(desk: Desk) -> None:
    script = desk.load()
    page = Page({ANA: [[post("New"), post("Shared", context="Bob reposted")], [], [post("Old", OLD)]]})
    assert texts(script.scrape_account(page, "ana")) == ["New"]
    assert page.journal == [
        "page.goto(https://x.com/ana, timeout=30000, wait_until='domcontentloaded')",
        "page.wait_for_timeout(3500)",
        "page.locator(article[data-testid='tweet'])",
        "articles.count()",
        "articles.nth(0)",
        "post 0.locator([data-testid='socialContext'])",
        "post 0 [data-testid='socialContext'].count()",
        "post 0.locator([data-testid='tweetText'])",
        "post 0 [data-testid='tweetText'].count()",
        "post 0 [data-testid='tweetText'].first",
        "post 0 [data-testid='tweetText'].first.inner_text(timeout=2000)",
        "post 0.locator(time)",
        "post 0 time.first",
        "post 0 time.first.get_attribute(datetime)",
        "post 0.locator(a:has(time))",
        "post 0 a:has(time).first",
        "post 0 a:has(time).first.get_attribute(href)",
        "post 0.locator([data-testid='like'])",
        "post 0 [data-testid='like'].count()",
        "post 0 [data-testid='like'].first",
        "post 0 [data-testid='like'].first.get_attribute(aria-label)",
        "articles.nth(1)",
        "post 1.locator([data-testid='socialContext'])",
        "post 1 [data-testid='socialContext'].count()",
        "post 1 [data-testid='socialContext'].inner_text()",
        "page.keyboard.press(End)",
        "page.wait_for_timeout(2000)",
        "page.locator(article[data-testid='tweet'])",
        "articles.count()",
        "page.keyboard.press(End)",
        "page.wait_for_timeout(2000)",
        "page.locator(article[data-testid='tweet'])",
        "articles.count()",
        "articles.nth(0)",
        "post 0.locator([data-testid='socialContext'])",
        "post 0 [data-testid='socialContext'].count()",
        "post 0.locator([data-testid='tweetText'])",
        "post 0 [data-testid='tweetText'].count()",
        "post 0 [data-testid='tweetText'].first",
        "post 0 [data-testid='tweetText'].first.inner_text(timeout=2000)",
        "post 0.locator(time)",
        "post 0 time.first",
        "post 0 time.first.get_attribute(datetime)",
    ]


@pytest.mark.parametrize(("whole", "last_call"), [
    (post(context="Bob reposted"), "[data-testid='socialContext'].inner_text()"),
    (changed(TEXT, []), "[data-testid='tweetText'].count()"),
    (post(" "), "time.first.get_attribute(datetime)"), (post(at=""), "time.first.get_attribute(datetime)"),
    (post("Above"), "time.first.get_attribute(datetime)"), (post("Old", OLD), "time.first.get_attribute(datetime)"),
    (changed(LIKE, []), "[data-testid='like'].count()")],
    ids=["a repost", "no text", "blank text", "no time", "seen before", "too old", "no like button"])
def test_how_far_a_post_is_read(desk: Desk, whole: Element, last_call: str) -> None:
    script = desk.load()
    page = Page({ANA: [[post("Above"), whole, post("Under")]]})
    script.scrape_account(page, "ana")
    assert page.journal[page.journal.index("articles.nth(2)") - 1] == f"post 1 {last_call}"


def test_it_reads_eight_screens_at_most_and_presses_end_after_the_last_too(desk: Desk) -> None:
    script = desk.load()
    page = Page({ANA: [[post(f"Screen {n}", f"2026-12-27T10:0{n}:00.000Z")] for n in range(10)]})
    assert texts(script.scrape_account(page, "ana")) == [f"Screen {n}" for n in range(7, -1, -1)]
    assert [call for call in page.journal if call.startswith("page.")][2:] == [
        "page.locator(article[data-testid='tweet'])", "page.keyboard.press(End)", "page.wait_for_timeout(2000)"] * 8


# ---------------------------------------------------------------- one account: what is kept


def test_a_kept_post_key_for_key(scrape: Scrape) -> None:
    assert scrape([post("  Bill\npasses \n", likes="1,383 Likes. Like")]) == [{
        "text": "Bill\npasses", "timestamp": "2026-12-27T10:00:00.000Z", "likes": 1383, "url": "https://x.com/ana/status/1"}]


@pytest.mark.parametrize("context", ["Ana reposted", "ANA REPOSTED"])
def test_a_repost_is_skipped_and_an_old_one_doesnt_end_the_scrolling(scrape: Scrape, context: str) -> None:
    assert texts(scrape([post(context=context), post("Older", OLD, context=context)], [post("Below")])) == ["Below"]


@pytest.mark.parametrize("context", ["Pinned", ""])
def test_a_post_with_another_context_line_is_kept(scrape: Scrape, context: str) -> None:
    assert texts(scrape([post(context=context)])) == ["Bill passes"]


def test_the_first_text_time_link_and_like_count_of_a_post_that_quotes_another(scrape: Scrape) -> None:
    whole, quoted = post(), post("Quoted", "2026-12-26T09:00:00.000Z", href="/bob/status/9", likes="99 Likes")
    for selector in (TEXT, TIME, LINK, LIKE):
        whole.inside[selector] += quoted.inside[selector]
    assert scrape([whole]) == scrape([post()])


@pytest.mark.parametrize("empty", [
    changed(TEXT, [], OLD), post(" \n ", OLD), post(at=None), post(at="")],
    ids=["no text, old", "blank text, old", "no datetime", "empty datetime"])
def test_a_post_without_text_or_time_is_skipped_and_doesnt_end_the_scrolling(scrape: Scrape, empty: Element) -> None:
    assert texts(scrape([empty, post("Next")], [post("Below", "2026-12-26T10:00:00.000Z")])) == ["Next", "Below"]


def test_a_text_and_time_seen_before_is_kept_once_per_account(scrape: Scrape) -> None:
    later = "2026-12-27T11:00:00.000Z"
    screens = [post(), post(likes="6 Likes"), post(at=later)], [post(), post("Other words")]
    for _ in range(2):      # a second account starts afresh
        assert [(p["text"], p["timestamp"], p["likes"]) for p in scrape(*screens)] == [
            ("Bill passes", later, 5), ("Bill passes", "2026-12-27T10:00:00.000Z", 5),
            ("Other words", "2026-12-27T10:00:00.000Z", 5)]


def test_a_post_at_the_cutoff_is_kept_and_an_older_one_dropped(scrape: Scrape) -> None:
    at_the_cutoff, a_second_older = "2026-12-23T12:00:00.000Z", "2026-12-23T11:59:59.000Z"
    below = [post("Below")]
    assert texts(scrape([post("On it", at_the_cutoff)], below)) == ["Below", "On it"]
    assert texts(scrape([post("Too old", a_second_older)], below)) == []


@pytest.mark.parametrize("order", [(0, 1), (1, 0)])
def test_one_old_post_on_the_screen_ends_the_scrolling(scrape: Scrape, order: tuple[int, int]) -> None:
    """Also an old pinned post above new ones: the rest of its screen is read, and nothing below it."""
    screen = [post("Old", OLD, context="Pinned"), post("New")]
    assert texts(scrape([screen[i] for i in order], [post("Below")])) == ["New"]


@pytest.mark.parametrize(("href", "url"), [
    ("/ana/status/7", "https://x.com/ana/status/7"), ("https://x.com/ana/status/7", "https://x.com/ana/status/7"),
    ("ana/status/7", "ana/status/7"), ("", ""), (None, "")])
def test_the_link(scrape: Scrape, href: str | None, url: str) -> None:
    assert [p["url"] for p in scrape([post(href=href)])] == [url]


@pytest.mark.parametrize(("whole", "likes"), [
    (post(likes="12.5K Likes. Like"), 12_500), (post(likes=None), 0), (changed(LIKE, []), 0)],
    ids=["a count", "a button with no label", "no button"])
def test_the_likes(scrape: Scrape, whole: Element, likes: int) -> None:
    assert [p["likes"] for p in scrape([whole])] == [likes]


@pytest.mark.parametrize("broken", [
    None, changed(CONTEXT, [Element("Pinned"), Element("Pinned")]), changed(TEXT, [None]), changed(TIME, []),
    post(at="yesterday"), changed(LINK, []), changed(LIKE, [None]), post(likes="Like. 5 Likes")],
    ids=["the post is gone", "two context lines", "text gone", "no time", "not a date", "no link", "like button gone",
         "a like label parse_count fails on"])
def test_a_post_that_fails_anywhere_is_skipped_and_the_rest_read(scrape: Scrape, broken: Element | None) -> None:
    first, last = post("First", "2026-12-27T12:00:00.000Z"), post("Last", "2026-12-27T08:00:00.000Z")
    below = post("Below", "2026-12-27T07:00:00.000Z")
    assert texts(scrape([first, broken, last], [below])) == ["First", "Last", "Below"]


def test_a_post_that_failed_is_kept_when_a_later_screen_shows_it_whole(scrape: Scrape) -> None:
    broken = post("Slow post")
    broken.inside[LIKE] = [None]
    assert texts(scrape([broken], [post("Slow post")])) == ["Slow post"]


def test_a_time_without_a_zone_skips_the_post_after_a_whole_one(scrape: Scrape) -> None:
    no_zone = post("No zone", "2026-12-27T10:00:00")
    assert texts(scrape([post("First"), no_zone, post("Last", "2026-12-27T09:00:00.000Z")])) == ["First", "Last"]


def test_a_time_without_a_zone_on_the_first_post_fails_the_account_at_the_end_of_that_screen(desk: Desk) -> None:
    script = desk.load()
    page = Page({ANA: [[post("No zone", "2026-12-27T10:00:00"), post("Last")], [post("Below")]]})
    with pytest.raises(TypeError, match="offset-naive and offset-aware"):
        script.scrape_account(page, "ana")
    assert page.journal[-1] == "post 1 time.first.get_attribute(datetime)"


def test_the_posts_are_sorted_newest_first_by_the_times_text(scrape: Scrape) -> None:
    kept = scrape([post("Nine in New York, two in London", "2026-12-27T09:00:00-05:00"), post("Seven", "2026-12-27T07:00:00Z"),
                   post("Ten in London", "2026-12-27T10:00:00Z"), post("Ten too", "2026-12-27T10:00:00Z")])
    assert texts(kept) == ["Ten in London", "Ten too", "Nine in New York, two in London", "Seven"]


# ---------------------------------------------------------------- the whole run


WRITTEN = """{
  "fetched_at": "2026-12-28T09:30:15.250000+00:00",
  "days": 3,
  "accounts": [
    {
      "handle": "ana",
      "note": "Café lobbyist",
      "posts": [
        {
          "text": "Señate \\"votes\\" \U0001f680",
          "timestamp": "2026-12-27T10:00:00.000Z",
          "likes": 5,
          "url": "https://x.com/ana/status/1"
        }
      ],
      "error": null
    },
    {
      "handle": "zoe",
      "posts": [],
      "error": "ERROR_200"
    },
    {
      "handle": "bob",
      "posts": [],
      "error": null
    }
  ]
}"""


def test_a_run_over_three_accounts(desk: Desk) -> None:
    journal: list[str] = []
    error = "é" + "x" * 249
    page = Page({ANA: [[post('Señate "votes" \U0001f680')]], "https://x.com/zoe": RuntimeError(error), "https://x.com/bob": []},
                journal)
    desk.run_main([{"handle": "ana", "note": "Café lobbyist"}, {"handle": "zoe"}, {"handle": "bob"}],
                  Browser(journal, [page, Page({}, journal)]), "--days", "3")
    assert desk.out.read_bytes() == WRITTEN.replace("ERROR_200", error[:200]).replace("\n", os.linesep).encode("utf-8")
    assert desk.printed() == (
        "--- @ana ---\n    1 post(s) in last 3 days\n"
        f"--- @zoe ---\n    ERROR: {error}\n"
        "--- @bob ---\n    0 post(s) in last 3 days\n"
        f"\nSaved {desk.out}\nNow re-run: python build_dashboard.py to refresh the dashboard.\n")
    assert [journal[0], *journal[-2:]] == ["Playwright starts", "ctx.close()", "Playwright stops"]
    assert [call for call in journal if call.startswith(("page.goto", "ctx."))] == [
        f"page.goto(https://x.com/{handle}, timeout=30000, wait_until='domcontentloaded')" for handle in ("ana", "zoe", "bob")
    ] + ["ctx.close()"]


def test_the_chrome_it_opens_and_a_new_tab_when_it_has_none(desk: Desk) -> None:
    journal: list[str] = []
    browser = Browser(journal, [], Page({ANA: []}, journal))
    desk.run_main([{"handle": "ana"}], browser)
    assert browser.launched == [{
        "user_data_dir": r"C:\Users\mnede\AppData\Local\Google\Chrome\xbot-profile",
        "channel": "chrome",
        "headless": False,
        "slow_mo": 50,
        "args": ["--disable-blink-features=AutomationControlled"],
        "ignore_default_args": ["--enable-automation"],
    }]
    assert journal[:3] == [
        "Playwright starts", "ctx.new_page()", "page.goto(https://x.com/ana, timeout=30000, wait_until='domcontentloaded')"]


@pytest.mark.parametrize(("accounts", "error"), [([{"handle": "ana"}], KeyboardInterrupt), ([{"note": "no handle"}], KeyError)])
def test_a_run_that_is_stopped_closes_chrome_and_writes_nothing(desk: Desk, accounts: list[dict[str, str]],
                                                               error: type[BaseException]) -> None:
    journal: list[str] = []
    with pytest.raises(error):
        desk.run_main(accounts, Browser(journal, [Page({ANA: KeyboardInterrupt()}, journal)]))
    assert journal[-2:] == ["ctx.close()", "Playwright stops"]
    assert not desk.out.exists()
