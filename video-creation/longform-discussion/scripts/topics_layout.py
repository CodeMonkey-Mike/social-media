"""topics_layout.py: what TOPICS.docx says, as lines (cut from topics_doc.py, order D3-1, ticket T20).

layout() is every paragraph of one topic. preface_lines() and video_lines() are what sits above the topics. The writer
(topics_docx_write.py) puts them in the document, and the reader of Mike's ruling (topics_ruling.py) looks for the same
lines in the file he saved, so both take them from here. Only the two labels, "Title ideas" and "Thumbnail ideas", are
not here: add_video_ideas() writes them and delivered() knows them.
"""
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

from discussion_types import Json, Piece

BODY, BULLET, TOPIC, TAB = "Normal", "List Bullet", "Heading 1", "Heading 2"
KIND_WORD = {"article": "Article", "chart": "Chart", "x-post": "X post", "odds": "Odds", "local": "Chart I would build", "code": "Code"}
CHILD_KINDS = {"highlight": "highlights", "inspiring": "inspiring", "prompt": "prompts", "fact": "facts", "careful": "careful"}   # line kind -> the list it lives in


def clock_s(tc: str) -> float:
    secs = 0.0
    for part in str(tc).split(":"):
        secs = secs * 60 + float(part)
    return secs


def timestamp_link(url: str, start: str) -> str:
    """A link that opens the source at the clip's first second, so Mike can watch before anything is downloaded."""
    t = int(clock_s(start))
    return f"{url}{'&' if '?' in url else '?'}t={t}s"


def short_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d:%b} {d.day}"


@dataclass(eq=False)
class Line:
    """One paragraph of a topic. pieces = [(text, url or None, "bold" | "muted" | "warn" | None)]."""
    kind: str      # why_now | angle | tab | where | show | words | context | prompt | fact | careful
    topic: int
    owner: Json | None  # the tab this line sits under, or the topic's no_tab bucket, or None for a topic-level line
    obj: Any            # the fact or tab dict, or the string itself: which one, only `kind` says
    style: str
    pieces: list[Piece]

    @property
    def text(self) -> str:
        return "".join(p[0] for p in self.pieces)


def fact_pieces(f: Json) -> list[Piece]:
    when = short_date(f["read"])
    if f["source"].startswith("http"):
        return [(f["text"], None, None), (" (", None, "muted"), ("source", f["source"], None), (f", read {when})", None, "muted")]
    return [(f["text"], None, None), (f" ({f['source']}, read {when})", None, "muted")]


def tab_pieces(t: Json) -> list[Piece]:
    if t["kind"] == "clip":
        secs = clock_s(t["end"]) - clock_s(t["start"])
        # once downloaded, the link is his local MP4 of only those seconds; until then, the source at the clip's first second
        link = Path(t["file"]).resolve().as_uri() if t.get("file") else timestamp_link(t["url"], t["start"])
        return [(f"Clip ({secs:.0f} s): ", None, None), (t["label"], link, None)]
    word = t.get("word") or KIND_WORD[t["kind"]]   # a finished local deck says so, instead of "Chart I would build"
    if t["url"].startswith("pending"):   # built only after approval: no link to offer yet
        return [(f"{word}: {t['label']}", None, None)]
    return [(f"{word}: ", None, None), (t["label"], t["url"], None)]


def child_lines(tid: int, owner: Json) -> list[Line]:
    """What Mike says while this tab is up. Holds what he dropped earlier too, so a re-ruling can restore it."""
    lines = [Line("highlight", tid, owner, p, BULLET, [("Highlight: ", None, "highlight"), (f'"{p}"', None, None)]) for p in owner.get("highlights", [])]
    lines += [Line("inspiring", tid, owner, p, BULLET, [("Inspiring: ", None, "inspire"), (p, None, None)]) for p in owner.get("inspiring", [])]
    lines += [Line("prompt", tid, owner, p, BULLET, [("Say: ", None, "bold"), (p, None, None)]) for p in owner.get("prompts", [])]
    lines += [Line("fact", tid, owner, f, BULLET, fact_pieces(f)) for f in owner.get("facts", [])]
    for c in owner.get("careful", []) + owner.get("careful_dropped", []):
        lines.append(Line("careful", tid, owner, c, BULLET, [("Careful: ", None, "warn"), (c, None, None)]))
    return lines


