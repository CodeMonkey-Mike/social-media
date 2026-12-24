#!/usr/bin/env python
"""
discussion.py - the longform-discussion track's one CLI (canonical doc: ../longform-discussion.md).

The track researches what Mike can TALK about on camera, freeform, over browser tabs he shares. It never edits video.
Two data files drive it, both validated here so the rules live in code:
  circumstances/circumstances.json   the ONGOING dataset: things to point out + the market conditions that make them relevant
  media/<session>/TOPICS.json        one session's candidates, Mike's rulings, the running order

Commands:
  scan                         which dataset entries are live right now, from real market data
  lint                         validate the dataset and regenerate circumstances/CIRCUMSTANCES.md
  render <session>             validate TOPICS.json, write TOPICS.docx for Mike (+ RUNDOWN.md once topics are approved)
  approve <session> --from-doc read Mike's ruling out of the TOPICS.docx he narrowed: what is left is what he approved
  approve <session> --order 3,1,5 [--reject 2,4] [--drop-clip CLIP-2,CLIP-5]
                               the same ruling when he gives it in words. --order is the running order
  clips <session> [--only CLIP-1]
                               download ONLY the approved clips, ONLY the approved seconds (capture_clip_insert.py)
  tabs <session> [--check] [--open]
                               the ordered tab list. --check loads each in a throwaway browser. --open opens a new Chrome window
  status <session>             where the session stands
  series <name>                a running SERIES (series/<name>/): the months done, how many items each and how many
                               involved AI, and the next month to research. A month is a session named
                               series/<name>/<YYYY-MM>, so render / approve / tabs / status take that name as is

The HITL gate is enforced here: clips, tabs and RUNDOWN.md refuse to run until Mike has approved topics.
Exit: 0 = OK, 1 = a check failed, 2 = waiting on Mike's gate or a usage error.
"""
import argparse
import hashlib
import io
import json
import sys
from collections.abc import Iterator
from datetime import date
from pathlib import Path
from discussion_types import Json, all_set

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from clip_capture import capture_clip, clip_path  # noqa: E402
from code_tab_lint import lint_code_tab as lint_code_tab  # noqa: E402  (test_discussion_lint.py takes it here)
from dataset_scan import scan_entries  # noqa: E402
from discussion_lint import TOPIC_STATUS, lint_dataset, lint_session  # noqa: E402
from discussion_render import render_dataset, render_rundown  # noqa: E402
from market_data import load  # noqa: E402
from session_order import number_tabs, running_order  # noqa: E402
from tab_check import check_tabs  # noqa: E402
from tab_opener import open_tabs  # noqa: E402
from tab_target import tab_targets  # noqa: E402
from topics_doc import apply_ruling, build_doc, length_line, open_in, rule_from_doc  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "circumstances" / "circumstances.json"
DATASET_MD = ROOT / "circumstances" / "CIRCUMSTANCES.md"
LAST_SCAN = ROOT / "circumstances" / "last-scan.json"
MEDIA = ROOT / "media"
SERIES = ROOT / "series"   # running research that no one recording owns (Mike, 2026-11-19: health-breakthroughs, a month at a time)

LONG_CLIP_S = 30.0   # a window longer than this is flagged: Mike asked for "that 15 seconds", not a segment


# ── shared ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def read_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def write_json(p: Path, data: object) -> None:
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# ── scan ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
def cmd_scan(_a: argparse.Namespace) -> int:
    data = read_json(DATASET)
    today = date.today().isoformat()
    res = scan_entries(data["entries"], today, load)
    res.sort(key=lambda r: not r["mike_flagged"])
    write_json(LAST_SCAN, {"scanned": today, "results": res})
    for state, head in (("LIVE", "LIVE NOW: worth bringing up"), ("MANUAL", "CHECK BY HAND: a person or a logged-in browser has to look"), ("QUIET", "QUIET: not relevant today")):
        rows = [r for r in res if r["state"] == state]
        print(f"\n{head} ({len(rows)})")
        for r in rows:
            print(f"  {'* ' if r['mike_flagged'] else ''}{r['id']}: {r['title']}")
            if state != "QUIET":
                for line in r["readings"]:
                    print(f"      {line}")
    print(f"\nSCAN live={sum(r['state'] == 'LIVE' for r in res)} manual={sum(r['state'] == 'MANUAL' for r in res)} quiet={sum(r['state'] == 'QUIET' for r in res)}  (* = Mike flagged it)")
    return 0


