"""discussion.py's lint of a session (TOPICS.json) pinned, message for message (order D3-1, ticket T19, 2026-12-24).

A made-up session is clean, each case breaks one rule, and lint_session must answer with that rule's message and nothing
else. The rules every string and every tab obeys are in test_discussion_lint.py. No real session is read.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-discussion/scripts/test_discussion_session_lint.py
"""
import argparse
import json
from pathlib import Path

import pytest

import discussion
from discussion_types import Json

FACT: Json = {"text": "Blocks are full", "source": "https://example.com/blocks", "read": "2026-11-19"}
CLIP: Json = {"kind": "clip", "label": "The founder", "id": "CLIP-1", "url": "https://example.com/v", "start": "1:10",
              "end": "1:25", "words": "it just works", "caption": "The founder, 2026", "context": "asked about speed"}
TOPIC_STATUS = "['APPROVED', 'PROPOSED', 'REJECTED']"


def tab(label: str = "The chart", **more: object) -> Json:
    return {"kind": "chart", "label": label, "url": "https://example.com/c", "facts": [FACT], **more}


def topic(tid: int = 1, *tabs: Json, **more: object) -> Json:
    return {"id": tid, "title": "Full blocks", "status": "PROPOSED", "why_now": "It happened today", "angle": "Speed matters",
            "tabs": list(tabs), **more}


def without(thing: Json, *keys: str) -> Json:
    return {k: v for k, v in thing.items() if k not in keys}


def lint(*topics: Json, **more: object) -> list[str]:
    return discussion.lint_session({"session": "demo", "topics": list(topics), **more})


# ── the session and its topics ────────────────────────────────────────────────────────────────────────────────────────
def test_the_channel() -> None:
    assert lint(topic(1, tab()), channel="crypto") == [] == lint(topic(1, tab()), channel="ai")
    assert lint(topic(1, tab()), channel="gaming") == ["session: channel must be one of ['ai', 'crypto']"]


@pytest.mark.parametrize("key", ["title", "why_now", "angle", "tabs"])
def test_a_topic_without_a_field(key: str) -> None:
    assert lint(without(topic(1, tab()), key)) == [f"topic 1: missing {key}"]


def test_a_topic_s_rules() -> None:
    assert lint(without(topic(1, tab()), "id")) == ["topic None: missing id"]
    assert lint(without(topic(1, tab()), "status")) == ["topic 1: missing status", f"topic 1: status must be one of {TOPIC_STATUS}"]
    assert lint(topic(1, tab(), status="MAYBE")) == [f"topic 1: status must be one of {TOPIC_STATUS}"]
    assert lint(topic(1, tab(), facts=[])) == ["topic 1: facts belong under the tab open while he says them, not on the topic"]
    assert lint(topic(1, tab()), topic(2, tab()), topic(1, tab())) == ["topic 1: duplicate id"]


@pytest.mark.parametrize("key", ["text", "source", "read"])
def test_a_fact_without_its_source(key: str) -> None:
    bad = {**FACT, "text": "t" * 60, key: ""}
    said = f"topic 1: a fact without text + source + read date: {'' if key == 'text' else 't' * 50}"
    assert lint(topic(1, tab(), tab(facts=[FACT, bad]))) == [said]
    assert lint(topic(1, tab(), no_tab={"facts": [bad]})) == [said]
    assert lint(topic(1, tab(facts=[without(bad, key)]))) == [said]


def test_the_order_the_problems_of_one_topic_come_in() -> None:
    """Fields, topic facts, id, status, sources, the tabs' own rules, then what he says under each tab."""
    bad = without(topic(1, tab(facts=[{}], label=""), {"kind": "chart", "label": "empty", "url": "u"}, facts=[]), "angle")
    assert lint(topic(1, tab()), {**bad, "status": "PROPOSED"}, topic(2, status="X")) == [
        "topic 1: missing angle", "topic 1: facts belong under the tab open while he says them, not on the topic",
        "topic 1: duplicate id", "topic 1: a fact without text + source + read date: ", "topic 1 tab 1: no label",
        "topic 1: tab 'empty' has nothing to say under it", f"topic 2: status must be one of {TOPIC_STATUS}"]


