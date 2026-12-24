"""Pins what apply_ruling does to a session (order D3-1, ticket T20): one test per kind of edit, each comparing the whole
session afterwards, whether anything changed, and the lines it reports. It prints nothing and touches no file.

The ruling comes from rule_from_doc on a document edited the way Mike would, so every ruling here is one he can make.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-discussion/scripts/test_topics_apply.py
"""
import json
from collections.abc import Callable
from pathlib import Path

import pytest

from discussion_types import Json
from topics_doc import apply_ruling, rule_from_doc
from topics_samples import Para, as_delivered, crypto_session, save

Apply = Callable[[Json, list[Para]], tuple[bool, list[str]]]

CHART, CLIP = "Chart: Kaspa weekly chart", "Clip (14 s): The founder on network effects"
ARTICLE, POST = "Article: The rate decision, explained", "X post: The exchange's post"
CLOSED, BLOCKS = "Kaspa closed at $0.12", "Ten blocks a second"
CANDLE, HOLD = "Careful: Today's candle", "The market prices a hold"
LISTS = ("highlights", "inspiring", "prompts", "facts", "careful")


@pytest.fixture
def apply(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> Apply:
    """Save the paragraphs, read the ruling, write it into the session -> (changed, report lines)."""
    def rule(s: Json, paras: list[Para]) -> tuple[bool, list[str]]:
        result = apply_ruling(s, rule_from_doc(save(tmp_path / "TOPICS.docx", paras), s))
        assert capsys.readouterr() == ("", "")
        return result
    return rule


def approved() -> Json:
    """The session after he approved all of it: every topic approved, every tab and no_tab with its five lists."""
    s = crypto_session()
    for t in s["topics"]:
        t["status"] = "APPROVED"
        for holder in ([t["no_tab"]] if t.get("no_tab") else []) + t["tabs"]:
            holder.update({name: holder.get(name, []) for name in LISTS})
    s["order"], s["video"]["kept"] = [1, 2, 3], [*s["video"]["titles"], *s["video"]["thumbnails"]]
    return s


def at(paras: list[Para], start: str) -> int:
    found = [i for i, p in enumerate(paras) if p[0].startswith(start)]
    assert len(found) == 1, (start, found)
    return found[0]


def cut(paras: list[Para], start: str) -> list[Para]:
    """Take a line, or a heading and what is under it, out of the document, and give it back."""
    first = at(paras, start)
    level = paras[first][1] or 9
    last = next((i for i in range(first + 1, len(paras)) if paras[i][1] <= level and (level == 9 or paras[i][1])), len(paras))
    block = paras[first:last]
    del paras[first:last]
    return block


def put(paras: list[Para], start: str, block: list[Para]) -> None:
    """Put a block right after the paragraph that starts like this."""
    where = at(paras, start) + 1
    paras[where:where] = block


# ── nothing, and whole topics ────────────────────────────────────────────────────────────────────────────────────────
def test_an_untouched_document_changes_nothing(apply: Apply) -> None:
    """changed=False is what makes approve refuse it, so the session it filled in is never saved."""
    s = crypto_session()
    assert apply(s, as_delivered(s)) == (False, [])
    assert s == approved()


def test_a_deleted_topic_is_rejected_and_keeps_its_tabs(apply: Apply) -> None:
    s, want = crypto_session(), approved()
    s["topics"][1]["tabs"][0].update(dropped=True, careful_dropped=["An old one."])      # from an earlier ruling
    s["topics"][1]["tabs"][0]["facts"][0]["dropped"] = True
    paras = as_delivered(s)
    cut(paras, "2. ")
    assert apply(s, paras) == (True, [])
    want["order"] = [1, 3]
    want["topics"][1]["status"] = "REJECTED"
    want["topics"][1]["tabs"][0]["careful"] = ["An old one."]      # restored: the whole topic can come back as it was
    assert s == want


def test_moved_topics_are_the_running_order(apply: Apply) -> None:
    s, want = crypto_session(), approved()
    paras = as_delivered(s)
    paras += cut(paras, "1. ")
    assert apply(s, paras) == (True, [])
    want["order"] = [2, 3, 1]
    assert s == want


def test_a_retitled_topic_never_gets_an_em_dash(apply: Apply) -> None:
    s, want = crypto_session(), approved()
    paras = as_delivered(s)
    paras[at(paras, "1. ")] = ("1. Kaspa held\u2014and nobody noticed", 1, [])
    assert apply(s, paras) == (True, ["RETITLED topic 1: Kaspa held,and nobody noticed"])
    want["topics"][0]["title"] = "Kaspa held,and nobody noticed"
    assert s == want


# ── tabs ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_deleted_tabs_are_dropped_and_go_last(apply: Apply) -> None:
    s, want = crypto_session(), approved()
    s["topics"][1]["tabs"][3]["prompts"] = []
    paras = as_delivered(s)
    cut(paras, CHART)
    cut(paras, "Chart I would build")
    assert apply(s, paras) == (True, ["REMOVED tab from topic 1: Kaspa weekly chart (lines under it: 4)",
                                      "REMOVED tab from topic 2: Every cut since 2019"])
    chart, clip = want["topics"][0]["tabs"]
    want["topics"][0]["tabs"] = [clip, chart]
    chart.update(dropped=True, prompts=[], careful=[], careful_dropped=["Today's candle is not closed yet."])
    for f in chart["facts"]:
        f["dropped"] = True
    want["topics"][1]["tabs"][3].update(dropped=True, prompts=[])
    assert s == want


def test_a_second_ruling_can_restore_a_dropped_tab_with_its_facts_and_cautions(apply: Apply) -> None:
    s, want = crypto_session(), approved()
    paras = as_delivered(s)
    chart = cut(paras, CHART)
    apply(s, paras)
    put(paras, "Say: Good morning", chart)
    kept = "Look at where it stopped last time, and look at where it is now."
    assert apply(s, paras) == (True, ["REORDERED tabs in topic 1: Kaspa weekly chart > The founder on network effects",
                                      f"NOTE on topic 1, Kaspa weekly chart: Say: {kept}"])
    want["topics"][0]["tabs"][0].update(prompts=[], mike_notes=[f"Say: {kept}"])      # a dropped prompt is not kept anywhere
    assert s == want


def test_a_restored_tab_is_reported_as_reordered_even_in_its_old_place(apply: Apply) -> None:
    """The order before is counted without the dropped tabs, so one that is back always reads as a new order."""
    s, want = crypto_session(), approved()
    want["topics"][1]["tabs"][3]["prompts"] = []
    s["topics"][1]["tabs"][3].update(dropped=True, prompts=[])
    assert apply(s, as_delivered(s)) == (True, ["REORDERED tabs in topic 2: The rate decision, explained > The exchange's post > "
                                                "Will they cut in December? > Every cut since 2019"])
    assert s == want


def test_reordered_tabs(apply: Apply) -> None:
    s, want = crypto_session(), approved()
    paras = as_delivered(s)
    put(paras, "Your angle: Liquidity", cut(paras, POST))
    assert apply(s, paras) == (True, ["REORDERED tabs in topic 2: The exchange's post > The rate decision, explained > "
                                      "Will they cut in December? > Every cut since 2019"])
    tabs = want["topics"][1]["tabs"]
    tabs[:2] = [tabs[1], tabs[0]]
    assert s == want


def test_a_tab_moved_to_another_topic(apply: Apply) -> None:
    s, want = crypto_session(), approved()
    paras = as_delivered(s)
    paras += cut(paras, POST)
    assert apply(s, paras) == (True, ["REORDERED tabs in topic 3: The exchange's post", "MOVED tab to topic 3 from topic 2: The exchange's post"])
    want["topics"][2]["tabs"] = [want["topics"][1]["tabs"].pop(1)]
    assert s == want


def test_a_tab_moved_out_of_a_topic_he_rejected(apply: Apply) -> None:
    """The tab he saved is ruled line by line; the rest of its old topic is kept whole."""
    s, want = crypto_session(), approved()
    s["topics"][1]["tabs"][0]["careful"] = ["No date is set."]
    paras = as_delivered(s)
    article = cut(paras, ARTICLE)
    cut(paras, "2. ")
    paras += [p for p in article if not p[0].startswith((HOLD, "Careful", "Highlight"))]
    assert apply(s, paras) == (True, ["REORDERED tabs in topic 3: The rate decision, explained",
                                      "MOVED tab to topic 3 from topic 2: The rate decision, explained"])
    moved = want["topics"][1]["tabs"].pop(0)
    moved.update(highlights=[], careful=[], careful_dropped=["No date is set."])
    moved["facts"][0]["dropped"] = True
    want["topics"][1]["status"], want["order"] = "REJECTED", [1, 3]
    want["topics"][2]["tabs"] = [moved]
    assert s == want


def test_a_tab_with_only_its_heading_deleted_leaves_its_lines_to_the_one_above(apply: Apply) -> None:
    """Its lines are still in the document, so the report counts none of them as removed with it."""
    s, want = crypto_session(), approved()
    paras = as_delivered(s)
    del paras[at(paras, CLIP)]
    assert apply(s, paras) == (True, ["REMOVED tab from topic 1: The founder on network effects",
                                      "MOVED to 'Kaspa weekly chart' in topic 1: Say: Even the founder says it is a trap."])
    chart, clip = want["topics"][0]["tabs"]
    chart["prompts"] += clip["prompts"]
    clip.update(dropped=True, prompts=[])
    assert s == want


def test_a_topic_with_only_its_heading_deleted_is_rejected_and_its_tabs_move_up(apply: Apply) -> None:
    s, want = crypto_session(), approved()
    paras = as_delivered(s)
    del paras[at(paras, "2. ")]
    labels = [tab["label"] for tab in s["topics"][1]["tabs"]]
    assert apply(s, paras) == (True, [
        "REORDERED tabs in topic 1: Kaspa weekly chart > The founder on network effects > " + " > ".join(labels),
        *[f"MOVED tab to topic 1 from topic 2: {x}" for x in labels]])
    want["order"], want["topics"][1]["status"] = [1, 3], "REJECTED"
    want["topics"][0]["tabs"] += want["topics"][1]["tabs"]
    want["topics"][1]["tabs"] = []
    assert s == want


def test_a_reworded_tab_and_a_new_one(apply: Apply) -> None:
    s, want = crypto_session(), approved()
    paras = as_delivered(s)
    paras[at(paras, ARTICLE)] = ("Article: The rate decision", 2, [])
    put(paras, "Say: Even the founder", [("The funding rate page", 2, [])])
    assert apply(s, paras) == (True, [
        "NOTE on topic 1, The founder on network effects: New tab wanted: The funding rate page",
        "CHANGED in topic 2, The rate decision, explained (tab): Article: The rate decision"])
    want["topics"][0]["tabs"][1]["mike_notes"] = ["New tab wanted: The funding rate page"]
    want["topics"][1]["tabs"][0]["mike_edits"] = [{"kind": "tab", "was": ARTICLE, "now": "Article: The rate decision"}]
    assert s == want


# ── lines ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_deleted_lines_of_every_kind(apply: Apply) -> None:
    s, want = crypto_session(), approved()
    paras = as_delivered(s)
    for line in (CLOSED, CANDLE, "Say: Look at", "Highlight: ", "Inspiring: Patience", "Inspiring: You're early", '"Thousands', "Why now: Every"):
        cut(paras, line)
    assert apply(s, paras) == (True, [
        "REMOVED from topic 1: Inspiring: You're early, and you did the work.",
        "REMOVED from topic 1: Say: Look at where it stopped last time, and look at where it is now.",
        "REMOVED from topic 1: Kaspa closed at $0.12, -3.4% on the week (source, read Nov 5)",
        "REMOVED from topic 1: Careful: Today's candle is not closed yet.",
        'REMOVED from topic 2: Highlight: "The committee left the door open."',
        "REMOVED from topic 2: Inspiring: Patience paid everyone who did the reading."])
    first, second, _ = want["topics"]
    first["no_tab"]["inspiring"] = []
    chart = first["tabs"][0]
    chart.update(prompts=[], careful=[], careful_dropped=["Today's candle is not closed yet."])
    chart["facts"] = [chart["facts"][1], {**chart["facts"][0], "dropped": True}]      # a dropped fact goes last
    second["tabs"][0].update(highlights=[], inspiring=[])
    assert s == want


@pytest.mark.parametrize("line", ['"Thousands', "Context check: ", "On this tab: ", "Why now: It held", "Your angle: The coin"])
def test_a_deleted_line_that_is_not_something_he_says_changes_only_the_flag(apply: Apply, line: str) -> None:
    s = crypto_session()
    paras = as_delivered(s)
    cut(paras, line)
    assert apply(s, paras) == (True, [])
    assert s == approved()


def test_a_long_removed_line_is_cut_at_90_characters(apply: Apply) -> None:
    s = crypto_session()
    s["topics"][2]["no_tab"]["prompts"] = ["See you in the next one. " * 8]
    paras = as_delivered(s)
    paras.pop()
    assert apply(s, paras) == (True, ["REMOVED from topic 3: " + ("Say: " + "See you in the next one. " * 8)[:90]])
    assert "no_tab" not in s["topics"][2]      # nothing is left to say to camera


def test_a_long_moved_line_is_cut_at_90_characters_too(apply: Apply) -> None:
    s = crypto_session()
    s["topics"][0]["tabs"][1]["prompts"] = ["Even the founder says it. " * 8]
    paras = as_delivered(s)
    put(paras, CHART, cut(paras, "Say: Even the founder"))
    assert apply(s, paras) == (True, ["MOVED to 'Kaspa weekly chart' in topic 1: " + ("Say: " + "Even the founder says it. " * 8)[:90]])


def test_moved_lines(apply: Apply) -> None:
    s, want = crypto_session(), approved()
    paras = as_delivered(s)
    blocks, hold = cut(paras, BLOCKS), cut(paras, HOLD)
    put(paras, "3. ", blocks)
    put(paras, CLIP, hold)
    assert apply(s, paras) == (True, [
        "MOVED to 'The founder on network effects' in topic 1: The market prices a hold at 82% (source, read Nov 5)",
        "MOVED to 'no tab, on camera' in topic 3: Ten blocks a second since May 2025 (market_data.py, read Oct 31)"])
    chart, clip = want["topics"][0]["tabs"]
    want["topics"][2]["no_tab"]["facts"] = [chart["facts"].pop(1)]
    clip["facts"] = [want["topics"][1]["tabs"][0]["facts"].pop()]
    assert s == want


def test_a_line_moved_to_camera_in_a_topic_that_had_none_is_lost(apply: Apply) -> None:
    """Pinned as it is today, reported with ticket T20: it says MOVED, and the fact is in the session no more."""
    s, want = crypto_session(), approved()
    paras = as_delivered(s)
    put(paras, "2. ", cut(paras, BLOCKS))
    assert apply(s, paras) == (True, [
        "MOVED to 'no tab, on camera' in topic 2: Ten blocks a second since May 2025 (market_data.py, read Oct 31)"])
    want["topics"][0]["tabs"][0]["facts"].pop()
    assert s == want


def test_a_reworded_line_and_notes(apply: Apply) -> None:
    s, want = crypto_session(), approved()
    paras = as_delivered(s)
    paras[at(paras, CLOSED)] = ("Kaspa closed at $0.12, down 3.4% on the week", 0, ["which day?"])
    put(paras, "1. ", [("Start with the price.", 0, [])])
    paras[at(paras, "Your angle: The coin")] = ("Your angle: The coin nobody owns held", 0, [])
    comment = 'Comment on "Kaspa closed at $0.12, down 3.4% on the week": which day?'
    assert apply(s, paras) == (True, [
        "CHANGED in topic 1, no tab, on camera (angle): Your angle: The coin nobody owns held",
        "NOTE on topic 1, no tab, on camera: Start with the price.",
        "CHANGED in topic 1, Kaspa weekly chart (fact): Kaspa closed at $0.12, down 3.4% on the week",
        f"NOTE on topic 1, Kaspa weekly chart: {comment}"])
    topic = want["topics"][0]
    topic.update(mike_notes=["Start with the price."], mike_edits=[
        {"kind": "angle", "was": "Your angle: The coin nobody owns is the one that held.", "now": "Your angle: The coin nobody owns held"}])
    topic["tabs"][0].update(mike_notes=[comment], mike_edits=[
        {"kind": "fact", "was": "Kaspa closed at $0.12, -3.4% on the week (source, read Nov 5)", "now": "Kaspa closed at $0.12, down 3.4% on the week"}])
    assert s == want


# ── a ruling after a ruling ──────────────────────────────────────────────────────────────────────────────────────────
def test_the_last_rulings_marks_are_cleared(apply: Apply) -> None:
    s = crypto_session()
    paras = as_delivered(s)
    first, second, _ = s["topics"]
    for holder in (first, first["no_tab"], first["tabs"][0], second["tabs"][1]):
        holder.update(mike_notes=["old"], mike_edits=[{"kind": "tab", "was": "a", "now": "b"}])
    s.update(mike_notes=["old"], mike_new_topics=[{"title": "old", "notes": []}])
    assert apply(s, paras) == (False, [])
    assert s == approved()


def test_an_empty_no_tab_goes(apply: Apply) -> None:
    s, want = crypto_session(), approved()
    s["topics"][1]["no_tab"] = {}
    s["topics"][2]["no_tab"] = {"prompts": [], "facts": []}
    assert apply(s, as_delivered(s)) == (False, [])
    del want["topics"][2]["no_tab"]
    assert s == want


# ── the whole session ────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("gone, line", [
    (["The Fed Blinks"], "TITLES AND THUMBNAILS KEPT: Kaspa Holds. Here's Why | IT HELD (one coin)"),
    (["Kaspa Holds.", "The Fed Blinks", "IT HELD"], "TITLES AND THUMBNAILS KEPT: none")])
