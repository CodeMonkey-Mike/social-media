/* graph-parallel.js: the animated chart `graph-parallel` (SCRIPT.md CARDS, kind animated-chart, CH6), "Animated version of
   `graph` (same layout)". The page is graph-parallel.html in this folder; the layout is graph-anim-base.js (graph.html's
   geometry, verbatim) with ONE change of this page's own, for the [SHOW] line's "The Lambda function starts the graph inside
   AgentCore Runtime" (visual-qa 2026-12-08): the Lambda function is drawn as a node LEFT of the runtime frame, so the frame's
   left edge moves from x 120 to x 290 (its header with it), the answers' wire leaves the Lambda node and runs into the
   frame, and "the 3 answers" sits over it, outside the frame. Every node of the graph stays where the stills have it. The
   end state is the still assets/diagrams/graph-agents.png plus that change (the still itself is unchanged).

   WINDOW: graph-parallel.brief.md, spine 287.92 to 297.58 = 9.66 s (290 frames at 30 fps). t = 0 is the window's in; every
   time below is its word's local start in the brief (Whisper medium):
     "The lambda@0.44 function@0.74 starts@1.20 the graph@1.78 there@2.06 and hands@2.78 over@3.08 its three@3.78
      answers.@4.02 Then@4.78 the first@5.20 two@5.44 agents@5.80 run@6.10 at@6.42 the same@6.78 time,@7.04 a cost@7.80
      agent@8.06 and a change@9.02 agent.@9.32"
   THE MOVES: the graph at rest. On "lambda" the Lambda function node and its wire fade in, left of the frame. On "starts the
   graph there" the Lambda node and the AgentCore Runtime frame light. On "hands over its three answers" 3 tokens leave the
   Lambda node along its wire, lighting it as they go (the lead token is the lit tip), cross into the frame, and are absorbed
   at the fan-out, which lights; "the 3 answers" appears over them, lit, on "three". On "Then" the Lambda node and the frame
   rest again. On
   "the first two agents" ONE token goes down each of the 2 plain parallel edges, lighting it, to COST and CHANGE; on "at the
   same time" both agents light together. Holds from 6.90 ("a cost agent and a change agent" read over the held state).
   Facts: RESEARCH.md section 2 ("What starts the graph": the layer 3 Lambda function hands its 3 answers to the graph; cost
   and change run at the same time on plain parallel edges, not Send), section 3 (Lambda: code that runs when called, the
   card's own words for it) and section 6 (the graph runs on AgentCore Runtime). */
