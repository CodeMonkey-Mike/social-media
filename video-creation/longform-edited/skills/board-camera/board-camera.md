# board-camera: one world, one camera that never cuts

_Canonical skill (Mike, 2026-12-20). The rule for an **animation-first** video: when Mike asks for visuals "like Jesse
Eckel's video", for "one board", for "zooming in and zooming out", this file is what gets built. Code: `motion_read.py`
and `frame_sheets.py` here; the camera itself is `src/board/camera.tsx` in the Remotion repo._

**This file, `reference/` beside it, the `board-builder` agent and the shared kit `src/board/` are the source of truth
(Mike, 2026-12-21).** Building a board never needs another video's project folder or its Remotion files: those are
deleted after the video is published, and `kitchen` (the first board video) is named below only to say where a rule comes
from. A video's own documents hold what is true of that video alone: which passages are boards, each one's theme, the
camera plan, what Mike approved. A lesson that would help the next board is written HERE the same day.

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

Only when Mike brings a reference that is not measured yet. A video in the style as it stands uses the numbers above: this
step is done, and nothing about it goes into the screenplay.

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

**Looks on record (Mike, 2027-01-01):** four looks are ready to pick from, each with its drawing code: city at night,
explorer's table, blueprint, subway map. Pictures: the top of the Board camera page (link above); files:
`video-creation/assets/effects/themes/board-camera-2026/looks/<id>/`. When he names one, copy its folder into the video's
`_previews/board/looks/` and write the look sheet from its `look.md`. When he has no look in mind, draw a few on the same 3
pictures and let him pick, as these were; a set he likes joins the record (`effects-library.md`, "LOOKS").

**Every chapter may have its own theme.** The style is the camera and the objects; the theme is only the paint. A video
can carry several board looks, one per chapter or passage, and each gets its own parts, its own approval and its own look
kit. What Mike gives is usually a sentence (blue, with some silver because the thing is metal). Turn it into these.
The filled table is a file, the LOOK SHEET, `<project>/_previews/board/look-<id>.md` (`<id>` = the first passage in that
look: `look-B1.md`), and the parts are shown to Mike on one page beside it, `look-<id>.html`. `chart-builder` writes both;
`visual-qa` judges the parts against the sheet and `board-builder` builds the look kit from it:

| Decide | How | The two looks that worked |
|---|---|---|
| **The wall** | one near-black, tinted toward the theme, almost plain. The first test's wall texture was far too strong | order tickets: `#17191C`, a faint brushed grain · night kitchen: `#050505` with one soft pool of light behind the subject |
| **The material** | what the objects are MADE of, one or two materials and the light on them. This is what stops a look from being "boxes in another colour" | a steel rail with paper tickets hanging from it · dark glass tiles with a glowing outline |
| **The colour roles** | one colour per ROLE (the hero thing, the worker, the good result, the bad result), the same in every shot. Good and bad stay readable whatever the theme is | yellow highlighter, green PASS, red FAIL · amber for the order, flame for the worker, mint for pass, red for fail |
| **The kinds of shape** | a PLACE (outlined region with its name on a plate), an ACTOR or OBJECT (solid tile or thing with a glyph), a ROUTE (a line that draws itself), a MARK (stamp, ring, highlighter) | both looks have exactly these four |
| **The type** | two families: a heavy one for names, a mono or plain one for small text | Barlow Condensed + IBM Plex Mono · Poppins 800 + JetBrains Mono |
| **The one hot thing** | at any moment ONE object is solid, bright and glowing; everything else is quieter. That is the hierarchy | the task in flight |

Real things beat boxes: when he says "private key", a key; when he says "locked", a padlock that closes. Draw glyphs and
objects in SVG or CSS, never emoji or an icon font, and never text inside a generated picture.

The parts are drawn by `chart-builder` (it reads this step) as HTML pages, one page per subject of the wall, so the same
CSS and SVG go into the look kit unchanged. The house slide style (Playfair and DM Sans, green and cyan, a headline over a
divider, a frame filled to its edges) does NOT apply to a board's parts: the theme above replaces it, for the builder and
for `visual-qa`. Both know a part by its row in the plan: its `shows` text starts `BOARD <id>, PARTS, NOT A SCREEN` and
names the theme (a second passage in the same look: `Theme: same as B1`).

