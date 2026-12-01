/* crash.js: the animated chart `crash` (SCRIPT.md CARDS, kind animated-chart, CH7), both sizes. The 16:9 page is
   crash.html in this folder, the 9:16 twin ../vertical/charts/crash.html (<html data-orient="port">); both load THIS file,
   so the two cuts share one timing table T. After editing this file, touch the vertical page too: cover_runs.py
   re-renders a page's clip when a file in the PAGE's own folder changes.

   WINDOW: cues.json run-03, card crash, spine 182.66 to 190.72 = 8.06 s (242 frames at 30 fps). t = 0 is spine 182.66;
   every time below is the start of its word in spine/additional-nodes EDIT.enhanced.medium-words.json minus 182.66:
     "One@0.30 case kills@0.82 the run@1.44 mid build.@1.94 On the resume,@3.04 the checkpointer's@3.88 pending@4.38
      writes@4.82 mean@5.28 the finished@6.18 shorts@6.42 don't@6.90 run again.@7.54"
   THE MOVES: 2 shorts in one run, each a clip_build with its 4 nodes; plan, images and image_check are done, both are in
   their build. Short 1's build finishes and its ROW travels into the CHECKPOINTER as PENDING WRITES; on "kills" short 2's
   build stops with a red X (KILLED) and on "the run" the run is RUN KILLED. On "resume" the run lights again (RESUME,
   the resume arrow from the checkpointer) and only short 2's build runs again, from the start of its bar to done (RUNS
   AGAIN); its plan, images and image_check stay done. The checkpointer lights on "checkpointer's", PENDING WRITES and the
   row on "pending writes", the row links back to short 1 on "mean", and short 1 is stamped NOT RUN AGAIN on "the
   finished shorts"; on "don't run again" short 1's lane settles green. Holds from 7.50.
   Facts: RESEARCH.md section 2, "The crash case" (killed in the middle of a short's build, resumed from its checkpoint:
   the finished short is not run again, the killed one resumes at its build) and "Checkpointer in the check" (the SQLite
   checkpointer run.py uses); section 3, claim 6 (pending writes: the finished nodes' writes are kept, a resume does not
   re-run them). Code names: batch_graph.py e37c9012. No number but the shorts' own 1 and 2. */
