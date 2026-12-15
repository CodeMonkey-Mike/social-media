"""Mobile-view rebuild of receipt C9 for the short (1080x1920 = 432x768 CSS at 2.5x). Spacing-only CSS on the live page; then the
16:9 comp's highlight + date chip laid on the real pixels."""
import sys, time, json, datetime
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
PROJ = HERE.parents[3]
OUT = PROJ / "assets" / "short" / "vertical-cards" / "C9-dtcc-solana-headline-v.png"
URL = "https://www.dtcc.com/press-releases/2026/dtcc-tokenization-service-to-connect-with-solana"
UA = "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Mobile Safari/537.36"
CSS = """
.masthead-breadcrumbs, .page-detail-masthead__share { display:none !important }
.page-detail-masthead__layout { margin-top:0 !important; padding-top:0 !important }
.page-detail-masthead__surface { padding-top:28px !important; padding-bottom:24px !important; min-height:0 !important }
.page-detail-masthead__outer, .page-detail-masthead__container, .page-detail-masthead { padding-bottom:0 !important; margin-bottom:0 !important; min-height:0 !important }
.rich-text-block__inner { padding-top:0 !important; margin-top:0 !important }
.content-item--richtextblock, .rich-text-block { padding-top:0 !important; margin-top:0 !important }
"""
JS_RECTS = """() => {
  const k = 2.5, box = r => [r.left*k, r.top*k, r.right*k, r.bottom*k].map(Math.round);
  const em = [...document.querySelectorAll('.rtf em')].find(e => e.innerText.startsWith('DTC-tokenized'));
  const rg = document.createRange(); rg.selectNodeContents(em);
  const p = em.closest('p'); let n = p.nextElementSibling; while (n && !n.innerText.trim()) n = n.nextElementSibling;
  const h = document.querySelector('h1');
  return { eyebrow: box(document.querySelector('.page-detail-masthead__eyebrow').getBoundingClientRect()),
    h1: box(h.getBoundingClientRect()), h1_text: h.innerText,
    date: box(document.querySelector('.page-detail-masthead__meta').getBoundingClientRect()),
    date_text: document.querySelector('.page-detail-masthead__meta').innerText.trim(),
    masthead: box(document.querySelector('.page-detail-masthead').getBoundingClientRect()),
    sub_lines: [...rg.getClientRects()].map(box), sub_text: em.innerText, body: box(n.getBoundingClientRect()) };
}"""

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, channel="chrome")
    pg = b.new_page(viewport={"width": 432, "height": 768}, device_scale_factor=2.5, is_mobile=True, has_touch=True, user_agent=UA)
    r = pg.goto(URL, wait_until="domcontentloaded", timeout=60000)
    time.sleep(8)
    print("status", r.status, pg.title())
    for label in ["Accept All Cookies", "Accept All"]:
        try:
            el = pg.get_by_role("button", name=label, exact=False).first
            if el.is_visible(timeout=1500):
                el.click(timeout=1500); time.sleep(2); break
        except Exception:
            pass
    pg.evaluate("(css) => { const s=document.createElement('style'); s.textContent=css; document.head.appendChild(s); }", CSS)
    time.sleep(1.5)
    pg.evaluate("window.scrollTo(0,0)")
    g = pg.evaluate(JS_RECTS)
    # spacing only: the sub-headline sits one chip-height under the grey header, the body starts under the caption zone
    top = g["sub_lines"][0][1]; want_top = g["masthead"][3] + 185
    pg.evaluate("""([d]) => { const em=[...document.querySelectorAll('.rtf em')].find(e=>e.innerText.startsWith('DTC-tokenized'));
        em.closest('p').style.paddingTop = ((parseFloat(getComputedStyle(em.closest('p')).paddingTop)||0) + d) + 'px'; }""", [(want_top - top) / 2.5])
    g = pg.evaluate(JS_RECTS)
    gap = 1650 - g["body"][1]
    pg.evaluate("""([d]) => { const em=[...document.querySelectorAll('.rtf em')].find(e=>e.innerText.startsWith('DTC-tokenized'));
        let n=em.closest('p').nextElementSibling; while(n && !n.innerText.trim()) n=n.nextElementSibling;
        n.style.marginTop = ((parseFloat(getComputedStyle(n).marginTop)||0) + d) + 'px'; }""", [gap / 2.5])
    time.sleep(0.8)
    g = pg.evaluate(JS_RECTS)
    print("band", pg.evaluate("""() => [462,440].map(y => document.elementsFromPoint(300, y).slice(0,6).map(e => {
        const s=getComputedStyle(e), a=getComputedStyle(e,'::after'), b=getComputedStyle(e,'::before');
        return [e.tagName, String(e.className).slice(0,60), s.backgroundColor, s.opacity, s.backgroundImage.slice(0,60), b.content, b.backgroundColor, a.content, a.backgroundColor]; }))"""))
    lines = pg.evaluate("""() => { const em=[...document.querySelectorAll('.rtf em')].find(e=>e.innerText.startsWith('DTC-tokenized'));
        let n=em.closest('p').nextElementSibling; while(n && !n.innerText.trim()) n=n.nextElementSibling;
        const rg=document.createRange(); rg.selectNodeContents(n); return [...rg.getClientRects()].map(r=>[Math.round(r.top*2.5),Math.round(r.bottom*2.5)]); }""")
    cut = min([t for t, bt in lines if bt > 1900] or [1920])
    pg.screenshot(path=str(HERE / "C9-page-bare.png"))
    stamp = datetime.datetime.now().astimezone().isoformat(timespec="seconds")

    # the 16:9 comp's treatment: #ffe14d multiply wipe on the sub-headline + the purple-ringed date chip
    hl = "".join(
        f'<div style="position:absolute;left:{x0-10}px;top:{y0-(y1-y0)*0.08:.0f}px;width:{x1-x0+20}px;height:{(y1-y0)*1.16:.0f}px;'
        f'background:#ffe14d;mix-blend-mode:multiply;border-radius:8px"></div>' for x0, y0, x1, y1 in g["sub_lines"])
    chip_mid = (g["masthead"][3] + g["sub_lines"][0][1]) // 2
    html = f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@600&display=block" rel="stylesheet">
