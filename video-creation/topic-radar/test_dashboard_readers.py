"""How the dashboard build reads an answer: YouTube's feeds, RSS and Atom sites, their entities, and what of a Polymarket
search counts (order D3-1, ticket T21, 2026-12-24).

Each case feeds one answer to a whole build and looks at the page and at articles.json. Everything runs in
radar_testbed.py's made-up outside: nothing is fetched, no process starts, the folder's own files are never written.

Run: python -m pytest -q -p no:cacheprovider video-creation/topic-radar/test_dashboard_readers.py
"""
import json
from pathlib import Path

import pytest

from radar_testbed import SEARCH, WATCH, Radar, Row, ago, entry, event, feed, item, market, rss

TODAY = "2026-09-14T09:05:00"       # no offset: a wall time of this machine, 4 hours before the clock


@pytest.fixture
def radar(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path) -> Radar:
    return Radar(monkeypatch, capsys, tmp_path)


def articles_of(radar: Radar, answer: str) -> list[dict[str, str]]:
    """What articles.json holds after a build on one site with this feed."""
    radar.site(answer)
    return json.loads(radar.build().articles)


# ── YouTube's feed ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_creator_s_entry_field_by_field(radar: Radar) -> None:
    radar.creator(feed(entry("vid_1-x", "A title", ago(2), "1", "https://i.test/1.jpg")))
    built = radar.build()
    assert built.rows("creators") == [Row(WATCH + "vid_1-x", "https://i.test/1.jpg", "A title", "2h ago &middot; 1 views")]


def test_an_entry_with_a_field_missing(radar: Radar) -> None:
    """Only the date is needed. Whatever else is missing is empty, and no views or 0 views aren't mentioned."""
    when = f"<published>{ago(2)}</published>"
    radar.creator("<title>x</title><entry>" + when + "<entry>" + when + '<title>Zero</title><media:statistics views="0"/>'
                  "<entry><title>No date</title><entry>" + f"<published>\n{ago(2)}</published><title>A date on its own line</title>"
                  "<entry>" + when + "<title>Two\nlines</title><yt:videoId>a\nb</yt:videoId><media:statistics views=\"12k\"/>")
    assert radar.build().rows("creators") == [
        Row(WATCH, "", "", "2h ago"), Row(WATCH, "", "Zero", "2h ago"), Row(WATCH, "", "Two\nlines", "2h ago")]


def test_a_creator_s_videos_stand_newest_first(radar: Radar) -> None:
    """Same minute: the feed's own order. The window's very first moment still counts."""
    radar.creator(feed(entry("a", "Edge", ago(120)), entry("b", "Tie 1", ago(5)), entry("c", "Tie 2", ago(5)),
                       entry("d", "Newest", ago(1)), entry("e", "Just out", ago(120.001)), entry("f", "Ahead of time", ago(-2))))
    assert [row.title for row in radar.build().rows("creators")] == ["Ahead of time", "Newest", "Tie 1", "Tie 2", "Edge"]


@pytest.mark.parametrize(("written", "shown"), [
    ("Tom &amp; Jerry", "Tom &amp; Jerry"),
    ("&lt;b&gt; &quot;x&quot;", "&lt;b&gt; &quot;x&quot;"),
    ("It&#39;s &#039;it&apos;", "It&#39;s &#39;it&#39;"),
    ("&#8217;&#128640;", "\u2019\U0001f680"),
    ("<![CDATA[a &amp; b]]> c <![CDATA[\nd]]>", "a &amp; b c \nd"),
    ("&amp;lt;", "&lt;"),                                   # decoded twice, as the JavaScript builder did
    ("&#x27; &nbsp;", "&amp;#x27; &amp;nbsp;"),             # a hex or a named one it doesn't know stays as it is
    ("\ufeff\u3000\u2028 Title \xa0\x0b", "Title"),         # JavaScript's trim
    ("\x85Title\x1f", "\x85Title\x1f"),                     # Python's strip would take these two, JavaScript's doesn't
])
def test_a_title_s_entities(radar: Radar, written: str, shown: str) -> None:
    radar.creator(feed(entry("a", written, ago(1))))
    assert [row.title for row in radar.build().rows("creators")] == [shown]


