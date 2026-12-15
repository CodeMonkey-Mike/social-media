"""solana SHORT: C3 (state A) and C6 (state B, "lit") rebuilt NATIVE 1080x1920 (chart-builder, 16:9-sourced short).

Same charts as assets/charts/C3.html and assets/diagrams/C6.html: the same kit (assets/charts/_kit.py: container-canonical.css +
accents/solana.css inlined, DARK, the same tiles / discs / chips / rings / packet look), the same words, numbers and lit colours
(C3 = CH1 purple #9945FF, C6 = CH5 purple to green). Only the LAYOUT reflows for portrait, never squeezed:
  C3: header -> the DTCC disc + ring centred -> the 114T / IN CUSTODY / WALL STREET'S ASSETS stack under it (flush left as a
      group, the group centred, so a count-up never re-centres), all ABOVE the short's caption band (y ~1420-1600); source below.
  C6: the left-to-right rail becomes a top-to-bottom rail down the centre (oldest at the top, the arrow points down), rungs
      alternate left / right the way the 16:9 alternates above / below; legend + sources below the caption band.
No number is introduced here: every value is the 16:9 chart's (DATA.md section 1 T2; section 2 pillar 5).

Writes (the s_vertical_cards contract is ONE still per asset, the top-level <id>-<slug>-v.png):
  vertical-cards/C3-a-payoff-v.png                       THE overlay still for C3 (the payoff of state A)
  vertical-cards/C3-states/C3-a-{start,mid,payoff}-v.png  the three state-A states, for a state swap if the comp wants one
  vertical-cards/C6-lit-v.png                            THE overlay still for C6 (state B, the packet resting at the DTCC rung)
  vertical-cards/C3-a-v.html, C6-lit-v.html               the standalone 1080x1920 sources

Run:  python -B assets/short/vertical-cards/_build_vcards.py   (from the project folder; -B keeps __pycache__ out of assets/)
"""
import json
import sys
from pathlib import Path
from typing import TypedDict, cast

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
PROJ = HERE.parents[2]
sys.path.insert(0, str(PROJ / "assets" / "charts"))
import _kit as K  # noqa: E402
from _charts_t2 import C6_CSS, RUNGS  # noqa: E402

W, H = 1080, 1920


class State(TypedDict):
    """One still, the same shape as the kit's State (_kit.py): the keys shown, the extra classes per key, the frame classes."""
    id: str
    on: list[str]
    cls: dict[str, str]
    frame: str
    fx: str


Step = tuple[str, list[str], dict[str, str], dict[str, str | bool] | None]

VCSS = r"""
/* ---- portrait reflow (layout + sizes only; every token is the locked stylesheet's + the solana accent's) ---- */
.frame.cx.v{width:1080px;height:1920px}
.frame.cx.v>.stage{width:1080px;height:1920px}
.v .hdr{left:80px;top:140px}
.v .hdr .ey{font-size:27px;margin-bottom:16px}
.v .hdr h1{font-size:84px;line-height:1.04}
.v .hdr .divider{margin:28px 0 0}
.v .src{left:80px;top:auto;bottom:150px;width:920px;white-space:normal;font-size:20px;line-height:1.5}
.v .grp>div{display:block;width:max-content}
.v .rlv{position:absolute;width:420px;transform:translateY(-50%)}
.v .rlv.L{text-align:right}
.v .rlv.R{text-align:left}
"""

DEFS_V = K.SVG_DEFS.replace('width="2320" height="1480"', 'width="1480" height="2320"')


def vpage(chart_id: str, title: str, body: str, states: list[State], note: str) -> str:
    """The kit's standalone page with the portrait reflow CSS appended after the locked stylesheet + the accent + the kit."""
    html = str(K.page(chart_id, title, body, states, note))
    assert html.count("</style></head>") == 1
    return html.replace("</style></head>", VCSS + "</style></head>")


def svgv(inner: str, z: int = 0) -> str:
    return f'<svg class="L" width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="z-index:{z}">{DEFS_V}{inner}</svg>'


