"""The solana video's receipt captures (C9 C11 C12 C14 C15 C17 C18 C19 C19B): headed Chrome, 1920 wide, real pixels only.
Usage: python capture_receipts.py [ids...]   (writes into ../../assets/receipts, facts into capture_log.json)"""
import contextlib
import datetime
import json
import sys
import time
from collections.abc import Callable
from io import TextIOWrapper
from pathlib import Path
from typing import Any, TypedDict, cast

from playwright.sync_api import Error, sync_playwright

HERE = Path(__file__).parent
OUT = HERE.parents[1] / "assets" / "receipts"
LOG = HERE / "capture_log.json"


class Box(TypedDict):
    x: float
    y: float
    w: float
    h: float
    text: str


class Rect(TypedDict):
    x: float
    y: float
    w: float
    h: float


class Table(TypedDict):
    table: Rect
    total: Rect
    head: list[str]
    total_cells: list[str]


Capture = tuple[list[str], dict[str, object]]
# the type check runs against a bare environment (.venv-check, no Playwright), so its objects are Any here
Page = Any
Locator = Any
Route = Any
FloatRect = dict[str, float]

# smallest visible element whose own text contains the needle; page coordinates
BOX_JS = """(needle) => {
  const norm = s => (s || '').replace(/\\s+/g, ' ').trim();
  const hits = [...document.querySelectorAll('body *')].filter(e => {
    if (['SCRIPT','STYLE','NOSCRIPT','TEMPLATE'].includes(e.tagName)) return false;
    const r = e.getBoundingClientRect();
    return r.width > 1 && r.height > 1 && norm(e.innerText).includes(needle);
  });
  hits.sort((a, b) => norm(a.innerText).length - norm(b.innerText).length);
  if (!hits.length) return null;
  let e = hits[0];
  while (getComputedStyle(e).display === 'inline') e = e.parentElement;
  const r = e.getBoundingClientRect();
  return {x: r.x + scrollX, y: r.y + scrollY, w: r.width, h: r.height, text: norm(e.innerText)};
}"""

FARSIDE_JS = """() => {
  const t = [...document.querySelectorAll('table')].find(t => t.innerText.includes('MSOL') && t.innerText.includes('Total'));
  const rows = [...t.rows];
  const total = rows.find(r => r.cells.length && r.cells[0].innerText.trim() === 'Total');
  const head = rows.find(r => r.innerText.includes('MSOL'));
  const R = e => { const r = e.getBoundingClientRect(); return {x: r.x + scrollX, y: r.y + scrollY, w: r.width, h: r.height}; };
  return {table: R(t), total: R(total), head: head.innerText.split(/\\t|\\n/).map(s => s.trim()).filter(Boolean),
          total_cells: [...total.cells].map(c => c.innerText.trim())};
}"""


def box(page: Page, needle: str) -> Box:
    found = cast("Box | None", page.evaluate(BOX_JS, needle))
    if not found:
        raise RuntimeError(f"text not on the page: {needle!r}")
    return found


def bounds(locator: Locator) -> FloatRect:
    found = locator.bounding_box()
    if found is None:
        raise RuntimeError(f"not visible: {locator}")
    return found


def clip_of(x0: float, y0: float, x1: float, y1: float) -> FloatRect:
    return {"x": x0, "y": y0, "width": x1 - x0, "height": y1 - y0}


def drop(page: Page, *selectors: str) -> None:
    page.evaluate("(s) => s.forEach(q => document.querySelectorAll(q).forEach(e => e.remove()))", list(selectors))


def shot(page: Page, name: str, clip: FloatRect) -> str:
    page.mouse.move(2, 1070)
    page.screenshot(path=str(OUT / name), full_page=True, clip=clip, timeout=90000)
    return name


def opt_out(page: Page) -> None:
    """Dismiss the solana.com cookie box if it is there."""
    with contextlib.suppress(Error):
        page.get_by_role("button", name="Opt-out").first.click(timeout=3000)
        time.sleep(1)


