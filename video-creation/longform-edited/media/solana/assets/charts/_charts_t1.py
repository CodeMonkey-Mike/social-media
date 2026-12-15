"""solana charts, Type 1 ANIMATED: H0, C3, C4, ZLUSD-CARD, C7 (assets/charts/<id>.html + <id>-<state>.png).

Each builder returns (folder, title, body HTML, states); _build.py writes the page and shoots the stills. Every number on
screen comes from DATA.md; the comp animates these for real (the cues are in <id>.spec.md).
"""
import math

from _kit import CHARTS, Built, N, S, State, build_states, disc, el, hdr, keymap, keys, packet, ring, src, svg, track


# ---------------------------------------------------------------- H0 (CH1 purple, green pops)
def build_H0() -> Built:
    b = [hdr("hdr", "THE SMART MONEY")]
    b.append(el("table", "tbl", S(380, 600, 1160, 166), '<div class="tblname">SOLANA</div>'))
    b.append(el("sh1", "dsh", S(540, 576, 300, 50)))
    b.append(el("sh2", "dsh", S(1080, 576, 300, 50)))
    name = '<div class="lb" style="font-size:66px;font-weight:900;letter-spacing:.04em">{}</div>'
    b.append(disc("d1", 690, 462, 146, name.format("DTCC")))
    b.append(disc("d2", 1230, 462, 146, name.format("ZELLE")))
    b.append(el("line", "typeline", S(0, 828, 1920, None, "text-align:center"),
                'BEFORE THE PRODUCTS <span class="g">GO LIVE</span>'))
    css = """<style>
.tbl{border-radius:26px;border:3px solid transparent;display:flex;align-items:center;justify-content:center;
 background:linear-gradient(180deg,rgba(255,255,255,.10),rgba(255,255,255,0) 55%) padding-box,linear-gradient(#0D0B13,#0D0B13) padding-box,linear-gradient(90deg,#9945FF,#5497D5 55%,#14F195) border-box;
 box-shadow:0 0 70px rgba(153,69,255,.50),0 0 130px rgba(20,241,149,.20),inset 0 0 60px rgba(153,69,255,.18)}
.tblname{font-family:'DM Sans';font-weight:800;font-size:50px;letter-spacing:.46em;padding-left:.46em;color:#fff;text-shadow:0 0 26px rgba(180,126,255,.75)}
.dsh{border-radius:50%;background:radial-gradient(ellipse at center,rgba(153,69,255,.75) 0%,rgba(153,69,255,0) 70%);filter:blur(6px)}
.typeline{font-family:'DM Sans';font-weight:800;font-size:80px;letter-spacing:.035em;color:#fff;text-shadow:0 0 26px rgba(255,255,255,.25);white-space:nowrap}
.typeline .g{text-shadow:0 0 30px rgba(20,241,149,.7)}
</style>"""
    states = build_states([
        ("start", ["hdr", "table"], {}, {"frame": "ch-purple"}),
        ("dtcc", ["sh1", "d1"], {}, None),
        ("zelle", ["sh2", "d2"], {}, None),
        ("payoff", ["line"], {}, None),
    ])
    return CHARTS, "MoGraph motion card: the two discs on the Solana tile", css + "\n".join(b), states