(function () {
  "use strict";
  var K = window.K, C = K.C, P = K.portrait;
  var LEN = 8.06;

  var T = {
    s1End: 0.45,  // short 1's build finishes (its bar was at 80%) ...
    fly: 0.50,    // ... and its ROW travels into PENDING WRITES (0.50 to 1.15), under "One case" (0.30 to 0.82)
    kill: 0.85,   // short 2's build is killed, on "kills" (0.82): its bar stops, goes red, the X
    stop: 1.44,   // RUN KILLED, on "the run mid build" (1.44 to 2.32)
    resume: 3.00, // RESUME, on "resume" (3.04): the run lights, the resume arrow draws from the checkpointer
    reset: 3.10,  // short 2's build: the red and the X go, its bar empties (3.10 to 3.40) ...
    rerun: 3.40,  // ... and it runs again, RUNS AGAIN, to done at 5.70
    s2End: 5.70,
    ckpt: 3.90,   // the CHECKPOINTER lights, on "checkpointer's" (3.88)
    pw: 4.40,     // PENDING WRITES and the row light, on "pending writes" (4.38 to 5.28)
    link: 5.30,   // the row links back to short 1, on "mean" (5.28)
    stamp: 6.20,  // NOT RUN AGAIN on short 1, on "the finished shorts" (6.18 to 6.90)
    settle: 6.90, // short 1's lane settles green, on "don't run again" (6.90 to 7.88)
    end: 7.50
  };

  /* ---------- geometry ---------- */
  var G = P ? {
    zone: [72, 372, 936, 658], zl: [30, 24],
    lane: function (s) { return [102 + 456 * s, 456, 420, 548]; },
    lab: [24, 18], nm: [24, 66],
    node: function (i) { return [24, 110 + 100 * i, 372, 72]; },
    arrow: function (l, i) { var x = l[0] + 24 + 186, y0 = l[1] + 182 + 100 * i; return "M" + x + "," + (y0 + 3) + " L" + x + "," + (y0 + 23); },
    nIn: { name: 8, trk: [18, 46, 70, 10], mk: [30, 51, 26] },        // the marks sit inside their node (visual QA)
    tag: [0, 496, 420, "mid"],
    // the checkpointer under the run: PENDING WRITES on its left, right under short 1 (the row drops straight in, its
    // caption under it), the name on its right
    ck: [72, 1090, 936, 300],
    ckIn: { ico: [492, 32, 34], title: [536, 30], sub: [492, 82], well: [24, 24, 420, 252], pw: [48, 116], chip: [48, 44, 150, 50] },
    fly: [[312, 920], [312, 1000], [195, 1060], [195, 1159]],
    // the resume arrow points into short 2's lane (the one that runs again); the row's link goes straight up into short
    // 1's lane, under NOT RUN AGAIN (visual QA, 2026-11-30)
    resumeD: "M768,1087 L768,1038", resumeLab: [788, 1043, 200, ""],
    linkD: "M195,1131 L195,1010"
  } : {
    zone: [120, 290, 1110, 540], zl: [34, 26],
    lane: function (s) { return [150, 370 + 230 * s, 1050, 180]; },
    lab: [30, 72], nm: [30, 110],
    node: function (i) { return [204 + 216 * i, 58, 186, 96]; },
    arrow: function (l, i) { var y = l[1] + 58 + 48, x0 = l[0] + 204 + 216 * i + 186; return "M" + (x0 + 3) + "," + y + " L" + (x0 + 25) + "," + y; },
    nIn: { name: 16, trk: [18, 62, 70, 12], mk: [30, 68, 28] },
    tag: [738, 12, 300, "end"],
    ck: [1350, 400, 450, 320],
    ckIn: { ico: [28, 30, 30], title: [68, 28], sub: [28, 70], well: [24, 122, 402, 172], pw: [44, 140], chip: [44, 200, 150, 44] },
    fly: [[1150, 476], [1250, 476], [1300, 622], [1469, 622]],   // it comes in level with its place, under the caption
    resumeD: "M1347,690 L1238,690", resumeLab: [1230, 650, 120, "mid"],
    linkD: "M1390,622 C1300,622 1290,470 1196,470"
  };
  var NODES = ["plan", "images", "image_check", "build"];

  /* ---------- build ---------- */
  K.fonts();
  var st = K.frame("Killed mid-build, then resumed");
  var svg = K.svg(st);
  var resume = K.wire(svg, G.resumeD);

  // the run
  var zone = K.el(st, "zone");
  zone.setAttribute("data-box", "");
  K.pos(zone, G.zone[0], G.zone[1], G.zone[2], G.zone[3]);
  var zl = K.el(zone, "ab", "left:" + G.zl[0] + "px;top:" + G.zl[1] + "px;width:600px;height:40px");
  zl.setAttribute("data-own", "");
  var ZL = { run: K.el(zl, "zl ab", "left:0;top:0", "The run"), killed: K.el(zl, "zl ab", "left:0;top:0;color:#ff4060", "Run killed"),
             resume: K.el(zl, "zl ab", "left:0;top:0;color:#00c2ff", "Resume") };

  // the 2 shorts: a lane each (a clip_build run), its 4 nodes, a status pill
  var svg2 = null;
  var L = [0, 1].map(function (s) {
    var g = G.lane(s), ln = K.el(st, "zone");
    ln.setAttribute("data-box", "");
    K.pos(ln, g[0], g[1], g[2], g[3]);
    ln.style.borderRadius = "20px";
    K.el(ln, "tt ab", "left:" + G.lab[0] + "px;top:" + G.lab[1] + "px;color:rgba(232,234,240,.88)", K.mono("Short " + (s + 1))).setAttribute("data-own", "");
    K.el(ln, "nmc ab", "left:" + G.nm[0] + "px;top:" + G.nm[1] + "px;color:var(--text-secondary)", "clip_build").setAttribute("data-own", "");
    var nodes = NODES.map(function (name, i) {
      var r = G.node(i), n = K.el(ln, "node ab");
      n.setAttribute("data-box", "");
      K.pos(n, r[0], r[1], r[2], r[3]);
      n.style.borderRadius = "14px";
      K.el(n, "nmc ab", "left:0;right:0;top:" + G.nIn.name + "px;text-align:center", name).setAttribute("data-own", "");
      var tr = K.track(n, G.nIn.trk[0], G.nIn.trk[1], r[2] - G.nIn.trk[0] - G.nIn.trk[2], G.nIn.trk[3]);
      var ok = K.mark(n, "done", r[2] - G.nIn.mk[0], G.nIn.mk[1], G.nIn.mk[2]);
      var x = i === 3 ? K.mark(n, "kill", r[2] - G.nIn.mk[0], G.nIn.mk[1], G.nIn.mk[2]) : null;
      return { el: n, tr: tr, ok: ok, x: x };
    });
    var ts = K.el(ln, "slot " + G.tag[3], "left:" + G.tag[0] + "px;top:" + G.tag[1] + "px;width:" + G.tag[2] + "px");
    ts.setAttribute("data-own", "");
    var tags = s === 0 ? { not: K.el(ts, "stag done", "position:absolute", "Not run again") }
                       : { killed: K.el(ts, "stag kill", "position:absolute", "Killed"), again: K.el(ts, "stag lit", "position:absolute", "Runs again") };
    return { el: ln, g: g, nodes: nodes, tags: tags };
  });
  svg2 = K.svg(st);
  L.forEach(function (l) { l.arrows = [0, 1, 2].map(function (i) { return K.wire(svg2, G.arrow(l.g, i)); }); });

  // the checkpointer
  var ck = K.el(st, "node");
  ck.setAttribute("data-box", "");
  K.pos(ck, G.ck[0], G.ck[1], G.ck[2], G.ck[3]);
  var I = G.ckIn;
  var ico = K.el(ck, "ab", "left:" + I.ico[0] + "px;top:" + I.ico[1] + "px", '<svg width="' + I.ico[2] + '" height="' + I.ico[2] +
    '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
    '<ellipse cx="12" cy="5.4" rx="7.6" ry="2.9"/><path d="M4.4 5.4v13.2c0 1.6 3.4 2.9 7.6 2.9s7.6-1.3 7.6-2.9V5.4"/>' +
    '<path d="M4.4 12c0 1.6 3.4 2.9 7.6 2.9s7.6-1.3 7.6-2.9"/></svg>');
  K.el(ck, "tt ab", "left:" + I.title[0] + "px;top:" + I.title[1] + "px", "Checkpointer").setAttribute("data-own", "");
  var ckSub = K.el(ck, "sub ab", "left:" + I.sub[0] + "px;top:" + I.sub[1] + "px", "SQLite");
  ckSub.setAttribute("data-own", "");
  var well = K.el(ck, "well");
  K.pos(well, I.well[0], I.well[1], I.well[2], I.well[3]);
  var pwLab = K.el(ck, "lab ab", "left:" + I.pw[0] + "px;top:" + I.pw[1] + "px", "Pending writes");
  pwLab.setAttribute("data-own", "");
  var resumeLab = K.el(st, "slot " + G.resumeLab[3], "left:" + G.resumeLab[0] + "px;top:" + G.resumeLab[1] + "px;width:" + G.resumeLab[2] + "px");
  var rWord = K.el(resumeLab, "wl", "position:relative", "resume");
  rWord.setAttribute("data-own", "");

  // the link from the row back to short 1 is drawn ABOVE the boxes, so it visibly leaves the row
  var link = K.wire(K.svg(st), G.linkD, { dash: true });

  // short 1's row (moving), above everything
  var row = K.el(st, "chp", "", "<span>" + K.mono("Row 1") + "</span>");
  row.style.width = I.chip[2] + "px"; row.style.height = I.chip[3] + "px";
  row.setAttribute("data-own", ""); row.setAttribute("data-mover", "");

  /* ---------- the state at t ---------- */
  function setT(t) {
    t = +t || 0;
    // the run: rest, then killed (red), then the resume (cyan)
    var zKill = K.win(t, T.stop, T.resume, 0.3, 0.3), zLit = K.up(t, T.resume, 0.35);
    K.paint(zone, { kill: zKill, lit: zLit }, true);
    K.op(ZL.run, 1 - K.up(t, T.stop, 0.3));
    K.op(ZL.killed, K.win(t, T.stop, T.resume, 0.3, 0.3));
    K.op(ZL.resume, K.up(t, T.resume, 0.35));

    // short 1: its build finishes, its lane settles green on "don't run again"
    var l1 = L[0], l2 = L[1];
    K.paint(l1.el, { done: 0.55 * K.up(t, T.s1End, 0.3) + 0.45 * K.up(t, T.settle, 0.45) }, true);
    l1.nodes.forEach(function (n, i) {
      var done = i < 3 ? 1 : K.up(t, T.s1End, 0.25);
      K.paint(n.el, { lit: i < 3 ? 0 : 1 - done, done: done });
      K.fill(n.tr, i < 3 ? 1 : K.lerp(0.80, 1, K.bar(t, 0, T.s1End)), done);
      K.op(n.ok, i < 3 ? 1 : K.up(t, T.s1End + 0.05, 0.3));
    });
    K.op(l1.tags.not, K.up(t, T.stamp, 0.35));

    // short 2: killed in its build; on the resume only its build runs again
    K.paint(l2.el, { kill: K.win(t, T.kill, T.reset, 0.25, 0.3), lit: K.win(t, T.rerun, T.s2End, 0.3, 0.3), done: K.up(t, T.s2End, 0.35) }, true);
    l2.nodes.forEach(function (n, i) {
      if (i < 3) {                                            // plan, images, image_check: done, and stay done
        K.paint(n.el, { done: 1 }); K.fill(n.tr, 1, 1); K.op(n.ok, 1);
        return;
      }
      var kill = K.win(t, T.kill, T.reset, 0.2, 0.3), done = K.up(t, T.s2End, 0.25);
      var lit = Math.max(1 - K.up(t, T.kill, 0.2), K.win(t, T.reset + 0.1, T.s2End, 0.3, 0.25));
      K.paint(n.el, { lit: lit, kill: kill, done: done });
      var u;
      if (t < T.kill) u = 0.42 + 0.16 * t / T.kill;              // running when the window opens
      else if (t < T.reset) u = 0.58;                           // stopped where it was killed
      else if (t < T.rerun) u = 0.58 * (1 - K.eIO(K.prog(t, T.reset, T.rerun - T.reset)));   // emptied
      else u = K.bar(t, T.rerun, T.s2End);                      // runs again, to done
      K.fill(n.tr, u, done, kill);
      K.op(n.x, kill);
      K.op(n.ok, K.up(t, T.s2End + 0.05, 0.3));
    });
    K.op(l2.tags.killed, K.win(t, T.kill + 0.1, T.reset, 0.25, 0.25));
    K.op(l2.tags.again, K.win(t, T.rerun, T.s2End + 0.15, 0.3, 0.3));
    L.forEach(function (l) { l.arrows.forEach(function (w) { K.paintWire(w, 1, 0); }); });

    // the row into the checkpointer, then the resume
    var u = K.eOut(K.prog(t, T.fly, 0.65)), p = K.bez(G.fly, u);
    K.pos(row, p[0] - I.chip[2] / 2, p[1] - I.chip[3] / 2);
    K.op(row, K.up(t, T.fly, 0.2));
    var pw = K.up(t, T.pw, 0.35);
    row.style.borderColor = K.rgba(K.mixc(C.cyan, C.green, 0), 0.45 + 0.4 * pw + 0.25 * (1 - K.up(t, T.fly + 0.65, 0.3)));
    row.style.boxShadow = "0 0 22px " + K.rgba(C.cyan, 0.32 * pw + 0.30 * (1 - K.up(t, T.fly + 0.65, 0.3)));
    K.paint(ck, { lit: K.up(t, T.ckpt, 0.35) });
    K.subInk(ckSub, K.up(t, T.ckpt, 0.35));
    ico.style.color = K.rgba(K.mixc(C.sec, C.cyan, K.up(t, T.ckpt, 0.35)), 1);
    K.ink(pwLab, { lit: pw }, C.sec, 1);
    well.style.borderColor = K.rgba(K.mixc(C.sec, C.cyan, pw), 0.30 + 0.4 * pw);
    well.style.background = "linear-gradient(0deg," + K.rgba(C.cyan, 0.06 * pw) + "," + K.rgba(C.cyan, 0.06 * pw) + "),rgba(10,12,16,.5)";
    K.paintWire(resume, K.eIO(K.prog(t, T.resume, 0.4)), K.up(t, T.resume, 0.3));
    K.op(resumeLab, K.up(t, T.resume + 0.1, 0.35));
    K.ink(rWord, { lit: 1 }, C.sec, 1);
    K.paintWire(link, K.up(t, T.link, 0.45), 1);
  }

  K.start({ id: "crash", len: LEN, T: T, setT: setT });
})();