def vstates(seq: list[Step]) -> list[State]:
    """build_states with the portrait frame class on every state."""
    out = cast(list[State], K.build_states(seq))
    for s in out:
        s["fx"] = (s["fx"] + " v").strip()
    return out


def measure(html: Path, js: str) -> float:
    """One number measured in the loaded 1080x1920 page (fonts loaded first), e.g. a group's width."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto(html.as_uri())
        pg.evaluate(K.FONT_LOAD)
        pg.wait_for_timeout(400)
        got = float(pg.evaluate(js))
        br.close()
    return got


def shoot(html: Path, shots: list[tuple[str, Path]]) -> None:
    """Screenshot frames (by id) of one 1080x1920 HTML, fonts loaded and checked first."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto(html.as_uri())
        pg.evaluate(K.FONT_LOAD)
        ok = pg.evaluate(K.FONT_CHECK)
        if not all(ok):
            raise SystemExit(f"fonts not loaded: {ok}")
        pg.wait_for_timeout(400)
        for fid, out in shots:
            out.parent.mkdir(parents=True, exist_ok=True)
            pg.locator(f"#{fid}").screenshot(path=str(out))
        br.close()


# ---------------------------------------------------------------- C3, state A (CH1 purple)
C3_CX, C3_CY, C3_R, C3_RING = 540, 668, 190, 240     # disc r190 (16:9 r200), ring r240 stroke 18 (16:9 r252): the group fits above the band
C3_GY = 960                                          # top of the number stack


def c3_body(gx: int) -> str:
    b = [K.hdr("hdr", "DTCC &middot; ITS OWN 2025 FIGURES", 'The scale of <span class="hl">DTCC</span>')]
    b.append(svgv(K.track(C3_CX, C3_CY, C3_RING, 18, "rtrack") + K.ring("rfill", C3_CX, C3_CY, C3_RING, 18, 1.0)))
    b.append(K.disc("disc", C3_CX, C3_CY, C3_R, '<div class="lb" style="font-size:82px;font-weight:900;letter-spacing:.04em">DTCC</div>'))
    b.append(f'<div class="ab grp" style="left:{gx}px;top:{C3_GY}px">'
             '<div data-k="n114" class="num" style="font-size:236px">114T</div>'
             '<div data-k="lcust" class="lb glowt" style="font-size:72px;margin:18px 0 0 10px">IN CUSTODY</div>'
             '<div data-k="lassets" class="lb2" style="font-size:40px;color:#fff;border-left:4px solid var(--lit);padding-left:20px;'
             'margin:26px 0 0 12px">WALL STREET&rsquo;S ASSETS</div></div>')
    b.append(K.src("src", "Source: DTCC press release, November&nbsp;12,&nbsp;2026, &ldquo;About&nbsp;DTCC&rdquo; &middot; 2025 figures, in US dollars"))
    return "\n".join(b)


C3_STATES = vstates([
    ("a-start", ["hdr", "rtrack", "disc", "src"], {}, {"frame": "ch-purple"}),
    ("a-mid", ["rfill", "n114", "lcust"], {}, None),
    ("a-payoff", ["lassets"], {}, None),
])

C3_NOTE = ("C3 state A, NATIVE VERTICAL 1080x1920 for the solana SHORT (span 2, final 5.00-13.00 = short 5.335-13.335). Same chart, words "
           "and number as assets/charts/C3.html state A; only the layout reflows. Overlay still for the slot = C3-a-payoff-v.png (ONE still "
           "per asset). If the short comp animates instead (C3-states/, cues = the 16:9 comp's ChartC3 + 0.335 s): 5.335 a-start (header, "
           "DTCC disc, empty ring track); 8.615 -> 10.335 ring fills 0 -> 100 % from 12 o'clock and 114 counts 0 -> 114 (integers, "
           "ease-out, T fixed, the stack is flush left so nothing re-centres); 10.335 IN CUSTODY fades in (8 frames) = a-mid; 11.895 "
           "WALL STREET'S ASSETS fades in with a 16 px slide from the left = a-payoff; hold to 13.335. Entry: opacity only, no scale. "
           "Generated by assets/short/vertical-cards/_build_vcards.py.")


