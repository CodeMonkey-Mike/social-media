"""Render the solana slide-builder slides from containers.html (one standalone 1920x1080 frame per id).

Each id's build states come from the STATES table inside containers.html; every state is written as
<id>-<state>.png and the LAST state is also written as the base <id>.png. Title slides (title-card-*) go to
assets/title-slides/, card slides to assets/card-slides/ (comp-build.md section 10 merged layout).
OVERLAYS (a band shot alone) are written on a TRANSPARENT background into their parent id's folder.

Run: python _shot.py [id ...]     (no ids = all)
"""

import os
import sys
from typing import Protocol, cast

from playwright.sync_api import sync_playwright


class Shootable(Protocol):
    """The one Playwright Locator method used here (the type check runs without Playwright installed)."""

    def screenshot(self, *, path: str, omit_background: bool = ...) -> bytes: ...


class Page(Protocol):
    """The Playwright Page methods used here, typed locally for the same reason."""

    def goto(self, url: str) -> object: ...
    def evaluate(self, expression: str, arg: object = ...) -> object: ...
    def wait_for_timeout(self, timeout: float) -> None: ...
    def locator(self, selector: str) -> Shootable: ...

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
HTML = os.path.join(HERE, "containers.html")
FONTS = ["900 80px 'Playfair Display'", "700 30px 'DM Sans'", "600 27px 'DM Sans'", "600 30px 'JetBrains Mono'"]

FIT_JS = """(id) => {
  const f = document.getElementById(id), fr = f.getBoundingClientRect(), out = [];
  const lab = (el) => el.tagName + '.' + (typeof el.className === 'string' ? el.className : el.className.baseVal);
  for (const el of f.querySelectorAll('*')) {
    if (getComputedStyle(el).visibility === 'hidden') continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    if (r.left < fr.left - 1 || r.right > fr.right + 1 || r.top < fr.top - 1 || r.bottom > fr.bottom + 1)
      out.push('outside frame: ' + lab(el));
    if (el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflow !== 'visible')
      out.push('clipped: ' + lab(el));
  }
  const q = f.querySelector('.q');
  if (q && q.scrollWidth > q.parentElement.clientWidth) out.push('question wider than card body');
  return out;
}"""

STATES_JS = "Object.fromEntries(Object.entries(STATES).map(([k,v]) => [k, v.map(s => s[0])]))"
CLEAR_BG_JS = "document.documentElement.style.background='transparent';document.body.style.background='transparent'"


def out_dir(fid: str) -> str:
    """The folder an id's PNGs go to: title slides vs card slides."""
    return os.path.join(ASSETS, "title-slides" if fid.startswith("title-card-") else "card-slides")


def check_fit(pg: Page, fid: str) -> list[str]:
    """Every element of the frame that overflows the frame, or is clipped by its own box."""
    return cast(list[str], pg.evaluate(FIT_JS, fid))


def open_page(pg: Page) -> None:
    """Load containers.html and refuse to go on if a house font did not load."""
    pg.goto("file:///" + HTML.replace("\\", "/"))
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(1200)
    missing = [f for f in FONTS if not pg.evaluate(f'document.fonts.check("{f}")')]
    if missing:
        sys.exit(f"FONTS NOT LOADED: {missing}")


def state_names(fid: str, suf: str, last: bool) -> list[str]:
    """File names for one state: <id>-<suf>.png, plus the base <id>.png on the last state."""
    names = [f"{fid}-{suf}.png"] if suf else []
    if last:
        names.append(f"{fid}.png")
    return names


def shoot_states(pg: Page, fid: str, sufs: list[str], problems: list[str]) -> list[str]:
    """Shoot every build state of one id; fit problems are appended to `problems`."""
    d = out_dir(fid)
    os.makedirs(d, exist_ok=True)
    written: list[str] = []
    for n, suf in enumerate(sufs):
        pg.evaluate(f"applyState({fid!r}, {n})")
        problems.extend(f"{fid} {suf}: {x}" for x in check_fit(pg, fid))
        for name in state_names(fid, suf, n == len(sufs) - 1):
            path = os.path.join(d, name)
            pg.locator(f"[id='{fid}']").screenshot(path=path)
            written.append(path)
    return written


def shoot_overlay(pg: Page, oid: str, parent: str) -> str:
    """Shoot one overlay frame on a transparent background into its parent id's folder."""
    pg.evaluate(CLEAR_BG_JS)
    path = os.path.join(out_dir(parent), f"{oid}.png")
    pg.locator(f"[id='{oid}']").screenshot(path=path, omit_background=True)
    return path


def shoot_all(pg: Page, only: set[str], problems: list[str]) -> list[str]:
    """Every requested id's states, then the overlays (last: they clear the page background)."""
    states = cast(dict[str, list[str]], pg.evaluate(STATES_JS))
    overlays = cast(dict[str, str], pg.evaluate("OVERLAYS"))
    written: list[str] = []
    for fid, sufs in states.items():
        if not only or fid in only:
            written += shoot_states(pg, fid, sufs, problems)
    for oid, parent in overlays.items():
        if not only or oid in only or parent in only:
            written.append(shoot_overlay(pg, oid, parent))
    return written


def main(only: set[str]) -> None:
    problems: list[str] = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--disable-lcd-text"])  # grayscale AA: no colour fringes, card == overlay
        pg = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        open_page(pg)
        written = shoot_all(pg, only, problems)
        b.close()
    print("\n".join(written))
    if problems:
        print("FIT PROBLEMS:\n  " + "\n  ".join(problems))
        sys.exit(1)


if __name__ == "__main__":
    main(set(sys.argv[1:]))
