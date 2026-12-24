"""The numbers, ages and dates on the dashboard, which follow JavaScript's rules on purpose, and the --days option
(order D3-1, ticket T21, 2026-12-24).

The page was ported from a JavaScript builder and proved the same byte for byte, so a half rounds up, not to the even
digit, September is "Sept" and a date with no time is UTC. Each case puts one value into a whole build and reads the page.
Everything runs in radar_testbed.py's made-up outside: nothing is fetched, no process starts, the folder's own files are
never written. No case depends on the machine's time zone.

Run: python -m pytest -q -p no:cacheprovider video-creation/topic-radar/test_dashboard_js_rules.py
"""
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from radar_testbed import WALL_CLOCK, Radar, ago, entry, event, feed, item, market, rss

NAN, INFINITY = float("nan"), float("inf")


@pytest.fixture
def radar(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path) -> Radar:
    return Radar(monkeypatch, capsys, tmp_path)


def x_post(radar: Radar, **post: object) -> None:
    """An X cache with one post of an hour ago."""
    radar.config("x-policy.json", {"fetched_at": ago(1), "accounts": [
        {"handle": "a", "posts": [{"text": "A post", "timestamp": ago(1), "likes": 0, "url": "", **post}]}]})


# ── numbers ───────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("views", "shown"), [
    ("1", "1"), ("999", "999"), ("1000", "1K"), ("1049", "1K"),
    ("1050", "1.1K"),       # 1.05 is a hair above the half as a binary number, and 1.15 a hair below
    ("1150", "1.1K"),
    ("1250", "1.3K"),       # exactly a half: up, where Python's own format gives 1.2
    ("2450", "2.5K"), ("12345", "12.3K"), ("10000", "10K"), ("999949", "999.9K"),
    ("999950", "1000K"),    # not "1M"
    ("1000000", "1M"), ("1250000", "1.3M"), ("2500000", "2.5M"), ("1234567890", "1234.6M"),
])
def test_views(radar: Radar, views: str, shown: str) -> None:
    radar.creator(feed(entry("a", "A", ago(1), views)))
    assert [row.meta for row in radar.build().rows("creators")] == ["1h ago &middot; " + shown + " views"]


@pytest.mark.parametrize(("likes", "shown"), [
    (-5, "-5"), (-1250, "-1250"), (12.0, "12"), (12.5, "12.5"), (1234.5, "1.2K"), (1250.0, "1.3K"), (True, "true"), (NAN, "NaN")])
def test_likes_a_hand_edit_can_leave_in_the_cache(radar: Radar, likes: float, shown: str) -> None:
    x_post(radar, likes=likes)
    assert [row.meta for row in radar.build().rows("policy")] == ["1h ago &middot; " + shown + " likes"]


@pytest.mark.parametrize(("volume", "shown"), [
    (0, "$0K"), (499, "$0K"), (500, "$1K"), (1500, "$2K"), (2500, "$3K"), (999499, "$999K"), (999500, "$1000K"), (1000000, "$1.0M"),
    (1050000, "$1.1M"), (1250000, "$1.3M"), (2500000, "$2.5M"), (12345678.9, "$12.3M"),
    (-1500, "$-1K"), (-2500, "$-2K"), (-1501, "$-2K"),                              # a half goes up, toward 0
    ("2500000", "$2.5M"), (" 1500 ", "$2K"), ("1.5e6", "$1.5M"), ("$5", "$0K"), ("", "$0K"), (None, "$0K"), (True, "$0K"),
    (False, "$0K"), ("NaN", "$0K"), (NAN, "$0K"),
])
def test_a_volume(radar: Radar, volume: object, shown: str) -> None:
    radar.search(event("a", volume=volume))
    assert [card.meta for card in radar.build().cards()] == [shown + ' volume &middot; matched "crypto"']


@pytest.mark.parametrize(("price", "shown"), [
    ('"0.62"', "62%"), ("0.62", "62%"), ('"1"', "100%"), ('"0"', "0%"), ('"0.004"', "0%"), ('"0.005"', "1%"),
    ('"0.125"', "13%"), ('"0.375"', "38%"), ('"0.145"', "14%"),                     # 0.145 * 100 is a hair below the half
    ('"-0.125"', "-12%"), ('"-0.126"', "-13%"), ('"-0.004"', "0%"),
    ('"n/a"', "NaN%"), ("NaN", "NaN%"), ('""', "0%"), ("null", "0%"), ("true", "100%"), ("false", "0%"), ('" 0.4 "', "40%"), ("[]", "NaN%"),
])
def test_a_price(radar: Radar, price: str, shown: str) -> None:
    radar.search(event("a", market("A", "[" + price + ', "0.5"]')))
    assert [card.odds for card in radar.build().cards()] == [[("A", shown + " Yes")]]


