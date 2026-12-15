/* conditional-edge.js: the animated chart `conditional-edge` (SCRIPT.md CARDS, kind animated-chart, CH7), "Animated version
   of `graph` (same layout)". The page is conditional-edge.html in this folder; the layout is graph-anim-base.js (graph.html's
   geometry, verbatim). It ends on the still assets/diagrams/graph-edge.png (the lit conditional edge) with both of its
   destinations lit, SEND A FOLLOW-UP and REVIEW (visual-qa 2026-12-08: the clip must not end with its destination unlit),
   plus one label the CARDS row asks for: "nobody pulled in", under "expected".

   WINDOW: conditional-edge.brief.md, spine 426.70 to 443.34 = 16.64 s (499 frames at 30 fps). t = 0 is the window's in;
   every time below is its word's local start in the brief (Whisper medium):
     "If the verdict@0.72 is expected,@1.30 a plain@2.50 code@2.74 node@3.10 sends@3.40 a verdict as one more follow@4.86
      -up to the alert,@5.72 and nobody@6.66 gets pulled@7.18 in.@7.46 Any@8.02 other@8.60 verdict@8.94 goes@9.20 to the
      gate.@9.86 The split@10.54 is a conditional@11.18 edge,@11.76 which is an edge that picks the node based on what the
      last node returned.@16.10"
   THE MOVES: the graph at rest. On "the verdict" VERDICT glows and a verdict token leaves it; on "is expected" it travels to
   the CONDITIONAL EDGE (the wire lights behind it), the pill lights, "expected" lights, and the token takes the EXPECTED way
   up (lighting it) to SEND A FOLLOW-UP, which lights on "code node sends" and stays lit; "nobody pulled in" appears on
   "nobody". On "Any" VERDICT glows and a second token leaves it, reaches the pill and takes ANY OTHER VERDICT down
   (lighting it, the label lights on "other verdict") to REVIEW, which lights gold on "the gate" and stays lit. On
   "conditional edge" the pill pulses once. Holds from 12.20 on the lit edge and its 2 lit destinations, with "nobody pulled
   in". The edge labels sit 26 px from their line (the still's geometry), so a token passes them 17 px clear.
   Facts: RESEARCH.md section 2 (1 conditional edge, after the verdict: expected goes to "send a follow-up", anything else
   goes to the gate) and section 6 (a conditional edge calls a function to pick the next node). */
