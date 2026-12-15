# Whiteboard beat `agent-loop` (cost-alert-system)

- Video: scripted longform-presentation STANDARD video, AI Engineering Simplified channel. The beat is a full-frame COVER (Mike's webcam is hidden during covers), so the canvas is the FULL frame **1920x1080** (script.md: "a whiteboard beat ... renders it at 1920x1080 to assets/whiteboard/<id>.mp4").
- Window on the FINAL spine (`spine/cost-alert-system EDIT.enhanced.mp4`): in **245.32s**, out **266.82s**, 21.50s = **645 frames** at 30 fps.
- Pen: **neon-ink** (dark video, black + gold, no fills, glow).
- Comp id: **`CostAlertAgentLoop`** in `C:/Users/mnede/Documents/Claude/remotion/src/whiteboard/beats/CostAlertAgentLoop.tsx`, registered in Root.tsx at 1920x1080. New kit objects go in a domain file (e.g. `C:/Users/mnede/Documents/Claude/remotion/src/whiteboard/agents.tsx`, shared by this video's 3 beats: agent-loop, interrupt-checkpointer, eval-score; reuse what an earlier beat of this video already added).
- Fact source: `RESEARCH.md` in this folder. The example (a shared dev account, made-up alerts) is made up by design. Never name a real company/employer; never write "Backstage" (it is "the internal portal"). No em dashes on screen. Labels 1 to 4 words.
- QA stills: `assets/whiteboard/_qa/agent-loop/`. CUES table: `assets/whiteboard/agent-loop.cues.md`.

## The scene
An AI model (a simple brain/chip glyph labelled MODEL) sends an arrow to a TOOL (a query: a little magnifier over a table), the RESULT comes back, and the model draws its NEXT STEP arrow: the loop closes and goes round once more, on "running in a loop", "calls a tool", "reads the result", "chooses its own next step". Then, on "LangGraph... as a graph", the loop's steps redraw as boxes (NODE) joined by arrows (EDGE), 3 or 4 boxes, one edge forking, on "each step is a node" and "the edges between the nodes decide what runs next". Payoff: the small graph, finished, held ~1 s.

## Out of bounds
No vendor logos. No numbers. 'AR model' in the transcript is a mishear of 'AI model'.

## The words in the window (LOCAL seconds, 0 = in; Whisper medium, may be slightly off; hang each draw on the word that names it, never before)
-   0.00s  So
-   0.38s  in
-   0.64s  layer
-   0.90s  four,
-   1.48s  I'd
-   1.90s  bring
-   2.10s  in
-   2.34s  the
-   2.54s  agents.
-   3.32s  An
-   3.56s  agent
-   3.72s  is
-   3.98s  an
-   4.12s  AR
-   4.36s  model
-   4.78s  running
-   5.10s  in
-   5.38s  a
-   5.50s  loop.
-   6.18s  It
-   6.38s  calls
-   6.68s  a
-   6.92s  tool,
-   7.40s  like
-   7.62s  a
-   7.84s  query,
-   8.38s  reads
-   8.62s  the
-   8.84s  result,
-   9.54s  and
-   9.76s  chooses
-  10.12s  its
-  10.48s  own
-  10.74s  next
-  11.08s  step.
-  11.78s  I'd
-  12.10s  run
-  12.24s  the
-  12.48s  agents
-  12.68s  in
-  12.94s  LangGraph,
-  13.66s  a
-  13.82s  Python
-  14.22s  library
-  14.74s  for
-  14.98s  Bella
-  15.26s  to
-  15.46s  work
-  15.74s  for,
-  16.04s  as
-  16.30s  a
-  16.50s  graph.
-  17.02s  Each
-  17.36s  step
-  17.64s  is
-  17.88s  a
-  18.04s  node,
-  18.50s  and
-  18.68s  the
-  18.86s  edges
-  19.14s  between
-  19.68s  the
-  19.92s  nodes
-  20.12s  decide
-  20.58s  what
-  20.80s  runs
-  21.06s  next.
