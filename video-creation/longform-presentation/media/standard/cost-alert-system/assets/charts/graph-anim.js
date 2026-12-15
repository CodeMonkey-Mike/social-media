/* graph-anim.js: the TIME-DRIVEN half of the kit for the 2 animated charts that are "Animated version of `graph` (same
   layout)" (SCRIPT.md CARDS): graph-parallel and conditional-edge (cost-alert-system, 2026-12-08). Adapted from the series'
   anim.js (additional-nodes/assets/charts/anim.js): the same contract, the same QA, a different way of lighting.

   THE CONTRACT (video-creation/longform-presentation/skills/card-overlays/card-overlays.md, kind clip): a page builds its
   DOM once, in absolute pixels (nothing in the layout is measured from text), then window.setT(t) sets EVERY changing
   property from t alone: no CSS transition or animation, no requestAnimationFrame, no timer, nothing kept between two
   calls. html_clip.py screenshots setT(f / 30) frame by frame, so the page IS the clip and the same t gives the same pixels.

   LIGHTING BY TWINS, so a clip lands EXACTLY on the `graph` stills: graph-anim-base.js draws the graph with the stills' own
   markup and CSS, twice for every part that can light (its key in the stills): the resting look, then the lit look (the
   stills' .on class) stacked on it. Lighting a part fades its lit twin in over the resting one; at weight 1 the resting
   twin is hidden and every inline style is cleared, so a fully lit part IS the still's .on part (only the film grain differs,
   a PNG tile here, 2 levels at most). A wire's lit twin can also be DRAWN on from its start (a dash as long as the path)
   behind a travelling token; its arrowhead appears when it is fully drawn.

   K.qa() is the per-frame self-check (the kit's rules on what is visible at the current t): text under 22px, text outside
   the 20px safe area, text spilling out of its node, two different labels overlapping, a font that did not load. The two
   twins of one part are ONE owner (data-own="<pair id>"), so a part never "overlaps" itself while it lights. */
