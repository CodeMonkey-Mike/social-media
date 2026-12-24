"""topics_ruling.py: works Mike's ruling out of what is left in the TOPICS.docx he saved (cut from topics_doc.py, order
D3-1, ticket T20). It opens no file and changes no session: read_doc has read the paragraphs, apply_ruling writes the ruling.

delivered() is what the document said when he got it. ruling_from() walks the saved paragraphs against it (Walk), then
gives each line it could not find to the closest line that is missing. What each edit means is in topics_doc.py's docstring.
"""
import difflib
import re
import unicodedata
from dataclasses import dataclass, field

from discussion_types import Json, NewTopic, Ruling
from topics_docx_read import Paragraph
from topics_layout import Line, layout, preface_lines, video_lines

TEXT_LINK_MIN = 15   # a shorter fragment of an item could be coincidence, so it counts as a note


def norm(s: str) -> str:
    """Compare text the way a reader would: an app may curl a quote or swap a hyphen, and neither is an edit."""
    s = unicodedata.normalize("NFKC", s)
    s = s.translate({0x2018: "'", 0x2019: "'", 0x201c: '"', 0x201d: '"', 0x2010: "-", 0x2011: "-", 0x2013: "-", 0x2014: "-"})
    return " ".join(s.split()).casefold()


def heading_topic(text: str, topics: dict[int, Json], seen: "dict[int, list[Section]]") -> tuple[int | None, str]:
    """-> (topic id or None, title as he left it). The number decides; a heading that lost it falls back to the title."""
    m = re.match(r"\s*(\d+)\s*[.):]\s*", text)
    if m and int(m.group(1)) in topics:
        return int(m.group(1)), text[m.end():].strip()
    titles = {norm(t["title"]): i for i, t in topics.items() if i not in seen}
    close = difflib.get_close_matches(norm(text), list(titles), n=1, cutoff=0.6)
    return (titles[close[0]], text) if close else (None, text)


def closest_line(text: str, candidates: list[Line]) -> Line | None:
    """The deleted-looking line this paragraph is an edit of, or None if it is a new note."""
    key, best, best_score = norm(text), None, 0.6
    for line in candidates:
        was = norm(line.text)
        score = 1.0 if len(key) >= TEXT_LINK_MIN and key in was else difflib.SequenceMatcher(None, key, was).ratio()
        if score >= best_score:
            best, best_score = line, score
    return best


@dataclass(eq=False)
class Section:
    tab: Line | None = None                                    # the tab's Line, or None for what sits above a topic's first tab
    items: list[Line | str] = field(default_factory=list)      # Line, or str until it is resolved
    notes: list[str] = field(default_factory=list)
    edits: list[dict[str, str]] = field(default_factory=list)


@dataclass(eq=False)
class Delivered:
    """What the document said when Mike got it, kept in the ways a saved paragraph is looked up."""
    topics: dict[int, Json]             # topic id -> the topic
    own: dict[int, list[Line]]          # topic id -> every line the document had for it
    index: dict[str, list[Line]]        # a line's text, normed -> the lines that say it
    preface: set[str]                   # what sits above the topics, normed
    video: dict[str, tuple[str, str]]   # a title or thumbnail idea, normed -> (kind, text)


def delivered(s: Json) -> Delivered:
    topics = {t["id"]: t for t in s["topics"]}
    own = {t["id"]: layout(t) for t in s["topics"]}
    index: dict[str, list[Line]] = {}
    for lines in own.values():
        for line in lines:
            index.setdefault(norm(line.text), []).append(line)
    preface = {norm(x) for x in preface_lines(s)} | {"title ideas", "thumbnail ideas"}
    video = {norm(text): (kind, text) for kind, text in video_lines(s)}
    return Delivered(topics=topics, own=own, index=index, preface=preface, video=video)