# ── lint + dataset view ───────────────────────────────────────────────────────────────────────────────────────────────
def cmd_lint(_a: argparse.Namespace) -> int:
    data = read_json(DATASET)
    errs = lint_dataset(data)
    if errs:
        for x in errs:
            print(f"FAIL {x}")
        print(f"DATASET-LINT FAIL {len(errs)} problem(s)")
        return 1
    last_scan = read_json(LAST_SCAN) if LAST_SCAN.is_file() else None
    DATASET_MD.write_text(render_dataset(data, last_scan, date.today().isoformat()), encoding="utf-8")
    print(f"DATASET-LINT PASS entries={len(data['entries'])} videos={len(data.get('videos', []))} view={DATASET_MD}")
    return 0


# ── sessions ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def session_dir(name: str) -> Path:
    """A recording's session is media/<name>. A series month is series/<series>/<YYYY-MM>, passed with its series/ prefix."""
    name = name.replace("\\", "/").strip("/")
    return ROOT / name if name.startswith("series/") else MEDIA / name


def load_session(name: str):
    p = session_dir(name) / "TOPICS.json"
    if not p.is_file():
        print(f"FAIL no {p}")
        sys.exit(1)
    return p, read_json(p)


def clips_of(s: Json, approved_only: bool = True) -> Iterator[tuple[Json, Json]]:
    for t in s["topics"]:
        if approved_only and t["status"] != "APPROVED":
            continue
        for tab in t["tabs"]:
            if tab["kind"] == "clip" and not tab.get("dropped"):
                yield t, tab


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def deliver_doc(p: Path, s: Json) -> Path | None:
    """Write TOPICS.docx, but never over Mike's edits: an edited or ruled document is his, not a generated view."""
    doc = p.parent / "TOPICS.docx"
    if s.get("approved_on"):
        return None
    if doc.is_file() and sha256(doc) != s.get("docx_sha256"):
        print(f"KEPT {doc}: it has been edited since I wrote it, so it was not regenerated")
        return None
    if doc.is_file() and open_in(doc):   # LibreOffice does not lock the file, so the write alone would not catch this
        raise PermissionError(doc)
    build_doc(s, doc)
    s["docx_sha256"] = sha256(doc)
    write_json(p, s)
    return doc


def cmd_render(a: argparse.Namespace) -> int:
    p, s = load_session(a.session)
    errs = lint_session(s)
    if errs:
        for x in errs:
            print(f"FAIL {x}")
        print(f"TOPICS-LINT FAIL {len(errs)} problem(s)")
        return 1
    wrote = []
    try:
        doc = deliver_doc(p, s)
    except PermissionError:
        print(f"FAIL {p.parent / 'TOPICS.docx'} is open in {open_in(p.parent / 'TOPICS.docx') or 'another app'}, close it and run this again")
        return 1
    except ModuleNotFoundError:
        print("FAIL python-docx is not installed. Run: pip install --no-deps --no-cache-dir python-docx")
        return 1
    if doc:
        wrote.append(str(doc))
    if running_order(s):
        (p.parent / "RUNDOWN.md").write_text(render_rundown(s), encoding="utf-8")
        wrote.append(str(p.parent / "RUNDOWN.md"))
    print(f"TOPICS-LINT PASS topics={len(s['topics'])} approved={len(running_order(s))} wrote={wrote}")
    print(length_line(s))
    return 0


def approve_from_doc(p: Path, s: Json, name: str) -> int:
    doc = p.parent / "TOPICS.docx"
    if not doc.is_file():
        print(f"GATE no {doc}. Run: discussion.py render {name}")
        return 2
    app = open_in(doc)
    if app:
        print(f"GATE {doc.name} is open in {app}, so unsaved deletions would be missed. Save and close it, then run this again.")
        return 2
    if doc.with_suffix(".odt").is_file():   # LibreOffice's save dialog can do this, and TOPICS.docx would then look untouched
        print(f"GATE there is a {doc.stem}.odt next to {doc.name}, so the edits may be in the wrong file. Save as .docx (Keep Current Format).")
        return 2
    ruling = rule_from_doc(doc, s)
    if ruling["errors"]:
        for x in ruling["errors"]:
            print(f"FAIL {x}")
        return 2
    changed, report = apply_ruling(s, ruling)
    if not changed:   # nothing is saved: a document nobody touched is not a ruling
        print(f"GATE {doc.name} is exactly as delivered, which is not a ruling. If Mike wants all of it, he says so: approve --order ...")
        return 2
    s["approved_on"] = date.today().isoformat()
    s["ruled_from"] = doc.name
    write_json(p, s)
    rejected = [t["id"] for t in s["topics"] if t["status"] == "REJECTED"]
    print(f"GATE-APPROVED session={name} order={s['order']} rejected={rejected} from={doc.name}")
    for line in report:
        print(line)
    print(length_line(s))
    print("Next: relay this to Mike, act on any NOTE, CHANGED or NEW TOPIC, add talking-point prompts, then: render, clips, tabs --check")
    return 0