The pictures are `assets/charts/<chart id>-<part and state>.png`, letters and hyphens only after the id (`C5-key-rest`,
`C5-key-used`): they never appear in the video themselves, and that name is what makes them count as placed through their
chart's rows. `<chart id>.spec.md` lists the parts and the word each one belongs to. It holds NO choreography: what moves,
and when, is the camera plan's (step 3).

### 3. The world file and the camera plan

In the Remotion repo, three files per PASSAGE and one look kit per LOOK (one passage's three files and two look kits
are kept in `reference/` beside this file). A passage has ONE name, its id from the screenplay (`B1`), used everywhere:
`<Project>B1World.tsx`, the world id `b1` in the composition, the heading `## B1 · ...` in the camera plan.

| File | Holds |
|---|---|
| `<Project><Passage>Cues.ts` | where every object sits (world pixels) and when it arrives (spine seconds), each cue beside the word it lands on |
| `<Project><Passage>Parts.tsx` | one component per object, drawn at second `t` |
| `<Project><Passage>World.tsx` | the camera plan (`KEYS`) and the assembly; the review composition |
| `<Project><Look>Theme.tsx` | the look kit, shared by the video's passages in that look: the approved CSS, scoped; fonts, glyphs, palette; no motion. Two looks in one video = two kits, each with its own scope class and its own prefix on every SVG id (`ab-key`, never `key`): two worlds can be on screen together during a join, and SVG ids are global |

The camera plan is a list of `CamKey` for `BoardCamera` (`src/board/camera.tsx`): the view to rest on
(`[centre x, centre y, visible width]`) and the second the move LANDS, which is the start of the word. `checkKeys`
refuses a plan where a move starts before the one before it has landed.

**The wall is three layers, and `BoardCamera` draws none of them** (a comment in it mentions a `wall`; there is no such
prop). (1) The wall itself is a `<Wall>` object in the passage's Parts file, the FIRST child of `BoardCamera`, in world
pixels and larger than any shot, so its surface travels with the camera. (2) The pools of light sit in world pixels too,
behind the thing they light. (3) Grain and vignette come AFTER `BoardCamera`, fixed to the screen. Behind it all the look
kit's root class has the wall's colour, so no move can show an edge. A metal wall as it was built, the script that makes
its texture, and the order of the layers: `reference/SteelWall.tsx`. Mike approves the wall with the parts: one of the
pictures of step 2 shows a part on it. `chart-builder` makes the texture for that picture and saves it in the video's
`assets/board/`, where the world loads the same file.

The same plan, in words, is the video's `CAMERA-PLAN.md` at the project root: one row per beat, five columns (the
beat's number, draft time, what he says, what the camera does and in which direction, what arrives). It is written BEFORE the code and it
is what Mike corrects. One section per passage, its heading starting with the passage's name (`lint_docset.py` looks it
up). Two real rows, and the two keys the first became:

| # | Draft time | He says | The camera | What arrives or moves |
|---|---|---|---|---|
| 2 | 0:49.2 | "which in this case is a repo" | pushes IN on the plate | the tag "= a repo" slides out of the plate on "repo" |
| 5 | 0:53.5 | "and the chef receives and reviews the order." | pulls BACK and RIGHT to make room | the CHEF station drops in beside the ticket on "chef"; a highlighter runs down the five rows as it reviews |

```ts
{ land: 190.86, dur: 0.62, view: V.head, roll: 0.4, drift: 0.008 },   // "every repo": back and down, the repo drops in
{ land: 191.66, dur: 0.46, view: V.term, roll: -0.4 },                // "has one command": in on the terminal
```

Rules for the world:

- Objects are laid out with wall between them. Two objects never touch edge to edge.
- A wide shot that shows a whole process must fit in one frame at 0.7x zoom or more, or its labels cannot be read
  (a first layout that needed 0.62x was pulled tighter).
- Lay the wall out in the order he talks, left to right, with a second row under it when the talk returns or drops a
  level. The fast travels are then short, and the big pull back has a picture to show.
