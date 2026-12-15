/* graph-v-geo.js: THE ONE LAYOUT of cost-alert-system's vertical (1080x1920) `graph`, shared by the stills
   (../../card-sources/charts/graph-vertical.html -> ../diagrams/graph-*.png) and the 2 animated pages beside this file
   (graph-parallel.html, conditional-edge.html), so the cuts graph.all -> graph-parallel and conditional-edge ->
   graph.ticket land on the same pixels. The 16:9 set kept its stills and clips in step by copying graph.html's geometry
   block verbatim into ../../charts/graph-anim-base.js; this cut has ONE file instead, in the clips' own folder so a
   change to it re-renders them (cover_runs.py watches the page's folder). After an edit here, shoot the stills again.

   GRAPHV(H) builds the stage markup with the helpers it is given, H = { BOX, WIRE, DOT, HW, VW, ICO } (the stills pass
   graph-parts.js's, the clips graph-anim-base-v.js's twin helpers) and returns { html, geo }. Every keyed part carries
   the 16:9 page's key, so the states table and the clips' moves carry over unchanged.

   THE GRAPH, TOP TO BOTTOM (the content of graph.html, re-composed for a tall frame; RESEARCH.md section 2 and 6):
     above the frame, left: its name, Amazon Bedrock AgentCore Runtime (HOSTS AI AGENTS); right: the room where
       graph-parallel draws the Lambda function (outside the frame, the layer 3 Lambda that starts the graph)
     the 3 answers come in (the wire enters from above) and fan out on 2 plain parallel edges to
     COST and CHANGE (agents, side by side, one line each: the name, then AGENT) -> they join into
     OWNER (agent) -> VERDICT (an AI model, no tools; stacked: its 3 choices appear on its right and the words
       STRUCTURED OUTPUT on its left in the `verdict` state, the 16:9 "under it" re-composed for the tall frame)
     -> the CONDITIONAL EDGE (a pill on the edge) -> expected (left) to SEND A FOLLOW-UP / any other verdict (right) to
     REVIEW (the human gate, gold) -> a fork: OPEN A TICKET (under it) or, when the reviewer says expected, the skip
     -> every way ends at SAVE A RECORD (bottom left)
     below the frame: the CHECKPOINTER's database, DynamoDB, its wire straight down from the gate past the ticket
   Numbers printed: 8 (the title), 3 (the 3 answers). Facts: RESEARCH.md; nothing is invented.

   PHONE RULES (../VERTICAL-BRIEF.md; the flows family's tiers, flows-v.css): words in sentence case 40px+, capitals
   34px+, nothing above y 120 or below y 1450, 72px side margins. GRAPHV.qa(root) checks them on what is visible. */