@pytest.mark.parametrize("price", ['"Infinity"', "1e999"])
def test_an_endless_price_costs_the_search(radar: Radar, price: str) -> None:
    """As it is today. JavaScript would have shown "Infinity%"."""
    radar.search(event("a", market("A", "[" + price + "]")))
    assert "Polymarket crypto: cannot convert float infinity to integer" in radar.build().tab("policy")


@pytest.mark.parametrize(("title", "shown"), [
    (None, "undefined"), (True, "true"), (False, "false"), (12, "12"), (12.0, "12"), (-3.0, "-3"), (1.5, "1.5"), (NAN, "NaN"), ("", ""),
    ("a & b <c> \"d\" 'e'", "a &amp; b &lt;c&gt; &quot;d&quot; &#39;e&#39;"), ("&amp;", "&amp;amp;")])
def test_a_value_that_is_no_text(radar: Radar, title: object, shown: str) -> None:
    radar.search(event("a", title=title))
    assert [card.title for card in radar.build().cards()] == [shown]


# ── ages and days ─────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("hours", "shown"), [
    (0, "just now"), (-30, "just now"), (0.49, "just now"), (0.5, "1h ago"), (1.49, "1h ago"), (1.5, "2h ago"), (2.5, "3h ago"),
    (23.4, "23h ago"), (23.5, "1d 0h ago"), (47.4, "1d 23h ago"), (47.5, "2d 0h ago"), (100, "4d 4h ago")])
def test_an_age(radar: Radar, hours: float, shown: str) -> None:
    radar.creator(feed(entry("a", "A", ago(hours))))
    assert [row.meta for row in radar.build().rows("creators")] == [shown]


@pytest.mark.parametrize(("day", "shown"), [
    ("20260915", "today"), ("20260914", "today"), ("20260913", "yesterday"), ("20260912", "~2d ago"), ("20260831", "~14d ago")])
def test_a_clip_s_day(radar: Radar, day: str, shown: str) -> None:
    radar.outlet("a\t" + day + "\tBitcoin")
    assert [row.meta for row in radar.build("--days", "20").rows("news")] == ['<span class="outlet-pill">Money TV</span> ' + shown]


@pytest.mark.parametrize(("clock", "shown"), [
    (datetime(2026, 1, 5, 0, 0), "Mon 5 Jan, 00:00"), (datetime(2026, 2, 3, 9, 7), "Tue 3 Feb, 09:07"),
    (datetime(2026, 3, 4, 23, 59, 59), "Wed 4 Mar, 23:59"), (datetime(2026, 4, 9, 12, 0), "Thu 9 Apr, 12:00"),
    (datetime(2026, 5, 15, 13, 5), "Fri 15 May, 13:05"), (datetime(2026, 6, 20, 13, 5), "Sat 20 Jun, 13:05"),
    (datetime(2026, 7, 26, 13, 5), "Sun 26 Jul, 13:05"), (datetime(2026, 8, 31, 13, 5), "Mon 31 Aug, 13:05"),
    (datetime(2026, 9, 1, 13, 5), "Tue 1 Sept, 13:05"), (datetime(2026, 10, 7, 13, 5), "Wed 7 Oct, 13:05"),
    (datetime(2026, 11, 12, 13, 5), "Thu 12 Nov, 13:05"), (datetime(2026, 12, 25, 13, 5), "Fri 25 Dec, 13:05")])
def test_when_the_page_was_generated(radar: Radar, clock: datetime, shown: str) -> None:
    radar.clock(clock)
    assert " &middot; generated " + shown + " &middot; re-run" in radar.build().page


# ── dates ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
NOON_UTC = datetime(2026, 9, 14, 12, 0, tzinfo=timezone.utc)


