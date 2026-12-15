"""solana chart C5, Type 1 ANIMATED (CH4 green; the CH5 callback): the chips table (assets/charts/C5.html + C5-<state>.png).

DTCC and ZELLE down (purple when lit: planned / building), four numbered slots, one tile per spoken chip, each spotlighted in
the panel as it fills; the full state pulls back to the table. Numbers: DATA.md pillar 3 + section 5, dated. Cues: C5.spec.md.
"""
import math

from _kit import CHARTS, Built, S, State, build_states, disc, el, hdr, keys, ring, src, svg, track

VX, VY, TX = 400, 478, 700        # the panel's visual centre and its text column

C5_CSS = """<style>
.row{z-index:2}
.row .strip{position:absolute;left:0;top:0;width:1700px;height:230px;border-radius:26px;border:1.5px solid #2E2350;
  background:linear-gradient(180deg,rgba(255,255,255,.05),rgba(255,255,255,0) 50%),#0A0810;box-shadow:0 -1px 0 rgba(20,241,149,.0),0 24px 60px rgba(0,0,0,.6)}
.row .strip::before{content:"";position:absolute;left:30px;right:30px;top:-1px;height:3px;border-radius:2px;background:linear-gradient(90deg,rgba(20,241,149,0),#14F195,rgba(20,241,149,0));box-shadow:0 0 22px rgba(20,241,149,.8)}
.grad-edge .row .strip::before{background:linear-gradient(90deg,rgba(153,69,255,0),#9945FF 20%,#5497D5 55%,#14F195 80%,rgba(20,241,149,0));box-shadow:0 0 26px rgba(153,69,255,.8)}
.grad-edge .row .strip{box-shadow:0 0 60px rgba(153,69,255,.25),0 0 90px rgba(20,241,149,.12)}
.full .row{top:476px!important}
</style>"""

FILLED = [
    '<div class="num" style="font-size:46px">1.38B</div><div class="lb" style="font-size:18px;margin-top:10px">US SPOT SOL FUNDS</div>',
    '<div class="num" style="font-size:46px">24</div><div class="lb" style="font-size:18px;margin-top:10px;line-height:1.25">PUBLIC COMPANIES<br><span class="m" style="color:#14F195">18.8M SOL</span></div>',
    '<div><span class="chip live" style="font-size:14px;padding:3px 11px">LIVE</span></div><div class="lb" style="font-size:22px;margin-top:12px;line-height:1.15">WESTERN UNION<br><span class="m" style="color:#14F195">USDPT</span></div>',
    '<div class="num" style="font-size:46px">1.1M+</div><div class="lb" style="font-size:17px;margin-top:10px;line-height:1.2">REAL-WORLD ASSET<br>HOLDERS</div>',
]


def sunflower(n: int, rmax: float, rmin: float, cx: float, cy: float) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for i in range(n):
        rr = rmax * math.sqrt((i + 0.5) / n)
        if rr < rmin:
            continue
        a = i * math.radians(137.508)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def _c5_visual_svg() -> str:
    """The panel's left visuals: tile 1 ring, tile 2 the 24 discs around SOL, tile 4 the holders dot disc."""
    vx, vy = VX, VY
    g = track(vx, vy, 150, 22, "t1v") + ring("t1ring", vx, vy, 150, 22, 1.0)
    discs24 = ""
    for i in range(8):
        a = math.radians(-90 + i * 45)
        discs24 += f'<circle cx="{vx+82*math.cos(a):.1f}" cy="{vy+82*math.sin(a):.1f}" r="18" fill="url(#tokgg)" stroke="#D9FFF0" stroke-opacity=".6" stroke-width="1.5"/>'
    for i in range(16):
        a = math.radians(-90 + 11.25 + i * 22.5)
        discs24 += f'<circle cx="{vx+148*math.cos(a):.1f}" cy="{vy+148*math.sin(a):.1f}" r="18" fill="url(#tokgg)" stroke="#D9FFF0" stroke-opacity=".6" stroke-width="1.5"/>'
    g += f'<g data-k="t2v" style="filter:url(#gl)">{discs24}</g>'
    g += (f'<g data-k="t2v"><circle cx="{vx}" cy="{vy}" r="46" fill="url(#solg)"/>'
          f'<text x="{vx}" y="{vy+10}" text-anchor="middle" font-family="JetBrains Mono" font-weight="700" font-size="28" fill="#fff">SOL</text></g>')
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.2"/>' for x, y in sunflower(420, 156, 56, vx, vy))
    g += f'<g data-k="t4v" fill="#14F195" fill-opacity=".85" style="filter:url(#gl)">{dots}</g>'
    return svg(g, z=1)


