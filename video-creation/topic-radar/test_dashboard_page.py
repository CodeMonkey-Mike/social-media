"""The whole dashboard, byte for byte: the page, articles.json and every printed line of one rich build and one empty one
(order D3-1, ticket T21, 2026-12-24).

The rich build's page is held in test_dashboard_page.html beside this file: open it to see what the set below makes. It
was written by build_dashboard.py before the script was cut into modules, and read through by hand. Everything runs in
radar_testbed.py's made-up outside: nothing is fetched, no process starts, the folder's own files are never written.

Run: python -m pytest -q -p no:cacheprovider video-creation/topic-radar/test_dashboard_page.py
"""
import json
import threading
import time
import urllib.error
from email.message import Message
from pathlib import Path

import pytest

from radar_testbed import CHANNEL, FEED, SEARCH, WATCH, Radar, Tape, ago, entry, event, feed, item, market, rss

HELD = Path(__file__).with_suffix(".html")
RED = "https://wire.test/red?a=1&b=2"


@pytest.fixture
def radar(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path) -> Radar:
    return Radar(monkeypatch, capsys, tmp_path)


def http_error(url: str, code: int) -> urllib.error.HTTPError:
    return urllib.error.HTTPError(url, code, "made up", Message(), None)


def fill_creators(radar: Radar) -> None:
    """One creator with uploads, one with none in the window, one whose feed fails."""
    radar.config("creators.json", [{"name": "Ana & Co", "channel_id": "UC-ana"}, {"name": "Quiet Coin", "channel_id": "UC-quiet"},
                                   {"name": "Broken Feed", "channel_id": "UC-broken"}])
    radar.answer(FEED + "UC-ana", feed(
        entry("ana-old", "Two days back", ago(50), "999", "https://i.test/ana-old.jpg"),
        entry("ana-new", "Bitcoin &amp; &quot;friends&quot; &lt;live&gt;", ago(3), "1250", "https://i.test/ana-new.jpg?x=1&y=2"),
        entry("ana-gone", "Outside the window", ago(121), "5"),
        entry("ana-dateless", "No date to go by", "soon", "5"),
        entry("ana-now", "<![CDATA[It&#39;s out]]>", ago(0.1))))
    radar.answer(FEED + "UC-quiet", feed(entry("quiet-old", "Long ago", ago(500), "7000")))
    radar.answer(FEED + "UC-broken", http_error(FEED + "UC-broken", 404))


def fill_outlets(radar: Radar) -> None:
    """Two outlets with clips, one of them the same clip, and one whose yt-dlp fails."""
    radar.config("outlets.json", [{"name": "Money TV", "channel_id": "UC-money"}, {"name": "Down <News>", "channel_id": "UC-down"},
                                  {"name": "World Desk", "channel_id": "UC-world"}])
    radar.tapes[CHANNEL + "UC-money/videos"] = Tape(
        "clip-etf\t20260914\tBitcoin ETFs <pull> $1B\nclip-oil\t20260914\tOil slips again\nclip-shared\tNA\tStablecoin bill\tpasses\n"
        "clip-late\t20260908\tEthereum last week\n")
    radar.tapes[WATCH + "clip-shared"] = Tape("20260913\n")
    radar.tapes[CHANNEL + "UC-down/videos"] = Tape("", 1, "ERROR: gone")
    radar.tapes[CHANNEL + "UC-world/videos"] = Tape(
        "clip-coinbase\t20260914\tCoinbase's day\nclip-shared\t20260913\tStablecoin bill passes\nclip-xrp\t20260910\tXRP in court\n")


