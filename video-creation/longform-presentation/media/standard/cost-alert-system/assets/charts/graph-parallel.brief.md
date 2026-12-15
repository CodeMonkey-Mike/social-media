# Animated chart `graph-parallel` (cost-alert-system)

- Kind: `animated-chart` (SCRIPT.md CARDS row `graph-parallel` = what it shows; its `[SHOW]` line = the beats). Base layout: the `graph` still you built (`assets/diagrams/graph-*.png`): reuse that exact layout and style so it matches the stills around it.
- Window on the final spine: in **287.92s**, out **297.58s** = 9.66s = **290 frames** at 30 fps. Full frame 1920x1080.
- Deliver a TIME-DRIVEN page `assets/charts/graph-parallel.html` (+ its own js/css if needed): `window.setT(t)` sets the whole picture as a pure function of t (seconds, 0 = the window's in), no CSS transitions/animations/rAF (`html_clip.py` refuses those). Rules: `video-creation/longform-presentation/skills/card-overlays/card-overlays.md` kind `clip`, and the exemplar `video-creation/longform-presentation/media/standard/additional-nodes/assets/charts/crash.html` + `anim.js`/`anim.css`.
- Each element appears / moves ON the word that names it (local seconds below), never before. Starts on the base layout dimmed or empty (your call), ends on the finished state held >= 1 s. Motion = things travelling along arrows (dots, a token, an email), nodes lighting, a meter filling; keep labels static once drawn.
- QA stills at a handful of t values into `assets/charts/_qa/graph-parallel-tNN.NN.png`; open them. You may render a check clip with `python video-creation/longform-presentation/skills/card-overlays/html_clip.py "assets/charts/graph-parallel.html" --frames 290 --out "overlays/graph-parallel.mp4" --size 1920x1080`.
- Facts: RESEARCH.md; made-up example; never a real company, never "Backstage"; no em dashes.

## Words in the window (LOCAL seconds; Whisper medium, slightly off at times)
-   0.20s  The
-   0.44s  lambda
-   0.74s  function
-   1.20s  starts
-   1.54s  the
-   1.78s  graph
-   2.06s  there
-   2.44s  and
-   2.78s  hands
-   3.08s  over
-   3.52s  its
-   3.78s  three
-   4.02s  answers.
-   4.78s  Then
-   4.98s  the
-   5.20s  first
-   5.44s  two
-   5.80s  agents
-   6.10s  run
-   6.42s  at
-   6.60s  the
-   6.78s  same
-   7.04s  time,
-   7.54s  a
-   7.80s  cost
-   8.06s  agent
-   8.46s  and
-   8.80s  a
-   9.02s  change
-   9.32s  agent.
