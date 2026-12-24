"""Pins the ruling rule_from_doc reads out of a TOPICS.docx Mike narrowed (order D3-1, ticket T20). A wrong reading here
approves or rejects the wrong topic, so each test makes one kind of edit and compares the WHOLE ruling.

The untouched document's ruling is written out in full. Every other test says what its edit changes in it. Two things in
a ruling are not plain data: its Lines are compared by their text, and `claimed` as the lines NOT found again.

The saved files are made with zipfile (topics_samples.save), so python-docx isn't needed and these run in CI too.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-discussion/scripts/test_topics_ruling.py
"""
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from discussion_types import Json, Ruling
from topics_doc import Line, rule_from_doc
from topics_samples import Para, as_delivered, crypto_session, save

Read = Callable[[list[Para]], dict[str, Any]]

CHART, CLIP = "Chart: Kaspa weekly chart", "Clip (14 s): The founder on network effects"
ARTICLE, POST = "Article: The rate decision, explained", "X post: The exchange's post"
ODDS, PLAN = "Odds: Will they cut in December?", "Chart I would build: Every cut since 2019"
CLOSED = "Kaspa closed at $0.12, -3.4% on the week (source, read Nov 5)"
BLOCKS = "Ten blocks a second since May 2025 (market_data.py, read Oct 31)"
CANDLE = "Careful: Today's candle is not closed yet."
WORDS = '"Thousands of tokens never overcome it."'
HOLD = "The market prices a hold at 82% (source, read Nov 5)"


def section(tab: str | None, *items: str) -> dict[str, Any]:
    return {"tab": tab, "items": list(items), "notes": [], "edits": []}


def untouched() -> dict[str, Any]:
    return {
        "order": [1, 2, 3], "errors": [], "general": [], "new_topics": [], "retitled": {},
        "kept_video": [("title", "Kaspa Holds. Here's Why"), ("title", "The Fed Blinks & Kaspa Doesn't"), ("thumbnail", "IT HELD (one coin)")],
        "sections": {
            1: [section(None, "Why now: It held $0.12 while Bitcoin lost 3% in a day.", "Your angle: The coin nobody owns is the one that held.",
                        "Inspiring: You're early, and you did the work.", "Say: Good morning, legends."),
                section(CHART, "On this tab: We are here: scroll to June 2024 and circle it.",
                        "Say: Look at where it stopped last time, and look at where it is now.", CLOSED, BLOCKS, CANDLE),
                section(CLIP, WORDS, "Context check: He answers a student, and the next point is a separate one.",
                        "Say: Even the founder says it is a trap.")],
            2: [section(None, "Why now: The meeting ends on Wednesday.", "Your angle: Liquidity moves markets, the calendar does not."),
                section(ARTICLE, 'Highlight: "The committee left the door open."', "Inspiring: Patience paid everyone who did the reading.", HOLD),
                section(POST, "Say: Read it out loud, then your take."),
                section(ODDS, "Careful: The number moves, so read it live."),
                section(PLAN, "Say: Four cuts, four different markets.")],
            3: [section(None, "Why now: Every video ends on your face.", "Your angle: Back to the thesis.", "Say: See you in the next one.")]},
        "not_found": {1: [], 2: [], 3: []}}


def plain(r: Ruling) -> dict[str, Any]:
    every = {id(x) for lines in r["own"].values() for x in lines}
    assert r["claimed"] <= every
    return {
        **{key: r[key] for key in ("order", "errors", "general", "new_topics", "retitled", "kept_video")},
        "sections": {tid: [{"tab": sec.tab.text if sec.tab else None, "notes": sec.notes, "edits": sec.edits,
                            "items": [x.text for x in sec.items if isinstance(x, Line)]} for sec in secs]
                     for tid, secs in r["sections"].items()},
        "not_found": {tid: [x.text for x in lines if id(x) not in r["claimed"]] for tid, lines in r["own"].items()}}


@pytest.fixture
def read(tmp_path: Path) -> Read:
    """Save these paragraphs the way his app does, and read the ruling back. The session itself must not change."""
    def rule(paras: list[Para]) -> dict[str, Any]:
        s = crypto_session()
        r = rule_from_doc(save(tmp_path / "TOPICS.docx", paras), s)
        assert s == crypto_session()
        assert list(r) == ["order", "errors", "general", "new_topics", "sections", "own", "claimed", "retitled", "kept_video"]
        return plain(r)
    return rule