# ── what he says under each tab ───────────────────────────────────────────────────────────────────────────────────────
def test_code_tabs_are_for_the_ai_channel(tmp_path: Path) -> None:
    f = tmp_path / "graph.py"
    f.write_text("def first():\n", encoding="utf-8")
    path = f.as_posix()
    code = {"kind": "code", "label": "The graph", "path": path, "line": 1, "anchor": "def first", "url": f"vscode://file/{path}:1",
            "prompts": ["Look"]}
    said = "topic 1: tab 'The graph' is a code tab, and those are for the AI channel only (set channel to ai)"
    assert lint(topic(1, code), channel="ai") == []
    assert lint(topic(1, code)) == [said]
    assert lint(topic(1, {**code, "dropped": True}), channel="crypto") == [said]
    stale = {**code, "line": 2}
    assert lint(topic(1, stale), channel="ai") == [f"topic 1 tab 1: 'def first' is not on line 2 of {path} (it is on line 1 now)"]


def test_a_proposed_tab_needs_something_to_say() -> None:
    bare = without(tab(), "facts")
    said = ["topic 1: tab 'The chart' has nothing to say under it"]
    assert lint(topic(1, bare)) == said
    assert lint(topic(1, {**bare, "facts": [], "careful": [], "prompts": [], "inspiring": []})) == said
    for something in ({"facts": [FACT]}, {"careful": ["c"]}, {"prompts": ["p"]}, {"inspiring": ["i"]}):
        assert lint(topic(1, {**bare, **something})) == []
    assert lint(topic(1, CLIP)) == []                                     # a clip says its own piece
    assert lint(topic(1, {**bare, "dropped": True})) == []
    assert lint(topic(1, bare, status="REJECTED")) == []


def test_an_approved_tab_needs_talking_points() -> None:
    said = ["topic 1: tab 'The chart' is approved, so it needs talking-point prompts before RUNDOWN.md"]
    assert lint(topic(1, tab(careful=["c"]), status="APPROVED")) == said
    assert lint(topic(1, {**CLIP, "label": "The chart"}, status="APPROVED")) == said       # a clip too, once it is approved
    assert lint(topic(1, tab(prompts=["p"]), tab(inspiring=["i"]), tab(dropped=True), status="APPROVED")) == []


# ── a plan: the length and the balance ────────────────────────────────────────────────────────────────────────────────
HERE = tab("We were here", show="We are here: scroll to 2022")
PAIR = ["one bullish line", "and another"]


def plan(*topics: Json, **more: object) -> list[str]:
    return lint(*topics, shape="plan", **more)


def test_the_tab_budget() -> None:
    twelve = [HERE] + [tab() for _ in range(11)]
    assert plan(topic(1, *twelve)) == []
    over = "plan: 13 tabs, over the budget of 12 (a source a minute, Money and I runs around 12 in 15 minutes)"
    assert plan(topic(1, *twelve), topic(2, tab())) == [over]
    assert plan(topic(1, *twelve), topic(2, tab(), status="REJECTED"), topic(3, tab(dropped=True))) == []
    assert lint(topic(1, *twelve, tab()), shape="menu") == [] == lint(topic(1, *twelve, tab()))      # a menu can run long


def test_the_facts_and_cautions_of_one_tab() -> None:
    three, dropped = [FACT] * 3, {**FACT, "dropped": True}
    assert plan(topic(1, HERE, tab(facts=[*three, dropped], careful=["a", "b"]))) == []
    assert plan(topic(1, HERE, tab(facts=[*three, FACT], careful=["a", "b", "c"])), topic(2, tab(facts=[*three, FACT]))) == [
        "plan: topic 1 tab 'The chart' has more than 3 facts. One fact and one take is the format",
        "plan: topic 1 tab 'The chart' has more than 2 cautions. Fans are watching: keep only what stops a false line",
        "plan: topic 2 tab 'The chart' has more than 3 facts. One fact and one take is the format"]


