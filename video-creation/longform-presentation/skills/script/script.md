# longform-presentation / script: the SCRIPTED option of a standard video (format 4)

**What this skill is:** a standard presentation video (`../../longform-presentation.md`, format 4) can be made two
ways, chosen when the video is started:

- **FREE TALK** (the format as it has always been): Mike talks from the slides and a notes doc, a handful of moments
  get one overlay inside the deck area. Nothing here applies; `../card-overlays/card-overlays.md` is the whole skill.
- **SCRIPTED** (this skill, Mike 2026-11-14): Mike reads a light `SCRIPT.md`. Every spoken line is a
  **COVER** scene (a deck card, a system-design chart still or an animated chart fills the WHOLE frame and hides the
  recording, his webcam and the membership box included), a **SCREEN-SHARE** scene (the recording as filmed) or, at
  most three times a video, a **FACE** scene (his full-camera OBS scene, his face centred; 2026-11-22, "Face scenes" below).
  Most of the runtime is covered; a handful of screen-share scenes play as filmed. Still one ffmpeg final render, no
  Remotion comp, no draft.

**Status: v1 built 2026-11-14; clip-evals (2026-11-17) was the first real video. Face scenes added 2026-11-22 (below),
not yet run on a real recording.** The lint, the cue step and the cover-run render were
tested on pieverse's script, transcript and cards (History, below). The pre-recording half (the script written to
this format, the cards built full frame by the shared builders) has not been exercised yet: the first real
video is the proof, and whatever it teaches goes back into this file.

**Why it exists:** pieverse (2026-11-14) was a simple video (cards, 2 animated charts, 1 system-design chart, no music,
no effects) built in the longform-edited graph, where it took most of a day: planning documents, an asset stage after
the recording, a Remotion comp, a draft and a final render. Here the cards exist BEFORE Mike records, the script
says which card covers which line, and the render is one pass.

## The questions asked AT THE START (never defaulted silently, never asked after the spine is cut)

1. **Free talk or scripted?** (this skill only when scripted)
2. **The silence definition.** The track preset is 800 ms min-silence with 300 ms left between sentences
   (`../desilence/desilence.md`). Any other definition (pieverse: 600 ms, 300 ms left) is Mike's number, given now.
   Keep some of the residual BEFORE the next word, never all of it after the sentence: a tail-only residual clipped
   the "S" of "Stake" on pieverse; the preset's 200 ms after + 100 ms before already does this.
3. **Enhance Speech: on or off?** On = the WAV handoff and the remux of format 4 (`../card-overlays/card-overlays.md`
   procedure step 1).