def test_an_entity_that_is_no_character_fails_the_feed(radar: Radar) -> None:
    radar.creator(feed(entry("a", "Fine", ago(1)), entry("b", "&#1114112;", ago(1))))
    assert "Feed failed: chr() arg not in range(0x110000)" in radar.build().tab("creators")


# ── RSS and Atom ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_an_rss_item_field_by_field(radar: Radar) -> None:
    answer = rss(item("<![CDATA[ Bitcoin &amp; co ]]>", "<![CDATA[https://wire.test/a?x=1&y=2]]>", TODAY,
                      '<published>1999-01-01</published><media:thumbnail width="9" url="https://i.test/a.jpg"/>'))
    assert articles_of(radar, answer) == [{
        "title": "Bitcoin & co", "link": "https://wire.test/a?x=1&y=2", "pubDate": TODAY, "thumb": "https://i.test/a.jpg",
        "site": "Chain Wire"}]


@pytest.mark.parametrize(("more", "thumb"), [
    ('<enclosure length="1" url="https://i.test/e.jpg" type="image/jpeg"/>', "https://i.test/e.jpg"),
    ('<enclosure url="https://i.test/e.jpg"/><media:content medium="image" url="https://i.test/m.jpg"/>', "https://i.test/m.jpg"),
    ('<media:thumbnail url="https://i.test/t.jpg"/><media:content url="https://i.test/m.jpg"/>', "https://i.test/t.jpg"),
    ('<media:content url="https://i.test/m.jpg?a=1&amp;b=2"/>', "https://i.test/m.jpg?a=1&amp;b=2"),    # kept as it is written
    ('<media:content url=""/>', ""),
    ("<img src='https://i.test/i.jpg'>", ""),
])
def test_an_article_s_picture(radar: Radar, more: str, thumb: str) -> None:
    assert [a["thumb"] for a in articles_of(radar, rss(item("A", "https://wire.test/a", TODAY, more)))] == [thumb]


def test_an_atom_entry_field_by_field(radar: Radar) -> None:
    """The first link with an address counts, whatever its rel. The date is the published one, else the updated one."""
    answer = ('<feed><entry xml:lang="en"><title type="html">&lt;i&gt;One</title><link/>'
              '<link rel="self" href="https://atom.test/1?a&amp;b"/>'
              f'<link rel="alternate" href="https://atom.test/other"/><updated>1999-01-01</updated><published>{TODAY}</published></entry>'
              f"<entry>\n<title>Two</title><link href=\"https://atom.test/2\">x</link><updated>{TODAY}</updated></entry></feed>")
    assert articles_of(radar, answer) == [
        {"title": "<i>One", "link": "https://atom.test/1?a&b", "pubDate": TODAY, "thumb": "", "site": "Chain Wire"},
        {"title": "Two", "link": "https://atom.test/2", "pubDate": TODAY, "thumb": "", "site": "Chain Wire"}]


def test_a_feed_with_items_is_rss_whatever_else_it_holds(radar: Radar) -> None:
    """An item may carry attributes or a line break. The list of items an old RSS feed opens with is no item."""
    answer = ('<rdf><items><rdf:li resource="https://wire.test/a"/></items><entry><title>An entry</title></entry>'
              f'<item rdf:about="a"><title>One</title><link>https://wire.test/1</link><pubDate>{TODAY}</pubDate></item>'
              f"<item\n><title>Two</title><link>https://wire.test/2</link><updated>{TODAY}</updated></item></rdf>")
    assert [a["title"] for a in articles_of(radar, answer)] == ["One", "Two"]


@pytest.mark.parametrize("broken", [
    item("", "https://wire.test/a", TODAY), item("\u3000", "https://wire.test/a", TODAY), item("No link", "", TODAY),
    item("No date", "https://wire.test/a", ""), item("Bad date", "https://wire.test/a", "last week"),
    item("Too old", "https://wire.test/a", "2026-09-09T13:04:59"), "<item><link>https://wire.test/a</link></item>",
    f'<item><title>Atom link</title><link href="https://wire.test/a"/><pubDate>{TODAY}</pubDate></item>',
])
def test_an_article_without_a_title_a_link_or_a_date_in_the_window_is_left_out(radar: Radar, broken: str) -> None:
    kept = item("Kept", "https://wire.test/kept", "2026-09-09T13:05:00")
    assert [a["title"] for a in articles_of(radar, rss(broken, kept))] == ["Kept"]


