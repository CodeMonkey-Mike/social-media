# eval-score cues (cost-alert-system): two columns of verdicts, the score, and alerts that skip the reviewer

_Written by the `whiteboard-builder` agent, 2026-12-08. The storyboard of the comp `CostAlertEvalScore`
(`C:/Users/mnede/Documents/Claude/remotion/src/whiteboard/beats/CostAlertEvalScore.tsx`, the `CUES` table). Brief:
`assets/whiteboard/eval-score.brief.md`._

- **Window:** spine 481.36 to 499.76 s = 18.40 s = **552 frames** at 30 fps (round(499.76 x 30) - round(481.36 x 30),
  the way `cover_runs.py` counts). LOCAL 0 = the window's first frame, spine 481.367.
- **Pen:** neon-ink. **Canvas:** 1920x1080, a full-frame cover. No audio.
- **Hold:** the drawing is finished at local 17.52 (frame 526): the third token is at rest on the arch. That is 0.88 s
  before the window ends (18.40). Frames 528 and 551 are pixel-identical. The next card of the same cover run
  (`score.trace`) enters over the beat's held last frame, so nothing fades inside the window. The arch hangs on the
  clause's verb ("I'd let ... skip"): on "skip" itself (17.18) the drawing would hold 0.5 s.
- **Camera:** one move. The record (scenes 1 and 2) is drawn in the middle of the frame; from 9.36 to 10.08, under
  "feeling." and the breath after it, the whole board slides 240 px left to the final layout, and the gauge draws on
  "score" in the room it made. A translation only: nothing that holds text is ever scaled.
- **On screen, words only:** EVAL · THE VERDICT NODE · THE REVIEWER · EXPECTED (five times) · UNEXPECTED (twice) ·
  UNCLEAR · THE SCORE. NO percentage and no score number: the gauge has marks and a green high end, no numerals. The
  only verdict words are EXPECTED, UNEXPECTED, UNCLEAR.
- **The four rows are the next card's rows** (`score`, `assets/cards/score-trace.png`): EXPECTED / EXPECTED,
  UNEXPECTED / UNEXPECTED, UNCLEAR / EXPECTED, EXPECTED / EXPECTED. The cut to that card shows the same record, and
  the row it lights is the row the cross is on here.

## The cues

`ends` = when that event has finished drawing or landing (local s). `brief s` = the word's start in the brief's list
(the words JSON), for mapping; the cue uses the measured onset.

### Scene 1: the record gives one more eval, on the verdict node

| # | local s | spine s | word | brief s | what draws | ends |
|---|---|---|---|---|---|---|
| 1 | 0.38 | 481.75 | "record" | 0.52 | The two column headers type: THE VERDICT NODE, then THE REVIEWER (0.56), a rule under each | 1.18 |
| 2 | 1.06 | 482.43 | "give" | 1.10 | Row 1: a bell (an alert), EXPECTED, EXPECTED | 1.51 |
| 3 | 1.37 | 482.74 | "one" | 1.50 | Row 2: bell, UNEXPECTED, UNEXPECTED | 1.87 |
| 4 | 1.66 | 483.03 | "more" | 1.70 | Row 3: bell, UNCLEAR, EXPECTED (the one row that differs) | 2.11 |
| 5 | 1.91 | 483.28 | "eval," | 1.98 | Row 4: bell, EXPECTED, EXPECTED; EVAL types top left (gold heading) | 2.36 |
| 6 | 3.37 | 484.74 | "verdict" | 3.52 | A gold arrow from EVAL lands on THE VERDICT NODE; that header glows | 3.87 |

### Scene 2: it measures how good an AI's decisions are, with numbers

| # | local s | spine s | word | brief s | what draws | ends |
|---|---|---|---|---|---|---|
| 7 | 5.25 | 486.62 | "measures" | 5.30 | A gold compare mark (a two-headed arrow) stands between the two verdicts of row 1, then steps down: row 2 on "how" (5.53), row 3 on "good" (5.97), row 4 on "AI's" (6.21); it leaves by 6.83 | 6.83 |
| 8 | 6.78 | 488.15 | "decisions" | 6.90 | The verdict node's four verdicts glow, top to bottom | 7.68 |
| 9 | 8.15 | 489.52 | "numbers" | 8.24 | A green tick where the two agree, a red cross where they differ: rows 1 to 4 at 8.15, 8.42, 8.69 (the cross), 8.96 | 9.26 |
| slide | 9.36 | 490.73 | (under "feeling.") | 9.42 | THE SLIDE: the whole board, drawn centred until now, slides 240 px left to its final place and makes room on the right | 10.08 |