There is NO question about where a cover goes (Mike, 2026-11-14: "If I say scripted, the implication is that we're
going to have screen-share scenes and we're going to have cover scenes"): a cover always fills the whole frame. A card
beside the webcam is free talk's layout, never a scripted cover. v1 was first built with a `covers: full | deck-area`
header setting; he took it out the same day, so do not bring it back.

There is NO question about animated charts either (Mike, 2026-11-25, livestream-aws: "I think it is ok, like this.
especially for the AI Engineering channel. maybe if I want it on this track for a specific video, i can mention when i
start the project"). Every chart is a `chart-still` with states (a cross-fade per state) by default. An
`animated-chart` (or a `whiteboard` beat) goes in the CARDS table only when Mike names it when he starts the project;
never proposed unasked, never swapped in after the cards are built.

The answers go into the `SCRIPT.md` header table, so every later step reads them from the file. In scripted mode the
script REPLACES format 4's notes doc (`<p>-notes.docx`): everything he says is in the script, so no notes doc is built.

## The extras: the vertical cut, the short, the YT post (Mike, 2026-11-15)

Three things Mike may or may not want on top of the 16:9 video, each on its own, exactly as on pieverse and
future-of-software-engineers ("I may or may not ask for the vertical conversion, the short, and/or the YT post"):

| extra | header row | what it is | status on this track |
|---|---|---|---|
| the VERTICAL cut | `vertical` `on` / `off` | the whole video at 1080x1920, same cues, same audio | **built** (`cover_runs.py --vertical`, below) |
| the SHORT | `short` `off` / `on` (= 30) / seconds 15 to 60 | a ~30 s vertical cut with captions and the "watch the full video" outro | **built** (2026-11-17): the longform-edited short lane takes this project by its folder, cut from the delivered vertical (`run.py short --project "<the project folder>" [--seconds 30]`, `video-creation/longform-edited/skills/longform-to-short/longform-to-short.md` "A presentation project"); needs the vertical cut first (the lint warns when `short` is on and `vertical` off) |
| the YT post | `yt post` `on` / `off` | the promo carousel, once the video is LIVE | **built**: the longform-edited lane takes this project by its folder (`run.py ytpost --project "<the project folder>" --url <link>`, `video-creation/longform-edited/skills/yt-post/yt-post.md`); the queue follows the channel the video is live on (an AI Engineering Simplified video lands in `schedule-tweets/data/ai-yt-posts.json`, the dashboard's AI YouTube Posts tab). First end to end run: clip-evals, 2026-11-17 |

- **They are NOT a question.** He names them when he starts the video ("scripted, with a vertical and a YT post"), or
  he names none. A row that is missing is `off`. Never ask about them, never build one he did not name.
- **He can still ask later**, after the video is delivered, for any of them. Naming the vertical UP FRONT only changes
  WHEN its cards are built: together with the 16:9 cards, before he records, so the vertical costs one more render
  and no rebuild. Asked for later, its cards are built then.
- The rows go in the `SCRIPT.md` header under the four settings; `cue_script.py` copies them into `cues.json`, the
  cue report and the last line of `cover_runs.py` name what is still owed, so a named extra is not forgotten.

### The vertical cut

The SAME `cues.json` rendered a second time at 1080x1920. Nothing of the 16:9 is touched.

- **`[COVER]` scenes: the vertical card set.** Every card, every state and every animated-chart page is built a second
  time, NATIVE VERTICAL (1080x1920), by the same builders, from the same CARDS worklist and the same `RESEARCH.md`,
  with the same file names, into `assets/vertical/cards/`, `assets/vertical/diagrams/`, `assets/vertical/charts/`.
  Brief the builder with 1080x1920 as its frame and the 16:9 card as the reference for content, never for layout: the
  card is re-composed for a tall frame (the title wraps, the rows stack, a chart is drawn tall), the lower third kept
  light (a phone's interface sits there). Never a scaled, cropped or letterboxed 16:9 card
  (`video-creation/longform-edited/skills/vertical-repurpose/vertical-repurpose.md` section 1 is the standard).
  `visual-qa` clears every file. `cover_runs.py --vertical --step check` lists every file still missing.
- **`[SCREENSHARE]` scenes: re-stacked.** A 16:9 recording cannot ship as filmed in 9:16, so the slide area goes across
  the top at full width and the webcam sits centred under it (never enlarged past 1.5x: it is small in the recording
  and goes soft). The membership box is left out. The two rectangles default to the standard recording layout (slide
  area x 0 to 1464, webcam x 1466+, y 400 to 1080); on any other OBS layout pass `--deck-rect` / `--cam-rect`. The AI
  Engineering Simplified layout puts the webcam at x 1371 (clip-evals, langgraph-updates): pass `--deck-rect
  0,0,1371,1012` (the default's aspect, clear of the webcam; the default showed a 90 px strip of the webcam beside the
  slide on langgraph-updates, 2026-11-23). **Open
  the layout proof** (`_qa/<VERTICAL>-layout-proof.png`: both rectangles drawn on a real frame, beside the frame they
  make) before delivering: a wrong rectangle shows there as a sliver of the webcam in the slide or a cut-off face.
- **The render:** `python skills/card-overlays/cover_runs.py "media/standard/<p>/overlays/cues.json" --vertical`
  (check, build, render, QA, leak check; `../card-overlays/card-overlays.md`, "Cover runs"). Output
  `<p> VERTICAL-v1.mp4`, the spine's audio stream-copied, the same frame count as the spine. No captions (the 16:9 has
  none either).
- A fix round that changes a card changes BOTH sizes: rebuild the card in both folders, re-run both renders.

## The flow

| # | Step | Who / what | Output (in `media/standard/<p>/`) |
|---|---|---|---|
| 1 | Research | as format 4 (`RESEARCH.md` is the only number source; a coin follows `video-creation/skills/coin-research/coin-research.md`) | `RESEARCH.md` |
| 2 | The script | written to the format below and FOR THE EAR ("Written for the ear"; no dedicated agent yet: the main loop writes it), `lint_script.py` must PASS, **the cold read must come back with nothing lost** (`cold-read.md`), then **Mike gates it** | `SCRIPT.md`, `_qa/cold-read/` |
| 3 | The deck, the cover cards, the charts | the deck as format 4. Deck cards: one still per card and per state, by the shared `slide-builder` agent (`.claude/agents/longform-edited/`) briefed with the full 1920x1080 frame as its frame, the CARDS table as its worklist, `RESEARCH.md` as its only number source and `assets/cards/` as its output folder (not yet exercised on this track). `chart-builder` for a chart still and for an animated chart's time-driven page, briefed as in `card-overlays.md` but with the full frame as its frame. `visual-qa` clears every file | `<p>.html`, `assets/cards/`, `assets/diagrams/`, `assets/charts/` |
| 4 | Mike records | the screen-share scene, reading the script; the full-camera scene for each `[FACE]` line (Recording notes) | `raw/<timestamp>.mkv` |
| 5 | The spine | exactly format 4's: defumbler agent (a scripted read has retakes), the silence pass with the definition from the header, the Enhance Speech handoff + remux when on, transcribe. **No blackout** (he is on screen in every uncovered frame by design). With `[FACE]` lines the preset keeps every pause inside a face scene on its own ("Face scenes") | `spine/` + `<final spine>.medium-words.json` |
| 5b | The clips (only when the script has `[INSERT]`) | the clips are captured earlier (`../clip-insert/clip-insert.md`); `clip_insert.py bake` splices them into the FINAL spine at the end of the set-up line and writes the `+clips` spine, its shifted words JSON and `overlays/inserts.json`. Steps 6 and 8 then use the `+clips` files | `spine/<stem>+clips.mp4`, `overlays/inserts.json` |
| 6 | Cue | `cue_script.py`: every line's window, the ad-libs, **the number check**, the face scenes (`--spine` required when the script has `[FACE]` lines) | `overlays/cues.json`, `overlays/CUE-REPORT.md` |
| 7 | Record-day numbers | any figure that drifted since the research is re-pulled into `RESEARCH.md` and its card rebuilt BEFORE the render (pieverse: the price, the circulating count and the perp volume had all moved by the recording day) | the cards |
| 8 | Cover runs + the render | `../card-overlays/cover_runs.py`: check, one clip per run, `cards.json`, the unchanged `card_overlays.py` render, the QA sheet and the leak check | `overlays/runs/`, `overlays/cards.json`, `<p> FINAL-vN.mp4`, `_qa/` |
| 8b | Music (only when the header names a bed) | `../music-bed/drone_bed.py` on the step-8 render (render it with `--out "../<p> NOMUSIC.mp4"`): the picture stream-copied, the bed 17 LU under the voice, ducked under the clips; the track's YouTube license code goes in the description | `<p> FINAL-vN.mp4` |
| 9 | Deliver | as format 4 (the absolute path; Mike uploads) | |
| + | The extras he named ("The extras", above) | `vertical`: its card set is built at step 3 beside the 16:9 one, then `cover_runs.py ... --vertical` after step 8. `yt post`: `run.py ytpost` once the video is live. `short`: `run.py short --project "<the project folder>"` after the vertical | `assets/vertical/`, `overlays/cards-v.json`, `overlays/runs-v/`, `<p> VERTICAL-vN.mp4`, `yt-post/` |

Steps 6 to 8 are three commands (paths as the track doc writes them, from `video-creation/longform-presentation/`):

```
python skills/script/lint_script.py "media/standard/<p>/SCRIPT.md"
python skills/script/cue_script.py "media/standard/<p>/SCRIPT.md" --words "media/standard/<p>/spine/<final spine>.medium-words.json" --spine "media/standard/<p>/spine/<final spine>.mp4"
python skills/card-overlays/cover_runs.py "media/standard/<p>/overlays/cues.json"
```

v1 is run by hand, in this order; there is no graph and no run-queue integration yet. The run-clip build and the
render are video work: start them only on an idle run queue (`video-creation/skills/run-queue/run-queue.md`).

## `SCRIPT.md`: the format (a longform-edited screenplay, with less in it; skeleton `SCRIPT.reference.md`, gate `lint_script.py`)

**The header:** a title line, then one settings table with these rows: `project`, `channel`, `silence`
(the definition in words), `enhance speech` (`on` or `off`), and under them only the extras he named: `vertical`,
`short`, `yt post` ("The extras", above; a missing row is off). No `covers` row: the lint fails one.

**`## CARDS`:** one table row per card: `id | kind | shows | states | numbers`.
- `id`: plain words that say what the card is, joined by `-` (`what-it-is`, `supply`, `price-line`; letters, digits,
  `-`, `_`). Never a letter and a number (`D1`, `C1`): Mike reads these names on every `[SHOW]` line. It is the file name:
  `<id>.png`, a state is `<id>-<state>.png`, an animated chart is the page `<id>.html` (the lint fails two names that
  would be the same file).
- `kind`: `card` (a deck card), `chart-still` (a system-design chart: nodes, arrows, labeled flows, never a table),
  `animated-chart` (a time-driven page, `../card-overlays/card-overlays.md` kind `clip`), `whiteboard` (a hand-drawn beat,
  15 to 25 s: the shared `whiteboard-builder` agent designs it and writes its Remotion scene, `chunked_render.py --comp <Comp>
  --no-audio` renders it at 1920x1080 to `assets/whiteboard/<id>.mp4`, `visual-qa` clears it; `cover_runs.py` plays it as a
  clip that starts at its window and holds its last frame, or is cut at the window. One clip, no states. Mike 2026-11-25:
  the `neon-ink` pen on longest-bear; the pen is his pick per video).
- `states`: a comma list when the card changes while he talks (the next row lit, the next node spotlit); empty
  otherwise. A state is named for what is lit (`total, circulating, locked`), never `s1, s2, s3`. An animated chart
  has no states: it is one clip.
- `numbers`: every figure the card prints. Each one must exist in `RESEARCH.md` (the lint warns when it does not).

**It is written like a longform-edited screenplay (Mike, 2026-11-16).** The first real script came to him in a format
of its own (the card named inside the tag, `[COVER H1]`, bare tags, `## SLIDE` headings) and he could not tell what he
was looking at: "I guess I just don't understand why we want to make this file any different." There was no reason, so
there is no second format: the same tags, written the same way (the emoji, then the tag in code ticks, a gray chip in
the Markdown preview), under the same `## CH<n> - <TITLE>` headings. A script only carries LESS than a screenplay.

**`## CH<n> - <TITLE>`:** a chapter of the script: the spoken lines, in order, one line per spoken sentence or two.
(`## SLIDE <n> - <title>`, v1's heading, is still read.)

| The line starts with | It means |
|---|---|
| 🖥️ `[SCREENSHARE]` | Spoken. He says the line over the recording as filmed. Nothing is overlaid. |
| 🗣️ `[COVER]` | Spoken. He says the line while a card fills the whole frame. The tag carries NO card name. |
| 🔵 `[FACE CIRCLE]` | Spoken. A `[COVER]` line in every way, `[SHOW]` line included, with his webcam face in a circle at the bottom right while he says it ("Face circles"). |
| 👤 `[FACE]` | Spoken. He says the line to the camera on his full-camera OBS scene; the video centres his face ("Face scenes"). At most 3 face scenes a video (raised from 2 on 2026-11-25; a scene = consecutive `[FACE]` lines), a sentence or two each. |
| 🎬 `[SHOW]` | Not spoken. What is on screen for the `[COVER]` lines ABOVE it, back to the previous `[SHOW]` line, `[SCREENSHARE]` line or heading. It starts with the card, then a colon: `<card-id>: what it shows`, or `<card-id>.<state>: what is lit` (a cross-fade from the state before). |
| 💬 `[NOTE]` | Not spoken. A note or a direction to Mike. |
| 🎞️ `[INSERT]` | Not spoken. `[INSERT]` CLIP-<NAME>: what plays. Third-party clips, each with its OWN voice, spliced in right after the spoken line ABOVE it ("Clip montage", below): that line is the set-up and must end its sentence; the recording pauses, the clips play full frame, the recording resumes. One per video for now. |
| `(parentheses)` inside a spoken line | A direction inside the line. Never spoken, never cued. |

- **Every `[COVER]` line has a `[SHOW]` line under it** before the scene changes: the `[SHOW]` line is where the tools
  read which card and which state cover those lines (the cue step is code, so the name has to be exact; it is the one
  thing a screenplay's `[SHOW]` line leaves to the reader). Lines that share a card and a state sit together above ONE
  `[SHOW]` line; a new state gets its own `[SHOW]` line, the way a screenplay writes `C1: spotlight ...` per line.
- **The first `[SHOW]` line of a card says what the card is** (`the card THE SUPPLY, 3 rows`, `a system-design chart
  of ...`, `code from <file>, <function>`, `JSON, one line of ...`) and then what is lit; the later ones say only what
  changes. Mike reviews the script from these lines, without cross-reading the CARDS table.
- **A `## PRODUCTION CONVENTIONS` table of the tags the script uses opens the file**, under the settings table (the reference has
  it), as a screenplay's does.
- What a `[SCREENSHARE]` scene should have on screen is a `[NOTE]` (a `[SHOW]` line with no `[COVER]` line above it
  fails).
- **Spread the `[SCREENSHARE]` scenes through the script** (Mike, 2026-11-16: the first draft of clip-evals went from
  CH1 to CH15 without one, "there may be too few", and he had 5 added across CH2 to CH14). Not one per chapter: one
  every few chapters, a single line each (a sentence or two he says to the camera: a chapter's opening question, its
  punch line, a caveat), on that chapter's deck slide. Pick a line whose card state has another line, so no card or
  state loses its only line.

Consecutive `[COVER]` lines under one `[SHOW]` line are one card window; a new card or state starts where its first
line starts. Prose under any other `## ` heading (`## NOTES`, open questions, the do-not-air list) is a note, never
spoken. What the lint enforces: every spoken line tagged, only the tags in this table, at most 3 face scenes (a face scene of
more than about 25 words is a warning), every tag written with its emoji and in code ticks, every `[COVER]` line covered by a `[SHOW]` line, every `[SHOW]`
card and state listed in the table and every listed card and state used, no two names that would be the same still
file, no em dash, and Mike's spoken-word rules. The word rules are NOT copied into this track: the lint runs every line
through the longform-edited screenplay gate (`video-creation/longform-edited/skills/doc-reference/lint_screenplay.py`),
so the two tracks cannot drift apart (contractions, "just cannot", "around" before a number, numbers and years as
digits, no "honest" lead-in, no dollar sign, and since 2026-12-04 that gate's rule 20, the sentence shapes written for
the eye: "Written for the ear", below). The emoji are that gate's own table too.

Not in a `SCRIPT.md`, because this track does not have them yet: a chapter map, budgets, beat signposts, music plans,
a `## CLIP-INSERTS` table, title cards, and the tags `[SAY-EXACT]` and `[VERIFY]`. (`[INSERT]` is here since 2026-11-25,
one montage, "Clip montage".) If a script seems to need more than that, the video belongs in `longform-edited/`.

## Written for the ear (Mike, 2026-12-04: "A lot of times, I'm trying to decipher your phrasing")

Architecture-decisions is why this section exists. Mike recorded 9 chapters from a lint-clean script, then stopped at
the evals chapter: "it is overload with data and lacking an explanation", "a blurb without prior context", "if I'm
explaining this to somebody in person, are they going to be wondering what the hell I'm talking about?" Over the two
days before, he had asked what "points" were, what "the batch graph" meant, which "file" he could open, what "the
prompt" was, and whether "label" and "verdict" were two things. Every line was correct. Every line was written for a
page, by a writer who already knew the system and so could not tell what needed explaining.

**The rule is `persona/persona.json`, `spoken_voice.written_for_the_ear`** (10 points, his own rewordings as the
examples; `word_choice_rules` beside it for the words he does not say). Read it before writing a line. In one breath:
a line is heard once, by someone who does not know the system. So the subject comes first, one idea per sentence, the
setup before the result, every term (the project's own words included) gets its own plain sentence, one name for one
thing, and numbers one comparison at a time. And THE POINT FIRST (the persona's point 11, the same day: "it seems we like to
beat around the bush without getting straight to the point ever"): a chapter about something he has opens with what he
has and how many ("I have 10 guardrails. 6 of them check what the AI outputs ..."), counted from the code or the record,
then how it works. The cold read's section E checks it.

**Two gates, both BEFORE the script goes to Mike:**

1. **`lint_script.py` FAILS the shapes code can see** (the screenplay gate's rule 20, `ear()`): a sentence over 30
   words, a card label said as speech ("Routing: ..."), a dropped-word formula ("I didn't, because ...", a sentence that
   opens "Not ..."), more than 3 figures in a sentence or 5 on a line. On a script that is already being recorded (a
   master in `raw/`) they only WARN; every WARN on a line still to be recorded is fixed all the same.
2. **The cold read** (`cold-read.md`): a fresh agent with no context reads ONLY the spoken words (`spoken_text.py`)
   as a first-time listener, and reports every line it could not follow, every term used before it was explained and
   every figure with no meaning. Fix, lint, read again with a NEW agent, until a round has nothing lost. Code cannot
   do this half: not one of the lines Mike asked about would have failed the lint for its meaning.

**What the hand-off to Mike says:** that the cold read ran, what its last round found, and the word count
(`spoken_text.py` prints it per chapter). A clearer script is a longer one: on Architecture-decisions CH6 to CH19 went
from 2,040 to around 3,580 words when they were reworded and cold-read. He is told the new runtime, never surprised by it, and an
explanation is never cut to win the time back (he cuts a chapter himself when he wants it shorter, as he did with CH10
that day).

**Sizing a script to a runtime (measured 2026-12-05, cost-alert-system).** On AI Engineering Simplified a scripted read
runs at around 2.5 words a second in the finished video (livestream-aws: 927 spoken words in 388.4 s, 2.39;
additional-nodes: 542 in 208.9 s, 2.59), not pieverse's 2.96 (a crypto video cut at 600 ms). So 7 minutes is around
1,050 spoken words and 8 minutes is around 1,200. The first cost-alert-system draft was sized with 2.96, and Mike was
told 7:45 for a script that would have run past 9 minutes. Before quoting a runtime, measure the last 2 videos on the
same channel: the `spoken_text.py` word count of each `SCRIPT.md` over the `ffprobe` duration of its FINAL.

**Rewording a chapter he has ALREADY RECORDED needs a new take.** Look in `raw/` and in OBS's output folder for a
recording first (a take can exist, or be running, before it is moved into `raw/`; an edit made mid-take never makes
it into the take). Say it on the chapter's first `[NOTE]` line and in the reply, and keep the script as he read it beside the new one (`SCRIPT.before-<what>.md`) until the spine is cued: if
he keeps his take, the chapter goes back to the words he said.

| What he said | The line as first written | The line now |
|---|---|---|
| "what is points?" | 2 runs of the same prompt can land up to around 17 points apart on one batch. An impression can't see that. | So I ran the same prompt twice on the same livestream. The first run scored 100%, because every pick was a clip I'd kept. The second run scored 83.3%, because one of its picks was a clip I'd killed. |
| his own rewording | The main score is precision: of all the clips it proposed, the share I kept. | The main score is precision, which is the share I kept of all the clips it proposed. |
| "what is meant by batch graph?" | (the word was never explained) | Everything I make from one livestream is a batch, and the graph that runs a batch is the batch graph. |
| a card label said as speech | Routing: each slice goes to its own model and effort. | The second pattern is routing, where each kind of work goes to the model that fits it. |
| a definition packed between commas | It's all plain code, not a guardrail framework, a library of ready-made checks that wraps a model. | All of these guardrails are plain code that I wrote. The alternative is a guardrail framework, which is a library of ready-made checks that you wrap around a model. |
| "overload with data" | Before I versioned the prompt, I kept 62 of 75 picks, 82.7%. The version before the current one: 28 of 28, with recall at 93.3%. The current one: 15 of 15. | Before evals, the clip picker proposed 75 clips and I kept 62. That's a precision of 82.7%. (then one line per prompt version) |

## Recording notes

- **The screen share with the webcam for the whole take**, as every standard video, **except the `[FACE]` lines**:
  switch OBS to the **full-camera scene** (the one longform-edited is recorded on) just before a `[FACE]` line, say it
  to the lens, and switch back before the next line. A hotkey for each scene makes it one key press. Switch in the
  pause, never mid-word: the cue step fails a `[FACE]` line that is not on the full-camera scene.
- **Every `[SCREENSHARE]` line is recorded with its slide on screen.** That scene ships as filmed. (On pieverse the
  screen-share scenes were recorded over an empty deck area and painted in afterward; nothing here paints.)
- During `[COVER]` lines the picture does not matter: it is hidden. He can read.
- **A `[FACE CIRCLE]` line is said to the camera, on the same screen-share scene** (no OBS switch): his webcam is in the picture.
- Read the lines as written, numbers above all. A reworded line still cues; a number said differently from the
  script is caught by the cue step but cannot be fixed without a re-record.
- A spoken instruction ("cut that out", "go again") is followed and removed by the defumbler, as in every track.

## Face scenes (Mike, 2026-11-22: "a few screenshare scenes, and up to 2 face scenes"; cap raised to 3 on 2026-11-25, longest-bear: a free-flowing explanation to the camera)

v1 left them out because nothing would centre one. Now a `[FACE]` line is Mike on his full-camera OBS scene, and the
video zooms and centres his face there exactly as longform-edited does, inside the same single ffmpeg render.

- **Why a full-camera scene and not the webcam of the screen share:** the webcam in a standard recording is about
  550 x 680 px and already soft; filling a 1920x1080 frame from it is about a 3.5x zoom. The full-camera scene is the
  whole camera picture, and the centring zoom on it is about 1.5x (the same as longform-edited's).
- **Found in the picture, never typed in** (`face_scenes.py`): the full-camera scene does not fill the 16:9 canvas,
  so it has black pillar bars down both sides; every screen-share layout has the webcam against the right edge. A
  frame with both edges black and live picture in the middle is a face frame, frame-accurate on the file's own
  timestamps. Tested 2026-11-22: exact to the frame on a spliced test spine (screen share, the AI vs ML full-camera
  take, screen share), zero false windows over the whole JCT FINAL (crypto layout) and the 18-minute clip-evals
  spine (AI layout). On a new OBS layout, run `python skills/script/face_scenes.py "<spine>" --measure --proof
  <png>` and look before trusting it.
- **The silence pass** (step 5): the preset sees the `[FACE]` lines in `SCRIPT.md`, finds the face scenes in its
  input and keeps every pause between the first and the last word of each (Mike's longform-edited rule, "the face
  scenes are intentional"; over 2.5 s is still dead air, cut to 0.45 s). `--no-face-pauses` turns it off.
- **The cue** (step 6) saves the face windows in `cues.json` and checks every `[FACE]` line against them: a line not
  on the full-camera scene FAILS (`--allow-face-mismatch` if Mike accepts it); a full-camera window with no `[FACE]`
  line is a flag. Section 5b of `CUE-REPORT.md` lists both.
- **The render** (step 8): `cover_runs.py` measures ONE crop for all the face windows (`face_scenes.measure`, the
  longform-edited solver `measure_face_reframe.solve`: face on the horizontal centre, eye line about 40% down, a small
  gap above the hair, the bars out of frame; scale 1.0 to 1.6), saves it in `overlays/face-reframe.json`, previews in
  `_qa/face-<n>-reframed.jpg`, and writes `face_reframe` into `cards.json`. `card_overlays.py` crops and scales the
  recording inside those windows, under the cover cards, in the same encode. A cover over a face scene simply hides
  it. **Open `_qa/<FINAL>-face-proof.png`** (the crop drawn on each window, beside the frame it makes).
- **The vertical cut:** the same windows, cropped 9:16 to his full height and centred on his face (about 1.8x,
  `overlays/face-reframe-v.json`), never the re-stacked screen-share layout.
- **A cover run that meets a face scene cuts, it does not fade** (`cover_runs.py`, 2026-11-25, livestream-aws): the
  recording under a run's 0.3 s fade-out is still the screen share up to the OBS switch, so a fade ghosted the slide
  and the webcam in before the face. A run ending within 0.5 s of a face window's start (or starting within 0.5 s of
  its end) gets `fade_out` / `fade_in` false in `cards.json`, the way a clip insert does.
- **Not done:** a punch-in or a transition into a face scene (it is a hard cut, the OBS switch itself), captions,
  a background swap.

## Face circles (`[FACE CIRCLE]`; Mike, 2027-01-01: "It's for any videos: if we want a face circle scene, we have the tag")

His webcam face in a circle over a cover that keeps playing: first on quantum, then over the board on strange-bitcoin. Until
feature-map it was a `[NOTE]`, which no tool reads. The tag is the same in a longform-edited screenplay
(`video-creation/longform-edited/screenplay.md`, Convention 3).

- **Mike picks the lines.** Never add a circle he didn't ask for. It is not a `[FACE]` scene and doesn't count toward their 3.
- **It is a cover line.** It sits above a `[SHOW]` line like any other, and it never ends a cover run: the card or the board
  underneath carries on through it.
- **The look:** `rl-face-circle` in `video-creation/assets/effects/library.json` (440 px across, 56 px from the right and bottom
  edges, a thin white ring, a 0.4 s pop). Behind him is his webcam as filmed, unless he asks for the robot lab.
- **The circle follows his face** (Mike, 2027-01-01: "going forward on a normal basis, just to follow my face like in Quantum"):
  never a fixed crop of the webcam. After `cue_script.py`, on the final spine, run
  `python video-creation/skills/face-circle/face_circle.py "<final spine>.mp4" --cues "<project>/overlays/cues.json" --cam x,y,w,h`:
  one clip a circle in `assets/face-circles/`. `cover_runs.py` fails while a circle has no such clip at its times.
  How it works: `video-creation/skills/face-circle/face-circle.md`.
- **The bottom right corner stays empty** under it: the `[SHOW]` line says so, and the card's builder is told.
- **When:** `cue_script.py` writes `face_circles` into `cues.json` (section 5d of the report): from the line's first word to its
  last one, lines back to back as one circle. The pop-in sits in the pause before the first word.
- **Who draws it:** the builder of the clip underneath, in its Remotion scene (a board, a whiteboard beat), from
  `assets/face-circles/face-circles.json` and its clips. `cover_runs.py` does NOT draw it: it prints a FLAG per circle,
  so look for each one in the FINAL. Over a still card or an animated chart nothing draws it yet, so the lint warns.
- **The vertical cut** needs the circle drawn again in the vertical clip, where its builder leaves room.

## Clip montage (`[INSERT]`; Mike, 2026-11-25, longest-bear)

A few short clips of OTHER people, each with its own voice, spliced into the video: longest-bear's "everybody was calling for
the bear market to be over" followed by 4 or 5 well-known people saying it. Tool: `../clip-insert/clip_insert.py`; the
doc is `../clip-insert/clip-insert.md` (the rules, the capture, the splice). In short:

- **Script:** the line above `[INSERT]` is the set-up, ends on a full stop, and says what the clips will show; he never reads
  what the clips say. The line after it carries on. The `[SHOW]` card before the insert and the one after it are separate
  cards (an animated chart that spans the montage is two cards, `<id>` and `<id>-2`, the second starting where the first
  ended).
- **Pipeline:** research the clips (a clips file for Mike's pick, nothing downloaded before he picks) -> capture each with
  `capture_clip_insert.py --no-caption` into `assets/clip-inserts/<ID>-<n>-<slug>.mp4` -> AFTER the spine is final (and
  Enhance Speech remuxed) `clip_insert.py bake` splices them into the spine and writes the shifted words JSON + `inserts.json`
  -> `cue_script.py` on the `+clips` spine and words (`--inserts` is read from `overlays/inserts.json`) -> `cover_runs.py`.
- **On screen:** the clips play full frame as the spine's own picture (no cover, no card over them); the covers on either side
  meet them with a hard cut. A bed (`drone_bed.py`) ducks 14 dB under them.
- **No names, no captions** (Mike, longest-bear: "no names and no captions"): the longform-edited rule that burns who / where
  / when onto a clip is NOT used here. The video never names a speaker and never says anyone was wrong; the line before and
  after are Mike's own. Names stay in the private clips file.
- **Who:** anyone with a recognizable name or face who is newsworthy: crypto influencers, news anchors, exchange and company
  executives, fund managers, politicians. Prefer 16:9 clips with the speaker's own shot (a vertical clip is pillarboxed).
- **Honesty:** a clip is never trimmed to change what the speaker meant; the claim the video makes about them ("two months
  ago, everybody was calling...") must be backed by the dated clips themselves.
- **Not built for it:** the vertical cut, the short and the YT post (the montage is 16:9 only; a vertical would need its own
  re-framed clips). Say so when Mike asks for either on a video that has one.

## After the cue: reading `CUE-REPORT.md`

- **Section 1, numbers he said differently.** The reason the script exists. A card prints the sourced figure, never
  the spoken one, so each row is a voice-against-card disagreement for Mike to rule on (re-record the line, or leave
  it). Whisper can mishear a number: listen at the timecode before raising it.
- **Section 2, lines he did not say.** A missing `[COVER]` line has no window, so the cue FAILS. If Mike dropped the
  line, re-run with `--allow-missing`. If he said it in other words, pin it: `--pin <script line>=<seconds>`.
- **Section 4, ad-libs.** An ad-lib inherits the scene of the line before it (the card stays up; under a screen-share
  line the recording keeps playing). When an ad-lib should already show the NEXT card (a bridge sentence into the
  next point), pin the next line's start onto it.
- Pins are saved in `overlays/cue-pins.json` and re-applied on every run. The word JSON is never edited.

## Rules

- **In scripted mode a COVER hides the webcam and the CTA by design (Mike, 2026-11-14).** This is the one exception
  to `card-overlays.md`'s "Never over the webcam or the CTA" and "Only over the SLIDESHOW" rules. A free-talk standard
  video keeps both rules.
- **The recording never shows inside a cover run.** A new card is composited over the previous card, never over the
  recording; the leak check in `cover_runs.py --step qa` proves it on the rendered file, and a FAIL is not delivered.
- **Every product or service term is introduced the first time it is said (Mike, 2026-11-24, livestream-aws).** A
  viewer who never heard of it must not have to search for it: the line says what is done today, then the service
  that would do it, and one plain sentence on what that service is ("Today, ffmpeg makes the low-bitrate master. On
  AWS, that's MediaConvert, Amazon's video converter."). The card prints the same plain description under the name.
  His words, on the first draft's "MediaConvert makes the low-bitrate master. Rekognition finds my face...": "I had to
  search for what those words were ... Everything AWS related needs at least a one sentence introduction." A term
  said again later needs no second introduction. The introductions cost words, so budget for them when sizing a
  script to a runtime. **The cloud itself is not such a term (Mike, 2026-12-06, cost-alert-system):** "AWS" is said
  bare, never "AWS, Amazon's cloud" ("Everybody knows what AWS is"). The services on it still get their sentence.
- **Every spoken line is written for the ear, and the script is cold-read before Mike's gate (Mike, 2026-12-04).**
  "Written for the ear", above: the persona's rule, the lint's rule 20 and `cold-read.md`. A script that only passed
  the lint has not been checked for whether a listener can follow it.
- **A card prints the sourced figure.** Never a number copied from the voice-over, never a number known to be wrong.
- **The audio is the spine's, stream-copied**, exactly as format 4. Two optional steps change it, both Mike's per video:
  the clip montage (clips with their own audio are spliced into the spine BEFORE the cue) and a drone music bed
  (`../music-bed/drone_bed.py`, AFTER the render, the picture stream-copied; "The drone bed" in `music-bed.md`).
- **Animated charts play from t = 0 at the start of their window, at their own speed, and hold their end state.** The
  page must hold still past its last moment. It is built before the recording to an estimated window (the line's
  word count at about 3 words a second: pieverse ran 1,104 words in 373 s); when its moves must land on words,
  re-time the page after the cue
  (`CUE-REPORT.md` section 6 gives the real window) and re-run `cover_runs.py`.
- **A fix round** = edit the script, a pin, a card file or the spine, then re-run the same commands. Unchanged runs
  are kept (each run clip carries a signature of its cards and its window), so only what moved is rebuilt before the
  one render. A new `-vN` in `--out` per delivery.
- No em dashes in anything written for this option.

## Not in v1 (each is a decision for a later version, not an oversight)

- (Built 2026-11-22, "Face scenes": full-camera FACE scenes, at most 2, centred in the ffmpeg pass.)
- (Built 2026-11-25, longest-bear: whiteboard beats as a card kind, one clip montage (`[INSERT]`), a drone music bed.)
- The cover blackout, transitions between scenes beyond the fade in and out of a run, sound effects, captions,
  Envato or AI b-roll, an ELEVATOR bed or an intro sting (the coding format's `music_bed.py`).
- A cover that leaves the webcam visible (a card inside the deck area): that is free talk's layout. A scripted cover
  always fills the whole frame.
- A dedicated script-writing agent, a LangGraph, the run queue, a draft render.
- **The short WITHOUT the full vertical** ("The extras"; only the cards its spans use rebuilt vertical). The short off a
  delivered vertical is built (2026-11-17, the longform-edited short lane, see "The extras").
- In the vertical cut: captions, a blurred or branded fill beside the webcam, the membership box, and an automatic
  measurement of the two rectangles (they are defaults or flags, confirmed on the layout proof).

## Files

| file | role |
|---|---|
| `script.md` | this doc |
| `SCRIPT.reference.md` | the lint-clean skeleton of a `SCRIPT.md` (a made-up coin, fake numbers) |
| `script_common.py` | the one `SCRIPT.md` parser, shared by the lint and the cue step |
| `face_scenes.py` | the ONE face-scene detector + the measured face crop ("Face scenes"): `python face_scenes.py "<spine>" [--measure] [--vertical] [--proof <png>]` -> `FACE-SCENES windows=N total=<s> [crop=w:h:x:y scale=<s> centered=true\|false]`; imported by `cue_script.py`, `cover_runs.py` and the desilence preset |
| `lint_script.py` | the format gate: `python lint_script.py "<SCRIPT.md>" [--research "<RESEARCH.md>"]` -> `SCRIPT-LINT PASS\|FAIL lines=N covers=N screenshares=N faces=N cards=N fails=N warns=N` |
| `spoken_text.py` | only the words Mike says, numbered with the script's line numbers, and the word count per chapter: `python spoken_text.py "<SCRIPT.md>" [--from CH<n>] [--out <file>]` -> `SPOKEN-TEXT lines=N words=N chapters=N`. The cold reader's input and the runtime note's source |
| `cold-read.md` | the cold read: the procedure and the brief for the fresh agent that reads the script as a first-time listener ("Written for the ear") |
| `cue_script.py` | the cue step: `python cue_script.py "<SCRIPT.md>" --words "<words.json>" [--spine "<spine.mp4>"] [--out-dir <overlays>] [--allow-missing] [--allow-face-mismatch] [--pin LINE=SECONDS]` -> `SCRIPT-CUE PASS\|FAIL lines=N kept=N changed=N missing=N adlibs=N number_mismatches=N runs=N faces=N`. Its parts, one job each: `cue_refusals.py` (why a script can't be cued yet), `transcript_words.py` (what he said), `script_aligner.py` (script words to transcript words), `line_spans.py` (where a line's words begin and end), `adlibs.py`, `line_windows.py` + `window_check.py` (each line's window, and what is wrong with them), `cue_lines.py` (a line's record and status), `number_check.py`, `cue_runs.py`, `face_check.py`, `face_circles.py` (when his face is in the circle), `cue_report.py`, `cue_labels.py` (how a time and a card are written), `spine_length.py` (ffprobe) |
| `../clip-insert/clip_insert.py` | the clip montage ("Clip montage"): `python clip_insert.py bake "<SCRIPT.md>" --spine "<final spine>" --words "<its words.json>"` -> `<spine>+clips.mp4`, `<stem>+clips.medium-words.json`, `overlays/inserts.json`; machine line `CLIP-INSERT PASS\|FAIL` |
| `../music-bed/drone_bed.py` | the drone bed under the finished video: `python drone_bed.py "<video without music>" --out "<FINAL>" [--track tissue-healing-285-hz] [--under 17]` -> `DRONE-BED PASS\|FAIL` |
| `../card-overlays/cover_runs.py` | the cover runs, the render and the QA (documented in `../card-overlays/card-overlays.md`, "Cover runs"); `--vertical` = the vertical cut from the same cues |

## Defaults chosen for v1 (2026-11-14; change them here and in the code together)

- `SCRIPT.md` lives at the project root; spoken lines only under `## CH<n>` headings (2026-11-16: the screenplay's
  heading and tags; v1's `## SLIDE` heading is still read, v1's `[COVER <card>]` tag is not).
- A cover is always the full 1920x1080 frame; card stills and chart pages are built at that size.
- A window starts up to 0.3 s before its first word, never before the previous word ends, and runs to the next
  line's window. A video that opens on a `[COVER]` line is covered from its first frame.
- A line is KEPT at 85% of its words matched, CHANGED down to 34%, MISSING under that. An ad-lib is 4 or more
  transcript words no line covers.
- `number_mismatches` in the machine line counts lines where he said a DIFFERENT number; a number only left out or
  only added is listed below them and not counted.
- A missing `[COVER]` line fails the cue until `--allow-missing` or a pin.
- Card stills are looked up in `assets/cards/`, then `assets/diagrams/`, then `assets/charts/`.
- Inside a run: a new card enters over 11 frames (0.93 to 1 scale with alpha, the look of a `card_overlays.py`
  still) over the previous card; a new state of the same card cross-fades over 6 frames; an animated chart fades in
  over 11 frames. Run clips are near-lossless intermediates (libx264 crf 10, yuv444p, a keyframe every half second)
  in `overlays/runs/`.
- A run that starts on the video's first frame or ends on its last gets no fade there (two opt-in keys on the
  `cards.json` entry; `card_overlays.py` behaves exactly as before when they are absent).
- The leak check fails a frame under 30 dB against its run clip.
- The extras (2026-11-15): a missing header row is off; `short on` means 30 s. The vertical frame is 1080x1920; a
  screen-share scene is the slide area at full width from y 60, a 24 px gap, the webcam centred under it at up to 1.5x,
  on the deck's `#0a0c10`. Standard layout: 1080x796 of slide, then a 668x1000 webcam. The vertical card set lives in
  `assets/vertical/` under the same names; its run clips in `overlays/runs-v/`, its spec in `overlays/cards-v.json`.

## History

- **2026-12-04, written for the ear and the cold read (Architecture-decisions; Mike: "A lot of times, I'm trying to
  decipher your phrasing. How can we stop this from happening going forward?").** The rule went into the persona
  (`spoken_voice.written_for_the_ear`), its mechanical half into the screenplay gate as rule 20 (`ear()`, a FAIL here,
  opt-in `--ear` there) and the rest into `cold-read.md` + `spoken_text.py`. Tested the same day: the script as it stood
  before the rewording, linted as a fresh script, fails 26 times (5 of them in the chapters already recorded); the
  reworded CH6 to CH19 fail 0; `SCRIPT.reference.md` passes; the longform-edited screenplay gate prints the same line
  as before without `--ear`.

- **2026-11-25, whiteboard cards, the clip montage and the drone bed (longest-bear; Mike: "show a montage of four or five
  clips of people saying we're in a new bull market", "a Drone music track", "some whiteboarding", "no names and no
  captions").** Tested on a 31 s fixture (a real spine, synthetic cards, a synthetic whiteboard beat, two synthetic clips,
  one vertical): lint PASS, `clip_insert.py bake` PASS (929 spine frames + 165 clip frames = 1,094, video and audio 36.6 s,
  splice in a -79 dB pause), cue PASS (the covers end at the splice and restart after the clips), `cover_runs.py` PASS
  (whiteboard beat cut at its window, 1,094 frames out = in, leak check 35.8 dB, hard cuts at the clips),
  `drone_bed.py` PASS (bed 17 LU under the voice, ducked 14 dB under the clips, picture frames equal). The lint's FACE
  cap went from 2 to 3 the same day. No real recording has run through any of it yet.

- **2026-11-14, built and tested on pieverse data (no real scripted recording yet).**
  - Cue: pieverse's screenplay as scripted (61 spoken lines, 22 cards) against the final spine's transcript (1,104
    words), 0.3 s: 38 lines kept, 20 reworded, 3 missing (the two OKX lines Mike cut on camera and the sign-off he
    did not say), 4 ad-libs, 8 cover runs, and **2 numbers said differently: 1.61 and 1.6 billion read as 1.78 and
    1.7 billion, and "170 thousand" read as "170 million"** (the error nobody caught until the transcript review).
  - Render: 45 s, 1920x1080 (two runs, seven card windows: a state change, a card change, an animated chart, a
    screen-share gap): run clips 40 s in all, most of it the animated chart's 171 browser frames (a 14 s run of stills
    alone builds in 8 s), the `card_overlays.py` render 14 s (3.7x real time), the QA sheet and leak check about 10 s.
    Every interior frame of both
    runs matches its run clip at 49.5 dB or better (the recording against the same clip: 17.7 dB at most), the
    screen-share gap matches the spine at 52.7 dB or better, output frames 1,350 = the spine's 1,350.
- **2026-11-15, the extras and the vertical cut (Mike: "we need to do it ... it has to be optional, and I can say it
  upfront").** Tested on the same 45 s pieverse fixture and on 8 s of JCT, no real scripted recording yet.
  - Vertical render of the fixture: 1080x1920, 1,350 frames = the spine's 1,350, both runs rebuilt at the vertical size
    (the animated chart's page through `html_clip.py` at 1080x1920), leak check PASS on 37 samples (38.7 dB at
    worst), about 50 s for the 45 s. **The vertical cards in that test were PLACEHOLDERS** (the 16:9 card pasted on a
    tall page) to prove the mechanics: a real video's vertical cards are built native by the builders, which this
    track has not exercised (the builders did it for pieverse's short, 2 cards, inside the longform-edited lane).
  - The layout proof caught the fixture's own layout: pieverse was recorded on another OBS scene (webcam from x 1370,
    546 px wide, over an empty slide area), so the default rectangles left a sliver of the webcam in the slide pane.
    That is the proof doing its job; a standard recording uses the defaults.
  - The stacked screen-share frame on a real standard recording (JCT, 8 s through `card_overlays.py` with a `layout`
    and no cards): the slide across the top, the webcam under it, clean edges, 240 frames in and out.
  - The 16:9 path is unchanged: the fixture's FINAL re-rendered with the edited tools has the same picture checksum.
  - The YT post lane (`ytpost_graph.py`) now reads a presentation project (`<p> FINAL-vN.mp4`; `SCRIPT.md`, the cue
    report, the transcript and `RESEARCH.md` in place of AS-RECORDED / DATA). Checked at function level on JCT and
    pieverse; not yet run end to end on a presentation video.
- **2026-11-22, face scenes (Mike: "we held off on the idea that we could add a face scene because we needed to
  center it ... up to 2 face scenes").** `[FACE]` lines on the full-camera OBS scene, found in the picture, centred
  with the longform-edited solver in the one ffmpeg pass, both 16:9 and vertical; the preset keeps face-scene pauses.
  Tested end to end on a 16 s spliced spine (clip-evals screen share, the AI vs ML full-camera take, screen share; a
  3-line script, 1 face scene, 1 cover): lint PASS, cue PASS with the face line on the 6.00 to 10.00 s window, 16:9
  render 480 = 480 frames, crop 1282x720 (x1.5) centred, the first face frame and the first screen-share frame after
  it both exact; vertical render 480 = 480 frames, crop 604x1076 (x1.78) centred; leak checks PASS. A `[FACE]` line
  moved onto the screen share FAILS the cue (0.28 s of 3.30 s on the camera scene); 3 face scenes FAIL the lint.
  clip-evals (no face scenes) re-checked unchanged: lint PASS, cover-run check PASS, the render graph text the same.
  First real video: langgraph-updates (AI Engineering Simplified).
- **2026-11-17, the YT post end to end on clip-evals (Mike: a queue "specifically for the AI engineering simplified
  channel").** The lane now queues by the channel the live video is on; clip-evals (live on AI Engineering Simplified)
  became the first row of `schedule-tweets/data/ai-yt-posts.json`: 10 slides, visual-qa PASS on the second build
  (the face still and two image slides fixed, `video-creation/longform-edited/skills/yt-post/yt-post.md`).
