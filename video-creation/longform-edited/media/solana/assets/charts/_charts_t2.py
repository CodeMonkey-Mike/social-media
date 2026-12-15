"""solana charts, Type 2 SYSTEM-DESIGN: C1 (the DTCC diagram, CH2 purple) and C6 (the timeline, CH5 gradient).

Stills only (assets/diagrams/<id>.html + <id>-<state>.png); the comp swaps them and draws the moving parts (packets, the
certificate, token discs) on the paths in assets/diagrams/_state-cues.md. The -motion stills are look references.
"""
from _kit import DIAG, Built, S, State, build_states, el, hdr, motion_ref, packet, ring, src, svg, track

# ---------------------------------------------------------------- C1 geometry (states 2 / 3)
DTC = (110, 425, 310, 190)            # x y w h, centre y 520
SVC = (600, 380, 440, 280)            # centre (820, 520)
NY = [296, 414, 532, 650, 768]        # network tile tops, h 100
NX, NW, NH = 1195, 420, 100
JX = 1090                             # trunk junction
RCX, RCY, RR = 690, 842, 60           # the 20-firms ring
NAMES = ["canton", "private", "stellar", "arc", "solana"]
NET_INNER = {
    "canton": '<div class="lb" style="font-size:25px">CANTON</div><div style="margin-top:10px"><span class="chip live" style="font-size:16px;padding:4px 13px">LIVE</span></div>',
    "private": '<div class="lb" style="font-size:25px">DTCC PRIVATE NETWORK</div><div style="margin-top:10px"><span class="chip live" style="font-size:16px;padding:4px 13px">LIVE</span></div>',
    "stellar": '<div class="lb" style="font-size:25px">STELLAR</div><div style="margin-top:10px"><span class="chip dimc" style="font-size:16px;padding:4px 13px"><span class="m">2027</span></span></div>',
    "arc": '<div class="lb" style="font-size:25px">ARC</div><div style="margin-top:10px"><span class="chip dimc" style="font-size:16px;padding:4px 13px"><span class="m">2027</span></span></div>',
    "solana": '<div class="lb" style="font-size:29px;letter-spacing:.16em">SOLANA</div><div style="margin-top:10px;height:31px"><span data-k="sol_chip" class="chip plan" style="font-size:16px;padding:4px 13px">PLANNED &middot; SECOND HALF OF <span class="m">2027</span></span></div>',
}


def _c1_wires() -> str:
    """Every wire of every state, one SVG layer under the tiles."""
    wires = '<path data-k="w_bd" class="w" d="M430,555 L580,555"/><path data-k="w_ds" class="w" d="M1340,555 L1490,555"/>'
    wires += '<path data-k="w_dtc" class="w" d="M420,520 L600,520"/>'
    wires += f'<path data-k="trunk" class="w chain" d="M1040,520 L{JX},520"/>'
    for nm, t in zip(NAMES, NY):
        yc = t + NH / 2
        wires += f'<path data-k="w_{nm}" class="w" d="M{JX},520 C{JX+60},520 {NX-60},{yc} {NX},{yc}"/>'
    wires += f'<path data-k="counter" class="w lit" d="M1640,{NY[0]} L1660,{NY[0]} L1660,{NY[4]+NH} L1640,{NY[4]+NH} M1660,{(NY[0]+NY[4]+NH)/2} L1676,{(NY[0]+NY[4]+NH)/2}" style="stroke-width:3"/>'
    wires += f'<path data-k="ring" class="w lit" d="M{RCX},660 L{RCX},{RCY-RR-9}" style="stroke-width:3"/>'
    wires += track(RCX, RCY, RR, 14, "ring") + ring("ring_fill", RCX, RCY, RR, 14, 1.0)
    wires += ('<path data-k="rail4" class="w" d="M650,492 L1270,492"/><path data-k="rail4" class="w" d="M1270,548 L650,548"/>'
              '<path data-k="rail4" class="w" d="M1252,480 L1270,492 L1252,504" style="stroke-width:3"/>'
              '<path data-k="rail4" class="w" d="M668,536 L650,548 L668,560" style="stroke-width:3"/>')
    return svg(wires, z=0)


