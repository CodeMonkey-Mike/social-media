"""discussion_lint.py: what is not allowed in the track's data, be it the dataset (lint_dataset) or a session (lint_session).
Cut out of discussion.py, order D3-1, ticket T19, 2026-12-24.

Each lint gives back its messages, an empty list when nothing is wrong. `lint` and `render` print them and stop. The only
rule that needs a file read, that a code tab's lines still hold, is in code_tab_lint.py.
"""
import re
from collections.abc import Callable, Iterator

from code_tab_lint import lint_code_tab
from discussion_types import Json
from topics_doc import clock_s

ENTRY_KINDS = {"precedent", "pattern", "recurring-chart", "claim-check", "inspiration"}
ENTRY_STATUS = {"verified", "partly-verified", "unverified"}
TAB_KINDS = {"article", "chart", "clip", "x-post", "odds", "local", "code"}
# The channel the recording is for. "ai" = AI Engineering Simplified (Mike, 2026-11-19, session `langgraph-updates`): the
# coin rules and the "We are here" chart do not apply, and a `code` tab (a repo file at a line, opened in VS Code) is allowed.
CHANNELS = {"crypto", "ai"}
CHECK_TYPES = {"always", "manual", "midterm_window", "fed_hike_within", "drawdown", "day_drop", "day_jump", "level_above", "level_below", "near_sma", "near_low"}
TOPIC_STATUS = {"PROPOSED", "APPROVED", "REJECTED"}
# A "plan" is a session he named himself: its doc is close to the video. A "menu" is a broad list he narrows.
TAB_BUDGET = 12          # Money and I: around 12 sources in 15 minutes. Mike stops and talks at every tab (2026-11-05)
FACTS_PER_TAB = 3        # one fact and one take is the format; more than this is a tab he never leaves
CAREFUL_PER_TAB = 2      # fans are watching: a caution is a private note where a line would be false, not a list
PRIMARY_COIN = "KAS"
OTHER_COIN_SHARE = 1 / 3 # his words: "It's almost like 80% of the video is going to be about quant"
# Mike never says another creator was wrong, on any channel (2026-11-05). Their failed claims stay out of his mouth entirely.
CALLOUT_RE = re.compile(r"\b(was|is|were|are) wrong\b|\bcorrect(s|ed|ing)? (him|her|them|that|the record)\b|\ba correction\b|\bdebunk|\bfails?\b|" r"\bleft out\b|\bhold (him|her|them|\w+) to\b|\bbreak from (him|her|them)\b|\bpush back\b|\bactually said\b|" r"\bthe one who read\b|\bworse than (he|she|they) said\b|\bname (him|her|them)\b", re.I)


