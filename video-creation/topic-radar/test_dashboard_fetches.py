"""What the dashboard build asks for and what it makes of a bad answer: every address with its headers, every yt-dlp
command as a list, the date look-up with its stop, and each way a source can fail (order D3-1, ticket T21, 2026-12-24).

Everything runs in radar_testbed.py's made-up outside: nothing is fetched, no process starts, the folder's own files are
never written.

Run: python -m pytest -q -p no:cacheprovider video-creation/topic-radar/test_dashboard_fetches.py
"""
import gzip
import json
import urllib.error
from email.message import Message
from pathlib import Path

import pytest

from radar_testbed import CHANNEL, FEED, SEARCH, WATCH, Asked, Radar, Row, Tape, ago, entry, event, feed, rss

BROWSER = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"


@pytest.fixture
def radar(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path) -> Radar:
    return Radar(monkeypatch, capsys, tmp_path)


def listing(channel: str) -> list[str]:
    """The command that pages an outlet's uploads."""
    return ["yt-dlp", "--no-update", "--flat-playlist", "--playlist-items", "1:400", "--extractor-args",
            "youtubetab:approximate_date", "--print", "%(id)s\t%(upload_date)s\t%(title)s", CHANNEL + channel + "/videos"]


def look_up(video: str) -> list[str]:
    """The command that asks for one video's upload date."""
    return ["yt-dlp", "--no-update", "--skip-download", "--print", "%(upload_date)s", WATCH + video]


def refused(code: int) -> urllib.error.HTTPError:
    return urllib.error.HTTPError("https://made.up", code, "made up", Message(), None)


# ── the requests ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_requests_as_made(radar: Radar) -> None:
    """A creator's feed is asked with no header of ours; a site and Polymarket see a browser. All wait 60 s at most."""
    radar.creator(feed())
    radar.site(rss())
    radar.config("polymarket.json", {"queries": ["Clarity Act", "R&D/été?", "a-b_c.d!e~f*g'(h)"], "events_per_query": 3})
    searches = [SEARCH + "Clarity%20Act", SEARCH + "R%26D%2F%C3%A9t%C3%A9%3F", SEARCH + "a-b_c.d!e~f*g'(h)"]
    for url in searches:
        radar.answer(url, "{}")
    built = radar.build()
    assert "ERROR" not in built.printed and radar.ran == []
    asked = sorted(radar.asked, key=lambda a: a.url)
    assert asked == sorted([
        Asked(FEED + "UC-Ana", {}, 60),
        Asked("https://wire.test/rss", {"User-agent": BROWSER, "Accept": "application/rss+xml,application/xml,*/*"}, 60),
        *[Asked(url, {"User-agent": BROWSER}, 60) for url in searches]], key=lambda a: a.url)
    assert [a.url for a in radar.asked if a.url.startswith(SEARCH)] == searches     # one after another, in the config's order


@pytest.mark.parametrize(("answer", "error"), [
    (refused(404), "HTTP 404"),
    (refused(429), "HTTP 429"),
    (urllib.error.URLError("no route"), "&lt;urlopen error no route&gt;"),
    (TimeoutError("timed out"), "timed out"),
    (ConnectionResetError("cut\noff"), "cut\noff"),
])
def test_a_request_that_fails_costs_its_own_source_only(radar: Radar, answer: Exception, error: str) -> None:
    radar.creator(answer)
    radar.site(answer)
    radar.search()
    radar.answer(SEARCH + "crypto", answer)
    radar.outlet("clip\t20260914\tBitcoin")
    built = radar.build()
    assert '<div class="feed-error">Feed failed: ' + error + "</div>" in built.tab("creators")
    assert '<div class="feed-error">Chain Wire failed: ' + error + "</div>" in built.tab("articles")
    assert "No articles found" in built.tab("articles")
    assert '<div class="feed-error">Polymarket crypto: ' + error + "</div>" in built.tab("policy")
    assert built.badges() == ["0", "1", "0", "0"]
    plain = str(answer) if "HTTP" not in error else error
    assert "Ana               ERROR: " + plain + "\n" in built.printed
    assert "Chain Wire (site)     ERROR: " + plain + "\n" in built.printed
    assert "Polymarket            0 event(s) ERRORS: crypto: " + plain + "\n" in built.printed