def c9(page: Page) -> Capture:
    drop(page, "#onetrust-consent-sdk")
    kicker = bounds(page.get_by_text("Press Release", exact=True).first)
    h1 = bounds(page.locator("h1").first)
    sub = box(page, "DTC-tokenized assets expected to be available on Solana")
    lead = box(page, "today announced plans to enable")
    cx = sub["x"] + sub["w"] / 2
    w = max(sub["w"], h1["width"]) + 100
    y1 = lead["y"] + lead["h"] + 11
    files = [shot(page, "C9-dtcc-solana-headline.png", clip_of(cx - w / 2, kicker["y"] - 34, cx + w / 2, y1))]
    return files, {"headline": page.locator("h1").first.inner_text(), "subheadline": sub["text"], "lead": lead["text"][:260]}


def c15(page: Page) -> Capture:
    drop(page, "#onetrust-consent-sdk")
    p = box(page, "20 DTC Participants (clients) have signed agreements")
    clip = clip_of(p["x"] - 36, p["y"] - 12, p["x"] + p["w"] + 36, p["y"] + p["h"] + 12)
    return [shot(page, "C15-dtcc-20-firms.png", clip)], {"paragraph": p["text"]}


def c11(page: Page) -> Capture:
    """Two 16:9 crops: date + headline + hero, then the lead-in + bullet box. Each edge sits in empty page space."""
    opt_out(page)
    meta = box(page, "November 12, 2026")
    title = bounds(page.locator("h1").first)
    lead = box(page, "Here is what the integration involves")
    line = box(page, "will connect with Solana in the second half of 2027")
    last = box(page, "made available on Solana will retain the same")
    # outer edges measured from the DOM: the hero image, the bullet card, and the blocks on either side of it
    geo = cast("dict[str, float]", page.evaluate(
        """() => {
          const R = e => { const r = e.getBoundingClientRect(); return {t: r.top + scrollY, b: r.bottom + scrollY, x: r.x + scrollX, w: r.width}; };
          const h1 = R(document.querySelector('h1'));
          const hero = [...document.querySelectorAll('img')].map(R).filter(r => r.w > 500 && r.t > h1.b)[0];
          const li = [...document.querySelectorAll('li')].find(e => e.innerText.includes('second half of 2027'));
          let card = li.parentElement;
          while (parseFloat(getComputedStyle(card).borderTopLeftRadius) === 0) card = card.parentElement;
          const c = R(card);
          const paras = [...document.querySelectorAll('p, h2, h3')].filter(e => !card.contains(e) && e.innerText.trim()).map(R);
          const lead = paras.find((r, i) => [...document.querySelectorAll('p, h2, h3')].filter(e => !card.contains(e) && e.innerText.trim())[i].innerText.includes('Here is what'));
          return {heroBottom: hero.b, cardX: c.x, cardW: c.w, cardBottom: c.b,
                  above: Math.max(...paras.filter(r => r.b <= lead.t + 1).map(r => r.b)),
                  below: Math.min(...paras.filter(r => r.t >= c.b - 1).map(r => r.t)),
                  leadTop: lead.t};
        }"""))
    cx = geo["cardX"] + geo["cardW"] / 2
    y0, y1 = meta["y"] - 34, geo["heroBottom"] + 34
    w = (y1 - y0) * 16 / 9
    head_clip = clip_of(cx - w / 2, y0, cx + w / 2, y1)
    top = geo["leadTop"] - min(30.0, (geo["leadTop"] - geo["above"]) * 0.7)
    bottom = geo["cardBottom"] + (geo["below"] - geo["cardBottom"]) * 0.7
    w = max((bottom - top) * 16 / 9, geo["cardW"] + 36)
    bullet_clip = clip_of(cx - w / 2, top, cx + w / 2, bottom)
    files = [shot(page, "C11-headline.png", head_clip), shot(page, "C11-bullets.png", bullet_clip)]
    return files, {"date_row": meta["text"], "title": page.locator("h1").first.inner_text(), "title_box": title,
                   "lead_in": lead["text"], "line": line["text"], "last_bullet": last["text"], "geo": geo,
                   "head_clip": head_clip, "bullet_clip": bullet_clip}


