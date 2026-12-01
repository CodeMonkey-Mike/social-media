/* fanout.js: the animated chart `fanout` (SCRIPT.md CARDS, kind animated-chart, CH4), both sizes. The 16:9 page is
   fanout.html in this folder, the 9:16 twin ../vertical/charts/fanout.html (<html data-orient="port">); both load THIS
   file, so the two cuts share one timing table T. After editing this file, touch the vertical page too: cover_runs.py
   re-renders a page's clip when a file in the PAGE's own folder changes.

   WINDOW: cues.json run-02, card fanout, spine 88.64 to 107.90 = 19.26 s (578 frames at 30 fps). t = 0 is spine 88.64;
   every time below is the start of its word in spine/additional-nodes EDIT.enhanced.medium-words.json minus 88.64:
     "So@0.30 four shorts@0.86 means four runs@1.94 at once,@2.54 and a slow@3.64 short holds@4.30 up nobody.@5.28
      That's map@6.42 reduce.@6.70 Each run's@7.64 row@8.10 goes back through reducer,@9.28 the function that merges@11.14
      an update into the state.@12.50 Then a new node,@13.60 lane two underscore build underscore join,@16.42 runs once@17.64
      and checks@18.28 every short.@18.94"
   THE MOVES: lane2_build lights and fires one Send per short; 4 copies of clip_build appear (stacked rows at 16:9, side by
   side in 9:16) and all start at once; each copy steps through its 4 nodes (plan, images, image_check, build) at its own
   pace; copy 3 is SLOW and the other 3 finish without waiting for it ("holds up nobody"). MAP and REDUCE name the two
   halves on "map" / "reduce". Each copy's ROW travels into clip_results, whose declaration
   Annotated[List[dict], _add_clip_results] is printed in the box; the reducer's name lights as the rows go in, the tag
   REDUCER lands on "reducer" and old + new (what it returns) on "merges". On "a new node" lane2_build_join appears (NEW);
   each copy's edge into it draws on "lane two underscore build underscore join", it lights on "join", reads clip_results
   on "runs once" and ticks each short on "checks every short". Holds from 18.90.
   Facts and names: RESEARCH.md section 2 (the subgraph, Send per short, lane2_build_join checks every short in
   progress.json, a short's row in clip_results) and section 3, claims 2 and 12 (Send, map-reduce; the reducer
   _add_clip_results(old, new) returns old + new); batch_graph.py e37c9012 for every code name. "one Send per short":
   SCRIPT.md CARDS. No number but the shorts' own 1 to 4. */