@pytest.mark.parametrize(("date", "shown"), [
    ("2026-09-14T09:00:00Z", "3h ago"), ("2026-09-14T09:00:00+00:00", "3h ago"), ("2026-09-14T09:00:00.123Z", "3h ago"),
    ("2026-09-14T09:00:00-02:30", "1h ago"), ("2026-09-14 05:00+03:00", "10h ago"),
    ("2026-09-14", "12h ago"), ("2026-09-12", "2d 12h ago"),                        # no time: midnight UTC
    ("Mon, 14 Sep 2026 09:00:00 GMT", "3h ago"), ("Mon, 14 Sep 2026 09:00:00 +0000", "3h ago"),
    ("Mon, 14 Sep 2026 03:00:00 -0400", "5h ago"), ("Mon, 14 Sep 2026 03:00:00 EST", "4h ago"), ("14 Sep 2026 09:00 GMT", "3h ago"),
    ("\ufeff\u3000 2026-09-14T09:00:00Z\u2028\n", "3h ago")])
def test_a_date_javascript_accepts(radar: Radar, date: str, shown: str) -> None:
    radar.clock(NOON_UTC)
    radar.site(rss(item("A", "https://wire.test/a", date)))
    assert [row.meta.split("</span> ")[1] for row in radar.build().rows("articles")] == [shown]


@pytest.mark.parametrize("date", ["2026-09-14T09:05:00", "2026-09-14T09:05", "2026-09-14 09:05:00.5", "Mon, 14 Sep 2026 09:05:00 -0000"])
def test_a_time_without_an_offset_is_this_machine_s(radar: Radar, date: str) -> None:
    radar.site(rss(item("A", "https://wire.test/a", date)))
    assert [row.meta.split("</span> ")[1] for row in radar.build().rows("articles")] == ["4h ago"]


@pytest.mark.parametrize("date", [
    "yesterday", "2026-13-01", "2026-09-31", "2026-09-14T25:00:00Z", "Mon, 99 Sep 2026 09:00:00 GMT", "14/09/2026", "1789387200000",
    "\u3000", "\x852026-09-14"])
def test_a_date_javascript_refuses(radar: Radar, date: str) -> None:
    radar.clock(NOON_UTC)
    radar.site(rss(item("A", "https://wire.test/a", date)))
    assert radar.build().rows("articles") == []


def test_the_window_is_counted_in_milliseconds(radar: Radar) -> None:
    """The clock's nanoseconds are cut off, and the moment itself is inside."""
    radar.clock(WALL_CLOCK + timedelta(milliseconds=7))
    edge = WALL_CLOCK.astimezone(timezone.utc) - timedelta(days=5)
    radar.creator(feed(entry("a", "In", (edge + timedelta(milliseconds=7)).isoformat()),
                       entry("b", "Out", (edge + timedelta(milliseconds=6)).isoformat())))
    assert [row.title for row in radar.build().rows("creators")] == ["In"]


# ── --days ────────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("args", "days", "kept"), [
    ([], "5", 4), (["--days", "7"], "7", 5), (["--days", "1"], "1", 1), (["--days", "2.5"], "2.5", 3), (["--days", "0.02"], "0.02", 0),
    (["--days", "3.0"], "3", 3), (["--days", "1e1"], "10", 5), (["--days", "-2"], "-2", 0),
    (["--days", "0"], "5", 4), (["--days"], "5", 4), (["--days", "all"], "5", 4), (["--days", ""], "5", 4), (["--days", "nan"], "5", 4),
    (["--days=7"], "5", 4), (["7"], "5", 4), (["--days", "1", "--days", "7"], "1", 1)])
def test_the_days_option(radar: Radar, args: list[str], days: str, kept: int) -> None:
    """The window it asks for, as the page and the last line name it. Anything that is no number, or 0, means 5."""
    radar.creator(feed(*[entry(str(h), "A", ago(h)) for h in (1, 30, 55, 119, 160)]))
    built = radar.build(*args)
    assert len(built.rows("creators")) == kept
    assert '<span class="generated">last ' + days + " days &middot; " in built.page
    assert "No crypto clips found in the last " + days + " days" in built.tab("news")
    assert "No articles found in the last " + days + " days" in built.tab("articles")
    assert built.lines()[-1].endswith(f"({kept} creator videos, 0 news clips, 0 articles, last {days} days)")


def test_the_days_option_reaches_the_x_posts(radar: Radar) -> None:
    x_post(radar, timestamp=ago(30))
    assert "No posts in the last 1 days" in radar.build("--days", "1").tab("policy")
    assert len(radar.build("--days", "1.5").rows("policy")) == 1


def test_an_endless_window_stops_the_build(radar: Radar) -> None:
    """As it is today: "inf" is a number to Python, but no whole one."""
    with pytest.raises(OverflowError):
        radar.build("--days", "inf")
    assert radar.capsys.readouterr().out == "" and not (radar.folder / "articles.json").exists()
