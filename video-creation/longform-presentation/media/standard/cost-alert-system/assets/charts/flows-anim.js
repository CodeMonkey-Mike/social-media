/* flows-anim.js: the TIME-DRIVEN half of the 4 animated charts of cost-alert-system (four-layers, alert-flow,
   self-service, first-pass-run). Loaded after flows-group1.js (ICO, SVC, WIRE); the look is flows-anim.css.

   THE CONTRACT (video-creation/longform-presentation/skills/card-overlays/card-overlays.md, kind clip; the exemplar is
   additional-nodes/assets/charts/anim.js): a page builds its DOM once, in absolute pixels (nothing is measured from
   text), then window.setT(t) sets EVERY changing property from t alone: no CSS transition or animation, no
   requestAnimationFrame, no timer, nothing kept between two calls. html_clip.py screenshots setT(f / 30) frame by
   frame, so the page IS the clip and the same t always gives the same pixels. Past its last move a page holds still.

   TWINS. A part that changes look is drawn once per look it ever takes, stacked in one place (bottom to top: rest,
   hi = visited, on = lit), with the classes of the stills, so its first and last frames are the stills' own pixels.
   A.look() sets each copy's opacity so the stack shows the asked-for mix: opaque boxes keep the bottom copy whole
   (no dip to the background mid-blend), see-through parts (a label, a pill: data-xf) cross-fade plainly.

   A.qa() is the per-frame self-check (chart.js's rules, on what is visible at the current t): text under 22px, text
   outside the 20px safe area, text spilling out of its box, two different parts' words overlapping, a font that did
   not load. Copies of one part share data-ow, so they never count as overlapping each other. */
