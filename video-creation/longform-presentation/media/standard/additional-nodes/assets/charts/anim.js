/* anim.js: the TIME-DRIVEN half of the series chart kit, for this video's 3 animated charts (supersteps, fanout, crash),
   additional-nodes, 2026-11-30. Loaded after chart.css (the series look, copied unchanged from livestream-aws) and
   anim.css, by the 16:9 pages in this folder and by their 9:16 twins in ../vertical/charts/ (<html data-orient="port">).

   THE CONTRACT (video-creation/longform-presentation/skills/card-overlays/card-overlays.md, kind clip): a page builds its
   DOM once, in absolute pixels (nothing in the layout is measured from text), then window.setT(t) sets EVERY changing
   property from t alone: no CSS transition or animation, no requestAnimationFrame, no timer, nothing kept between two
   calls. html_clip.py screenshots setT(f / 30) frame by frame, so the page IS the clip, and the same t always gives the
   same pixels. Past its last move a page holds still.

   The looks are chart.css's; this file only blends between them over time:
     rest = the family's resting node (muted, readable)   lit  = cyan   #00c2ff, running / the part talked about
     done = green #00e68a, finished                        kill = red    #ff4060, killed
     wait = gold  #ffd700, waiting on another short (the caveat the supersteps chart is about)

   K.qa() is the per-frame self-check (chart.js's rules, applied to what is visible at the current t): text under the
   floor (22px, 28px in portrait), text outside the safe area (20px; portrait 60px from the sides and nothing below
   y 1450), text spilling out of its box, two different labels overlapping, a font that did not load. */