- A part that flies or is carried never runs ahead of the camera: the follow lands when the part lands. (In the first
  test the task got to the kitchen before the picture did.)
- A new place is never left empty: something happens in it within about a second of its opening.
- Text is real text (HTML), so it stays sharp at any zoom. No fine line patterns on the wall: they shimmer under a
  slow push (a seam between two big sheets, one line every 1000 px or more, is fine). Motion blur stays light (the reference is sharp in its fastest moves).
- Every rest drifts: a slow push, about 1% of the width a second.
- When the camera goes inside an object, the object may open up to make room, and its neighbours move out of the way.

What a failed motion test taught (quantum, 2026-12-22: its first version was sent back by our own check, the second is
the one Mike approved, "i like the video. keep going"):

- **A push in on a LABEL keeps the thing it names in the picture.** The first version went so far into "A REFRIGERATOR"
  that the machine was a sliver at the edge and a third of the frame was empty.
- **No move under 0.4 s,** and 0.55 to 0.8 s when it crosses the wall or there is something to read at either end. Under
  about 0.35 s a move reads as a jump (`motion_read.py` calls it a pop and does not count it).
- **No empty frame inside a travel.** At every instant part of one object is in the picture: put the two objects closer,
  or let the camera arc wider in the middle (`rho` above 1). Two nearly bare frames are the most allowed.
- **Nothing is wiped on with a straight clip edge.** A thing that arrives is a whole thing that lands.
- **A plate lands from 1.25 times its size, not 1.5:** from 1.5 the frame edge cuts it on its first frame.
- **The last thing to happen in a passage has about a second at rest** to be seen.
- **Aim well above the gate on zooms:** two thirds of the moves change the visible width clearly (1.3x or more in, 0.75x
  or less out). An object that turns or spins and fills the frame confuses the tool, which then reads fewer zooms: let
  the wall, its light or a still neighbour be seen moving with the camera.

A sentence of his written on the wall (a CAPTION MOMENT, for a line he re-recorded) has its own rule:
`../overlays/overlays.md` section 3.

### Charts on a board (Mike, 2026-12-28: "I like the way they looked, and it will be nice to be consistent the next time we make charts")

Every price or number chart on a board follows this, in whatever look the wall has. The samples to watch: the "Charts" group
of the "Board camera" page (`video-creation/assets/effects/browse/board-camera/gallery.html`, devices `bc-chart-*`). The
code to read: `reference/charts/`. All of it is from `strange-bitcoin`, whose look is "a vault at night". What stays the
same in every video is the behaviour and the proportions; another look may change the material and the hues, never what a
colour means.

| Part | The rule | As built (world pixels) |
|---|---|---|
| **The line** | a lit wire, not a flat stroke: shadow, glow, dark edge, colour, white-hot middle, all on one path | 12 px dark edge, 8.5 colour, 3.6 middle, 20 glow; a long line at 0.85 of that |
| **The colours** | one meaning each: up, down, not told yet (and what he is naming), an average, everything that takes no side | green `#2bd982`, red `#ff3b4a`, gold `#ffb52e`, ice blue `#74baff`, bone `#e8dfcc` |
| **Drawing** | a stretch takes its colour from the word that names it, and the camera rides with the live end. A finished stretch keeps its colour and loses its glow: one lit thing at a time | 0.5 to 1.3 s a stretch; never faster than the camera |
| **An average** | runs out of its own name plate; a second one is dashed, so the two never look alike | solid = 200-day, one dash a week = 50-week |
| **A high or a low** | ring on the day, steel rod, plate. The small word is the month, the large one the year with TOP or LOW. A low hangs under the line, a top flies over it | ring, rod 9 px; the plate's small word 0.25 and large word 0.47 of its height |
| **A counted stretch** | a loop runs out of its number, round the whole stretch | bone, 10 px with a 3 px middle, 0.30 s; disc 104 px |
| **Candles** | real daily data, drawn as short pieces of the same wire; they run in by sentence, not all at once; a named day flares | body 1.15 and wick 0.25 of the line's width; a body is never under 4 px |
| **An event arrow** | gold, its number on a steel disc, its tip just over the day's high; its name joins a row under the time scale | gap 12, head 56 x 62, disc 92; drops 70 px, lands in 0.16 s |
| **Two dates joined** | a line out of both marks that closes on a plate; it never crosses a label | 0.6 of the line's width |
| **The time scale** | a steel rule under the chart, a tick a month, the year only where it starts; a month or year jumps on its word | months 54 px, 76 when the whole chart is shown |
| **The type** | names and numbers heavy and condensed, small print plain | Saira Condensed 700 / 800, Saira 600 |

