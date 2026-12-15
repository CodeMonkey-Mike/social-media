"""solana chart kit: the shared CSS / JS / SVG defs, the HTML helpers, the state builder, the page and the screenshot.

Used by the chart modules (_charts_t1, _chart_c5, _charts_t2) and the driver _build.py. Theme: container-canonical.css +
accents/solana.css inlined so every HTML is standalone, DARK; the lit colour comes from the frame class (ch-purple,
ch-green, ch-grad = the chapter accent of the beat).
"""
import json
import math
from pathlib import Path
from typing import TypedDict

HERE = Path(__file__).resolve().parent
PROJ = HERE.parents[1]
CHARTS = PROJ / "assets" / "charts"
DIAG = PROJ / "assets" / "diagrams"
CR = PROJ.parents[1] / "skills" / "container-reference"

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700;900&family=DM+Sans:opsz,wght@9..40,300..900'
         '&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">')

KIT = r"""
/* ===== solana chart kit (chart-builder): MoGraph tiles / discs / chips / rings, set in the house type ===== */
body{background:#000;margin:0}
.frame.cx{display:block;padding:0;margin:0 0 40px 0}
.frame.cx>.stage{position:relative;width:1920px;height:1080px;z-index:1}
.ch-purple{--lit:#9945FF;--lit-rgb:153,69,255;--lit-text:#B47EFF}
.ch-green{--lit:#14F195;--lit-rgb:20,241,149;--lit-text:#14F195}
.ch-grad{--lit:#9945FF;--lit-rgb:153,69,255;--lit-text:#B47EFF}
.ab{position:absolute;box-sizing:border-box}
.off{opacity:0!important}
.hdr{position:absolute;left:110px;top:62px}
.hdr .ey{margin-bottom:16px}
.hdr h1{font-size:68px;line-height:1.08;white-space:nowrap}
.hdr .divider{margin:22px 0 0}
.cx .hl{color:var(--lit-text)}
.cx .g{color:#14F195}.cx .pu{color:#B47EFF}
.src{position:absolute;left:110px;top:1024px;font-family:'JetBrains Mono',monospace;font-weight:400;font-size:17px;color:#848895;white-space:nowrap}
/* tiles: glossy rounded glass, outer glow when lit */
.tile{border-radius:22px;border:2px solid #2E2350;color:#fff;
  background:linear-gradient(180deg,rgba(255,255,255,.075) 0%,rgba(255,255,255,.02) 42%,rgba(255,255,255,0) 100%),#0D0B13;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.10),0 18px 44px rgba(0,0,0,.6);
  display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.tile.left{align-items:flex-start;text-align:left;padding:0 26px}
.tile.lit{border-color:var(--lit);box-shadow:inset 0 1px 0 rgba(255,255,255,.16),inset 0 0 46px rgba(var(--lit-rgb),.16),0 0 0 1px rgba(var(--lit-rgb),.5),0 0 48px rgba(var(--lit-rgb),.42),0 18px 44px rgba(0,0,0,.6)}
.tile.hot{border-color:var(--lit);box-shadow:inset 0 1px 0 rgba(255,255,255,.2),inset 0 0 64px rgba(var(--lit-rgb),.28),0 0 0 2px rgba(var(--lit-rgb),.85),0 0 90px rgba(var(--lit-rgb),.72),0 18px 44px rgba(0,0,0,.6)}
.tile.ghost{background:rgba(255,255,255,.012);border:2px dashed #3D2E66;box-shadow:none}
.tile.dim{opacity:.45}
.tile.live{border-color:rgba(20,241,149,.75);box-shadow:inset 0 1px 0 rgba(255,255,255,.14),inset 0 0 40px rgba(20,241,149,.10),0 0 0 1px rgba(20,241,149,.35),0 0 36px rgba(20,241,149,.30),0 18px 44px rgba(0,0,0,.6)}
.tile.sol{border:2px solid transparent;
  background:linear-gradient(180deg,rgba(255,255,255,.09),rgba(255,255,255,0) 55%) padding-box,linear-gradient(#0D0B13,#0D0B13) padding-box,linear-gradient(90deg,#9945FF,#5497D5 55%,#14F195) border-box;
  box-shadow:0 0 46px rgba(153,69,255,.5),0 0 80px rgba(20,241,149,.20),inset 0 0 40px rgba(153,69,255,.14)}
.tile.sol.hot{box-shadow:0 0 0 2px rgba(180,126,255,.55),0 0 90px rgba(153,69,255,.85),0 0 130px rgba(20,241,149,.42),inset 0 0 60px rgba(153,69,255,.30)}
/* discs: coins with a glossy face and a rim */
.disc{border-radius:50%;border:5px solid #3D2E66;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;
  background:radial-gradient(circle at 34% 26%,rgba(255,255,255,.22) 0%,rgba(255,255,255,.04) 34%,rgba(255,255,255,0) 58%),radial-gradient(circle at 50% 62%,#1B1530 0%,#08070D 78%);
  box-shadow:inset 0 0 0 7px rgba(255,255,255,.035),inset 0 -14px 30px rgba(0,0,0,.65),0 16px 36px rgba(0,0,0,.65)}
.disc::before{content:"";position:absolute;inset:11px;border-radius:50%;border:1.5px solid rgba(255,255,255,.10)}
.disc.lit{border-color:var(--lit);box-shadow:inset 0 0 0 7px rgba(var(--lit-rgb),.10),inset 0 0 44px rgba(var(--lit-rgb),.28),0 0 0 2px rgba(var(--lit-rgb),.35),0 0 54px rgba(var(--lit-rgb),.55),0 16px 36px rgba(0,0,0,.65)}
.disc.hot{border-color:var(--lit);box-shadow:inset 0 0 0 7px rgba(var(--lit-rgb),.18),inset 0 0 60px rgba(var(--lit-rgb),.45),0 0 0 3px rgba(var(--lit-rgb),.7),0 0 100px rgba(var(--lit-rgb),.85),0 16px 36px rgba(0,0,0,.65)}
.disc.ghost{background:transparent;border:3px dashed #3D2E66;box-shadow:none}
.disc.litp{border-color:#9945FF;box-shadow:inset 0 0 0 7px rgba(153,69,255,.10),inset 0 0 44px rgba(153,69,255,.28),0 0 0 2px rgba(153,69,255,.35),0 0 54px rgba(153,69,255,.55),0 16px 36px rgba(0,0,0,.65)}
.disc.ghost::before{display:none}
.disc.rest{opacity:.55}
.disc.dim{opacity:.4}
.disc.ghost .lb{opacity:.42}
/* chips */
.chip{display:inline-flex;align-items:center;gap:10px;padding:7px 18px;border-radius:100px;font-family:'DM Sans',sans-serif;font-weight:700;font-size:20px;
  letter-spacing:.08em;text-transform:uppercase;white-space:nowrap;border:1.5px solid #2E2350;color:#fff;background:rgba(14,12,20,.85);line-height:1.2}
.chip .m,.m{font-family:'JetBrains Mono',monospace;font-weight:600;letter-spacing:0}
.chip.live{background:rgba(20,241,149,.13);border-color:rgba(20,241,149,.62);color:#14F195}
.chip.live::before{content:"";width:11px;height:11px;border-radius:50%;background:#14F195;box-shadow:0 0 12px #14F195;flex:none}
.chip.plan{background:rgba(153,69,255,.07);border:1.5px dashed #9945FF;color:#CA9FF5}
.chip.dimc{border-color:#3D2E66;color:#848895;background:transparent}
.chip.on{border-color:var(--lit);color:#fff;background:rgba(var(--lit-rgb),.24);box-shadow:0 0 26px rgba(var(--lit-rgb),.55)}
/* type */
.lb{font-family:'DM Sans',sans-serif;font-weight:800;text-transform:uppercase;letter-spacing:.05em;color:#fff;line-height:1.06;white-space:nowrap}
.lb2{font-family:'DM Sans',sans-serif;font-weight:600;text-transform:uppercase;letter-spacing:.08em;color:#ABABBA;white-space:nowrap;line-height:1.2}
.num .dt{margin:0 -.17em}
.num .sp{margin-right:-.3em}
.num{font-family:'JetBrains Mono',monospace;font-weight:600;letter-spacing:-.03em;color:var(--lit-text);text-shadow:0 0 34px rgba(var(--lit-rgb),.55);line-height:1;white-space:nowrap}
.glowt{text-shadow:0 0 22px rgba(255,255,255,.28)}
.dimt{opacity:.36}
.on.lb2{color:var(--lit-text);text-shadow:0 0 18px rgba(var(--lit-rgb),.6)}
/* glass panel */
.glass{border-radius:26px;border:1.5px solid #2E2350;background:rgba(14,12,20,.78);box-shadow:0 0 0 1px rgba(153,69,255,.10),0 24px 60px rgba(0,0,0,.55);overflow:hidden}
.glass .topacc{position:absolute;left:0;right:0;top:0;height:3px;background:linear-gradient(90deg,var(--lit),rgba(0,0,0,0) 70%)}
/* svg layers */
svg.L{position:absolute;left:0;top:0;overflow:visible}
.w{fill:none;stroke:#3D2E66;stroke-width:4;stroke-linecap:round}
.w.lit{stroke:var(--lit);filter:url(#gl)}
.w.live{stroke:#14F195;filter:url(#gl)}
.w.dash{stroke-dasharray:14 12}
.w.chain{stroke-dasharray:3 13;stroke-width:9}
.w.dim{opacity:.6}
.pkg{fill:var(--lit);opacity:.55;filter:url(#bl8)}
.pkg.gr{fill:#14F195}
.pkc{fill:#fff}
"""

