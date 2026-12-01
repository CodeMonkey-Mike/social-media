#!/usr/bin/env python
"""build_cards.py: writes this video's 4 deck cards (3 code cards + THE CHECK) as two HTML sources, one per size.

  python build_cards.py            -> cards-code.html (1920x1080) + cards-code-vertical.html (1080x1920)
  python shoot.py cards-code.html --out ../../cards
  python shoot.py cards-code-vertical.html --out ../../vertical/cards --size 1080x1920

The code is copied from video-creation/livestream-repurpose/graph/batch_graph.py at commit e37c9012 (line numbers are
that file's) and from langgraph 1.2.10 (`Send`). Elisions are `...` inside a line (as SCRIPT.md shows it) or a
`· · ·` gap row. The vertical cards re-break the same code the way black would, so they carry no line numbers.
The look: base.css (the locked container stylesheet + the series components, copied unchanged from livestream-aws);
the only CSS here is layout for these cards, on the canonical tokens.
"""
import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700;900&family=DM+Sans:ital,'
         'wght@0,400;0,500;0,600;0,700;1,400&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">')

KW = {"for", "in", "def", "return", "if", "else", "not", "from", "import", "or", "and", "class", "lambda", "is"}
CONST = {"END", "START", "None", "True", "False"}
TOK = re.compile(r'(#.*$)|("(?:[^"\\]|\\.)*")|(\b\d+\b)|([A-Za-z_]\w*)|(\s+)|(.)')


def tokens(text):
    out, pos = [], 0
    for m in TOK.finditer(text):
        s = m.group(0)
        if m.group(1):
            cls = "sx-c"
        elif m.group(2):
            cls = "sx-s"
        elif m.group(3):
            cls = "sx-n"
        elif m.group(4):
            cls = "sx-k" if s in KW else "sx-d" if s in CONST else "sx-p"
        elif m.group(5):
            cls = None
        else:
            cls = "sx-p"
        out.append((m.start(), m.end(), s, cls))
        pos = m.end()
    assert pos == len(text), text
    return out


def render_code(text, marks, ptrs=(), state=None):
    """Every token in its own span (the resting dim works on spans); marks and pointers wrap whole tokens.
    ptrs = (substring, states it is on in, {state: (anchor, dx, dy)} for its arrow). The pointer span is written in
    every state (only its class changes), so two states differ only where the pointer is drawn."""
    wraps = []   # (start, end, priority (0 = outer), open, close)
    for sub in marks:
        i = text.index(sub)
        wraps.append((i, i + len(sub), 1, '<mark class="cc-mark">', "</mark>"))
    for sub, on, arrows in ptrs:
        i = text.index(sub)
        cls = "ptr on" if state in on else "ptr"
        if sub in marks:
            cls += " ptr-mk"   # the outline is drawn on the mark, inside its fill box (QA 2026-11-30)
        attr = ""
        if state in arrows:
            anchor, dx, dy = arrows[state]
            attr = f' data-arrow="{anchor},{dx},{dy}"'
        wraps.append((i, i + len(sub), 0, f'<span class="{cls}"{attr}>', "</span>"))
    toks = tokens(text)
    for a, b, *_ in wraps:
        assert any(t[0] == a for t in toks) and any(t[1] == b for t in toks), (text, text[a:b])
    out = []
    for a, b, s, cls in toks:
        for w in sorted([w for w in wraps if w[0] == a], key=lambda w: (-(w[1] - w[0]), w[2])):
            out.append(w[3])
        out.append(html.escape(s) if cls is None else f'<span class="{cls}">{html.escape(s)}</span>')
        for w in sorted([w for w in wraps if w[1] == b], key=lambda w: (w[1] - w[0], -w[2])):
            out.append(w[4])
    return "".join(out)


# ---- row builders -------------------------------------------------------------------------------------------------
def L(code, ln=None, lit=(), marks=(), tag=None, ptr=()):
    ind = len(code) - len(code.lstrip(" "))
    return {"k": "line", "ln": ln, "ind": ind, "text": code.lstrip(" "), "lit": set(lit), "marks": marks, "tag": tag,
            "ptr": ptr}