def fill_sites(radar: Radar) -> None:
    """An RSS site, an Atom site and one that can't be reached. The dates carry no offset, so articles.json, which keeps
    them as they came, is the same in every time zone; "-0000" is how a mail date says it has none."""
    radar.config("sites.json", [{"name": "Chain Wire", "feed": "https://wire.test/rss"},
                                {"name": "Gone Site", "feed": "https://gone.test/rss"},
                                {"name": "Atom Post", "feed": "https://atom.test/feed"}])
    radar.answer("https://wire.test/rss", rss(
        item("Red &amp; <![CDATA[green <b>candles</b>]]>", "https://wire.test/red?a=1&amp;b=2", "Mon, 14 Sep 2026 09:05:00 -0000",
             '<media:content url="https://i.test/red.jpg" medium="image"/>'),
        item("A week old", "https://wire.test/old", "Mon, 07 Sep 2026 09:05:00 -0000"),
        item("Café “quotes”", "https://wire.test/cafe", "2026-09-12T13:05:00")))
    radar.answer("https://gone.test/rss", urllib.error.URLError("no route"))
    radar.answer("https://atom.test/feed", (
        "<feed><title>Atom Post</title><entry><title>Senate votes</title><link rel=\"alternate\" href=\"https://atom.test/votes\"/>"
        "<published>2026-09-14T11:35:00</published></entry><entry><title>Same minute</title>"
        "<link href=\"https://atom.test/same\"/><updated>2026-09-12T13:05:00</updated></entry></feed>"))


def fill_ideas(radar: Radar) -> None:
    """An idea shows under the first row it matches in its own tab, once. The shared clip has two ideas and two rows."""
    radar.config("video-ideas.json", [
        {"tab": "news", "story": "Money & power", "match": ["clip-etf", "clip-coinbase"],
         "titles": ["ETFs RIP (Here's Why)", "The \"second\" one"]},
        {"tab": "news", "story": "First for the bill", "match": ["clip-shared", RED], "titles": ["The Bill PASSES"]},
        {"tab": "news", "story": "Second for the bill", "match": ["clip-shared"], "titles": ["The Bill, Again"]},
        {"tab": "articles", "story": "Candles", "match": [RED, "clip-xrp"], "titles": ["Red Candles", "Green Candles"]},
        {"tab": "news", "story": "Nobody's", "match": ["clip-unknown"], "titles": ["Never shown"]},
        {"story": "No tab", "match": ["clip-xrp"], "titles": ["Never shown"]}])


def fill_policy(radar: Radar) -> None:
    """Two searches that find events, one that fails, and an X cache with every kind of account."""
    radar.config("polymarket.json", {"queries": ["Clarity Act", "crypto", "SEC's \"no\" (100%)"], "events_per_query": 2})
    radar.answer(SEARCH + "Clarity%20Act", json.dumps({"events": [event(
        "act", market("Yes by June", '["0.125", "0.875"]', 10), market("Yes by <July>", '["0.62", "0.38"]', 900.5),
        title="Clarity Act signed & sealed?", volume=1250000)]}))
    radar.answer(SEARCH + "crypto", json.dumps({"events": [
        event("bare", title="No markets yet", volume="2500", volume24hr=1), event("act"),
        event("btc", market("$100k", None), volume24hr=5, volume=999)]}))
    radar.answer(SEARCH + "SEC's%20%22no%22%20(100%25)", http_error("https://gamma-api.polymarket.com", 500))
    radar.config("x-accounts.json", [{"handle": "not_shown_beside_a_cache"}])
    post = "https://x.com/reporter/status/"
    radar.config("x-policy.json", {"fetched_at": ago(3), "accounts": [
        {"handle": "reporter", "note": "Scoops & votes", "posts": [
            {"text": "It's done.\n\n“Signed” <now>", "timestamp": ago(26).replace("+00:00", ".000Z"), "likes": 1383, "url": post + "1"},
            {"text": "Too old", "timestamp": ago(120.1), "likes": 9, "url": post + "2"},
            {"text": "No likes yet", "timestamp": ago(0.2), "likes": 0, "url": post + "3"},
            {"text": "No time", "likes": 3, "url": post + "4"}]},
        {"handle": "locked", "note": "", "posts": [], "error": "TimeoutError: <no posts>"},
        {"handle": "quiet", "posts": []}]})


