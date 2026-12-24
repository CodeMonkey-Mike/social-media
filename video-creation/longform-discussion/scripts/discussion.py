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
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from datetime import date
from pathlib import Path
from discussion_types import Json, all_set

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from code_tab_lint import REPO, lint_code_tab  # noqa: E402
from dataset_scan import scan_entries  # noqa: E402
from discussion_lint import TOPIC_STATUS, lint_dataset, lint_session  # noqa: E402
from discussion_render import render_dataset, render_rundown  # noqa: E402
from market_data import load  # noqa: E402
from session_order import number_tabs, running_order  # noqa: E402
from topics_doc import apply_ruling, build_doc, length_line, open_in, rule_from_doc  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "circumstances" / "circumstances.json"
DATASET_MD = ROOT / "circumstances" / "CIRCUMSTANCES.md"
LAST_SCAN = ROOT / "circumstances" / "last-scan.json"
MEDIA = ROOT / "media"
SERIES = ROOT / "series"   # running research that no one recording owns (Mike, 2026-11-19: health-breakthroughs, a month at a time)
CAPTURE = ROOT.parent / "longform-edited" / "skills" / "clip-inserts" / "capture_clip_insert.py"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"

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


def cmd_approve(a: argparse.Namespace) -> int:
    p, s = load_session(a.session)
    if a.from_doc:
        return approve_from_doc(p, s, a.session)
    if not a.order:
        print("FAIL give --from-doc or --order")
        return 2
    ids = {t["id"]: t for t in s["topics"]}
    order = [int(x) for x in a.order.split(",") if x]
    reject = [int(x) for x in a.reject.split(",") if x]
    unknown = [i for i in order + reject if i not in ids]
    if unknown:
        print(f"FAIL unknown topic id(s) {unknown}")
        return 2
    for i in order:
        ids[i]["status"] = "APPROVED"
    for i in reject:
        ids[i]["status"] = "REJECTED"
    s["order"] = order
    drop = {x for x in a.drop_clip.split(",") if x}
    found = set()
    for t in s["topics"]:
        for tab in t["tabs"]:
            if tab["kind"] == "clip" and tab.get("id") in drop:
                tab["dropped"] = True
                found.add(tab["id"])
    if drop - found:
        print(f"FAIL unknown clip id(s) {sorted(drop - found)}")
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


def cmd_clips(a: argparse.Namespace) -> int:
    p, s = load_session(a.session)
    if a.before_ruling and not a.only:   # Mike asked for this one clip by name; the rest of the list is still his to rule on
        print("FAIL --before-ruling needs --only CLIP-N: it is for one clip Mike asked for, never the whole list")
        return 2
    if not a.before_ruling:
        require_gate(s, a.session)
    out_dir = p.parent / "clips"
    bad = 0
    order_pos = {tid: i + 1 for i, tid in enumerate(s["order"])}
    for t, tab in clips_of(s, approved_only=not a.before_ruling):
        if a.only and tab["id"] != a.only:
            continue
        order_pos.setdefault(t["id"], t["id"])
        if tab.get("file") and Path(tab["file"]).is_file() and not a.force:
            print(f"SKIP {tab['id']} already captured: {tab['file']}")
            continue
        slug = re.sub(r"[^a-z0-9]+", "-", tab["label"].lower()).strip("-")[:40]
        out = out_dir / f"{order_pos[t['id']]:02d}-{tab['id']}-{slug}.mp4"
        cmd = [sys.executable, "-u", str(CAPTURE), "--url", tab["url"], "--start", tab["start"], "--end", tab["end"], "--out", str(out), "--caption", tab["caption"], "--caption-pos", tab.get("caption_pos", "bottom")]
        if tab.get("expect"):
            cmd += ["--expect", tab["expect"]]
        print(f"CAPTURE {tab['id']} {tab['start']}-{tab['end']} from {tab['url']}", flush=True)
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        ok = next((x for x in r.stdout.splitlines() if x.startswith("CLIP-INSERT-OK")), None)
        if r.returncode == 0 and ok:
            tab["file"] = str(out)
            write_player(out, tab["label"])
            m = re.search(r'words="(.*)"', ok)
            tab["heard"] = m.group(1) if m else ""
            print(ok)
        else:
            bad += 1
            print(f"CLIP-FAIL {tab['id']}: " + " | ".join(r.stdout.strip().splitlines()[-4:]))
        write_json(p, s)   # a crash mid-run keeps the clips already captured
    print(f"CLIPS done, {bad} failed")
    return 1 if bad else 0


def find_chrome():
    for c in (Path("C:/Program Files/Google/Chrome/Application/chrome.exe"), Path("C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"), Path.home() / "AppData/Local/Google/Chrome/Application/chrome.exe"):
        if c.is_file():
            return str(c)
    return shutil.which("chrome")