# ── every string ──────────────────────────────────────────────────────────────────────────────────────────────────────
def walk_strings(node: object, path: str = "") -> Iterator[tuple[str, str]]:
    if isinstance(node, str):
        yield path, node
    elif isinstance(node, dict):
        for k, v in node.items():
            yield from walk_strings(v, f"{path}.{k}" if path else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk_strings(v, f"{path}[{i}]")


def lint_text(node: object, where: str) -> list[str]:
    """Persona rules, in code: no em dash anywhere; spoken prompts avoid the two words Mike fumbles or distrusts."""
    errs = []
    for path, s in walk_strings(node):
        if re.search(r"(^|\.)mike_(notes|edits|new_topics)", path):   # his own words from the Word doc, not my copy
            continue
        if "\u2014" in s:
            errs.append(f"{where}: {path}: em dash")
        spoken = re.search(r"(point_out|prompts|inspiring|angle|mike_angle)", path)
        if spoken and re.search(r"\bhonest", s, re.I):
            errs.append(f"{where}: {path}: 'honest' (persona: say 'Here's the thing')")
        if spoken and re.search(r"\babout \$?\d", s, re.I):
            errs.append(f"{where}: {path}: 'about <number>' (persona: say 'around')")
        if re.search(r"(^|\.)(title|why_now|angle|prompts|inspiring|point_out|mike_angle)(\[|$)", path):
            m = CALLOUT_RE.search(s)
            if m:
                errs.append(f"{where}: {path}: '{m.group(0)}' reads as correcting someone. Mike never calls out a creator")
    return errs


# ── a tab ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
def lint_clip(t: Json, w: str) -> list[str]:
    """What a clip tab needs before anything is downloaded."""
    errs: list[str] = []
    for k in ("id", "url", "start", "end", "words", "caption", "context"):
        if not t.get(k):
            errs.append(f"{w}: clip without {k}")
    if t.get("start") and t.get("end") and clock_s(t["end"]) <= clock_s(t["start"]):
        errs.append(f"{w}: clip end is not after its start")
    return errs


KIND_LINTS: dict[str, Callable[[Json, str], list[str]]] = {"clip": lint_clip, "code": lint_code_tab}   # the kinds with rules of their own


def lint_tabs(tabs: list[Json], where: str) -> list[str]:
    errs: list[str] = []
    for i, t in enumerate(tabs):
        w = f"{where} tab {i + 1}"
        if t.get("kind") not in TAB_KINDS:
            errs.append(f"{w}: kind must be one of {sorted(TAB_KINDS)}")
        if not t.get("label"):
            errs.append(f"{w}: no label")
        if t.get("kind") != "clip" and not t.get("url"):
            errs.append(f"{w}: no url")
        if t.get("kind") in KIND_LINTS:
            errs += KIND_LINTS[t["kind"]](t, w)
    return errs


# ── the dataset ───────────────────────────────────────────────────────────────────────────────────────────────────────
def lint_dataset(data: Json) -> list[str]:
    errs = lint_text(data, "dataset")
    seen = set()
    for e in data["entries"]:
        eid = e.get("id", "?")
        for k in ("id", "title", "kind", "status", "when", "point_out", "tabs", "sources", "added"):
            if k not in e:
                errs.append(f"{eid}: missing {k}")
        if eid in seen:
            errs.append(f"{eid}: duplicate id")
        seen.add(eid)
        if e.get("kind") not in ENTRY_KINDS:
            errs.append(f"{eid}: kind must be one of {sorted(ENTRY_KINDS)}")
        if e.get("status") not in ENTRY_STATUS:
            errs.append(f"{eid}: status must be one of {sorted(ENTRY_STATUS)}")
        for c in e.get("when", {}).get("checks", []):
            if c.get("type") not in CHECK_TYPES:
                errs.append(f"{eid}: unknown check type {c.get('type')}")
        for n in e.get("numbers", []):
            if not n.get("basis") or not n.get("read"):
                errs.append(f"{eid}: a number without basis + read date: {n.get('text', '')[:50]}")
        errs += lint_tabs(e.get("tabs", []), eid)
    return errs


# ── a session ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def lint_topic(t: Json, repeated: bool) -> list[str]:
    """The topic's own fields. repeated: an earlier topic of the session has the same id."""
    tid = t.get("id")
    errs: list[str] = []
    for k in ("id", "title", "status", "why_now", "angle", "tabs"):
        if k not in t:
            errs.append(f"topic {tid}: missing {k}")
    if "facts" in t:
        errs.append(f"topic {tid}: facts belong under the tab open while he says them, not on the topic")
    if repeated:
        errs.append(f"topic {tid}: duplicate id")
    if t.get("status") not in TOPIC_STATUS:
        errs.append(f"topic {tid}: status must be one of {sorted(TOPIC_STATUS)}")
    return errs


def lint_facts(t: Json) -> list[str]:
    """Each fact he says, under a tab or on camera with no tab, names its source and the day it was read."""
    tid = t.get("id")
    errs: list[str] = []
    for holder in ([t["no_tab"]] if t.get("no_tab") else []) + t.get("tabs", []):
        for f in holder.get("facts", []):
            if not f.get("text") or not f.get("source") or not f.get("read"):
                errs.append(f"topic {tid}: a fact without text + source + read date: {f.get('text', '')[:50]}")
    return errs


def lint_said(tab: Json, status: str | None, tid: object) -> list[str]:
    """What he has to say under one tab. A proposed topic needs less than an approved one."""
    errs: list[str] = []
    # A clip says its own piece. Any other tab with nothing under it leaves him on screen with nothing to say.
    if status == "PROPOSED" and tab.get("kind") != "clip" and not (tab.get("facts") or tab.get("careful") or tab.get("prompts") or tab.get("inspiring")):
        errs.append(f"topic {tid}: tab '{tab.get('label')}' has nothing to say under it")
    if status == "APPROVED" and not (tab.get("prompts") or tab.get("inspiring")):
        errs.append(f"topic {tid}: tab '{tab.get('label')}' is approved, so it needs talking-point prompts before RUNDOWN.md")
    return errs


def lint_topic_tabs(t: Json, channel: str) -> list[str]:
    """What only the topic knows about its tabs: the channel they are for, and what he says under each."""
    tid = t.get("id")
    errs: list[str] = []
    for tab in t.get("tabs", []):
        if tab.get("kind") == "code" and channel != "ai":
            # Repo code on screen is pipeline detail, and that stays off the crypto channel (Mike, 2026-11-05).
            errs.append(f"topic {tid}: tab '{tab.get('label')}' is a code tab, and those are for the AI channel only (set channel to ai)")
        if tab.get("dropped"):
            continue
        errs += lint_said(tab, t.get("status"), tid)
    return errs


def lint_session(s: Json) -> list[str]:
    errs = lint_text(s, "session")
    channel = s.get("channel", "crypto")
    if channel not in CHANNELS:
        errs.append(f"session: channel must be one of {sorted(CHANNELS)}")
    ids = set()
    for t in s["topics"]:
        tid = t.get("id")
        errs += lint_topic(t, tid in ids)
        ids.add(tid)
        errs += lint_facts(t)
        errs += lint_tabs(t.get("tabs", []), f"topic {tid}")
        errs += lint_topic_tabs(t, channel)
    return errs + lint_plan(s)


# ── a plan ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def live_tabs(s: Json) -> list[tuple[Json, Json]]:
    """[(topic, tab)] still in play: a rejected topic or a dropped tab is not part of the recording."""
    return [(t, tab) for t in s["topics"] if t.get("status") != "REJECTED" for tab in t.get("tabs", []) if not tab.get("dropped")]


def lint_runtime(rows: list[tuple[Json, Json]]) -> list[str]:
    """How many tabs, and how much under each."""
    errs: list[str] = []
    if len(rows) > TAB_BUDGET:
        errs.append(f"plan: {len(rows)} tabs, over the budget of {TAB_BUDGET} (a source a minute, Money and I runs around 12 in 15 minutes)")
    for t, tab in rows:
        if len([f for f in tab.get("facts", []) if not f.get("dropped")]) > FACTS_PER_TAB:
            errs.append(f"plan: topic {t['id']} tab '{tab['label']}' has more than {FACTS_PER_TAB} facts. One fact and one take is the format")
        if len(tab.get("careful", [])) > CAREFUL_PER_TAB:
            errs.append(f"plan: topic {t['id']} tab '{tab['label']}' has more than {CAREFUL_PER_TAB} cautions. Fans are watching: keep only what stops a false line")
    return errs


def lint_coin_share(rows: list[tuple[Json, Json]], primary: str) -> list[str]:
    """primary: the video's own coin, the one that may have as many tabs as it wants."""
    errs: list[str] = []
    coins: dict[str, int] = {}
    for t, _tab in rows:
        if t.get("coin"):
            coins[t["coin"]] = coins.get(t["coin"], 0) + 1
    for coin, n in coins.items():
        if coin != primary and rows and n / len(rows) > OTHER_COIN_SHARE:
            errs.append(f"plan: {coin} has {n} of {len(rows)} tabs. No coin except {primary} gets more than a third")
    return errs


def lint_coin_lines(topics: list[Json]) -> list[str]:
    """What each coin topic gives him to say, on camera or under a tab."""
    errs: list[str] = []
    for t in topics:   # the fans of this coin are watching, so every coin topic carries bullish lines
        if t.get("coin") and t.get("status") != "REJECTED":
            holders = [t.get("no_tab") or {}] + [b for b in t.get("tabs", []) if not b.get("dropped")]
            lines = sum(len(h.get("prompts", [])) + len(h.get("inspiring", [])) for h in holders)
            if lines < 2:
                errs.append(f"plan: topic {t['id']} is about {t['coin']} but has {lines} 'Say:' line(s). Give its fans at least 2 bullish lines")
    return errs


def lint_plan(s: Json) -> list[str]:
    """The length and balance rules, in code, for a session he named himself. He stops and talks at every tab, so tabs ARE runtime."""
    if s.get("shape") != "plan":
        return []
    rows = live_tabs(s)
    errs = lint_runtime(rows)
    # A past-chart moment is the crypto channel's format. An AI-channel session has no chart to scroll back on.
    if s.get("channel", "crypto") == "crypto" and not any(str(tab.get("show", "")).startswith("We are here") for _t, tab in rows):
        errs.append("plan: no 'We are here' chart. Show a moment from the past and say where we are now (Mike, 2026-11-06)")
    # The video's own coin. Kaspa unless he named another coin as the whole subject (e.g. "i want to talk about solana",
    # 2026-11-17): then that coin is the primary and every OTHER coin stays under a third.
    errs += lint_coin_share(rows, s.get("primary_coin", PRIMARY_COIN))
    return errs + lint_coin_lines(s["topics"])