JS = r"""
const tpl=document.getElementById('tpl');
STATES.forEach(s=>{
  const f=document.createElement('div');
  f.className='frame cx '+s.frame+' '+(s.fx||'');
  f.id=CHART+'-'+s.id;
  const st=tpl.content.firstElementChild.cloneNode(true);
  f.appendChild(st);
  st.querySelectorAll('[data-k]').forEach(el=>{
    const k=el.dataset.k;
    if(!s.on.includes(k)) el.classList.add('off');
    const c=s.cls[k];
    if(c) c.split(' ').filter(Boolean).forEach(x=>el.classList.add(x));
  });
  document.body.appendChild(f);
});
"""

SVG_DEFS = """<defs>
<filter id="gl" filterUnits="userSpaceOnUse" x="-200" y="-200" width="2320" height="1480"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="gl2" filterUnits="userSpaceOnUse" x="-200" y="-200" width="2320" height="1480"><feGaussianBlur stdDeviation="10" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="bl8" filterUnits="userSpaceOnUse" x="-200" y="-200" width="2320" height="1480"><feGaussianBlur stdDeviation="8"/></filter>
<linearGradient id="solg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#9945FF"/><stop offset=".55" stop-color="#5497D5"/><stop offset="1" stop-color="#14F195"/></linearGradient>
<radialGradient id="tokg" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#E9DBFF"/><stop offset=".35" stop-color="#B47EFF"/><stop offset="1" stop-color="#4A1C99"/></radialGradient>
<radialGradient id="tokgg" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#D9FFF0"/><stop offset=".35" stop-color="#14F195"/><stop offset="1" stop-color="#05603B"/></radialGradient>
<pattern id="dotsg" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="9" cy="9" r="2.3" fill="#14F195" fill-opacity=".30"/></pattern>
</defs>"""


