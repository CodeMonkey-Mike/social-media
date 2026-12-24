"""radar_testbed.py: runs one whole Topic Radar build on a made-up outside and hands back what it made (order D3-1,
ticket T21, 2026-12-24).

For the tests of this folder only. `Radar.build()` calls build_dashboard.main() itself, with the command line set, the
folder's config files made up in a temp folder (DIR), the clock given (time.time_ns), and the two ways out replaced
where Python keeps them: urllib.request.urlopen and subprocess.run. An address or a yt-dlp page the case gave no
answer to fails the build's test: the script would only have written "Feed failed" on the page.

Nothing here depends on the machine's time zone. The clock is a wall time (13:05 on Monday 14 September 2026, wherever
the machine is), `ago` counts back from it, and a clip's day is a day of the same wall calendar.

Importing build_dashboard is safe under pytest: its one top-level action sets sys.stdout to UTF-8, and sys.stdout is
pytest's own capture file there, which is UTF-8 already.
"""
import io
import json
import re
import subprocess
import sys
import time
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

import build_dashboard

WALL_CLOCK = datetime(2026, 9, 14, 13, 5)       # no zone on purpose: this machine's own wall time
WATCH = "https://www.youtube.com/watch?v="
FEED = "https://www.youtube.com/feeds/videos.xml?channel_id="
CHANNEL = "https://www.youtube.com/channel/"
SEARCH = "https://gamma-api.polymarket.com/public-search?q="

# The folder before anything is added to it: no source, no video-ideas.json and no X cache.
EMPTY_CONFIG: dict[str, object] = {
    "creators.json": [], "outlets.json": [], "sites.json": [], "x-accounts.json": [],
    "polymarket.json": {"queries": [], "events_per_query": 3},
}

ROW = re.compile(
    r'<a class="video-row" href="([^"]*)" target="_blank" rel="noopener">'
    r'(?:<img class="video-thumb" src="([^"]*)" loading="lazy" alt="">|<div class="video-thumb thumb-ph">&#128240;</div>)?'
    r'<div class="video-info"><div class="video-title(?: xpost)?">(.*?)</div><div class="video-meta">(.*?)</div></div></a>',
    re.DOTALL)
CARD = re.compile(
    r'<a class="odds-card" href="([^"]*)" target="_blank" rel="noopener"><div class="odds-title">(.*?)</div>(.*?)'
    r'<div class="video-meta">(.*?)</div></a>', re.DOTALL)
ODDS = re.compile(r'<div class="odds-row"><span class="odds-label">(.*?)</span><span class="odds-pct">(.*?)</span></div>')


@dataclass(frozen=True)
class Row:
    """One video, article or X post on the page."""
    href: str
    thumb: str              # "" when the row has no picture
    title: str
    meta: str


@dataclass(frozen=True)
class Card:
    """One Polymarket event on the page."""
    href: str
    title: str
    odds: list[tuple[str, str]]     # each market's (label, "62% Yes")
    meta: str


@dataclass(frozen=True)
class Asked:
    """One GET as the script made it."""
    url: str
    headers: dict[str, str]
    timeout: float


@dataclass(frozen=True)
class Tape:
    """What a made-up yt-dlp prints for one page."""
    out: str | bytes = ""
    code: int = 0
    err: str = ""


@dataclass(frozen=True)
class Built:
    """What one build wrote and printed."""
    page: str
    articles: str
    printed: str

    def tab(self, name: str) -> str:
        """The HTML inside one of the four tabs: creators, news, articles or policy."""
        after = self.page.split(f'id="tab-{name}">\n', 1)[1]
        return after.split("\n  </div>\n", 1)[0]

    def rows(self, name: str) -> list[Row]:
        return [Row(*found) for found in ROW.findall(self.tab(name))]

    def cards(self) -> list[Card]:
        return [Card(href, title, ODDS.findall(odds), meta) for href, title, odds, meta in CARD.findall(self.tab("policy"))]

    def badges(self) -> list[str]:
        """The four numbers on the tab buttons, in the order they stand."""
        return re.findall(r'data-tab="\w+">[^<]* <span class="badge">(.*?)</span></button>', self.page)

    def lines(self) -> list[str]:
        return self.printed.splitlines()