# ---------------------------------------------------------------- C3 (CH1 + CH2 purple)
def build_C3() -> Built:
    b = [hdr("hdr", "DTCC &middot; ITS OWN 2025 FIGURES", 'The scale of <span class="hl">DTCC</span>')]
    cx, cy = 520, 640
    b.append(svg(
        f'<circle data-k="orbit" cx="{cx}" cy="{cy}" r="300" fill="none" stroke="#3D2E66" stroke-width="2.5" stroke-dasharray="4 12"/>'
        + track(cx, cy, 252, 18, "rtrack") + ring("rfill", cx, cy, 252, 18, 1.0)
        + packet("pk1", cx + 300 * math.cos(math.radians(-30)), cy + 300 * math.sin(math.radians(-30)))
        + packet("pk2", cx + 300 * math.cos(math.radians(90)), cy + 300 * math.sin(math.radians(90)))
        + packet("pk3", cx + 300 * math.cos(math.radians(210)), cy + 300 * math.sin(math.radians(210)))
    ))
    b.append(disc("disc", cx, cy, 200, '<div class="lb" style="font-size:84px;font-weight:900;letter-spacing:.04em">DTCC</div>'))
    # state A: 114T IN CUSTODY / WALL STREET'S ASSETS
    b.append(el("n114", "num", S(900, 352, None, None, "font-size:232px"), "114T"))
    b.append(el("lcust", "lb glowt", S(910, 602, None, None, "font-size:66px"), "IN CUSTODY"))
    b.append(el("lassets", "lb2", S(912, 700, None, None, "font-size:38px;color:#fff;border-left:4px solid var(--lit);padding-left:20px"),
                "WALL STREET&rsquo;S ASSETS"))
    # state B: 4.7 QUADRILLION / PROCESSED IN 2025 / 114T held small
    b.append(el("n47", "num", S(900, 330, None, None, "font-size:232px"), N("4.7")))
    b.append(el("lquad", "lb glowt", S(910, 580, None, None, "font-size:76px"), "QUADRILLION"))
    b.append(el("lproc", "lb2", S(912, 688, None, None, "font-size:38px;color:#fff;border-left:4px solid var(--lit);padding-left:20px"),
                'PROCESSED IN <span class="m">2025</span>'))
    b.append(el("c114", "", S(912, 800), '<span class="chip" style="font-size:26px;padding:10px 24px"><span class="m" style="color:#B47EFF">114T</span> IN CUSTODY</span>'))
    b.append(src("src", "Source: DTCC press release, November 12, 2026, &ldquo;About DTCC&rdquo; &middot; 2025 figures, in US dollars"))
    states = build_states([
        ("a-start", ["hdr", "rtrack", "disc", "src"], {}, {"frame": "ch-purple"}),
        ("a-mid", ["rfill", "n114", "lcust"], {}, None),
        ("a-payoff", ["lassets"], {}, None),
        ("b-start", ["hdr", "rtrack", "rfill", "disc", "orbit", "pk1", "pk2", "pk3", "lproc", "c114", "src"], {}, {"reset": True, "frame": "ch-purple"}),
        ("b-payoff", ["n47", "lquad"], {}, None),
    ])
    return CHARTS, "DTCC scale count-up tile, two states", "\n".join(b), states


# ---------------------------------------------------------------- C4 (CH1 purple state A, CH3 green states B and C)
BANKS = ["BANK OF<br>AMERICA", "CAPITAL<br>ONE", "JPMORGAN<br>CHASE", "PNC<br>BANK", "TRUIST", "U.S.<br>BANK", "WELLS<br>FARGO"]
C4_CX, C4_CY, C4_R, C4_RZ, C4_RB = 1290, 630, 305, 128, 80


def bank_pos(cx: float = 1290, cy: float = 630, R: float = 305) -> list[tuple[float, float, float]]:
    out: list[tuple[float, float, float]] = []
    for i in range(7):
        a = math.radians(-90 + i * 360 / 7)
        out.append((cx + R * math.cos(a), cy + R * math.sin(a), a))
    return out


def _c4_ring_layer() -> str:
    """The ring group (guide, closed ring, spokes, ZELLE, the 7 bank discs), one layer the A states shift left."""
    cx, cy, R, rz, rb = C4_CX, C4_CY, C4_R, C4_RZ, C4_RB
    pos = bank_pos(cx, cy, R)
    spokes = ""
    for i, (x, y, a) in enumerate(pos):
        x0, y0 = cx + (rz + 6) * math.cos(a), cy + (rz + 6) * math.sin(a)
        x1, y1 = x - (rb + 6) * math.cos(a), y - (rb + 6) * math.sin(a)
        spokes += f'<path data-k="sp{i}" class="w" d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}"/>'
    rings = (f'<circle data-k="guide" cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#2E2350" stroke-width="2" stroke-dasharray="3 10"/>'
             f'<circle data-k="ring" cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="var(--lit)" stroke-width="6" style="filter:url(#gl2)"/>')
    inner = svg(rings + spokes, z=0)
    inner += disc("zelle", cx, cy, rz, '<div class="lb" style="font-size:58px;font-weight:900;letter-spacing:.04em">ZELLE</div>'
                  '<div data-k="l7" class="lb2" style="font-size:19px;margin-top:8px;color:#fff"><span class="m" style="color:var(--lit-text)">7</span> OWNER BANKS</div>')
    for i, (x, y, _a) in enumerate(pos):
        inner += disc(f"b{i}", x, y, rb, f'<div class="lb" style="font-size:21px;line-height:1.12;text-align:center">{BANKS[i]}</div>', cls="")
    return inner