def _c1_trade() -> list[str]:
    """State 1: BUYER, SELLER and the big DTCC tile with its three function chips."""
    person = ('<svg width="58" height="58" viewBox="0 0 58 58" style="margin-bottom:10px"><circle cx="29" cy="18" r="12" fill="#ABABBA"/>'
              '<path d="M6 56c2-14 12-21 23-21s21 7 23 21z" fill="#ABABBA"/></svg>')
    return [
        el("t_buyer", "tile", S(110, 470, 320, 170), person + '<div class="lb" style="font-size:40px">BUYER</div>'),
        el("t_seller", "tile", S(1490, 470, 320, 170), person + '<div class="lb" style="font-size:40px">SELLER</div>'),
        el("t_dtcc1", "tile", S(580, 390, 760, 330),
           '<div class="lb" style="font-size:108px;font-weight:900;letter-spacing:.05em">DTCC</div>'
           '<div style="display:flex;gap:16px;margin-top:34px">'
           '<span class="chip" data-k="c_clr" style="font-size:24px">CLEARING</span>'
           '<span class="chip" data-k="c_set" style="font-size:24px">SETTLEMENT</span>'
           '<span class="chip" data-k="c_cus" style="font-size:24px">CUSTODY</span></div>'),
    ]


def _c1_service() -> list[str]:
    """States 2 / 3: the DTC node, the ELIGIBLE ASSETS label and the Tokenization Service tile."""
    return [
        el("n_dtc", "tile", S(*DTC),
           '<div class="lb" style="font-size:50px;font-weight:900">DTC</div>'
           '<div class="lb2" style="font-size:17px;margin-top:4px">DTCC&rsquo;S DEPOSITORY</div>'
           '<div style="margin-top:14px"><span class="num" style="font-size:40px">114T</span><span class="lb" style="font-size:21px;margin-left:12px">IN CUSTODY</span></div>'),
        el("l_elig", "lb2", S(420, 456, 180, None, "font-size:15px;text-align:center;color:#ABABBA"), "ELIGIBLE ASSETS"),
        el("t_svc", "tile", S(*SVC),
           '<div class="lb" style="font-size:31px;line-height:1.14">DTCC TOKENIZATION<br>SERVICE</div>'
           '<div style="position:relative;height:42px;width:100%;margin-top:18px">'
           '<div data-k="svc_date" style="position:absolute;left:0;right:0;text-align:center"><span class="chip dimc" style="font-size:19px"><span class="m">OCTOBER 28, 2026</span></span></div>'
           '<div data-k="svc_live" style="position:absolute;left:0;right:0;text-align:center"><span class="chip live" style="font-size:19px">LIVE <span class="m">&middot; OCTOBER 28, 2026</span></span></div></div>'
           '<div data-k="svc_247" class="lb2" style="font-size:20px;margin-top:20px;line-height:1.3"><span class="m">24/7</span> BETWEEN<br>REGISTERED WALLETS</div>'),
    ]


def _c1_networks() -> list[str]:
    """States 2 / 3: the five network tiles, the 5 NETWORKS NAMED counter, the 20 FIRMS SIGNED ring labels."""
    out = [el(f"n_{nm}", "tile left", S(NX, t, NW, NH), NET_INNER[nm]) for nm, t in zip(NAMES, NY)]
    out.append(el("counter", "", S(1684, 470, 140),
                  '<div class="num" style="font-size:112px">5</div><div class="lb" style="font-size:22px;margin-top:10px;line-height:1.2">NETWORKS<br>NAMED</div>'))
    out.append(el("ring_num", "num", S(RCX - 60, RCY - 26, 120, None, "font-size:46px;text-align:center"), "20"))
    out.append(el("ring", "", S(RCX + 86, RCY - 44),
                  '<div class="lb" style="font-size:31px">FIRMS SIGNED</div><div class="lb2" style="font-size:18px;margin-top:8px">FOR THE TOKENIZATION SERVICE</div>'))
    return out


