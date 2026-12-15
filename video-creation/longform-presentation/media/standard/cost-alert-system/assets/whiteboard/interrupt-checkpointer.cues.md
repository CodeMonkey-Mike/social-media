# interrupt-checkpointer cues (cost-alert-system): the run stops at the gate, its state goes into the database

_Written by the `whiteboard-builder` agent, 2026-12-08. The storyboard of the comp `CostAlertInterruptCheckpointer`
(`C:/Users/mnede/Documents/Claude/remotion/src/whiteboard/beats/CostAlertInterruptCheckpointer.tsx`, the `CUES` table). Brief:
`assets/whiteboard/interrupt-checkpointer.brief.md`._

- **Window:** spine 443.34 to 460.06 s = 16.73 s = **502 frames** at 30 fps (round(460.06 x 30) - round(443.34 x 30),
  the way `cover_runs.py` counts). LOCAL 0 = the window's first frame, spine 443.333.
- **Pen:** neon-ink. **Canvas:** 1920x1080, a full-frame cover. No audio. No camera move.
- **Hold:** the drawing is finished at local 15.94 (frame 479): the third Z is written. That is 0.79 s before the window
  ends (16.73). Frames 480 and 501 are pixel-identical. The next card of the same cover run (`graph.ticket`) enters over
  the beat's held last frame, so nothing fades inside the window. The window closes 0.06 s after his last word
  ("running." ends 16.67): the payoff hangs on the clause's first two words ("so nothing"), and a full second of hold
  would need a later out.