(function () {
  "use strict";
  window.GRAPHV = function (H) {
    var BOX = H.BOX, WIRE = H.WIRE, DOT = H.DOT, HW = H.HW, VW = H.VW, ICO = H.ICO;

    // ---- columns (x): the frame on the title's 72px margins, 2 columns inside, the spine between them ----
    var FX = [72, 1008];                     // the AgentCore Runtime frame's sides
    var CL = [96, 516], CR = [564, 984];     // the left and right columns
    var XC = 540;                            // the spine (the 3 answers, OWNER, VERDICT, the pill)
    var cl = (CL[0] + CL[1]) / 2, cr = (CR[0] + CR[1]) / 2;   // 306, 774
    var SP = [330, 750];                     // OWNER
    var VD = [390, 690];                     // VERDICT
    var PL = [305, 775];                     // the conditional edge's pill
    var xE = 460, xO = 620;                  // its 2 ways out: expected (left), any other verdict (right)
    var TK = [580, 920], xK = 750;           // OPEN A TICKET, and the fork above it
    var xDB = 950;                           // the checkpointer's wire, the gate -> DynamoDB, right of the ticket
    var xFR = 200;                           // SEND A FOLLOW-UP -> SAVE A RECORD (left, clear of the skip's label)
    var xS = 330;                            // where the skip comes down into SAVE A RECORD
    var DBX = [194, 984];                    // DynamoDB, under the frame
    var LS = [712, 988];                     // the verdict's 3 choices (right of it)
    var ST = [100, 366];                     // the words STRUCTURED OUTPUT (left of it)
    var LN = { x: 606, w: 402 };             // graph-parallel's Lambda function, in the band, right

    // ---- rows (y), top to bottom ----
    var BY = 230, BH = 136;                  // the band above the frame (the frame's name; the Lambda function)
    var F0 = BY + BH + 12;                   // the frame's top
    var yLab = F0 + 10;                      // "the 3 answers"
    var yJ1 = F0 + 64;                       // the fan-out
    var yL1 = yJ1 + 32, NH = 64;             // COST, CHANGE (an agent on one line)
    var yJ2 = yL1 + NH + 20;                 // the join
    var yL2 = yJ2 + 26;                      // OWNER
    var yL3 = yL2 + NH + 26, VH = 144;       // VERDICT
    var yP = yL3 + VH + 36, PH = 54;         // the pill
    var yL4 = yP + PH + 70, GH = 144;        // REVIEW; SEND A FOLLOW-UP is bottom-aligned with it (2 label rows above it)
    var CH = 104;                            // a plain-code node
    var yFU = yL4 + GH - CH, yB4 = yL4 + GH; // SEND A FOLLOW-UP's top; the 2 nodes' bottom
    var ySl = yB4 + 8;                       // "reviewer says expected"
    var yF = yB4 + 62;                       // the fork; the skip's horizontal
    var yL5 = yF + 28;                       // SAVE A RECORD, OPEN A TICKET
    var FB = yL5 + CH + 10;                  // the frame's bottom
    var yDB = FB + 16, DBH = 106;            // DynamoDB
    var R = 14;                              // the corner radius of a wire's elbow
    var yWe = BY + BH / 2;                   // the height the 3 answers come in at (graph-parallel: the Lambda's middle)

    function vh(x0, y0, x1, y1) {   // vertical from (x0,y0) to y1, a rounded corner, then horizontal to x1
      var sy = y1 > y0 ? 1 : -1, sx = x1 > x0 ? 1 : -1;
      return "M" + x0 + "," + y0 + " L" + x0 + "," + (y1 - sy * R) + " Q" + x0 + "," + y1 + " " + (x0 + sx * R) + "," + y1 + " L" + x1 + "," + y1;
    }
    function hv(x0, y0, x1, y1) {   // horizontal from (x0,y0) to x1, a rounded corner, then vertical to y1
      var sy = y1 > y0 ? 1 : -1, sx = x1 > x0 ? 1 : -1;
      return "M" + x0 + "," + y0 + " L" + (x1 - sx * R) + "," + y0 + " Q" + x1 + "," + y0 + " " + x1 + "," + (y0 + sy * R) + " L" + x1 + "," + y1;
    }
    function entryD(x0) {           // the 3 answers' wire: from x0 (above the frame) left to the spine, then down to the fan-out
      return "M" + x0 + "," + yWe + " L" + (XC + R) + "," + yWe + " Q" + XC + "," + yWe + " " + XC + "," + (yWe + R) + " L" + XC + "," + yJ1;
    }
    function who(icon, words) {
      return '<div class="who">' + ICO(icon, icon === "terminal" ? 34 : 30, "", 2) + '<span>' + words + '</span></div>';
    }
    var AGENT = who("star", "Agent"), CODE = who("terminal", "Plain code");

    var h = [], w = [];
    h.push('<div class="stage">');
    h.push('<div class="orb" style="width:640px;height:640px;background:var(--accent-cyan);opacity:.12;left:-320px;top:-320px"></div>');
    h.push('<div class="orb" style="width:560px;height:560px;background:var(--accent-gold);opacity:.05;left:520px;top:' + (yL4 - 200) + 'px"></div>');
    h.push('<div class="head"><h1>The graph in LangGraph: 8 nodes</h1><div class="divider"></div></div>');

    // ---- the frame: the whole graph runs on AgentCore Runtime; its name sits on its top-left corner ----
    h.push(BOX("zone", "host", { x: FX[0], y: F0, w: FX[1] - FX[0], h: FB - F0 }));
    h.push(BOX("hh hv", "host", { x: FX[0], y: BY + 2, w: 440 },
      '<span class="sn">Amazon Bedrock AgentCore Runtime</span><span class="sd">Hosts AI agents</span>'));

    // ---- wires ----
    // the 3 answers come in from outside the frame (above it, from the right edge of the content: where graph-parallel
    // draws the Lambda function, and shortens this wire to start at its left side) and fan out: COST and CHANGE at the
    // same time
    w.push(WIRE("entry", entryD(FX[1]), "nohead"));
    w.push(WIRE("entry", hv(XC, yJ1, cl, yL1 - 5)));
    w.push(WIRE("entry", hv(XC, yJ1, cr, yL1 - 5)));
    // COST and CHANGE join into OWNER (it runs after both)
    w.push(WIRE("join", vh(cl, yL1 + NH + 3, XC, yJ2), "nohead"));
    w.push(WIRE("join", vh(cr, yL1 + NH + 3, XC, yJ2), "nohead"));
    w.push(VW("join", XC, yJ2 - 3, yL2));
    w.push(VW("ov", XC, yL2 + NH, yL3));
    // the conditional edge: VERDICT -> the pill -> expected (left) / any other verdict (right)
    w.push(VW("edge", XC, yL3 + VH, yP));
    w.push(VW("edge", xE, yP + PH, yFU));
    w.push(VW("edge", xO, yP + PH, yL4));
    // every way ends at SAVE A RECORD: from the follow-up (top), the skip (top), from the ticket (its right side)
    w.push(VW("fr", xFR, yB4, yL5));
    w.push(WIRE("rt", "M" + xK + "," + (yB4 + 3) + " L" + xK + "," + yF, "nohead"));
    w.push(VW("rt", xK, yF - 3, yL5));
    w.push(WIRE("skip", hv(xK, yF, xS, yL5 - 5)));
    w.push(HW("tr", TK[0], CL[1], yL5 + CH / 2));
    // the checkpointer saves to DynamoDB, outside the runtime frame
    w.push(VW("db", xDB, yB4, yDB));
    // the verdict's choices hang on its right side (appear in `verdict`)
    w.push(WIRE("choices", "M" + (VD[1] + 2) + "," + (yL3 + VH / 2) + " L" + (LS[0] - 1) + "," + (yL3 + VH / 2), "nohead ap"));
    // junctions
    w.push(DOT("entry", XC, yJ1));
    w.push(DOT("join", XC, yJ2));
    w.push(DOT("rt skip", xK, yF));
    h.push('<svg class="wires" width="1080" height="1920" viewBox="0 0 1080 1920">' + w.join("") + '</svg>');

    // ---- labels on the wires (the 16:9 order: the answers, expected, any other verdict, the skip) ----
    h.push(BOX("wl", "entry", { x: XC + 20, y: yLab }, 'the <span class="mono">3</span> answers'));
    h.push(BOX("wl", "edge", { x: xE - 16 - 300, y: yP + PH + 8, w: 300 }, "expected", "text-align:right"));
    h.push(BOX("wl", "edge", { x: xO + 16, y: yP + PH + 8 }, "any other verdict"));
    h.push(BOX("wl", "skip", { x: xK - 18 - 460, y: ySl, w: 460 }, "reviewer says expected", "text-align:right"));

    // ---- the 8 nodes ----
    h.push(BOX("node gn ai row", "agents", { x: CL[0], y: yL1, w: CL[1] - CL[0], h: NH }, '<div class="nm">Cost</div>' + AGENT));
    h.push(BOX("node gn ai row", "agents", { x: CR[0], y: yL1, w: CR[1] - CR[0], h: NH }, '<div class="nm">Change</div>' + AGENT));
    h.push(BOX("node gn ai row", "owner", { x: SP[0], y: yL2, w: SP[1] - SP[0], h: NH }, '<div class="nm">Owner</div>' + AGENT));
    h.push(BOX("node gn ai", "verdict", { x: VD[0], y: yL3, w: VD[1] - VD[0], h: VH },
      '<div class="nm">Verdict</div>' + who("star", "AI model,<br>no tools")));
    h.push(BOX("node gn pc", "followup", { x: CL[0], y: yFU, w: CL[1] - CL[0], h: CH }, '<div class="nm">Send a follow-up</div>' + CODE));
    h.push(BOX("node gn gate", "gate", { x: CR[0], y: yL4, w: CR[1] - CR[0], h: GH },
      '<div class="nm ic">' + ICO("person", 36, "", 2.1) + 'Review</div><div class="gsub">The human gate</div>' +
      '<div class="who">The FinOps team</div>'));
    h.push(BOX("node gn pc", "ticket", { x: TK[0], y: yL5, w: TK[1] - TK[0], h: CH }, '<div class="nm">Open a ticket</div>' + CODE));
    h.push(BOX("node gn pc", "record", { x: CL[0], y: yL5, w: CL[1] - CL[0], h: CH }, '<div class="nm">Save a record</div>' + CODE));

    // ---- the conditional edge: a pill on the edge, not a node ----
    h.push(BOX("node cedge", "edge", { x: PL[0], y: yP, w: PL[1] - PL[0], h: PH }, "Conditional edge"));

    // ---- the verdict's 3 choices (right) and the words STRUCTURED OUTPUT (left): appear in `verdict` ----
    h.push(BOX("ddown ap", "choices", { x: LS[0], y: yL3, w: LS[1] - LS[0], h: VH },
      '<div class="opt">expected</div><div class="opt">unexpected</div><div class="opt">unclear</div>'));
    h.push(BOX("solab ap", "choices", { x: ST[0], y: yL3 - 12, w: ST[1] - ST[0] }, "Structured output:"));
    h.push(BOX("sotxt ap", "choices", { x: ST[0], y: yL3 + 70, w: ST[1] - ST[0] }, "a fixed format code can use"));

    // ---- the checkpointer's database, under the gate, outside the frame ----
    h.push(BOX("node svc row", "db", { x: DBX[0], y: yDB, w: DBX[1] - DBX[0], h: DBH },
      ICO("db", 48, "", 1.9) + '<div class="tx"><div class="eb">Checkpointer</div>' +
      '<div class="dbl"><span class="sn">DynamoDB</span><span class="sd">An Amazon database</span></div></div>'));
    h.push('</div>');

    return {
      html: h.join(""),
      geo: { FX: FX, CL: CL, CR: CR, XC: XC, cl: cl, cr: cr, SP: SP, VD: VD, PL: PL, xE: xE, xO: xO, TK: TK, xK: xK, xDB: xDB,
             xFR: xFR, xS: xS, DBX: DBX, LS: LS, ST: ST, BY: BY, BH: BH, F0: F0, yLab: yLab, yJ1: yJ1, yL1: yL1, NH: NH, yJ2: yJ2,
             yL2: yL2, yL3: yL3, VH: VH, yP: yP, PH: PH, yL4: yL4, GH: GH, CH: CH, yFU: yFU, yB4: yB4, ySl: ySl, yF: yF,
             yL5: yL5, FB: FB, yDB: yDB, DBH: DBH, R: R, yWe: yWe,
             LN: { x: LN.x, y: BY, w: LN.w, h: BH }, vh: vh, hv: hv, entryD: entryD }
    };
  };

  /* GRAPHV.qa(root, alpha): the phone tiers on the text that is visible inside `root` (a 1080x1920 frame). A text whose
     letters are capitals (text-transform uppercase, or written in capitals) may be 34px; any other words 40px. Nothing
     above y 120 or below y 1450, nothing within 60px of the sides. `alpha(el)` (optional) says how visible a text is;
     a text under 0.15 is skipped (the clips' twins). Returns the list of problems. */
  window.GRAPHV.qa = function (root, alpha) {
    var R = root.getBoundingClientRect(), errs = [];
    var tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), n;
    while ((n = tw.nextNode())) {
      var t = n.textContent.trim();
      if (!t) continue;
      var el = n.parentElement, cs = getComputedStyle(el);
      var vis = true;
      for (var e = el; e && e !== root.parentElement; e = e.parentElement) {
        var c = getComputedStyle(e);
        if (c.visibility === "hidden" || c.display === "none") { vis = false; break; }
      }
      if (!vis || (alpha && alpha(el) < 0.15)) continue;
      var fs = parseFloat(cs.fontSize);
      var caps = cs.textTransform === "uppercase" || t === t.toUpperCase();
      var floor = caps ? 34 : 40;
      if (fs < floor - 0.01) errs.push('"' + t + '" is ' + fs + "px, under the " + floor + "px floor (" + (caps ? "capitals" : "words") + ")");
      var rg = document.createRange(), lh = parseFloat(cs.lineHeight);
      rg.selectNodeContents(n);
      Array.prototype.forEach.call(rg.getClientRects(), function (q) {
        if (q.width < 0.5 || q.height < 0.5) return;
        // the top is checked on the LINE box (the letters; a face's ascent area above it is empty), the bottom on the
        // full text box, as the kit does
        var top = isNaN(lh) ? q.top : q.top + (q.height - lh) / 2;
        if (top < R.top + 120 - 0.5 || q.bottom > R.top + 1450 || q.left < R.left + 60 || q.right > R.right - 60)
          errs.push('"' + t + '" is outside the phone-safe area (y 120 to 1450, 60px sides): ' +
            Math.round(q.left - R.left) + "," + Math.round(q.top - R.top) + " to " + Math.round(q.right - R.left) + "," + Math.round(q.bottom - R.top));
      });
    }
    return errs;
  };
})();