def c12(page: Page) -> Capture:
    """Two files: the Highlights bullet with the demo amount sits between the headline and the paragraph."""
    opt_out(page)
    meta = box(page, "November 18, 2026")
    title = bounds(page.locator("h1").first)
    intro = box(page, "Weeks of UKmaxxing")
    para = box(page, "Owned by seven of the largest US banks")
    heading = bounds(page.locator("h2", has_text="Day 1 Highlights").first)
    bottoms = cast("list[float]", page.evaluate(
        "(lim) => [...document.querySelectorAll('img')].map(i => i.getBoundingClientRect())"
        ".filter(r => r.width > 500 && r.y + scrollY < lim).map(r => r.bottom + scrollY)",
        intro["y"]))
    x1 = title["x"] + max(title["width"], intro["w"]) + 44
    head_clip = clip_of(title["x"] - 44, meta["y"] - 28, x1, max(bottoms) + 32)
    if head_clip["y"] + head_clip["height"] >= heading["y"]:
        raise RuntimeError("headline crop reaches the Highlights")
    para_clip = clip_of(para["x"] - 40, para["y"] - 14, para["x"] + para["w"] + 40, para["y"] + para["h"] + 12)
    files = [shot(page, "C12-headline.png", head_clip), shot(page, "C12-paragraph.png", para_clip)]
    return files, {"date_row": meta["text"], "paragraph": para["text"], "frame_has_1_25": "1.25" in para["text"]}


def c14(page: Page) -> Capture:
    first = box(page, "Based on publicly reported metrics")
    last = box(page, "accounts used Zelle in December")
    top = box(page, "$1.2+ trillion in payments")
    x1 = max(first["x"] + first["w"], last["x"] + last["w"]) + 4
    lefts = cast("list[float]", page.evaluate(
        "(y) => [...document.querySelectorAll('img')].map(i => i.getBoundingClientRect())"
        ".filter(r => r.width > 250 && r.bottom + scrollY > y).map(r => r.x + scrollX)",
        first["y"]))
    if lefts:  # stop short of the graphic beside the bullets
        x1 = min(min(lefts) - 6, x1 + 12)
    clip = clip_of(first["x"] - 16, first["y"] - 14, x1, last["y"] + last["h"] + 14)
    files = [shot(page, "C14-ews-zelle-stats.png", clip)]
    return files, {"intro": first["text"], "bullet_1": top["text"], "bullet_4": last["text"]}


def c17(page: Page) -> Capture:
    data = cast("Table", page.evaluate(FARSIDE_JS))
    t, tot = data["table"], data["total"]
    clip = clip_of(t["x"] - 24, t["y"] - 118, t["x"] + t["w"] + 24, tot["y"] + tot["h"] + 4)
    files = [shot(page, "C17-farside-sol-total.png", clip)]
    return files, {"tickers": data["head"], "total_row": data["total_cells"]}


def c18(page: Page) -> Capture:
    opt_out(page)
    badge = box(page, "Live on Mainnet")
    stat = box(page, "Target finality, down from 12.8 seconds")
    video = box(page, "Video: Alpenglow")
    x0 = bounds(page.locator("h1").first)["x"] - 40
    clip = clip_of(x0, badge["y"] - 32, 1920 - x0, video["y"] + video["h"] + 34)
    files = [shot(page, "C18-alpenglow-live.png", clip)]
    body = page.inner_text("body")
    activation = next((line for line in body.splitlines() if "activated in epoch" in line), "")
    return files, {"badge": badge["text"], "stat": stat["text"], "has_150ms": "~150ms" in body, "activation": activation}