(function () {
  "use strict";
  var A = window.A = {};
  var NS = "http://www.w3.org/2000/svg";

  /* ---------- time ---------- */
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function lerp(a, b, u) { return a + (b - a) * u; }
  function prog(t, t0, d) { return d > 0 ? clamp((t - t0) / d, 0, 1) : (t >= t0 ? 1 : 0); }
  function eIO(u) { return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; }
  function eOut(u) { return 1 - Math.pow(1 - u, 3); }
  // 0 -> 1 from t0 over d seconds, calm at both ends
  function up(t, t0, d) { return eIO(prog(t, t0, d == null ? 0.35 : d)); }
  // 1 between a and b: in over fi, out over fo
  function win(t, a, b, fi, fo) { fi = fi == null ? 0.35 : fi; return Math.min(up(t, a, fi), 1 - up(t, b, fo == null ? fi : fo)); }
  // a trip along an arrow from t0 to t1, calm at both ends
  function trip(t, t0, t1) { return eIO(prog(t, t0, t1 - t0)); }
  A.clamp = clamp; A.lerp = lerp; A.prog = prog; A.eIO = eIO; A.eOut = eOut; A.up = up; A.win = win; A.trip = trip;
  A.f = function (v, n) { return (+v).toFixed(n == null ? 3 : n); };

  /* ---------- icons: the series' (ICO, flows-group1.js) + the ones these charts add, drawn the same way ---------- */
  var X = {
    cloud: '<path d="M7 18.6h10.4a4.2 4.2 0 0 0 .5-8.37A6.2 6.2 0 0 0 6.06 9.1 4.75 4.75 0 0 0 7 18.6z"/>',
    gauge: '<path d="M3.6 17.4a8.9 8.9 0 1 1 16.8 0"/><path d="M12 13.6l4.2-4.4"/><circle cx="12" cy="13.6" r="1.3" fill="currentColor" stroke="none"/>',
    stack: '<path d="M12 3.2l8.8 4.4L12 12 3.2 7.6z"/><path d="M3.2 12l8.8 4.4 8.8-4.4"/><path d="M3.2 16.4l8.8 4.4 8.8-4.4"/>',
    query: '<path d="M3.4 6h8.2M3.4 10.6h5.4M3.4 15.2h4.2"/><circle cx="15.4" cy="13.6" r="4.2"/><path d="M18.4 16.6l2.8 2.8"/>',
    trend: '<path d="M3 17.4l6.2-6.2 4 4L21 7.4"/><path d="M15.4 7.4H21v5.6"/>',
    chev: '<path d="M6.4 9.4l5.6 5.6 5.6-5.6"/>',
    help: '<circle cx="12" cy="12" r="8.8"/><path d="M9.5 9.5a2.6 2.6 0 0 1 5 .9c0 1.8-2.5 2.3-2.5 3.8"/><circle cx="12" cy="17.1" r=".95" fill="currentColor" stroke="none"/>',
    doc: '<path d="M6.4 2.8h7.4l4.4 4.4v13.4a.8.8 0 0 1-.8.8H6.4a.8.8 0 0 1-.8-.8V3.6a.8.8 0 0 1 .8-.8z"/><path d="M13.6 2.8v4.6h4.6M8.8 12.4h6.4M8.8 16h6.4"/>'
  };
  A.ico = function (name, size, cls, sw) {
    if (!X[name]) return ICO(name, size, cls, sw);
    return '<svg class="ico' + (cls ? " " + cls : "") + '" width="' + size + '" height="' + size + '" viewBox="0 0 24 24" fill="none" ' +
      'stroke="currentColor" stroke-width="' + (sw || 2) + '" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + X[name] + '</svg>';
  };

  /* ---------- markup: a box, an AWS box, and the twins of a part ---------- */
  // o: {x, y, w, h, cls, inner, style}; cls = the look class ("" | "hi" | "on"); attrs = the twin's attributes
  A.node = function (o, cls, attrs) {
    return '<div class="node' + (o.cls ? " " + o.cls : "") + (cls ? " " + cls : "") + '" ' + (attrs || "") + ' data-box style="left:' + o.x +
      'px;top:' + o.y + 'px;width:' + o.w + 'px;height:' + o.h + 'px' + (o.style ? ";" + o.style : "") + '">' + (o.inner || "") + '</div>';
  };
  // the series' AWS box (flows-group1.js SVC): the name as AWS writes it, its one-line description under it
  A.svc = function (o, cls, attrs) {
    return A.node({ x: o.x, y: o.y, w: o.w, h: o.h, style: o.style, cls: "svc" + (o.cls ? " " + o.cls : ""),
      inner: (o.pre || "") + '<div class="sn">' + o.name + '</div>' + (o.desc ? '<div class="sd">' + o.desc + '</div>' : "") + (o.extra || "") }, cls, attrs);
  };
  // the copies of one part, one per look, bottom to top. mk(lookClass, attrs) returns one copy's markup.
  // xf = see-through part (cross-fade its copies)
  A.twins = function (name, looks, mk, xf) {
    return looks.map(function (lk) {
      return mk(lk === "rest" ? "" : lk, 'data-tw="' + name + '" data-look="' + lk + '" data-ow="' + name + '"' + (xf ? " data-xf" : ""));
    }).join("");
  };
  A.tw = function (name) {
    var o = { name: name, order: [] };
    Array.prototype.forEach.call(document.querySelectorAll('[data-tw="' + name + '"]'), function (e) {
      var k = e.getAttribute("data-look");
      o[k] = e; o.order.push(k);
      if (e.hasAttribute("data-xf")) o.xf = true;
    });
    if (!o.order.length) throw new Error("no part " + name);
    return o;
  };
  A.op = function (el, a) { el.style.opacity = A.f(clamp(a, 0, 1)); };
  // show a part: a = how much of it is drawn (0 = not yet), w = {hi, on}: the weight of each look over the bottom one
  A.look = function (tw, a, w) {
    w = w || {};
    var order = tw.order, n = order.length, al = {}, i, k, sum = 0;
    for (i = 1; i < n; i++) sum += clamp(w[order[i]] || 0, 0, 1);
    var s = sum > 1 ? 1 / sum : 1;
    if (tw.xf) {
      al[order[0]] = Math.max(0, 1 - sum * s);
      for (i = 1; i < n; i++) al[order[i]] = clamp(w[order[i]] || 0, 0, 1) * s;
    } else {
      var left = 1;                                       // what the copies above have not covered yet
      for (i = n - 1; i >= 1; i--) {
        k = order[i];
        var wk = clamp(w[k] || 0, 0, 1) * s;
        al[k] = left > 1e-6 ? clamp(wk / left, 0, 1) : 0;
        left = Math.max(0, left - wk);
      }
      al[order[0]] = 1;
    }
    for (i = 0; i < n; i++) A.op(tw[order[i]], a * al[order[i]]);
  };

  /* ---------- wires: one path per look, drawn on like a pen, the arrowhead only once the line arrives ---------- */
  function marker(id, fill) {
    return '<marker id="' + id + '" viewBox="0 0 12 12" refX="10.5" refY="6" markerWidth="15" markerHeight="15" ' +
      'markerUnits="userSpaceOnUse" orient="auto"><path d="M1,1.2 L11.5,6 L1,10.8 Z" fill="' + fill + '"/></marker>';
  }
  function glow(id, sd) {
    return '<filter id="' + id + '" filterUnits="userSpaceOnUse" x="-40" y="-40" width="2000" height="2000">' +
      '<feGaussianBlur in="SourceGraphic" stdDeviation="' + sd + '" result="b"/>' +
      '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>';
  }
  A.defs = function () {
    if (document.getElementById("ah-rest")) return;
    var s = document.createElementNS(NS, "svg");
    s.setAttribute("width", "0"); s.setAttribute("height", "0"); s.setAttribute("aria-hidden", "true");
    s.style.position = "absolute";
    s.innerHTML = "<defs>" + marker("ah-rest", "#4a5263") + marker("ah-cyan", "#00c2ff") + marker("ah-gold", "#ffd700") +
      marker("ah-red", "#ff4060") + marker("ah-white", "#e8eaf0") + marker("ah-hi", "#8892a4") +
      glow("glow-cyan", 3.2) + glow("glow-soft", 2.2) + "</defs>";
    document.body.insertBefore(s, document.body.firstChild);
  };
  var HEAD = { rest: "ah-rest", hi: "ah-hi", on: "ah-cyan", gold: "ah-gold" };
  // a wire's markup: one <path> per look (wr / wr hi / wr on), all on path `d`
  A.wireSvg = function (name, d, looks, o) {
    o = o || {};
    return looks.map(function (lk) {
      var cls = "wr" + (lk === "rest" ? "" : " " + lk) + (o.gold && lk === "on" ? " gold" : "") + (o.head === false ? " nohead" : "");
      return '<path class="' + cls + '" data-wr="' + name + '" data-look="' + lk + '" d="' + d + '"/>';
    }).join("");
  };
  A.wire = function (name, o) {
    o = o || {};
    var w = { name: name, p: {}, head: o.head !== false, gold: !!o.gold };
    Array.prototype.forEach.call(document.querySelectorAll('[data-wr="' + name + '"]'), function (p) {
      w.p[p.getAttribute("data-look")] = p;
    });
    var any = w.p.rest || w.p.hi || w.p.on;
    if (!any) throw new Error("no wire " + name);
    w.path = any; w.len = any.getTotalLength();
    return w;
  };
  // paint one look of a wire: draw = 0..1 how far along it is drawn, a = its opacity
  A.wpaint = function (w, look, draw, a) {
    var p = w.p[look];
    if (!p) return;
    draw = clamp(draw, 0, 1); a = clamp(a, 0, 1);
    p.style.strokeDasharray = draw >= 0.999 ? "none" : A.f(w.len, 2) + " " + A.f(w.len + 40, 2);
    p.style.strokeDashoffset = draw >= 0.999 ? "0" : A.f(w.len * (1 - draw), 2);
    p.style.opacity = A.f(draw > 0.001 ? a : 0);
    var head = w.head && draw >= 0.995 ? HEAD[look === "on" && w.gold ? "gold" : look] : null;
    p.style.markerEnd = head ? "url(#" + head + ")" : "none";
    if (look === "on") p.style.filter = (!w.gold && a * draw > 0.001) ? "url(#glow-cyan)" : "none";
  };
  // the usual life of a wire on a chart that starts on its resting layout: drawn at rest, lit as something travels
  // along it (lit = 0..1 how far the lit line has followed it), then settling to visited (hi = 0..1)
  A.wlife = function (w, lit, onA, hi) {
    A.wpaint(w, "rest", 1, 1);
    if (w.p.hi) A.wpaint(w, "hi", 1, hi);
    A.wpaint(w, "on", lit, onA * (1 - (w.p.hi ? hi : 0)));
  };

  /* ---------- tokens: what travels along a wire (its own path, so it can never miss the line) ---------- */
  // size: the token's side, or [width, height]; it is centred on the line
  A.at = function (el, w, u, a, size) {
    var p = w.path.getPointAtLength(clamp(u, 0, 1) * w.len);
    var sw = Array.isArray(size) ? size[0] : (size || 16), sh = Array.isArray(size) ? size[1] : (size || 16);
    el.style.left = A.f(p.x - sw / 2, 2) + "px";
    el.style.top = A.f(p.y - sh / 2, 2) + "px";
    A.op(el, a);
  };
  // a short comet: the head and 2 smaller dots behind it
  A.comet = function (els, w, u, a, spread) {
    spread = spread == null ? 0.05 : spread;
    els.forEach(function (el, i) {
      var ui = u - i * spread, ai = a * (i === 0 ? 1 : i === 1 ? 0.55 : 0.28) * (ui > 0.001 && ui < 0.999 || i === 0 ? 1 : 0);
      A.at(el, w, ui, ai, i === 0 ? 16 : 11);
    });
  };

  /* ---------- fonts: ask for every face, so document.fonts.ready waits for all of them before frame 0 ---------- */
  A.fonts = function () {
    ['900 68px "Playfair Display"', '400 24px "Playfair Display"', '400 24px "DM Sans"', '500 24px "DM Sans"', '600 24px "DM Sans"',
     '700 24px "DM Sans"', '600 24px "JetBrains Mono"', '400 24px "JetBrains Mono"'].forEach(function (f) {
      document.fonts.load(f, "Aa Zz 0123456789 ,.-");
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
  function ownerOf(el) {
    var t = el.closest("[data-ow]");
    if (t) return "ow:" + t.getAttribute("data-ow");
    return el.closest("[data-own]") || el;
  }
  A.qa = function () {
    var fr = document.getElementById("frame"), R = fr.getBoundingClientRect();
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
          rs.push({ r: q, el: el, own: ownerOf(el), box: el.closest("[data-box]"), mover: !!el.closest("[data-mover]"),
                    onEdge: !!el.closest(".tab, .badge, .okm"), t: n.textContent.trim() });
      });
    }
    rs.forEach(function (x) {
      var cs = getComputedStyle(x.el), fs = parseFloat(cs.fontSize);
      fonts[cs.fontWeight + " " + cs.fontFamily.split(",")[0].replace(/["']/g, "").trim()] = 1;
      if (fs < 21.99) errs.push('"' + x.t + '" is ' + fs + "px, under the 22px floor");
      if (x.r.left < R.left + 20 || x.r.right > R.right - 20 || x.r.top < R.top + 20 || x.r.bottom > R.bottom - 20)
        errs.push('"' + x.t + '" is outside the safe area');
      if (x.box && !x.onEdge) {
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

  /* ---------- start: expose setT; opened by hand, #t=<seconds> shows one moment, no hash = the held end state ---------- */
  A.start = function (o) {
    window.CHART = { id: o.id, len: o.len, T: o.T };
    window.setT = o.setT;
    var m = /t=([0-9.]+)/.exec(location.hash);
    o.setT(m ? parseFloat(m[1]) : o.len);
  };
})();