- **The data is real and comes from the project's research file**, turned into points by a script. Never a drawn-by-hand shape.
- **Nothing is on the chart before he names it,** except the line he is talking over.
- **Check the words at the size they are seen.** A plate that reads in a close-up can be too small when the whole chart is
  in the frame: draw it larger, or show the whole chart only when nothing on it has to be read.
- **What flares must agree with what he says.** In the source, a rate hike's arrow stood on a green day and lit it green, as if the
  hike had sent the price up. The day that fell is the one to light.

### 4. THE MOTION TEST, before the board is built

10 to 15 seconds, the hardest stretch of the first passage, rendered with his voice, plus that passage's whole camera plan
in words. ONLY that stretch is built: the look kit, the objects it needs, its keys. Mike watches it and approves it or
corrects it. Then the rest of the passage is built, then the others. (A passage under 20 seconds is its own test.)

**No pre-approval covers this step.** If Mike has pre-approved the gates and gone to bed, the run stops here and
waits. The first test took one minute to render; skipping it had cost a night and a day.

His answer goes on record the same minute, in the `Motion test:` line of the project log's `BOARD PASSAGES` block, in his
words and with the date. `comp-builder` stops when that line says anything else.

A video with several looks needs ONE motion test. A later look needs its parts approved (step 2), and its first passage is
shown to Mike before any other passage in that look is built.

### 5. Measure our own render

```
python video-creation/longform-edited/skills/board-camera/motion_read.py <render> --start S --end S --gate board
```

`BOARD-MOTION PASS` is required on every board passage before Mike sees it. A FAIL names the reason in plain words.
On a draft the graph runs it for you: `verify_comp` measures every passage the cover plan lists, and fails on one
that does not move like a board.
Then the usual frame check: an overview sheet at 2 frames a second, and every frame of the moves that matter.

### 6. Into the composition

A world is not a new kind of cover: the cover rows it stands for KEEP their row, their ref and their times in
`COVER-PLAN.json` and in the comp's `COVERS`, so every plan document and every lint still lines up. The code to write
into the composition is **`reference/mount.tsx`** (the two clocks, the `world` rows, the hold at a cut). Three things:

- **The comp** marks those rows `world: '<id>'` and draws the world at the SPINE second that is airing: `spineAt`, the
  inverse of `sh()`, which holds still through a card pause. Consecutive rows of one world need nothing between them:
  the world's own camera travels, so no transition of any kind sits inside a passage.
- **`COVER-PLAN.json`** lists the passages: `board_passages: [{world, tIn, tOut, comp, plan: "CAMERA-PLAN.md, section X"}]`.
  `world` = the world id (`b1`), `tIn` / `tOut` = SPINE seconds, `comp` = the world's file (`<Project>B1World.tsx`), `plan`
  ends in the passage's name (`section B1`). A world that comes back later in the video is a second row with the same
  `world`. `lint_docset.py` then requires `CAMERA-PLAN.md` at the project root with a heading starting `B1` for each one.
- **The joins.** Into a world from an old page: match the frame (the world's first view is the page's last framing,
  measured, not guessed) and use a plain fade, or the house cross-fade when the two pictures differ. Out of a world:
  the next cover's own move. A library engine that shows a board row on one side must show the world, held on the frame
  at the cut (`ChartFor` with `lo` / `hi`).

What the joins taught, all seen on frames:

- **Matching a frame means every measure of it.** A label 35 px shorter than the old page's doubled a name during a 0.5 s
  fade. Lay the two pictures over each other before calling them matched.
- **The last view needs time at rest.** A close-up that landed two frames before the next chapter card started turning
  was never seen. The last key lands at least half a second before the join starts, on an earlier word if it has to.