class Radar:
    """The made-up outside: fill in the config, the answers and the tapes, then build."""

    def __init__(self, patch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], folder: Path) -> None:
        self.patch, self.capsys, self.folder = patch, capsys, folder
        self.answers: dict[str, bytes | Exception] = {}     # by address
        self.tapes: dict[str, Tape | Exception] = {}        # by the YouTube address yt-dlp is given
        self.asked: list[Asked] = []
        self.ran: list[list[str]] = []
        self.strays: list[str] = []                         # what the case gave no answer to
        self.hold: Callable[[str], None] = lambda address: None     # called with an address before it answers
        patch.setattr(build_dashboard, "DIR", folder)
        patch.setattr(urllib.request, "urlopen", self._urlopen)
        patch.setattr(subprocess, "run", self._run)
        self.clock(WALL_CLOCK)
        for name, value in EMPTY_CONFIG.items():
            self.config(name, value)

    def clock(self, moment: datetime) -> None:
        """Set the clock to a moment, a hair before its next millisecond."""
        ns = int(moment.timestamp() * 1000) * 1_000_000 + 999_999
        self.patch.setattr(time, "time_ns", lambda: ns)

    def config(self, name: str, value: object) -> None:
        (self.folder / name).write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")

    def creator(self, answer: str | bytes | Exception, name: str = "Ana") -> None:
        """One watched creator, whose feed answers this."""
        self.config("creators.json", [{"name": name, "channel_id": "UC-" + name}])
        self.answer(FEED + "UC-" + name, answer)

    def outlet(self, *lines: str, name: str = "Money TV") -> None:
        """One news outlet, whose upload list prints these lines."""
        self.config("outlets.json", [{"name": name, "channel_id": "UC-" + name}])
        self.tapes[CHANNEL + "UC-" + name + "/videos"] = Tape("\n".join(lines) + "\n")

    def site(self, answer: str | bytes | Exception, name: str = "Chain Wire") -> None:
        """One article site, whose feed answers this."""
        self.config("sites.json", [{"name": name, "feed": "https://wire.test/rss"}])
        self.answer("https://wire.test/rss", answer)

    def search(self, *events: object, query: str = "crypto", per_query: int = 3) -> None:
        """One Polymarket search, which finds these events."""
        self.config("polymarket.json", {"queries": [query], "events_per_query": per_query})
        self.answer(SEARCH + query, json.dumps({"events": events}))

    def answer(self, url: str, answer: str | bytes | Exception) -> None:
        self.answers[url] = answer.encode("utf-8") if isinstance(answer, str) else answer

    def build(self, *args: str) -> Built:
        """One run of the script with this command line."""
        self.patch.setattr(sys, "argv", ["build_dashboard.py", *args])
        build_dashboard.main()
        assert self.strays == []
        return Built(self.written("dashboard.html"), self.written("articles.json"), self.capsys.readouterr().out)

    def written(self, name: str) -> str:
        """A file the build wrote, its line ends as they are."""
        return (self.folder / name).read_bytes().decode("utf-8")

    def _urlopen(self, req: urllib.request.Request, timeout: float) -> io.BytesIO:
        self.asked.append(Asked(req.full_url, dict(req.header_items()), timeout))
        self.hold(req.full_url)
        assert req.get_method() == "GET"
        answer = self.answers.get(req.full_url)
        if answer is None:
            self.strays.append(req.full_url)
            raise AssertionError("no answer made up for " + req.full_url)
        if isinstance(answer, Exception):
            raise answer
        return io.BytesIO(answer)

    def _run(self, args: list[str], *, capture_output: bool, creationflags: int) -> subprocess.CompletedProcess[bytes]:
        self.ran.append(args)
        self.hold(args[-1])
        tape = self.tapes.get(args[-1])
        # A console window that pops up for every clip would cover Mike's screen.
        if tape is None or not capture_output or creationflags != getattr(subprocess, "CREATE_NO_WINDOW", 0):
            self.strays.append(" ".join(args))
            raise AssertionError("no tape made up for " + " ".join(args))
        if isinstance(tape, Exception):
            raise tape
        out = tape.out.encode("utf-8") if isinstance(tape.out, str) else tape.out
        return subprocess.CompletedProcess(args, tape.code, stdout=out, stderr=tape.err.encode("utf-8"))


def ago(hours: float, since: datetime = WALL_CLOCK) -> str:
    """The moment this many hours before the clock, as YouTube and X write it: UTC, with its offset."""
    return (since.astimezone(timezone.utc) - timedelta(hours=hours)).isoformat()


def entry(video: str, title: str, published: str, views: str = "", thumb: str = "") -> str:
    """One upload in a YouTube feed, its fields as YouTube writes them."""
    return (f" <entry>\n  <id>yt:video:{video}</id>\n  <yt:videoId>{video}</yt:videoId>\n  <title>{title}</title>\n"
            f"  <published>{published}</published>\n  <updated>2026-09-14T00:00:00+00:00</updated>\n  <media:group>\n"
            f"   <media:title>not this title</media:title>\n"
            + (f'   <media:thumbnail url="{thumb}" width="480" height="360"/>\n' if thumb else "")
            + (f'   <media:community><media:statistics views="{views}"/></media:community>\n' if views else "")
            + "  </media:group>\n </entry>\n")


def feed(*entries: str) -> str:
    """A YouTube channel feed. The channel's own title and date stand before its entries."""
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">\n <title>The channel</title>\n'
            " <published>2026-09-14T00:00:00+00:00</published>\n" + "".join(entries) + "</feed>\n")


def item(title: str, link: str, date: str, more: str = "") -> str:
    """One article in an RSS feed."""
    return f"<item><title>{title}</title><link>{link}</link><pubDate>{date}</pubDate>{more}</item>\n"


def rss(*items: str) -> str:
    """An RSS feed. The channel's own title, link and date stand before its items."""
    return ('<?xml version="1.0"?><rss version="2.0"><channel><title>The site</title><link>https://wire.test</link>'
            "<pubDate>Mon, 14 Sep 2026 00:00:00 GMT</pubDate>\n" + "".join(items) + "</channel></rss>")


def market(label: str, prices: object, traded: object = 0, **more: object) -> dict[str, object]:
    """One open market of a Polymarket event. `more` adds fields or replaces them."""
    return {"groupItemTitle": label, "active": True, "closed": False, "outcomes": '["Yes", "No"]', "outcomePrices": prices,
            "volumeNum": traded, **more}


def event(eid: str, *markets: object, **more: object) -> dict[str, object]:
    """One live Polymarket event. `more` adds fields or replaces them."""
    return {"id": eid, "title": "Event " + eid, "slug": "event-" + eid, "active": True, "closed": False, "archived": False,
            "volume": 0, "volume24hr": 0, "endDate": "2026-12-31T00:00:00Z", "markets": markets, **more}
