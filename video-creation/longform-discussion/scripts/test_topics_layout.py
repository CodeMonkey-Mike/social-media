"""Pins what TOPICS.docx says, line by line, on two made-up sessions, one per channel (order D3-1, ticket T20): every
paragraph's text, link and mark, the lines at the top, the length, and the small functions they are made with.

Nothing is written and python-docx isn't needed, so these run in CI too.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-discussion/scripts/test_topics_layout.py
"""
from pathlib import Path

import pytest

from discussion_types import Json, Piece
from topics_doc import (Line, clock_s, est_minutes, layout, length_line, norm, preface_lines, short_date, timestamp_link,
                        video_lines)
from topics_samples import ai_session, crypto_session, fact

Row = tuple[str, str | None, str, list[Piece]]   # (kind, the tab it sits under or "no_tab" or None, style, pieces)

BODY, BULLET, TAB = "Normal", "List Bullet", "Heading 2"
CHART, CLIP = "Kaspa weekly chart", "The founder on network effects"
ARTICLE, POST = "The rate decision, explained", "The exchange's post"
ODDS, PLAN = "Will they cut in December?", "Every cut since 2019"
SLIDE, DOCS = "One agent became two", "The docs on retries"
WHOLE, ONE = "example.py: the build step", "example.py: the retry"


def bold(label: str, text: str) -> list[Piece]:
    return [(label, None, "bold"), (text, None, None)]


def muted(*texts: str) -> list[Piece]:
    return [(x, None, "muted") for x in texts]


def rows(t: Json) -> list[Row]:
    def under(line: Line) -> str | None:
        if line.owner is None:
            return None
        return "no_tab" if line.owner is t.get("no_tab") else line.owner["label"]
    return [(x.kind, under(x), x.style, x.pieces) for x in layout(t)]


def sourced(text: str, url: str, read: str) -> list[Piece]:
    return [(text, None, None), (" (", None, "muted"), ("source", url, None), (f", read {read})", None, "muted")]


def test_a_topic_with_a_chart_a_clip_and_lines_to_camera() -> None:
    assert rows(crypto_session()["topics"][0]) == [
        ("why_now", None, BODY, bold("Why now: ", "It held $0.12 while Bitcoin lost 3% in a day.")),
        ("angle", None, BODY, bold("Your angle: ", "The coin nobody owns is the one that held.")),
        ("inspiring", "no_tab", BULLET, [("Inspiring: ", None, "inspire"), ("You're early, and you did the work.", None, None)]),
        ("prompt", "no_tab", BULLET, bold("Say: ", "Good morning, legends.")),
        ("tab", CHART, TAB, [("Chart: ", None, None), (CHART, "https://charts.example.com/?symbol=KAS", None)]),
        ("show", CHART, BODY, muted("On this tab: ", "We are here: scroll to June 2024 and circle it.")),
        ("prompt", CHART, BULLET, bold("Say: ", "Look at where it stopped last time, and look at where it is now.")),
        ("fact", CHART, BULLET, sourced("Kaspa closed at $0.12, -3.4% on the week", "https://prices.example.com/kas", "Nov 5")),
        ("fact", CHART, BULLET, [("Ten blocks a second since May 2025", None, None), (" (market_data.py, read Oct 31)", None, "muted")]),
        ("careful", CHART, BULLET, [("Careful: ", None, "warn"), ("Today's candle is not closed yet.", None, None)]),
        ("tab", CLIP, TAB, [("Clip (14 s): ", None, None), (CLIP, "https://video.example.com/watch?v=abc&t=62s", None)]),
        ("words", CLIP, BODY, [('"Thousands of tokens never overcome it."', None, None)]),
        ("context", CLIP, BODY, muted("Context check: He answers a student, and the next point is a separate one.")),
        ("prompt", CLIP, BULLET, bold("Say: ", "Even the founder says it is a trap."))]


def test_a_topic_with_an_article_a_post_odds_and_a_chart_not_built_yet() -> None:
    assert rows(crypto_session()["topics"][1]) == [
        ("why_now", None, BODY, bold("Why now: ", "The meeting ends on Wednesday.")),
        ("angle", None, BODY, bold("Your angle: ", "Liquidity moves markets, the calendar does not.")),
        ("tab", ARTICLE, TAB, [("Article: ", None, None), (ARTICLE, "https://news.example.com/fed", None)]),
        ("highlight", ARTICLE, BULLET, [("Highlight: ", None, "highlight"), ('"The committee left the door open."', None, None)]),
        ("inspiring", ARTICLE, BULLET, [("Inspiring: ", None, "inspire"), ("Patience paid everyone who did the reading.", None, None)]),
        ("fact", ARTICLE, BULLET, sourced("The market prices a hold at 82%", "https://odds.example.com/fed", "Nov 5")),
        ("tab", POST, TAB, [("X post: ", None, None), (POST, "https://posts.example.com/1", None)]),
        ("prompt", POST, BULLET, bold("Say: ", "Read it out loud, then your take.")),
        ("tab", ODDS, TAB, [("Odds: ", None, None), (ODDS, "https://odds.example.com/dec", None)]),
        ("careful", ODDS, BULLET, [("Careful: ", None, "warn"), ("The number moves, so read it live.", None, None)]),
        ("tab", PLAN, TAB, [(f"Chart I would build: {PLAN}", None, None)]),
        ("prompt", PLAN, BULLET, bold("Say: ", "Four cuts, four different markets."))]