def test_deleted_title_ideas(apply: Apply, gone: list[str], line: str) -> None:
    s, want = crypto_session(), approved()
    paras = as_delivered(s)
    for start in gone:
        cut(paras, start)
    assert apply(s, paras) == (True, [line])
    want["video"]["kept"] = [x for x in want["video"]["kept"] if not x.startswith(tuple(gone))]
    assert s == want


def test_a_session_without_title_ideas_gets_no_kept_list(apply: Apply) -> None:
    s, want = crypto_session(), approved()
    del s["video"], want["video"]
    assert apply(s, as_delivered(s)) == (False, [])
    assert s == want


def test_general_notes_and_new_topics(apply: Apply) -> None:
    s, want = crypto_session(), approved()
    paras = as_delivered(s)
    paras[1:1] = [("Keep it under ten minutes.", 0, [])]
    paras += [("Silver at a record", 1, []), ("Look at the ETF flows.", 0, ["and the ratio"]), ("A second one", 1, [])]
    assert apply(s, paras) == (True, ["GENERAL NOTE: Keep it under ten minutes.",
                                      "NEW TOPIC to research: Silver at a record (Look at the ETF flows. / and the ratio)",
                                      "NEW TOPIC to research: A second one"])
    want["mike_notes"] = ["Keep it under ten minutes."]
    want["mike_new_topics"] = [{"title": "Silver at a record", "notes": ["Look at the ETF flows.", "and the ratio"]},
                               {"title": "A second one", "notes": []}]
    assert s == want