def c19(page: Page) -> Capture:
    for label in ("Accept All", "Accept all", "Got it"):
        try:
            page.get_by_role("button", name=label).first.click(timeout=800)
            break
        except Error:
            continue
    page.get_by_text("3M", exact=True).first.click(timeout=8000)
    time.sleep(6)
    svg = bounds(page.locator("svg.highcharts-root").first)
    clip = clip_of(svg["x"] - 14, svg["y"] - 50, svg["x"] + svg["width"] + 6, svg["y"] + 558)
    files = [shot(page, "C19-coingecko-sol-3m.png", clip)]
    # where the two dates sit, measured from the chart itself (x-axis ticks and plot box), for the comp's markers
    axis = cast("list[dict[str, object]]", page.evaluate(
        "() => [...document.querySelectorAll('.highcharts-xaxis-labels > *')].map(t => {"
        " const r = t.getBoundingClientRect(); return {t: t.textContent.trim(), cx: r.x + r.width / 2 + scrollX}; })"))
    plot = bounds(page.locator("rect.highcharts-plot-background").first)
    body = page.inner_text("body")
    i = body.find("(3m)")
    header = body[max(0, i - 40):i + 5].replace("\n", " ")
    return files, {"clip": clip, "axis": axis, "plot": plot, "header_3m": header}


def c19b(page: Page) -> Capture:
    time.sleep(6)
    drop(page, '[class*="cookie"]', '[class*="toast"]')
    name = "C19B-tradingview-heatmap-1m.png"
    width = cast("int", page.evaluate("() => document.documentElement.clientWidth"))
    page.mouse.move(2, 1078)
    time.sleep(1)
    page.screenshot(path=str(OUT / name), clip=clip_of(0, 0, min(width, 1904), 1080), timeout=60000)
    return [name], {"selector_line": page.get_by_text("1M", exact=False).first.inner_text(), "url": page.url}


def first_party_only(route: Route) -> None:
    """Farside's table is server rendered: load its own requests only, so the ad layer never arrives."""
    if "farside.co.uk" in route.request.url.split("/")[2]:
        route.continue_()
    else:
        route.abort()


JOBS: dict[str, tuple[str, Callable[[Page], Capture], int]] = {
    "C9": ("https://www.dtcc.com/press-releases/2026/dtcc-tokenization-service-to-connect-with-solana", c9, 3),
    "C11": ("https://solana.com/news/dtcc-tokenization-service-to-connect-with-solana", c11, 3),
    "C12": ("https://solana.com/news/day-1-at-breakpoint-2026-mainnet-1-0-zelle-and-londons-crypto-moment", c12, 4),
    "C14": ("https://www.earlywarning.com/press-release/zelle-posts-20-growth-12-trillion-sent-far-outpacing-consumer-spending-and-cementing", c14, 5),
    "C15": ("https://www.dtcc.com/press-releases/2026/dtcc-tokenization-service-goes-live", c15, 3),
    "C17": ("https://farside.co.uk/sol/", c17, 3),
    "C18": ("https://solana.com/upgrades/alpenglow", c18, 3),
    "C19": ("https://www.coingecko.com/en/coins/solana", c19, 3),
    "C19B": ("https://www.tradingview.com/heatmap/crypto/#%7B%22dataSource%22%3A%22Crypto%22%2C%22blockColor%22%3A%22Perf.1M%22%2C%22blockSize%22%3A%22market_cap_calc%22%7D", c19b, 2),
}


def main(ids: list[str]) -> None:
    if isinstance(sys.stdout, TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    OUT.mkdir(parents=True, exist_ok=True)
    log = cast("dict[str, object]", json.loads(LOG.read_text(encoding="utf-8"))) if LOG.exists() else {}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, channel="chrome",
                                    args=["--disable-blink-features=AutomationControlled", "--window-position=0,0"])
        for rid in ids:
            url, capture, scale = JOBS[rid]
            ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=scale, locale="en-US")
            page = ctx.new_page()
            try:
                if rid == "C17":
                    page.route("**/*", first_party_only)
                resp = page.goto(url, wait_until="domcontentloaded", timeout=60000)
                time.sleep(7)
                files, facts = capture(page)
                stamp = datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
                log[rid] = {"status": resp.status if resp else None, "files": files, "facts": facts, "captured": stamp}
                print("OK  ", rid, files, json.dumps(facts, ensure_ascii=False)[:1500])
            except (Error, RuntimeError) as e:
                print("FAIL", rid, "::", str(e)[:600])
            ctx.close()
        browser.close()
    LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:] or list(JOBS))