def G():
    return {"k": "gap"}


def A(line, items, lit=(), height=58, comment=None):
    """Labels under `line` (an L row): items = (substring, label, drop px). comment = (text, substring it ends under)."""
    it = []
    for sub, label, drop in items:
        col = line["ind"] + line["text"].index(sub)
        it.append((col, len(sub), label, drop))
    cm = None
    if comment:
        text, under = comment
        end = line["ind"] + line["text"].index(under) + len(under)
        cm = (end - len(text), text)
    return {"k": "ann", "items": it, "lit": set(lit), "h": height, "comment": cm}


def GRP(rows, label, col, lit=(), vertical=False):
    return {"k": "grp", "rows": rows, "label": label, "col": col, "lit": set(lit), "vertical": vertical}


def is_lit(row, state):
    return "all" in row["lit"] or state in row["lit"]


def render_rows(rows, state, numbers):
    out = []
    for r in rows:
        if r["k"] == "line":
            cls = "cc-line lit" if is_lit(r, state) else "cc-line"
            ln = str(r["ln"]) if (numbers and r["ln"]) else ""
            tag = ""
            if r["tag"]:
                tag = f'<span class="cc-tag">{html.escape(r["tag"])}</span>'
            out.append(f'<div class="{cls}" style="--ind:{r["ind"]}"><span class="cc-ln">{ln}</span>'
                       f'<span class="cc-tx">{render_code(r["text"], r["marks"] if is_lit(r, state) else (), r["ptr"], state)}</span>{tag}</div>')
        elif r["k"] == "gap":
            out.append('<div class="cc-gap"><span class="cc-ln"></span><span class="cc-tx"><span class="cc-dots">· · ·</span></span></div>')
        elif r["k"] == "ann":
            cls = "cc-ann lit" if is_lit(r, state) else "cc-ann"
            items = []
            for col, n, label, drop in r["items"]:
                items.append(f'<div class="ann" style="left:{col}ch;width:{n}ch"><div class="ann-b"></div>'
                             f'<div class="ann-s" style="height:{drop}px"></div><div class="ann-t">{html.escape(label)}</div></div>')
            if r["comment"]:
                col, text = r["comment"]
                items.append(f'<div class="ann-cm" style="left:{col}ch">{html.escape(text)}</div>')
            out.append(f'<div class="{cls}"><span class="cc-ln"></span><div class="ann-box" style="height:{r["h"]}px">'
                       + "".join(items) + "</div></div>")
        elif r["k"] == "grp":
            cls = "grp lit" if is_lit(r, state) else "grp"
            if r["vertical"]:
                out.append(f'<div class="{cls} grp-v"><div class="grp-head"><span class="cc-ln"></span>'
                           f'<span class="grp-t" style="--col:{r["col"]}">{html.escape(r["label"])}</span></div>'
                           f'<div class="grp-body">{render_rows(r["rows"], state, numbers)}'
                           f'<div class="grp-br" style="left:calc(var(--gut) + var(--gap) + {r["col"]} * var(--cc-fs) * .6)"></div></div></div>')
            else:
                out.append(f'<div class="{cls}">{render_rows(r["rows"], state, numbers)}'
                           f'<div class="grp-br" style="left:calc(var(--gut) + var(--gap) + {r["col"]} * var(--cc-fs) * .6)"></div>'
                           f'<div class="grp-t" style="left:calc(var(--gut) + var(--gap) + {r["col"] + 2} * var(--cc-fs) * .6)">'
                           f'{html.escape(r["label"])}</div></div>')
    return "".join(out)


def code_card(fid, ey, title, blocks, state, numbers, extra_cls=""):
    parts = []
    for label, rows in blocks:
        parts.append(f'<div class="cc-block"><div class="cc-label">{html.escape(label)}</div>'
                     f'{render_rows(rows, state, numbers)}</div>')
    return (f'<section class="frame code-frame {extra_cls}" id="{fid}">\n'
            f'  <div class="orb" style="width:600px;height:600px;background:var(--accent-cyan);top:-220px;right:-160px"></div>\n'
            f'  <div class="cc-wrap"><div class="ey">{ey}</div><h1 class="cc-title">{title}</h1>\n'
            f'  <div class="cc-panel">{"".join(parts)}</div></div>\n</section>\n')