ARTICLES = """[
  {
    "title": "Senate votes",
    "link": "https://atom.test/votes",
    "pubDate": "2026-09-14T11:35:00",
    "thumb": "",
    "site": "Atom Post"
  },
  {
    "title": "Red & green <b>candles</b>",
    "link": "https://wire.test/red?a=1&b=2",
    "pubDate": "Mon, 14 Sep 2026 09:05:00 -0000",
    "thumb": "https://i.test/red.jpg",
    "site": "Chain Wire"
  },
  {
    "title": "Café “quotes”",
    "link": "https://wire.test/cafe",
    "pubDate": "2026-09-12T13:05:00",
    "thumb": "",
    "site": "Chain Wire"
  },
  {
    "title": "Same minute",
    "link": "https://atom.test/same",
    "pubDate": "2026-09-12T13:05:00",
    "thumb": "",
    "site": "Atom Post"
  }
]"""


def test_a_rich_build_byte_for_byte(radar: Radar) -> None:
    for fill in (fill_creators, fill_outlets, fill_sites, fill_ideas, fill_policy):
        fill(radar)
    built = radar.build()
    assert built.page.split("\n") == HELD.read_text(encoding="utf-8").split("\n")
    assert built.articles == ARTICLES
    assert built.badges() == ["3", "5", "4", "5"]
    assert built.lines() == [
        "Fetching 3 creator feeds, 3 outlet channels (yt-dlp, slow), 3 article feeds...",
        "Ana & Co          3 video(s)",
        "Quiet Coin        0 video(s)",
        "Broken Feed       ERROR: HTTP 404",
        "Money TV (news)       2 crypto clip(s)",
        "Down <News> (news)    ERROR: Command failed: yt-dlp --no-update --flat-playlist --playlist-items 1:400 --extractor-args"
        " youtubetab:approximate_date --print %(id)s\t%(upload_date)s\t%(title)s https://www.youtube.com/channel/UC-down/",
        "World Desk (news)     3 crypto clip(s)",
        "Chain Wire (site)     2 article(s)",
        "Gone Site (site)      ERROR: <urlopen error no route>",
        "Atom Post (site)      2 article(s)",
        "Polymarket            3 event(s) ERRORS: SEC's \"no\" (100%): HTTP 500",
        "X policy cache        fetched " + ago(3),
        "",
        "Wrote " + str(radar.folder / "dashboard.html") + " (3 creator videos, 5 news clips, 4 articles, last 5 days)",
    ]


def test_an_empty_build_byte_for_byte(radar: Radar) -> None:
    """No source, no ideas file, no X cache: the same frame around four empty tabs."""
    radar.config("x-accounts.json", [{"handle": "first"}, {"handle": "R&D"}])
    built = radar.build()
    held = HELD.read_text(encoding="utf-8")
    head = held.split('    <span class="generated">')[0]
    tail = held[held.index("\n  <script>\n"):]
    assert built.page == head + """    \
<span class="generated">last 5 days &middot; generated Mon 14 Sept, 13:05 &middot; re-run build_dashboard.py to refresh</span>
  </header>

  <div class="tabs">
    <button class="tab active" data-tab="creators">Creator Watch List <span class="badge">0</span></button>
    <button class="tab" data-tab="news">News Clips <span class="badge">0</span></button>
    <button class="tab" data-tab="articles">Crypto Sites <span class="badge">0</span></button>
    <button class="tab" data-tab="policy">Policy Radar <span class="badge">0</span></button>
  </div>

  <div class="tab-content active" id="tab-creators">

  </div>

  <div class="tab-content" id="tab-news">
<section class="creator"><div class="no-uploads">No crypto clips found in the last 5 days</div></section>
  </div>

  <div class="tab-content" id="tab-articles">
<section class="creator"><div class="no-uploads">No articles found in the last 5 days</div></section>
  </div>

  <div class="tab-content" id="tab-policy">
<section class="creator"><div class="creator-head"><span class="creator-name">Polymarket odds</span></div>\
<div class="no-uploads">No active markets matched</div></section>\
<section class="creator"><div class="creator-head"><span class="creator-name">X policy reporters</span></div>\
<div class="no-uploads">No X data cached yet. Run <b>python fetch-x-policy.py</b> (needs Chrome free; uses the xbot-profile like x-reply-guy), then rebuild. Watchlist: @first, @R&amp;D</div></section>
  </div>
""" + tail
    assert built.articles == "[]"
    assert built.lines() == [
        "Fetching 0 creator feeds, 0 outlet channels (yt-dlp, slow), 0 article feeds...",
        "Polymarket            0 event(s)",
        "X policy cache        none (run fetch-x-policy.py)",
        "",
        "Wrote " + str(radar.folder / "dashboard.html") + " (0 creator videos, 0 news clips, 0 articles, last 5 days)",
    ]