(function () {
  "use strict";
  var K = window.K = {};
  var NS = "http://www.w3.org/2000/svg";
  K.portrait = document.documentElement.getAttribute("data-orient") === "port";

  /* ---------- time ---------- */
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function lerp(a, b, u) { return a + (b - a) * u; }
  function prog(t, t0, d) { return d > 0 ? clamp((t - t0) / d, 0, 1) : (t >= t0 ? 1 : 0); }
  function eIO(u) { return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; }   // calm both ends
  function eOut(u) { return 1 - Math.pow(1 - u, 3); }
  // 0 -> 1 from t0 over d seconds (eased both ends)
  function up(t, t0, d) { return eIO(prog(t, t0, d == null ? 0.4 : d)); }
  // on between a and b: in at a over fi, out at b over fo
  function win(t, a, b, fi, fo) {
    fi = fi == null ? 0.4 : fi;
    return Math.min(up(t, a, fi), 1 - up(t, b, fo == null ? fi : fo));
  }
  // a progress bar from t0 to t1: steady in the middle, eased into its landing, so it reads as work that finishes
  function bar(t, t0, t1) { var u = prog(t, t0, t1 - t0); return 0.7 * u + 0.3 * eIO(u); }
  // a bar that slows to a stop at `at` when the chart holds (it is still running, the chart just stops watching)
  function barStop(t, t0, t1, at) { var u = prog(t, t0, t1 - t0); return at * (1 - (1 - u) * (1 - u)); }
  K.clamp = clamp; K.lerp = lerp; K.prog = prog; K.eIO = eIO; K.eOut = eOut;
  K.up = up; K.win = win; K.bar = bar; K.barStop = barStop;
  K.f = function (v, n) { return (+v).toFixed(n == null ? 2 : n); };

  /* ---------- colour ---------- */
  var C = K.C = {
    cyan: [0, 194, 255], green: [0, 230, 138], red: [255, 64, 96], gold: [255, 215, 0],
    ink: [232, 234, 240], sec: [136, 146, 164], wire: [74, 82, 99]
  };
  function rgba(c, a) { return "rgba(" + c[0] + "," + c[1] + "," + c[2] + "," + clamp(a, 0, 1).toFixed(3) + ")"; }
  function mixc(c1, c2, u) {
    return [Math.round(lerp(c1[0], c2[0], u)), Math.round(lerp(c1[1], c2[1], u)), Math.round(lerp(c1[2], c2[2], u))];
  }
  K.rgba = rgba; K.mixc = mixc;

  /* ---------- the looks (chart.css .node / .node.on / .zone / .zone.on; done, kill and wait built the same way) ---------- */
  var NODE = {
    rest: { e: C.sec, ea: .34, t1: 0, t2: 0, r: 0, g: 0, ink: .66 },
    lit:  { e: C.cyan, ea: 1, c: C.cyan, t1: .15, t2: .05, r: .30, g: .30, ink: 1 },
    done: { e: C.green, ea: .62, c: C.green, t1: .09, t2: .03, r: .16, g: .10, ink: .90 },
    kill: { e: C.red, ea: 1, c: C.red, t1: .15, t2: .05, r: .30, g: .28, ink: 1 },
    wait: { e: C.gold, ea: .75, c: C.gold, t1: .11, t2: .035, r: .22, g: .16, ink: .95 }
  };
  var ZONE = {
    rest: { e: C.sec, ea: .34, t1: 0, t2: 0, r: 0, g: 0, ink: .66 },
    lit:  { e: C.cyan, ea: 1, c: C.cyan, t1: .07, t2: .02, r: .26, g: .20, ink: 1 },
    done: { e: C.green, ea: .55, c: C.green, t1: .05, t2: .015, r: .12, g: .08, ink: .90 },
    kill: { e: C.red, ea: .92, c: C.red, t1: .07, t2: .02, r: .24, g: .16, ink: 1 },
    wait: { e: C.gold, ea: .70, c: C.gold, t1: .06, t2: .02, r: .18, g: .12, ink: .95 }
  };
  var KEYS = ["lit", "done", "kill", "wait"];
  function blend(L, w) {
    var sum = 0;
    KEYS.forEach(function (k) { sum += clamp(w[k] || 0, 0, 1); });
    var s = sum > 1 ? 1 / sum : 1, wr = Math.max(0, 1 - sum * s);
    var o = { e: [0, 0, 0], ea: 0, c: [0, 0, 0], cw: 0, t1: 0, t2: 0, r: 0, g: 0, ink: 0 };
    function add(lk, wt) {
      if (wt <= 0) return;
      var a = lk.ea * wt, i;
      for (i = 0; i < 3; i++) o.e[i] += lk.e[i] * a;
      o.ea += a;
      if (lk.c) {
        var cw = wt * (lk.t1 + lk.r + lk.g);
        for (i = 0; i < 3; i++) o.c[i] += lk.c[i] * cw;
        o.cw += cw;
      }
      o.t1 += lk.t1 * wt; o.t2 += lk.t2 * wt; o.r += lk.r * wt; o.g += lk.g * wt; o.ink += lk.ink * wt;
    }
    add(L.rest, wr);
    KEYS.forEach(function (k) { add(L[k], clamp(w[k] || 0, 0, 1) * s); });
    return {
      e: o.ea > 0 ? o.e.map(function (v) { return Math.round(v / o.ea); }) : C.sec, ea: o.ea,
      c: o.cw > 0 ? o.c.map(function (v) { return Math.round(v / o.cw); }) : C.cyan,
      t1: o.t1, t2: o.t2, r: o.r, g: o.g, ink: o.ink
    };
  }
  // paint a node (or a zone) for weights {lit, done, kill, wait}, each 0..1; the rest of the weight is the resting look
  K.paint = function (el, w, zone) {
    var b = blend(zone ? ZONE : NODE, w || {}), bg = zone ? "rgba(18,21,28,.55)" : "#12151c";
    el.style.borderColor = rgba(b.e, b.ea);
    el.style.background = (b.t1 > 0.0005 ? "linear-gradient(180deg," + rgba(b.c, b.t1) + "," + rgba(b.c, b.t2) + ")," : "") + bg;
    el.style.boxShadow = (b.r > 0.0005 || b.g > 0.0005) ?
      "0 0 0 1px " + rgba(b.c, b.r) + ",0 0 " + (zone ? 60 : 46) + "px " + rgba(b.c, b.g) : "none";
    el.style.color = rgba(C.ink, b.ink);
    return b;
  };
  // a text colour that follows the same weights: rest = `restC` at `restA`, lit = cyan, done = green, kill = red, wait = gold
  K.ink = function (el, w, restC, restA) {
    var parts = [[restC || C.sec, restA == null ? 1 : restA, 1]], sum = 0;
    [["lit", C.cyan], ["done", C.green], ["kill", C.red], ["wait", C.gold]].forEach(function (p) {
      var v = clamp((w || {})[p[0]] || 0, 0, 1);
      if (v > 0) { parts.push([p[1], 1, v]); sum += v; }
    });
    var s = sum > 1 ? 1 / sum : 1;
    parts[0][2] = Math.max(0, 1 - sum * s);
    var col = [0, 0, 0], a = 0, tw = 0;
    parts.forEach(function (p, i) {
      var wt = i ? p[2] * s : p[2];
      for (var j = 0; j < 3; j++) col[j] += p[0][j] * wt;
      a += p[1] * wt; tw += wt;
    });
    el.style.color = rgba(col.map(function (v) { return Math.round(v / (tw || 1)); }), a / (tw || 1));
  };

  // a node's sub line: muted at rest, the kit's lit-sub (near white) when its node is lit (chart.css .on .st)
  K.subInk = function (el, lit) {
    lit = clamp(lit || 0, 0, 1);
    el.style.color = rgba(mixc(C.sec, C.ink, lit), 1 - 0.12 * lit);
  };

  // a status pill (.stag) between rest (muted) and its own colour: kind = "lit" | "done" | "wait" | "kill"
  var KIND = { lit: C.cyan, done: C.green, wait: C.gold, kill: C.red };
  K.pill = function (el, kind, v) {
    v = clamp(v, 0, 1);
    var c = KIND[kind], m = mixc(C.sec, c, v);
    el.style.color = rgba(m, 0.9 + 0.1 * v);
    el.style.borderColor = rgba(m, 0.34 + 0.32 * v);
    el.style.background = rgba(c, 0.10 * v);
  };

  /* ---------- DOM ---------- */
  K.el = function (parent, cls, css, html, tag) {
    var e = document.createElement(tag || "div");
    if (cls) e.className = cls;
    if (css) e.style.cssText = css;
    if (html != null) e.innerHTML = html;
    parent.appendChild(e);
    return e;
  };
  K.pos = function (el, x, y, w, h) {
    el.style.left = K.f(x) + "px"; el.style.top = K.f(y) + "px";
    if (w != null) el.style.width = K.f(w) + "px";
    if (h != null) el.style.height = K.f(h) + "px";
  };
  K.op = function (el, a) { el.style.opacity = clamp(a, 0, 1).toFixed(3); };
  K.mono = function (s) { return String(s).replace(/(\d+)/g, '<span class="mono">$1</span>'); };
  function sv(tag, attrs, parent) {
    var n = document.createElementNS(NS, tag);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  K.sv = sv;

  // the line icons of the series (livestream-aws group1.js)
  var ICON = {
    check: '<path d="M5 12.6l4.4 4.4L19 7.4"/>',
    cross: '<path d="M6.4 6.4l11.2 11.2M17.6 6.4L6.4 17.6"/>',
    db: '<ellipse cx="12" cy="5.4" rx="7.6" ry="2.9"/><path d="M4.4 5.4v13.2c0 1.6 3.4 2.9 7.6 2.9s7.6-1.3 7.6-2.9V5.4"/>' +
      '<path d="M4.4 12c0 1.6 3.4 2.9 7.6 2.9s7.6-1.3 7.6-2.9"/>'
  };
  K.icon = function (name, size, sw) {
    return '<svg width="' + size + '" height="' + size + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="' +
      (sw || 2.4) + '" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + ICON[name] + '</svg>';
  };

  /* ---------- the frame: stage, atmosphere, the head ---------- */
  K.frame = function (title) {
    var fr = K.el(document.body, "frame chart" + (K.portrait ? " portrait" : ""));
    fr.id = "frame";
    var st = K.el(fr, "stage");
    if (K.portrait) {
      K.el(st, "orb", "width:620px;height:620px;background:var(--accent-cyan);opacity:.12;left:-300px;top:-300px");
      K.el(st, "orb", "width:620px;height:620px;background:var(--accent-gold);opacity:.05;left:620px;top:1460px");
    } else {
      K.el(st, "orb", "width:640px;height:640px;background:var(--accent-cyan);opacity:.12;left:-300px;top:-320px");
      K.el(st, "orb", "width:620px;height:620px;background:var(--accent-gold);opacity:.05;left:1520px;top:760px");
    }
    var hd = K.el(st, "head");
    hd.setAttribute("data-own", "");
    K.el(hd, "", "", title, "h1");
    K.el(hd, "divider");
    return st;
  };

  /* ---------- wires (SVG): the kit's arrowheads and glows, defined once ---------- */
  function marker(id, fill) {
    return '<marker id="' + id + '" viewBox="0 0 12 12" refX="10.5" refY="6" markerWidth="15" markerHeight="15" ' +
      'markerUnits="userSpaceOnUse" orient="auto"><path d="M1,1.2 L11.5,6 L1,10.8 Z" fill="' + fill + '"/></marker>';
  }
  function glow(id, sd) {
    return '<filter id="' + id + '" filterUnits="userSpaceOnUse" x="-40" y="-40" width="2000" height="2000">' +
      '<feGaussianBlur in="SourceGraphic" stdDeviation="' + sd + '" result="b"/>' +
      '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>';
  }
  var HEX = { rest: "#4a5263", cyan: "#00c2ff", gold: "#ffd700", red: "#ff4060", green: "#00e68a", white: "#e8eaf0" };
  function defs() {
    if (document.getElementById("ah-rest")) return;
    var s = sv("svg", { width: 0, height: 0, "aria-hidden": "true" });
    s.style.position = "absolute";
    s.innerHTML = "<defs>" + marker("ah-rest", HEX.rest) + marker("ah-cyan", HEX.cyan) + marker("ah-gold", HEX.gold) +
      marker("ah-red", HEX.red) + marker("ah-green", HEX.green) + marker("ah-white", HEX.white) +
      glow("glow-cyan", 3.2) + glow("glow-soft", 2.2) + "</defs>";
    document.body.insertBefore(s, document.body.firstChild);
  }
  // the full-frame SVG layer the wires live in
  K.svg = function (stage) {
    defs();
    var W = K.portrait ? 1080 : 1920, H = K.portrait ? 1920 : 1080;
    var s = sv("svg", { "class": "wires", width: W, height: H, viewBox: "0 0 " + W + " " + H }, stage);
    return s;
  };
  // a wire: a resting path and its lit twin on top. o: {dash, head (default true), color: lit colour (cyan default)}
  K.wire = function (svg, d, o) {
    o = o || {};
    var col = o.color || "cyan";
    var rest = sv("path", { d: d, "class": "wr" }, svg);
    var lit = sv("path", { d: d, "class": "wr on" }, svg);
    if (col !== "cyan") { lit.style.stroke = HEX[col]; lit.style.filter = "url(#glow-soft)"; }
    if (o.dash) { rest.style.strokeDasharray = "7 8"; lit.style.strokeDasharray = "7 8"; }
    var w = { rest: rest, lit: lit, len: rest.getTotalLength(), dash: !!o.dash, head: o.head !== false, col: col,
              glow: col === "cyan" ? "url(#glow-cyan)" : "url(#glow-soft)" };
    K.paintWire(w, 0, 0);
    return w;
  };
  // draw: 0..1 how much of it is drawn (a dashed link fades in instead); lit: 0..1 the lit twin; a: overall opacity
  K.paintWire = function (w, draw, lit, a) {
    a = a == null ? 1 : a;
    draw = clamp(draw, 0, 1); lit = clamp(lit, 0, 1);
    var headOn = w.head && draw >= 0.995;
    [w.rest, w.lit].forEach(function (p, i) {
      if (w.dash) {
        p.style.opacity = K.f((i ? lit : 1) * draw * a, 3);
      } else {
        // drawn on with a dash as long as the path; once fully drawn it is a plain stroke
        p.style.strokeDasharray = draw >= 0.999 ? "none" : K.f(w.len, 2) + " " + K.f(w.len + 40, 2);
        p.style.strokeDashoffset = draw >= 0.999 ? "0" : K.f(w.len * (1 - draw), 2);
        p.style.opacity = K.f((i ? lit : 1) * (draw > 0.001 ? 1 : 0) * a, 3);
      }
      p.style.markerEnd = headOn ? "url(#ah-" + (i ? w.col : "rest") + ")" : "none";
    });
    // the glow only while the lit twin shows (a filter on an invisible path still rasterizes)
    w.lit.style.filter = lit * draw * a > 0.001 ? w.glow : "none";
  };
  // a rule with no head (a super-step line, a bracket): a resting path plus coloured twins. o: {dash}
  K.rule = function (svg, d, o) {
    o = o || {};
    var r = { rest: sv("path", { d: d, "class": "wr nohead" }, svg) };
    ["gold", "green", "cyan"].forEach(function (c) {
      var p = sv("path", { d: d, "class": "wr nohead" }, svg);
      p.style.stroke = HEX[c]; p.style.strokeWidth = "3.5"; p.style.opacity = "0";
      if (c === "cyan") p.style.filter = "url(#glow-cyan)";
      r[c] = p;
    });
    if (o.dash) Object.keys(r).forEach(function (k) { r[k].style.strokeDasharray = o.dash; });
    return r;
  };
  K.paintRule = function (r, a, w) {
    w = w || {};
    var lit = 0;
    ["gold", "green", "cyan"].forEach(function (c) {
      var v = clamp(w[c] || 0, 0, 1);
      r[c].style.opacity = K.f(v * a, 3);
      if (c === "cyan") r[c].style.filter = v * a > 0.001 ? "url(#glow-cyan)" : "none";
      lit = Math.max(lit, v);
    });
    r.rest.style.opacity = K.f(a * (1 - lit), 3);
  };

  /* ---------- progress bars ---------- */
  // a track with its fill (and an optional gold hatch for waiting): returns {trk, fl, ht, w}
  K.track = function (parent, x, y, w, h, hatch) {
    var trk = K.el(parent, "trk");
    K.pos(trk, x, y, w, h);
    var o = { trk: trk, fl: K.el(trk, "fl"), w: w };
    if (hatch) o.ht = K.el(trk, "ht", "opacity:0");
    K.fill(o, 0, 0, 0);
    return o;
  };
  // fill u of the track; done / kill blend the colour from cyan to green / red
  K.fill = function (o, u, done, kill) {
    var c = mixc(mixc(C.cyan, C.green, clamp(done || 0, 0, 1)), C.red, clamp(kill || 0, 0, 1));
    u = clamp(u, 0, 1);
    o.fl.style.width = K.f(u * o.w) + "px";
    o.fl.style.background = "linear-gradient(90deg," + rgba(c, .98) + "," + rgba(c, .76) + ")";
    o.fl.style.boxShadow = "0 0 14px " + rgba(c, .36);
    o.fl.style.opacity = u > 0.002 ? "1" : "0";
  };
  // a round mark (check or cross) centred on (cx, cy)
  K.mark = function (parent, kind, cx, cy, size) {
    var m = K.el(parent, "mk " + kind, "", K.icon(kind === "kill" ? "cross" : "check", Math.round(size * 0.62), 3));
    K.pos(m, cx - size / 2, cy - size / 2, size, size);
    K.op(m, 0);
    return m;
  };

  /* ---------- motion ---------- */
  K.bez = function (p, u) {
    var v = 1 - u, a = v * v * v, b = 3 * v * v * u, c = 3 * v * u * u, d = u * u * u;
    return [a * p[0][0] + b * p[1][0] + c * p[2][0] + d * p[3][0], a * p[0][1] + b * p[1][1] + c * p[2][1] + d * p[3][1]];
  };
  K.lerpRect = function (r0, r1, u) { return [lerp(r0[0], r1[0], u), lerp(r0[1], r1[1], u), lerp(r0[2], r1[2], u), lerp(r0[3], r1[3], u)]; };

  /* ---------- fonts: ask for every face the charts use, so document.fonts.ready waits for them before frame 0 ---------- */
  K.fonts = function () {
    ['900 68px "Playfair Display"', '400 24px "Playfair Display"', '500 24px "DM Sans"', '600 24px "DM Sans"', '700 24px "DM Sans"',
     '400 24px "DM Sans"', '600 24px "JetBrains Mono"', '400 24px "JetBrains Mono"'].forEach(function (f) {
      document.fonts.load(f, "Aa Zz 0123456789 _[]()+,.");
    });
  };

  /* ---------- QA: what is visible at the current t ---------- */
  function alphaOf(el, root) {
    var a = 1;
    for (var e = el; e && e !== root.parentElement; e = e.parentElement) {
      var cs = getComputedStyle(e);
      if (cs.visibility === "hidden" || cs.display === "none") return 0;
      a *= parseFloat(cs.opacity);
    }
    return a;
  }
  function hit(a, b, pad) { return a.left < b.right - pad && b.left < a.right - pad && a.top < b.bottom - pad && b.top < a.bottom - pad; }
  K.qa = function () {
    var fr = document.getElementById("frame"), R = fr.getBoundingClientRect(), P = K.portrait;
    var side = P ? 60 : 20, floorPx = P ? 28 : 22, bottom = P ? R.top + 1450 : R.bottom - 20;
    var errs = [], warns = [], rs = [], fonts = {};
    var tw = document.createTreeWalker(fr, NodeFilter.SHOW_TEXT), n;
    while ((n = tw.nextNode())) {
      if (!n.textContent.trim()) continue;
      var el = n.parentElement, a = alphaOf(el, fr);
      if (a < 0.15) continue;
      var rg = document.createRange();
      rg.selectNodeContents(n);
      Array.prototype.forEach.call(rg.getClientRects(), function (q) {
        if (q.width > 0.5 && q.height > 0.5)
          rs.push({ r: q, el: el, own: el.closest("[data-own]") || el, box: el.closest("[data-box]"),
                    mover: !!el.closest("[data-mover]"), t: n.textContent.trim() });
      });
    }
    rs.forEach(function (x) {
      var cs = getComputedStyle(x.el), fs = parseFloat(cs.fontSize);
      fonts[cs.fontWeight + " " + cs.fontFamily.split(",")[0].replace(/["']/g, "").trim()] = 1;
      if (fs < floorPx - 0.01) errs.push('"' + x.t + '" is ' + fs + "px, under the " + floorPx + "px floor");
      if (x.r.left < R.left + side || x.r.right > R.right - side || x.r.top < R.top + 20 || x.r.bottom > bottom)
        errs.push('"' + x.t + '" is outside the safe area');
      if (x.box) {
        var b = x.box.getBoundingClientRect();
        if (x.r.left < b.left + 4 || x.r.right > b.right - 4 || x.r.top < b.top + 2 || x.r.bottom > b.bottom - 2)
          (x.mover ? warns : errs).push('"' + x.t + '" spills out of its box');
      }
    });
    for (var i = 0; i < rs.length; i++) for (var j = i + 1; j < rs.length; j++) {
      var p = rs[i], q = rs[j];
      if (p.own === q.own || !hit(p.r, q.r, 1)) continue;
      (p.mover || q.mover ? warns : errs).push('"' + p.t + '" overlaps "' + q.t + '"');
    }
    Object.keys(fonts).forEach(function (k) {
      var sp = k.indexOf(" "), wgt = k.slice(0, sp), fam = k.slice(sp + 1);
      if (!document.fonts.check(wgt + ' 24px "' + fam + '"')) errs.push("font not loaded: " + fam + " " + wgt);
    });
    return { errs: errs, warns: warns, texts: rs.length };
  };

  /* ---------- start: expose setT, and show #t=<seconds> (or the held end state) when opened by hand ---------- */
  K.start = function (o) {
    window.T = o.T;
    window.CHART = { id: o.id, len: o.len, portrait: K.portrait };
    window.setT = o.setT;
    var m = /t=([0-9.]+)/.exec(location.hash);
    o.setT(m ? parseFloat(m[1]) : o.len);
  };
})();
