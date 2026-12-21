# board-camera-2026 · CUE-SHEET: the time-ordered camera map of the source video

_Theme `board-camera-2026` ("Board camera") of the effects library (`../../library.json`). Its one source so far is the
`kitchen` video (AI Engineering Simplified, delivered 2026-12-20, 12:27): seven worlds, 153 camera keys. This file is
that video's `CAMERA-PLAN.md`, copied here on 2026-12-20 so it survives the project folder (a video's folder is deleted
after it is published). The rules of the style are NOT here: they are
`video-creation/longform-edited/skills/board-camera/board-camera.md`._

How to read it: one section per passage (one world, one camera that never cuts), one row per beat: the time, what Mike
says, what the camera does and in which direction, and what arrives. "Draft time" is the time in the finished video
too: the picture's timing did not change between the draft and the final. Spine time is that time minus 1.5 s for each
chapter card before it. File names in backticks (`_previews/...`, `assets/charts/...`, `remotion/src/Kitchen*.tsx`)
are the kitchen project's own files, kept as a record: the project folder and its Remotion files are gone once the
video is published, and no later video copies from them. The shared camera every board video imports is
`src/board/camera.tsx` in the Remotion repo. The browse dashboard plays the examples: `browse/board-camera/gallery.html`.

| Passage | Draft time | Look | Status |
|---|---|---|---|
| CH2, the restaurant | 0:45 to 1:48.5 | Theme B, order tickets | built, with Mike; "It's great so far" (2026-12-20) |
| A · CH2, the rest of the chapter | 1:48.3 to 2:17.7 | Theme B, order tickets | built 2026-12-20 (Mike: "I do indeed want to continue the rest of that chapter. Please do A as well") |
| B · rule 1, one check command | 3:12.3 to 3:33.8 | Night kitchen | built 2026-12-20 (Mike: "I would like to do the updates to B, C, and D") |
| Rule 2 · the stop hook | 3:36.9 to 3:56.0 | Night kitchen | built 2026-12-20 (Mike: "i agree with your recommendations for the 3 additional rules") |
| Rule 4 · size limits | 4:43.6 to 5:10.0 | Night kitchen | built 2026-12-20 |
| Rule 6 · blast radius | 6:02.9 to 6:33.2 | Night kitchen | built 2026-12-20 |
| D · CH5, hands and eyes | 9:34.0 to 10:05.8 | Night kitchen | built 2026-12-20 |
| C · CH6, the correction | 10:27.5 to 10:41.8 | Night kitchen | built 2026-12-20 |

## CH2 · the restaurant (the rework of draft 0:45 to 1:48, and the critic at 2:05)

Written 2026-12-20 after Mike's review of draft v1. He approved the motion test (`kitchen-board-motion-test-v3.mp4`,
rows 8 to 14) the same day: "yes this is excellent". The whole minute is built and waits for his review.

What it replaces: the covers C3 · C4 · C2 · C5 (spine 43.83 to 106.85) and the last 3.7 s of C6 (spine 121.86 to
125.55), which were four full-screen pages joined by a slide. Here it is ONE wall with separate objects on it and one
camera that never cuts. The look of every part is the approved Theme B (order tickets); only the staging and the
motion are new. Times are DRAFT times (spine + 1.5 s). Code: `remotion/src/KitchenWorld.tsx` (the camera keys are
`KEYS`, the cue words are `Q`).

