"""topics_apply.py: writes Mike's ruling into the session (cut from topics_doc.py, order D3-1, ticket T20).

apply_ruling() is the way in: it changes the session it is given and says what changed. It reads and writes no file, so
discussion.py decides whether the session is saved.
"""
from collections.abc import Callable, Container
from typing import Any

from discussion_types import Json, NewTopic, Ruling
from topics_layout import CHILD_KINDS, Line, video_lines
from topics_ruling import Section

InDoc = list[tuple[Json, list[Section]]]   # each topic still in the document, with its sections
Lists = dict[str, list[Any]]               # what is said under one tab or no_tab: the name of a list -> its items


# ── what is left in the document ──────────────────────────────────────────────────────────────────────────────────────
def empty_lists() -> Lists:
    return {field: [] for field in CHILD_KINDS.values()}


def lists_left(in_doc: InDoc) -> dict[int, Lists]:
    """-> id() of each tab or no_tab in the document -> the lines left under it. A topic without a no_tab gets an empty
    one, which write_topic takes out again."""
    kept: dict[int, Lists] = {}
    for t, secs in in_doc:
        for sec in secs:
            holder = sec.tab.obj if sec.tab else t.setdefault("no_tab", {})
            bucket = kept.setdefault(id(holder), empty_lists())
            for line in sec.items:
                assert isinstance(line, Line)   # rule_from_doc resolved every item to a Line
                if line.kind in CHILD_KINDS:
                    bucket[CHILD_KINDS[line.kind]].append(line.obj)
    return kept


def lines_gone(own: dict[int, list[Line]], claimed: set[int]) -> dict[int, list[Line]]:
    """-> topic id -> the lines the document had for it and has no more."""
    return {tid: [x for x in lines if id(x) not in claimed] for tid, lines in own.items()}


# ── his notes and rewordings ──────────────────────────────────────────────────────────────────────────────────────────
def clear_words(topics: list[Json]) -> None:
    """Take out what the last ruling recorded."""
    for t in topics:
        for holder in [t, t.get("no_tab") or {}] + t["tabs"]:
            holder.pop("mike_notes", None)
            holder.pop("mike_edits", None)


def record_words(in_doc: InDoc) -> None:
    """His notes and rewordings go on the tab they are under, or on the topic when they are above its first tab."""
    for t, secs in in_doc:
        for sec in secs:
            target = sec.tab.obj if sec.tab else t
            if sec.notes:
                target.setdefault("mike_notes", []).extend(sec.notes)
            if sec.edits:
                target.setdefault("mike_edits", []).extend(sec.edits)


# ── the lists under each tab ──────────────────────────────────────────────────────────────────────────────────────────
def mark_dropped(kept: list[Json], lost: list[Json], ruled: bool) -> None:
    """A tab or fact he deleted stays in the session, marked, so a later ruling can restore it. `ruled` is False inside a
    topic he rejected whole: nothing in it was ruled one by one, so nothing in it is marked."""
    for x in kept:
        x.pop("dropped", None)
    for x in lost:
        if ruled:
            x["dropped"] = True
        else:
            x.pop("dropped", None)


def rebuild_facts(holder: Json, name: str, kept: list[Any], lost: list[Any], ruled: bool) -> None:
    mark_dropped(kept, lost, ruled)
    holder[name] = kept + lost


def rebuild_careful(holder: Json, name: str, kept: list[Any], lost: list[Any], ruled: bool) -> None:
    """A caution is a plain string, so a deleted one is kept in a list of its own."""
    holder.pop("careful_dropped", None)
    holder[name] = kept if ruled else kept + lost
    if ruled and lost:
        holder["careful_dropped"] = lost


def rebuild_spoken(holder: Json, name: str, kept: list[Any], lost: list[Any], ruled: bool) -> None:
    """A highlight, a motivational line or a talking point: a deleted one is kept nowhere."""
    holder[name] = kept + ([] if ruled else lost)


REBUILD: dict[str, Callable[[Json, str, list[Any], list[Any], bool], None]] = {   # line kind -> how its list is rebuilt
    "highlight": rebuild_spoken, "inspiring": rebuild_spoken, "prompt": rebuild_spoken, "fact": rebuild_facts, "careful": rebuild_careful}


def rebuild_lists(topics: list[Json], left: Container[int], kept: dict[int, Lists], gone: dict[int, list[Line]]) -> None:
    """`left` = the ids of the topics still in the document. A tab he moved out of a rejected topic is ruled too."""
    # Every list is rebuilt from the document, so a line he moved leaves its old tab by itself.
    holders: dict[int, tuple[Json, int]] = {}
    for t in topics:
        for holder in ([t["no_tab"]] if t.get("no_tab") else []) + t["tabs"]:
            holders[id(holder)] = (holder, t["id"])
    for holder, tid in holders.values():
        ruled = tid in left or id(holder) in kept
        bucket = kept.get(id(holder), empty_lists())
        mine = [x for x in gone[tid] if x.owner is holder]
        for kind, name in CHILD_KINDS.items():
            lost = [x.obj for x in mine if x.kind == kind]
            REBUILD[kind](holder, name, bucket[name], lost, ruled)


# ── a topic, and what he did to it ────────────────────────────────────────────────────────────────────────────────────
def tabs_among(lines: list[Line]) -> list[Json]:
    return [x.obj for x in lines if x.kind == "tab"]


