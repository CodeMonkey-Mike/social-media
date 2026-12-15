# agent-loop cues (cost-alert-system): the loop, then the same drawing as a graph

_Written by the `whiteboard-builder` agent, 2026-12-08. The storyboard of the comp `CostAlertAgentLoop`
(`C:/Users/mnede/Documents/Claude/remotion/src/whiteboard/beats/CostAlertAgentLoop.tsx`, the `CUES` table). Brief:
`assets/whiteboard/agent-loop.brief.md`._

- **Window:** spine 245.32 to 266.82 s = 21.50 s = **645 frames** at 30 fps (round(266.82 x 30) - round(245.32 x 30),
  the way `cover_runs.py` counts). LOCAL 0 = the window's first frame, spine 245.333.
- **Pen:** neon-ink. **Canvas:** 1920x1080, a full-frame cover. No audio.
- **Hold:** the drawing is finished at local 20.61 (frame 619): the token is at rest in the gold box. That is 0.89 s
  before the window ends (21.50). Frames 620 and 644 are pixel-identical. The next card of the same cover run
  (`graph.all`) enters over the beat's held last frame, so nothing fades inside the window. The window closes 0.22 s
  after his last word ("next." ends 21.28), so the fork hangs on the clause's verb ("decide").
- **Camera:** one move. The loop (scene 1) is drawn in the middle of the frame; from 11.74 to 12.80, under "I'd run the
  agents in", the whole board slides 300 px left to the final layout, and LANGGRAPH types into the room it made. A
  translation only: nothing that holds text is ever scaled.
- **On screen, words only:** AGENTS · AI (in the chip) · MODEL · TOOL · RESULT · NEXT STEP · LANGGRAPH · A PYTHON LIBRARY ·
  NODE (twice) · EDGE. No number (the four tiles are the "layer four" he says, drawn, not written), no vendor logo
  (LangGraph is typed as a word), no company, no portal name.

## The cues

`ends` = when that event has finished drawing or landing (local s). `brief s` = the word's start in the brief's list
(the words JSON), for mapping; the cue uses the measured onset.

### Scene 1: an agent is an AI model running in a loop

| # | local s | spine s | word | brief s | what draws | ends |
|---|---|---|---|---|---|---|
| 1 | 0.10 | 245.43 | (the first frames; "So" starts at 0.24) |  | Four small layer tiles draw left to right (the four layers; no numeral), so the cover never opens on a black frame | 0.63 |
| 2 | 0.98 | 246.31 | "four," | 0.90 | The fourth tile lights gold, a smaller tile inside it | 1.36 |
| 3 | 2.38 | 247.71 | "agents." | 2.54 | AGENTS types beside the lit tile (the heading: gold, label font) | 2.71 |
| 4 | 3.38 | 248.71 | "agent" | 3.56 | A gold stroke underlines AGENTS | 3.74 |
| 5 | 4.02 | 249.35 | "AI" (heard "AR") | 4.12 | The model draws: a chip (body, twelve pins, core), AI in its core | 4.62 |
| 6 | 4.30 | 249.63 | "model" | 4.36 | MODEL types under the chip | 4.48 |
| 7 | 4.62 | 249.95 | "running" | 4.78 | A dashed loop leaves the model's top, goes round and comes back to its foot (a small chevron at its end). It closes while he says "loop" (5.34 to 5.56) | 5.60 |
| 8 | 6.30 | 251.63 | "calls" | 6.38 | The loop's top arc is inked solid from the model, its arrowhead landing where the tool will stand; the dashes under it fade | 6.80 |
| 9 | 6.76 | 252.09 | "tool," | 6.92 | The tool draws: a table (frame, header rule, rows, columns); TOOL types under it at 6.90 | 7.36 |
| 10 | 7.74 | 253.07 | "query," | 7.84 | A magnifier draws over the table's corner (ring, handle, two lines in the glass): a query | 8.19 |
| 11 | 8.41 | 253.74 | "reads" | 8.38 | The bottom arc is inked from the tool back to the model, arrowhead at the model | 8.91 |
| 12 | 8.71 | 254.04 | "result," | 8.84 | RESULT types under the bottom arc; the model glows once as the arrow lands (9.01 to 9.63) | 8.94 |
| 13 | 9.69 | 255.02 | "chooses" | 9.76 | The model thinks: three gold ticks ray out of its corner and fade, the chip glows | 10.61 |
| 14 | 10.54 | 255.87 | "next" | 10.74 | NEXT types over the top arc; a gold token leaves the model on that arc (10.62) | 10.69 |
| 15 | 10.89 | 256.22 | "step." | 11.08 | STEP types; the token goes round once: into the tool at 11.24 (the magnifier glows), out along the bottom arc at 11.48, into the model at 12.10 (the chip glows) | 12.10 |
| slide | 11.74 | 257.07 | "I'd" (run the agents in) | 11.78 | THE SLIDE: the whole board, drawn centred until now, slides 300 px left to its final place and makes room on the right | 12.80 |

