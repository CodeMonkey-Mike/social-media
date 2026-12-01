/* supersteps.js: the animated chart `supersteps` (SCRIPT.md CARDS, kind animated-chart, CH3), both sizes. The 16:9 page
   is supersteps.html in this folder, the 9:16 twin ../vertical/charts/supersteps.html (<html data-orient="port">); both
   load THIS file, so the two cuts share one timing table T. After editing this file, touch the vertical page too:
   cover_runs.py re-renders a page's clip when a file in the PAGE's own folder changes.

   WINDOW: cues.json run-02, the card's first segment, spine 30.60 to 45.22 = 14.62 s (439 frames at 30 fps).
   t = 0 is spine 30.60; every time below is the start of its word in spine/additional-nodes EDIT.enhanced.medium-words.json
   minus 30.60. The words (as heard):
     "LangGraph@0.22 runs@0.64 in four super@1.56 steps.@1.92 Nodes@2.42 that run in parallel@3.52 share@3.82 one super
      step,@4.82 and the next@5.88 starts@6.04 when they've all finished.@7.00 With@7.60 four nodes,@8.12 no short@9.12
      could start its images@9.92 until@10.30 every short@11.06 finished planning.@11.68 The slowest@12.80 short holds
      up@13.94 the rest.@14.32"
   ACT 1 (0 to 7.3), the idea: SUPER-STEP 1 and SUPER-STEP 2 side by side (stacked in the 9:16 cut). NODE A and NODE B
     run in parallel in super-step 1; A, the faster, finishes and WAITS; super-step 2 (NODE C) starts only when both are
     done, on "starts".
   ACT 2 (7.5 to 14.4), the 4 steps as 4 nodes: the two zones glide into the first two of 4 columns (bands in 9:16), one
     super-step each: PLAN, IMAGES, IMAGE CHECK, BUILD, and 4 shorts in rows (lanes in 9:16). Every plan starts together;
     shorts 1, 2 and 4 finish and sit WAITING at the line before IMAGES (gold), short 3's plan runs long; it finishes on
     "The slowest", the line opens and all 4 start their images together (SLOWEST on short 3); on "holds up the rest"
     shorts 1 and 4 finish their images and wait at the next line. Holds from 14.40.
   Claims: RESEARCH.md section 3, claim 1 ("Nodes that run in parallel share one super-step", "node d executes after both
   b and c are finished") and section 5 ("Four nodes with Send would also run shorts in parallel; the problem is the
   super-step: they would move in lockstep"). The 4 steps: section 2. No other number on screen. */