def test_two_failures_of_a_kind_stand_one_after_the_other(radar: Radar) -> None:
    """On the page a line end stands between two outlets or two sites, and nothing between two searches. The printed line
    puts "; " between those."""
    radar.config("outlets.json", [{"name": "TV 1", "channel_id": "UC-1"}, {"name": "TV 2", "channel_id": "UC-2"}])
    radar.config("sites.json", [{"name": "Site 1", "feed": "https://one.test"}, {"name": "Site 2", "feed": "https://two.test"}])
    radar.config("polymarket.json", {"queries": ["bad", "worse"], "events_per_query": 1})
    for channel in ("UC-1", "UC-2"):
        radar.tapes[CHANNEL + channel + "/videos"] = FileNotFoundError("gone")
    for address in ("https://one.test", "https://two.test", SEARCH + "bad", SEARCH + "worse"):
        radar.answer(address, refused(500))
    built = radar.build()
    error = '<div class="feed-error">'
    assert f"{error}TV 1 failed: gone</div>\n{error}TV 2 failed: gone</div><div" in built.tab("news")
    assert f"{error}Site 1 failed: HTTP 500</div>\n{error}Site 2 failed: HTTP 500</div><div" in built.tab("articles")
    assert f"{error}Polymarket bad: HTTP 500</div>{error}Polymarket worse: HTTP 500</div><div" in built.tab("policy")
    assert built.lines()[5] == "Polymarket            0 event(s) ERRORS: bad: HTTP 500; worse: HTTP 500"


# ── answers of the wrong kind ─────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("answer", ["", "<html>Just a moment...</html>", "not xml <<<", '{"events": []}',
                                    gzip.compress(feed(entry("a", "A", ago(1))).encode())])
def test_a_feed_that_is_no_feed_reads_as_an_empty_one(radar: Radar, answer: str | bytes) -> None:
    """A page of HTML, broken XML or a zipped answer (none is asked for) has no entry, and nothing says so."""
    radar.creator(answer)
    radar.site(answer)
    built = radar.build()
    assert "No uploads in the last 5 days" in built.tab("creators")
    assert "No articles found in the last 5 days" in built.tab("articles")
    assert "ERROR" not in built.printed


def test_text_that_isn_t_utf_8_keeps_what_can_be_read(radar: Radar) -> None:
    radar.creator(feed(entry("a", "Caf\u00e9 au lait", ago(1))).encode("latin-1"))
    assert [row.title for row in radar.build().rows("creators")] == ["Caf\ufffd au lait"]


def test_a_byte_order_mark_is_dropped(radar: Radar) -> None:
    """json.loads refuses a text that starts with one. Only the first is dropped."""
    radar.search()
    answer = json.dumps({"events": [event("act")]}).encode("utf-8-sig")
    radar.answer(SEARCH + "crypto", answer)
    assert [card.title for card in radar.build().cards()] == ["Event act"]
    radar.answer(SEARCH + "crypto", b"\xef\xbb\xbf" + answer)
    assert "Polymarket crypto: Unexpected UTF-8 BOM" in radar.build().tab("policy")


@pytest.mark.parametrize(("answer", "error"), [
    ("<html>", "Expecting value: line 1 column 1 (char 0)"),
    (gzip.compress(b"{}"), "Expecting value: line 1 column 1 (char 0)"),
    ("", "Expecting value: line 1 column 1 (char 0)"),
    ("[]", "'list' object has no attribute 'get'"),
    ('{"events": [7]}', "'int' object has no attribute 'get'"),
])
def test_a_search_answer_that_can_t_be_read_is_an_error(radar: Radar, answer: str | bytes, error: str) -> None:
    """The other searches still count."""
    radar.config("polymarket.json", {"queries": ["bad", "good"], "events_per_query": 3})
    radar.answer(SEARCH + "bad", answer)
    radar.answer(SEARCH + "good", json.dumps({"events": [event("act")]}))
    built = radar.build()
    assert built.lines()[1] == "Polymarket            1 event(s) ERRORS: bad: " + error
    assert [card.title for card in built.cards()] == ["Event act"]


