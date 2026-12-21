# board-camera: one world, one camera that never cuts

_Canonical skill (Mike, 2026-12-20). The rule for an **animation-first** video: when Mike asks for visuals "like Jesse
Eckel's video", for "one board", for "zooming in and zooming out", this file is what gets built. Code: `motion_read.py`
and `frame_sheets.py` here; the camera itself is `src/board/camera.tsx` in the Remotion repo. First video: `kitchen`._

**To SEE it:** the look is the theme "Board camera" (`board-camera-2026`) of the effects library. Its browse page plays 21
examples cut from the kitchen video, one card per kind of move, and the six music beds that carried them:
`video-creation/assets/effects/browse/board-camera/gallery.html` (catalog rows: `video-creation/assets/effects/library.json`;
how the library works: `video-creation/skills/effects-library/effects-library.md`). This file stays the rules.

## What it is, in 4 lines

1. **One world.** A dark wall far bigger than the frame, with separate OBJECTS on it and bare wall between them.
2. **One camera.** It never cuts inside a passage. Nearly every move is a zoom joined to a travel: a push into the
   thing he names, or a pull back that makes room for the next thing.
3. **A thing arrives on its word.** It is not on screen before it is named. On the word it drops in, opens, feeds
   out, lands or is carried in, and the camera goes to it. Nothing waits greyed out.
4. **A process is shown running**, and then the camera goes into one part of it.

## What it is NOT (the kitchen draft of 2026-12-20, which cost a day)

Mike gave the reference, said "a lot of zooming in and zooming out", approved 29 stills, and got this:

| Built | His words when he saw it |
|---|---|
| each board stop as its own full-screen page | "I didn't realize that those stills were intended to be like slides" |
| a 0.6 s slide of one frame width between two pages | "a constant swipe right as a transition, as if we are just swiping on slides" |
| inside a page, grey parts lighting up on their word | "graying out three kitchens on the right-hand side and then color them when I say it. That was not the intention" |
| the stills taken as approved screens | "I thought it was just an example of how things should look" |

It went wrong in four places, and each has a step below that closes it:

1. The reference was read from a few frames and its motion written down in one sentence, wrongly ("a card slides out
   as the next slides in"). Step 1.
2. The stills were drawn as finished screens, so they could not be laid on one wall. Step 2.
3. No board tool existed, and the motion test owed to Mike was skipped under a pre-approval. Steps 3 and 4.
4. Every check looked at stills and rules. None measured motion, so a slide named "board camera" passed. Step 5.

## The numbers (measured, never estimated)

`motion_read.py` reads a video frame by frame. Three readings from 2026-12-20:

| | Seconds | Camera moves | One every | Moves with a zoom | Longest rest | Hard cuts | Gate |
|---|---|---|---|---|---|---|---|
| The reference: Jesse Eckel, youtu.be/cNTmqT14EoU, 2:48 to 6:22 | 214 | 71 | 3.0 s | 51 (72%) | 13.8 s | 0 | PASS |
| kitchen, the minute rebuilt as a board | 63.5 | 36 | 1.8 s | 30 (83%) | 3.4 s | 0 | PASS |
| kitchen, the same minute built as slides | 63.1 | 6 | 10.5 s | 1 (17%) | 27.4 s | 0 | FAIL |

More on the reference: a move lasts 0.58 s at the median (0.33 to 1.38 for the middle 80%), eased in and out. A push
in is 1.6x at the median, a pull back 0.62x. Only 12 of its 71 moves are a plain pan. While the camera rests, objects
keep moving: the longest stretch with no burst of motion at all is 7.7 s, and only 19% of its frames are nearly still.

**The gate** (`--gate board`) is the reference with room to spare: a camera move at least every 4 s, at least half of
the moves a zoom, no rest over 15 s, no hard cut.

## The six moves of the reference

| | Move | When |
|---|---|---|
| a | **Push in** on the object until it fills the frame | on the word that names it |
| b | **Pull back and aside**: the object shrinks to one side, the next object arrives in the freed space | a second thing is named |
| c | **Into the picture**: push in until the picture is the world, then pull back out of it to show how many there are | one becomes many |
| d | **A detail flies out** of the item it belongs to, fills the frame, then goes back into it | a part of a chart is explained |
| e | **A fast travel** across bare wall to the next object, about half a second, a gap of wall between the two | a new subject |
| f | **A big pull back** that leaves what we were looking at as a small part of the larger picture | the whole picture |

Labels land on the word. Marks (a ring, a stamp, a highlighter) are drawn on while the camera moves.

## The order of work

Each step has a file. A step is not skipped because the one before it was approved.

### 1. Read the reference with the tools, in numbers

```
python video-creation/longform-edited/skills/board-camera/frame_sheets.py <video> <start> <end> <out prefix> --fps 2
python video-creation/longform-edited/skills/board-camera/frame_sheets.py <video> <start> <end> <out prefix> --every 1
python video-creation/longform-edited/skills/board-camera/motion_read.py <video> --start S --end S --csv out.csv
```

The first sheet shows WHAT is on screen, the second (every frame of one or two seconds) shows HOW it gets from one
picture to the next, and the tool gives the moves table. At least 3 minutes of the reference, and every frame of at
least 6 single moves. What goes into the video's `SCREENPLAY.md` VISUAL-PLAN is the tool's last line and the kinds of
move, never a sentence written from a handful of frames. Downloads and sheets go in
`video-creation/cache/motion-study/` (shared, git-ignored).

### 2. The look: parts on a wall, approved as a LOOK

Mike sees still images before anything moves. Each still shows OBJECTS as they will sit on the wall (a ticket, a
station, a card), not a finished screen, and the review page says so in its first line: "These show how the parts
look. They are not screens: the camera decides what is in frame." A still he approves fixes colours, type, shapes and
textures. It fixes no framing.

### 3. The world file and the camera plan

In the Remotion repo, three files per PASSAGE and one look kit per look (the kitchen's seven worlds are
`src/KitchenWorld*`, `KitchenRule1*`, `KitchenRule2*` ...; rule 1 is kept in `reference/` beside this file):

| File | Holds |
|---|---|
| `<Project><Passage>Cues.ts` | where every object sits (world pixels) and when it arrives (spine seconds), each cue beside the word it lands on |
| `<Project><Passage>Parts.tsx` | one component per object, drawn at second `t` |
| `<Project><Passage>World.tsx` | the camera plan (`KEYS`) and the assembly; the review composition |
| `<Project>...Theme.tsx` | the look kit, shared by the video's passages in that look: the approved CSS, scoped; fonts, glyphs, palette; no motion |

The camera plan is a list of `CamKey` for `BoardCamera` (`src/board/camera.tsx`): the view to rest on
(`[centre x, centre y, visible width]`) and the second the move LANDS, which is the start of the word. `checkKeys`
refuses a plan where a move starts before the one before it has landed.

The same plan, in words, is the video's `CAMERA-PLAN.md` at the project root: one row per beat, five columns (the
beat's number, draft time, what he says, what the camera does and in which direction, what arrives). It is written BEFORE the code and it
is what Mike corrects. (The kitchen's first one was written beside its test, in `_previews/board-proof/`.)

Rules for the world:

- Objects are laid out with wall between them. Two objects never touch edge to edge.
- A wide shot that shows a whole process must fit in one frame at 0.7x zoom or more, or its labels cannot be read
  (the kitchen's first layout needed 0.62x and was pulled tighter).
- Text is real text (HTML), so it stays sharp at any zoom. No fine line patterns on the wall: they shimmer under a
  slow push. Motion blur stays light (the reference is sharp in its fastest moves).
- Every rest drifts: a slow push, about 1% of the width a second.
- When the camera goes inside an object, the object may open up to make room, and its neighbours move out of the way.

### 4. THE MOTION TEST, before the board is built

About 10 to 15 seconds of the hardest passage, rendered with his voice, plus the `CAMERA-PLAN.md`. Mike watches it
and approves it or corrects it. Then the rest is built.

**No pre-approval covers this step.** If Mike has pre-approved the gates and gone to bed, the run stops here and
waits. The kitchen's test took one minute to render; skipping it cost a night and a day.

### 5. Measure our own render

```
python video-creation/longform-edited/skills/board-camera/motion_read.py <render> --start S --end S --gate board
```

`BOARD-MOTION PASS` is required on every board passage before Mike sees it. A FAIL names the reason in plain words.
On a draft the graph runs it for you: `verify_comp` measures every passage the cover plan lists, and fails on one
that does not move like a board.
Then the usual frame check: an overview sheet at 2 frames a second, and every frame of the moves that matter.

### 6. Into the composition

Built on the kitchen video (2026-12-20). A world is not a new kind of cover: the cover rows it replaces KEEP their
row, their ref and their times in `COVER-PLAN.json` and in the comp's `COVERS`, so every plan document and every lint
still lines up. Three things change:

- **The comp** marks those rows `world: '<id>'` and draws the world at the SPINE second that is airing: the inverse
  of `sh()`, which holds still through a card pause (`spineAt` in `Kitchen.tsx`). Consecutive rows of one world need
  nothing between them: the world's own camera travels, so every in-chapter slide inside the passage is deleted.
- **`COVER-PLAN.json`** lists the passages: `board_passages: [{world, tIn, tOut, comp, plan: "CAMERA-PLAN.md, section X"}]`.
  `lint_docset.py` then requires `CAMERA-PLAN.md` at the project root with a section for each one.
- **The joins.** Into a world from an old page: match the frame (the world's first view is the page's last framing,
  measured, not guessed) and use a plain fade, or the house cross-fade when the two pictures differ. Out of a world:
  the next cover's own move. A library engine or a slide that used to show the old page on one side must show the
  world, held on the frame at the cut (`ChartFor` with `lo` / `hi` does both).

The assets a world loads sit in the video's `assets/board/`.

## Who builds a world: the `board-builder` agent

`.claude/agents/longform-edited/board-builder.md` (Fable at max effort; the Opus fallback is automatic). It builds ONE
passage: the camera plan in words first, then the world's three files, then its own check on still frames. It never
renders video and never touches the composition. On the kitchen video four of the seven worlds were built in the main
session and three by general agents from a written brief; that brief is now this agent, so it outlives the video's
folder. What it builds on is shared kit in the Remotion repo, `src/board/`: `camera.tsx`, `ease.ts` (the maths),
`review.tsx` (the review composition) and `demo.tsx` (the smallest world, runnable on its own). A full-size world to
read: `reference/` beside this file.

The session that drives the video does the rest, in this order:

1. **Brief it.** One prompt per passage: the project folder and its prefix, the passage's name, its window on the
   spine and its draft offset, the word-timings JSON and the spine file, where the approved look lives (and the
   project's look kit in Remotion when it has one), the fact source, and what the passage replaces and joins.
2. **The first passage goes alone, and it is the motion test** (step 4): the hardest 10 to 15 s, or the first whole
   passage. It also creates the project's look kit when there is none. Mike approves it before any other passage is
   dispatched. No pre-approval covers that.
3. **Then the rest, side by side if you like.** Each builder has its own files and its own bundle entry, so two
   builders do not collide. Check the run queue first: they bundle and shoot stills.
4. **When a builder reports:** register its review composition in `Root.tsx`, render it with the chunked renderer
   (`--comp <Project><Passage>Review`, `--public-dir <project>/_previews/board/public`, `--crf 18`), run
   `motion_read.py <clip> --gate board`, look at an overview sheet (`frame_sheets.py`), and send what you find back to
   the same builder. Then Mike sees it.
5. **Mount it** (step 6) and merge the builder's plan file into the project's `CAMERA-PLAN.md`, one section a passage.

The longform graph does not spawn this agent: the session dispatches it. (Open, like the motion-test gate below.)

## What code enforces today, and what it does not

| Rule | Enforced by |
|---|---|
| A board passage moves like the reference | `motion_read.py --gate board`, run by hand (step 5). Tests: `test_motion_read.py` |
| A frame sheet never loses frames at a video's end, and an empty window is an error | `frame_sheets.py`. Tests: `test_frame_sheets.py` |
| A camera plan cannot overlap its own moves | `checkKeys` in `src/board/camera.tsx`, at bundle time |
| A comp may import the shared kit `./board/*`, and still no other project's file | `comp-build/lint_comp_imports.py`. Tests: `comp-build/test_lint_comp_imports.py` |
| A video with board passages has its camera plan, a section per passage | `doc-reference/lint_docset.py` rule 6 (the graph's `lint_docset` node). Tests: `doc-reference/test_lint_docset.py` |
| The motion test happens before the build | **nothing yet: this file and the session.** Open item: a gate in the longform graph that a pre-approval cannot pass |
| The draft's board passages are measured automatically | the graph's `verify_comp` node, through `graph/board_gate.py`: every passage of `COVER-PLAN.json` `board_passages`, on each side of a face scene or a card pause; a FAIL blocks the draft gate. Tests: `graph/test_board_gate.py` |

## History

- **2026-12-20, kitchen.** Draft v1 built as pages and slides; Mike's review; the frame study of the reference (5,132
  frames); the 14 s test ("this is excellent"); the minute rebuilt (36 moves in 63 s). This file, the two tools and
  the shared camera come from that day.
- **2026-12-20, kitchen, later the same day.** "Now that we have this style under control": the rest of Chapter 2,
  rules 1, 2, 4 and 6, hands and eyes and the correction rebuilt as worlds and mounted (step 6). The night-kitchen look
  is copied out of the approved chart HTML by a generator, never retyped.
- **2026-12-20, kitchen delivered.** Mike: "this video is amazing". The look entered the effects library as the theme
  `board-camera-2026` (10 devices, 21 examples, the kitchen's six music beds), at his request.
- **2026-12-20, the `board-builder` agent.** Mike: "yes, we need a dedicated agent for it". The brief three of the
  kitchen's worlds were built from became the agent; the maths, the review composition and a demo world moved into
  the shared kit `src/board/`; rule 1 of the kitchen was kept in `reference/` as the full-size example.