# ---- THE CARDS ------------------------------------------------------------------------------------------------------
SEP = "  ·  "


def subgraph_node(vertical):
    if not vertical:
        l1744 = L(' ' * 17 + '("lane2_build", lane2_build), ("clip_build", build_clip_graph()),', 1744, lit=["all"],
                  marks=['"clip_build"', "build_clip_graph()"],
                  ptr=[('"clip_build"', {"clip-build"}, {"clip-build": ("t:0.9", 100, -75)}),
                       ("build_clip_graph()", {"clip-build"}, {})])
        b1 = [L('for name, fn in [("intake", intake), ("register", register),', 1739),
              G(),
              l1744,
              A(l1744, [('"clip_build"', "NAME", 0), ("build_clip_graph()", "WHAT IT RUNS", 0)], lit=["all"], height=96,
                comment=("# what it runs is a compiled graph", "build_clip_graph()")),
              G(),
              L("    g.add_node(name, fn)", 1747, lit=["all"],
                ptr=[("add_node", {"add-node"}, {"add-node": ("t", 105, -62)})])]
        four = [L('g.add_node("plan", clip_plan)', 1473), L('g.add_node("images", clip_images)', 1474),
                L('g.add_node("image_check", clip_image_check)', 1475), L('g.add_node("build", clip_build_short)', 1476)]
        b2 = [L("g = StateGraph(ClipBuildState, output_schema=ClipBuildOutput)", 1472),
              GRP(four, "THE 4 STEPS ARE ITS 4 NODES", 45, lit=["all"]),
              G(),
              L("return g.compile()", 1482, marks=["g.compile()"])]
    else:
        lt = L('    ("clip_build", build_clip_graph()),', lit=["all"], marks=['"clip_build"', "build_clip_graph()"],
               ptr=[('"clip_build"', {"clip-build"}, {"clip-build": ("t:0.97", 88, -66)}),
                    ("build_clip_graph()", {"clip-build"}, {})])
        b1 = [L("for name, fn in ["),
              G(),
              lt,
              A(lt, [('"clip_build"', "NAME", 0), ("build_clip_graph()", "WHAT IT RUNS", 0)], lit=["all"], height=96,
                comment=("# what it runs is a compiled graph", "build_clip_graph()")),
              G(),
              L("]:"),
              L("    g.add_node(name, fn)", lit=["all"],
                ptr=[("add_node", {"add-node"}, {"add-node": ("t", 105, -62)})])]
        four = [L('g.add_node("plan", clip_plan)'), L('g.add_node("images", clip_images)'),
                L('g.add_node("image_check", clip_image_check)'), L('g.add_node("build", clip_build_short)')]
        b2 = [L("g = StateGraph("), L("    ClipBuildState, output_schema=ClipBuildOutput"), L(")"),
              GRP(four, "THE 4 STEPS ARE ITS 4 NODES", 44, lit=["all"], vertical=True),
              G(),
              L("return g.compile()")]
    return [("batch_graph.py" + SEP + "build_batch_graph", b1), ("batch_graph.py" + SEP + "build_clip_graph", b2)]


def send_code(vertical):
    ctor = L("Send(node: str, arg: Any, *, timeout=None)", lit=["class"])
    a = [L("from langgraph.types import Send", lit=["class"],
           ptr=[("Send", {"class"}, {"class": ("r", 130, 0)})]),
         ctor,
         A(ctor, [("node: str", "NODE: THE NODE TO RUN", 40), ("arg: Any", "ARG: ITS INPUT", 0)], lit=["class"], height=100)]
    if not vertical:
        b = [L("def _send_clips(state: BatchState):", 1537),
             G(),
             L('    plan = state.get("build_plan") or {}', 1539),
             L('    if not plan.get("todo"):', 1540),
             L('        return "lane2_build_join"', 1541),
             L('    return [Send("clip_build", {"clip": c, ...}) for c in plan["todo"]]', 1542, lit=["list"],
               marks=['Send("clip_build", {"clip": c, ...})'])]
    else:
        b = [L("def _send_clips(state: BatchState):"),
             G(),
             L('    plan = state.get("build_plan") or {}'),
             L('    if not plan.get("todo"):'),
             L('        return "lane2_build_join"'),
             L("    return [", lit=["list"]),
             L('        Send("clip_build", {"clip": c, ...})', lit=["list"]),
             L('        for c in plan["todo"]', lit=["list"]),
             L("    ]", lit=["list"])]
    return [("langgraph 1.2.10" + SEP + "langgraph.types.Send", a),
            ("batch_graph.py" + SEP + "_send_clips, the conditional edge after lane2_build"
             if not vertical else "batch_graph.py" + SEP + "_send_clips", b)]