### Scene 3: the score is the share of alerts where the two agreed

| # | local s | spine s | word | brief s | what draws | ends |
|---|---|---|---|---|---|---|
| 10 | 10.11 | 491.48 | "score" | 10.18 | The gauge draws: an arc, marks, a needle at rest on the low end (no numbers); THE SCORE types under it (10.27) | 10.81 |
| 11 | 10.76 | 492.13 | "share" | 10.92 | A grey brace gathers the four marks, an arrow from it to the gauge | 11.40 |
| 12 | 11.17 | 492.54 | "alerts" | 11.34 | The four bells glow, top to bottom: the alerts | 11.99 |
| 13 | 11.92 | 493.29 | "where" | 11.76 | The rows are counted. Row 1: its tick glows, the needle steps up a quarter (by 12.32). Row 2 on "node" (12.57): tick, needle up (by 12.97). Row 3 on "and" (12.96): the cross glows, the needle does not move. Row 4 on "reviewer" (13.14): tick, needle up to three quarters (by 13.54) | 13.54 |
| 14 | 13.46 | 494.83 | "agreed." | 13.76 | The three ticks and the needle glow together | 14.26 |

### Scene 4: if the score stays high, more alerts skip the reviewer

| # | local s | spine s | word | brief s | what draws | ends |
|---|---|---|---|---|---|---|
| 15 | 14.97 | 496.34 | "score" | 15.18 | THE SCORE glows | 15.77 |
| 16 | 15.36 | 496.73 | "stays" | 15.38 | The gauge's high end inks green, done as he says "high" (15.68); the needle trembles inside it and settles | 16.36 |
| 17 | 16.46 | 497.83 | "let" | 16.60 | An arch draws from the verdict node's side, over THE REVIEWER, to the far side, arrowhead down | 17.06 |
| 18 | 16.66 | 498.03 | "more" | 16.70 | Three gold tokens (alerts) hop along the arch one after another (16.66, 16.84, 17.02) and come to rest spaced along it | 17.52 |

## How the cues were timed

Each cue is the ONSET of its word, measured on the audio of the final spine (`spine/cost-alert-system EDIT.enhanced.mp4`),
not copied from the words JSON. On this recording the words JSON (the `brief s` column, the brief's own list) runs up to
0.35 s late inside a sentence and is right at most phrase starts; a short-clip Whisper pass runs up to 0.10 s early on
other words. So: the speech islands of the track (10 ms RMS over -45 dB) give the word after a pause, and inside a
sentence every cue word was read off 10 ms band energies (voicing, mid, sibilance): a stop is its burst, a fricative its
first frication, a nasal the drop of the mid band, a vowel its rise. Nothing is drawn on a cue's own frame, so the first
ink of an event lands 1 to 2 frames after the onset. A thing draws as he names it, never before.

## Where this differs from the brief

- **One arch and three tokens, not several arrows.** "More alerts skip the reviewer" is drawn as one arrow that hops
  over THE REVIEWER header with three gold alerts travelling along it: the tokens carry the "more", the one arch
  keeps the header readable under it. Several arrows were not tried; say so if you want them.
- **The needle rises row by row**, one step for every tick and none for the cross, so the gauge is visibly the share of
  rows that agree. It ends on three quarters of the scale (three rows of four), inside the green high end. No number
  is written.
- **A bell at the head of every row** says the rows are alerts (the next card writes ALERT A to D there). They glow on
  "alerts".
- **One word more than the brief's list:** EVAL, the heading, with an arrow onto THE VERDICT NODE for "it's on the
  verdict node".
- **A compare mark steps down the rows** under "measures how good an AI's decisions are", before the ticks: it shows
  what is being held against what.