def at(paras: list[Para], start: str) -> int:
    """Where the one paragraph that starts like this is."""
    found = [i for i, p in enumerate(paras) if p[0].startswith(start)]
    assert len(found) == 1, (start, found)
    return found[0]


def under(paras: list[Para], start: str) -> slice:
    """A heading and everything below it, down to the next heading of its own level or higher."""
    first = at(paras, start)
    level = paras[first][1]
    return slice(first, next((i for i in range(first + 1, len(paras)) if 0 < paras[i][1] <= level), len(paras)))


def cut(paras: list[Para], start: str) -> list[Para]:
    """Take a heading and what is under it out of the document, and give it back."""
    where = under(paras, start)
    block = paras[where]
    del paras[where]
    return block


def doc() -> list[Para]:
    return as_delivered(crypto_session())


# ── nothing touched, and whole topics ────────────────────────────────────────────────────────────────────────────────
def test_an_untouched_document(read: Read) -> None:
    assert read(doc()) == untouched()


def test_a_deleted_topic_is_not_in_the_ruling(read: Read) -> None:
    paras, want = doc(), untouched()
    gone = cut(paras, "2. ")
    want["order"] = [1, 3]
    del want["sections"][2]
    want["not_found"][2] = [p[0] for p in gone[1:]]
    assert read(paras) == want


def test_a_topic_with_only_its_heading_deleted_falls_to_the_topic_above(read: Read) -> None:
    """Its tabs are moved there, and its why-now and angle sit under the last tab of that topic."""
    paras, want = doc(), untouched()
    del paras[at(paras, "2. ")]
    want["order"] = [1, 3]
    top, *tabs = want["sections"].pop(2)
    want["sections"][1][2]["items"] += top["items"]
    want["sections"][1] += tabs
    assert read(paras) == want


def test_moved_topics_give_the_running_order(read: Read) -> None:
    paras, want = doc(), untouched()
    paras += cut(paras, "1. ")
    want["order"] = [2, 3, 1]
    assert read(paras) == want


def test_nothing_left(read: Read) -> None:
    want = untouched()
    want["order"], want["errors"] = [], ["no topics are left in the document"]
    want["not_found"] = {tid: [text for sec in secs for text in ([sec["tab"]] if sec["tab"] else []) + sec["items"]]
                         for tid, secs in want["sections"].items()}
    want["sections"] = {}
    paras = doc()
    assert read(paras[:at(paras, "1. ")]) == want


# ── a topic's heading ────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("heading, title", [
    ("1. The coin that held", "The coin that held"), ("1) KASPA  holds its level", None), (" 1 : Kaspa holds", "Kaspa holds"),
    ("Kaspa holds its level", None), ("Kaspa holds the level", "Kaspa holds the level"), ("Kaspa's level held", "Kaspa's level held"),
    ("9. Kaspa holds its level", "9. Kaspa holds its level"), ("3. Kaspa holds its level", "taken for topic 3")])
def test_a_reworded_topic_heading(read: Read, heading: str, title: str | None) -> None:
    """The number decides. Without one of the session's numbers, the title decides."""
    paras, want = doc(), untouched()
    paras[at(paras, "1. ")] = (heading, 1, [])
    if title == "taken for topic 3":   # and then the real topic 3 is there twice, so its lines stay under topic 2
        want["order"] = [3, 2]
        want["errors"] = ["topic 3 appears twice in the document"]
        want["retitled"] = {3: "Kaspa holds its level"}
        want["sections"][2][4]["items"] += want["sections"][3][0]["items"]
        want["sections"][3] = want["sections"].pop(1)
    elif title:
        want["retitled"] = {1: title}
    assert read(paras) == want


@pytest.mark.parametrize("heading, start", [("Kaspa held up", "1. "), ("Kaspa holds the level", None)])
def test_a_heading_that_is_no_topics_title_is_a_topic_to_find(read: Read, heading: str, start: str | None) -> None:
    """One too far from every title, and one close to a title whose topic was already there above it."""
    paras, want = doc(), untouched()
    if start:   # in the place of topic 1's own heading, so what is under it are his notes on the new topic
        paras[at(paras, start)] = (heading, 1, [])
        notes = want["not_found"][1] = [text for sec in want["sections"].pop(1) for text in ([sec["tab"]] if sec["tab"] else []) + sec["items"]]
        want["order"] = [2, 3]
    else:
        paras.append((heading, 1, []))
        notes = []
    want["new_topics"] = [{"title": heading, "notes": notes}]
    assert read(paras) == want