def routing_code(vertical):
    if not vertical:
        e = L('g.add_conditional_edges("image_check", _after_image_check, ["images", "build", END])', 1480, lit=["all"],
              ptr=[("add_conditional_edges", {None}, {None: ("b", -70, 88)})])
        a = [e, A(e, [('"image_check"', "SOURCE", 0), ("_after_image_check", "PATH\n(THE ROUTING FUNCTION)", 0),
                      ('["images", "build", END]', "PATH_MAP", 0)], lit=["all"], height=92)]
        b = [L("def _after_image_check(state: ClipBuildState) -> str:", 1463),
             G(),
             L('    if state.get("error"):', 1465),
             L("        return END", 1466),
             L('    return "build" if state.get("images_done") else "images"', 1467, lit=["all"],
               marks=['"build"', '"images"'])]
    else:
        a = [L("g.add_conditional_edges(", lit=["all"],
               ptr=[("add_conditional_edges", {None}, {None: ("b:0.8", 100, 40)})]),
             L('    "image_check",', lit=["all"], tag="SOURCE"),
             L("    _after_image_check,", lit=["all"], tag="PATH (THE ROUTING FUNCTION)"),
             L('    ["images", "build", END],', lit=["all"], tag="PATH_MAP"),
             L(")", lit=["all"])]
        b = [L("def _after_image_check("), L("    state: ClipBuildState,"), L(") -> str:"),
             G(),
             L('    if state.get("error"):'),
             L("        return END"),
             L("    return (", lit=["all"]),
             L('        "build"', lit=["all"], marks=['"build"']),
             L('        if state.get("images_done")', lit=["all"]),
             L('        else "images"', lit=["all"], marks=['"images"']),
             L("    )", lit=["all"])]
    return [("batch_graph.py" + SEP + "build_clip_graph", a), ("batch_graph.py" + SEP + "_after_image_check", b)]


CHECK_ROWS = [("setup", "THE REAL BATCH GRAPH WITH FAKE AGENTS", "69 CHECKS, AROUND 15 S"),
              ("old", "PASSED ON THE OLD CODE", "A CHARACTERIZATION TEST"),
              ("new", "PASSED ON THE NEW GRAPH", ""),
              ("mutants", "6 BREAKAGES, 6 CAUGHT", "MUTATION TESTING")]