@pytest.mark.parametrize("answer", ["{}", '{"events": null}', '{"events": []}'])
def test_a_search_that_finds_nothing_is_no_error(radar: Radar, answer: str) -> None:
    radar.search()
    radar.answer(SEARCH + "crypto", answer)
    built = radar.build()
    assert "No active markets matched" in built.tab("policy") and "ERROR" not in built.printed


# ── yt-dlp ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_yt_dlp_commands_as_lists(radar: Radar) -> None:
    """One command lists the uploads. Only a crypto title without a date is looked up, with one more command each."""
    radar.outlet("dated\t20260914\tBitcoin up", "bare\tNA\tEthereum up", "blank\t\tSolana up", "oil\tNA\tOil up", "", "odd")
    radar.tapes[WATCH + "bare"] = Tape("20260913\n")
    radar.tapes[WATCH + "blank"] = Tape(" 20260912\r\n")
    built = radar.build()
    assert radar.ran == [listing("UC-Money TV"), look_up("bare"), look_up("blank")]
    assert radar.asked == []
    assert [(row.title, row.meta.split("</span> ")[1]) for row in built.rows("news")] == [
        ("Bitcoin up", "today"), ("Ethereum up", "yesterday"), ("Solana up", "~2d ago")]


def test_the_uploads_are_read_line_by_line(radar: Radar) -> None:
    """The title is all that stands after the second tab. A Windows line end is no part of it."""
    radar.outlet("a\t20260914\tBitcoin\tand\tgold\r", "b\t20260914\t\u2028Bitcoin <b>", "\r", "c\t20260914\t", "d\t20260914", "bitcoin")
    built = radar.build()
    today = '<span class="outlet-pill">Money TV</span> today'
    assert built.rows("news") == [
        Row(WATCH + "a", "https://i.ytimg.com/vi/a/mqdefault.jpg", "Bitcoin\tand\tgold", today),
        Row(WATCH + "b", "https://i.ytimg.com/vi/b/mqdefault.jpg", "\u2028Bitcoin &lt;b&gt;", today)]


def test_two_older_clips_in_a_row_stop_the_look_ups(radar: Radar) -> None:
    """The uploads stand newest first. One old clip can be a wrong date; a second right after it ends the outlet. The
    window's first day still counts."""
    radar.outlet("new\t20260914\tBitcoin 1", "old-1\t20260908\tBitcoin 2", "edge\t20260909\tBitcoin 3", "old-2\tNA\tBitcoin 4",
                 "gold\tNA\tGold", "hidden\tNA\tBitcoin 5", "never\tNA\tBitcoin 6", "late\t20260914\tBitcoin 7")
    radar.tapes[WATCH + "old-2"] = Tape("20260801")
    radar.tapes[WATCH + "hidden"] = Tape("NA\n")
    built = radar.build()
    assert [row.title for row in built.rows("news")] == ["Bitcoin 1", "Bitcoin 3"]
    assert radar.ran[1:] == [look_up("old-2"), look_up("hidden")]


@pytest.mark.parametrize("answer", [Tape(""), Tape("NA\n"), Tape("\u3000\n"), Tape("20260908\n")])
def test_a_clip_whose_date_stays_unknown_or_old_is_left_out(radar: Radar, answer: Tape) -> None:
    radar.outlet("mystery\tNA\tBitcoin 1", "new\t20260914\tBitcoin 2")
    radar.tapes[WATCH + "mystery"] = answer
    assert [row.title for row in radar.build().rows("news")] == ["Bitcoin 2"]