@dataclass(eq=False)
class Walk:
    """The saved paragraphs, taken one after another. `cur` and `sec` are where the walk stands, `ruling` is what it found."""
    sent: Delivered
    tab_headings: set[str]              # every tab heading in the saved document, normed
    ruling: Ruling
    cur: NewTopic | int | None = None   # cur: a new topic, a topic id, or None above the first
    sec: Section | None = None          # the tab he is under, when cur is a topic id

    def paragraph(self, text: str, level: int, comments: list[str]) -> None:
        """Take the next one. What it means depends on where the walk stands."""
        if level == 1:
            self.topic_heading(text)
        elif self.cur is None:
            self.above_the_topics(text)
        elif isinstance(self.cur, dict):
            if text:
                self.cur["notes"].append(text)
        elif text:
            self.line_of_topic(text, level, self.cur)
        for note in comments:
            self.comment(text, note)

    def topic_heading(self, text: str) -> None:
        found = self.ruling
        tid, title = heading_topic(text, self.sent.topics, found["sections"])
        if tid is None:
            self.cur = {"title": text, "notes": []}
            self.sec = None
            found["new_topics"].append(self.cur)
        elif tid in found["sections"]:
            found["errors"].append(f"topic {tid} appears twice in the document")
        else:
            found["order"].append(tid)
            self.sec = Section()
            found["sections"][tid], self.cur = [self.sec], tid
            if norm(title) != norm(self.sent.topics[tid]["title"]):
                found["retitled"][tid] = title

    def above_the_topics(self, text: str) -> None:
        key = norm(text)
        if key in self.sent.video:
            self.ruling["kept_video"].append(self.sent.video[key])
        elif key and key not in self.sent.preface and not key.startswith("length:"):   # the length line changes as he narrows
            self.ruling["general"].append(text)

    def line_of_topic(self, text: str, level: int, tid: int) -> None:
        assert self.sec is not None   # cur is a topic id here, and a Section was made with it
        tab = self.take(text, tid, tabs=True)
        if tab is None and level == 2:   # a heading he reworded, or one he made up
            tab = self.reworded_tab(text, tid)
            if tab:
                self.open_tab(tid, Section(tab=tab, edits=[{"kind": "tab", "was": tab.text, "now": text}]))
            else:
                self.sec.notes.append(f"New tab wanted: {text}")
        elif tab:
            self.open_tab(tid, Section(tab=tab))
        else:
            self.sec.items.append(self.take(text, tid, tabs=False) or text)

    def take(self, text: str, cur: int, tabs: bool) -> Line | None:
        # The same line can live in two topics: its own topic's copy wins, then any free copy (he moved it).
        claimed = self.ruling["claimed"]
        options = [x for x in self.sent.index.get(norm(text), []) if id(x) not in claimed and (x.kind == "tab") == tabs]
        line = next((x for x in options if x.topic == cur), options[0] if options else None)
        if line:
            claimed.add(id(line))
        return line

    def reworded_tab(self, text: str, tid: int) -> Line | None:
        """The tab of this topic whose heading he changed into this one. A tab whose own heading is still there is not it."""
        claimed = self.ruling["claimed"]
        options = [x for x in self.sent.own[tid] if x.kind == "tab" and id(x) not in claimed and norm(x.text) not in self.tab_headings]
        tab = closest_line(text, options)
        if tab:
            claimed.add(id(tab))
        return tab

    def open_tab(self, tid: int, sec: Section) -> None:
        self.sec = sec
        self.ruling["sections"][tid].append(sec)

    def comment(self, text: str, note: str) -> None:
        if isinstance(self.cur, dict):
            self.cur["notes"].append(note)
        elif self.cur is None:
            self.ruling["general"].append(note)
        else:
            assert self.sec is not None   # cur is a topic id here, as above
            self.sec.notes.append(f'Comment on "{text[:70]}": {note}')


def settle_unfound(sec: Section, own: list[Line], claimed: set[int]) -> None:
    """A line not found word for word is taken for the closest one still missing from its topic, reworded. With none close
    enough it is his note."""
    for i, item in enumerate(sec.items):
        if isinstance(item, Line):
            continue
        line = closest_line(item, [x for x in own if x.kind != "tab" and id(x) not in claimed])
        if line:
            claimed.add(id(line))
            sec.items[i] = line
            sec.edits.append({"kind": line.kind, "was": line.text, "now": item})
        else:
            sec.notes.append(item)
    sec.items = [x for x in sec.items if isinstance(x, Line)]


def ruling_from(sent: Delivered, paras: list[Paragraph]) -> Ruling:
    """What Mike ruled by leaving these paragraphs of the document he was sent."""
    ruling: Ruling = {"order": [], "errors": [], "general": [], "new_topics": [], "sections": {}, "own": sent.own, "claimed": set(),
                      "retitled": {}, "kept_video": []}
    walk = Walk(sent, tab_headings={norm(p[0]) for p in paras if p[1] == 2}, ruling=ruling)
    for text, level, comments in paras:
        walk.paragraph(text, level, comments)
    for tid, secs in ruling["sections"].items():
        for sec in secs:
            settle_unfound(sec, sent.own[tid], ruling["claimed"])
    if not ruling["order"]:
        ruling["errors"].append("no topics are left in the document")
    return ruling