TICK = ('<svg viewBox="0 0 24 24" class="ck-tick"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" '
        'stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def check_card(state):
    order = [r[0] for r in CHECK_ROWS]
    cur = order.index(state)
    rows = []
    for i, (_, t, d) in enumerate(CHECK_ROWS):
        cls = "ck-row lit" if i == cur else "ck-row done" if i < cur else "ck-row"
        dd = f'<div class="ck-d">{d}</div>' if d else ""
        rows.append(f'<div class="{cls}"><div class="ck-m"><span class="ck-n">{i + 1}</span>{TICK}</div>'
                    f'<div class="ck-b"><div class="ck-t">{t}</div>{dd}</div></div>')
    return (f'<section class="frame ck-frame" id="check-{state}">\n'
            f'  <div class="orb" style="width:600px;height:600px;background:var(--accent-cyan);top:-220px;right:-160px"></div>\n'
            f'  <div class="ey">THE PROOF</div>\n  <h1>The <span class="c">check</span></h1>\n  <div class="divider"></div>\n'
            f'  <div class="ck">{"".join(rows)}</div>\n</section>\n')


CSS = """
body{display:flex;flex-direction:column;gap:40px;align-items:flex-start}
.frame>*{flex-shrink:0}
h1{font-variant-numeric:lining-nums}

/* ---- code cards: the base.css CODE CARD, a tighter gutter so a real 84-character line fits at 30 px ---- */
.frame.code-frame{padding:0 100px;--cc-fs:30px;--gut:calc(var(--cc-fs) * 2.4 + 28px);--gap:calc(var(--cc-fs) * .8)}
.code-frame .cc-title{font-size:62px}
.code-frame .cc-panel{margin-top:30px;padding:14px 0 18px}
.code-frame .cc-line,.code-frame .cc-gap,.code-frame .cc-ann,.code-frame .grp-head{display:grid;
  grid-template-columns:var(--gut) 1fr;column-gap:var(--gap);position:relative;padding:0 40px 0 0}
.code-frame .cc-label{font-size:24px;white-space:pre;padding:8px 40px 8px calc(var(--gut) + var(--gap));color:var(--text-secondary)}
.code-frame .cc-block+.cc-block{margin-top:14px;padding-top:8px}
.code-frame .cc-gap .cc-tx{line-height:1.1}
.code-frame .cc-line:not(.lit) .cc-tx>mark{background:none;box-shadow:none}
/* labels under a lit line: a bracket under the argument, its name under the bracket */
.ann-box{position:relative;font-family:'JetBrains Mono',monospace;font-size:var(--cc-fs)}
.ann{position:absolute;top:0}
.ann-b{height:14px;margin-top:3px;border:3px solid var(--text-muted);border-top:none;border-radius:0 0 7px 7px}
.ann-s{width:3px;background:var(--text-muted)}
.ann-t{font-size:23px;font-weight:700;letter-spacing:.08em;white-space:pre;color:var(--text-secondary);margin-top:6px;line-height:1.3}
.ann-cm{position:absolute;top:52px;font-size:var(--cc-fs);font-style:italic;color:var(--text-secondary);white-space:pre}
.cc-ann.lit .ann-b{border-color:var(--accent-cyan)}
.cc-ann.lit .ann-s{background:var(--accent-cyan)}
.cc-ann.lit .ann-t{color:var(--accent-cyan)}
.cc-ann.lit .ann-cm{color:color-mix(in srgb,var(--accent-cyan) 55%,var(--text-primary))}
/* a group of lines with a bracket on the right and its label */
.grp{position:relative}
.grp-br{position:absolute;top:6px;bottom:6px;width:22px;font-family:'JetBrains Mono',monospace;font-size:var(--cc-fs);
  border:3px solid var(--text-muted);border-left:none;border-radius:0 10px 10px 0}
.grp-t{position:absolute;top:50%;transform:translateY(-50%);font-family:'JetBrains Mono',monospace;font-size:var(--cc-fs);
  white-space:nowrap}
.grp-t{font-size:26px;font-weight:700;letter-spacing:.08em;color:var(--text-secondary)}
.grp.lit .grp-br{border-color:var(--accent-cyan)}
.grp.lit .grp-t{color:var(--accent-cyan)}
/* a label at the right end of one code line (vertical routing-code) */
.cc-tag{position:absolute;right:24px;top:50%;transform:translateY(-50%);font-family:'JetBrains Mono',monospace;font-size:23px;
  font-weight:700;letter-spacing:.06em;color:var(--text-secondary);white-space:nowrap}
.cc-line.lit .cc-tag{color:var(--accent-cyan)}

/* ---- THE POINTER (Mike, 2026-11-30 fix round): the token he names gets a cyan rounded outline with the lit-line
   glow, and a solid cyan arrow comes in from clear space. outline + box-shadow never move layout, so a state with the
   pointer and one without are pixel-identical elsewhere. The arrow is drawn by POINTER_JS below. */
.ptr{border-radius:6px}
.ptr.on{outline:3px solid var(--accent-cyan);outline-offset:2px;box-shadow:0 0 26px rgba(0,194,255,.45)}
/* on a marked token the outline sits on the mark itself, pulled 2 px inside its fill box, so the characters on either
   side (the "(" before, the "," or ")" after) are never touched; the mark's own cyan underline stays */
.ptr.on.ptr-mk{outline:none;box-shadow:none}
.ptr.on.ptr-mk>mark.cc-mark{outline:3px solid var(--accent-cyan);outline-offset:-2px;
  box-shadow:inset 0 -4px 0 var(--accent-cyan),0 0 26px rgba(0,194,255,.45)}

/* ---- THE CHECK: 4 rows, one lit (cyan), the ones before it done (green tick) ---- */
.ck{display:flex;flex-direction:column;gap:18px;width:100%;max-width:1640px}
.ck-row{display:grid;grid-template-columns:64px 1fr;column-gap:34px;align-items:center;padding:26px 38px;border-radius:18px;
  background:rgba(255,255,255,.02);border:1px solid var(--border);position:relative}
.ck-row::before{content:"";position:absolute;left:-1px;top:16px;bottom:16px;width:6px;border-radius:3px;background:transparent}
.ck-m{width:64px;height:64px;border-radius:50%;border:3px solid var(--text-muted);position:relative;display:flex;
  align-items:center;justify-content:center}
.ck-n{font-family:'JetBrains Mono',monospace;font-weight:600;font-size:30px;color:var(--text-muted)}
.ck-tick{position:absolute;inset:10px;width:38px;height:38px;color:var(--bg-deep);opacity:0}
.ck-t{font-family:'JetBrains Mono',monospace;font-weight:600;font-size:36px;letter-spacing:.04em;color:var(--text-secondary);line-height:1.2}
.ck-d{font-family:'JetBrains Mono',monospace;font-weight:600;font-size:27px;letter-spacing:.08em;color:var(--text-secondary);margin-top:10px}
.ck-row.lit{background:rgba(0,194,255,.08);border-color:rgba(0,194,255,.45);box-shadow:0 0 44px rgba(0,194,255,.10)}
.ck-row.lit::before{background:var(--accent-cyan)}
.ck-row.lit .ck-m{border-color:var(--accent-cyan)}
.ck-row.lit .ck-n{color:var(--accent-cyan)}
.ck-row.lit .ck-t{color:var(--text-primary)}
.ck-row.lit .ck-d{color:var(--accent-cyan)}
/* a done row keeps a green tick but rests dim: only the lit row is full bright (visual-qa 2026-11-30) */
.ck-row.done .ck-m{border-color:rgba(0,230,138,.55);background:transparent}
.ck-row.done .ck-n{opacity:0}
.ck-row.done .ck-tick{opacity:1;color:var(--accent-green)}
.ck-row.done .ck-t{color:var(--text-secondary)}
"""

CSS_V = """
/* ---- VERTICAL 1080x1920: content in the band y 120..1450, the lower part kept light; code re-broken, no numbers ---- */
.frame{width:1080px;height:1920px;padding:120px 72px 470px}
.frame.code-frame{padding:120px 72px 470px;--gut:14px;--gap:14px}
.code-frame .cc-title{font-size:64px;text-wrap:balance}
.code-frame .cc-line,.code-frame .cc-gap,.code-frame .cc-ann,.code-frame .grp-head{padding-right:24px}
.code-frame .cc-label{font-size:23px;padding-right:20px;white-space:normal}
.code-frame .cc-panel{margin-top:28px}
.ann-t{font-size:24px}
.grp-v .grp-body{position:relative}
.grp-head{padding-top:4px;padding-bottom:6px}
.grp-v .grp-t{position:static;transform:none;font-size:24px}
.ck-frame h1{font-size:96px}
.ck{gap:18px}
.ck-row{grid-template-columns:60px 1fr;column-gap:26px;padding:28px 28px}
.ck-m{width:60px;height:60px}
.ck-tick{inset:8px;width:38px;height:38px}
.ck-t{font-size:34px;line-height:1.25;text-wrap:balance}
.ck-d{font-size:27px;line-height:1.35}
.ey{font-size:26px;margin-bottom:22px}
"""


POINTER_JS = """
<script>
/* Draws every pointer arrow: data-arrow="anchor,dx,dy" on a .ptr span = the arrow's tail sits (dx,dy) px from the
   anchor point (t b l r tl tr bl br) of the token's outline, the head stops 6 px short of the outline. Then it checks
   the arrow against every piece of text on the card and the frame bounds (vertical: above y 1450); a hit is thrown
   as a page error, which shoot.py reports as FAIL. */
function drawPointers(){
  const OFF = 5, GAP = 6, HEAD = 30, HW = 15, SW = 6;
  document.querySelectorAll('.ptr[data-arrow]').forEach(el => {
    const mk = el.classList.contains('ptr-mk') ? el.querySelector(':scope > mark') : null;
    const fr = el.closest('.frame'), F = fr.getBoundingClientRect(), R = (mk || el).getBoundingClientRect();
    const O = mk ? 1 : OFF;   /* the outline's outer edge: 1 px out on a mark (offset -2, width 3), 5 px otherwise */
    const [anc, dx, dy] = el.dataset.arrow.split(','); const vx = +dx, vy = +dy;
    const [anchor, fs] = anc.split(':'); const f = fs === undefined ? 0.5 : +fs;   /* 'b:0.85' = 85 % along the edge */
    const l = R.left - F.left - O, r = R.right - F.left + O, t = R.top - F.top - O, b = R.bottom - F.top + O;
    const cx = l + (r - l) * f, cy = t + (b - t) * f;
    const P = {t:[cx,t], b:[cx,b], l:[l,cy], r:[r,cy], tl:[l,t], tr:[r,t], bl:[l,b], br:[r,b]}[anchor];
    const len = Math.hypot(vx, vy), ux = vx / len, uy = vy / len;
    const tip = [P[0] + ux * GAP, P[1] + uy * GAP], tail = [P[0] + vx, P[1] + vy];
    const base = [tip[0] + ux * HEAD, tip[1] + uy * HEAD], nx = -uy, ny = ux;
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('class', 'ptr-arrow');
    svg.setAttribute('width', F.width); svg.setAttribute('height', F.height);
    svg.setAttribute('style', 'position:absolute;left:0;top:0;z-index:6;pointer-events:none;overflow:visible;' +
      'filter:drop-shadow(0 0 10px rgba(0,194,255,.55))');
    svg.innerHTML = '<line x1="' + tail[0] + '" y1="' + tail[1] + '" x2="' + (base[0] - ux * 2) + '" y2="' + (base[1] - uy * 2) +
      '" stroke="#00c2ff" stroke-width="' + SW + '" stroke-linecap="round"/>' +
      '<polygon points="' + tip.join(',') + ' ' + (base[0] + nx * HW) + ',' + (base[1] + ny * HW) + ' ' +
      (base[0] - nx * HW) + ',' + (base[1] - ny * HW) + '" fill="#00c2ff" stroke="#00c2ff" stroke-width="2" stroke-linejoin="round"/>';
    fr.appendChild(svg);
    /* the check: sample the shaft and the head (with their half-widths) against every text box on the card */
    const pts = [];
    for (let k = 0; k <= 1; k += 0.01) {
      const x = tail[0] + (tip[0] - tail[0]) * k, y = tail[1] + (tip[1] - tail[1]) * k;
      const d = Math.hypot(x - tip[0], y - tip[1]);
      const w = d <= HEAD ? Math.max(SW / 2, HW * d / HEAD) : SW / 2;   /* the head is a triangle: 0 at the tip, HW at its base */
      for (const s of [-1, 0, 1]) pts.push([x + nx * w * s, y + ny * w * s]);
    }
    const sel = '.cc-tx span:not(.ptr), .cc-ln, .ann-t, .ann-cm, .cc-label, .cc-tag, .grp-t, .cc-dots, .ey, .cc-title, mark';
    const boxes = [];
    /* the pointed token itself: its outline box (the arrow must stop outside the outline) instead of its glyph boxes */
    boxes.push([l + 1, t + 1, r - 1, b - 1, 'its own outline']);
    fr.querySelectorAll(sel).forEach(e => { if (!e.textContent.trim() || el.contains(e)) return;
      const rg = document.createRange(); rg.selectNodeContents(e);   /* the text itself, not a block's full width */
      for (const q of rg.getClientRects()) if (q.width > 0) boxes.push([q.left - F.left - 2, q.top - F.top - 2, q.right - F.left + 2, q.bottom - F.top + 2, e.textContent.trim().slice(0, 30)]); });
    /* the focus bar (6 px, left edge of every lit line) */
    fr.querySelectorAll('.cc-line.lit').forEach(e => { const q = e.getBoundingClientRect();
      boxes.push([q.left - F.left - 3, q.top - F.top, q.left - F.left + 9, q.bottom - F.top, 'the focus bar']); });
    /* the card: the arrow stays inside the code panel, 6 px clear of its edge */
    const C = el.closest('.cc-panel').getBoundingClientRect();
    const cl = C.left - F.left + 6, ct = C.top - F.top + 6, cr = C.right - F.left - 6, cb = C.bottom - F.top - 6;
    const maxY = F.height > F.width ? 1450 : F.height;
    const bad = [];
    for (const [x, y] of pts) {
      if (x < 4 || y < 4 || x > F.width - 4 || y > maxY - 4) bad.push('out of bounds at ' + Math.round(x) + ',' + Math.round(y));
      if (x < cl || y < ct || x > cr || y > cb) bad.push('off the card at ' + Math.round(x) + ',' + Math.round(y));
      for (const bx of boxes) if (x > bx[0] && x < bx[2] && y > bx[1] && y < bx[3]) bad.push('covers "' + bx[4] + '"');
    }
    const rep = fr.id + ': arrow ' + Math.round(len - GAP) + ' px, tail ' + tail.map(Math.round) + ', tip ' + tip.map(Math.round);
    (window.__ptr = window.__ptr || []).push(rep + (bad.length ? ' FAIL ' + [...new Set(bad)].join('; ') : ' clear'));
    if (bad.length) setTimeout(() => { throw new Error('pointer ' + rep + ': ' + [...new Set(bad)].join('; ')); });
  });
}
document.fonts.ready.then(drawPointers);
</script>
"""


def page(title, sections, vertical):
    style_v = f"<style>{CSS_V}</style>" if vertical else ""
    return (f'<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="UTF-8">\n<title>{title}</title>\n'
            f'<!-- written by build_cards.py; do not hand-edit. Code: batch_graph.py @ e37c9012, langgraph 1.2.10.\n'
            f'     Words: SCRIPT.md CARDS; numbers: RESEARCH.md section 2 (69 checks, 15 s, 6 breakages). -->\n'
            f'{FONTS}\n<link href="base.css" rel="stylesheet">\n<style>{CSS}</style>\n{style_v}\n</head>\n<body>\n'
            f'<div style="position:absolute;left:-9999px;top:0" aria-hidden="true"><span style="font-family:\'Playfair Display\'">Aa</span>'
            f'<span style="font-family:\'DM Sans\'">Aa</span><span style="font-family:\'JetBrains Mono\'">Aa</span></div>\n'
            + "".join(sections) + POINTER_JS + "</body>\n</html>\n")


def build(vertical):
    numbers = not vertical
    s = []
    for st in ("add-node", "clip-build"):
        s.append(code_card(f"subgraph-node-{st}", "THE SUBGRAPH", 'A node that runs a <span class="c">compiled graph</span>',
                           subgraph_node(vertical), st, numbers))
    for st in ("class", "list"):
        s.append(code_card(f"send-code-{st}", "THE FAN-OUT", 'One <span class="c">Send</span> per short',
                           send_code(vertical), st, numbers))
    s.append(code_card("routing-code", "THE RETRY", 'The loop is an <span class="c">edge</span>',
                       routing_code(vertical), None, numbers))
    for st in ("setup", "old", "new", "mutants"):
        s.append(check_card(st))
    return s


if __name__ == "__main__":
    (HERE / "cards-code.html").write_text(page("additional-nodes: deck cards 16:9", build(False), False), encoding="utf-8")
    (HERE / "cards-code-vertical.html").write_text(page("additional-nodes: deck cards vertical", build(True), True),
                                                    encoding="utf-8")
    print("wrote cards-code.html, cards-code-vertical.html")