def listed(text: str) -> list[str]:
    """What a comma-separated option names."""
    return [x for x in text.split(",") if x]


def drop_clips(topics: list[Json], drop: set[str]) -> set[str]:
    """Marks these clips dropped -> the ids among them that are no clip of this session."""
    found: set[str] = set()
    for t in topics:
        for tab in t["tabs"]:
            if tab["kind"] == "clip" and tab.get("id") in drop:
                tab["dropped"] = True
                found.add(tab["id"])
    return drop - found


def cmd_approve(a: argparse.Namespace) -> int:
    p, s = load_session(a.session)
    if a.from_doc:
        return approve_from_doc(p, s, a.session)
    if not a.order:
        print("FAIL give --from-doc or --order")
        return 2
    ids = {t["id"]: t for t in s["topics"]}
    order = [int(x) for x in listed(a.order)]
    reject = [int(x) for x in listed(a.reject)]
    unknown = [i for i in order + reject if i not in ids]
    if unknown:
        print(f"FAIL unknown topic id(s) {unknown}")
        return 2
    for i in order:
        ids[i]["status"] = "APPROVED"
    for i in reject:
        ids[i]["status"] = "REJECTED"
    s["order"] = order
    drop = set(listed(a.drop_clip))
    unknown_clips = drop_clips(s["topics"], drop)
    if unknown_clips:
        print(f"FAIL unknown clip id(s) {sorted(unknown_clips)}")
        return 2
    s["approved_on"] = date.today().isoformat()
    write_json(p, s)
    print(f"GATE-APPROVED session={a.session} order={order} rejected={reject} dropped_clips={sorted(drop)}")
    print("Next: add talking-point prompts to each approved topic, then: render, clips, tabs --check")
    return 0


def require_gate(s: Json, name: str) -> None:
    if not running_order(s):
        print(f"GATE waiting on Mike: no approved topics in {name}. Run after he rules: discussion.py approve {name} --from-doc")
        sys.exit(2)


def clips_to_capture(s: Json, only: str | None, approved_only: bool) -> Iterator[tuple[int, Json]]:
    """(the number its file starts with, clip): its topic's place in the order, or the topic's id when it has none there."""
    order_pos = {tid: i + 1 for i, tid in enumerate(s["order"])}
    for t, tab in clips_of(s, approved_only):
        if only and tab["id"] != only:
            continue
        yield order_pos.setdefault(t["id"], t["id"]), tab


def cmd_clips(a: argparse.Namespace) -> int:
    p, s = load_session(a.session)
    if a.before_ruling and not a.only:   # Mike asked for this one clip by name; the rest of the list is still his to rule on
        print("FAIL --before-ruling needs --only CLIP-N: it is for one clip Mike asked for, never the whole list")
        return 2
    if not a.before_ruling:
        require_gate(s, a.session)
    out_dir = p.parent / "clips"
    bad = 0
    for number, tab in clips_to_capture(s, a.only, approved_only=not a.before_ruling):
        if tab.get("file") and Path(tab["file"]).is_file() and not a.force:
            print(f"SKIP {tab['id']} already captured: {tab['file']}")
            continue
        bad += 0 if capture_clip(tab, clip_path(out_dir, number, tab)) else 1
        write_json(p, s)   # a crash mid-run keeps the clips already captured
    print(f"CLIPS done, {bad} failed")
    return 1 if bad else 0


