/* graph-anim-base-v.js: the vertical (1080x1920) `graph` layout for the 2 animated charts beside this file, graph-parallel
   and conditional-edge, built from THE ONE LAYOUT the stills use (graph-v-geo.js, GRAPHV). The vertical twin of
   ../../charts/graph-anim-base.js, the same method: loaded after ../../charts/graph-anim-parts.js (ICO) and
   ../../charts/graph-anim.js (K, the 16:9 kit's time half, read only and unchanged), so every KEYED part is written twice,
   a resting twin and a lit twin (the stills' .on class) stacked on it, sharing one data-own id; lighting a part fades its
   lit twin in, and at weight 1 it IS the still's .on part.
   GRAPHV_ANIM() makes the 1080x1920 frame (K.frame() plus the kit's "portrait" class), fills it and returns the twins by
   key, each group in document order (the 16:9 base's groups, so the moves carry over):
     boxes.host   = [the frame, its name]            boxes.entry = [the label "the 3 answers"]
     boxes.agents = [COST, CHANGE]                   boxes.edge  = [the label "expected", the label "any other verdict", the pill]
     boxes.verdict, owner, followup, gate, ticket, record, db = [that node]
     wires.entry  = [the answers' wire, the edge to COST, the edge to CHANGE]
     wires.edge   = [VERDICT -> the pill, the pill -> SEND A FOLLOW-UP (expected), the pill -> REVIEW (any other verdict)]
     dots.entry   = [the fan-out]                    dots.join = [the join]   dots.rt / dots.skip = [the fork under REVIEW]
   K.qaV() is the clips' per-frame check at this size: K.qa's (text spilling out of its node, two labels overlapping, a font
   that did not load) with the phone rules of GRAPHV.qa (40px words, 34px capitals, y 120 to 1450, 60px sides). */
(function () {
  "use strict";
  window.GRAPHV_ANIM = function () {
    var frame = K.frame();
    frame.classList.add("portrait");

    // ---- the twin helpers (graph-anim-base.js's, unchanged) ----
    var N = 0;
    function BOX(cls, k, b, inner, style) {
      var css = 'left:' + b.x + 'px;top:' + b.y + 'px' + (b.w != null ? ';width:' + b.w + 'px' : "") +
        (b.h != null ? ';height:' + b.h + 'px' : "") + (style ? ";" + style : "");
      if (!k) return '<div data-own class="' + cls + '" style="' + css + '">' + (inner || "") + '</div>';
      var id = "p" + (N++);
      return '<div data-own="' + id + '" data-pair="' + id + '" data-tw="r" class="' + cls + '" data-k="' + k + '" style="' + css + '">' + (inner || "") + '</div>' +
        '<div data-own="' + id + '" data-pair="' + id + '" data-tw="l" class="' + cls + ' on" data-k="' + k + '" style="' + css + ';opacity:0">' + (inner || "") + '</div>';
    }
    function WIRE(k, d, cls) {
      var c = "wr" + (cls ? " " + cls : "");
      if (!k) return '<path class="' + c + '" d="' + d + '"/>';
      var id = "p" + (N++);
      return '<path data-pair="' + id + '" data-tw="r" class="' + c + '" data-k="' + k + '" d="' + d + '"/>' +
        '<path data-pair="' + id + '" data-tw="l" class="' + c + ' on" data-k="' + k + '" d="' + d + '" style="opacity:0"/>';
    }
    function DOT(k, x, y, cls) {
      var c = "jd" + (cls ? " " + cls : ""), id = "p" + (N++);
      return '<circle data-pair="' + id + '" data-tw="r" class="' + c + '" data-k="' + k + '" cx="' + x + '" cy="' + y + '" r="6.5"/>' +
        '<circle data-pair="' + id + '" data-tw="l" class="' + c + ' on" data-k="' + k + '" cx="' + x + '" cy="' + y + '" r="6.5" style="opacity:0"/>';
    }
    function HW(k, x0, x1, y, cls) {
      return x1 > x0 ? WIRE(k, "M" + (x0 + 3) + "," + y + " L" + (x1 - 5) + "," + y, cls)
                     : WIRE(k, "M" + (x0 - 3) + "," + y + " L" + (x1 + 5) + "," + y, cls);
    }
    function VW(k, x, y0, y1, cls) {
      return y1 > y0 ? WIRE(k, "M" + x + "," + (y0 + 3) + " L" + x + "," + (y1 - 5), cls)
                     : WIRE(k, "M" + x + "," + (y0 - 3) + " L" + x + "," + (y1 + 5), cls);
    }

    // ---- THE ONE LAYOUT (the stills' own) ----
    var g = GRAPHV({ BOX: BOX, WIRE: WIRE, DOT: DOT, HW: HW, VW: VW, ICO: ICO });
    frame.innerHTML = g.html;

    // ---- collect the twins, grouped by key, in document order ----
    var stage = frame.querySelector(".stage"), byId = {}, order = [];
    stage.querySelectorAll("[data-pair]").forEach(function (e) {
      var id = e.getAttribute("data-pair");
      if (!byId[id]) { byId[id] = {}; order.push(id); }
      byId[id][e.getAttribute("data-tw")] = e;
    });
    var out = { frame: frame, stage: stage, boxes: {}, wires: {}, dots: {} };
    order.forEach(function (id) {
      var p = byId[id], r = p.r, tag = r.tagName.toLowerCase();
      p.xfade = r.classList.contains("zone");
      var kind = tag === "path" ? "wires" : tag === "circle" ? "dots" : "boxes";
      if (kind === "wires") p.len = r.getTotalLength();
      r.getAttribute("data-k").split(/\s+/).forEach(function (k) { (out[kind][k] = out[kind][k] || []).push(p); });
    });
    out.geo = g.geo;
    out.BOX = BOX;
    return out;
  };

  /* ---- K.qaV: what is visible at the current t, at the vertical size ---- */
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
  K.qaV = function () {
    var fr = document.getElementById("frame"), errs = [], rs = [], fonts = {};
    var tw = document.createTreeWalker(fr, NodeFilter.SHOW_TEXT), n;
    while ((n = tw.nextNode())) {
      if (!n.textContent.trim()) continue;
      var el = n.parentElement;
      if (alphaOf(el, fr) < 0.15) continue;
      var o = el.closest("[data-own]"), own = o ? (o.getAttribute("data-own") || o) : el;
      var rg = document.createRange();
      rg.selectNodeContents(n);
      Array.prototype.forEach.call(rg.getClientRects(), function (q) {
        if (q.width > 0.5 && q.height > 0.5) rs.push({ r: q, el: el, own: own, t: n.textContent.trim() });
      });
    }
    rs.forEach(function (x) {
      var cs = getComputedStyle(x.el);
      fonts[cs.fontWeight + " " + cs.fontFamily.split(",")[0].replace(/["']/g, "").trim()] = 1;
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
    errs = errs.concat(GRAPHV.qa(fr, function (e) { return alphaOf(e, fr); }));
    return { errs: errs, texts: rs.length };
  };
})();