def _c5_visual_labels() -> list[str]:
    vx, vy = VX, VY
    return [
        el("t1v", "lb", S(vx - 100, vy - 36, 200, None, "font-size:66px;font-weight:900;text-align:center"), "ETF"),
        el("t1gloss", "", S(vx - 250, 660, 500, None, "text-align:center;font-family:'DM Sans';font-size:23px;color:#ABABBA"),
           '<b style="color:#fff">ETF</b> = a fund you buy in a brokerage account'),
        disc("t3v", vx, vy, 140, '<div class="num" style="font-size:52px;color:#fff;text-shadow:0 0 24px rgba(20,241,149,.9)">USDPT</div>'),
        el("t4v", "lb", S(vx - 60, vy - 18, 120, None, "font-size:30px;font-weight:900;text-align:center"), "RWA"),
    ]


def _c5_texts() -> list[str]:
    """The panel's text column, one group per tile."""
    return [
        el("t1n", "", S(TX, 300), '<span class="num" style="font-size:150px">1<span class="dt">.</span>38B</span> <span class="lb glowt" style="font-size:54px;margin-left:12px">NET INFLOW</span>'),
        el("t1l", "lb", S(TX + 4, 476, None, None, "font-size:38px"), "US SPOT SOL FUNDS &middot; SINCE LAUNCH"),
        el("t1d", "lb2", S(TX + 4, 530, None, None, "font-size:24px;color:#848895"), 'THROUGH <span class="m">DECEMBER 11, 2026</span>'),
        el("t1ms", "", S(TX, 592), '<span class="chip" style="font-size:24px;padding:10px 22px">MORGAN STANLEY SOLANA TRUST &middot; <span class="m" style="color:#14F195">JULY 28, 2026</span></span>'),
        el("t2n", "", S(TX, 300), '<span class="num" style="font-size:150px">24</span> <span class="lb glowt" style="font-size:54px;margin-left:14px">PUBLIC COMPANIES</span>'),
        el("t2s", "", S(TX + 2, 476), '<span class="num" style="font-size:84px">18<span class="dt">.</span>8M<span class="sp"> </span>SOL</span> <span class="lb" style="font-size:30px;margin-left:12px">ON THEIR BALANCE SHEETS</span>'),
        el("t2d", "lb2", S(TX + 4, 590, None, None, "font-size:24px;color:#848895"), '<span class="m">DECEMBER 13, 2026</span>'),
        el("t3n", "lb glowt", S(TX, 300, None, None, "font-size:96px;font-weight:900"), "WESTERN UNION"),
        el("t3u", "", S(TX + 2, 418), '<span class="num" style="font-size:62px">USDPT</span> <span class="lb2" style="font-size:26px;margin-left:12px">ITS DIGITAL DOLLAR</span>'),
        el("t3l", "", S(TX, 508), '<span class="chip live" style="font-size:28px;padding:10px 24px">LIVE ON SOLANA SINCE <span class="m">MAY 4, 2026</span></span>'),
        el("t3i", "", S(TX, 594), '<span class="chip on" style="font-size:26px;padding:10px 24px">SAME ISSUER: ANCHORAGE DIGITAL BANK</span>'),
        el("t4n", "", S(TX, 300), '<span class="num" style="font-size:150px">1<span class="dt">.</span>1M+</span> <span class="lb glowt" style="font-size:54px;margin-left:12px">HOLDERS</span>'),
        el("t4l", "lb", S(TX + 4, 476, None, None, "font-size:42px"), "REAL-WORLD ASSETS ON SOLANA"),
        el("t4d", "lb2", S(TX + 4, 538, None, None, "font-size:24px;color:#848895"), '<span class="m">DECEMBER 13, 2026</span>'),
    ]


def _c5_row() -> str:
    """The table row (one group; the full state moves it): the two discs, their tags, the four slots and their chips."""
    r = ['<div class="strip"></div>']
    dl = '<div class="lb" style="font-size:30px;font-weight:900">{}</div>'
    r.append(disc("rd_dtcc", 162, 104, 64, dl.format("DTCC"), cls=""))
    r.append(disc("rd_zelle", 382, 104, 64, dl.format("ZELLE"), cls=""))
    r.append(el("", "", S(102, 184, 120, None, "text-align:center"), '<span class="chip plan" style="font-size:15px;padding:3px 12px">PLANNED</span>'))
    r.append(el("", "", S(322, 184, 120, None, "text-align:center"), '<span class="chip plan" style="font-size:15px;padding:3px 12px">BUILDING</span>'))
    r.append(el("", "", S(492, 34, 2, 162, "background:#2E2350")))
    r.append(el("grpA", "lb2", S(98, -50, 348, None, "text-align:center;font-size:22px"), "ANNOUNCED"))
    r.append(el("grpB", "lb2", S(552, -50, 1072, None, "text-align:center;font-size:22px;color:#fff"), "ALREADY ON THE TABLE"))
    for i, x in enumerate([552, 826, 1100, 1374]):
        r.append(el(f"slot{i+1}", "tile ghost", S(x, 18, 250, 172),
                    f'<div class="num" style="font-size:72px;color:#3D2E66;text-shadow:none">{i+1}</div>'))
        r.append(el(f"chip{i+1}", "tile lit", S(x, 18, 250, 172),
                    f'<div class="m" style="position:absolute;left:14px;top:10px;font-size:16px;color:#848895">{i+1}</div>' + FILLED[i]))
    return el("row", "row", S(110, 760, 1700, 230), "\n".join(r))