def _c4_states() -> list[State]:
    lit7, sp7 = keymap("b", 7, "lit"), keymap("sp", 7, "lit")
    banks, spk = keys("b", 7), keys("sp", 7)
    return build_states([
        ("a-start", ["hdr", "ringwrap", "guide", "srcA"] + banks, keymap("b", 7, "ghost"), {"frame": "ch-purple", "fx": "ctr"}),
        ("a-zelle", ["zelle"], {}, None),
        ("a-mid", spk[:4], {**keymap("b", 4, "lit"), **keymap("sp", 4, "lit")}, None),
        ("a-payoff", spk[4:] + ["l7"], {**lit7, **sp7}, None),
        ("b-start", ["hdr", "ringwrap", "guide", "zelle", "l7", "srcB"] + banks + spk, keymap("b", 7, "rest"),
         {"reset": True, "frame": "ch-green", "fx": ""}),
        ("b-field", ["field", "n2400", "l2400"], {}, None),
        ("b-ring", ["ring"], {**lit7, **sp7}, None),
        ("b-payoff", ["n12", "l12"], {"n2400": "dimt", "l2400": "dimt"}, None),
        ("c-ring", [], {"n12": "dimt", "l12": "dimt"}, None),
        ("c-pulse", [], {**keymap("b", 7, "hot"), "zelle": "hot", "ring": "pulse"}, None),
    ])


def build_C4() -> Built:
    b = [hdr("hdr", "ZELLE &middot; THE BANKS&rsquo; PAYMENT NETWORK", 'Owned by the <span class="hl">biggest banks</span>')]
    # the dot field (2,400 institutions, decorative; the label carries the number)
    b.append(svg('<rect data-k="field" x="760" y="268" width="1080" height="720" fill="url(#dotsg)"/>', z=0))
    b.append(el("ringwrap", "rw", S(0, 0, 1920, 1080), _c4_ring_layer()))
    # left column (states B and C)
    b.append(el("n2400", "num", S(106, 312, None, None, "font-size:134px"), "2,400+"))
    b.append(el("l2400", "lb glowt", S(112, 462, None, None, "font-size:38px"), "BANKS AND CREDIT UNIONS"))
    b.append(el("n12", "num", S(106, 590, None, None, "font-size:134px"), N("1.2T+")))
    b.append(el("l12", "lb glowt", S(112, 740, None, None, "font-size:38px"), 'SENT IN <span class="m">2025</span>'))
    b.append(src("srcA", "Source: Early Warning (the company behind Zelle), release of June 11, 2026: owned by seven of the nation&rsquo;s leading financial institutions"))
    b.append(src("srcB", "Sources: Early Warning release, February 11, 2026 (2025 full year, US dollars) &middot; Zelle on stage at Breakpoint, November 16, 2026 (2,400+)"))
    css = "<style>.rw{z-index:0}.ctr .rw{transform:translateX(-330px)}</style>"
    css += "<style>circle.pulse{stroke-width:10;filter:url(#gl2)!important}</style>"
    # the unlit (ghost) bank discs get an OPAQUE body, the card token #0E0C14 (solana --bg-card), so the dotted guide ring
    # stops at each disc edge and never strikes through a bank name (visual-qa FAIL 2026-12-13 on C4-a-start / a-zelle / a-mid);
    # the dashed rim and the 42 % label stay, so a ghost still reads as not-yet-lit next to the glossy lit discs
    css += "<style>.rw .disc.ghost{background:#0E0C14}</style>"
    # the RESTING bank discs (B start, B field) dim by brightness, not by opacity: the kit's opacity .55 let the guide ring and
    # the green dot field show through the bank names at 45 %; brightness(.55) is the same look on the black page, body opaque
    css += "<style>.rw .disc.rest{opacity:1;filter:brightness(.55)}</style>"
    return CHARTS, "Zelle scale tiles: the ring of 7 owner banks", css + "\n".join(b), _c4_states()




# ---------------------------------------------------------------- ZLUSD-CARD (CH3 green)
def build_ZLUSD() -> Built:
    b = [hdr("hdr", "ZELLE &middot; THE STABLECOIN", 'What Zelle is <span class="hl">building</span>')]
    b.append(el("name", "", S(106, 318),
                '<div class="lb glowt" style="font-size:108px;font-weight:900;letter-spacing:.02em">ZELLEUSD</div>'))
    row = ('<div class="lb" style="font-size:42px;padding:22px 30px;border-left:5px solid var(--lit);background:rgba(20,241,149,.05);border-radius:0 14px 14px 0">{}</div>')
    b.append(el("f1", "", S(110, 478), row.format('<span class="m" style="color:var(--lit-text)">1</span> TO <span class="m" style="color:var(--lit-text)">1</span> WITH US DOLLARS')))
    b.append(el("f2", "", S(110, 604), row.format('ISSUED BY ANCHORAGE DIGITAL BANK')))
    b.append(el("f3", "", S(110, 730), row.format('UNVEILED <span class="m" style="color:var(--lit-text)">JUNE 11, 2026</span>')))
    cx, cy, r = 1430, 610, 236
    b.append(svg(f'<circle data-k="ghost" cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#3D2E66" stroke-width="3" stroke-dasharray="6 12"/>'
                 f'<circle data-k="halo" cx="{cx}" cy="{cy}" r="{r+34}" fill="none" stroke="#14F195" stroke-opacity=".35" stroke-width="2" stroke-dasharray="2 14"/>'))
    b.append(disc("coin", cx, cy, r,
                  '<div class="num" style="font-size:96px;color:#fff;text-shadow:0 0 30px rgba(20,241,149,.9)">ZLUSD</div>', cls="lit coin"))
    b.append(src("src", "Sources: Early Warning release, June 11, 2026 (ZelleUSD unveiled) &middot; Anchorage Digital, ZLUSD reserve attestations (issuer, 1:1 for US dollars)"))
    css = """<style>
.coin{border-width:10px}
.coin::before{inset:22px;border:3px dashed rgba(20,241,149,.45)}
.coin::after{content:"";position:absolute;inset:-2px;border-radius:50%;box-shadow:0 0 120px rgba(20,241,149,.35)}
</style>"""
    states = build_states([
        ("start", ["hdr", "ghost", "src"], {}, {"frame": "ch-green"}),
        ("coin", ["-ghost", "coin", "halo"], {}, None),
        ("name", ["name"], {}, None),
        ("peg", ["f1"], {}, None),
        ("payoff", ["f2", "f3"], {}, None),
    ])
    return CHARTS, "ZelleUSD coin-disc card", css + "\n".join(b), states