def _c1_wallets() -> list[str]:
    """State 4: two REGISTERED WALLET tiles, the lane label, the protections badge. No retail tile."""
    wallet = ('<svg width="64" height="52" viewBox="0 0 64 52" style="margin-bottom:12px"><rect x="3" y="8" width="58" height="41" rx="8" fill="none" stroke="#B47EFF" stroke-width="4"/>'
              '<path d="M9 8 L44 2 L48 8" fill="none" stroke="#B47EFF" stroke-width="4" stroke-linejoin="round"/><rect x="40" y="22" width="21" height="14" rx="4" fill="#B47EFF"/></svg>')
    w4 = (wallet + '<div class="lb" style="font-size:40px;line-height:1.1">REGISTERED<br>WALLET</div>'
          '<div class="lb2" style="font-size:18px;margin-top:10px">DTC PARTICIPANT</div>')
    shield = ('<svg width="54" height="62" viewBox="0 0 54 62"><path d="M27 3 L50 11 V29 C50 45 40 55 27 59 C14 55 4 45 4 29 V11 Z" fill="rgba(153,69,255,.25)" stroke="#B47EFF" stroke-width="4"/>'
              '<path d="M16 31 L24 39 L39 22" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    return [
        el("wal_l", "tile", S(170, 400, 480, 240), w4),
        el("wal_r", "tile", S(1270, 400, 480, 240), w4),
        el("lbl4", "lb2", S(650, 418, 620, None, "font-size:19px;text-align:center"),
           'DTCC TOKENIZATION SERVICE &middot; <span class="m">24/7</span>'),
        el("prot", "tile lit", S(470, 738, 980, 112, "flex-direction:row;gap:26px"),
           shield + '<div class="lb" style="font-size:36px">SAME PROTECTIONS AS THE REAL SHARES</div>'),
    ]


def _token(k: str, x: float, y: float, r: float = 24) -> str:
    return (f'<g data-k="{k}"><circle cx="{x}" cy="{y}" r="{r+14}" fill="#9945FF" opacity=".45" filter="url(#bl8)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#tokg)" stroke="#E9DBFF" stroke-width="2"/>'
            f'<circle cx="{x}" cy="{y}" r="{r-9}" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="2"/></g>')


def _c1_overlays() -> str:
    """The comp-drawn moving parts, shown in place only in the -motion look-reference stills."""
    cert = ('<g data-k="mv_cert" transform="translate(486,492)"><rect x="0" y="0" width="44" height="56" rx="5" fill="#1B1530" stroke="#CA9FF5" stroke-width="2.5"/>'
            '<path d="M9 14 H35 M9 24 H35 M9 34 H26" stroke="#CA9FF5" stroke-width="2.5"/><circle cx="32" cy="44" r="6" fill="#B47EFF"/></g>')
    ov = packet("mv_s1", 1415, 555)
    ov += cert + _token("mv_tok", 1066, 520)
    ov += packet("mv_c1", 1150, 380, green=True) + packet("mv_c2", 1175, 488, green=True)
    ov += _token("mv_t4a", 860, 492, 26) + _token("mv_t4b", 1080, 492, 26) + _token("mv_t4c", 960, 548, 26)
    return svg(ov, z=4)


def _c1_states() -> list[State]:
    states = build_states([
        # state 1 (46.05-56.20)
        ("s1a", ["hdr1", "src", "t_dtcc1"], {}, {"frame": "ch-purple"}),
        ("s1b", ["t_buyer", "t_seller", "w_bd", "w_ds"], {}, None),
        ("s1c", [], {"t_dtcc1": "hot", "w_bd": "lit", "w_ds": "lit"}, None),
        ("s1d", ["c_clr", "c_set", "c_cus"], {"t_dtcc1": "lit"}, None),
        ("s1e", [], {"c_set": "on"}, None),
        ("s1f", [], {"c_cus": "on"}, None),
        # state 2 (63.60-78.95)
        ("s2a", ["hdr2", "src", "n_dtc", "t_svc", "svc_date", "svc_247"], {"n_dtc": "lit"}, {"reset": True, "frame": "ch-purple"}),
        ("s2b", ["-svc_date", "svc_live", "w_dtc", "l_elig"], {"t_svc": "hot", "w_dtc": "lit"}, None),
        ("s2c", ["trunk"], {"t_svc": "lit", "trunk": "lit"}, None),
        ("s2d", [], {"svc_247": "on"}, None),
        ("s2e", ["w_canton", "w_private", "n_canton", "n_private"], {"w_canton": "live", "w_private": "live", "n_canton": "live", "n_private": "live"}, None),
        # state 3 (83.30-97.00)
        ("s3a", ["-hdr2", "hdr3"], {}, None),
        ("s3b", ["w_solana", "n_solana"], {"w_solana": "lit dash", "n_solana": "sol hot"}, None),
        ("s3c", ["sol_chip"], {}, None),
        ("s3d", ["w_stellar", "w_arc", "n_stellar", "n_arc", "counter"], {"w_stellar": "dash dim", "w_arc": "dash dim", "n_stellar": "left dim", "n_arc": "left dim", "n_solana": "sol"}, None),
        ("s3e", [], {"n_solana": "sol hot"}, None),
        ("s3f0", ["ring"], {"n_solana": "sol"}, None),
        ("s3f", ["ring_fill", "ring_num"], {}, None),
        # state 4 (101.80-107.40)
        ("s4a", ["hdr4", "src", "wal_l", "wal_r", "rail4", "lbl4"], {}, {"reset": True, "frame": "ch-purple"}),
        ("s4b", [], {"wal_l": "lit", "wal_r": "lit", "rail4": "lit"}, None),
        ("s4c", ["prot"], {}, None),
    ])
    # motion reference stills (comp overlays shown in place; NOT swap bases)
    return states + [
        motion_ref(states, "s1c", ["mv_s1"], "s1c-motion"),
        motion_ref(states, "s2c", ["mv_cert", "mv_tok"], "s2c-motion"),
        motion_ref(states, "s2e", ["mv_c1", "mv_c2"], "s2e-motion"),
        motion_ref(states, "s4b", ["mv_t4a", "mv_t4b", "mv_t4c"], "s4b-motion"),
    ]