(function () {
  "use strict";
  var K = window.K, C = K.C, P = K.portrait;
  var LEN = 19.26;

  var T = {
    lb: 0.30,     // lane2_build lights, on "So" (0.30)
    send: 0.60,   // the 4 Sends draw (+0.10 each, 0.45 s), on "four shorts" (0.56 to 1.16) ...
    chips: 0.85,  // ... with their Send chips
    copies: 0.95, // the 4 copies of clip_build fade in (+0.08 each), on "means four runs" (1.16 to 2.22)
    start: 1.95,  // every copy starts plan at once, on "runs at once" (1.94 to 2.94)
    S: [          // each copy's node ends: plan, images, image_check, build. Copy 3 (index 2) is the slow one
      [2.55, 3.20, 3.70, 4.40],
      [2.75, 3.55, 4.10, 4.90],
      [3.60, 4.75, 5.45, 6.60],
      [2.65, 3.35, 3.95, 4.65]],
    slow: 3.64,   // SLOW on copy 3, on "slow" (3.64); "holds up nobody" (4.30 to 5.62): copies 1, 2, 4 finish meanwhile
    map: 6.42,    // MAP, on "map" (6.42): lane2_build and its Sends light again
    reduce: 6.70, // REDUCE, on "reduce" (6.70): clip_results lights
    fly: 7.55,    // each copy's ROW travels into clip_results (+0.28 each, 0.80 s), on "Each run's row" (7.34 to 8.36)
    red: 8.25,    // the reducer's name lights as the rows go in
    redTag: 9.28, // REDUCER, on "reducer" (9.28)
    merge: 11.14, // old + new lights, on "merges an update into the state" (11.14 to 12.70)
    rest: 12.75,  // the reduce part goes back to rest
    join: 13.25,  // lane2_build_join appears, NEW, on "a new node" (13.24 to 14.10)
    meet: 14.80,  // each copy's edge into it draws (+0.32 each, 0.50 s), on "lane two underscore build underscore join"
    jLit: 16.42,  // it lights, on "join" (16.42)
    reads: 17.38, // it reads clip_results, on "runs once" (17.38 to 18.06)
    ticks: 18.10, // a tick per short (+0.20 each), on "and checks every short" (18.06 to 19.26)
    end: 18.90
  };

  /* ---------- geometry ---------- */
  var G = P ? {
    lb: [330, 272, 420, 108],
    lbSub: "one Send per short",
    copy: function (k) { return [72 + 238 * k, 480, 222, 510]; },             // DONE sits 12px clear of the bottom border
    cHead: { nm: [18, 54], lab: [18, 16], tag: [0, 452, 222, "mid"] },
    mini: function (i) { return [8, 104 + 92 * i, 206, 62]; },
    miniArrow: function (c, i) { var x = c[0] + 111, y0 = c[1] + 166 + 92 * i; return "M" + x + "," + (y0 + 3) + " L" + x + "," + (y0 + 25); },
    prog: [14, 52, 178, 5],
    // each Send is its own branch: a curve from lane2_build into its pill, then a short arrow out of the pill into its copy
    send: function (k) { var cx = 183 + 238 * k; return ["M540,383 C540,402 " + cx + ",392 " + cx + ",414", "M" + cx + ",458 L" + cx + ",475"]; },
    sendChip: function (k) { var cx = 183 + 238 * k; return [cx, 436, 94, 42]; },
    mapLab: { x: 72, y: 309, w: 220, cls: "" },                            // beside lane2_build, the node that maps
    reduceLab: null,                                   // portrait: the REDUCE word sits in the clip_results header
    brackets: null,
    st: [72, 1080, 548, 344],
    stIn: { well: [16, 16, 516, 72], eyebrow: [26, 106], reduce: [26, 106, 496], key: [26, 146], a1: [26, 196], a2: [26, 234],
            rtag: [26, 282], on: [219, 288] },
    slot: function (k) { return [72 + 24 + 126 * k, 1080 + 29, 120, 46]; },        // x, y, w, h of row k's chip
    fly: function (k) { var cx = 183 + 238 * k, s = [72 + 24 + 126 * k + 60, 1080 + 52];
      return [[cx, 1000], [cx, 1030], [s[0], 1050], s]; },
    jn: [660, 1080, 348, 248],
    jIn: { tab: [20, -21, 308], name: [20, 28], sub: [20, 78], tick: function (i) { return [20 + 80 * i, 176, 70, 46]; }, nameCss: "font-size:30px" },
    // every edge lands on the join's top border LEFT of the NEW tab (visual QA: short 4's arrowhead hid under it)
    meet: function (k) { var cx = 183 + 238 * k, ex = 690 + 56 * k; return "M" + cx + ",993 C" + cx + ",1036 " + ex + ",1030 " + ex + ",1074"; },
    readsD: "M623,1204 L654,1204",
    subHtml: "checks every short<br>on disk"
  } : {
    lb: [120, 505, 210, 170],
    lbSub: "one Send<br>per short",
    copy: function (k) { return [500, 276 + 164 * k, 820, 136]; },
    cHead: { nm: [22, 14], lab: [184, 16], tag: [22, 10, 776, "end"] },
    mini: function (i) { return [18 + 202 * i, 54, 178, 68]; },
    miniArrow: function (c, i) { var y = c[1] + 88, x0 = c[0] + 18 + 202 * i + 178; return "M" + (x0 + 3) + "," + y + " L" + (x0 + 19) + "," + y; },
    prog: [16, 56, 146, 5],
    // each Send is its own branch: out of lane2_build, then a level tail on its copy's row with its pill ON the tail,
    // so no other wire passes a pill (visual QA, 2026-11-30)
    send: function (k) { var cy = 344 + 164 * k; return "M333,590 C366,590 358," + cy + " 392," + cy + " L494," + cy; },
    sendChip: function (k) { var cy = 344 + 164 * k; return [440, cy, 76, 34]; },
    mapLab: null, reduceLab: null,
    // the footer brackets sit 18px under the join box (visual QA: REDUCE was 6px off its bottom border)
    brackets: [{ d: "M120,938 L120,952 L1320,952 L1320,938", lab: [120, 966, 1200], word: "Map" },
               { d: "M1420,938 L1420,952 L1800,952 L1800,938", lab: [1420, 966, 380], word: "Reduce" }],
    st: [1420, 250, 380, 446],
    stIn: { well: [16, 210, 348, 220], eyebrow: [24, 18], reduce: null, key: [24, 50], a1: [24, 94], a2: [24, 122],
            rtag: [24, 160], on: [190, 166] },
    slot: function (k) { return [1420 + 32, 250 + 222 + 50 * k, 160, 42]; },
    fly: function (k) { var cy = 344 + 164 * k, s = [1420 + 32 + 80, 250 + 222 + 50 * k + 21];
      return [[1312, cy], [1382, cy], [1440, s[1]], s]; },
    jn: [1420, 740, 380, 180],
    jIn: { tab: [24, -19, 332], name: [24, 24], sub: [24, 68], tick: function (i) { return [24 + 84 * i, 116, 70, 40]; } },
    meet: function (k) { var cy = 344 + 164 * k, yj = 788 + 26 * k; return "M1323," + cy + " C1372," + cy + " 1372," + yj + " 1414," + yj; },
    readsD: "M1610,699 L1610,734",
    subHtml: "checks every short on disk"
  };
  var NODES = ["plan", "images", "image_check", "build"];

  /* ---------- build ---------- */
  K.fonts();
  var st = K.frame("Map-reduce");
  var svg = K.svg(st);

  // the Sends and the copies' edges into the join live under the boxes. A Send is one wire, or (9:16) a curve into its
  // pill plus a short arrow out of it, drawn one after the other
  var sends = [0, 1, 2, 3].map(function (k) {
    var d = G.send(k);
    return typeof d === "string" ? [K.wire(svg, d)] : [K.wire(svg, d[0], { head: false }), K.wire(svg, d[1])];
  });
  var meets = [0, 1, 2, 3].map(function (k) { return K.wire(svg, G.meet(k)); });
  var reads = K.wire(svg, G.readsD, { dash: true });
  var brackets = (G.brackets || []).map(function (b) {
    var r = K.rule(svg, b.d);
    var s = K.el(st, "slot mid", "left:" + b.lab[0] + "px;top:" + b.lab[1] + "px;width:" + b.lab[2] + "px");
    var w = K.el(s, "lab", "position:relative", b.word);
    w.setAttribute("data-own", "");
    return { r: r, slot: s, word: w };
  });

  // lane2_build
  var lb = K.el(st, "node cc");
  lb.setAttribute("data-box", "");
  K.pos(lb, G.lb[0], G.lb[1], G.lb[2], G.lb[3]);
  K.el(lb, "nmc big", "", "lane2_build").setAttribute("data-own", "");
  var lbSub = K.el(lb, "sub", "", G.lbSub);
  lbSub.setAttribute("data-own", "");

  // the Send chips
  var sChips = [0, 1, 2, 3].map(function (k) {
    var g = G.sendChip(k), c = K.el(st, "sendc", "", "Send");
    K.pos(c, g[0] - g[2] / 2, g[1] - g[3] / 2, g[2], g[3]);
    c.setAttribute("data-own", "");
    return c;
  });
  var mapLab = null;
  if (G.mapLab) {
    var ms = K.el(st, "slot", "left:" + G.mapLab.x + "px;top:" + G.mapLab.y + "px;width:" + G.mapLab.w + "px");
    mapLab = K.el(ms, "lab", "position:relative", "Map");
    mapLab.setAttribute("data-own", "");
  }

  // the 4 copies of clip_build
  var CP = [0, 1, 2, 3].map(function (k) {
    var g = G.copy(k), z = K.el(st, "zone");
    z.setAttribute("data-box", "");
    K.pos(z, g[0], g[1], g[2], g[3]);
    var nm = K.el(z, "nmc ab", "left:" + G.cHead.nm[0] + "px;top:" + G.cHead.nm[1] + "px", "clip_build");
    nm.setAttribute("data-own", "");
    var lab = K.el(z, "lab ab", "left:" + G.cHead.lab[0] + "px;top:" + G.cHead.lab[1] + "px", K.mono("Short " + (k + 1)));
    lab.setAttribute("data-own", "");
    // the copy's status: SLOW (copy 3) then DONE, cross-faded in one slot (one owner)
    var ts = K.el(z, "slot " + G.cHead.tag[3], "left:" + G.cHead.tag[0] + "px;top:" + G.cHead.tag[1] + "px;width:" + G.cHead.tag[2] + "px");
    ts.setAttribute("data-own", "");
    var done = K.el(ts, "stag done", "position:absolute", "Done");
    var slow = k === 2 ? K.el(ts, "stag wait", "position:absolute", "Slow") : null;
    var minis = NODES.map(function (name, i) {
      var r = G.mini(i), n = K.el(z, "node cc ab");
      n.setAttribute("data-box", "");
      K.pos(n, r[0], r[1], r[2], r[3]);
      n.style.borderRadius = "14px";
      K.el(n, "nmc", "", name).setAttribute("data-own", "");
      var pr = K.el(n, "ab", "border-radius:3px");
      K.pos(pr, G.prog[0], G.prog[1], G.prog[2], G.prog[3]);
      return { el: n, pr: pr };
    });
    return { z: z, minis: minis, done: done, slow: slow, g: g };
  });
  // the arrows between a copy's nodes (drawn above the zones, in their own layer)
  var svg2 = K.svg(st);
  CP.forEach(function (c) { c.arrows = [0, 1, 2].map(function (i) { return K.wire(svg2, G.miniArrow(c.g, i)); }); });

  // clip_results: the state key, its declaration (with the reducer), and the list its rows go into
  var sb = K.el(st, "node");
  sb.setAttribute("data-box", "");
  K.pos(sb, G.st[0], G.st[1], G.st[2], G.st[3]);
  var I = G.stIn;
  var well = K.el(sb, "well");
  K.pos(well, I.well[0], I.well[1], I.well[2], I.well[3]);
  var eyebrow = K.el(sb, "lab ab", "left:" + I.eyebrow[0] + "px;top:" + I.eyebrow[1] + "px", "State");
  eyebrow.setAttribute("data-own", "");
  var redLab = null;
  if (I.reduce) {
    var rs = K.el(sb, "slot end", "left:" + I.reduce[0] + "px;top:" + I.reduce[1] + "px;width:" + I.reduce[2] + "px");
    redLab = K.el(rs, "lab", "position:relative", "Reduce");
    redLab.setAttribute("data-own", "");
  }
  K.el(sb, "nmc big ab", "left:" + I.key[0] + "px;top:" + I.key[1] + "px;color:#e8eaf0", "clip_results").setAttribute("data-own", "");
  var a1 = K.el(sb, "nmc sm ab", "left:" + I.a1[0] + "px;top:" + I.a1[1] + "px", "Annotated[List[dict],");
  a1.setAttribute("data-own", "");
  var a2 = K.el(sb, "nmc sm pre ab", "left:" + I.a2[0] + "px;top:" + I.a2[1] + "px", '  <span>_add_clip_results</span>]');
  a2.setAttribute("data-own", "");
  var redName = a2.querySelector("span");
  var rts = K.el(sb, "slot", "left:" + I.rtag[0] + "px;top:" + I.rtag[1] + "px;width:200px");
  var rTag = K.el(rts, "stag lit", "", "Reducer");
  rTag.setAttribute("data-own", "");
  var on = K.el(sb, "nmc sm ab", "left:" + I.on[0] + "px;top:" + I.on[1] + "px", "old + new");
  on.setAttribute("data-own", "");

  // lane2_build_join
  var jn = K.el(st, "node");
  jn.setAttribute("data-box", "");
  K.pos(jn, G.jn[0], G.jn[1], G.jn[2], G.jn[3]);
  var J = G.jIn;
  // NEW sits ON the join's top border (the kit's .tab place), so it is placed on the stage, not inside the box
  var jts = K.el(st, "slot end", "left:" + (G.jn[0] + J.tab[0]) + "px;top:" + (G.jn[1] + J.tab[1]) + "px;width:" + J.tab[2] + "px;z-index:2");
  var jNew = K.el(jts, "stag lit", "background:#0f1a22", "New");
  jNew.setAttribute("data-own", "");
  K.el(jn, "nmc big ab", "left:" + J.name[0] + "px;top:" + J.name[1] + "px;" + (J.nameCss || ""), "lane2_build_join").setAttribute("data-own", "");
  var jSub = K.el(jn, "sub ab", "left:" + J.sub[0] + "px;top:" + J.sub[1] + "px", G.subHtml);
  jSub.setAttribute("data-own", "");
  // a tick per short: a pill with the short's number, and its check beside the number once it is checked (the number
  // stays readable in the held end state; visual QA, 2026-11-30)
  var ticks = [0, 1, 2, 3].map(function (i) {
    var g = J.tick(i), b = K.el(jn, "ab", "display:flex;align-items:center;justify-content:center;gap:" + (P ? 8 : 7) + "px;" +
      "border-radius:999px;border:2px solid rgba(136,146,164,.34);background:#0a0c10");
    K.pos(b, g[0], g[1], g[2], g[3]);
    b.setAttribute("data-own", "");
    var num = K.el(b, "nmc", "position:relative;line-height:1", String(i + 1));
    var chk = K.el(b, "", "position:relative;display:flex;color:#00e68a", K.icon("check", P ? 26 : 22, 3.2));
    return { b: b, num: num, chk: chk };
  });

  // the rows (moving chips), above everything
  var rows = [0, 1, 2, 3].map(function (k) {
    var g = G.slot(k), c = K.el(st, "chp", "", "<span>" + K.mono("Row " + (k + 1)) + "</span>");   // one flex item keeps the space
    c.style.width = g[2] + "px"; c.style.height = g[3] + "px";
    c.setAttribute("data-own", ""); c.setAttribute("data-mover", "");
    return { el: c, w: g[2], h: g[3] };
  });

  /* ---------- the state at t ---------- */
  function setT(t) {
    t = +t || 0;
    var mapLit = K.win(t, T.map, T.fly + 0.05, 0.3, 0.5);
    var redLit = K.win(t, T.reduce, T.rest, 0.35, 0.5);

    // lane2_build and its Sends
    var lbLit = Math.max(K.win(t, T.lb, T.start + 0.35, 0.3, 0.5), mapLit);
    K.paint(lb, { lit: lbLit });
    K.subInk(lbSub, lbLit);
    sends.forEach(function (ws, k) {
      var s0 = T.send + 0.10 * k, d = K.eIO(K.prog(t, s0, 0.45));
      var lit = Math.max(K.win(t, s0, T.start + 0.35, 0.15, 0.5), mapLit);
      if (ws.length === 1) K.paintWire(ws[0], d, lit);
      else { K.paintWire(ws[0], K.clamp(d / 0.7, 0, 1), lit); K.paintWire(ws[1], K.clamp((d - 0.7) / 0.3, 0, 1), lit); }
    });
    sChips.forEach(function (c, k) {
      var lit = Math.max(K.win(t, T.chips + 0.10 * k, T.start + 0.35, 0.25, 0.5), mapLit);
      K.op(c, K.up(t, T.chips + 0.10 * k, 0.3));
      c.style.borderColor = K.rgba(K.mixc(C.sec, C.cyan, lit), 0.34 + 0.4 * lit);
      c.style.background = "linear-gradient(0deg," + K.rgba(C.cyan, 0.10 * lit) + "," + K.rgba(C.cyan, 0.10 * lit) + "),rgba(10,12,16,.92)";
      K.ink(c, { lit: lit }, C.sec, 1);
    });

    // the copies: each steps through its 4 nodes at its own pace
    CP.forEach(function (c, k) {
      var S = T.S[k], end = S[3];
      K.op(c.z, K.up(t, T.copies + 0.08 * k, 0.4));
      K.paint(c.z, { done: K.up(t, end, 0.35) }, true);
      c.minis.forEach(function (m, i) {
        var s0 = i ? S[i - 1] : T.start, s1 = S[i];
        K.paint(m.el, { lit: K.win(t, s0, s1, 0.12, 0.15), done: K.up(t, s1, 0.2) });
        var u = K.bar(t, s0, s1);
        m.pr.style.width = K.f(G.prog[2] * u) + "px";
        m.pr.style.background = K.rgba(C.cyan, 0.95);
        m.pr.style.boxShadow = "0 0 10px " + K.rgba(C.cyan, 0.5);
        K.op(m.pr, K.win(t, s0, s1 + 0.05, 0.1, 0.2));
      });
      c.arrows.forEach(function (w, i) { K.paintWire(w, 1, K.win(t, S[i] - 0.05, S[i] + 0.35, 0.1, 0.3)); });
      K.op(c.done, K.up(t, end + 0.05, 0.3));
      if (c.slow) K.op(c.slow, K.win(t, T.slow, end, 0.35, 0.2));
    });

    // MAP / REDUCE
    brackets.forEach(function (b, i) {
      var a = K.up(t, i ? T.reduce : T.map, 0.35), lit = i ? redLit : mapLit;
      K.paintRule(b.r, a, { cyan: lit });
      K.op(b.slot, a);
      K.ink(b.word, { lit: lit }, C.sec, 1);
    });
    if (mapLab) { K.op(mapLab, K.up(t, T.map, 0.35)); K.ink(mapLab, { lit: mapLit }, C.sec, 1); }
    if (redLab) { K.op(redLab, K.up(t, T.reduce, 0.35)); K.ink(redLab, { lit: redLit }, C.sec, 1); }

    // clip_results
    K.paint(sb, { lit: redLit });
    K.ink(redName, { lit: K.win(t, T.red, T.rest, 0.3, 0.5) }, C.sec, 1);
    a1.style.color = K.rgba(C.sec, 1);
    K.op(rts, K.up(t, T.redTag, 0.35));
    K.pill(rTag, "lit", 1 - K.up(t, T.rest, 0.5));
    K.ink(on, { lit: K.win(t, T.merge, T.rest + 0.6, 0.35, 0.5) }, C.sec, 1);
    K.op(on, K.up(t, T.redTag, 0.35));
    rows.forEach(function (r, k) {
      // ease-out: it leaves its copy at once (while it fades in) and settles softly into its place in the list
      var f0 = T.fly + 0.28 * k, u = K.eOut(K.prog(t, f0, 0.8)), p = K.bez(G.fly(k), u);
      K.pos(r.el, p[0] - r.w / 2, p[1] - r.h / 2);
      K.op(r.el, K.up(t, f0, 0.25));
      var landed = K.up(t, f0 + 0.8, 0.3);
      r.el.style.borderColor = K.rgba(C.cyan, 0.70 - 0.32 * landed * (1 - redLit));
      r.el.style.boxShadow = "0 0 18px " + K.rgba(C.cyan, 0.30 * (1 - landed) + 0.12 * redLit);
    });

    // lane2_build_join
    K.op(jn, K.up(t, T.join, 0.45));
    K.paint(jn, { lit: K.up(t, T.jLit, 0.35) });
    K.subInk(jSub, K.up(t, T.jLit, 0.35));
    K.op(jts, K.up(t, T.join + 0.15, 0.35));
    meets.forEach(function (w, k) { K.paintWire(w, K.eIO(K.prog(t, T.meet + 0.32 * k, 0.5)), K.up(t, T.jLit, 0.35)); });
    K.paintWire(reads, K.up(t, T.reads, 0.4), K.up(t, T.reads, 0.4));
    ticks.forEach(function (tk, i) {
      var v = K.up(t, T.ticks + 0.20 * i, 0.2);
      tk.b.style.borderColor = K.rgba(K.mixc(C.sec, C.green, v), 0.34 + 0.56 * v);
      tk.b.style.background = "linear-gradient(0deg," + K.rgba(C.green, 0.14 * v) + "," + K.rgba(C.green, 0.14 * v) + "),#0a0c10";
      tk.b.style.boxShadow = "0 0 16px " + K.rgba(C.green, 0.28 * v);
      tk.num.style.color = K.rgba(K.mixc(C.sec, C.ink, v), 1);
      K.op(tk.chk, v);
    });
  }

  K.start({ id: "fanout", len: LEN, T: T, setT: setT });
})();