(function () {
  "use strict";
  var LEN = 9.66;
  var T = {
    lam: 0.44,     // the Lambda function node and its wire fade in, on "lambda" (0.44)
    host: 1.20,    // the Lambda node and the runtime frame light, on "starts the graph there" (1.20 to 2.40) ...
    hands: 2.78,   // the 3 answers leave the Lambda node, on "hands over its three answers" (2.78 to 4.40) ...
    three: 3.78,   // ... "the 3 answers" appears over them, lit, on "three" (3.78) ...
    atJ: 4.25,     // ... and the train is absorbed at the fan-out, which lights
    hostOff: 4.78, // the Lambda node and the frame rest again, on "Then" (4.78)
    split: 5.20,   // one token down each parallel edge, on "the first two agents" (5.20 to 6.10) ...
    atA: 6.20,     // ... reaching COST and CHANGE
    agents: 6.42,  // COST and CHANGE light together, on "at the same time" (6.42 to 7.30)
    end: 6.90      // held from here
  };

  K.fonts();
  var G = GRAPH(), E = G.geo;
  var entry = G.wires.entry, host = G.boxes.host, label = G.boxes.entry[0], fan = G.dots.entry[0], agents = G.boxes.agents;

  /* ---- this page's one layout change: the Lambda function, left of the runtime frame ---- */
  var FX = 290;                                         // the frame's left edge (the stills: 120)
  var LN = { x: 26, y: 580, w: 250, h: 116 };          // the Lambda function node
  var WX = LN.x + LN.w / 2;                             // its wire leaves the node's top, at its centre
  function both(p, fn) { fn(p.r); fn(p.l); }
  both(host[0], function (e) { e.style.left = FX + "px"; e.style.width = (E.FR.x1 - FX) + "px"; });
  both(host[1], function (e) { e.style.left = (FX + 30) + "px"; });
  both(label, function (e) { e.style.left = "118px"; e.style.top = (E.yM - 56) + "px"; });   // over the wire, outside the frame,
                                                                              // 17 px clear of the passing tokens
  var wireD = "M" + WX + "," + (LN.y - 3) + " L" + WX + "," + (E.yM + E.R) + " Q" + WX + "," + E.yM + " " + (WX + E.R) + "," +
    E.yM + " L" + E.xSp + "," + E.yM;
  both(entry[0], function (e) { e.setAttribute("d", wireD); });
  entry[0].len = entry[0].r.getTotalLength();
  G.stage.insertAdjacentHTML("beforeend", G.BOX("node svc", "lambda", LN,
    '<div class="sn">Lambda function</div><div class="sd">Code that runs when called</div>'));
  var lamEls = G.stage.querySelectorAll('[data-k="lambda"]');
  var lam = { r: lamEls[0], l: lamEls[1], xfade: false };

  /* ---- the tokens: the 3 answers along the Lambda wire, then one token down each parallel edge ---- */
  var top = K.sv("svg", { "class": "wires", width: 1920, height: 1080, viewBox: "0 0 1920 1080" }, G.stage);
  var inR = { el: entry[0].r, len: entry[0].len };
  var brR = [entry[1], entry[2]].map(function (p) { return { el: p.r, len: p.len }; });
  var GAP = 22, N = 3, RT = 7.5;
  var train = [], i;
  for (i = 0; i < N; i++) train.push(K.token(top, RT));
  var pair = brR.map(function () { return K.token(top, RT); });

  // a box that fades in (`a`) and lights (`w`)
  function lightIn(p, w, a) {
    K.lightBox(p, w);
    if (a < 0.999) [p.r, p.l].forEach(function (e) {
      var o = e.style.opacity === "" ? 1 : +e.style.opacity;
      e.style.opacity = K.f(o * K.clamp(a, 0, 1), 3);
    });
  }

  function setT(t) {
    t = +t || 0;
    // the Lambda function (fades in, lights while it starts the graph and hands over the answers) and the runtime frame
    var appear = K.up(t, T.lam, 0.35), hw = K.win(t, T.host, T.hostOff, 0.45, 0.6);
    lightIn(lam, hw, appear);
    host.forEach(function (p) { K.lightBox(p, hw); });

    // the 3 answers: the lead token is the lit tip of the Lambda wire; each is absorbed at the fan-out
    var lead = (inR.len + GAP * (N - 1) + 1) * K.eIO(K.prog(t, T.hands, T.atJ - T.hands));
    train.forEach(function (tok, k) {
      var s = lead - GAP * k;
      var a = (t < T.hands ? 0 : 1) * K.prog(s, 0, 8) * (1 - K.prog(s, inR.len - 14, 14));
      K.place(tok, K.at(inR, s), a);
    });
    K.lightWire(entry[0], t < T.hands ? 0 : lead / inR.len);
    if (appear < 0.999 && t < T.hands) entry[0].r.style.opacity = K.f(appear, 3);  // the wire fades in with its node
    lightIn(label, 1, K.up(t, T.three, 0.35));                                    // appears (lit) on "three"
    K.lightDot(fan, K.up(t, T.atJ - 0.05, 0.25));

    // one token down each parallel edge, lighting it, absorbed at its agent
    brR.forEach(function (rt, k) {
      var s = rt.len * K.eIO(K.prog(t, T.split, T.atA - T.split));
      var a = (t < T.split ? 0 : K.up(t, T.split, 0.15)) * (1 - K.prog(s, rt.len - 14, 14));
      K.place(pair[k], K.at(rt, s), a);
      K.lightWire(entry[1 + k], t < T.split ? 0 : s / rt.len);
    });

    // COST and CHANGE light together
    var aw = K.up(t, T.agents, 0.4);
    agents.forEach(function (p) { K.lightBox(p, aw); });
  }

  K.start({ id: "graph-parallel", len: LEN, T: T, setT: setT });
})();
