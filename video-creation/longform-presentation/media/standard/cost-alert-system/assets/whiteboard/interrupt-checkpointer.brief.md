# Whiteboard beat `interrupt-checkpointer` (cost-alert-system)

- Video: scripted longform-presentation STANDARD video, AI Engineering Simplified channel. The beat is a full-frame COVER (Mike's webcam is hidden during covers), so the canvas is the FULL frame **1920x1080** (script.md: "a whiteboard beat ... renders it at 1920x1080 to assets/whiteboard/<id>.mp4").
- Window on the FINAL spine (`spine/cost-alert-system EDIT.enhanced.mp4`): in **443.34s**, out **460.06s**, 16.72s = **502 frames** at 30 fps.
- Pen: **neon-ink** (dark video, black + gold, no fills, glow).
- Comp id: **`CostAlertInterruptCheckpointer`** in `C:/Users/mnede/Documents/Claude/remotion/src/whiteboard/beats/CostAlertInterruptCheckpointer.tsx`, registered in Root.tsx at 1920x1080. New kit objects go in a domain file (e.g. `C:/Users/mnede/Documents/Claude/remotion/src/whiteboard/agents.tsx`, shared by this video's 3 beats: agent-loop, interrupt-checkpointer, eval-score; reuse what an earlier beat of this video already added).
- Fact source: `RESEARCH.md` in this folder. The example (a shared dev account, made-up alerts) is made up by design. Never name a real company/employer; never write "Backstage" (it is "the internal portal"). No em dashes on screen. Labels 1 to 4 words.
- QA stills: `assets/whiteboard/_qa/interrupt-checkpointer/`. CUES table: `assets/whiteboard/interrupt-checkpointer.cues.md`.

## The scene
A small graph of rough boxes with a glowing token moving node to node; it reaches the GATE box and stops: a pause sign (two bars) is drawn on the gate with the word INTERRUPT, on "interrupt, which pauses the graph until someone answers" (draw a small person with a question bubble beside it). Then "the checkpointer saves everything the graph has found so far": the notes/state from the nodes pour down an arrow into a database cylinder labelled CHECKPOINTER, then DYNAMODB written on it on "DynamoDB". On "nothing has to stay running": the graph boxes dim/go dashed (asleep, a small zzz or a power-off mark) while the database stays lit. Payoff held ~1 s.

## Out of bounds
No numbers. 'a port of Langraph' is a mishear of 'a part of LangGraph'.

## The words in the window (LOCAL seconds, 0 = in; Whisper medium, may be slightly off; hang each draw on the word that names it, never before)
-   0.26s  In
-   0.52s  Langraph,
-   1.30s  a
-   1.46s  gate
-   1.58s  is
-   1.78s  built
-   2.04s  with
-   2.26s  an
-   2.52s  interrupt,
-   3.10s  which
-   3.32s  pauses
-   3.66s  the
-   3.98s  graph
-   4.16s  until
-   4.46s  somebody
-   4.88s  answers.
-   5.66s  While
-   5.82s  the
-   5.98s  graph
-   6.22s  is
-   6.52s  paused,
-   7.14s  a
-   7.26s  port
-   7.42s  of
-   7.58s  Langraph
-   8.08s  called
-   8.32s  the
-   8.60s  check
-   8.80s  pointer
-   9.08s  saves
-   9.44s  everything
-   9.84s  the
-  10.16s  graph
-  10.34s  has
-  10.58s  found
-  10.94s  so
-  11.42s  far.
-  12.08s  That
-  12.32s  goes
-  12.62s  into
-  12.92s  DynamoDB,
-  13.90s  one
-  14.08s  of
-  14.22s  Amazon's
-  14.84s  databases,
-  15.50s  so
-  15.64s  nothing
-  15.86s  has
-  16.10s  to
-  16.30s  stay
-  16.44s  running.