def build_C1() -> Built:
    E1 = "DTCC &middot; WALL STREET&rsquo;S PLUMBING"
    E2 = "DTCC &middot; THE TOKENIZATION SERVICE"
    b = [hdr("hdr1", E1, 'The company behind the <span class="hl">trade</span>'),
         hdr("hdr2", E2, 'Assets into <span class="hl">tokens</span>'),
         hdr("hdr3", E2, 'Solana is on the <span class="hl">roadmap</span>'),
         hdr("hdr4", E2, 'Between <span class="hl">registered</span> wallets'),
         src("src", "Sources: DTCC releases, October 28 and November 12, 2026 &middot; DTCC Tokenization Service overview"),
         _c1_wires()]
    b += _c1_trade() + _c1_service() + _c1_networks() + _c1_wallets()
    b.append(_c1_overlays())
    return DIAG, "THE system-design diagram: DTCC, its Tokenization Service and the networks", "\n".join(b), _c1_states()


# ---------------------------------------------------------------- C6 (Type 2, CH5 gradient)
RY = 640
RX = [330, 582, 834, 1086, 1338, 1590]
RUNGS = [
    ("OCTOBER 28, 2025", "BITWISE BSOL<br>STARTS TRADING", "live", "LIVE"),
    ("MAY 4, 2026", "WESTERN UNION<br>USDPT", "live", "LIVE"),
    ("JULY 28, 2026", "MORGAN STANLEY<br>SOLANA TRUST", "live", "LIVE"),
    ("OCTOBER 21, 2026", "ALPENGLOW", "live", "LIVE"),
    ("NO DATE", "ZELLEUSD<br>ON SOLANA", "plan", "BUILDING"),
    ("SECOND HALF OF 2027", "DTCC<br>ON SOLANA", "plan", "PLANNED"),
]
C6_CSS = """<style>
.rl.plan.glowing .lb{text-shadow:0 0 22px rgba(180,126,255,.7)}
.rl.plan.glowing .chip.plan{border-style:solid;box-shadow:0 0 24px rgba(153,69,255,.7);color:#fff}
.dimr{opacity:.32}
</style>"""


def _c6_rung_svg(i: int, x: int, kind: str) -> str:
    """One rung on the rail: its stem, and a SOLID green dot (shipped) or an OUTLINED purple one (planned)."""
    y0, y1 = (RY - 22, RY - 52) if i % 2 == 0 else (RY + 22, RY + 52)
    col = "#14F195" if kind == "live" else "#9945FF"
    g = f'<path data-k="r{i}" d="M{x},{y0} L{x},{y1}" stroke="{col}" stroke-width="3" fill="none" opacity=".8"/>'
    if kind == "live":
        return g + f'<g data-k="r{i}"><circle cx="{x}" cy="{RY}" r="28" fill="#14F195" opacity=".35" filter="url(#bl8)"/><circle cx="{x}" cy="{RY}" r="17" fill="#14F195"/></g>'
    return g + (f'<g data-k="r{i}"><circle data-k="halo{i}" cx="{x}" cy="{RY}" r="30" fill="#9945FF" opacity=".5" filter="url(#bl8)"/>'
                f'<circle cx="{x}" cy="{RY}" r="16" fill="#000" stroke="#9945FF" stroke-width="5"/></g>')