PLAYER = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>html,body{{margin:0;height:100%;background:#000}}video{{width:100%;height:100%;object-fit:contain;display:block;outline:none}}</style>
</head><body><video src="{src}" controls preload="auto"></video>
<script>
const v = document.querySelector('video');
v.focus();
addEventListener('keydown', e => {{
  if (e.code === 'Space' && e.target !== v) {{ e.preventDefault(); v.paused ? v.play() : v.pause(); }}
  if (e.key === 'r' || e.key === 'R') {{ v.currentTime = 0; v.pause(); }}
}});
</script></body></html>
"""


def write_player(mp4: Path, title: str) -> Path:
    """Why a page and not the bare mp4: Chrome AUTOPLAYS a video opened directly, with sound, background tabs included
    (measured 2026-11-05), so a window of clip tabs would all talk at once and be over before Mike reached them. This
    page holds on the first frame until he presses space (or clicks play). R goes back to the start."""
    page = mp4.with_suffix(".html")
    page.write_text(PLAYER.format(title=title.replace("<", ""), src=mp4.name), encoding="utf-8")
    return page


def tab_target(tab: Json) -> str | None:
    """What actually opens: an approved clip's local PLAYER page, every other tab's URL. None = not ready (a clip not
    captured yet, or a local chart still 'pending' its build)."""
    if tab["kind"] == "clip":
        f = tab.get("file")
        if not f or not Path(f).is_file():
            return None
        return write_player(Path(f).resolve(), tab["label"]).as_uri()
    return None if tab["url"].startswith("pending") else tab["url"]


def tab_targets(rows: list[tuple[int, Json, Json]]) -> list[str | None]:
    """tab_target of each row, in row order, worked out once: it looks at the disk and writes a clip's player page."""
    return [tab_target(tab) for _, _, tab in rows]


# A page that needs Mike's login or a subscription looks fine to a status code, so the text is read too.
WALL_RE = re.compile(r"log in to unlock|sign in to continue|subscribe to continue|subscribe to read|verify you are human|access denied|unusual traffic", re.I)


def check_tabs(rows: list[tuple[int, Json, Json]], shots: Path) -> int:
    from playwright.sync_api import sync_playwright
    shots.mkdir(parents=True, exist_ok=True)
    problems = 0
    with sync_playwright() as pw, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as prof:
        ctx = pw.chromium.launch_persistent_context(prof, channel="chrome", headless=True, user_agent=UA, viewport={"width": 1600, "height": 950})
        pg = ctx.new_page()
        for n, _t, tab in rows:
            target = tab_target(tab)
            if not target:
                print(f"TAB {n} NOT-READY {tab['label']}: no local file yet")
                problems += 1
                continue
            if tab["kind"] == "code":   # not a browser page: the check is that every cited line still holds its text
                stale = lint_code_tab(tab, f"tab {n}")
                print(f"TAB {n} {'STALE ' + '; '.join(stale) if stale else 'OK'} code {tab['path']}:{tab['line']}")
                problems += 1 if stale else 0
                continue
            if "x.com/" in target:
                print(f"TAB {n} SKIP x.com needs your login, not checkable here: {target}")
                continue
            try:
                r = pg.goto(target, wait_until="domcontentloaded", timeout=45000)
                pg.wait_for_timeout(5000)
                status = r.status if r else "local"
                if tab["kind"] == "clip":
                    v = pg.evaluate("() => { const v = document.querySelector('video'); return v ? {w: v.videoWidth, err: v.error && v.error.code, dur: v.duration, paused: v.paused} : null; }")
                    good = bool(v) and not v["err"] and v["w"] > 0 and v["paused"]   # loads, decodes, and waits for Mike
                    print(f"TAB {n} {'OK' if good else 'FAIL'} clip {v}")
                    problems += 0 if good else 1
                else:
                    wall = WALL_RE.search(pg.locator("body").inner_text(timeout=5000) or "")
                    state = "WALL" if wall else ("OK" if status == 200 or target.startswith("file:") else "BAD")   # a local deck has no HTTP status
                    pg.screenshot(path=str(shots / f"tab-{n:02d}.png"))
                    note = f' "{wall.group(0)}"' if wall else ""
                    print(f"TAB {n} {state} {status}{note} {pg.title()[:60]} | {target}")
                    problems += 0 if state == "OK" else 1
            except Exception as e:
                print(f"TAB {n} FAIL {type(e).__name__} {target}")
                problems += 1
        ctx.close()
    return problems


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
        chrome = find_chrome()
        if missing or not chrome:
            print(f"FAIL not opening, not ready: {missing}" if missing else "FAIL Chrome not found")
            return 1
        code_tabs = [tab for _, _, tab in rows if tab["kind"] == "code"]   # Code tabs open in VS Code at their line (Chrome would only ask what to do with a vscode:// link).
        editor = shutil.which("code") if code_tabs else None
        if code_tabs and not editor:
            print("FAIL not opening: VS Code's `code` command is not on PATH, and this session has code tabs")
            return 1
        web = [target for (_, _, tab), target in zip(rows, targets) if tab["kind"] != "code"]
        assert all_set(web)   # can't fire: `missing` read these same answers and found none of them empty
        subprocess.Popen([chrome, "--new-window"] + web)   # a NEW window in Mike's normal Chrome, so his logins apply. Never closes or restarts anything.
        for tab in code_tabs:
            assert editor   # code_tabs is not empty here, so `code` was found or this returned above
            subprocess.Popen([editor, "--goto", f"{REPO / tab['path']}:{tab['line']}"])
        print(f"OPENED {len(web)} tabs in a new Chrome window" + (f" and {len(code_tabs)} files in VS Code" if code_tabs else ""))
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