def test_a_topic_heading_that_is_there_twice(read: Read) -> None:
    """What is under the second one counts for the topic he is in at that point."""
    paras, want = doc(), untouched()
    third = at(paras, "3. ")
    paras[third:third] = [("1. Kaspa holds its level", 1, ["why twice?"]), ("A line under the second one.", 0, [])]
    want["errors"] = ["topic 1 appears twice in the document"]
    want["sections"][2][4]["notes"] = ['Comment on "1. Kaspa holds its level": why twice?', "A line under the second one."]
    assert read(paras) == want


def test_a_new_topic_heading_is_a_topic_to_find(read: Read) -> None:
    """Every line under it is his note, also one that was in the document already."""
    paras, want = doc(), untouched()
    second, moved = at(paras, "2. "), paras.pop(at(paras, "Say: Good morning"))
    paras[second - 1:second - 1] = [("Silver at a record", 1, ["this week"]), ("Look at the ETF flows.", 0, []), moved,
                                    ("", 0, ["and the ratio"]), ("Its chart", 2, [])]
    want["new_topics"] = [{"title": "Silver at a record", "notes": ["this week", "Look at the ETF flows.", "Say: Good morning, legends.",
                                                                     "and the ratio", "Its chart"]}]
    want["sections"][1][0]["items"].remove("Say: Good morning, legends.")
    want["not_found"][1] = ["Say: Good morning, legends."]
    assert read(paras) == want


# ── tabs ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_deleted_tab(read: Read) -> None:
    paras, want = doc(), untouched()
    gone = cut(paras, CHART)
    del want["sections"][1][1]
    want["not_found"][1] = [p[0] for p in gone]
    assert read(paras) == want


def test_a_tab_with_only_its_heading_deleted_leaves_its_lines_to_the_one_above(read: Read) -> None:
    paras, want = doc(), untouched()
    del paras[at(paras, CLIP)]
    want["sections"][1][1]["items"] += want["sections"][1].pop()["items"]
    want["not_found"][1] = [CLIP]
    assert read(paras) == want


def test_moved_tabs_inside_a_topic_and_to_another_one(read: Read) -> None:
    paras, want = doc(), untouched()
    post, clip = cut(paras, POST), cut(paras, CLIP)
    first = at(paras, ARTICLE)
    paras[first:first] = [*post, *clip]
    top, article, moved, *rest = want["sections"][2]
    want["sections"][2] = [top, moved, want["sections"][1].pop(), article, *rest]
    assert read(paras) == want


def test_a_reworded_tab_heading_is_still_that_tab(read: Read) -> None:
    paras, want = doc(), untouched()
    paras[at(paras, ARTICLE)] = ("Article: The rate decision", 2, [])
    want["sections"][2][1]["edits"] = [{"kind": "tab", "was": ARTICLE, "now": "Article: The rate decision"}]
    assert read(paras) == want


def test_a_new_tab_heading_is_a_note_and_what_follows_stays_on_the_tab_before(read: Read) -> None:
    paras, want = doc(), untouched()
    clip = at(paras, CLIP)
    # the second one is close to the chart's heading, but that one is still in the document, so it is not an edit of it
    paras[clip:clip] = [("The funding rate page", 2, ["CoinGlass?"]), ("Kaspa weekly chart, again", 2, []), ("Read it live.", 0, [])]
    want["sections"][1][1]["notes"] = ["New tab wanted: The funding rate page", 'Comment on "The funding rate page": CoinGlass?',
                                       "New tab wanted: Kaspa weekly chart, again", "Read it live."]
    assert read(paras) == want


def test_a_heading_close_to_a_tab_that_is_still_there_is_not_that_tab(read: Read) -> None:
    """It comes before the chart's own heading, which has not been read yet at that point."""
    paras, want = doc(), untouched()
    paras.insert(at(paras, CHART), ("Kaspa weekly chart, again", 2, []))
    want["sections"][1][0]["notes"] = ["New tab wanted: Kaspa weekly chart, again"]
    assert read(paras) == want


