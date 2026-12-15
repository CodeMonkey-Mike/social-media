/* flows-v.js: the ONE vertical layout of cost-alert-system's "flows" family, the 9:16 cut (1080x1920).

   Loaded by the 2 still sources (../../card-sources/charts/whole-system-vertical.html, first-pass-vertical.html) AND
   the 4 animated pages beside this file (four-layers, alert-flow, self-service, first-pass-run), so a still and the
   animated chart cut next to it in a run (four-layers -> whole-system.alert, first-pass.athena -> first-pass-run) are
   drawn from the same numbers and the same words, never two copies that can drift. The look is flows-v.css.

   THE LAYOUTS (the 16:9 card is the reference for content, never for layout; assets/vertical/VERTICAL-BRIEF.md):
     ws  whole-system / four-layers: the 4 layers STACKED top to bottom, each a zone with its name on the top border
         and its 3 parts as rows with the arrows of its own flow between them; the numbered rail runs down the left,
         badge to badge, a plain line (the build order, not a data flow), exactly as the 16:9 rail across the top.
     fp  first-pass / first-pass-run: the query path runs DOWN a spine at x 272 (SNS, the Lambda function, the 3
         fixed queries, Athena, the report); the function's 2 outputs leave it to the RIGHT (the answers, sent as a
         follow-up; the graph), as the 16:9 lanes leave it downward.
     af  alert-flow: the 5 parts of one alert as a chain down the middle; the spend meter inside the budget, and
         ONE BUDGET PER ACCOUNT + the caveat inside AWS Budgets (there is no room beside a full-width chain).
     ss  self-service: the engineer, the form, the approval, the code step and AWS Budgets down the middle, ONE BUDGET
         PER ACCOUNT hanging under AWS Budgets on its tick.
   All 4 share the head (chart.css PART 3: the headline at x 72, y 120), the 2 orbs and the 72px side margins, so a cut
   between two of them keeps the frame still and changes only what is in it.

   FV.qa(root) is the PHONE check (chart.js / flows-anim.js check the same things at the 16:9 sizes), run on every
   still before it is shot and by the animated pages' A.qa(): visible text in sentence case 40px and up, in capitals
   34px and up, figures 30px and up; nothing above y 120 or below y 1450; 60px from the sides; text inside its box;
   two different parts' words never overlapping; every font weight loaded. */