- **A face scene inside a passage:** the world keeps running underneath, on the same clock, so the camera is already
  where the words are when the picture comes back. No key and no arrival he must see lands under the face. The cut from a
  board INTO a face is a plain cross dissolve (Mike, 2026-12-20: "remove the glitch transition and use normal cross
  dissolve"), the one exception to the rule that a cut to his face is never a plain fade; the cut back out is the video's
  own face pick.
- **A title card inside or beside a passage** pauses the spine, so the world stands still under it. Never put a key across it.
- **Two boards back to back:** neither camera may be moving while both are on screen. The shared camera's motion blur is one
  SVG filter with one fixed id, so the two would share it. The passage that ends is at rest by rule; the one that begins
  must hold its first view still until the join is over (about half a second). Tell its builder that a board comes before it.

The assets a world loads sit in the video's `assets/board/`.

**Sound.** A board is quiet. In the first board video (12 minutes, seven worlds) the arrivals, pushes and stamps carry NO
sound; the one effect on a board is a soft whoosh (`cinematic-whoosh-06`) under the big pull back. The movement is
carried by the music: a mellow, steady bed, with its own hits placed on the big camera moves. The beds that worked and
ten more like them are on the theme's page (`effects_catalog.py report --theme board-camera-2026`); how loud a bed sits is
the video's own ruling, never this file's.

### 7. Corrections, after Mike has seen it

His two notes on the first finished video were the same fault: items that lit together on the LAST word of a list
instead of each on its own. So, before he sees a passage, read every list in it against the word timings.

A correction is a re-render of its own seconds, spliced in, never the whole video: the changed window through
`scripts/render_comp.py --mode final --frames A-B`, then one ffmpeg concat with the finished mix's audio copied. The window
starts and ends where the camera is AT REST and nothing is arriving, one key before the change and one after it: a seam
inside a move, or inside the settle after one, shows as a small jump. Check the frames on both sides of every seam.
`render_comp.py` refuses to start under 5 GB free: read what it prints before you splice.

## A board planned from the start, step by step in the graph

The first board video got its worlds AFTER a draft. A video whose screenplay already calls for boards goes in this order.
The graph has no board step of its own, so the session does the lines in bold. (Written 2026-12-21 from the graph's code;
no video has been through it from the start yet. Correct it here when one has.)

| When | What happens for a board passage |
|---|---|
| Screenplay | the VISUAL-PLAN names each passage: an id (`BOARD B1`), its beats, its theme in a sentence. 15 s or more each. A passage may be a chapter, two beats of one, or a 30 to 60 s scene in a regular mix |
| Project log, before the plan step | **the session writes the block below into `Hard constraints`**: the coverage, music, edit-plan, transition and comp agents are all handed that file (the asset builders and `visual-qa` are not) |
| GATE spine | the word timings are final. No cue is written before this |
| `coverage` | the passage is consecutive `animated-chart` rows in `cover_beats` with no gap, one row per beat of talk, its chart id in `asset` (`C5`), one chart id per SUBJECT of the wall. Each id's `containers[]` row says what it is in `shows`, starting `BOARD B1, PARTS, NOT A SCREEN. Theme: ...`: that text is all the parts' builder and `visual-qa` are given. No Envato clip, picture, slide, receipt or whiteboard inside the window. A real document he names goes before or after the passage, or into the wall as a framed object. `board_passages` stays OUT for now: the document check after this step fails a plan that lists passages with no `CAMERA-PLAN.md` |
| GATE plan | Mike sees which seconds are boards |
| `assets` | `chart-builder` draws the PARTS of each subject, not screens (step 2), as `assets/charts/<id>.html` + `<id>-<state>.png`; `visual-qa` judges them against the theme. The graph wants at least one picture per id, which these are |
| `edit_plan`, `transitions` | event rows on his words; NO transition row between two rows of one passage, only at its two ends |
| **GATE blueprint: hold it here** | **(1) Mike approves each look from its page `look-<id>.html` (step 2). (2) `board-builder` writes the first passage's whole plan and builds its 10 to 15 s test; the session renders and measures it; Mike rules; the session writes his answer in the log's `Motion test:` line (step 4). (3) The rest of that passage, then the others. (4) The session merges the plans into `CAMERA-PLAN.md` and adds `board_passages` to `COVER-PLAN.json` (step 6). Only then is the gate approved** |
| `comp_build` | `comp-builder` MOUNTS the finished worlds (`reference/mount.tsx`); it does not build them, and it stops if the motion test has no approval on record |
| `verify_comp` | measures every passage of the draft. A stretch under 8 s is not judged: look at that one by eye |

The block for the project log (fill in the brackets):

```
- **BOARD PASSAGES ([Mike's words], [date]).** Rules: video-creation/longform-edited/skills/board-camera/board-camera.md.
  B1 = [chapter and beats], theme [sentence]. B2 = ...
  For the coverage plan: consecutive animated-chart rows, nothing else inside the window, each id's `shows` starting
  "BOARD B1, PARTS, NOT A SCREEN. Theme: ...", and no `board_passages` key yet. For the edit plan and the transitions: no
  transition row inside a window. For the comp-builder: the worlds are built by board-builder; mount them, never build
  a page. Motion test: [not approved yet / approved by Mike on date].
```

## Who builds a world: the `board-builder` agent

`.claude/agents/longform-edited/board-builder.md` (Fable at max effort; the Opus fallback is automatic). It builds ONE
passage: the camera plan in words first, then the world's three files, then its own check on still frames. It never
renders video and never touches the composition. What it builds on is shared kit in the Remotion repo, `src/board/`:
`camera.tsx`, `ease.ts` (the maths), `review.tsx` (the review composition) and `demo.tsx` (the smallest world, runnable on
its own). A full-size world to read, and two look kits: `reference/` beside this file.

The session that drives the video does the rest, in this order:

1. **Brief it.** One prompt per passage: the project folder and its prefix, the passage's name, its window on the
   spine and its draft offset, every face scene and every pause inside that window, the word-timings JSON and the spine
   file, WHICH look it is in, its look sheet and where its approved parts live (and that look's kit in Remotion when it
   exists), the fact source, what the passage replaces and joins, and whether to build the TEST stretch (which seconds)
   or the whole passage. **The draft offset** is every pause before the passage added up: title cards (1.5 s each unless
   the video says otherwise), clip inserts, and the `spine pause` rows of `EDIT-PLAN.md`. It only sets the time printed on
   the review; the world itself runs on spine seconds.
2. **The first passage goes alone, its test stretch first** (step 4). It also creates the look kit. When Mike has approved
   the test, send the SAME builder on to finish the passage. No other passage is dispatched before that, and no
   pre-approval covers it.
3. **Then the rest, side by side if you like.** Each builder has its own files and its own bundle entry, so two
   builders do not collide. Check the run queue first: they bundle and shoot stills.
4. **When a builder reports:** register its review composition in `Root.tsx`, render it with the chunked renderer
   (`--comp <Project><Passage>Review`, `--public-dir <project>/_previews/board/public`, `--crf 18`), run
   `motion_read.py <clip> --gate board`, look at an overview sheet (`frame_sheets.py`), and send what you find back to
   the same builder. Then Mike sees it: his voice only, no music, the video's own time printed in the corner.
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
- **2026-12-21, the skill stands on its own.** Mike: "make sure the skill associated with the board camera effect has all
  the necessary information ... the skill and agent made for it, should be the source of truth." Moved in from the first
  video's own files: how to make a new look, the mounting code, both look kits whole, the joins, sound, corrections, and
  the order of work for a video whose boards are planned from the start.
- **2026-12-23, quantum delivered.** The first video with FOUR board worlds in four looks (blue steel, Bitcoin orange and
  brass, violet heist, amber clockwork), each built by its own `board-builder`, side by side once the first motion test
  was approved. Mike approved all four looks at once from the look sheets, then the draft with one note, and called the
  video excellent. The lessons of its first motion test are in step 3.
- **2026-12-28, strange-bitcoin approved.** The first video that is ONE board world from end to end, webcam scenes included, and
  the first with price charts on the wall. Mike asked for the charts to be kept as the standard: "Charts on a board" above, the
  Charts group in the effects library, and `reference/charts/`.