def build_c3() -> list[Path]:
    html = HERE / "C3-a-v.html"
    sdir = HERE / "C3-states"
    # pass 1: measure the stack at payoff (every line is in layout in every state: hidden = opacity 0), centre the group on the disc
    html.write_text(vpage("C3", "DTCC scale count-up, state A, vertical", c3_body(0), C3_STATES, C3_NOTE), encoding="utf-8")
    w = measure(html, "() => document.querySelector('#C3-a-payoff .grp').getBoundingClientRect().width")
    gx = round(C3_CX - w / 2)
    html.write_text(vpage("C3", "DTCC scale count-up, state A, vertical", c3_body(gx), C3_STATES, C3_NOTE), encoding="utf-8")
    shots = [(f"C3-{s['id']}", sdir / f"C3-{s['id']}-v.png") for s in C3_STATES] + [("C3-a-payoff", HERE / "C3-a-payoff-v.png")]
    shoot(html, shots)
    print(f"C3: stack width {w:.1f}px -> left {gx}px")
    return [p for _, p in shots]


# ---------------------------------------------------------------- C6, state B "lit" (CH5 purple to green)
RXV = 540                                            # the rail, down the centre
RYV = [530, 682, 834, 986, 1138, 1290]               # rung centres (16:9 x 330..1590 step 252 -> here y step 152)
SPLIT = (RYV[3] + RYV[4]) // 2                       # solid green -> dashed purple, halfway between ALPENGLOW and ZELLEUSD (16:9: 1212)
RAIL_TOP, RAIL_END = 466, 1388


def _c6v_rung_svg(i: int, y: int, kind: str) -> str:
    """One rung on the rail: its stem (toward its label), and a SOLID green dot (shipped) or an OUTLINED purple one (planned)."""
    x0, x1 = (RXV - 22, RXV - 52) if i % 2 == 0 else (RXV + 22, RXV + 52)
    col = "#14F195" if kind == "live" else "#9945FF"
    g = f'<path data-k="r{i}" d="M{x0},{y} L{x1},{y}" stroke="{col}" stroke-width="3" fill="none" opacity=".8"/>'
    if kind == "live":
        return g + (f'<g data-k="r{i}"><circle cx="{RXV}" cy="{y}" r="28" fill="#14F195" opacity=".35" filter="url(#bl8)"/>'
                    f'<circle cx="{RXV}" cy="{y}" r="17" fill="#14F195"/></g>')
    return g + (f'<g data-k="r{i}"><circle data-k="halo{i}" cx="{RXV}" cy="{y}" r="30" fill="#9945FF" opacity=".5" filter="url(#bl8)"/>'
                f'<circle cx="{RXV}" cy="{y}" r="16" fill="#000" stroke="#9945FF" stroke-width="5"/></g>')