def test_the_ai_channels_slide_and_code_tabs() -> None:
    first, second = ai_session()["topics"]
    assert rows(first)[2:] == [
        ("tab", SLIDE, TAB, [("Slide: ", None, None), (SLIDE, "file:///C:/made-up/slides/two.html", None)]),
        ("prompt", SLIDE, BULLET, bold("Say: ", "Before, one agent did both jobs.")),
        ("tab", DOCS, TAB, [("Article: ", None, None), (DOCS, "https://docs.example.com/retry", None)]),
        ("highlight", DOCS, BULLET, [("Highlight: ", None, "highlight"), ('"A node can carry its own policy."', None, None)]),
        ("fact", DOCS, BULLET, sourced("The default is 3 tries", "https://docs.example.com/retry", "Nov 5"))]
    assert rows(second)[2:] == [
        ("careful", "no_tab", BULLET, [("Careful: ", None, "warn"), ("Más café ☕, never the employer's name.", None, None)]),
        ("tab", WHOLE, TAB, [("Code: ", None, None), (WHOLE, "vscode://file/C:/made-up/example.py:10", None)]),
        ("where", WHOLE, BODY, muted("File: ", "src/example.py, lines 10 to 26")),
        ("show", WHOLE, BODY, muted("On this tab: ", "Start on the def.")),
        ("fact", WHOLE, BULLET, [("The build step is 17 lines", None, None), (" (example.py, read Nov 5)", None, "muted")]),
        ("careful", WHOLE, BULLET, [("Careful: ", None, "warn"), ("The line numbers are from Nov 19.", None, None)]),
        ("tab", ONE, TAB, [("Code: ", None, None), (ONE, "vscode://file/C:/made-up/example.py:31", None)]),
        ("where", ONE, BODY, muted("File: ", "src/example.py, line 31")),
        ("prompt", ONE, BULLET, bold("Say: ", "This is the whole fix: one line."))]


def test_a_line_points_back_at_what_it_was_made_from() -> None:
    t = crypto_session()["topics"][0]
    chart, clip = t["tabs"]
    lines = layout(t)
    assert {x.topic for x in lines} == {1}
    by_kind = {x.kind: x for x in lines}
    assert by_kind["tab"].obj is clip and by_kind["fact"].obj is chart["facts"][1]
    assert by_kind["careful"].obj == "Today's candle is not closed yet."
    assert by_kind["words"].obj == '"Thousands of tokens never overcome it."'
    assert by_kind["context"].obj == "Context check: He answers a student, and the next point is a separate one."
    assert by_kind["fact"].text == "Ten blocks a second since May 2025 (market_data.py, read Oct 31)"


def test_a_downloaded_clip_links_to_the_local_file() -> None:
    t = crypto_session()["topics"][0]
    t["tabs"][1]["file"] = "made-up/clips/01-CLIP-1.mp4"
    assert layout(t)[10].pieces[1] == (CLIP, Path("made-up/clips/01-CLIP-1.mp4").resolve().as_uri(), None)


def test_what_he_dropped_earlier_is_still_in_the_layout() -> None:
    """A dropped tab, fact and caution stay, so a later ruling can restore them; a caution he dropped comes last."""
    t = crypto_session()["topics"][0]
    t["tabs"][0].update(dropped=True, careful_dropped=["He dropped this one."])
    t["tabs"][0]["facts"][0]["dropped"] = True
    assert [x.text for x in layout(t)[4:11]] == [
        f"Chart: {CHART}", "On this tab: We are here: scroll to June 2024 and circle it.",
        "Say: Look at where it stopped last time, and look at where it is now.",
        "Kaspa closed at $0.12, -3.4% on the week (source, read Nov 5)",
        "Ten blocks a second since May 2025 (market_data.py, read Oct 31)",
        "Careful: Today's candle is not closed yet.", "Careful: He dropped this one."]


