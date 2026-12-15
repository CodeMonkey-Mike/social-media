/* graph-anim-base.js: the `graph` chart's layout for the 2 animated charts that are "Animated version of `graph` (same
   layout)" (SCRIPT.md CARDS): graph-parallel and conditional-edge. Loaded after graph-anim-parts.js (ICO) and graph-anim.js.

   THE GEOMETRY BLOCK BELOW IS graph.html's (../card-sources/charts/graph.html), COPIED VERBATIM: the same constants, the
   same markup, the same order. Only its last 2 statements differ (it fills this page's frame instead of a <template>, and
   there is no buildChart). Keep the two in step: an edit to the still's geometry is copied here, or the clips stop landing
   on the stills.

   The one difference is the helpers it calls: BOX / WIRE / DOT (and HW / VW, which call WIRE) are redefined here so that
   every KEYED part is written twice, a resting twin and a lit twin (the stills' .on class) stacked on it, sharing one
   data-own id (graph-anim.js, "lighting by twins"). GRAPH() returns the geometry and the twins grouped by key, each group
   in document order:
     boxes.host   = [the frame, its header]          boxes.entry = [the label "the 3 answers"]
     boxes.agents = [COST, CHANGE]                   boxes.edge  = [the label "expected", the label "any other verdict", the pill]
     boxes.verdict, owner, followup, gate, ticket, record, db = [that node]
     wires.entry  = [the answers' wire, the edge up to COST, the edge down to CHANGE]
     wires.edge   = [VERDICT -> the pill, the pill up to SEND A FOLLOW-UP, the pill down to REVIEW]
     dots.entry   = [the fan-out]                    dots.join = [the join]   dots.rt / dots.skip = [the fork after REVIEW] */