def test_the_articles_of_every_site_stand_in_one_list_newest_first(radar: Radar) -> None:
    """Same minute: the sites' order in the config, then the feed's own."""
    radar.config("sites.json", [{"name": "One", "feed": "https://one.test"}, {"name": "Two", "feed": "https://two.test"}])
    radar.answer("https://one.test", rss(item("1 tie a", "x", TODAY), item("1 old", "x", "2026-09-13"), item("1 tie b", "x", TODAY)))
    radar.answer("https://two.test", rss(item("2 new", "x", "2026-09-14T12:00:00"), item("2 tie", "x", TODAY)))
    built = radar.build()
    order = ["2 new", "1 tie a", "1 tie b", "2 tie", "1 old"]
    assert [row.title for row in built.rows("articles")] == order
    assert [a["title"] for a in json.loads(built.articles)] == order


def test_articles_json_keeps_letters_and_dates_as_they_came(radar: Radar) -> None:
    radar.site(rss(item("Ünïcode \U0001f680 \"q\" \\ \t", "https://wire.test/ü", "Mon, 14 Sep 2026 09:05:00 -0000")))
    assert radar.build().articles == """[
  {
    "title": "Ünïcode \U0001f680 \\"q\\" \\\\",
    "link": "https://wire.test/ü",
    "pubDate": "Mon, 14 Sep 2026 09:05:00 -0000",
    "thumb": "",
    "site": "Chain Wire"
  }
]"""


# ── Polymarket ────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_only_live_events_count_the_busiest_first(radar: Radar) -> None:
    """Busiest = the most traded in 24 hours. A volume that can't be read is 0; same volume: the answer's order."""
    radar.search(event("quiet", volume24hr=1), event("closed", closed=True, volume24hr=99), event("paused", active=False, volume24hr=99),
                 event("old", archived=True, volume24hr=99), event("none", volume24hr=None), event("text", volume24hr="n/a"),
                 event("busy", volume24hr="30.5"), event("lost", volume24hr=-1), per_query=9)
    assert [card.title for card in radar.build().cards()] == ["Event busy", "Event quiet", "Event none", "Event text", "Event lost"]


def test_the_cap_per_search_counts_an_event_shown_already(radar: Radar) -> None:
    """The cap is taken first and what an earlier search showed is left out of it after, so a later search adds fewer:
    "two" stops at a and b, and never comes to d."""
    radar.config("polymarket.json", {"queries": ["one", "two", "three"], "events_per_query": 2})
    a, b, c = event("a", volume24hr=3), event("b", volume24hr=2), event("c", volume24hr=1)
    radar.answer(SEARCH + "one", json.dumps({"events": [a, c]}))
    radar.answer(SEARCH + "two", json.dumps({"events": [c, event("d", volume24hr=1.5), b, a]}))
    radar.answer(SEARCH + "three", json.dumps({"events": [a, c]}))
    built = radar.build()
    assert [(card.title, card.meta) for card in built.cards()] == [
        ("Event a", '$0K volume &middot; matched "one"'), ("Event c", '$0K volume &middot; matched "one"'),
        ("Event b", '$0K volume &middot; matched "two"')]
    assert built.badges()[3] == "3"
    assert built.lines()[1] == "Polymarket            3 event(s)"


def test_an_event_s_four_biggest_open_markets(radar: Radar) -> None:
    """Closed and inactive ones don't count. The volume is volumeNum, else volume."""
    half = '["0.5", "0.5"]'
    radar.search(event("a", market("5th", half, 1), market("closed", half, 99, closed=True), market("3rd", half, 0, volume="30"),
                       market("off", half, 99, active=False), market("1st", half, 50), market("2nd", half, 40), market("4th", half, 30)))
    assert [label for label, _ in radar.build().cards()[0].odds] == ["1st", "2nd", "3rd", "4th"]