(function () {
  "use strict";
  var LEN = 16.64;
  var T = {
    emit1: 0.72,   // VERDICT glows and a verdict token appears at its edge, on "the verdict" (0.72)
    go1: 1.30,     // the token travels to the conditional edge, on "is expected" (1.30), lighting the wire ...
    pill: 1.78,    // ... the pill lights as it arrives, and "expected" lights: the way it takes
    up1: 1.95,     // the token takes the EXPECTED way up (1.95 to 2.75), lighting it ...
    fu: 2.74,      // ... SEND A FOLLOW-UP lights, on "code node sends" (2.74 to 3.70), and stays lit
    nobody: 6.66,  // "nobody pulled in" appears, on "nobody" (6.66)
    emit2: 8.02,   // VERDICT glows and a second token appears, on "Any" (8.02)
    go2: 8.20,     // it travels to the pill (8.20 to 8.62) ...
    down2: 8.65,   // ... and takes ANY OTHER VERDICT down (8.65 to 9.75), on "other verdict goes to" (8.60 to 9.70)
    atGate: 9.75,
    gate: 9.80,    // REVIEW lights gold, on "the gate" (9.70 to 10.20), and stays lit
    pulse: 11.18,  // the pill pulses once, on "conditional edge" (11.18 to 12.10)
    end: 12.20     // held from here: the lit edge, both destinations lit, "nobody pulled in"
  };

  K.fonts();
  var G = GRAPH(), E = G.geo;
  var edge = G.wires.edge, eb = G.boxes.edge, expLab = eb[0], othLab = eb[1], pill = eb[2];
  var verdict = G.boxes.verdict[0], fu = G.boxes.followup[0], gate = G.boxes.gate[0];

  // "nobody pulled in" (SCRIPT.md CARDS: "(NOBODY PULLED IN)"), under "expected", on the way up; it appears, it does not light
  var expY = Math.round((E.yT + E.H2 + E.yM - 24) / 2) - 15;
  G.stage.insertAdjacentHTML("beforeend", G.BOX("wl on", "", { x: E.xF + 26, y: expY + 34 }, "nobody pulled in"));
  var nobody = G.stage.lastElementChild;
  // the ring that pulses around the pill on "conditional edge" (see-through inside)
  G.stage.insertAdjacentHTML("beforeend", '<div class="pulse" style="left:' + E.C4[0] + 'px;top:' + (E.yM - 24) + 'px;width:' +
    (E.C4[1] - E.C4[0]) + 'px;height:48px;opacity:0"></div>');
  var ring = G.stage.lastElementChild;

  // the routes: VERDICT -> the pill; the pill -> SEND A FOLLOW-UP (up); the pill -> REVIEW (down)
  var top = K.sv("svg", { "class": "wires", width: 1920, height: 1080, viewBox: "0 0 1920 1080" }, G.stage);
  var x0 = E.C3[1] + 3, segR = K.route(top, "M" + x0 + "," + E.yM + " L" + (E.C4[0] - 1) + "," + E.yM);
  var upR = K.route(top, "M" + E.xF + "," + (E.yM - 24) + " L" + E.xF + "," + (E.yT + E.H2 + 3));
  var dnR = K.route(top, "M" + E.xF + "," + (E.yM + 24) + " L" + E.xF + "," + (E.yB - E.H2 - 3));
  var RT = 9, t1 = K.token(top, RT), t1b = K.token(top, RT), t2 = K.token(top, RT), t2b = K.token(top, RT);
  var S0 = 11;                                                            // a token leaves VERDICT just clear of its edge

  // a token on a route: it appears at `a0`, sits at `s0` until `m0`, travels to the end by `m1` (eased), and is absorbed
  // over its last `fade` px (into the pill, or into the node it reaches)
  function ride(tok, rt, t, a0, m0, m1, s0, fade) {
    var s = s0 + (rt.len - s0) * K.eIO(K.prog(t, m0, m1 - m0));
    var a = t < a0 ? 0 : K.up(t, a0, 0.2) * (1 - K.prog(s, rt.len - fade, fade));
    K.place(tok, K.at(rt, s), a);
    return s;
  }

  function setT(t) {
    t = +t || 0;
    // VERDICT glows as each verdict leaves it
    K.lightBox(verdict, 0.55 * (K.win(t, T.emit1, T.go1 + 0.1, 0.25, 0.45) + K.win(t, T.emit2, T.go2 + 0.42, 0.25, 0.45)));

    // the first verdict: expected -> SEND A FOLLOW-UP
    var s1 = ride(t1, segR, t, T.emit1, T.go1, T.pill, S0, 12);
    var s1b = ride(t1b, upR, t, T.up1, T.up1, T.fu, 4, 14);
    ride(t2, segR, t, T.emit2, T.go2, T.down2 - 0.03, S0, 12);
    var s2b = ride(t2b, dnR, t, T.down2, T.down2, T.atGate, 4, 14);
    var e0 = edge[0], e1 = edge[1], e2 = edge[2];
    K.lightWire(e0, t < T.emit1 ? 0 : s1 / e0.len);                      // VERDICT -> the pill, drawn by the first token
    K.lightWire(e1, t < T.up1 ? 0 : (s1b - 3) / e1.len);                  // the EXPECTED way up
    K.lightWire(e2, t < T.down2 ? 0 : (s2b - 3) / e2.len);                // ANY OTHER VERDICT, down
    K.lightBox(pill, K.up(t, T.pill, 0.3));
    K.lightBox(expLab, K.up(t, T.pill + 0.07, 0.3));
    K.lightBox(othLab, K.up(t, T.down2 + 0.05, 0.3));
    K.lightBox(fu, K.up(t, T.fu, 0.35));
    nobody.style.opacity = K.f(K.up(t, T.nobody, 0.35), 3);

    // the second verdict reaches the gate, which stays lit
    K.lightBox(gate, K.up(t, T.gate, 0.3));

    // "conditional edge": the pill pulses once
    ring.style.opacity = K.f(K.win(t, T.pulse, T.pulse + 0.45, 0.3, 0.5), 3);
  }

  K.start({ id: "conditional-edge", len: LEN, T: T, setT: setT });
})();