- **On screen, words only:** LANGGRAPH · GATE · INTERRUPT · CHECKPOINTER · DYNAMODB · AN AMAZON DATABASE (the `graph`
  card's own words for it). No number, no logo, no company, no portal name.
- **What stays lit at the end:** the pause badge and INTERRUPT (red), the question and the person, the arrow down,
  CHECKPOINTER, and the database with DYNAMODB. Everything of the graph itself is grey dashes, the collector line and
  its three stubs included (visual-qa, round 2: a lit collector kept the graph from reading asleep).
- **First ink at 0.44 (frame 14):** the three nodes land with "LangGraph" (visual-qa, round 2; they drew on "In" at
  0.28 before). Frames 0 to 10 are the compositor's fade over the previous card.

## The cues

`ends` = when that event has finished drawing or landing (local s). `brief s` = the word's start in the brief's list
(the words JSON), for mapping; the cue uses the measured onset.

### Scene 1: a gate is built with an interrupt

| # | local s | spine s | word | brief s | what draws | ends |
|---|---|---|---|---|---|---|
| 1 | 0.44 | 443.77 | "LangGraph," (heard "Langraph") | 0.52 | Three nodes draw left to right (0.44, 0.57, 0.70) and the two edges between them | 1.10 |
| 2 | 0.44 | 443.77 | "LangGraph," (the same word) | 0.52 | LANGGRAPH types top left, with the graph (the heading: gold, label font) | 0.77 |
| 3 | 0.86 | 444.19 | (under "LangGraph," as node 1 closes) |  | The graph RUNS: node 1 glows while it works (0.86 to 1.08) and keeps a note; a gold token crosses to node 2 (1.08 to 1.30), which works and keeps a note (1.52); on to node 3 (1.74), its note at 1.96; the token leaves for the gate at 1.96 | 2.31 |
| 4 | 1.40 | 444.73 | "gate" | 1.46 | The gate's box draws at the end of the row (white, heavier), the edge into it at 1.45; GATE types in it at 1.50. Under "is built with an" the node after the gate comes up in grey dashes with a dashed edge (1.70 to 2.22): not reached | 1.82 |
| 5 | 2.31 | 445.64 | "interrupt," | 2.52 | The token reaches the gate and stops in it; a red pause badge draws on the gate's top edge; INTERRUPT types over it in red (2.37) | 2.73 |
| 6 | 3.30 | 446.63 | "pauses" | 3.32 | The token empties to a ring (the run is parked); the badge glows | 3.60 |
| 7 | 4.17 | 447.50 | "until" | 4.16 | A bubble hangs from the gate, its tail up to the gate; a gold question mark draws in it (4.41) | 4.81 |
| 8 | 4.46 | 447.79 | "somebody" | 4.46 | A person draws beside the bubble, looking at the question | 5.26 |

### Scene 2: the checkpointer saves everything the graph has found so far

| # | local s | spine s | word | brief s | what draws | ends |
|---|---|---|---|---|---|---|
| 9 | 6.43 | 449.76 | "paused," | 6.52 | The pause badge glows again | 7.33 |
| 10 | 7.54 | 450.87 | "LangGraph" (heard "Langraph") | 7.58 | The LANGGRAPH heading glows ("a part of LangGraph") | 8.44 |
| 11 | 8.46 | 451.79 | "checkpointer" (heard "check pointer") | 8.60 | A collector line draws under the three nodes (three stubs, then the line), an arrow down from its middle, and the database under the arrow (a cylinder, 8.60 to 9.20); CHECKPOINTER types beside the arrow (8.56) | 9.20 |
| 12 | 9.09 | 452.42 | "saves" | 9.08 | The notes leave their nodes one after another, ride the collector and the arrow and drop into the database: node 2's is in at 9.73, node 1's at 10.35, node 3's at 10.94 (under "so far"); the database glows at each | 10.94 |
| 13 | 12.09 | 455.42 | "That" | 12.08 | A gold pulse runs down the arrow into the database | 12.64 |
| 14 | 12.92 | 456.25 | "DynamoDB," | 12.92 | DYNAMODB is written on the database's face | 13.27 |
| 15 | 14.14 | 457.47 | "Amazon's" | 14.22 | AN AMAZON DATABASE types under the database (grey) | 14.75 |

### Scene 3: nothing has to stay running

| # | local s | spine s | word | brief s | what draws | ends |
|---|---|---|---|---|---|---|
| 16 | 15.42 | 458.75 | "so" | 15.50 | The graph goes dark: every box and edge of the row, and the collector line under it with its three stubs, turn to grey dashes; GATE dims, the parked token turns grey; the arrow down stays lit and the database's glow comes up and stays | 15.87 |
| 17 | 15.56 | 458.89 | "nothing" | 15.64 | Three Z's are written over the graph (15.56, 15.66, 15.76) | 15.94 |

## How the cues were timed

Each cue is the ONSET of its word, measured on the audio of the final spine (`spine/cost-alert-system EDIT.enhanced.mp4`),
not copied from the words JSON. On this recording the words JSON (the `brief s` column, the brief's own list) runs up to
0.23 s late inside a sentence and is right at most phrase starts; a short-clip Whisper pass runs up to 0.10 s early on
other words. So: the speech islands of the track (10 ms RMS over -45 dB) give the word after a pause, and inside a
sentence every cue word was read off 10 ms band energies (voicing, mid, sibilance): a stop is its burst, a fricative its
first frication, a nasal the drop of the mid band, a vowel its rise. Nothing is drawn on a cue's own frame, so the first
ink of an event lands 1 to 2 frames after the onset. A thing draws as he names it, never before.

## Where this differs from the brief

- **The notes are in the nodes from the start.** Each node keeps a small sheet when the token has passed it (scene 1),
  so that "everything the graph has found so far" is already on the board when the checkpointer collects it.
- **CHECKPOINTER names the arrow, DYNAMODB the cylinder.** The brief puts both words on the cylinder. He says the
  checkpointer saves and the state goes into DynamoDB, so CHECKPOINTER stands beside the arrow that carries the notes
  down and DYNAMODB is written on the database, as on the `graph` card (a database labelled CHECKPOINTER and DynamoDB).
- **The question hangs from the gate**, tail to the gate, with the person beside it: the interrupt asks, somebody answers.
- **Two words more than the card's label list:** LANGGRAPH (the heading, spoken twice) and AN AMAZON DATABASE (spoken
  as "one of Amazon's databases"; the `graph` card prints the same three words).
- **The heading is in the label font (Handlee), in the heading gold**, not in the pen's heading font: in Rock Salt the
  G's long bar runs into the next letter and LANGGRAPH read "LANG6RAPH", at any letter spacing (visual-qa, round 2; the
  probe is told in `agent-loop.cues.md`). On the payoff still (frame 501) its letters stand alone, ink to ink: 10, 14,
  14, 11 (G to G), 13 (G to R), 8, 13, 13 px of clear page.
- **ZZZ, not a power-off mark**, for "nothing has to stay running": three drawn Z's over the dashed graph.