def test_the_saved_file_keeps_its_order_of_keys(apply: Apply) -> None:
    """approve writes the session with json.dumps, so a key added in another place would show up in git."""
    s = crypto_session()
    del s["order"]
    paras = as_delivered(s)
    paras[1:1] = [("Keep it short.", 0, [])]
    put(paras, "2. ", [("Open on the clock.", 0, []), ("Liquidity moves markets, not the calendar", 0, [])])
    cut(paras, "Your angle: Liquidity")
    cut(paras, CANDLE)
    paras += [("Silver at a record", 1, [])]
    apply(s, paras)
    assert list(s) == ["session", "channel", "shape", "researched", "note", "video", "topics", "order", "mike_notes", "mike_new_topics"]
    assert list(s["video"]) == ["titles", "thumbnails", "kept"]
    first, second, _ = s["topics"]
    assert list(second) == ["id", "title", "status", "why_now", "angle", "tabs", "mike_notes", "mike_edits"]
    assert list(first["tabs"][0]) == ["kind", "label", "url", "show", "facts", "careful", "prompts", "highlights", "inspiring", "careful_dropped"]
    assert json.dumps(first["no_tab"]) == ('{"prompts": ["Good morning, legends."], "inspiring": ["You\'re early, and you did the work."], '
                                           '"highlights": [], "facts": [], "careful": []}')