The rules it follows (from the frame study of Jesse Eckel's video, PROJECT-LOG 2026-12-20):

1. A thing is not on screen before it is named. It ARRIVES on its word (drops in, opens, slides along the rail, is
   carried), and the camera goes to it. Nothing sits greyed out waiting.
2. Every move is a zoom joined to a travel: a push into the thing named, or a pull back that makes room for the next
   one. About half a second each, eased in and out. Between moves the picture keeps drifting.
3. Two objects are never edge to edge: there is bare wall between them, so a travel reads as a camera crossing a
   room, not a slide changing.
4. A process is shown running (the order torn into tasks, tasks pulled to kitchens), and then the camera goes into
   one part of it.

| # | Draft time | He says | The camera | What arrives or moves |
|---|---|---|---|---|
| 1 | 0:45.3 | "I set up a kitchen format where first I may have a restaurant," | starts on Lauren Tan's card, exactly where the shot before leaves it; pulls back and travels RIGHT along the wall | the long steel rail runs in from the left; the plate THE RESTAURANT drops onto it on "restaurant" |
| 2 | 0:49.2 | "which in this case is a repo" | pushes IN on the plate | the tag "= a repo" slides out of the plate on "repo" |
| 3 | 0:51.2 | "and I place an order," | travels DOWN and a little left to the rail's left end | the ORDER ticket slides in along the rail and swings to a stop on "order" |
| 4 | 0:52.2 | "which is a project story" | pushes IN on the head of the ticket | "a project story" prints under ORDER |
| 5 | 0:53.5 | "and the chef receives and reviews the order." | pulls BACK and RIGHT to make room | the CHEF station drops in beside the ticket on "chef"; a highlighter runs down the five rows as it reviews |
| 6 | 0:55.8 | "The chef is a delegator agent" | pushes IN until the chef fills the frame | "delegator agent" prints under the plate |
| 7 | 0:57.9 | "and it runs on Fable at high effort." | holds, a slow push | the chip FABLE · HIGH EFFORT stamps on, on "Fable" |
| 8 | 0:59.6 | "He'll divide up the order into different tasks" | pulls BACK off the chef to the order, then a slow push IN on it | the order rips along its dotted lines, row by row, into five task slips; the barcode stub drops away; the plate TASKS lands on "tasks" |
| 9 | 1:01.9 | "and open up a kitchen," | pulls BACK and RIGHT to the whole line: the tasks, the chef, the kitchens | three kitchens OPEN one after another: the name plate lands, the panel rolls down, its rail slides in |
| 10 | 1:03.0 | (the pause after "kitchen") | FOLLOWS the first task from the stack into kitchen 1, pushing in all the way | the chef pulls T1 off the stack; it flies over the chef, lit yellow, and hooks onto kitchen 1's rail; the stack moves up one |
| 11 | 1:04.0 | "which are worktrees that get created on the repo with their own branch." | rests tight on kitchen 1, drifting | "worktree" slides out of the plate; a branch line runs down from the rail and a paper tag "the repo" drops beside it; "own branch" completes the tag |
| 12 | 1:06.2 | (on "their own branch") | pulls BACK to all three kitchens | T2 and T3 fly in from the left and hook on; kitchens 2 and 3 get their branch lines and tags |
| 13 | 1:07.5 | "A cook," | straight INTO the cook, the hardest push of the passage | the cook pops in on the word: the pan disc springs up, the plate COOK lands |
| 14 | 1:08.1 | "which is a worker agent using Opus on xhigh effort will begin working on the task." | holds on the cook, a nudge down to the chip; then pulls BACK to kitchen 1, then to all three | "worker agent" types; OPUS, then · XHIGH; the pans rock, steam rises, a highlighter runs across each task |
| 15 | 1:13.4 | "Here's where the terminology comes from." | a fast travel LEFT across the whole restaurant | lands on Lauren Tan's card on "Lauren Tan" (1:15.4) |
| 16 | 1:17.1 | "a kitchen, a restaurant, a chef, as well as a cook." | four moves, one on each word: RIGHT and IN to a kitchen · all the way BACK to the whole restaurant · IN to the chef · across and IN to a cook | a yellow ring flashes round each name plate as the camera lands on it; on "a restaurant" the whole outline of the restaurant lights yellow |
| 17 | 1:20.6 | "I started to develop other terminology here because she has a tester agent just like me," | holds on the cook; on "other terminology" goes DOWN into kitchen 1 as it opens; then IN on the empty spot under the cook | kitchen 1 OPENS DOWNWARD (kitchens 2 and 3 slide down to make room); an agent with no name drops in on "a tester" (a dashed disc, an empty name holder); the paper label TESTER? is stuck on it |
| 18 | 1:25.5 | "but I try to figure out what to call the tester to fit into the kitchen." | pulls BACK to the whole kitchen, then pushes IN on the label | the label is pushed at the holder twice ("tester", "fit") and springs back: it does not fit |
| 19 | 1:29.0 | "So I asked Claude and he came up with a perfect response." | travels LEFT to a ticket feeding out of a second rail, and keeps pushing in | the ticket's head reads CLAUDE; the line "tester = ?" types; three dots pulse |
| 20 | 1:33.1 | "We can call it a taster" | snaps back RIGHT to the name plate on "taster" | TESTER? is struck out and knocked off; the plate TASTER lands; the icon becomes a spoon; the ticket drops away |
| 21 | 1:34.5 | "because the cook has to start cooking" | UP to the cook | the pan flares on "cooking" (sparks, more steam) |
| 22 | 1:37.3 | "and the taster has to sample the food." | FOLLOWS the dish DOWN from the cook to the taster | a covered dish leaves the cook and travels down a dashed lane; the spoon dips on "sample" |
| 23 | 1:39.8 | "In our case, the cook is making a feature" | pulls BACK to the kitchen | the dish turns into the task slip T1, lit yellow, on "feature"; the lane is labelled "the work" |
| 24 | 1:42.0 | "and the taster is another agent" | pushes IN on the taster | "verifier agent" prints |
| 25 | 1:44.3 | "that's going into a verification loop" | pulls BACK to the pair, then FOLLOWS the slip UP to the cook | the slip goes into the taster and comes out stamped FAIL; a second lane draws beside the first, "back to the cook"; the cook flares as it takes the work back |
| 26 | 1:46.6 | "to review and test the code." | FOLLOWS the slip DOWN again, lands on the taster, then drifts RIGHT | the slip goes into the taster and comes out of its far side stamped PASS; an arrow "out to GitHub" draws; the slip leaves to the right (the old picture takes over at 1:48.4) |
| 27 | 2:03.4 | "... reviews and tests the code. I figured that's called a critic." | follows the slip along the GitHub lane to the reviewer; on "critic" (2:06.5) pushes straight INTO it | the plate CRITIC lands on the word |

BUILT (2026-12-20, after Mike approved the 14 s test): rows 1 to 26 are `kitchen-ch2-minute-v2.mp4` in this folder,
63.5 s, his voice only. Read by `motion_read.py`: 36 camera moves in 63.5 s (one every 1.8 s), 31 of them a zoom, no
cut, the longest rest 3.4 s; BOARD-MOTION PASS. The reference makes a move every 3.0 s; rows 13 and 16 are the
densest, on purpose (his notes on "a cook" and on Lauren Tan's four terms). Row 27 (the critic) is NOT built: it
belongs with the rest of Chapter 2 (draft 1:48 to 2:18), the first of the further areas offered to him.

Two things changed while building, both because they read better:

- The taster sits UNDER the cook, not beside it, and kitchen 1 opens downward. The work travels down to be tasted
  and back up when it fails: two short lanes make the loop. Side by side, the kitchen would have grown past the
  restaurant's edge.
- A name plate is steel, and the approved look keeps highlighter marks on paper only, so the four terms get a yellow
  ring round the plate, not a highlighter swipe.

Open points for Mike:

- Row 16: Mike chose the way written here ("as planned", 2026-12-20): the camera goes to each real object.
- Rows 18 and 19 add two small pictures the approved stills did not have (the label that does not fit, the printed
  question). They are built from parts of the approved look.
- The words on the slips (T1 "type the helpers" to T5) are the approved mockup's.

## A · CH2, the rest of the chapter (draft 1:48.3 to 2:17.7, 29.4 s)

What it replaces: C3's last row, C6 and C7 (spine 106.85 to 136.24): three full-screen pages. It is the SAME world as
the minute before it, and the same camera: Chapter 2 is now one shot from 0:45 to the chapter card at 2:17.7. Draft
time = spine + 1.5 s. Code: `remotion/src/KitchenWorld.tsx` (the camera keys after 107.00), `KitchenWorldLane.tsx`
(the GitHub lane), `KitchenWorldChain.tsx` (the chain), the cues `QA` in `KitchenWorldCues.ts`.

His note on draft v1 ("at 2:05, where I say 'I figure that's called a critic' should be re-worked") is rows 8 to 12:
the reviewer arrives with NO name, an empty holder under its eye, and CRITIC lands in it on the word, the way TASTER
did a minute earlier.

The chain (rows 14 to 17) is made of the restaurant itself: restaurants 2 and 3 are the same objects drawn again,
already at work, so the far shot shows what the viewer has just learned. From that far the small labels cannot be
read; the name plates and the header are sized for it, and the last move dives back into one kitchen.

| # | Draft | He says | The camera | What arrives or moves |
|---|---|---|---|---|
| 1 | 1:48.7 | "Then I came up with a terminology" | fast travel LEFT, all the way back across the restaurant, pulling back on the way | the whole restaurant passes: the kitchens, the chef |
| 2 | 1:50.1 | "placing an order," | lands on the order on the rail | the highlighter runs over ORDER |
| 3 | 1:51.7 | "which is essentially the same thing" | pushes IN on its head | |
| 4 | 1:53.6 | "as writing a Jira story." | a nudge closer | a pen line under "a project story", then the stamp "= a Jira story" lands |
| 5 | 1:54.8 | "And finally, when the code" | fast travel RIGHT across the restaurant to its way out | the passed task T1 is waiting there, where the minute left it |
| 6 | 1:56.5 | "gets pushed out to the remote repo," | FOLLOWS the task RIGHT | the task flies out; a dashed lane draws round it; the plate GITHUB lands on "repo" |
| 7 | 1:59.5 | "it goes into the CI/CD pipelines" | pushes IN | the station CI/CD drops in; the task goes into it and its gear spins; the task comes out the far side |
| 8 | 2:00.9 | "and another agent" | travels RIGHT | a station with an eye drops in. It has no name: an empty holder |
| 9 | 2:01.6 | "independent of my environment," | holds | "reviewer agent", then "outside my environment" print under it |
| 10 | 2:03.4 | "reviews and tests the code." | FOLLOWS the task IN | the task goes into the station; the eye goes over it; a yellow ring on "tests" |
| 11 | 2:05.4 | "I figured that's called" | pushes IN on the eye and the empty holder | |
| 12 | 2:06.5 | "a critic." | snaps to the holder | CRITIC lands in it; the task goes on to MERGE, which drops in |
| 13 | 2:08.2 | "Now imagine open up three kitchens per repo" | big pull BACK and LEFT to the whole restaurant | a yellow ring on KITCHEN 1, 2, 3, then on THE RESTAURANT = a repo |
| 14 | 2:12.0 | "and having my agents work on three different repos." | the big pull BACK | two more restaurants slide in, from below and from the right, already at work; the plates RESTAURANT 1, 2, 3 = a repo land |
| 15 | 2:14.1 | "It's essentially a restaurant chain," | a slow push | the header A RESTAURANT CHAIN lands |
| 16 | 2:15.2 | "all working to implement the tasks" | holds, pushing | a stamp lands in one kitchen after another: PASS, FAIL, PASS |
| 17 | 2:17.3 | "that they're given" | dives IN to one kitchen of the third restaurant | its cook at work; PASS lands on its task. The chapter card follows at 2:17.7 |

## B · rule 1, one check command (draft 3:12.3 to 3:33.8, 21.4 s)

What it replaces: the two rows of C10 (spine 189.34 to 210.75), one full-screen rule page whose parts lit up on their
words. The look of every part is the approved night-kitchen system (`assets/charts/C10.html`): glass tiles, role
colours, Poppins and JetBrains Mono. Only the staging and the motion are new. Draft time = spine + 3.0 s. Code:
`remotion/src/KitchenRule1World.tsx` (camera keys), `KitchenRule1Cues.ts` (cue words).

The offer to Mike was 3:12.3 to 3:30.9 (the first row). The next 2.9 s ("GitHub runs that same check on every pull
request") are the same rule on the same picture, so the world carries them too: otherwise the old page would come
back for 3 seconds. The real GitHub page (R1) still follows at 3:33.8.

| # | Draft | He says | The camera | What arrives or moves |
|---|---|---|---|---|
| 1 | 3:12.4 | "The first rule" | starts wide on the dark wall and pushes IN on the badge | the badge RULE 1 OF 6, lit |
| 2 | 3:13.6 | "is that every repo" | pulls BACK and DOWN | the headline lands word by word as he says it; a repo (an outlined room, name plate A REPO) drops in under it |
| 3 | 3:14.4 | "has one command" | pushes IN on the repo | the terminal tile lands inside it, hard |
| 4 | 3:15.6 | "called a check." | a nudge closer | `$ check` types; the cursor blinks; "check" flashes |
| 5 | 3:17.2 | "That one command runs" | pulls BACK and RIGHT | an arrow shoots out of the repo; a tray of 30 empty slots unfolds |
| 6 | 3:17.9 | "every test" | pushes IN on the tray | the first two rows fill with test marks, left to right |
| 7 | 3:19.0 | "and every other check in the repo" | holds, drifting | the last row fills with other marks (a shield, a gauge, a gate) |
| 8 | 3:20.7 | "and it either passes" | fast travel RIGHT to the end of the line | the line runs on to a switch; it flips up, PASS lights mint |
| 9 | 3:21.7 | "or fails." | a nudge DOWN | the switch flips down, FAIL lights red |
| 10 | 3:22.8 | "Take the repo that runs my video pipeline," | big pull BACK and LEFT, lands on the repo | PASS and FAIL go dark (no verdict yet); under `$ check` the line prints: the repo that runs my video pipeline |
| 11 | 3:25.3 | "the one that makes my videos there." | a nudge IN on that line | a small play mark pops beside it |
| 12 | 3:27.5 | "The check command runs" | holds on the terminal | the cursor hits enter: the tile flashes, the arrow pulses, a stopwatch starts further down the line |
| 13 | 3:27.9 | "30 separate checks" | fast travel RIGHT to the tray | 30 CHECKS lands; the slots tick mint one after another |
| 14 | 3:29.4 | "and around 106 seconds." | travels RIGHT to the stopwatch | it stops; AROUND 106 SECONDS prints |
| 15 | 3:30.3 | (a breath) | a nudge RIGHT | the switch flips up: PASS lights and stays |
| 16 | 3:30.9 | "GitHub runs that same check" | big pull BACK and DOWN | a violet lane draws under the line and its plate GITHUB lands; a copy of the check tile drops from the repo into the lane |
| 17 | 3:32.6 | "on every pull request." | pushes IN and travels RIGHT along the lane | three pull requests slide in one after another; each one's check runs; the first two tick mint, the third is still running when the real GitHub page takes over |

Later, at draft 4:18.5 ("runs later before every pull request on GitHub", 2.8 s, the glance back to rule 1 after
the stop hook): the camera lands on the third pull request, its red cross down and MERGE BLOCKED lit. It is built
when the passage is mounted in the composition.

## Rule 2 · the stop hook (draft 3:36.9 to 3:56.0, 19.1 s)

What it replaces: chart C11 (spine 213.88 to 233.00), one full-screen rule page in three states (start, mid,
payoff) whose parts appeared on their words. Here it is one wall with separate objects on it and one camera that never
cuts. The look of every part is the approved night-kitchen system (`assets/charts/C11.html`): the badge, the headline
with "broken" in red, the AGENT tile and its pill "I'm finished", the STOP HOOK hero tile with its gold bloom, the red
bar. Only the staging and the motion are new. Draft time = spine + 3.0 s. Code: `remotion/src/KitchenRule2World.tsx`
(camera keys `KEYS`), `KitchenRule2Cues.ts` (cue words `QR`), `KitchenRule2Parts.tsx` (the objects).

The real GitHub page comes before it. The hand-drawn beat WB1 follows at 3:56.0 and explains the stop hook in detail
(the quick checks, a failure, the error going back, 3 tries, the notice), so none of that is here: this passage sets up
WHAT a hook is and WHEN it runs, and ends on the hook blocking the stop.

It is one line that runs left to right: the agent and its work, the route its answer takes, the moment, the hook, the
bar. Four small parts are new, built in the same system because the still had nothing for these words:

- the agent's WORK: a small sand tile under the agent (a file chip, three lines), a live flame line from the agent
  into it; on "broken" a red crack runs through it and the red cross lands (the same cross as the correction passage).
- its ANSWER: the approved SLIP, lit (in flight), a speech-bubble glyph and the words "its answer". When the bar stops
  it, it turns into the resting slip.
- the MOMENT: a short gold tick across the route with a dot on it (the hooks' pale gold), like a marker on a
  timeline; on "a set moment" a leader drops from it to its caption AT A SET MOMENT.
- the SCRIPT: the hook opens downward into a small window (the plate A SCRIPT, four mono lines with line numbers;
  the lines are bars, not words, so no real script is named or quoted), and closes again.

One thing moved: the red bar stands further from the hook than on the still (330 px of route instead of 80), so the
slip has room to be stopped in front of it.

| # | Draft | He says | The camera | What arrives or moves |
|---|---|---|---|---|
| 1 | 3:36.9 | "The second rule" | starts wide on the dark wall and pushes IN on the badge | the badge RULE 2 OF 6 slams in, lit flame |
| 2 | 3:37.7 | "is that an agent" | pulls BACK and DOWN, landing on "agent" (3:38.4) | the headline starts landing word by word; the AGENT tile drops in right under "An agent" |
| 3 | 3:38.6 | "can't say it's finished while the work is broken." | holds, drifting | the rest of the headline lands. On "work" (3:40.1) its work drops in under the agent and a live flame line runs from the agent into it, its lines writing themselves. On "broken" (3:40.5) a red crack runs through it and the red cross lands, as "broken" lands red in the headline |
| 4 | 3:41.3 | "When an agent" | pushes IN on the agent and its work, landing on "agent" (3:41.6) | the agent's chip flares; it keeps working on the broken work (the dots keep running into it) |
| 5 | 3:41.7 | "thinks it's finished his job," | holds, drifting | the pill "I'm finished" pops above the agent on "finished" (3:42.4) |
| 6 | 3:43.1 | "it stops" | holds | on "stops" (3:43.5) the dots stop, the line goes to dashes, the agent goes still |
| 7 | 3:43.8 | "and hands back its answer" | pulls BACK and RIGHT to make room, landing on "hands" (3:44.3) | the agent leans right; its answer, a lit slip, slides out of its right side; a flame route draws ahead of it, to the right, into the dark. "its answer" prints on the slip (3:45.0) |
| 8 | 3:45.4 | "right at that moment." | FOLLOWS the slip RIGHT, landing on "moment" (3:46.3) | the slip slows to a stop; on "moment" a gold tick slams down across the route just in front of its nose |
| 9 | 3:46.7 | "Before it's allowed to stop," | holds, drifting | the slip leans toward the way out, held at the mark |
| 10 | 3:48.3 | "a hook runs." | pulls BACK and RIGHT, landing on "hook" (3:48.7) | the STOP HOOK drops onto the route right in front of the slip (a 6-frame fall, a small settle), its gold bloom up; the route's arrow now lands on it. On "runs" (3:48.9) it takes the slip in |
| 11 | 3:49.5 | "A hook is a script" | pushes INTO the hook, landing on "script" (3:50.6) | the hook opens downward: a small window, its plate A SCRIPT, four mono lines writing themselves |
| 12 | 3:50.8 | "that Claude Code runs automatically" | pushes IN on the lines, landing on "automatically" (3:51.9) | the run goes down the lines, one after another; "runs automatically" types under them; the shield pulses twice |
| 13 | 3:52.6 | "at a set moment" | the big pull BACK along the route to the whole line, landing on "moment" (3:53.3) | the hook closes; the gold tick at its door pulses, a leader drops from it and AT A SET MOMENT lands at its foot, under the hook's corner. The whole picture: the headline, the agent with its broken work and "I'm finished", the route, the moment, the hook |
| 14 | 3:53.8 | "and it can block" | travels RIGHT past the hook, landing on "block" (3:54.6) | the red bar slams down across the route beyond the hook (from the top, 4 frames); the red dashed stub draws from the hook to it |
| 15 | 3:54.9 | "what's about to happen." | a slow push on the hook and the bar, landing on "happen" (3:55.6), then resting | the slip comes out of the hook toward the way out, hits the bar and is pushed back: stopped in front of it, no longer lit. The wall beyond the bar stays dark. WB1 takes over at 3:56.0 |

## Rule 4 · size limits, and "a new check has to fail once" (draft 4:43.6 to 5:10.0, 26.5 s)

What it replaces: chart C13 (spine 280.55 to 307.00), one full-screen rule page with four meters and, under them,
the strip "a new check has to fail once", whose parts lit up on their words. The look of every part is the approved
night-kitchen system (`assets/charts/C13.html`): the meter tubes with their hard stop lines, numbers and labels, the
strip's bug chip, RED chip and mint taster part, the tag A NEW CHECK HAS TO FAIL ONCE, the badge and the headline.
Only the staging and the motion are new. Draft time = spine + 3.0 s. Code: `remotion/src/KitchenRule4World.tsx`
(camera keys), `KitchenRule4Cues.ts` (cue words), `KitchenRule4Parts.tsx` (the gauges), `KitchenRule4Checks.tsx`
(the second line).

What is new, in the approved look:

- Each gauge is its own object on the wall and arrives on its word, and each one is shown MEASURING something: a file
  drops in and the level climbs to 500; a function drops in and stops at 80; paths fork inside the third and are
  counted to 12; boxes drop in one around the other to four levels and a fifth is turned away.
- The strip becomes a line built on his words: a COOK (flame tile, the cook of the other night-kitchen charts), the
  new check (a small check tile, shield chip), the planted mistake (the approved bug chip), RED, the taster (the
  approved mint part). Then the same line a second time, forked off the cook: the mistake goes straight through the
  check, the check stays green (a mint tick), and the taster's FAIL lands on the work. Then the check that never
  failed turns hollow.
- The tag A NEW CHECK HAS TO FAIL ONCE types on his own words ("a new check", then "has to ... failing once")
  instead of waiting dimmed for them.

| # | Draft | He says | The camera | What arrives or moves |
|---|---|---|---|---|
| 1 | 4:43.4 | "The fourth rule" | starts wide on the dark wall, the badge small, and pushes IN on the badge | the badge RULE 4 OF 6 jumps on "The" |
| 2 | 4:44.9 | "is size limits." | pulls BACK and DOWN | the headline lands word by word: Size limits. |
| 3 | 4:46.0 | "A file" | travels DOWN and RIGHT onto bare wall under the headline | the first gauge lands hard (its tube, its stop line, "lines in a file"); a file lands at its mouth and drops in |
| 4 | 4:46.3 | "can't go over" | holds, drifting | the file sinks; the level climbs and its count runs |
| 5 | 4:47.0 | "500 lines" | pushes IN on the top of the gauge | the level stops dead at the stop line; 500 lands; the stop line flares |
| 6 | 4:48.3 | "and a function" | pulls BACK a little and travels RIGHT | the second gauge lands ("lines in a function"); a function (a chip with braces) lands at its mouth and drops in |
| 7 | 4:49.3 | "can't go over 80." | holds; as 80 lands it starts to pull back | the level climbs and stops dead at 80 |
| 8 | 4:49.6 | "Complexity" | pulls BACK and RIGHT, the second gauge to one side | the third gauge lands ("complexity") |
| 9 | 4:50.6 | "counts the paths through a function" | pushes IN on the third gauge (lands on "paths") | one path runs up through it (1); it forks, and forks again, and the count climbs; "the paths through a function" types under the label |
| 10 | 4:53.1 | "and the limit is 12." | holds, drifting | the twelfth path appears: 12 lands; the level stops dead at the stop line |
| 11 | 4:54.1 | "Nesting" | pulls BACK and RIGHT, the third gauge to one side | the fourth gauge lands ("levels of nesting") |
| 12 | 4:54.5 | "can't go more than four levels" | pushes IN on its top (lands on "four") | boxes drop in one around the other, the level climbing a step with each; the fourth reaches the stop line: 4 |
| 13 | 4:55.8 | "deep." | holds | a fifth box lands above the tube, drops onto the stop line and is refused: a red cross; as the camera leaves it is thrown back out |
| 14 | 4:56.4 | "One more thing about checks." | big pull BACK (lands on "more") | all four gauges in a row under the headline; the long glow behind the four stop lines lights |
| 15 | 4:58.6 | "Whenever a cook" | travels DOWN to bare wall under the gauges and pushes IN | a COOK (flame tile, pan chip) drops in |
| 16 | 4:59.4 | "adds a new check," | pulls BACK and travels RIGHT with the check | the cook pushes a check tile out along a line; it lands; above it the tag types A NEW CHECK |
| 17 | 5:00.2 | "it has to show the check" | holds, drifting | the tag types on: HAS TO FAIL ONCE |
| 18 | 5:01.2 | "failing once" | pushes IN on the check | the check flashes red and RED lands beside it (the approved red chip) |
| 19 | 5:02.9 | "on a mistake that's planted on purpose." | pulls BACK and LEFT | the bug chip drops onto the line in front of the check; "a mistake planted on purpose" prints beside it; its dashed arrow draws into the check and RED fires again |
| 20 | 5:04.8 | "If it doesn't," | pulls BACK and DOWN | the line forks below the cook: the same check and the same mistake drop onto a second line; on "doesn't" the mistake goes straight through the check, which shows a mint tick |
| 21 | 5:05.8 | "the taster" | travels RIGHT to the ends of both lines | a taster lands at the end of each line: on the top one the approved mint part, its line "the taster signs off" printing beside it; on the bottom one the mistake arrives in front of it |
| 22 | 5:06.1 | "fails the work." | holds | FAIL slams down on the work that carries the mistake |
| 23 | 5:07.4 | "A check you've never seen fail" | travels LEFT and pushes IN on the bottom line's check | its mint tick pulses on "seen" |
| 24 | 5:09.2 | "could be checking nothing." | pushes IN closer, then a slow push to the end | the check turns hollow: its outline breaks into dashes and it empties; the tick stays |

It starts on the dark wall with the badge and ends resting on the hollow check. Rule 3's page before it and "Now the
baseline" (draft 5:10.2) after it are joined when the passage is mounted in the composition, not here.

## Rule 6 · blast radius (draft 6:02.9 to 6:33.2, 30.3 s)

What it replaces: the first page of C16, states a0 to c (spine 359.85 to 390.20), one full-screen rule page whose parts
appeared on their words. Its second page (the shelf THE RULES, `C16-d.png`) is not part of this passage: the chapter
title card follows at draft 6:33.2. The look of every part is the approved night-kitchen system
(`assets/charts/C16.html`): the badge, the headline, the AGENT tile, the action (the flame slip with the bolt), the
shield and its plate BLAST RADIUS HOOK, THE REPO, the five lines with their red crosses, the switch, REFUSED, the
agent's arm with its grabber. Only the staging and the motion are new. Draft time = spine + 3.0 s. Code:
`remotion/src/KitchenRule6World.tsx` (camera keys), `KitchenRule6Cues.ts` (cue words), `KitchenRule6Parts.tsx`.

The world is three bands with bare wall between them, so the camera can rest on one band without cutting the next:
the line (the agent, the hook, the repo, with the agent's instructions above the agent and the badge and headline
above the hook), under it the plate and the list of what the hook refuses, and under those the hook's own switch and
the bottom run of the agent's arm.

New small parts, in the same system and labelled with his words:

- The RING round an action: its blast radius (a flame circle drawn like a route, a dashed ring outside it). A small
  action carries a small ring; the big one's ring carries the pill "blast radius".
- The AGENT'S INSTRUCTIONS: a file tile above the agent (the file of the correction passage), one line lit with his
  words "never do this".
- The rule's name BLAST RADIUS beside the badge, on his "blast radius".

| # | Draft | He says | The camera | What arrives or moves |
|---|---|---|---|---|
| 1 | 6:03.0 | "The sixth rule" | starts wide on the dark wall and pushes IN on the badge | the badge RULE 6 OF 6 pops on "The" |
| 2 | 6:05.2 | "is a rule that adheres to a blast radius." | pulls BACK a little and RIGHT | the rule's name BLAST RADIUS lands beside the badge on "blast" |
| 3 | 6:06.3 | "A blast radius is how much damage" | travels DOWN and RIGHT to the empty wall below, pulling back | THE REPO drops in on "damage" |
| 4 | 6:08.4 | "an action does" | holds, drifting | a small action drops onto the far left on "action" and runs right, drawing the line, a small ring round it; it reaches the repo, which takes it with a nod |
| 5 | 6:09.5 | "if an agent gets it wrong." | FOLLOWS the big action RIGHT and pushes IN on the repo as it lands | the AGENT lands at the line's left end on "agent" and fires a big action; its ring, carrying the pill "blast radius", grows as it flies until, on "wrong", it swallows the repo: the repo shakes and burns red |
| 6 | 6:10.7 | "So an action with a big blast radius" | comes back IN and up | the damage fades; another big action leaves the agent on "action", slowly, its ring growing on "big blast radius"; the headline lands word by word: A big blast radius is |
| 7 | 6:12.9 | "gets refused" | pushes IN and right, past the agent, keeping the headline over the line | the shield drops onto the line between the agent and the repo on "gets"; the action hits it on "refused": REFUSED stamps on it, its ring collapses, impact ticks flash |
| 8 | 6:13.3 | "before it runs." | holds | the line beyond the shield fades to dashes: the action never reaches the repo; the headline ends: before it runs. |
| 9 | 6:14.8 | "A hook does that," | pushes IN and down on the shield | the plate BLAST RADIUS HOOK slides out under it on "hook" |
| 10 | 6:15.9 | "not a 'never do this' sentence" | pulls BACK and travels UP and LEFT, above the agent | the refused action drops away; the agent's instructions (a file) land; one line lights and types "never do this" on his words |
| 11 | 6:17.2 | (on "sentence") | a push IN, following | an action walks in from the left along the lit line and hops straight over it |
| 12 | 6:18.2 | "in the agent's instructions," | a push IN on the file | its name lands on his words: THE AGENT'S / INSTRUCTIONS; the action runs out of the file and down to the line |
| 13 | 6:19.0 | "It covers things like" | travels back DOWN to the hook, pulling back to the agent and the shield | the action reaches the shield and is stopped: REFUSED; the hook holds; it drops away |
| 14 | 6:20.6 | "force pushes," | FOLLOWS an action from the agent into the hook, pulling back to the hook and the space beside it | the action leaves the agent on "force"; it hits the shield: REFUSED; its line lands beside the hook, red cross first: force pushes |
| 15 | 6:22.2 | "deploys," | a small push | another action on "deploys", refused; its line: deploys |
| 16 | 6:23.0 | "posts into social media," | a small pull back | another on "posts": posting to social media |
| 17 | 6:24.5 | "spending money," | a small push | another on "spending": spending money |
| 18 | 6:25.9 | "and touching files that hold my secrets." | a small pull back | another on "touching": the files that hold my secrets |
| 19 | 6:28.1 | "And the hook protects itself." | travels DOWN past the plate, a small push | a cable drops from the plate on "hook"; the hook's own switch lands lit at its end on "protects" |
| 20 | 6:29.0 | (on "itself") | pulls BACK and LEFT | the agent's arm reaches down from the agent and round along the bottom, under the switch |
| 21 | 6:30.2 | "No agent can loosen what it refuses" | travels RIGHT along the arm and pushes IN on the list | the arm passes the switch and tries the list first: it grabs the last line on "loosen" and pulls it out; on "refuses" the line snaps back into place; the caption prints: no agent can loosen it, |
| 22 | 6:31.8 | "or switch it off." | travels LEFT and in, landing on the switch on "switch", then a slow push to the end | the arm whips back and grabs the switch; on "off" REFUSED lands on it and a red cross on the grabber, which recoils; the switch stays on; the caption ends: or switch it off |

Two choices Mike may not expect:

- He never says "repo" in this passage. THE REPO (the approved tile) lands on "damage": it is what the damage lands
  on. The first, small action drops onto the line from above on "action"; the AGENT itself lands on its own word
  ("if an agent gets it wrong") and fires the big one, so its first act on screen is the mistake.
- The action that walks past the lit line is the same one that is then stopped at the shield: the sentence did not
  stop it, the hook did ("the hook holds").

## D · CH5, hands and eyes (draft 9:34.0 to 10:05.8, 31.8 s, with the 2 s face scene in the middle)

What it replaces: the three rows of C22 (spine 568.00 to 599.75). The look is the approved night-kitchen system
(`assets/charts/C22.html`). Draft time = spine + 6.0 s. Code: `remotion/src/KitchenHandsWorld.tsx`,
`KitchenHandsCues.ts`.

Two things are new, both in the approved look. The kitchens stand side by side and GROW downward as things arrive
in them, so all three fit in one frame with every label readable. And his last sentence gets its own parts: two
rooms the tool is refused at (the approved still had nothing for it, so its cross only stamped twice).

| # | Draft | He says | The camera | What arrives or moves |
|---|---|---|---|---|
| 1 | 9:34.0 | "On a web project," | starts on KITCHEN 2, a slow push | kitchen 2 (a small room, mint outline) with its COOK inside |
| 2 | 9:35.6 | "an agent" | pushes IN on the cook | the cook's chip flares |
| 3 | 9:36.4 | "uses a command line tool" | a nudge LEFT | a terminal tile pops out beside the cook: A COMMAND LINE TOOL |
| 4 | 9:37.5 | "to start running its own copy of the site." | FOLLOWS a line DOWN as the kitchen opens | the kitchen grows downward; a browser window boots in it (the bar, then the page blocks, top to bottom); ITS OWN COPY OF THE SITE prints |
| 5 | 9:39.7 | "It logs in as a test user." | pushes IN on the login box | the TEST USER badge slides onto it |
| 6 | 9:41.7 | "It clicks," | a nudge DOWN to the button | the cursor glides in and clicks; a ring ripples out |
| 7 | 9:42.3 | "it types on a keyboard," | a nudge UP to the field | the field fills, letter by letter |
| 8 | 9:43.9 | "it takes screenshots" | pulls BACK and RIGHT | a camera lands beside the window and flashes; a white frame snaps round the window |
| 9 | 9:44.9 | "and it hands back the proof." | FOLLOWS the ticket UP to the cook | the PROOF ticket slides out of the camera and travels up to the cook |
| . | 9:45.8 | (his face: "I don't even open the site anymore.") | the world keeps running underneath | |
| 10 | 9:48.3 | "And because every kitchen" | big pull BACK | KITCHEN 1 and KITCHEN 3 slide in on the left and on the right, each with its cook |
| 11 | 9:50.1 | "is open on a different worktree," | pushes IN along the tops | the tag "its own git worktree" lands on each kitchen, left to right |
| 12 | 9:52.4 | "every kitchen gets its own running copy of the site" | pulls BACK as the kitchens open | kitchens 1 and 3 grow downward and a window boots in each |
| 13 | 9:54.3 | "on its own port" | moves DOWN to the new row | all three kitchens grow again; a plug lands in each, left to right |
| 14 | 9:55.2 | "in its own web browser." | a nudge RIGHT | a globe lands in each, left to right |
| 15 | 9:56.4 | "Those running copies of the site" | big pull BACK to all three | the three windows pulse |
| 16 | 9:57.9 | "get none of my secret keys." | tilts UP and pushes IN | MY SECRET KEYS drops in above the kitchens and its lock closes; three red lines reach down toward the kitchens and each is stopped by a cross; "none of them get in" prints |
| 17 | 10:00.1 | "And the tool refuses" | travels DOWN into kitchen 2, onto the tool | the tool tile flares |
| 18 | 10:01.3 | "to run in my own copy of the repo" | fast travel RIGHT across bare wall | a gold room lands, MY OWN COPY OF THE REPO; the tool arrives at its door and REFUSED lands on it |
| 19 | 10:03.1 | "or in any copy of the repo that holds any secrets files." | travels DOWN | a second room lands with a key file inside, A COPY THAT HOLDS SECRETS FILES; the tool arrives at its door: REFUSED |

## C · CH6, the correction (draft 10:27.5 to 10:41.8, 14.2 s)

What it replaces: the first row of C24 (spine 620.05 to 634.30). The look is the approved night-kitchen system
(`assets/charts/C24.html`). Draft time = spine + 7.5 s. Code: `remotion/src/KitchenFixWorld.tsx`,
`KitchenFixCues.ts`. The hand-drawn beat (WB7) still follows at 10:41.8, and C24's later 7 s on the mistake log
(draft 11:18.4) is not part of this passage.

One thing is new: the passage opens on an agent making a mistake (a red cross), and the next agent makes the same
one after it skips the sentence. It is why the sentence is the weakest fix, shown instead of stated.

| # | Draft | He says | The camera | What arrives or moves |
|---|---|---|---|---|
| 1 | 10:27.6 | "The last piece is when I" | starts on the dark wall, a slow push | an agent runs in from the left on a dotted trail; a red cross lands on its work |
| 2 | 10:28.9 | "correct an agent." | pushes IN | the pill MY CORRECTION lands beside it, hard |
| 3 | 10:29.6 | "The weakest fix" | travels RIGHT along a dashed arrow as it draws | the arrow carries its name: the weakest fix |
| 4 | 10:31.1 | "is a sentence" | lands on the file | a file drops in at the arrow's end; one line writes itself and lights |
| 5 | 10:32.0 | "in CLAUDE.md" | pushes IN on the lit line | the name CLAUDE.md lands on the file's head |
| 6 | 10:33.2 | "because the next agent" | pulls BACK to the file's left edge | a second agent enters from the left, a dotted trail behind it |
| 7 | 10:34.4 | "might skip over that sentence" | FOLLOWS the agent RIGHT | it hops over the lit line without stopping |
| 8 | 10:36.0 | "and just might not follow it." | FOLLOWS it out to the right | it runs on; the same red cross lands on its work |
| 9 | 10:37.5 | "So instead," | fast travel LEFT, back to MY CORRECTION | the pill pulses |
| 10 | 10:38.4 | "I type a command" | FOLLOWS a solid line DOWN | the line drops from the pill; a terminal lands at its end |
| 11 | 10:39.5 | "called make it a check" | pushes IN on the terminal | /make-it-a-check types, mint |
| 12 | 10:40.8 | "followed by the correction." | a slow push | the correction types in quotes; the caret blinks |