(function () {
  "use strict";
  var K = window.K, C = K.C, P = K.portrait;
  var LEN = 14.62;

  var T = {
    zones: 0.25,  // the two super-step zones fade in (0.25 to 0.75), under "LangGraph runs in four super steps"
    ssl: 1.50,    // their labels, SUPER-STEP 1 and SUPER-STEP 2, on "super steps" (1.56 to 2.18)
    nodes: 2.40,  // NODE A and NODE B (super-step 1), NODE C (super-step 2) and the wires into C, on "Nodes" (2.42)
    run1: 3.00,   // A and B start together, on "run in parallel" (2.92 to 3.82): super-step 1 lights
    aDone: 4.30,  // A, the faster, finishes, on "share one super step" (3.82 to 5.06) ...
    aWait: 4.45,  // ... and WAITS
    bDone: 5.80,  // B finishes, on "and the next" (5.62 to 6.04)
    go2: 5.95,    // super-step 1 is done (green), super-step 2 lights, the wires into C light ...
    cRun: 6.05,   // ... and C starts, on "starts" (6.04); "when they've all finished" (6.42 to 7.36) plays over both checks
    out1: 7.30,   // act 1's nodes and wires fade out, into "With" (7.60)
    morph: 7.50,  // the two zones glide into the first two of 4 columns (7.50 to 8.30)
    cols: 7.90,   // columns 3 and 4 fade in, then the 4 step names (8.00), on "four nodes" (7.80 to 8.60)
    rows: 8.15,   // SHORT 1 to 4 and their tracks
    plan: 8.75,   // every short starts its plan together; "no short could start its images" (8.94 to 10.30)
    pEnd: [9.85, 9.55, 12.45, 10.15],   // each short's plan ends: shorts 1, 2, 4 by "until" (10.30), short 3 runs long
    hold1: 10.30, // the line before IMAGES turns gold, on "until every short finished planning" (10.30 to 12.12)
    open: 12.45,  // short 3 finishes, on "The" (12.44): the line opens (green), the WAITING tags go
    img: 12.70,   // all 4 start their images together
    slow: 12.80,  // SLOWEST on short 3, on "slowest" (12.80)
    iEnd: [13.60, null, null, 13.95],   // shorts 1 and 4 finish their images on "holds up the rest" (13.60 to 14.62) ...
    iStop: 14.40, // ... shorts 2 and 3 are still on images when the chart holds (their bars ease to a stop here)
    iAt: [1, 0.82, 0.56, 1],
    end: 14.40    // the last move; held to the end of the window
  };

  /* ---------- geometry: 16:9 (rows across columns) and 9:16 (lanes down bands) ---------- */
  var G = P ? {
    z1: [[72, 404, 936, 450], [72, 904, 936, 450]],                       // act 1: super-step 1 on top, 2 under it
    cols: [[72, 404, 936, 240], [72, 664, 936, 240], [72, 924, 936, 240], [72, 1184, 936, 240]],   // act 2: a band per step
    zl: [30, 22], cn: [336, 23],                                           // the step name on the eyebrow's baseline
    node: { A: [110, 568, 410, 180], B: [560, 568, 410, 180], C: [335, 1070, 410, 180] },
    nName: [28, 24], nTag: [28, 76, "start"], nTrack: [28, 140, 96, 20], nMark: [46, 150, 34],
    wires: ["M315,751 C315,908 520,904 520,1063", "M765,751 C765,908 560,904 560,1063"],
    rowLabel: function (r) { var cx = 189 + 234 * r; return { x: cx - 117, y: 350, w: 234, cls: "mid" }; },
    cell: function (r, c) {
      var cx = 189 + 234 * r, y0 = 404 + 260 * c;
      return { tag: [cx - 117, y0 + 80, 234, "mid"], trk: [cx - 92, y0 + 146, 184, 20], mk: [cx, y0 + 200, 30] };
    },
    rules: ["M100,654 L980,654", "M100,914 L980,914", "M100,1174 L980,1174"]
  } : {
    z1: [[160, 236, 720, 660], [1040, 236, 720, 660]],                    // act 1: side by side
    cols: [[330, 236, 345, 660], [705, 236, 345, 660], [1080, 236, 345, 660], [1455, 236, 345, 660]],
    zl: [32, 26], cn: [32, 72],
    node: { A: [220, 381, 600, 150], B: [220, 601, 600, 150], C: [1100, 491, 600, 150] },
    nName: [30, 26], nTag: [30, 21, "end"], nTrack: [30, 100, 110, 18], nMark: [52, 109, 30],
    wires: ["M823,456 C962,456 958,551 1094,551", "M823,676 C962,676 958,591 1094,591"],
    rowLabel: function (r) { return { x: 120, y: [452, 584, 716, 848][r] - 17, w: 190, cls: "" }; },
    cell: function (r, c) {
      var x0 = 330 + 375 * c, y = [452, 584, 716, 848][r];
      return { tag: [x0 + 30, y - 52, 285, ""], trk: [x0 + 30, y - 9, 251, 18], mk: [x0 + 301, y, 28] };
    },
    rules: ["M690,372 L690,884", "M1065,372 L1065,884", "M1440,372 L1440,884"]
  };

  /* ---------- build ---------- */
  K.fonts();
  var st = K.frame("LangGraph runs in super-steps");
  var STEPS = ["Plan", "Images", "Image check", "Build"];

  // the 4 zones (super-steps); act 1 uses the first two
  var Z = [0, 1, 2, 3].map(function (k) {
    var el = K.el(st, "zone");
    el.setAttribute("data-box", "");
    var zl = K.el(el, "zl ab", "left:" + G.zl[0] + "px;top:" + G.zl[1] + "px", K.mono("Super-step " + (k + 1)));
    zl.setAttribute("data-own", "");
    var cn = K.el(el, "cnm ab", "left:" + G.cn[0] + "px;top:" + G.cn[1] + "px", STEPS[k]);
    cn.setAttribute("data-own", "");
    return { el: el, zl: zl, cn: cn };
  });

  var svg = K.svg(st);
  var rules = G.rules.map(function (d) { return K.rule(svg, d); });
  var wires = G.wires.map(function (d) { return K.wire(svg, d); });

  // act 1: NODE A, NODE B, NODE C, each a name, a progress track and a done mark
  function actNode(key, waits) {
    var g = G.node[key], el = K.el(st, "node");
    el.setAttribute("data-box", "");
    K.pos(el, g[0], g[1], g[2], g[3]);
    var nm = K.el(el, "tt ab", "left:" + G.nName[0] + "px;top:" + G.nName[1] + "px", "Node " + key);
    nm.setAttribute("data-own", "");
    var tr = K.track(el, G.nTrack[0], G.nTrack[1], g[2] - G.nTrack[0] - G.nTrack[2], G.nTrack[3]);
    var mk = K.mark(el, "done", g[2] - G.nMark[0], G.nMark[1], G.nMark[2]);
    var o = { el: el, tr: tr, mk: mk };
    if (waits) {
      var slot = K.el(el, "slot " + G.nTag[2], "left:" + G.nTag[0] + "px;top:" + G.nTag[1] + "px;width:" + (g[2] - 2 * G.nTag[0]) + "px");
      o.tag = K.el(slot, "stag wait", "", "Waiting");
      o.tag.setAttribute("data-own", "");
    }
    return o;
  }
  var N = { A: actNode("A", true), B: actNode("B"), C: actNode("C") };

  // act 2: the row (lane) labels and the 16 cells
  var R = [0, 1, 2, 3].map(function (r) {
    var g = G.rowLabel(r);
    var s = K.el(st, "slot " + g.cls, "left:" + g.x + "px;top:" + g.y + "px;width:" + g.w + "px");
    var lb = K.el(s, "tt", "position:relative;color:rgba(232,234,240,.86)", K.mono("Short " + (r + 1)));
    lb.setAttribute("data-own", "");
    return { lab: s };
  });
  var CELL = [];
  [0, 1, 2, 3].forEach(function (r) {
    CELL[r] = [];
    [0, 1, 2, 3].forEach(function (c) {
      var g = G.cell(r, c), o = {};
      o.tr = K.track(st, g.trk[0], g.trk[1], g.trk[2], g.trk[3], c > 0);
      o.mk = K.mark(st, "done", g.mk[0], g.mk[1], g.mk[2]);
      var word = c === 0 && r === 2 ? "Slowest" : (c === 1 && r !== 2) || (c === 2 && (r === 0 || r === 3)) ? "Waiting" : "";
      if (word) {
        var s = K.el(st, "slot " + g.tag[3], "left:" + g.tag[0] + "px;top:" + g.tag[1] + "px;width:" + g.tag[2] + "px");
        o.tag = K.el(s, "stag wait", "", word);
        o.tag.setAttribute("data-own", "");
      }
      CELL[r][c] = o;
    });
  });

  /* ---------- the state at t ---------- */
  function setT(t) {
    t = +t || 0;
    var m = K.eIO(K.prog(t, T.morph, 0.8));
    var a1 = K.up(t, T.nodes, 0.45) * (1 - K.up(t, T.out1, 0.4));      // act 1's nodes and wires

    // the zones: act 1's two glide into act 2's first two columns; the other two fade in
    Z.forEach(function (z, k) {
      var r = k < 2 ? K.lerpRect(G.z1[k], G.cols[k], m) : G.cols[k];
      K.pos(z.el, r[0], r[1], r[2], r[3]);
      K.op(z.el, k < 2 ? K.up(t, T.zones, 0.5) : K.up(t, T.cols, 0.45));
      var lit = 0, done = 0;
      if (k === 0) {
        lit = Math.max(K.win(t, T.run1, T.go2, 0.35, 0.35), K.win(t, T.plan, T.open, 0.35, 0.35));
        done = Math.max(K.win(t, T.go2, T.morph, 0.35, 0.5), K.up(t, T.open, 0.4));
      } else if (k === 1) {
        lit = Math.max(K.win(t, T.go2, T.morph, 0.35, 0.5), K.up(t, T.open + 0.1, 0.35));
      }
      K.paint(z.el, { lit: lit, done: done }, true);
      K.ink(z.zl, { lit: lit }, C.ink, 0.66);
      K.op(z.zl, k < 2 ? K.up(t, T.ssl, 0.45) : 1);
      K.op(z.cn, K.up(t, T.cols + 0.1, 0.4));
    });

    // act 1
    function node(n, u, lit, done) {
      K.op(n.el, a1);
      K.paint(n.el, { lit: lit, done: done });
      K.fill(n.tr, u, done);
      K.op(n.mk, K.up(t, n.doneAt + 0.05, 0.3));
    }
    N.A.doneAt = T.aDone; N.B.doneAt = T.bDone; N.C.doneAt = 99;
    node(N.A, K.bar(t, T.run1, T.aDone), K.win(t, T.run1, T.aDone, 0.3, 0.3), K.up(t, T.aDone, 0.3));
    node(N.B, K.bar(t, T.run1, T.bDone), K.win(t, T.run1, T.bDone, 0.3, 0.3), K.up(t, T.bDone, 0.3));
    node(N.C, K.bar(t, T.cRun, T.cRun + 1.9), K.up(t, T.cRun - 0.05, 0.35), 0);
    K.op(N.A.tag, K.win(t, T.aWait, T.go2, 0.35, 0.3));
    wires.forEach(function (w) { K.paintWire(w, K.eIO(K.prog(t, T.nodes + 0.15, 0.55)), K.up(t, T.go2, 0.35), a1); });

    // act 2
    var gridA = K.up(t, T.rows + 0.1, 0.45);
    R.forEach(function (row, r) { K.op(row.lab, K.up(t, T.rows + 0.06 * r, 0.4)); });
    rules.forEach(function (rl, i) {
      var w = {};
      if (i === 0) { w.gold = K.win(t, T.hold1, T.open, 0.35, 0.25); w.green = K.win(t, T.open, T.open + 0.55, 0.12, 0.45); }
      if (i === 1) w.gold = K.up(t, T.iEnd[0] + 0.12, 0.35);
      K.paintRule(rl, gridA, w);
      rl.rest.style.opacity = "0";                // the line itself only shows while it holds or opens
    });
    CELL.forEach(function (row, r) {
      row.forEach(function (cl, c) {
        K.op(cl.tr.trk, K.up(t, T.rows + 0.12 + 0.03 * r, 0.4));
        var u = 0, done = 0, mk = 0, wait = 0;
        if (c === 0) {
          u = K.bar(t, T.plan, T.pEnd[r]); done = K.up(t, T.pEnd[r], 0.25); mk = K.up(t, T.pEnd[r] + 0.05, 0.3);
        } else if (c === 1) {
          if (r === 0 || r === 3) {
            u = K.bar(t, T.img, T.iEnd[r]); done = K.up(t, T.iEnd[r], 0.25); mk = K.up(t, T.iEnd[r] + 0.05, 0.3);
          } else {
            u = K.barStop(t, T.img, T.iStop, T.iAt[r]);
          }
          if (r !== 2) wait = K.win(t, T.pEnd[r] + 0.12, T.open + 0.05, 0.3, 0.3);
        } else if (c === 2 && (r === 0 || r === 3)) {
          wait = K.up(t, T.iEnd[r] + 0.12, 0.3);
        }
        K.fill(cl.tr, u, done);
        if (cl.tr.ht) K.op(cl.tr.ht, wait);
        K.op(cl.mk, mk);
        if (cl.tag) K.op(cl.tag, c === 0 ? K.up(t, T.slow, 0.35) : wait);
      });
    });
  }

  K.start({ id: "supersteps", len: LEN, T: T, setT: setT });
})();