### Scene 2: the same drawing as a graph (LangGraph)

| # | local s | spine s | word | brief s | what draws | ends |
|---|---|---|---|---|---|---|
| 16 | 12.85 | 258.18 | "LangGraph," | 12.94 | LANGGRAPH types top right (the heading: gold, label font) | 13.21 |
| 17 | 13.74 | 259.07 | "Python" | 13.82 | A PYTHON LIBRARY types under it (grey) | 14.32 |
| 18 | 15.39 | 260.72 | "workflow" (heard "work for") | 15.46 | A box draws round the model, then round the tool (15.61): the loop's steps become boxes | 16.16 |
| 19 | 16.34 | 261.67 | "graph." | 16.50 | Two more boxes draw to the right, the upper one, then the lower one (16.56) | 17.01 |
| 20 | 17.27 | 262.60 | "step" | 17.36 | The four boxes glow one after another (17.27, 17.39, 17.51, 17.63) | 18.25 |
| 21 | 17.91 | 263.24 | "node," | 18.04 | NODE types in the upper new box, then in the lower one (18.07) | 18.24 |
| 22 | 18.75 | 264.08 | "edges" | 18.86 | An edge leaves the model's box and forks to both new boxes (the trunk, then two branches with arrowheads); EDGE types over the trunk at 18.93 | 19.41 |
| 23 | 19.15 | 264.48 | "between" | 19.14 | The loop's two arcs glow in turn: they are edges too | 19.97 |
| 24 | 19.75 | 265.08 | "nodes" | 19.92 | The gold token leaves the model along the trunk, inking it gold behind it; it is at the fork as he says "decide" | 20.13 |
| 25 | 20.13 | 265.46 | "decide" | 20.12 | The token takes the upper branch (it turns gold); the lower branch and its box dim; the upper box is re-inked in gold and the token comes to rest in it | 20.61 |

## How the cues were timed

Each cue is the ONSET of its word, measured on the audio of the final spine (`spine/cost-alert-system EDIT.enhanced.mp4`),
not copied from the words JSON. On this recording the words JSON (the `brief s` column, the brief's own list) runs up to
0.20 s late inside a sentence and is right at most phrase starts; a short-clip Whisper pass runs up to 0.10 s early on
other words. So: the speech islands of the track (10 ms RMS over -45 dB) give the word after a pause, and inside a
sentence every cue word was read off 10 ms band energies (voicing, mid, sibilance): a stop is its burst, a fricative its
first frication, a nasal the drop of the mid band, a vowel its rise. Nothing is drawn on a cue's own frame, so the first
ink of an event lands 1 to 2 frames after the onset. A thing draws as he names it, never before.

## Where this differs from the brief

- **The loop and the graph are ONE drawing, read twice.** The brief asks for the loop's steps to "redraw as boxes". The
  boxes are drawn round the model and the tool where they stand, two plain boxes are added, and the fork leaves the
  model: four boxes, one edge forking. The loop's two arcs are edges too, and glow on "between".
- **NEXT STEP is the name of the arc out of the model**, typed as he says it, and the token then runs the loop once
  more. No third arrow closes the loop: the loop is already closed by the result arc.
- **The first 2.4 s show only the four layer tiles** (the fourth lit on "four"): he names nothing else before
  "agents". They start drawing at 0.10 s, before he says "layer" (0.57), so that the cover never opens on a black
  frame (visual-qa, round 2: frames 0 to 17 were black).
- **The two headings are in the label font (Handlee), in the heading gold**, not in the pen's heading font. In Rock Salt
  the G is written with a long bar that runs into the next letter: LANGGRAPH read "LANG6RAPH" and the G of AGENTS
  touched its E, at the font's own spacing and at 0.14 em alike (visual-qa, round 2). A probe at 0.24, 0.34 and 0.46 em
  showed the bar still reaching the next letter while the other letters drift apart; with space added after each G
  only, the bar reads as a hyphen ("LANG-G-RAPH"). In the label font at 0.12 em every letter stands alone on the payoff
  still (frame 644), ink to ink: LANGGRAPH 10, 14, 15, 12 (G to G), 14 (G to R), 8, 14, 13 px of clear page; AGENTS 13,
  15 (G to E), 14, 11, 9 px. The eval-score beat's EVAL and THE SCORE stay in Rock Salt: neither has a G.
- **Four additions to the card's label list**, all spoken: AGENTS and LANGGRAPH as the two headings, AI in the chip's
  core (he says "an AI model"), and the grey line A PYTHON LIBRARY (RESEARCH.md section 6).
- **The result is the arc and its label.** No separate result sheet travels back: the token carries the motion.