def test_a_line_that_says_what_a_deleted_tab_heading_said_is_a_note(read: Read) -> None:
    """Only a heading can be a tab reworded. The tab is gone, and its lines are said to camera."""
    paras, want = doc(), untouched()
    paras[at(paras, CHART)] = ("Kaspa weekly chart", 0, [])
    want["sections"][1][0]["items"] += want["sections"][1].pop(1)["items"]
    want["sections"][1][0]["notes"] = ["Kaspa weekly chart"]
    want["not_found"][1] = [CHART]
    assert read(paras) == want


def test_a_tab_heading_that_lost_its_style_and_a_line_that_got_it(read: Read) -> None:
    paras, want = doc(), untouched()
    paras[at(paras, CLIP)] = (CLIP, 0, [])
    paras[at(paras, CANDLE)] = (CANDLE, 2, [])
    want["sections"][1][1]["items"].remove(CANDLE)
    want["sections"][1][1]["notes"] = [f"New tab wanted: {CANDLE}"]
    want["not_found"][1] = [CANDLE]
    assert read(paras) == want


# ── lines ────────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("line", [CLOSED, CANDLE, WORDS, "On this tab: We are here: scroll to June 2024 and circle it."])
def test_a_deleted_line(read: Read, line: str) -> None:
    paras, want = doc(), untouched()
    del paras[at(paras, line)]
    for sec in want["sections"][1]:
        sec["items"] = [x for x in sec["items"] if x != line]
    want["not_found"][1] = [line]
    assert read(paras) == want


def test_a_moved_line_goes_with_the_tab_it_is_under_now(read: Read) -> None:
    paras, want = doc(), untouched()
    blocks, hold = paras.pop(at(paras, BLOCKS)), paras.pop(at(paras, HOLD))
    paras.insert(at(paras, "3. ") + 1, blocks)      # to camera, in another topic
    paras.insert(at(paras, CLIP) + 1, hold)         # to a tab of another topic
    want["sections"][1][1]["items"].remove(BLOCKS)
    want["sections"][3][0]["items"].insert(0, BLOCKS)
    want["sections"][2][1]["items"].remove(HOLD)
    want["sections"][1][2]["items"].insert(0, HOLD)
    assert read(paras) == want


@pytest.mark.parametrize("line, now, kind", [
    (CLOSED, "Kaspa closed at $0.12, down 3.4% on the week", "fact"), (BLOCKS, "since May 2025 (m", "fact"),
    (CANDLE, "Careful: Todays candle isn't closed", "careful"), (CLOSED, "$0.12, -3.4% on", "fact"), (CANDLE, "Today's candle is open", "careful"),
    (CLOSED, CLOSED.replace("-", "\u2013"), None), (CANDLE, CANDLE.replace("'", "\u2019").upper(), None)])
def test_a_reworded_line_is_still_that_line(read: Read, line: str, now: str, kind: str | None) -> None:
    """A piece of 15 characters or more is that line. What an app changes by itself (a curled quote) is no edit."""
    paras, want = doc(), untouched()
    paras[at(paras, line)] = (now, 0, [])
    if kind:
        want["sections"][1][1]["edits"] = [{"kind": kind, "was": line, "now": now}]
    assert read(paras) == want


@pytest.mark.parametrize("now", ["May 2025 (mark", "Kaspa went down on the week", "Ten blocks a second since the upgrade"])
def test_a_line_that_is_too_short_or_too_far_from_any_is_his_note(read: Read, now: str) -> None:
    paras, want = doc(), untouched()
    paras[at(paras, BLOCKS)] = (now, 0, [])
    want["sections"][1][1]["items"].remove(BLOCKS)
    want["sections"][1][1]["notes"] = [now]
    want["not_found"][1] = [BLOCKS]
    assert read(paras) == want


def test_an_edit_is_matched_to_the_closest_line_that_is_missing(read: Read) -> None:
    """Only the topic it is in counts, and only a line that is not in the document any more."""
    paras, want = doc(), untouched()
    paras[at(paras, BLOCKS)] = ("Ten blocks a second since May", 0, [])
    paras[at(paras, HOLD)] = ("Ten blocks a second since May", 0, [])
    paras.insert(at(paras, CLIP), ("Kaspa closed at $0.12, -3.4%", 0, []))   # the closed line is still there: a note
    want["sections"][1][1]["edits"] = [{"kind": "fact", "was": BLOCKS, "now": "Ten blocks a second since May"}]
    want["sections"][1][1]["notes"] = ["Kaspa closed at $0.12, -3.4%"]
    want["sections"][2][1]["items"].remove(HOLD)
    want["sections"][2][1]["notes"] = ["Ten blocks a second since May"]
    want["not_found"][2] = [HOLD]
    assert read(paras) == want