def test_the_window_s_first_day_moves_with_days(radar: Radar) -> None:
    lines = ["a\t20260914\tBitcoin 1", "b\t20260913\tBitcoin 2", "c\t20260911\tBitcoin 3"]
    radar.outlet(*lines)
    assert [row.title for row in radar.build("--days", "1").rows("news")] == ["Bitcoin 1", "Bitcoin 2"]
    assert [row.title for row in radar.build("--days", "2.5").rows("news")] == ["Bitcoin 1", "Bitcoin 2"]
    assert [row.title for row in radar.build("--days", "3").rows("news")] == ["Bitcoin 1", "Bitcoin 2", "Bitcoin 3"]


def test_a_yt_dlp_that_fails_after_printing_keeps_what_it_printed(radar: Radar) -> None:
    radar.outlet()
    radar.tapes[CHANNEL + "UC-Money TV/videos"] = Tape(b"a\t20260914\tBitcoin caf\xe9\n", 1, "ERROR: one video is private")
    built = radar.build()
    assert [row.title for row in built.rows("news")] == ["Bitcoin caf\ufffd"]
    assert "ERROR" not in built.printed


def test_a_yt_dlp_that_fails_with_nothing_printed_is_the_outlet_s_error(radar: Radar) -> None:
    """The error is the command, cut at 200 letters. yt-dlp's own words stand on a second line: past the cut here, and left
    out of a shorter error too (the two tests below)."""
    radar.outlet()
    radar.tapes[CHANNEL + "UC-Money TV/videos"] = Tape("", 1, "ERROR: sign in")
    built = radar.build()
    error = ("Command failed: " + " ".join(listing("UC-Money TV")))[:200]
    assert error.endswith("https://www.youtube.com/channel/UC-Money")
    assert built.lines()[1] == ("Money TV (news)       ERROR: " + error)
    assert '<div class="feed-error">Money TV failed: ' + error + "</div>" in built.tab("news")
    assert "No crypto clips found in the last 5 days" in built.tab("news")


def test_a_look_up_that_fails_costs_the_outlet_its_clips(radar: Radar) -> None:
    radar.outlet("new\t20260914\tBitcoin 1", "bare\tNA\tBitcoin 2")
    radar.tapes[WATCH + "bare"] = Tape("", 1, "ERROR: private")
    built = radar.build()
    assert built.rows("news") == []
    assert built.lines()[1:3] == ["Money TV (news)       ERROR: Command failed: " + " ".join(look_up("bare")),
                                  "Polymarket            0 event(s)"]


def test_a_missing_yt_dlp_is_the_outlet_s_error(radar: Radar) -> None:
    radar.outlet()
    radar.tapes[CHANNEL + "UC-Money TV/videos"] = FileNotFoundError("no such file\non this machine")
    assert radar.build().lines()[1:3] == ["Money TV (news)       ERROR: no such file", "Polymarket            0 event(s)"]


# ── which titles are crypto ───────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("title", [
    "Crypto", "BTC", "an ETH fund", "ether", "Cryptocurrencies", "stablecoins", "blockchain", "Binance", "Kraken", "XRP", "Ripple",
    "Kaspa", "dogecoin", "altcoins", "digital asset", "Digital Assets", "Tether", "USDC", "usdt", "Saylor", "MicroStrategy", "Satoshi",
    "web3", "tokenized stocks", "the GENIUS Act", "DeFi", "memecoin", "meme coins", "(bitcoin)", "bitcoin\u00e9"])
def test_a_crypto_title_is_a_clip(radar: Radar, title: str) -> None:
    radar.outlet("a\t20260914\t" + title)
    assert [row.title for row in radar.build().rows("news")] == [title]


@pytest.mark.parametrize("title", [
    "ethics", "Ethernet", "bitcoins", "altcoi", "defied", "digital  assets", "tokens", "\u212araken", "Ripples", "a_btc"])
def test_any_other_title_is_not(radar: Radar, title: str) -> None:
    radar.outlet("a\t20260914\t" + title)
    assert radar.build().rows("news") == []