class State(TypedDict):
    """One still: the keys shown, the extra classes per key, the frame classes."""
    id: str
    on: list[str]
    cls: dict[str, str]
    frame: str
    fx: str


Opts = dict[str, str | bool]
Step = tuple[str, list[str], dict[str, str], Opts | None]
Built = tuple[Path, str, str, list[State]]


# ---------------------------------------------------------------- helpers
def S(x: float, y: float, w: float | None = None, h: float | None = None, extra: str = "") -> str:
    s = f"left:{x}px;top:{y}px;"
    if w is not None:
        s += f"width:{w}px;"
    if h is not None:
        s += f"height:{h}px;"
    return s + extra


def N(t: str) -> str:
    """big mono number with a tight decimal point"""
    return t.replace(".", '<span class="dt">.</span>')


def el(k: str, cls: str, style: str, inner: str = "", tag: str = "div") -> str:
    ka = f' data-k="{k}"' if k else ""
    return f'<{tag} class="ab {cls}"{ka} style="{style}">{inner}</{tag}>'


def hdr(k: str, ey: str, h1: str | None = None) -> str:
    h = f'<h1 class="sm">{h1}</h1>' if h1 else ""
    return f'<div class="hdr" data-k="{k}"><div class="ey">{ey}</div>{h}<div class="divider"></div></div>'


def src(k: str, text: str) -> str:
    return f'<div class="src" data-k="{k}">{text}</div>'


def disc(k: str, cx: float, cy: float, r: float, inner: str, cls: str = "lit", extra: str = "") -> str:
    return el(k, f"disc {cls}", S(cx - r, cy - r, 2 * r, 2 * r, extra), inner)


def svg(inner: str, z: int = 0) -> str:
    return (f'<svg class="L" width="1920" height="1080" viewBox="0 0 1920 1080" style="z-index:{z}">{SVG_DEFS}{inner}</svg>')


def ring(k: str, cx: float, cy: float, r: float, sw: float, frac: float = 1.0, cls: str = "", color: str = "var(--lit)") -> str:
    c = 2 * math.pi * r
    off = c * (1 - frac)
    return (f'<circle data-k="{k}" class="{cls}" cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-dasharray="{c:.2f}" stroke-dashoffset="{off:.2f}" transform="rotate(-90 {cx} {cy})" '
            f'style="filter:url(#gl)"/>')


