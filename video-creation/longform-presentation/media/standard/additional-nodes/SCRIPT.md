# additional-nodes: SCRIPT

_The scripted standard video (`video-creation/longform-presentation/skills/script/script.md`) that keeps the promise
the last LangGraph video made: "those 4 steps become real LangGraph nodes". AI Engineering Simplified, for people
learning to be LangGraph developers: every LangGraph idea is named the way the code names it (the class, the method,
its arguments), with the code on a card (Mike, 2026-11-28). Every number and every LangGraph claim comes from
`RESEARCH.md` in this folder (section 3 holds the docs' and the source's own words). Target: 3 minutes at most (Mike,
2026-11-27)._

| Setting | Value |
|---|---|
| project | additional-nodes |
| channel | AI Engineering Simplified |
| silence | 800 ms min-silence, 300 ms left between sentences (the track preset) |
| enhance speech | on |
| vertical | on |
| short | on |
| music | a drone bed under the whole video, `constant-741-hz-meditation` (NOTES, "Music") |

_Silence and Enhance Speech confirmed by Mike on 2026-11-30 ("give me the WAV file so I can enhance it on Adobe
Podcast"); the vertical, the short and the drone bed named the same day, after the recording._

## PRODUCTION CONVENTIONS

The same tags as a long-form edited screenplay. This track uses 5 of them.

| Tag | Means |
|---|---|
| 🖥️ `[SCREENSHARE]` | spoken, on the screen share as filmed: the deck slide named in the note above it, with your webcam. Say it to the camera |
| 🗣️ `[COVER]` | spoken, while a card fills the whole frame. Your webcam is hidden, so you can read the line |
| 👤 `[FACE]` | spoken to the lens, on your full-camera OBS scene: switch to it before the line, back after it. The video centres your face. 1 face scene in this video, the open |
| 🎬 `[SHOW]` | what is on screen for the `[COVER]` lines above it. It starts with the card's name from the CARDS table; a dot and a second word, as in `subgraph.loop`, is the same card with a different part lit. Not spoken |
| 💬 `[NOTE]` | a note to you. Not spoken |

## CARDS

Code cards show the real code of `batch_graph.py` (commit `e37c9012`) and of LangGraph 1.2.10, the lit line full
bright and the rest dim.

| id | kind | shows | states | numbers |
|---|---|---|---|---|
| before | chart-still | System-design chart, BEFORE: the batch graph's nodes in a row, `lane2_build` opened up below them. Inside it, a thread pool takes each short through PLAN, IMAGES, IMAGE CHECK, BUILD. `loop`: a `for` loop arrow from IMAGE CHECK back to IMAGES, and ONE CHECKPOINT at the end of the node. A POINTER (cyan arrow + highlight) on `lane2_build` in `steps` only | steps, loop | 4 |
| supersteps | animated-chart | Animated system-design chart of super-steps. First SUPER-STEP 1 and SUPER-STEP 2 side by side: two parallel nodes run in super-step 1, the faster one finishes and waits, and super-step 2 starts only when both are done. Then it becomes 4 shorts in rows across 4 columns, PLAN, IMAGES, IMAGE CHECK, BUILD: short 3's plan bar runs long and the other 3 shorts sit waiting at the line before IMAGES until it finishes | | 1, 2, 4, 3 |
| subgraph-node | card | Code from `batch_graph.py`. On top, from `build_batch_graph`, the line `g.add_node("clip_build", build_clip_graph())` lit, its two arguments labeled NAME and WHAT IT RUNS, with the comment `# what it runs is a compiled graph`. Under it, from `build_clip_graph`, its 4 `add_node` lines (`plan`, `images`, `image_check`, `build`) and `return g.compile()`, with the label THE 4 STEPS ARE ITS 4 NODES. A POINTER (cyan arrow + highlight): `add-node` on `add_node` in `g.add_node(name, fn)`; `clip-build` on `"clip_build"`, with `build_clip_graph()` highlighted | add-node, clip-build | 4 |
| subgraph | chart-still | System-design chart of the subgraph `clip_build`: START, `plan`, `images`, `image_check`, `build`, END. `nodes`: the 4 nodes lit, with who does each under it: BUILDER AGENT, PLAIN CODE, VISUAL-QA AGENT, BUILDER AGENT. `loop`: the conditional edge after `image_check` lit, PASS to `build`, FAIL back to `images`, MAX 2 ROUNDS | nodes, loop | 4, 2 |
| send-code | card | Code. `class`: `from langgraph.types import Send` and the constructor `Send(node: str, arg: Any, *, timeout=None)`, with NODE: THE NODE TO RUN and ARG: ITS INPUT under the two arguments. `list`: the conditional edge after `lane2_build`, `_send_clips`, its line `return [Send("clip_build", {"clip": c, ...}) for c in plan["todo"]]` lit. A POINTER (cyan arrow + highlight) on `Send` in the import, `class` only | class, list | |
| fanout | animated-chart | Animated system-design chart, MAP-REDUCE: `lane2_build` fires one Send per short and 4 copies of `clip_build` appear stacked, each running its 4 nodes at its own pace (a slow one does not hold the others). Then each copy's row travels into `clip_results` through the reducer (`Annotated[List[dict], _add_clip_results]` printed beside it), and the 4 copies meet at `lane2_build_join`, which lights and checks every short on disk | | 4 |
| routing-code | card | Code from `build_clip_graph`: the line `g.add_conditional_edges("image_check", _after_image_check, ["images", "build", END])`, its 3 arguments labeled with the API's own names, SOURCE, PATH (THE ROUTING FUNCTION) and PATH_MAP; beside it the routing function `_after_image_check`, returning `"build"` or `"images"`. A POINTER (cyan arrow + highlight) on `add_conditional_edges` | | 3 |
| limits | chart-still | System-design chart, the `clip_build` runs side by side. `slots`: 4 SLOTS around plan, images and image_check, 2 SLOTS around build, each labeled `threading.BoundedSemaphore`, and off to the side `config={"max_concurrency": N}`: ONE NUMBER PER RUN. `more`: 2 more boxes light, THE BROWSER LOCK and READ THE DISK FIRST | slots, more | 4, 2 |
| check | card | THE CHECK, 4 rows: THE REAL BATCH GRAPH WITH FAKE AGENTS (69 CHECKS, AROUND 15 S) · PASSED ON THE OLD CODE, A CHARACTERIZATION TEST · PASSED ON THE NEW GRAPH · 6 BREAKAGES, 6 CAUGHT, MUTATION TESTING. One row lit per state | setup, old, new, mutants | 69, 15, 6 |
| crash | animated-chart | Animated system-design chart, 2 shorts in one run: short 1 finishes and its row is saved in the CHECKPOINTER box as PENDING WRITES; short 2 is killed in its build (a red X, the run stops). Then the resume: short 1 stays done, NOT RUN AGAIN, and only short 2 runs again to the end | | 1, 2 |

## CH1 - THE PROMISE

💬 `[NOTE]` Start the recording on the full-camera scene. Switch to the screen share right after this line.
👤 `[FACE]` My last LangGraph video ended with a promise: the 4 steps that build each short would become real nodes. Now they are.

## CH2 - THE BEFORE

🗣️ `[COVER]` Here's the before. One node, lane2_build, took every short through 4 steps: plan, images, image check and build.
🎬 `[SHOW]` before.steps: a system-design chart, BEFORE. The batch graph's nodes in a row, lane2_build opened up, a thread pool taking each short through the 4 steps. The 4 steps are lit, and an arrow points at lane2_build.
🗣️ `[COVER]` When the image check failed, a for loop sent it back. To LangGraph, all of it was one step, with one checkpoint.
🎬 `[SHOW]` before.loop: The for loop from IMAGE CHECK back to IMAGES lights, and ONE CHECKPOINT at the end of the node.

## CH3 - WHY NOT 4 NODES

💬 `[NOTE]` On screen: the deck slide Why Not 4 Nodes?
🖥️ `[SCREENSHARE]` The obvious fix is 4 nodes in the main graph, and that's the part that trips people up.
🗣️ `[COVER]` LangGraph runs in super-steps. Nodes that run in parallel share one super-step, and the next starts when they've all finished.
🗣️ `[COVER]` With 4 nodes, no short could start its images until every short finished planning. The slowest short holds up the rest.
🎬 `[SHOW]` supersteps: an animated system-design chart of super-steps. SUPER-STEP 1 and SUPER-STEP 2, the parallel nodes of the first both finishing before the second starts; then 4 shorts in rows across the 4 steps, short 3's plan runs long and the other shorts wait at the line.

## CH4 - THE SUBGRAPH

🗣️ `[COVER]` The fix is a subgraph. add_node, the StateGraph method that adds a node, takes a name and what to run, usually a function.
🎬 `[SHOW]` subgraph-node.add-node: code from batch_graph.py, the pair ("clip_build", build_clip_graph()) and the loop line g.add_node(name, fn), its arguments labeled NAME and WHAT IT RUNS, and under it the 4 add_node lines of the small graph. An arrow points at add_node.
🗣️ `[COVER]` clip_build is a node of the batch graph, and what it runs is a whole compiled graph, whose 4 nodes are the 4 steps.
🎬 `[SHOW]` subgraph-node.clip-build: The arrow moves to "clip_build", and build_clip_graph() is highlighted.
🗣️ `[COVER]` Agents plan, check and build. Since my last video, the images node is plain code.
🎬 `[SHOW]` subgraph.nodes: a system-design chart of the subgraph clip_build, START to END. The 4 nodes are lit, with who does each under it.
🗣️ `[COVER]` To run it once per short, I use Send, a class from langgraph.types: a node name plus that node's input, here clip_build and one short.
🎬 `[SHOW]` send-code.class: code, the import from langgraph.types and the constructor Send(node, arg). The two arguments are labeled, and an arrow points at Send.
🗣️ `[COVER]` A conditional edge can return a list of them, and LangGraph runs that node once per Send, in parallel, each run with only its own input.
🎬 `[SHOW]` send-code.list: The line return [Send("clip_build", ...) for c in plan["todo"]] lights.
🗣️ `[COVER]` So 4 shorts means 4 runs at once, and a slow short holds up nobody.
🗣️ `[COVER]` That's map-reduce: each run's row goes back through a reducer, the function that merges an update into the state. Then a new node, lane2_build_join, runs once and checks every short.
🎬 `[SHOW]` fanout: an animated system-design chart, MAP-REDUCE. lane2_build sends one copy of clip_build per short, 4 copies run at their own pace, then each row goes into clip_results through the reducer and the 4 copies meet at lane2_build_join, which lights.

## CH5 - THE LOOP IS AN EDGE

🗣️ `[COVER]` The retry is a conditional edge now. add_conditional_edges takes the source node, a routing function, and the nodes it may go to.
🎬 `[SHOW]` routing-code: code from build_clip_graph, the add_conditional_edges line, its 3 arguments labeled SOURCE, PATH and PATH_MAP, and the routing function beside it. An arrow points at add_conditional_edges.
🗣️ `[COVER]` After image_check, the routing function reads the state and returns a node's name: build on a pass, images on a fail, 2 rounds at most.
🗣️ `[COVER]` That's the evaluator-optimizer loop: one agent checks, another fixes.
🎬 `[SHOW]` subgraph.loop: The conditional edge after image_check lights: PASS to build, FAIL back to images, MAX 2 ROUNDS.

## CH6 - WHAT STAYS IN CODE

💬 `[NOTE]` On screen: the deck slide What Stays In Code.
🖥️ `[SCREENSHARE]` Not everything moved into the graph, and that's on purpose.
🗣️ `[COVER]` Up to 4 shorts work through the first 3 steps at once, but only 2 build, because rendering is heavy.
🗣️ `[COVER]` LangGraph's max_concurrency, a key in the run's config, is one number per run. So my 2 limits are semaphores, Python's BoundedSemaphore: a counter that lets only so many threads through.
🎬 `[SHOW]` limits.slots: a system-design chart, the clip_build runs side by side, 4 SLOTS around the first 3 steps, 2 SLOTS around build, each a BoundedSemaphore, and max_concurrency, ONE NUMBER PER RUN, off to the side.
🗣️ `[COVER]` The browser lock and the resume from disk stay in code too.
🎬 `[SHOW]` limits.more: THE BROWSER LOCK and READ THE DISK FIRST light.

## CH7 - THE PROOF

🗣️ `[COVER]` Before touching the code, I wrote a check: the real batch graph with fake agents, 69 checks in around 15 seconds.
🎬 `[SHOW]` check.setup: the card THE CHECK, 4 rows. The first row is lit: the real batch graph with fake agents, 69 CHECKS, AROUND 15 S.
🗣️ `[COVER]` It passed on the old code first. That's a characterization test: it pins down what the code does before you change it.
🎬 `[SHOW]` check.old: The row PASSED ON THE OLD CODE lights.
🗣️ `[COVER]` Then it passed on the new graph.
🎬 `[SHOW]` check.new: The row PASSED ON THE NEW GRAPH lights.
🗣️ `[COVER]` When I broke the new graph on purpose, 6 ways, it caught every one. That's the idea behind mutation testing.
🎬 `[SHOW]` check.mutants: The row 6 BREAKAGES, 6 CAUGHT lights.
🗣️ `[COVER]` One case kills the run mid-build. On the resume, the checkpointer's pending writes mean the finished shorts don't run again.
🎬 `[SHOW]` crash: an animated system-design chart, 2 shorts in one run: short 1 done, short 2 killed in its build, then the resume from the checkpointer.

## CH8 - THE CLOSE

💬 `[NOTE]` As recorded on 2026-11-30: both lines on the screen share (the close was planned as a face line; the graph ran on the batch evaa-again that morning, so the line changed). On screen: a plain end screen, the deck background with the channel name only (Mike, 2026-11-30).
🖥️ `[SCREENSHARE]` And just before recording this, I ran it on a real livestream.
🖥️ `[SCREENSHARE]` So if you're interested in my other LangGraph videos, check this playlist right here, or check this other playlist: AI Engineering Simplified, all you need to know to become a better AI engineer.

## NOTES

- **Code level (Mike, 2026-11-28).** The audience is people learning to be LangGraph developers, so each LangGraph idea
  is said the way the code says it: `Send` is a class from `langgraph.types` built from a node name and an input;
  `clip_build` is a node whose code is a compiled graph; `add_conditional_edges` takes a source, a routing function and
  the nodes it may go to; the reducer, `max_concurrency` and `BoundedSemaphore` are named as in the code. Each has its
  code card.
- **The promise it keeps.** langgraph-updates ended on "And after that, those 4 steps become real LangGraph nodes."
  This video is that "after that". It names no other video by title.
- **It ran; never "it's faster".** It ran on a real livestream on 2026-11-30, the morning of the recording (batch
  `evaa-again`, 5 of 5 shorts built and published; `RESEARCH.md`, section 5). The scheduling is the same as before, so
  the video claims no speed change.
- **Not "4 nodes in the main graph".** The 4 nodes live in the subgraph; the batch graph gained 2 nodes
  (`clip_build` and `lane2_build_join`).
- **The images node is plain code.** The last video said an agent made the images; that changed the evening it was
  recorded, so CH4 says it in one sentence.
- **Scenes:** 1 face scene (the open), 4 screen-share lines (CH3, CH6, and both CH8 lines), everything else a card:
  3 animated charts (supersteps, fanout, crash; Mike, 2026-11-30), 3 system-design chart stills and 4 cards (3 of
  code, and THE CHECK). No whiteboard.
- **Pointers (Mike, 2026-11-30, after delivery):** "when I mention a node ... there's nothing on the screen to point to the node that I'm talking about". 5 cyan arrows + highlights where he names one: `lane2_build` (before.steps), `add_node` and `clip_build` (subgraph-node, now 2 states), `Send` (send-code.class), `add_conditional_edges` (routing-code).
- **The look: dark mode** (Mike, 2026-11-30: "We seem to be doing a lot of these LangGraph videos in dark mode").
- **The deck for the screen-share lines:** recorded over an empty deck area, so the slides are painted in after the
  cue, the livestream-aws way: Why Not 4 Nodes? (CH3), What Stays In Code (CH6), and for CH8 a plain end screen, the
  deck background with the channel name only (Mike, 2026-11-30). The same pass blanks the crypto channel's Premium
  Membership box (top right, above the webcam), which was on for the first part of the take (Mike, 2026-11-30).
- **Music.** A drone bed under the whole video (Mike, 2026-11-30), picked from the analysed catalog:
  `constant-741-hz-meditation` (Outside The Sky, never used before, 227 s, so a 3:29 video needs no loop; the calmest
  drone in the catalog). Mixed after the render by `drone_bed.py`, 17 LU under the voice; its YouTube license code
  goes in the description.
- **Spoken names:** lane2_build is "lane 2 build", clip_build is "clip build", lane2_build_join is "lane 2 build join",
  image_check is "image check", add_node is "add node", add_conditional_edges is "add conditional edges",
  langgraph.types is "langgraph dot types", max_concurrency is "max concurrency", BoundedSemaphore is "bounded
  semaphore".
- **Terms** (`RESEARCH.md`, section 4): super-step, subgraph, compiled graph, `Send`, map-reduce, reducer, conditional
  edge, routing function, checkpointer, pending writes and `max_concurrency` are LangGraph's own words; semaphore
  (`threading.BoundedSemaphore`), characterization test and mutation testing are standard computing terms;
  evaluator-optimizer is Anthropic's name for the pattern.
- **Recording:** a hotkey for each OBS scene (full camera, screen share). Switch in the pause between lines, never
  mid-word: the cue step fails a `[FACE]` line that is not on the full-camera scene.

## Whisper mishears

One line per correction, wrong -> right, no timecode (applies everywhere). The word JSON stays as Whisper wrote it; the
short's captions apply these at caption build (`video-creation/longform-edited/skills/longform-to-short/longform-to-short.md`,
"A presentation project").

- "LandGraph" -> "LangGraph"
- "Landgraf" -> "LangGraph"
- "playing code" -> "plain code"
- "boundless semaphore" -> "bounded semaphore"
- "old cold" -> "old code"
- "check pointer's" -> "checkpointer's"