def test_an_edit_that_fits_two_missing_lines_is_the_later_one(tmp_path: Path) -> None:
    s = crypto_session()
    s["topics"][2]["no_tab"]["prompts"] = ["Start on the weekly close.", "End on the weekly close, then sign off."]
    paras = as_delivered(s)[:-2] + [("on the weekly close", 0, [])]
    got = plain(rule_from_doc(save(tmp_path / "TOPICS.docx", paras), s))
    later = "Say: End on the weekly close, then sign off."
    assert got["sections"][3][0]["edits"] == [{"kind": "prompt", "was": later, "now": "on the weekly close"}]
    assert got["not_found"][3] == ["Say: Start on the weekly close."]


def test_notes_and_comments_go_with_the_tab_or_topic_they_are_on(read: Read) -> None:
    paras, want = doc(), untouched()
    paras[at(paras, "1. ")][2].append("lead with this")
    paras[at(paras, CLOSED)][2].extend(["say it slowly", "and twice"])
    paras.insert(at(paras, CLIP) + 1, ("Ask chat what they think here.", 0, []))
    paras.insert(at(paras, POST), ("", 0, ["which one was it?"]))
    long = "Say: Look at where it stopped last time, and look at where it is now."
    paras[at(paras, long)][2].append("x")
    want["sections"][1][0]["notes"] = ['Comment on "1. Kaspa holds its level": lead with this']
    want["sections"][1][1]["notes"] = [f'Comment on "{long[:70]}": x', f'Comment on "{CLOSED}": say it slowly', f'Comment on "{CLOSED}": and twice']
    context = "Context check: He answers a student, and the next point is a separate one."      # cut at 70 characters
    paras[at(paras, context)][2].append("which class?")
    want["sections"][1][2]["notes"] = [
        'Comment on "Context check: He answers a student, and the next point is a separate ": which class?', "Ask chat what they think here."]
    want["sections"][2][1]["notes"] = ['Comment on "": which one was it?']
    assert read(paras) == want


def test_the_same_line_in_two_topics(tmp_path: Path) -> None:
    """Its own topic's copy wins, then any copy still free; a third one is his note."""
    s: Json = crypto_session()
    s["topics"] = [s["topics"][2], {**crypto_session()["topics"][2], "id": 4, "title": "Close again"}]
    bye = "Say: See you in the next one."
    paras = as_delivered(s)
    paras.insert(at(paras, "4. "), (bye, 0, []))
    paras = [*paras, (bye, 0, [])]
    r = rule_from_doc(save(tmp_path / "TOPICS.docx", paras), s)
    got = plain(r)
    assert [x.topic for x in r["sections"][3][0].items if isinstance(x, Line)] == [3, 3, 3, 4]
    lines = ["Why now: Every video ends on your face.", "Your angle: Back to the thesis.", bye]
    assert got["sections"] == {3: [section(None, *lines, bye)], 4: [{**section(None, *lines[:2]), "notes": [bye, bye]}]}
    assert got["not_found"] == {3: [], 4: []}


# ── above the topics ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_above_the_topics(read: Read) -> None:
    """The titles he left are the ones he is considering, and what he typed there is a note on the whole session."""
    paras, want = doc(), untouched()
    paras[at(paras, "Length: ")] = ("Length: 4 tabs is enough.", 0, [])   # the length line changes as he narrows
    paras[at(paras, "Kaspa Holds.")] = ("Keep it under ten minutes.", 0, ["please"])
    del paras[at(paras, "IT HELD")]
    paras.insert(0, ("", 0, ["read this first"]))
    want["kept_video"] = [("title", "The Fed Blinks & Kaspa Doesn't")]
    want["general"] = ["read this first", "Keep it under ten minutes.", "please"]
    assert read(paras) == want


def test_a_tab_or_line_left_above_the_first_topic_is_a_general_note(read: Read) -> None:
    paras, want = doc(), untouched()
    del paras[at(paras, "1. ")]
    top, *tabs = want["sections"].pop(1)
    want["order"] = [2, 3]
    want["general"] = want["not_found"][1] = top["items"] + [text for sec in tabs for text in [sec["tab"], *sec["items"]]]
    assert read(paras) == want