# ---------------------------------------------------------------- C7 (CH4 green; old bar purple)
def build_C7() -> Built:
    b = [hdr("hdr", "ALPENGLOW &middot; TIME TO FINALITY", 'Time until a transaction is <span class="hl">final</span>')]
    b.append(el("alp", "", S(110, 292), '<span class="chip live" style="font-size:24px;padding:9px 22px">ALPENGLOW &middot; LIVE ON MAINNET <span class="m">OCTOBER 21, 2026</span></span>'))
    X0, L, Y, H = 110, 1500, 566, 170
    new_w = round(L * 0.150 / 12.8)          # to scale: 150 ms of 12.8 s
    b.append(el("track", "", S(X0, Y, L, H, "border-radius:16px;border:1.5px solid #2E2350;background:rgba(255,255,255,.025)")))
    b.append(el("ghost", "", S(X0, Y, L, H, "border-radius:16px;border:2.5px dashed rgba(153,69,255,.75);background:rgba(153,69,255,.06)")))
    b.append(el("barOld", "", S(X0, Y, L, H, "border-radius:16px;background:linear-gradient(90deg,#4A1C99,#7A35E0 60%,#9945FF);"
                                                "box-shadow:0 0 60px rgba(153,69,255,.55),inset 0 1px 0 rgba(255,255,255,.25)")))
    b.append(el("barNew", "", S(X0, Y, new_w, H, "border-radius:6px;background:#14F195;box-shadow:0 0 30px rgba(20,241,149,.95),0 0 70px rgba(20,241,149,.6)")))
    b.append(el("lblBefore", "lb2", S(X0, Y - 64, None, None, "font-size:28px"), "BEFORE ALPENGLOW"))
    b.append(el("lblOld", "", S(X0 + L - 700, Y - 104, 700, None, "text-align:right"),
                '<span class="lb" style="font-size:34px;color:#B47EFF">AROUND</span> <span class="num" style="margin-left:6px;font-size:76px;color:#B47EFF;text-shadow:0 0 30px rgba(153,69,255,.6)">12<span class="dt">.</span>8<span class="sp"> </span>S</span>'))
    b.append(el("lblNew", "", S(X0 + new_w + 36, Y + 38),
                '<span class="lb" style="font-size:38px">AROUND</span> <span class="num" style="font-size:86px;color:#14F195;margin-left:8px">150<span class="sp"> </span>MS</span>'
                '<span class="lb" style="font-size:42px;color:#14F195;text-shadow:0 0 24px rgba(20,241,149,.6);margin-left:22px">&middot;&nbsp; TARGET</span>'))
    b.append(el("scale", "lb2", S(X0 + L - 500, Y + H + 26, 500, None, "font-size:20px;text-align:right;color:#848895"), "BARS DRAWN TO SCALE"))
    b.append(src("src", "Source: solana.com/upgrades/alpenglow: about 12.8 seconds under TowerBFT; Alpenglow targets roughly 150 milliseconds"))
    states = build_states([
        ("start", ["hdr", "alp", "track", "src", "scale"], {}, {"frame": "ch-green"}),
        ("before", ["barOld", "lblOld", "lblBefore"], {}, None),
        ("payoff", ["-barOld", "ghost", "barNew", "lblNew"], {"lblOld": "dimt", "lblBefore": "dimt"}, None),
    ])
    return CHARTS, "Before and after bars: finality", "\n".join(b), states