(function () {
  "use strict";
  var FV = window.FV = {};
  FV.W = 1080; FV.H = 1920; FV.SIDE = 72; FV.TOP = 120; FV.LOW = 1450;

  /* ---------- icons: the series' line icons (ICO, group1.js / flows-group1.js) + the flows family's own ---------- */
  var X = {
    cloud: '<path d="M7 18.6h10.4a4.2 4.2 0 0 0 .5-8.37A6.2 6.2 0 0 0 6.06 9.1 4.75 4.75 0 0 0 7 18.6z"/>',
    gauge: '<path d="M3.6 17.4a8.9 8.9 0 1 1 16.8 0"/><path d="M12 13.6l4.2-4.4"/><circle cx="12" cy="13.6" r="1.3" fill="currentColor" stroke="none"/>',
    stack: '<path d="M12 3.2l8.8 4.4L12 12 3.2 7.6z"/><path d="M3.2 12l8.8 4.4 8.8-4.4"/><path d="M3.2 16.4l8.8 4.4 8.8-4.4"/>',
    query: '<path d="M3.4 6h8.2M3.4 10.6h5.4M3.4 15.2h4.2"/><circle cx="15.4" cy="13.6" r="4.2"/><path d="M18.4 16.6l2.8 2.8"/>',
    trend: '<path d="M3 17.4l6.2-6.2 4 4L21 7.4"/><path d="M15.4 7.4H21v5.6"/>',
    chev: '<path d="M6.4 9.4l5.6 5.6 5.6-5.6"/>',
    help: '<circle cx="12" cy="12" r="8.8"/><path d="M9.5 9.5a2.6 2.6 0 0 1 5 .9c0 1.8-2.5 2.3-2.5 3.8"/><circle cx="12" cy="17.1" r=".95" fill="currentColor" stroke="none"/>'
  };
  FV.ico = function (name, size, cls, sw) {
    if (!X[name]) return ICO(name, size, cls, sw);
    return '<svg class="ico' + (cls ? " " + cls : "") + '" width="' + size + '" height="' + size + '" viewBox="0 0 24 24" fill="none" ' +
      'stroke="currentColor" stroke-width="' + (sw || 2) + '" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + X[name] + '</svg>';
  };

  /* ---------- the frame: 2 orbs (cyan top left, the chart's second accent low right, under the phone's interface)
     and the head (chart.css PART 3) ---------- */
  FV.orbs = function (second) {
    return '<div class="orb" style="width:640px;height:640px;background:var(--accent-cyan);opacity:.12;left:-300px;top:-300px"></div>' +
      '<div class="orb" style="width:620px;height:620px;background:var(--accent-' + (second || "green") + ');opacity:.06;left:600px;top:1480px"></div>';
  };
  FV.head = function (title, own) {
    return '<div class="head"' + (own ? " data-own" : "") + '><h1>' + title + '</h1><div class="divider"></div></div>';
  };
  // an arrow's label, beside a vertical arrow at x (left edge of the label = x + 34: clear of the 52px mail chip that
  // travels down an arrow), centred on y
  FV.labV = function (x, y, w) { return "left:" + (x + 34) + "px;top:" + (y - 23) + "px;width:" + (w || 240) + "px"; };
  // an arrow's label, above a horizontal arrow from x0 to x1 at y (its bottom 18px over the line: clear of the 38px mail
  // chip that travels along it)
  FV.labH = function (x0, x1, y) { return "left:" + x0 + "px;width:" + (x1 - x0) + "px;top:" + (y - 64) + "px;text-align:center"; };
  FV.CHIP = [48, 38];                             // the travelling email (the 16:9 chip is 40x30)

  /* ================= ws: whole-system (stills) and four-layers (animated) ================= */
  var star3 = function () { return '<span class="sp">' + FV.ico("star", 26) + FV.ico("star", 26) + FV.ico("star", 26) + '</span>'; };
  FV.ws = {
    railX: 96, badge: 48,                        // the rail, and the layer badges centred on it
    zx: 144, zw: 864,                            // the zones (x)
    zy: [282, 572, 862, 1152],                   // each zone's TOP BORDER (its name sits on it)
    zh: [260, 260, 260, 306],                    // zone 4 is taller: its AI agents row carries a second line
    legendH: 40,                                 // the name's line box: the border runs through its middle
    rx: 164, rw: 824, ax: 576,                   // the rows (2px border + 18px in), the x of the arrows between them
    rowTop: [[32, 112, 192], [32, 112, 192], [32, 112, 192], [32, 158, 238]],   // below the zone's top border
    rowH: [[56, 56, 56], [56, 56, 56], [56, 56, 56], [102, 56, 56]],
    tab: { right: 994, h: 48 },                  // PLAIN CODE, on zone 3's top border at the right
    // the words: whole-system.html / four-layers.html, unchanged
    layers: [
      { n: 1, name: "THE ALERT", parts: [
        { ico: "gauge", t: "a budget for every account" },
        { ico: "trend", t: "spend passes the budget" },
        { ico: "mail", t: "an email alert" }] },
      { n: 2, name: "SELF-SERVICE", parts: [
        { ico: "browser", t: "a form" },
        { ico: "person", t: "an approval", gate: true },
        { ico: "terminal", t: "code creates the budget" }] },
      { n: 3, name: "THE FIRST INVESTIGATION", pill: "plain code", parts: [
        { ico: "bolt", t: "started by the alert" },
        { ico: "query", t: '<span class="mono">3</span> fixed queries on the bill' },
        { ico: "mail", t: "the answers, sent as a follow-up" }] },
      { n: 4, name: "AGENTS AND A PERSON", parts: [
        { ai: true, t: "AI agents", s: "a model calling tools in a loop" },
        { ico: "help", t: "an AI answers: is it expected?" },
        { ico: "person", t: "a person reviews the answer", gate: true }] }
    ]
  };
  var WS = FV.ws;
  // row k of layer n: [x, y, w, h]
  WS.row = function (n, k) { return [WS.rx, WS.zy[n] + WS.rowTop[n][k], WS.rw, WS.rowH[n][k]]; };
  // the class and the inner markup of a part (a row: its icon, then its words; the AI agents row: 2 lines, centred)
  WS.partCls = function (p) { return "ev part " + (p.ai ? "ai" : "row") + (p.gate ? " gate" : ""); };
  WS.partInner = function (p) {
    if (p.ai) return '<div class="tn">' + star3() + p.t + '</div><div class="ts">' + p.s + '</div>';
    return FV.ico(p.ico, 40) + '<div class="tn">' + p.t + '</div>';
  };
  // the arrow from row k to row k+1 of layer n, and the rail from badge i to badge i+1
  WS.arrow = function (n, k) {
    var a = WS.row(n, k), b = WS.row(n, k + 1);
    return "M" + WS.ax + "," + (a[1] + a[3] + 3) + " L" + WS.ax + "," + (b[1] - 4);
  };
  WS.rail = function (i) {
    return "M" + WS.railX + "," + (WS.zy[i] + WS.badge / 2 + 8) + " L" + WS.railX + "," + (WS.zy[i + 1] - WS.badge / 2 - 8);
  };
  WS.badgeStyle = function (n) { return "left:" + (WS.railX - WS.badge / 2) + "px;top:" + (WS.zy[n] - WS.badge / 2) + "px"; };
  // a zone WITH its name (a fieldset: the border is cut behind the legend), and the plain zone of four-layers' start
  WS.zoneNamed = function (n, cls, attrs) {
    return '<fieldset class="zone' + (cls ? " " + cls : "") + '" ' + (attrs || "") + ' style="left:' + WS.zx + "px;top:" + (WS.zy[n] - WS.legendH / 2) +
      "px;width:" + WS.zw + "px;height:" + (WS.zh[n] + WS.legendH / 2) + 'px"><legend>' + WS.layers[n].name + "</legend></fieldset>";
  };
  WS.zonePlain = function (n, cls, attrs) {
    return '<div class="zone' + (cls ? " " + cls : "") + '" ' + (attrs || "") + ' style="left:' + WS.zx + "px;top:" + WS.zy[n] +
      "px;width:" + WS.zw + "px;height:" + WS.zh[n] + 'px"></div>';
  };
  WS.tabStyle = function () { return "right:" + (FV.W - WS.tab.right) + "px;top:" + (WS.zy[2] - WS.tab.h / 2) + "px;height:" + WS.tab.h + "px"; };
  WS.tabInner = function () { return ICO("terminal", 30, "", 2.2) + '<span>plain code</span>'; };

  /* ================= fp: first-pass (stills) and first-pass-run (animated) ================= */
  // widths from the words at their phone sizes: "Lambda function" 351px at 42px, "sent as a follow-up" 360px at 40px,
  // "sends" 116px at 40px: the function 396 wide, the lanes 136 long, the answers 404 wide (72 + 396 + 136 + 404 = 1008)
  FV.fp = {
    spine: 270,                                   // the query path runs down this x (the middle of SNS and the function)
    sns: [72, 290, 396, 132], fn: [72, 478, 396, 240],
    ans: [604, 436, 404, 180], gr: [604, 642, 404, 80],     // the function's 2 outputs, at the ends of its 2 lanes
    q: [72, 774, 936, 286], ath: [72, 1116, 936, 126], cur: [72, 1298, 936, 126],
    la: 526, lb: 682,                             // the 2 lanes (y): to the answers, to the graph
    qTitle: 18,                                   // the queries box: its title's top, then its 3 rows
    qRows: { x: 280, w: 520, y: [78, 144, 210], h: 56 },
    rowWords: ["how big", "which cloud service", "when it started"]
  };
  var FP = FV.fp;
  FP.rowBox = function (k) { return [FP.qRows.x, FP.q[1] + FP.qRows.y[k], FP.qRows.w, FP.qRows.h]; };
  // the vertical arrows of the spine: from the bottom of box a to the top of box b
  FP.down = function (a, b) { return "M" + FP.spine + "," + (a[1] + a[3] + 3) + " L" + FP.spine + "," + (b[1] - 5); };
  FP.pathA = function () { return "M" + (FP.fn[0] + FP.fn[2] + 3) + "," + FP.la + " L" + (FP.ans[0] - 5) + "," + FP.la; };
  FP.pathB = function () { return "M" + (FP.fn[0] + FP.fn[2] + 3) + "," + FP.lb + " L" + (FP.gr[0] - 5) + "," + FP.lb; };
  // the answers' way back (first-pass-run, never drawn): up the spine, from the report to the function
  FP.back = function () { return "M" + FP.spine + "," + (FP.cur[1] - 3) + " L" + FP.spine + "," + (FP.fn[1] + FP.fn[3] + 3); };
  FP.mid = function (a, b) { return Math.round((a[1] + a[3] + b[1]) / 2); };   // the middle of the gap between 2 boxes

  /* ================= af: alert-flow (animated) ================= */
  // shared-dev, its budget (the meter under its words), AWS Budgets (its 2 facts under its words), SNS, the email
  FV.af = {
    spine: 540,
    n: [[72, 290, 936, 126], [72, 476, 936, 204], [72, 740, 936, 290], [72, 1094, 936, 132], [72, 1290, 936, 150]],
    grp: { top: 16, h: 118 },                                        // the budget's words: top, height inside its box
    meter: { dx: 40, dy: 134, h: 54, label: [24, 8], trk: [172, 15, 652] },   // in its box; label left/top; track left/top/width
    perY: 138, cavY: 213                                             // inside AWS Budgets: the 2 facts' tops
  };
  var AF = FV.af;
  AF.down = function (i) {
    var a = AF.n[i], b = AF.n[i + 1];
    return "M" + AF.spine + "," + (a[1] + a[3] + 3) + " L" + AF.spine + "," + (b[1] - 5);
  };
  AF.gapMid = function (i) { return Math.round((AF.n[i][1] + AF.n[i][3] + AF.n[i + 1][1]) / 2); };

  /* ================= ss: self-service (animated) ================= */
  FV.ss = {
    spine: 540,
    n: [[72, 290, 936, 96], [72, 446, 936, 306], [72, 812, 936, 132], [72, 1004, 936, 132], [72, 1196, 936, 132]],
    fld: { dx: 30, y: [144, 222], h: 64 },        // the form's 2 fields: in from the box's sides, tops below its top
    perTop: 1358                                  // ONE BUDGET PER ACCOUNT, on its tick under AWS Budgets
  };
  var SS = FV.ss;
  SS.down = function (i) {
    var a = SS.n[i], b = SS.n[i + 1];
    return "M" + SS.spine + "," + (a[1] + a[3] + 3) + " L" + SS.spine + "," + (b[1] - 5);
  };

  /* ================= the PHONE check ================= */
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
    return el.closest("[data-own], .badge, .tab, .ztab, .okm, legend, .node, .wl, .head, .corner, .fact, .lbadge, .fld, .qr, .meter") || el;
  }
  // the floor a text is held to: figures 30px, capitals 34px, everything else (sentence case) 40px
  function floorOf(el, txt) {
    if (/^[\d.,]+$/.test(txt)) return 30;
    if (getComputedStyle(el).textTransform === "uppercase" || !/[a-z]/.test(txt)) return 34;
    return 40;
  }
  FV.qa = function (root) {
    var R = root.getBoundingClientRect(), errs = [], warns = [], rs = [], fonts = {};
    var tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), n;
    while ((n = tw.nextNode())) {
      if (!n.textContent.trim()) continue;
      var el = n.parentElement, a = alphaOf(el, root);
      if (a < 0.15) continue;
      var rg = document.createRange();
      rg.selectNodeContents(n);
      Array.prototype.forEach.call(rg.getClientRects(), function (q) {
        if (q.width > 0.5 && q.height > 0.5)
          rs.push({ r: q, el: el, own: ownerOf(el), box: el.closest("[data-box], .node"), mover: !!el.closest("[data-mover]"),
                    onEdge: !!el.closest(".tab, .badge, .okm, .ztab, legend"), t: n.textContent.trim() });
      });
    }
    var id = root.id ? root.id + ": " : "";
    rs.forEach(function (x) {
      var cs = getComputedStyle(x.el), fs = parseFloat(cs.fontSize), fl = floorOf(x.el, x.t);
      fonts[cs.fontWeight + " " + cs.fontFamily.split(",")[0].replace(/["']/g, "").trim()] = 1;
      if (fs < fl - 0.01) errs.push(id + '"' + x.t + '" is ' + fs + "px, under the " + fl + "px phone floor");
      if (x.r.left < R.left + 60 || x.r.right > R.right - 60) errs.push(id + '"' + x.t + '" is within 60px of a side');
      // the top rule is on the LINE box: a Playfair headline's font box overhangs its line by ~10px, its ink does not
      var lh = parseFloat(cs.lineHeight), over = isNaN(lh) ? 0 : Math.max(0, (x.r.height - lh) / 2);
      if (x.r.top + over < R.top + FV.TOP - 1.5) errs.push(id + '"' + x.t + '" is above y ' + FV.TOP);
      if (x.r.bottom > R.top + FV.LOW) errs.push(id + '"' + x.t + '" is below y ' + FV.LOW + " (the phone's interface)");
      if (x.box && !x.onEdge) {
        var b = x.box.getBoundingClientRect();
        if (x.r.left < b.left + 4 || x.r.right > b.right - 4 || x.r.top < b.top + 2 || x.r.bottom > b.bottom - 2)
          (x.mover ? warns : errs).push(id + '"' + x.t + '" spills out of its box');
      }
    });
    for (var i = 0; i < rs.length; i++) for (var j = i + 1; j < rs.length; j++) {
      var p = rs[i], q = rs[j];
      if (p.own === q.own || !hit(p.r, q.r, 1)) continue;
      (p.mover || q.mover ? warns : errs).push(id + '"' + p.t + '" overlaps "' + q.t + '"');
    }
    Object.keys(fonts).forEach(function (k) {
      var sp = k.indexOf(" "), wgt = k.slice(0, sp), fam = k.slice(sp + 1);
      if (!document.fonts.check(wgt + ' 24px "' + fam + '"')) errs.push(id + "font not loaded: " + fam + " " + wgt);
    });
    return { errs: errs, warns: warns, texts: rs.length };
  };
  // the stills: check every frame once the fonts are in; a finding is a page error, so shoot.py prints FAIL
  FV.checkStills = function () {
    document.fonts.ready.then(function () {
      setTimeout(function () {
        var errs = [];
        document.querySelectorAll("section.frame.chart.portrait").forEach(function (sec) { errs = errs.concat(FV.qa(sec).errs); });
        window.__phoneQA = errs;
        if (errs.length) throw new Error("PHONE QA: " + errs.slice(0, 12).join(" | "));
      }, 0);
    });
  };
})();