(function () {
  "use strict";
  var K = window.K = {};
  var NS = "http://www.w3.org/2000/svg";

  /* ---------- time ---------- */
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function lerp(a, b, u) { return a + (b - a) * u; }
  function prog(t, t0, d) { return d > 0 ? clamp((t - t0) / d, 0, 1) : (t >= t0 ? 1 : 0); }
  function eIO(u) { return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; }   // calm both ends
  function eOut(u) { return 1 - Math.pow(1 - u, 3); }
  function up(t, t0, d) { return eIO(prog(t, t0, d == null ? 0.4 : d)); }                   // 0 -> 1 from t0 over d s
  function win(t, a, b, fi, fo) {                                                            // on between a and b
    fi = fi == null ? 0.4 : fi;
    return Math.min(up(t, a, fi), 1 - up(t, b, fo == null ? fi : fo));
  }
  K.clamp = clamp; K.lerp = lerp; K.prog = prog; K.eIO = eIO; K.eOut = eOut; K.up = up; K.win = win;
  K.f = function (v, n) { return (+v).toFixed(n == null ? 2 : n); };

  /* ---------- SVG ---------- */
  function sv(tag, attrs, parent) {
    var n = document.createElementNS(NS, tag);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  K.sv = sv;
  // the stills' arrowheads and glows (graph-chart.js addDefs, the same strings), defined once
  function marker(id, fill) {
    return '<marker id="' + id + '" viewBox="0 0 12 12" refX="10.5" refY="6" markerWidth="15" markerHeight="15" ' +
      'markerUnits="userSpaceOnUse" orient="auto"><path d="M1,1.2 L11.5,6 L1,10.8 Z" fill="' + fill + '"/></marker>';
  }
  function glow(id, sd) {
    return '<filter id="' + id + '" filterUnits="userSpaceOnUse" x="-40" y="-40" width="2000" height="2000">' +
      '<feGaussianBlur in="SourceGraphic" stdDeviation="' + sd + '" result="b"/>' +
      '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>';
  }
  function defs() {
    var s = sv("svg", { width: 0, height: 0, "aria-hidden": "true" });
    s.style.position = "absolute";
    s.innerHTML = "<defs>" + marker("ah-rest", "#4a5263") + marker("ah-cyan", "#00c2ff") + marker("ah-gold", "#ffd700") +
      marker("ah-red", "#ff4060") + marker("ah-white", "#e8eaf0") + glow("glow-cyan", 3.2) + glow("glow-soft", 2.2) + "</defs>";
    document.body.insertBefore(s, document.body.firstChild);
  }

  /* ---------- the frame: one 1920x1080 cover at the page's top-left (html_clip.py shoots the viewport) ---------- */
  K.frame = function () {
    defs();
    var fr = document.createElement("div");
    fr.className = "frame chart";
    fr.id = "frame";
    document.body.appendChild(fr);
    return fr;
  };

  /* ---------- lighting by twins ---------- */
  // a box (a node, a label, the runtime frame): its lit twin fades in over its resting twin. A frame (.zone) has a
  // see-through fill, so its two twins cross-fade; every other box keeps its resting twin under the lit one until the end.
  K.lightBox = function (p, w) {
    w = clamp(w, 0, 1);
    if (w >= 0.999) { p.l.style.opacity = ""; p.r.style.opacity = "0"; return; }
    if (w <= 0.001) { p.l.style.opacity = "0"; p.r.style.opacity = ""; return; }
    p.l.style.opacity = w.toFixed(3);
    p.r.style.opacity = p.xfade ? (1 - w).toFixed(3) : "";
  };
  K.lightDot = K.lightBox;   // a junction: the lit dot covers the resting one exactly
  // a wire: `draw` = how much of its lit twin is drawn, from its start (0..1); `w` = the lit twin's opacity
  K.lightWire = function (p, draw, w) {
    draw = clamp(draw, 0, 1);
    w = clamp(w == null ? 1 : w, 0, 1);
    var l = p.l, r = p.r;
    if (draw <= 0.001 || w <= 0.001) {
      l.style.opacity = "0"; l.style.filter = "none";
      l.style.strokeDasharray = ""; l.style.strokeDashoffset = ""; l.style.markerEnd = "";
      r.style.opacity = "";
      return;
    }
    l.style.filter = "";
    if (draw >= 0.999) {
      l.style.strokeDasharray = ""; l.style.strokeDashoffset = ""; l.style.markerEnd = "";
    } else {
      l.style.strokeDasharray = K.f(p.len, 2) + " " + K.f(p.len + 40, 2);
      l.style.strokeDashoffset = K.f(p.len * (1 - draw), 2);
      l.style.markerEnd = "none";                                     // the head lands when the wire is whole
    }
    l.style.opacity = w >= 0.999 ? "" : w.toFixed(3);
    r.style.opacity = (draw >= 0.999 && w >= 0.999) ? "0" : "";
  };

  /* ---------- tokens: things that travel along the wires ---------- */
  // a route: a path that is measured, never drawn
  K.route = function (svg, d) {
    var p = sv("path", { d: d, "class": "route" }, svg);
    return { el: p, len: p.getTotalLength() };
  };
  K.at = function (route, s) {
    var q = route.el.getPointAtLength(clamp(s, 0, route.len));
    return [q.x, q.y];
  };
  // a token: a cyan dot with a light core (the kit's glow-cyan)
  K.token = function (svg, r) {
    var g = sv("g", { "class": "tok" }, svg);
    sv("circle", { "class": "halo", cx: 0, cy: 0, r: r, filter: "url(#glow-cyan)" }, g);
    sv("circle", { "class": "core", cx: 0, cy: 0, r: K.f(r * 0.42, 2) }, g);
    g.style.opacity = "0";
    return g;
  };
  K.place = function (tok, xy, a) {
    a = clamp(a, 0, 1);
    tok.setAttribute("transform", "translate(" + K.f(xy[0], 2) + "," + K.f(xy[1], 2) + ")");
    tok.style.opacity = a <= 0.001 ? "0" : K.f(a, 3);
  };

  /* ---------- fonts: ask for every face the chart uses, so document.fonts.ready waits for them before frame 0 ---------- */
  K.fonts = function () {
    ['900 68px "Playfair Display"', '400 24px "Playfair Display"', '400 24px "DM Sans"', '500 24px "DM Sans"', '600 24px "DM Sans"',
     '700 24px "DM Sans"', '600 24px "JetBrains Mono"', '400 24px "JetBrains Mono"'].forEach(function (f) {
      document.fonts.load(f, "Aa Zz 0123456789 _[]()+,.:");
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
    var fr = document.getElementById("frame"), R = fr.getBoundingClientRect();
    var errs = [], rs = [], fonts = {};
    var tw = document.createTreeWalker(fr, NodeFilter.SHOW_TEXT), n;
    while ((n = tw.nextNode())) {
      if (!n.textContent.trim()) continue;
      var el = n.parentElement, a = alphaOf(el, fr);
      if (a < 0.15) continue;
      var o = el.closest("[data-own]"), own = o ? (o.getAttribute("data-own") || o) : el;
      var rg = document.createRange();
      rg.selectNodeContents(n);
      Array.prototype.forEach.call(rg.getClientRects(), function (q) {
        if (q.width > 0.5 && q.height > 0.5) rs.push({ r: q, el: el, own: own, t: n.textContent.trim() });
      });
    }
    rs.forEach(function (x) {
      var cs = getComputedStyle(x.el), fs = parseFloat(cs.fontSize);
      fonts[cs.fontWeight + " " + cs.fontFamily.split(",")[0].replace(/["']/g, "").trim()] = 1;
      if (fs < 21.99) errs.push('"' + x.t + '" is ' + fs + "px, under the 22px floor");
      if (x.r.left < R.left + 20 || x.r.right > R.right - 20 || x.r.top < R.top + 20 || x.r.bottom > R.bottom - 20)
        errs.push('"' + x.t + '" is outside the safe area');
      var nd = x.el.closest(".node");
      if (nd && !x.el.closest(".tab, .badge")) {
        var b = nd.getBoundingClientRect();
        if (x.r.left < b.left + 4 || x.r.right > b.right - 4 || x.r.top < b.top + 2 || x.r.bottom > b.bottom - 2)
          errs.push('"' + x.t + '" spills out of its node');
      }
    });
    for (var i = 0; i < rs.length; i++) for (var j = i + 1; j < rs.length; j++) {
      if (rs[i].own === rs[j].own || !hit(rs[i].r, rs[j].r, 1)) continue;
      errs.push('"' + rs[i].t + '" overlaps "' + rs[j].t + '"');
    }
    Object.keys(fonts).forEach(function (k) {
      var sp = k.indexOf(" "), wgt = k.slice(0, sp), fam = k.slice(sp + 1);
      if (!document.fonts.check(wgt + ' 24px "' + fam + '"')) errs.push("font not loaded: " + fam + " " + wgt);
    });
    return { errs: errs, texts: rs.length };
  };

  /* ---------- start: expose setT; opened by hand, show #t=<seconds> (no hash = the held end state) ---------- */
  K.start = function (o) {
    window.T = o.T;
    window.CHART = { id: o.id, len: o.len };
    window.setT = o.setT;
    var m = /t=([0-9.]+)/.exec(location.hash);
    o.setT(m ? parseFloat(m[1]) : o.len);
  };
})();