def _c6_label(i: int, x: int, rung: tuple[str, str, str, str]) -> str:
    """One rung's label block (date, title, chip), above the rail for even rungs and below it for odd ones."""
    date, title, kind, chip = rung
    dcol = "#14F195" if kind == "live" else "#CA9FF5"
    inner = (f'<div class="m" style="font-size:25px;color:{dcol};margin-bottom:8px">{date}</div>'
             f'<div class="lb" style="font-size:30px;line-height:1.12">{title}</div>'
             f'<div style="margin-top:12px"><span class="chip {kind}" style="font-size:17px;padding:5px 14px">{chip}</span></div>')
    pos = f"left:{x-220}px;width:440px;text-align:center;" + (f"bottom:{1080-(RY-58)}px;" if i % 2 == 0 else f"top:{RY+58}px;")
    return f'<div class="ab rl {kind}" data-k="r{i}" style="{pos}">{inner}</div>'


def _c6_rail_svg() -> str:
    split = 1212
    g = f'<path data-k="rail" d="M150,{RY} L{split},{RY}" stroke="#14F195" stroke-width="6" stroke-linecap="round" fill="none" style="filter:url(#gl)"/>'
    g += f'<path data-k="rail" d="M{split},{RY} L1770,{RY}" stroke="#9945FF" stroke-width="5" stroke-dasharray="16 12" fill="none" style="filter:url(#gl)"/>'
    g += f'<path data-k="rail" d="M1752,{RY-14} L1774,{RY} L1752,{RY+14}" stroke="#9945FF" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    for x in RX:
        g += f'<circle data-k="rail" cx="{x}" cy="{RY}" r="6" fill="#2E2350"/>'
    for i, (x, rung) in enumerate(zip(RX, RUNGS)):
        g += _c6_rung_svg(i, x, rung[2])
    g += packet("mv_pk5", RX[4] - 40, RY, r=8) + packet("mv_pk6", RX[5] - 40, RY, r=8)
    return svg(g, z=1)


def _c6_states() -> list[State]:
    states = build_states([
        ("start", ["hdr", "src", "legend"], {}, {"frame": "ch-grad"}),
        ("rail", ["rail"], {}, None),
        ("funds", ["r0", "r2", "halo4", "halo5"], {"halo4": "dimr", "halo5": "dimr"}, None),
        ("wu", ["r1"], {}, None),
        ("alpenglow", ["r3"], {}, None),
        ("zelle", ["r4"], {}, None),
        ("dtcc", ["r5"], {}, None),
        ("lit", [], {"halo4": "", "halo5": "", "r4": "glowing", "r5": "glowing"}, None),
    ])
    return states + [motion_ref(states, "dtcc", ["mv_pk5"], "dtcc-motion"), motion_ref(states, "lit", ["mv_pk6"], "lit-motion")]


def build_C6() -> Built:
    b = [hdr("hdr", "LINE IT ALL UP", 'What is <span class="g">live</span>, what is <span class="pu">coming</span>'), _c6_rail_svg()]
    b += [_c6_label(i, x, rung) for i, (x, rung) in enumerate(zip(RX, RUNGS))]
    b.append(el("legend", "", S(110, 960),
                '<span class="lb2" style="font-size:19px"><span style="display:inline-block;width:16px;height:16px;border-radius:50%;background:#14F195;box-shadow:0 0 10px #14F195;vertical-align:-2px;margin-right:10px"></span>SOLID: SHIPPED'
                '<span style="display:inline-block;width:14px;height:14px;border-radius:50%;border:3px solid #9945FF;vertical-align:-3px;margin:0 10px 0 40px"></span>OUTLINED: BUILDING OR PLANNED, NOT LIVE</span>'))
    b.append(src("src", "Sources: Bitwise (BSOL) &middot; Western Union, May 4, 2026 &middot; The Block, July 28, 2026 &middot; solana.com/upgrades/alpenglow &middot; Zelle at Breakpoint &middot; DTCC, November 12, 2026"))
    return DIAG, "The animated timeline: shipped vs planned", C6_CSS + "\n".join(b), _c6_states()