def layout(t: Json) -> list[Line]:
    """Every paragraph of one topic in reading order: the topic's framing, then each tab with what to say under it."""
    tid = t["id"]
    lines = [Line("why_now", tid, None, t["why_now"], BODY, [("Why now: ", None, "bold"), (t["why_now"], None, None)]), Line("angle", tid, None, t["angle"], BODY, [("Your angle: ", None, "bold"), (t["angle"], None, None)])]
    if t.get("no_tab"):
        lines += child_lines(tid, t["no_tab"])
    for tab in t["tabs"]:
        lines.append(Line("tab", tid, tab, tab, TAB, tab_pieces(tab)))
        if tab["kind"] == "code":   # the path and lines as text too, so he can get there by hand if the link does not fire
            span = f"{tab['path']}, " + (f"lines {tab['line']} to {tab['end']}" if tab.get("end") else f"line {tab['line']}")
            lines.append(Line("where", tid, tab, span, BODY, [("File: ", None, "muted"), (span, None, "muted")]))
        if tab.get("show"):
            lines.append(Line("show", tid, tab, tab["show"], BODY, [("On this tab: ", None, "muted"), (tab["show"], None, "muted")]))
        if tab["kind"] == "clip":
            words = f'"{tab["words"]}"'
            ctx = f"Context check: {tab['context']}"
            lines.append(Line("words", tid, tab, words, BODY, [(words, None, None)]))
            lines.append(Line("context", tid, tab, ctx, BODY, [(ctx, None, "muted")]))
        lines += child_lines(tid, tab)
    return lines


def est_minutes(s: Json) -> float:
    """Tabs are runtime, because he stops and talks at each one. Money and I: 14:58 over around 12 sources, so 1.25 minutes a tab.
    A deck says how long it takes (`minutes`). A topic with no tabs is his face for around a minute."""
    total = 0.0
    for t in s["topics"]:
        if t.get("status") == "REJECTED":
            continue
        tabs = [tab for tab in t.get("tabs", []) if not tab.get("dropped")]
        total += sum(tab.get("minutes", 1.25) for tab in tabs) if tabs else 1.0
    return total


def length_line(s: Json) -> str:
    n = sum(1 for t in s["topics"] if t.get("status") != "REJECTED" for tab in t.get("tabs", []) if not tab.get("dropped"))
    if s.get("shape") == "plan" or any(t.get("status") == "APPROVED" for t in s["topics"]):
        return f"Length: {n} tabs, around {round(est_minutes(s))} minutes at a source a minute."
    return f"Length: this is a menu of {n} tabs, around {round(est_minutes(s))} minutes if you kept it all. A 15-minute video is around 12 tabs, so keep around that many."


def preface_lines(s: Json) -> list[str]:
    lines = [f"Discussion topics: {s['session']}", length_line(s),
             f"Researched {short_date(s['researched'])}. Each topic lists its tabs in the order you'd open them. Under each tab "
             "is what to say while it's on screen.",
             "Delete anything you don't want: a whole topic, a tab, or one line. What's left is your list. Move a topic, tab or "
             "fact to change the order or which tab it goes with, and type notes anywhere.",
             "Tip: View > Navigator (F5) lists the topics and tabs. Drag one to move it, or right-click it and delete it. "
             "Ctrl+click opens a link, and a clip's link opens at its first second.", "Save and close this when you're done, then tell me. Nothing downloads before that."]
    if any(tab.get("kind") == "code" for t in s["topics"] for tab in t.get("tabs", [])):
        lines.append("A Code link opens that file in VS Code at the line. The file and line are written under it too: in VS Code, "
                     "Ctrl+P finds the file and Ctrl+G jumps to the line.")
    if s.get("note"):
        lines.append(s["note"])
    return lines


def video_lines(s: Json) -> list[tuple[str, str]]:
    """Title and thumbnail ideas for the whole recording: (kind, text). Delete the ones you don't want."""
    video = s.get("video") or {}
    return [("title", x) for x in video.get("titles", [])] + [("thumbnail", x) for x in video.get("thumbnails", [])]