def track(cx: float, cy: float, r: float, sw: float, k: str = "") -> str:
    ka = f'data-k="{k}" ' if k else ""
    return f'<circle {ka}cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#2E2350" stroke-width="{sw}"/>'


def packet(k: str, x: float, y: float, green: bool = False, r: float = 7) -> str:
    g = " gr" if green else ""
    return f'<g data-k="{k}"><circle class="pkg{g}" cx="{x}" cy="{y}" r="{r*2.3:.1f}"/><circle class="pkc" cx="{x}" cy="{y}" r="{r}"/></g>'


def keys(prefix: str, n: int, start: int = 0) -> list[str]:
    """['b0', 'b1', ...]: the numbered keys of a group."""
    return [f"{prefix}{i}" for i in range(start, n)]


def keymap(prefix: str, n: int, cls: str, start: int = 0) -> dict[str, str]:
    """{'b0': cls, 'b1': cls, ...}: one class on every numbered key of a group."""
    return dict.fromkeys(keys(prefix, n, start), cls)


def build_states(seq: list[Step]) -> list[State]:
    """seq rows: (state_id, keys_to_add (prefix '-' removes), {key: classes} (replaces; '' clears), opts).
    opts: frame=<ch-*>, fx=<extra frame classes>, reset=True (start from nothing)."""
    on: list[str] = []
    cl: dict[str, str] = {}
    out: list[State] = []
    frame, fx = "ch-purple", ""
    for sid, add, cls, opts in seq:
        opts = opts or {}
        if opts.get("reset"):
            on, cl = [], {}
        for k in add:
            if k.startswith("-"):
                if k[1:] in on:
                    on.remove(k[1:])
            elif k not in on:
                on.append(k)
        for k, v in (cls or {}).items():
            cl[k] = v
        frame = str(opts.get("frame", frame))
        fx = str(opts.get("fx", fx if not opts.get("reset") else ""))
        out.append(State(id=sid, on=list(on), cls=dict(cl), frame=frame, fx=fx))
    return out


def motion_ref(states: list[State], base: str, extra: list[str], name: str) -> State:
    """A look-reference still: the base state plus the comp-drawn overlay keys (NOT a swap base)."""
    b = next(s for s in states if s["id"] == base)
    return State(id=name, on=b["on"] + extra, cls=dict(b["cls"]), frame=b["frame"], fx=b["fx"])


def page(chart_id: str, title: str, body: str, states: list[State], note: str) -> str:
    css = (CR / "container-canonical.css").read_text(encoding="utf-8")
    acc = (CR / "accents" / "solana.css").read_text(encoding="utf-8")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{chart_id} | {title} | solana</title>
{FONTS}
<!-- {note} -->
<style>
/* ===== container-canonical.css (locked, inlined) ===== */
{css}
/* ===== accents/solana.css (the video's accent, inlined) ===== */
{acc}
{KIT}
</style></head>
<body>
<template id="tpl"><div class="stage">
{body}
</div></template>
<script>
const CHART={json.dumps(chart_id)};
const STATES={json.dumps(states, ensure_ascii=False)};
{JS}
</script>
</body></html>
"""


FONT_LOAD = """() => Promise.all([
            document.fonts.load('900 70px "Playfair Display"'), document.fonts.load('700 70px "Playfair Display"'),
            document.fonts.load('800 40px "DM Sans"'), document.fonts.load('900 40px "DM Sans"'), document.fonts.load('600 40px "DM Sans"'),
            document.fonts.load('400 40px "DM Sans"'), document.fonts.load('700 40px "DM Sans"'),
            document.fonts.load('600 40px "JetBrains Mono"'), document.fonts.load('700 40px "JetBrains Mono"'),
            document.fonts.load('400 40px "JetBrains Mono"')]).then(()=>document.fonts.ready)"""
FONT_CHECK = """() => ['900 70px "Playfair Display"','800 40px "DM Sans"','600 40px "JetBrains Mono"'].map(f=>document.fonts.check(f))"""


def shoot(html: Path, ids: list[str]) -> list[Path]:
    """Screenshot every state frame (by id) of one HTML to <id>.png beside it, fonts loaded first."""
    from playwright.sync_api import sync_playwright
    out: list[Path] = []
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        pg.goto(html.as_uri())
        pg.evaluate(FONT_LOAD)
        ok = pg.evaluate(FONT_CHECK)
        if not all(ok):
            raise SystemExit(f"fonts not loaded: {ok}")
        pg.wait_for_timeout(400)
        for fid in ids:
            p_ = html.parent / f"{fid}.png"
            pg.locator(f"#{fid}").screenshot(path=str(p_))
            out.append(p_)
        br.close()
    return out