(function () {
  "use strict";
  window.GRAPH = function () {
    var frame = K.frame();

    // ---- the twin helpers (the stills' BOX / WIRE / DOT / HW / VW, writing a resting and a lit twin per keyed part) ----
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

    // ======== graph.html's geometry block, VERBATIM (from "the geometry" to the database) ========
    // ---- the geometry (explicit px; nothing is measured from text) ----
    var NH = 128, H2 = NH / 2;
    var yT = 304, yM = 534, yB = 772;              // lanes: the expected way, the main line, the review way
    var P = 84;                                      // the agent pair: COST at yM - P, CHANGE at yM + P
    var xIn = 64, xSp = 322;                         // the 3 answers come in from outside the frame; the fan-out spine
    var C1 = [358, 568], xJ = 604;                   // COST + CHANGE; where they join
    var C2 = [640, 836], C3 = [884, 1088];           // OWNER; VERDICT
    var C4 = [1172, 1452], xF = 1222;                // SEND A FOLLOW-UP / the conditional edge / REVIEW; its 2 ways out leave at xF
    var xR = 1494, C5 = [1534, 1770], xRin = 1724;   // the fork after REVIEW; SAVE A RECORD / OPEN A TICKET; RECORD's top + bottom inputs
    var GH = NH + 18;                                 // the gate is 18px taller (downward): room for INTERRUPT on its top border
    var FR = { x0: 120, x1: 1800, y0: 196, y1: yB - H2 + GH + 26 };   // the AgentCore Runtime frame
    var cx3 = (C3[0] + C3[1]) / 2, cx4 = (C4[0] + C4[1]) / 2;
    var R = 14;                                      // the corner radius of a wire's elbow

    function vh(x0, y0, x1, y1) {   // vertical from (x0,y0) to y1, a rounded corner, then horizontal to x1
      var sy = y1 > y0 ? 1 : -1, sx = x1 > x0 ? 1 : -1;
      return "M" + x0 + "," + y0 + " L" + x0 + "," + (y1 - sy * R) + " Q" + x0 + "," + y1 + " " + (x0 + sx * R) + "," + y1 + " L" + x1 + "," + y1;
    }
    function hv(x0, y0, x1, y1) {   // horizontal from (x0,y0) to x1, a rounded corner, then vertical to y1
      var sy = y1 > y0 ? 1 : -1, sx = x1 > x0 ? 1 : -1;
      return "M" + x0 + "," + y0 + " L" + (x1 - sx * R) + "," + y0 + " Q" + x1 + "," + y0 + " " + x1 + "," + (y0 + sy * R) + " L" + x1 + "," + y1;
    }
    function who(icon, words) {
      return '<div class="who">' + ICO(icon, icon === "terminal" ? 25 : 22, "", 2) + '<span>' + words + '</span></div>';
    }
    var AGENT = who("star", "Agent"), CODE = who("terminal", "Plain code");

    var h = [], w = [];
    h.push('<div class="stage">');
    h.push('<div class="orb" style="width:640px;height:640px;background:var(--accent-cyan);opacity:.12;left:-300px;top:-320px"></div>');
    h.push('<div class="orb" style="width:600px;height:600px;background:var(--accent-gold);opacity:.05;left:1440px;top:760px"></div>');
    h.push('<div class="head"><h1>The graph in LangGraph: 8 nodes</h1><div class="divider"></div></div>');

    // ---- the frame: the whole graph runs on AgentCore Runtime ----
    h.push(BOX("zone", "host", { x: FR.x0, y: FR.y0, w: FR.x1 - FR.x0, h: FR.y1 - FR.y0 }));
    h.push(BOX("hh", "host", { x: FR.x0 + 30, y: FR.y0 + 18 },
      '<span class="sn">Amazon Bedrock AgentCore Runtime</span><span class="sd">Hosts AI agents</span>'));

    // ---- wires ----
    // the 3 answers come in (from the Lambda function, outside the frame) and fan out: COST and CHANGE at the same time
    w.push(WIRE("entry", "M" + xIn + "," + yM + " L" + xSp + "," + yM, "nohead"));
    w.push(WIRE("entry", vh(xSp, yM, C1[0] - 5, yM - P)));
    w.push(WIRE("entry", vh(xSp, yM, C1[0] - 5, yM + P)));
    // COST and CHANGE join into OWNER (it runs after both)
    w.push(WIRE("join", hv(C1[1] + 3, yM - P, xJ, yM), "nohead"));
    w.push(WIRE("join", hv(C1[1] + 3, yM + P, xJ, yM), "nohead"));
    w.push(HW("join", xJ - 3, C2[0], yM));
    w.push(HW("ov", C2[1], C3[0], yM));
    // the conditional edge: VERDICT -> the pill -> expected (up) / anything else (down)
    w.push(HW("edge", C3[1], C4[0], yM));
    w.push(VW("edge", xF, yM - 24, yT + H2));
    w.push(VW("edge", xF, yM + 24, yB - H2));
    // every way ends at SAVE A RECORD: from the follow-up (top), around the ticket (left), from the ticket (bottom)
    w.push(WIRE("fr", hv(C4[1] + 3, yT, xRin, yM - H2 - 5)));
    w.push(WIRE("rt", "M" + (C4[1] + 3) + "," + yB + " L" + xR + "," + yB, "nohead"));
    w.push(HW("rt", xR - 3, C5[0], yB));
    w.push(WIRE("skip", vh(xR, yB, C5[0] - 5, yM)));
    w.push(VW("tr", xRin, yB - H2, yM + H2));
    // the checkpointer saves to DynamoDB, outside the runtime frame
    var dbY = FR.y1 + 38, dbW = 384, dbH = 112;
    w.push(VW("db", cx4, yB - H2 + GH, dbY));
    // the verdict's choices hang under it (appear in `verdict`)
    var ddY = yM + H2 + 26, ddH = 124;
    w.push(WIRE("choices", "M" + cx3 + "," + (yM + H2 + 2) + " L" + cx3 + "," + (ddY - 1), "nohead ap"));
    // junctions
    w.push(DOT("entry", xSp, yM));
    w.push(DOT("join", xJ, yM));
    w.push(DOT("rt skip", xR, yB));
    h.push('<svg class="wires" width="1920" height="1080" viewBox="0 0 1920 1080">' + w.join("") + '</svg>');

    // ---- labels on the wires ----
    h.push(BOX("wl", "entry", { x: FR.x0 + 22, y: yM - 46 }, 'the <span class="mono">3</span> answers'));
    h.push(BOX("wl", "edge", { x: xF + 26, y: Math.round((yT + H2 + yM - 24) / 2) - 15 }, "expected"));
    h.push(BOX("wl", "edge", { x: xF + 26, y: Math.round((yM + 24 + yB - H2) / 2) - 15 }, "any other verdict"));
    h.push(BOX("wl", "skip", { x: xR + 16, y: Math.round((yM + H2 + yB - H2) / 2) - 29 }, "reviewer says<br>expected"));

    // ---- the 8 nodes ----
    function node(cls, k, x0, x1, yc, inner) { h.push(BOX("node gn " + cls, k, { x: x0, y: yc - H2, w: x1 - x0, h: NH }, inner)); }
    node("ai", "agents", C1[0], C1[1], yM - P, '<div class="nm">Cost</div>' + AGENT);
    node("ai", "agents", C1[0], C1[1], yM + P, '<div class="nm">Change</div>' + AGENT);
    node("ai", "owner", C2[0], C2[1], yM, '<div class="nm">Owner</div>' + AGENT);
    node("ai", "verdict", C3[0], C3[1], yM, '<div class="nm">Verdict</div>' + who("star", "AI model,<br>no tools"));
    node("pc", "followup", C4[0], C4[1], yT, '<div class="nm">Send a<br>follow-up</div>' + CODE);
    h.push(BOX("node gn gate", "gate", { x: C4[0], y: yB - H2, w: C4[1] - C4[0], h: GH },
      '<div class="nm ic">' + ICO("person", 27, "", 2.1) + 'Review</div><div class="gsub">The human gate</div>' +
      '<div class="who">The FinOps team</div>' +
      '<div class="tab itab ap" data-k="interrupt">Interrupt</div>'));
    node("pc", "ticket", C5[0], C5[1], yB, '<div class="nm">Open a<br>ticket</div>' + CODE);
    node("pc", "record", C5[0], C5[1], yM, '<div class="nm">Save a<br>record</div>' + CODE);

    // ---- the conditional edge: a pill on the edge, not a node ----
    h.push(BOX("node cedge", "edge", { x: C4[0], y: yM - 24, w: C4[1] - C4[0], h: 48 }, "Conditional edge"));

    // ---- the verdict's 3 choices and the words STRUCTURED OUTPUT (appear in `verdict`) ----
    h.push(BOX("ddown ap", "choices", { x: cx3 - 104, y: ddY, w: 208, h: ddH },
      '<div class="opt">expected</div><div class="opt">unexpected</div><div class="opt">unclear</div>'));
    h.push(BOX("solab ap", "choices", { x: cx3 - 170, y: ddY + ddH + 16, w: 340 }, "Structured output:"));
    h.push(BOX("sotxt ap", "choices", { x: cx3 - 170, y: ddY + ddH + 46, w: 340 }, "a fixed format code can use"));

    // ---- the checkpointer's database, under the gate, outside the frame ----
    h.push(BOX("node svc row", "db", { x: cx4 - dbW / 2, y: dbY, w: dbW, h: dbH },
      ICO("db", 46, "", 1.9) + '<div class="tx"><div class="eb">Checkpointer</div><div class="sn">DynamoDB</div>' +
      '<div class="sd">An Amazon database</div></div>'));
    h.push('</div>');
    // ======== end of the verbatim block (graph.html then fills a <template> and calls buildChart) ========
    frame.innerHTML = h.join("");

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
    out.geo = { NH: NH, H2: H2, yT: yT, yM: yM, yB: yB, P: P, xIn: xIn, xSp: xSp, C1: C1, xJ: xJ, C2: C2, C3: C3, C4: C4, xF: xF,
                xR: xR, C5: C5, xRin: xRin, GH: GH, FR: FR, cx3: cx3, cx4: cx4, R: R, vh: vh, hv: hv };
    out.BOX = BOX;
    return out;
  };
})();