def cmd_tabs(a: argparse.Namespace) -> int:
    p, s = load_session(a.session)
    require_gate(s, a.session)
    rows = number_tabs(s)
    targets = tab_targets(rows)   # one answer per tab, for the listing, the `missing` check and the tabs it opens
    for (n, t, tab), target in zip(rows, targets):
        print(f"{n:>2}. [{tab['kind']}] {t['title'][:38]} :: {tab['label']} :: {target or '(not ready: no local file yet)'}")
    bad = 0
    if a.check:
        bad = check_tabs(rows, p.parent / "_tab-check")
        print(f"TABS-CHECK {'PASS' if not bad else f'{bad} problem(s)'} screenshots={p.parent / '_tab-check'}")
    if a.open:
        missing = [tab["label"] for (_, _, tab), target in zip(rows, targets) if not target]
        if missing:
            print(f"FAIL not opening, not ready: {missing}")
            return 1
        assert all_set(targets)   # can't fire: `missing` read these same answers and found none of them empty
        if not open_tabs(rows, targets):
            return 1
    return 1 if bad else 0


def cmd_status(a: argparse.Namespace) -> int:
    _p, s = load_session(a.session)
    counts = {k: sum(t["status"] == k for t in s["topics"]) for k in TOPIC_STATUS}
    print(f"SESSION {a.session} researched={s['researched']} {counts}")
    if not running_order(s):
        print(f"GATE waiting on Mike's ruling on {s['session']}/TOPICS.docx")
        return 2
    print("Order: " + " > ".join(t["title"][:30] for t in running_order(s)))
    clips = list(clips_of(s))
    print(f"Clips: {sum(bool(c[1].get('file')) for c in clips)}/{len(clips)} captured · Tabs: {len(number_tabs(s))}")
    return 0


def cmd_series(a: argparse.Namespace) -> int:
    """One line per month researched, then the next month. A topic's `ai` (yes / no) says whether AI was part of the
    breakthrough itself; `week: true` marks a "this week" closer, which is counted apart from the month."""
    d = SERIES / a.name
    months = sorted(m for m in d.glob("[0-9][0-9][0-9][0-9]-[0-9][0-9]") if (m / "TOPICS.json").is_file()) if d.is_dir() else []
    if not months:
        print(f"SERIES {a.name}: no months yet in {d}")
        return 1
    tot = ai_tot = 0
    for m in months:
        s = read_json(m / "TOPICS.json")
        kept = [t for t in s["topics"] if t.get("status") != "REJECTED" and not t.get("week")]
        ai = sum(t.get("ai") == "yes" for t in kept)
        tot, ai_tot = tot + len(kept), ai_tot + ai
        gate = "approved" if running_order(s) else "at Mike's gate"
        print(f"  {m.name}: {len(kept)} breakthroughs, {ai} with AI ({gate})")
    y, mo = map(int, months[-1].name.split("-"))
    nxt = f"{y + (mo == 12)}-{mo % 12 + 1:02d}"
    print(f"SERIES {a.name}: {len(months)} month(s), {tot} breakthroughs, {ai_tot} with AI. Next month to research: {nxt}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scan").set_defaults(fn=cmd_scan)
    sub.add_parser("lint").set_defaults(fn=cmd_lint)
    for name, fn in (("render", cmd_render), ("status", cmd_status)):
        x = sub.add_parser(name)
        x.add_argument("session")
        x.set_defaults(fn=fn)
    x = sub.add_parser("series")
    x.add_argument("name")
    x.set_defaults(fn=cmd_series)
    x = sub.add_parser("approve")
    x.add_argument("session")
    x.add_argument("--from-doc", action="store_true", help="read the ruling out of the TOPICS.docx Mike narrowed")
    x.add_argument("--order", default="", help="approved topic ids in running order, e.g. 3,1,5")
    x.add_argument("--reject", default="")
    x.add_argument("--drop-clip", default="")
    x.set_defaults(fn=cmd_approve)
    x = sub.add_parser("clips")
    x.add_argument("session")
    x.add_argument("--only", default=None)
    x.add_argument("--force", action="store_true")
    x.add_argument("--before-ruling", action="store_true", help="with --only: download one clip Mike asked for by name, before he has ruled on the list")
    x.set_defaults(fn=cmd_clips)
    x = sub.add_parser("tabs")
    x.add_argument("session")
    x.add_argument("--check", action="store_true")
    x.add_argument("--open", action="store_true")
    x.set_defaults(fn=cmd_tabs)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