def test_a_tab_of_no_known_kind_stops_the_layout() -> None:
    t = crypto_session()["topics"][1]
    t["tabs"] = [{"kind": "podcast", "label": "x", "url": "https://x.example.com"}]
    with pytest.raises(KeyError, match="podcast"):
        layout(t)


# ── the lines at the top ─────────────────────────────────────────────────────────────────────────────────────────────
HOW_TO = [
    "Delete anything you don't want: a whole topic, a tab, or one line. What's left is your list. Move a topic, tab or "
    "fact to change the order or which tab it goes with, and type notes anywhere.",
    "Tip: View > Navigator (F5) lists the topics and tabs. Drag one to move it, or right-click it and delete it. "
    "Ctrl+click opens a link, and a clip's link opens at its first second.",
    "Save and close this when you're done, then tell me. Nothing downloads before that."]
MENU = ("Length: this is a menu of 6 tabs, around 8 minutes if you kept it all. A 15-minute video is around 12 tabs, so keep "
        "around that many.")
READ_ON = "Each topic lists its tabs in the order you'd open them. Under each tab is what to say while it's on screen."


def test_the_preface_of_a_crypto_session() -> None:
    s = crypto_session()
    want = ["Discussion topics: 2026-11-05-made-up", MENU, f"Researched Nov 5. {READ_ON}", *HOW_TO]
    assert preface_lines(s) == [*want, "Prices move, so read live numbers off your own tab."]
    del s["note"]
    assert preface_lines(s) == want


def test_the_preface_of_an_ai_session_says_how_a_code_link_opens() -> None:
    assert preface_lines(ai_session()) == [
        "Discussion topics: made-up-agents", "Length: 4 tabs, around 6 minutes at a source a minute.",
        f"Researched Nov 19. {READ_ON}", *HOW_TO,
        "A Code link opens that file in VS Code at the line. The file and line are written under it too: in VS Code, "
        "Ctrl+P finds the file and Ctrl+G jumps to the line."]


def test_title_and_thumbnail_ideas() -> None:
    s = crypto_session()
    assert video_lines(s) == [("title", "Kaspa Holds. Here's Why"), ("title", "The Fed Blinks & Kaspa Doesn't"),
                              ("thumbnail", "IT HELD (one coin)")]
    assert video_lines(ai_session()) == [("title", "I Split One AI Agent Into Two")]
    s["video"] = None
    assert video_lines(s) == []
    del s["video"]
    assert video_lines(s) == []


def test_the_length_counts_what_is_still_in() -> None:
    s = crypto_session()
    assert (est_minutes(s), est_minutes(ai_session())) == (8.5, 5.75)   # a topic with no tabs is a minute, a slide its own 2
    assert length_line(s) == MENU
    s["topics"][1]["tabs"][3]["dropped"] = True
    s["topics"][2]["status"] = "REJECTED"
    assert est_minutes(s) == 6.25
    assert length_line(s) == MENU.replace("6 tabs, around 8", "5 tabs, around 6")
    s["topics"][0]["status"] = "APPROVED"   # once he has ruled it is the video, no longer a menu
    assert length_line(s) == "Length: 5 tabs, around 6 minutes at a source a minute."


# ── the small ones ───────────────────────────────────────────────────────────────────────────────────────────────────
def test_clock_and_timestamp_link() -> None:
    assert [clock_s(x) for x in ("7", "1:02.5", "1:00:03")] == [7.0, 62.5, 3603.0]
    assert timestamp_link("https://v.example.com/watch?v=abc", "11:38.9") == "https://v.example.com/watch?v=abc&t=698s"
    assert timestamp_link("https://v.example.com/abc", "0:05") == "https://v.example.com/abc?t=5s"


def test_short_date() -> None:
    assert [short_date(x) for x in ("2026-11-05", "2026-01-31")] == ["Nov 5", "Jan 31"]
    with pytest.raises(ValueError):
        short_date("5 Nov 2026")


def test_norm_sees_past_what_an_app_changes_by_itself() -> None:
    assert norm("  He said\u00a0\u201cit\u2019s  \u2018done\u2019\u201d ") == "he said \"it's 'done'\""
    assert norm("A\u2010b\u2011c\u2013d\u2014e") == "a-b-c-d-e"
    assert norm("\ufb01rst STRASSE straße") == "first strasse strasse"


def test_a_facts_source_is_a_link_only_when_it_is_one() -> None:
    t = crypto_session()["topics"][0]
    t["tabs"][0]["facts"] = [fact("A", "http://plain.example.com"), fact("B", "HTTPS://shout.example.com")]
    assert [x.text for x in layout(t) if x.kind == "fact"] == [
        "A (source, read Nov 5)", "B (HTTPS://shout.example.com, read Nov 5)"]