def write_topic(t: Json, secs: list[Section] | None, lost: list[Json], title: str | None) -> None:
    """Write what he ruled about one topic on it. `lost` = the tabs he deleted, which go last. secs = None when he rejected
    the topic, title = None when he left the title. A no_tab with nothing left in it goes."""
    here = secs is not None
    kept = [sec.tab.obj for sec in secs or [] if sec.tab]
    t["tabs"] = kept + lost
    mark_dropped(kept, lost, here)
    t["status"] = "APPROVED" if here else "REJECTED"
    if t.get("no_tab") == {} or (t.get("no_tab") and not any(t["no_tab"].values())):
        t.pop("no_tab", None)
    if here and title is not None:
        t["title"] = title.replace("—", ",")


def removed_lines(tid: int, gone: list[Line]) -> list[str]:
    """What he deleted. A tab says how many lines went with it, so those lines are not reported one by one."""
    report: list[str] = []
    lost_tabs = tabs_among(gone)
    for x in gone:
        if x.kind == "tab":
            n = sum(1 for y in gone if y.owner is x.obj and y.kind in CHILD_KINDS)
            report.append(f"REMOVED tab from topic {tid}: {x.obj['label']}" + (f" (lines under it: {n})" if n else ""))
        elif x.kind in CHILD_KINDS and x.owner not in lost_tabs:
            report.append(f"REMOVED from topic {tid}: {x.text[:90]}")
    return report


def section_lines(tid: int, sec: Section, no_tab: Json | None) -> list[str]:
    """What he moved, reworded or noted under one tab, or above the topic's first one."""
    report: list[str] = []
    holder = sec.tab.obj if sec.tab else no_tab
    where = sec.tab.obj["label"] if sec.tab else "no tab, on camera"
    if sec.tab and sec.tab.topic != tid:
        report.append(f"MOVED tab to topic {tid} from topic {sec.tab.topic}: {where}")
    for line in sec.items:
        assert isinstance(line, Line)   # as above
        if line.kind in CHILD_KINDS and line.owner is not holder:
            report.append(f"MOVED to '{where}' in topic {tid}: {line.text[:90]}")
    for e in sec.edits:
        report.append(f"CHANGED in topic {tid}, {where} ({e['kind']}): {e['now']}")
    for n in sec.notes:
        report.append(f"NOTE on topic {tid}, {where}: {n}")
    return report


def topic_lines(t: Json, secs: list[Section], gone: list[Line], was_order: list[str], retitled: bool) -> list[str]:
    """The report on a topic he kept, once it is written. was_order = its tabs' labels before, without the dropped ones."""
    tid = t["id"]
    report = [f"RETITLED topic {tid}: {t['title']}"] if retitled else []
    report += removed_lines(tid, gone)
    now_order = [sec.tab.obj["label"] for sec in secs if sec.tab]
    if now_order != [x for x in was_order if x in now_order]:
        report.append(f"REORDERED tabs in topic {tid}: {' > '.join(now_order)}")
    for sec in secs:
        report += section_lines(tid, sec, t.get("no_tab"))
    return report


# ── the whole session ─────────────────────────────────────────────────────────────────────────────────────────────────
def write_video(s: Json, kept_video: list[tuple[str, str]]) -> list[str]:
    """The title and thumbnail ideas he left. -> a report line when he deleted one."""
    all_video = video_lines(s)
    if not all_video:
        return []
    s.setdefault("video", {})["kept"] = [x[1] for x in kept_video]
    if len(kept_video) == len(all_video):
        return []
    return ["TITLES AND THUMBNAILS KEPT: " + (" | ".join(x[1] for x in kept_video) or "none")]


def write_general(s: Json, general: list[str], new_topics: list[NewTopic]) -> list[str]:
    """His notes on the whole session, and the topics he typed in. -> their report lines."""
    for key, value in (("mike_notes", general), ("mike_new_topics", new_topics)):
        s.pop(key, None)
        if value:
            s[key] = value
    report = [f"GENERAL NOTE: {n}" for n in general]
    report += [f"NEW TOPIC to research: {n['title']}" + (f" ({' / '.join(n['notes'])})" if n["notes"] else "") for n in new_topics]
    return report


def apply_ruling(s: Json, r: Ruling) -> tuple[bool, list[str]]:
    """Write a ruling into the session. Rebuilt whole each time, so narrowing further or restoring a line both work.
    -> (changed, report lines)."""
    topics, sections = s["topics"], r["sections"]
    clear_words(topics)
    in_doc = [(next(x for x in topics if x["id"] == tid), secs) for tid, secs in sections.items()]
    kept = lists_left(in_doc)
    record_words(in_doc)
    gone = lines_gone(r["own"], r["claimed"])
    rebuild_lists(topics, sections, kept, gone)
    report: list[str] = []
    for t in topics:
        tid, secs = t["id"], sections.get(t["id"])
        was_order = [tab["label"] for tab in tabs_among(r["own"][tid]) if not tab.get("dropped")]   # before write_topic clears it
        write_topic(t, secs, tabs_among(gone[tid]), r["retitled"].get(tid))
        if secs is not None:
            report += topic_lines(t, secs, gone[tid], was_order, retitled=tid in r["retitled"])
    s["order"] = r["order"]
    report += write_video(s, r["kept_video"])
    report += write_general(s, r["general"], r["new_topics"])
    # Every report line is a change. What has no line of its own: a deleted line that is nothing he says (a why-now, a
    # clip's words), and a rejected or moved topic, which the running order shows.
    changed = bool(report) or any(gone.values()) or r["order"] != [t["id"] for t in topics]
    return changed, report