def test_what_a_market_shows(radar: Radar) -> None:
    """The group's name, else the question. The first outcome with its price, "Yes" when no outcome can be read, "?" when
    no price can."""
    odds = '["0.25", "0.75"]'
    radar.search(
        event("a", market("", odds, 4, question="Will <it> pass?"),
              market("Named", odds, 3, question="Not shown", outcomes='["Over", "Under"]'),
              market("Broken outcomes", odds, 2, outcomes='["Yes"'), market("No outcomes", odds, 1, outcomes=None)),
        event("b", market("Broken prices", '["0.25"', 4), market("Empty prices", "[]", 3), market("No prices", None, 2),
              market("A number", 25, 1)),
        event("c", market("Blank outcome", odds, 4, outcomes='["", "No"]'), market("A list already", ["0.25"], 3, outcomes=["Up"])))
    assert [card.odds for card in radar.build().cards()] == [
        [("Will &lt;it&gt; pass?", "25% Yes"), ("Named", "25% Over"), ("Broken outcomes", "25% Yes"), ("No outcomes", "25% Yes")],
        [("Broken prices", "? Yes"), ("Empty prices", "? Yes"), ("No prices", "? Yes"), ("A number", "? Yes")],
        [("Blank outcome", "25% Yes"), ("A list already", "? Yes")]]


def test_an_event_without_markets_still_shows(radar: Radar) -> None:
    radar.search(event("a", markets=None), event("b"), event("c", slug='x"><b>'))
    cards = radar.build().cards()
    assert [(card.href, card.odds) for card in cards] == [
        ("https://polymarket.com/event/event-a", []), ("https://polymarket.com/event/event-b", []),
        ("https://polymarket.com/event/x&quot;&gt;&lt;b&gt;", [])]


def test_an_event_that_can_t_be_read_costs_its_whole_search(radar: Radar) -> None:
    """As it is today: the events before it are lost too, and as they count as shown, a later search leaves them out."""
    radar.config("polymarket.json", {"queries": ["one", "two"], "events_per_query": 3})
    fine, broken = event("fine", volume24hr=2), event("broken", market("A", '{"Yes": 0.5}'), volume24hr=1)
    radar.answer(SEARCH + "one", json.dumps({"events": [fine, broken]}))
    radar.answer(SEARCH + "two", json.dumps({"events": [fine, event("other")]}))
    built = radar.build()
    assert [card.title for card in built.cards()] == ["Event other"]
    assert built.lines()[1] == "Polymarket            1 event(s) ERRORS: one: 0"


# ── the X cache ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_an_account_s_error_stands_where_its_posts_would(radar: Radar) -> None:
    """Its posts still count in the tab's number, as they do today."""
    post = {"text": "A post", "timestamp": ago(1), "likes": 2, "url": "https://x.com/a/status/1"}
    radar.config("x-policy.json", {"fetched_at": ago(1), "accounts": [
        {"handle": "a", "note": None, "posts": [post], "error": "blocked"}, {"handle": "b&c", "posts": None},
        {"handle": "d", "posts": [post]}]})
    built = radar.build()
    tab = built.tab("policy")
    assert built.badges()[3] == "2"
    assert [row.title for row in built.rows("policy")] == ["A post"]
    assert '<div class="feed-error">blocked</div>' in tab
    assert '<a class="creator-name" href="https://x.com/b&amp;c" target="_blank" rel="noopener">@b&amp;c</a>' in tab
    assert tab.count("No posts in the last 5 days") == 1


# ── text the page didn't write itself ─────────────────────────────────────────────────────────────────────────────────
def test_a_name_a_search_an_outcome_and_an_address_can_hold_an_ampersand(radar: Radar) -> None:
    radar.outlet("a\t20260914\tBitcoin", name="Cash & Co")
    radar.site(rss(item("A", "https://wire.test/a", TODAY)), name="Wire & Co")
    radar.config("polymarket.json", {"queries": ["R&D"], "events_per_query": 1})
    radar.answer(SEARCH + "R%26D", json.dumps({"events": [event("a", market("A", '["0.25"]', outcomes='["Over & out"]'))]}))
    post = {"text": "A post", "timestamp": ago(1), "url": "https://x.com/a/status/1?s=20&t=x"}
    radar.config("x-policy.json", {"fetched_at": ago(1), "accounts": [{"handle": "a", "posts": [post]}]})
    built = radar.build()
    assert built.rows("news")[0].meta == '<span class="outlet-pill">Cash &amp; Co</span> today'
    assert built.rows("articles")[0].meta == '<span class="outlet-pill">Wire &amp; Co</span> 4h ago'
    assert built.cards()[0].meta == '$0K volume &middot; matched "R&amp;D"'
    assert built.cards()[0].odds == [("A", "25% Over &amp; out")]
    assert built.rows("policy")[0].href == "https://x.com/a/status/1?s=20&amp;t=x"
