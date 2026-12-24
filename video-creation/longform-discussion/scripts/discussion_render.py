"""discussion_render.py: the track's data as the Markdown Mike reads: the dataset is CIRCUMSTANCES.md (render_dataset), an
approved session is RUNDOWN.md (render_rundown). Cut out of discussion.py, order D3-1, ticket T19, 2026-12-24.

It only builds the text. discussion.py reads the data and the clock, and writes the files.
"""
from discussion_types import Json
from session_order import number_tabs, running_order
from topics_doc import clock_s, timestamp_link


def section(head: str, items: list[str]) -> list[str]:
    """A bold heading and its bullets, after a blank line."""
    return ["", f"**{head}:**"] + [f"- {x}" for x in items]


# ── the dataset ───────────────────────────────────────────────────────────────────────────────────────────────────────
def tab_line(t: Json) -> str:
    if t["kind"] == "clip":
        return f"Clip ({clock_s(t['end']) - clock_s(t['start']):.0f} s): [{t['label']}]({timestamp_link(t['url'], t['start'])}). \"{t['words']}\""
    note = f" {t['show']}" if t.get("show") else ""
    if t["url"].startswith("pending"):   # built only after approval: no link to offer yet
        return f"{t['kind'].capitalize()}: {t['label']}.{note}"
    return f"{t['kind'].capitalize()}: [{t['label']}]({t['url']}).{note}"


def entry_lines(e: Json, scanned: Json) -> list[str]:
    """One dataset entry. scanned: its row of the last scan, empty when that scan didn't have it."""
    state = scanned.get("state", "not scanned")
    flag = " · Mike flagged" if e.get("mike_note") else ""
    lines = [f"## {e['title']}", f"`{e['id']}` · {state} · {e['kind']} · {e['status']}{flag}", "", f"**When:** {e['when']['summary']}"]
    for r in scanned.get("readings", []) if state != "QUIET" else []:
        lines.append(f"- Now: {r}")
    if e.get("mike_note"):
        lines += ["", f"**Mike:** {e['mike_note']}"]
    lines += section("Point out", e["point_out"])
    if e.get("numbers"):
        lines += section("Checked numbers", [f"{n['text']} ({n['basis']}, read {n['read']})" for n in e["numbers"]])
    if e.get("mike_angle"):
        lines += ["", f"**Angle:** {e['mike_angle']}"]
    if e.get("careful"):
        lines += section("Careful", e["careful"])
    lines += section("Tabs", [tab_line(t) for t in e["tabs"]])
    return lines + section("Where it came from", e["sources"]) + [""]


def render_dataset(data: Json, last_scan: Json | None, today: str) -> str:
    """last_scan: what `scan` saved, None before the first one. The view then says `today` and "not scanned"."""
    scan = {}
    if last_scan is not None:
        scan = {r["id"]: r for r in last_scan["results"]}
        today = last_scan["scanned"]
    lines = ["# Market circumstances: what Mike can point out, and when", "", f"_GENERATED from `circumstances.json`, do not hand-edit. Last scan {today}. Run `python scripts/discussion.py scan` for the live read._", ""]
    for e in data["entries"]:
        lines += entry_lines(e, scan.get(e["id"], {}))
    lines += ["## Videos scanned into this dataset", ""]
    for v in data.get("videos", []):
        lines.append(f"- {v['scanned']}: [{v['title']}]({v['url']}), {v['creator']} ({v['published']}). Added: {', '.join(v['entries'])}")
    return "\n".join(lines) + "\n"


# ── a session ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def fact_line(f: Json) -> str:
    src = f["source"]
    link = f"[source]({src})" if src.startswith("http") else src
    return f"- {f['text']} ({link}, read {f['read']})"


def lines_under(holder: Json) -> list[str]:
    """What he says while this tab is up: his own notes first, then the talking points, facts and cautions."""
    out = []
    if holder.get("mike_notes") or holder.get("mike_edits"):
        out += ["**Your notes:**"] + [f"- {n}" for n in holder.get("mike_notes", [])] + [f"- {e['now']}" for e in holder.get("mike_edits", [])] + [""]
    out += [f'- **Highlight:** "{p}"' for p in holder.get("highlights", [])]
    out += [f"- **Inspiring:** {p}" for p in holder.get("inspiring", [])] + [f"- {p}" for p in holder.get("prompts", [])]
    facts = [fact_line(f) for f in holder.get("facts", []) if not f.get("dropped")]
    if facts:
        out += ["", "**Facts:**"] + facts
    if holder.get("careful"):
        out += section("Careful", holder["careful"])
    return out + [""]


def render_rundown(s: Json) -> str:
    lines = [f"# Rundown: {s['session']}", "", "_Generated from TOPICS.json. Talking points, not a script: say it your way._", ""]
    if s.get("video", {}).get("kept"):
        lines += ["**Title and thumbnail you kept:**"] + [f"- {x}" for x in s["video"]["kept"]] + [""]
    numbered = number_tabs(s)
    for i, t in enumerate(running_order(s), 1):
        lines += [f"## {i}. {t['title']}", ""]
        if t.get("mike_notes") or t.get("mike_edits"):
            lines += lines_under({"mike_notes": t.get("mike_notes", []), "mike_edits": t.get("mike_edits", [])})
        if t.get("no_tab"):
            lines += ["### No tab, on camera", ""] + lines_under(t["no_tab"])
        for n, owner, tab in numbered:
            if owner is t:
                where = f"{tab['path']}:{tab['line']}" if tab["kind"] == "code" else tab.get("file") or tab.get("url")
                extra = f" {tab['show']}" if tab.get("show") else ""
                lines += [f"### Tab {n}, {tab['kind']}: {tab['label']}", "", f"{where}{extra}", ""] + lines_under(tab)
    return "\n".join(lines)