def _c6v_rail_svg() -> str:
    g = (f'<path data-k="rail" d="M{RXV},{RAIL_TOP} L{RXV},{SPLIT}" stroke="#14F195" stroke-width="6" stroke-linecap="round" fill="none" '
         'style="filter:url(#gl)"/>')
    g += (f'<path data-k="rail" d="M{RXV},{SPLIT} L{RXV},{RAIL_END}" stroke="#9945FF" stroke-width="5" stroke-dasharray="16 12" fill="none" '
          'style="filter:url(#gl)"/>')
    g += (f'<path data-k="rail" d="M{RXV - 14},{RAIL_END - 18} L{RXV},{RAIL_END + 4} L{RXV + 14},{RAIL_END - 18}" stroke="#9945FF" '
          'stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    for y in RYV:
        g += f'<circle data-k="rail" cx="{RXV}" cy="{y}" r="6" fill="#2E2350"/>'
    for i, (y, rung) in enumerate(zip(RYV, RUNGS)):
        g += _c6v_rung_svg(i, y, rung[2])
    g += K.packet("mv_pk6", RXV, RYV[5] - 40, r=8)     # the packet resting just before the DTCC rung (16:9: x RX[5]-40)
    return svgv(g, z=1)


def _c6v_label(i: int, y: int, rung: tuple[str, str, str, str]) -> str:
    """One rung's label block (date, title, chip): LEFT of the rail for even rungs, RIGHT for odd ones, centred on its dot."""
    date, title, kind, chip = rung
    dcol = "#14F195" if kind == "live" else "#CA9FF5"
    inner = (f'<div class="m" style="font-size:30px;color:{dcol};margin-bottom:8px">{date}</div>'
             f'<div class="lb" style="font-size:38px;line-height:1.1">{title}</div>'
             f'<div style="margin-top:14px"><span class="chip {kind}" style="font-size:20px;padding:6px 16px">{chip}</span></div>')
    side, pos = ("L", f"left:{RXV - 58 - 420}px;") if i % 2 == 0 else ("R", f"left:{RXV + 58}px;")
    return f'<div class="rl rlv {side} {kind}" data-k="r{i}" style="{pos}top:{y}px">{inner}</div>'


def c6_body() -> str:
    b = [K.hdr("hdr", "LINE IT ALL UP", 'What is <span class="g">live</span>,<br>what is <span class="pu">coming</span>'), _c6v_rail_svg()]
    b += [_c6v_label(i, y, rung) for i, (y, rung) in enumerate(zip(RYV, RUNGS))]
    b.append(K.el("legend", "", K.S(80, 1630),
                  '<span class="lb2" style="font-size:21px"><span style="display:inline-block;width:17px;height:17px;border-radius:50%;'
                  'background:#14F195;box-shadow:0 0 10px #14F195;vertical-align:-2px;margin-right:11px"></span>SOLID: SHIPPED'
                  '<span style="display:inline-block;width:15px;height:15px;border-radius:50%;border:3px solid #9945FF;vertical-align:-3px;'
                  'margin:0 11px 0 36px"></span>OUTLINED: BUILDING OR PLANNED, NOT LIVE</span>'))
    b.append(K.src("src", "Sources: Bitwise (BSOL) &middot; Western Union, May&nbsp;4,&nbsp;2026 &middot; The Block, July&nbsp;28,&nbsp;2026 &middot; "
                          "solana.com/upgrades/alpenglow &middot; Zelle at Breakpoint &middot; DTCC, November&nbsp;12,&nbsp;2026"))
    return C6_CSS + "\n".join(b)


C6_STATES = vstates([
    ("lit", ["hdr", "src", "legend", "rail", "r0", "r1", "r2", "r3", "r4", "r5", "halo4", "halo5", "mv_pk6"],
     {"r4": "glowing", "r5": "glowing"}, {"frame": "ch-grad"}),
])

C6_NOTE = ("C6 state B (lit), NATIVE VERTICAL 1080x1920 for the solana SHORT (span 3, final 260.80-264.80 = short 18.835-22.835). Same "
           "timeline, words and dates as assets/diagrams/C6.html 'lit' + the 'lit-motion' packet; the rail runs top to bottom. ONE still: "
           "every rung lit, the planned rungs OUTLINED and glowing, the packet resting just before the DTCC rung (baked in; its slow pulse "
           "is not in a still). Generated by assets/short/vertical-cards/_build_vcards.py.")


def build_c6() -> list[Path]:
    html = HERE / "C6-lit-v.html"
    html.write_text(vpage("C6", "The timeline: shipped vs planned, state B, vertical", c6_body(), C6_STATES, C6_NOTE), encoding="utf-8")
    out = HERE / "C6-lit-v.png"
    shoot(html, [("C6-lit", out)])
    return [out]


if __name__ == "__main__":
    want = sys.argv[1:] or ["C3", "C6"]
    outs: list[Path] = []
    if "C3" in want:
        outs += build_c3()
    if "C6" in want:
        outs += build_c6()
    print(json.dumps([str(p.relative_to(PROJ)).replace("\\", "/") for p in outs], indent=1))