def test_an_empty_x_cache_reads_as_no_cache(radar: Radar) -> None:
    radar.config("x-policy.json", {})
    built = radar.build()
    assert "No X data cached yet." in built.tab("policy")
    assert "X policy cache        none (run fetch-x-policy.py)" in built.lines()


def test_a_page_that_fails_leaves_the_article_list(radar: Radar) -> None:
    """articles.json is written before the page is rendered, so a broken X cache costs the page only."""
    radar.site(rss(item("Kept", "https://wire.test/kept", "2026-09-14T09:05:00")))
    radar.config("x-policy.json", {"fetched_at": ago(1), "accounts": [
        {"handle": "reporter", "posts": [{"text": "Likes as text", "timestamp": ago(1), "likes": "40", "url": ""}]}]})
    with pytest.raises(TypeError):
        radar.build()
    assert '"title": "Kept"' in radar.written("articles.json")
    assert not (radar.folder / "dashboard.html").exists()
    assert radar.capsys.readouterr().out.count("\n") == 1       # the "Fetching" line, no line per source


def test_a_cache_without_its_stamp_stops_after_the_page(radar: Radar) -> None:
    """As it is today: the page says "at an unknown time" and is written, then the printed line fails on the None."""
    radar.config("x-policy.json", {"fetched_at": None, "accounts": []})
    with pytest.raises(TypeError):
        radar.build()
    assert "X posts fetched at an unknown time" in radar.written("dashboard.html")
    assert radar.capsys.readouterr().out.splitlines()[-1] == "Polymarket            0 event(s)"


def test_results_stand_in_the_config_s_order_whatever_finishes_first(radar: Radar, monkeypatch: pytest.MonkeyPatch) -> None:
    """Every source is asked at the same time (each job waits here until all five have started), and the first creator's
    feed is let through last."""
    radar.config("creators.json", [{"name": "First", "channel_id": "UC-1"}, {"name": "Second", "channel_id": "UC-2"}])
    radar.config("outlets.json", [{"name": "Outlet", "channel_id": "UC-3"}])
    radar.config("sites.json", [{"name": "Site", "feed": "https://wire.test/rss"}])
    radar.config("polymarket.json", {"queries": ["crypto"], "events_per_query": 1})
    radar.answer(FEED + "UC-1", feed(entry("one", "One", ago(1))))
    radar.answer(FEED + "UC-2", feed(entry("two", "Two", ago(1))))
    radar.answer("https://wire.test/rss", rss())
    radar.answer(SEARCH + "crypto", "{}")
    radar.tapes[CHANNEL + "UC-3/videos"] = Tape("")
    everyone, second = threading.Barrier(5, timeout=20), threading.Event()

    def hold(address: str) -> None:
        everyone.wait()
        if address == FEED + "UC-2":
            second.set()
        if address == FEED + "UC-1":
            assert second.wait(20)
            time.sleep(0.05)        # the second feed's job ends first

    radar.hold = hold
    built = radar.build()
    assert [line.split("  ")[0] for line in built.lines()[1:5]] == ["First", "Second", "Outlet (news)", "Site (site)"]
    assert "ERROR" not in built.printed
    assert [row.title for row in built.rows("creators")] == ["One", "Two"]