<style>html,body{{margin:0;width:1080px;height:1920px;overflow:hidden}}
.chip{{position:absolute;left:50px;top:{chip_mid}px;transform:translateY(-50%);font:600 40px/1.2 'JetBrains Mono',monospace;color:#fff;
white-space:nowrap;padding:16px 38px;border-radius:100px;background:rgba(8,6,14,.92);border:2px solid #9945FF;
box-shadow:0 0 0 1px rgba(153,69,255,.25),0 0 34px rgba(153,69,255,.45),0 14px 30px rgba(0,0,0,.35)}}</style></head><body>
<img src="C9-page-bare.png" style="position:absolute;left:0;top:0;width:1080px;height:1920px">{hl}
<div style="position:absolute;left:0;top:{cut-4}px;width:1080px;height:{1924-cut}px;background:#fff"></div>
<div class="chip">NOVEMBER 12, 2026</div></body></html>"""
    (HERE / "compose.html").write_text(html, encoding="utf-8")
    c = b.new_page(viewport={"width": 1080, "height": 1920})
    c.goto((HERE / "compose.html").as_uri(), wait_until="networkidle")
    c.evaluate("document.fonts.ready")
    print("chip font loaded", c.evaluate("document.fonts.check(\"600 40px 'JetBrains Mono'\")"))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    c.screenshot(path=str(OUT))
    b.close()
g["captured"] = stamp
(HERE / "C9-geometry.json").write_text(json.dumps(g, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(g, ensure_ascii=False)); print(OUT)
