"""tab_check.py: checks each tab before Mike records, by loading it in a throwaway browser (cut out of discussion.py, order
D3-1, ticket T25, 2026-12-24).

discussion.py's `tabs --check` calls check_tabs, which prints one line a tab. A function that looks at one kind of tab
answers with its Found, and only check_tabs prints and counts.
"""
import re
import tempfile
from pathlib import Path
from typing import Any   # Types: the type checker's environment has no Playwright, so its page is typed Any

from code_tab_lint import lint_code_tab
from discussion_types import Json
from tab_target import tab_target

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
# A page that needs Mike's login or a subscription looks fine to a status code, so the text is read too.
WALL_RE = re.compile(r"log in to unlock|sign in to continue|subscribe to continue|subscribe to read|verify you are human|access denied|unusual traffic", re.I)

Found = tuple[str, bool]   # what is said about a tab (its line after "TAB n "), and whether the tab is fine


def check_code(tab: Json, n: int) -> Found:
    stale = lint_code_tab(tab, f"tab {n}")
    return f"{'STALE ' + '; '.join(stale) if stale else 'OK'} code {tab['path']}:{tab['line']}", not stale


def read_player(pg: Any) -> Found:
    """A clip's player page, once it is loaded."""
    v = pg.evaluate("() => { const v = document.querySelector('video'); return v ? {w: v.videoWidth, err: v.error && v.error.code, dur: v.duration, paused: v.paused} : null; }")
    good = bool(v) and not v["err"] and v["w"] > 0 and v["paused"]   # loads, decodes, and waits for Mike
    return f"{'OK' if good else 'FAIL'} clip {v}", bool(good)


def page_state(walled: bool, status: int | str, target: str) -> str:
    return "WALL" if walled else ("OK" if status == 200 or target.startswith("file:") else "BAD")   # a local deck has no HTTP status


def read_page(pg: Any, status: int | str, target: str, shot: Path) -> Found:
    """Somebody's web page, or a deck of our own, once it is loaded. Its screenshot goes to `shot`."""
    wall = WALL_RE.search(pg.locator("body").inner_text(timeout=5000) or "")
    state = page_state(bool(wall), status, target)
    pg.screenshot(path=str(shot))
    note = f' "{wall.group(0)}"' if wall else ""
    return f"{state} {status}{note} {pg.title()[:60]} | {target}", state == "OK"


def visit(pg: Any, kind: str, target: str, shot: Path) -> Found:
    """Loads the tab and reads what came up. Whatever throws on the way is one failed tab, never a stopped check."""
    try:
        r = pg.goto(target, wait_until="domcontentloaded", timeout=45000)
        pg.wait_for_timeout(5000)
        status = r.status if r else "local"
        return read_player(pg) if kind == "clip" else read_page(pg, status, target, shot)
    except Exception as e:
        return f"FAIL {type(e).__name__} {target}", False


def check_tab(pg: Any, n: int, tab: Json, shots: Path) -> Found:
    target = tab_target(tab)
    if not target:
        return f"NOT-READY {tab['label']}: no local file yet", False
    if tab["kind"] == "code":   # not a browser page: the check is that every cited line still holds its text
        return check_code(tab, n)
    if "x.com/" in target:
        return f"SKIP x.com needs your login, not checkable here: {target}", True
    return visit(pg, tab["kind"], target, shots / f"tab-{n:02d}.png")


def check_tabs(rows: list[tuple[int, Json, Json]], shots: Path) -> int:
    """Prints a line a tab -> how many have a problem. The browser's profile is an empty one, thrown away afterwards."""
    from playwright.sync_api import sync_playwright
    shots.mkdir(parents=True, exist_ok=True)
    problems = 0
    with sync_playwright() as pw, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as prof:
        ctx = pw.chromium.launch_persistent_context(prof, channel="chrome", headless=True, user_agent=UA, viewport={"width": 1600, "height": 950})
        pg = ctx.new_page()
        for n, _t, tab in rows:
            said, fine = check_tab(pg, n, tab, shots)
            print(f"TAB {n} {said}")
            problems += 0 if fine else 1
        ctx.close()
    return problems