def _c5_sources() -> list[str]:
    return [
        src("src1", "Source: Farside, US spot SOL funds (7 funds), cumulative net flow through December 11, 2026 &middot; The Block, July 28, 2026 (MSOL)"),
        src("src2", "Source: CoinGecko public treasury feed, read December 13, 2026 (24 companies, 18,822,495 SOL)"),
        src("src3", "Source: Western Union release, May 4, 2026 (USDPT on Solana, issued by Anchorage Digital Bank N.A.)"),
        src("src4", "Source: rwa.xyz, Solana network page, as of December 13, 2026 (1,142,428 holders)"),
        src("srcA", "Sources: DTCC &middot; Zelle at Breakpoint &middot; Farside &middot; CoinGecko &middot; Western Union &middot; rwa.xyz (dates on each tile)"),
    ]


def _c5_states() -> list[State]:
    on_all = ["hdr", "row", "rd_dtcc", "rd_zelle"] + keys("slot", 5, start=1)
    return build_states([
        ("s0-table", on_all + ["panel", "src1"], {}, {"frame": "ch-green"}),
        ("s1-drop", ["chip1", "t1v", "t1gloss"], {"chip1": "hot"}, None),
        ("s1-count", ["t1ring", "t1n"], {}, None),
        ("s1-payoff", ["t1l", "t1d", "t1ms"], {}, None),
        ("s2-drop", ["-t1v", "-t1gloss", "-t1ring", "-t1n", "-t1l", "-t1d", "-t1ms", "-src1", "src2", "chip2", "t2v"], {"chip1": "lit", "chip2": "hot"}, None),
        ("s2-count", ["t2n"], {}, None),
        ("s2-payoff", ["t2s", "t2d"], {}, None),
        ("s3-drop", ["-t2v", "-t2n", "-t2s", "-t2d", "-src2", "src3", "chip3", "t3v", "t3n", "t3u"], {"chip2": "lit", "chip3": "hot", "t3v": "lit"}, None),
        ("s3-live", ["t3l"], {}, None),
        ("s3-issuer", ["t3i", "t3link"], {"rd_zelle": "litp"}, None),
        ("s4-drop", ["-t3v", "-t3n", "-t3u", "-t3l", "-t3i", "-t3link", "-src3", "src4", "chip4", "t4v"], {"chip3": "lit", "chip4": "hot", "rd_zelle": ""}, None),
        ("s4-payoff", ["t4n", "t4l", "t4d"], {}, None),
        ("full", ["-panel", "-t4v", "-t4n", "-t4l", "-t4d", "-src4", "srcA", "grpA", "grpB"], {"chip4": "lit", "rd_dtcc": "litp", "rd_zelle": "litp"}, {"fx": "full"}),
        ("callback", [], {}, {"fx": "full grad-edge"}),
    ])


def build_C5() -> Built:
    b = [hdr("hdr", "THE CHIPS ON THE TABLE", 'Four more <span class="hl">chips</span> on the table')]
    b.append(el("panel", "glass", S(110, 268, 1700, 452), '<div class="topacc"></div>'))
    b.append(_c5_visual_svg())
    b += _c5_visual_labels()
    b += _c5_texts()
    b.append(_c5_row())
    # tile 3 issuer link: USDPT disc -> ZELLE disc in the row (row origin 110,760: ZELLE centre 492,864)
    b.append(svg('<path data-k="t3link" class="w lit" d="M400,618 C400,700 492,690 492,792" style="stroke-width:4;stroke-dasharray:2 10;stroke-linecap:round"/>'
                 '<circle data-k="t3link" cx="400" cy="618" r="6" fill="#14F195"/>', z=3))
    b += _c5_sources()
    return CHARTS, "The chips table: DTCC and ZELLE down, four tiles land", C5_CSS + "\n".join(b), _c5_states()
