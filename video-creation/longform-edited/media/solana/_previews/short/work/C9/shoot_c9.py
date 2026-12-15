import sys, time, json
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
URL = "https://www.dtcc.com/press-releases/2026/dtcc-tokenization-service-to-connect-with-solana"
UA = "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Mobile Safari/537.36"
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, channel="chrome")
    pg = b.new_page(viewport={"width": 432, "height": 768}, device_scale_factor=2.5, is_mobile=True, has_touch=True, user_agent=UA)
    r = pg.goto(URL, wait_until="domcontentloaded", timeout=60000)
    time.sleep(8)
    print("status", r.status, "title", pg.title())
    for label in ["Accept All Cookies", "Accept All", "Accept", "I Agree", "Got it"]:
        try:
            el = pg.get_by_role("button", name=label, exact=False).first
            if el.is_visible(timeout=500):
                el.click(timeout=1500); print("clicked", label); time.sleep(1.5); break
        except Exception:
            pass
    pg.screenshot(path="raw-432.png")
    print(pg.evaluate("""() => {
      const walk=(e,d,out)=>{ if(d>5) return; const r=e.getBoundingClientRect(); if(!r.height || r.top>1000) return;
        out.push('  '.repeat(d)+e.tagName+'.'+String(e.className).slice(0,70)+' y='+Math.round(r.top)+' h='+Math.round(r.height));
        for(const c of e.children) walk(c,d+1,out); };
      const out=[]; const h=document.querySelector('h1'); let m=h; while(m.parentElement && !/masthead( |$)/.test(String(m.className))) m=m.parentElement;
      walk(m,0,out); walk(m.nextElementSibling,0,out);
      const s=getComputedStyle(h); out.push('h1 '+s.fontSize+' '+s.lineHeight);
      return out.join('\\n');
    }"""))
    b.close()