def test_a_crypto_plan_shows_a_moment_from_the_past() -> None:
    said = ["plan: no 'We are here' chart. Show a moment from the past and say where we are now (Mike, 2026-11-06)"]
    assert plan(topic(1, tab())) == said == plan(topic(1, tab(show="Say: We are here")), channel="crypto")
    assert plan(topic(1, {**HERE, "dropped": True}, tab())) == said
    assert plan() == said
    assert plan(topic(1, tab()), channel="ai") == []


def coin(tid: int, name: str, tabs: int, **more: object) -> Json:
    return topic(tid, *[tab(prompts=PAIR) for _ in range(tabs)], coin=name, **more)


def test_no_other_coin_gets_more_than_a_third() -> None:
    opener = topic(9, HERE)
    assert plan(opener, coin(1, "KAS", 3), coin(2, "QNT", 2)) == []                 # 2 of 6 is a third, not more
    assert plan(opener, coin(1, "KAS", 2), coin(2, "QNT", 2)) == [
        "plan: QNT has 2 of 5 tabs. No coin except KAS gets more than a third"]
    assert plan(coin(1, "QNT", 1), opener, coin(2, "SOL", 2), coin(3, "QNT", 1)) == [
        "plan: QNT has 2 of 5 tabs. No coin except KAS gets more than a third",
        "plan: SOL has 2 of 5 tabs. No coin except KAS gets more than a third"]
    assert plan(opener, coin(1, "KAS", 2), coin(2, "SOL", 2), primary_coin="SOL") == [
        "plan: KAS has 2 of 5 tabs. No coin except SOL gets more than a third"]
    assert plan(opener, coin(1, "KAS", 5), primary_coin="KAS") == []


def test_a_coin_topic_gives_its_fans_two_bullish_lines() -> None:
    def said(lines: int) -> list[str]:
        return [f"plan: topic 1 is about KAS but has {lines} 'Say:' line(s). Give its fans at least 2 bullish lines"]
    assert plan(topic(1, HERE, coin="KAS")) == said(0)
    assert plan(topic(1, HERE, tab(prompts=["one"]), tab(prompts=PAIR, dropped=True), coin="KAS")) == said(1)
    assert plan(topic(1, HERE, tab(prompts=["one"], inspiring=["two"]), coin="KAS")) == []
    assert plan(topic(1, HERE, tab(prompts=["one"]), coin="KAS", no_tab={"inspiring": ["two"]})) == []
    assert plan(topic(2, HERE), topic(1, tab(), coin="KAS", status="REJECTED")) == []


def test_the_order_the_problems_of_a_plan_come_in() -> None:
    """The session's own problems, then the length, the tabs, the past moment, the coins, the fans."""
    assert plan(topic(1, *[tab(facts=[FACT] * 4)] + [tab() for _ in range(12)], coin="QNT", facts=[])) == [
        "topic 1: facts belong under the tab open while he says them, not on the topic",
        "plan: 13 tabs, over the budget of 12 (a source a minute, Money and I runs around 12 in 15 minutes)",
        "plan: topic 1 tab 'The chart' has more than 3 facts. One fact and one take is the format",
        "plan: no 'We are here' chart. Show a moment from the past and say where we are now (Mike, 2026-11-06)",
        "plan: QNT has 13 of 13 tabs. No coin except KAS gets more than a third",
        "plan: topic 1 is about QNT but has 0 'Say:' line(s). Give its fans at least 2 bullish lines"]


# ── the command ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_render_command_prints_each_problem_and_writes_nothing(
        monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(discussion, "MEDIA", tmp_path)
    folder = tmp_path / "demo"
    folder.mkdir()
    bad = {"session": "demo", "channel": "gaming", "topics": [topic(1, tab(), status="MAYBE")]}
    (folder / "TOPICS.json").write_text(json.dumps(bad), encoding="utf-8")
    assert discussion.cmd_render(argparse.Namespace(session="demo")) == 1
    assert capsys.readouterr().out == (
        "FAIL session: channel must be one of ['ai', 'crypto']\n"
        f"FAIL topic 1: status must be one of {TOPIC_STATUS}\nTOPICS-LINT FAIL 2 problem(s)\n")
    assert [f.name for f in folder.iterdir()] == ["TOPICS.json"]
