# BROLL-PLAN: 70x clip 1 `evaa-70x-major-lambo-territory` (full)

Stage 1 (PLAN) written 2026-12-02 by remotion-builder. The batch graph generates the images from `broll-images.json`,
`visual-qa` checks them, and stage 2 builds from them. Nothing in this stage is generated, composed or rendered.

- Title: "We're at a 70x on EVAA. Another 10x on Top of This Is Major Lambo Territory"
- Spine: `shorts/70x/render-assets/evaa-70x-major-lambo-territory.mp4` (the GOP-staged copy of `-final.mp4`), 1080x1920,
  nominal 25 fps, video 31.280 s and audio 31.276 s. The stream decodes only **778** frames over 31.28 s (VFR: about 4
  frames are held at desilence joins). `render_short.py` renders at **30 fps** (`FPS = 30`), so stage 2 builds
  **`durationInFrames` 938** (31.267 s; "territory." ends at 31.06) and passes `--expect-frames 938`. Eyeball the joins
  in frame QA.
- Captions: built from `whisper-words.json` with the canonical builder (montserrat), after the STT fixes below. Public
  dir: `video-creation/shorts/70x/render-assets`.
- Batch image code **`70x1`**: every file is named `broll-70x1-*`. Sibling clips use `70x2` / `70x3`. When this plan
  was written, `render-assets/` held only the three spines, so no names clash.
- Scoped directives (`clip_directives.py --batch 70x --clip 1`): **none (0 of 0)**. The full coverage budget applies,
  with no exemption.
- **Measured seam = 854.** A row-gradient scan at t 2 / 8 / 16 / 25 / 30.5 gives the 853/854 edge on every frame, so the
  screen-share content zone is **1080 x 854** and the webcam sits below it. Pass `seam: 854` to `BrollLayer`.
- Accent colours: EVAA electric indigo **`#3400EC`** (sampled from `evaa.png`) for EVAA beats and card frames, GREEN for
  the multiples (70x, 10x), GOLD for dollars and Lambos, RED for the degen / rug beat.
- **No-duplicate note.** Same-topic EVAA batches that shipped recently already used these concepts. `evaa-again`: an
  indigo EVAA-decal Lamborghini on a rooftop helipad, an arena monument, a rocket in a wasteland, a reservoir tower, an
  express elevator, a coin surfing a wave, a hamster in a cardboard rocket. `evaa-ath`: two Lambos racing up a chart
  ramp, a six-Lambo showroom with the emblem on the back wall, a cracked copper coin, a mega-bubble, a beanstalk, a vault,
  a miner, a bullet train, a volcano, a zigzag arrow, a LAB flask geyser, a coin staircase, powder kegs, a cube tower,
  casino chips. **This clip's concepts do not repeat any of them:** a garage UNVEILING (cover), a SUMMIT monument with
  roped climbers (hook), a car snapping a gold ribbon into a golden land, a RUG PULL at a trench, an HOURGLASS whose
  sand forms a Lambo, a golden CITY packed with Lambos under the emblem signal (climax), and a ROCKET overlay.
  **The sibling worklists were checked at plan time** (`70x2`: LAB flask cover, astronaut kid riding a candlestick to the
  moon, tortoise, stopwatch overlay, LAB past target, LAB mouse; `70x3`: paychecks, dividend tree, a Bitcoin sun over a
  city, trophy overlay). There are no name clashes. B5 moved off "emblem as a rising sun over a city" because of
  `70x3`'s climax. No image here is lime-green, since that is LAB's colour in `70x2`.

## Base content zone (measured from frames of the spine; detail in `_qa/plan/`)
| t (s) | content zone (upper 854 px) |
|---|---|
| 0.00-~4.3 | CoinMarketCap **RITUAL** page: RITUAL chart, Ritual Markets table, and the search dropdown open from ~2 to ~3.5 while he types EVAA. **Off-message** (a different coin during "look what we did with EVAA"). |
| ~4.3-5.4 | The EVAA page loading ("Loading data", blank chart). Off-message. |
| ~5.5-31.28 | CoinMarketCap **EVAA Protocol** page, chart set to **Mkt Cap / All**. The line runs flat, then **hockey-sticks** to **292.08M** (chart x ~200-810, y ~130-440; the price tag sits at x ~760-807, y ~150-175; "+355.65% (All)" is at the top left). The CMC AI row is at y ~525-595 and the "EVAA Protocol Markets" table at y ~640-854. The right column holds Social Insights, X posts and an ad; the left rail holds the stats. Brief hovers: a CMC nav mega-menu drops over the chart at ~6.6-7.3, and a chart tooltip shows at ~19. **This chart IS the 70x receipt.** |
| whole clip | A pinned stream-chat banner, **"@SalCaponeGaming: What's your approach to the trenches recently?"**, sits at x ~0-600, y ~705-780. |

Face zone: he looks down with a **hand over his mouth at ~10** ("terrified for your life"), a reaction the B3
content-zone beat leaves visible. He grins at ~18-22 ("buying a Lambo"). His **head is down (only hair shows) at ~28-29.8**,
which the B5 full-screen covers. He looks back toward the camera for the closing "Major Lambo territory." (30.1-31.06),
which stays on the base.

**Caption band, for stage 2 to measure:** the default capY 815 (band ~765-865) runs into the banner's bottom edge
(≤780) and the seam. The `evaa-ath` builds on this same webcam moved captions to **capY ~1000** (the bare wall and lamp
shade between the seam and his hair). His hair top sits at y ~1040-1070 here, so check it at the frames where he leans
forward.

## Transcript notes for the stage-2 caption build
STT fixes from the clip-plan `stt_caption_fixes`, each checked against THIS clip's words:
- "Ava." (2.66-3.02) -> **EVAA.**
- "D" + "-Gen" (6.48-6.68 and 11.34-11.78) -> **degen** (a token merge, so it shows on screen).
- "rub" (12.66-12.88) -> **rug**.
- "a hundred dollars" (8.28-9.16) is already correct here. "another 10x" (25.90-26.64) is already correct here (no stray "the").
- **"So let's talk in major Lambo territory." (27.70-29.82):** the clip plan says he says "So we're talking major Lambo
  territory" and asks for confirmation by ear. Caption "so we're talking major Lambo territory" only if the caption
  verify on the render agrees. Otherwise put it in `needs_review` with the timestamp.
- "because man you just you're at a 70x" (21.56-23.80) holds a restart ("you just, you're"). Stage 2 decides collapse vs
  as-spoken under the canonical stutter rules. "70x" is a 0.70 s word (23.10-23.80).
- Word gaps: the largest is **0.76 s (19.72-20.48)**, a real breath after "in the long run,". The next largest is 0.54 s
  (3.02-3.56). Nothing suggests omitted speech, but still run the caption verify on the final render.
- The first word is "Just" (0.00-0.42), as the clip plan hoped ("Just keep accumulating").

## Reference gate (run LIVE: `ls schedule-tweets/images/reference/`, 2026-12-02, 51 entries)
| project / brand | named in the clip? | bucket | action |
|---|---|---|---|
| **EVAA** (EVAA Protocol) | yes: "look what we did, man, with EVAA" (2.66), and "this one" / "this thing" for the rest | lesser-known WITH a reference on disk: **`evaa.png`** (three white slanted slabs stacked into a stylized E on an electric indigo `#3400EC` square) | Every EVAA-branded image (**T, B1, B5**) is generated WITH the ref attached and carries the visual-qa-proven EMBLEM SHAPE block. No "EVAA" lettering is generated: the emblem IS the brand, and generated lettering garbles. Stage 2 keys the real emblem from `evaa.png` in code for the cover pill and the cards. |
| **Lamborghini** ("Lambo", said 4 times) | yes | WELL-KNOWN non-crypto brand | Named explicitly in the prompts (T, B2, B4, B5). No reference is needed. The cars' own small bull badge is allowed. |
| TON | no. EVAA runs on TON (`toncoin-ton.png` exists), but the TON line was cut from this clip | n/a | no beat, no image |
| RITUAL, CoinMarketCap, Aster, SalCaponeGaming (chat) | shown on the base screen only, never said | n/a | shown by the base. Nothing is generated. |

## Budget
Zone and full-screen image beats: **5**. B1 2.20 + B2 1.96 + B3 2.24 + B4 1.84 + B5 2.34 = **10.58 s of 31.28 s = 33.8 %
b-roll, 66.2 % base** (bands 25-35 / 65-75). Stage-2 retimes may trim beats but must not extend them: the band ceiling
is 10.95 s. Full-screens: **2** (hook at 1.30, climax at 27.62; the firm cap is 3), 26 s apart, so a base flash cannot
happen. Also planned: 1 alpha overlay over the base (O1, which does not count as zone coverage), 3 code-drawn number
cards over the base (K1-K3, which do not count either), and the frame-0 cover.
**Images to generate: 7** (5 beats + 1 overlay source + 1 cover).

**Aspect choice (deliberate):** the content zone is 1080 x 854 (1.26:1). The three CONTENT-zone images (B2, B3, B4) are
requested as **3:2 landscape**: cover-fit shows ~84 % of the width and all of the height, and each prompt keeps its
subject in the central band and out of the top 15 % (the platform top-tab area). The full-screens (T, B1, B5) are 9:16
vertical. Their emblem sits in the upper third, and the 40-55 % height band is kept free of key detail because the
captions sit there. O1 is square, on black.

The longest base stretches are all deliberate, and the EVAA chart shows in each:
- **13.54-20.40 (6.86 s):** the "$1,000, not terrified, wait a year" line over the live chart, with K2 under it.
- **5.46-11.30 (5.84 s):** the EVAA page arrives, and he sets up the degen contrast with K1.
- **22.24-27.62 (5.38 s):** THE RECEIPT. "You're at a 70x" lands over the hockey-stick chart, with K3 and the O1 rocket
  leaving its tip on "another 10x on top of this".

## Beats (times are seconds on the final spine; at 30 fps, frame = t x 30)
| # | t in-out (s) | spoken line | mode | visual | file (render-assets/) | ref |
|---|---|---|---|---|---|---|
| T | frame 0 only | (cover) | thumb | Garage UNVEILING. A silver cover sheet slides off a gleaming electric-indigo Lamborghini (scissor doors up, low hero angle), with gold confetti and sparks. The real EVAA emblem is a big glossy white 3D sign on the dark wall behind the car. Everything is in the bottom 55 %, and the top 45 % is empty dark space for the CODE-DRAWN title (suggested: small indigo "EVAA" pill with the keyed emblem + huge GREEN "70X" + white "ANOTHER 10X ON TOP?" + GOLD "MAJOR LAMBO TERRITORY"). Never a multiple he did not say (no "700x"). | `broll-70x1-thumb.png` (9:16) | evaa.png |
| base | 0.04-1.30 | "Just keep accumulating." | base | him on cam with the RITUAL page above. Brief: frame 1 starts on the base (rule 5). | - | - |
| B1 | 1.30-3.50 (in at the 1.24-1.32 dip; out in the 3.02-3.56 gap) | "Look what we did, man, with EVAA." | **FULL (hook)** | SUMMIT: the EVAA emblem stands as a giant glowing white 3D monument on a snowy mountain top at sunrise, above a sea of clouds, with gold fireworks. A roped team of faceless climber silhouettes has just reached it, arms thrown up ("look what we did"). | `broll-70x1-hook-summit.png` (9:16) | evaa.png |
| B2 | 3.50-5.46 (HARD in from B1; out in the 5.42-5.50 gap) | "We're in Lambo territory right now." | content | Crossing into the territory: a pearl-white Lamborghini with an indigo underglow races left to right and snaps a glowing gold ribbon stretched across a desert highway. Behind it is dull grey desert; ahead of it is a glowing golden land. It covers the off-message RITUAL/loading screen. | `broll-70x1-lambo-ribbon.png` (3:2) | - |
| base | 5.46-11.30 | "And it's easier than a degen play. It's not like you put in a hundred dollars and you're terrified for your life" | base (+ K1) | the EVAA page arrives (~5.5) and the hockey-stick chart shows. His hand-over-mouth reaction at ~10 stays visible below. | - | - |
| K1 | 8.40-11.26 | "...a hundred dollars and you're terrified for your life" | code card (lower band) | a RED-framed card. Label "DEGEN PLAY" + big RED "$100" pops on "hundred" (8.46), and a small RED "TERRIFIED" tag pops on "terrified" (9.50). | code | - |
| B3 | 11.30-13.54 (in on the "this / degen" boundary at 11.34; out in the 13.48-13.60 gap) | "...that this degen play is going to rug tomorrow." | content | RUG PULL at the trench: a faceless silhouette clutching one plain banknote stands on a cheap red rug at the edge of a muddy trench. The rug is yanked out from under them by a rope from the shadows, and coins spill under stormy red light. No logos at all. | `broll-70x1-rug-trench.png` (3:2) | - |
| base | 13.54-20.40 | "This one you can put in a thousand dollars and not be terrified and wait over the course of the year. And in the long run," | base (+ K2) | the live EVAA chart: "this one" is ON SCREEN | - | - |
| K2 | 14.84-18.16 | "...a thousand dollars and not be terrified and wait over the course of the year." | code card (lower band) | an indigo-framed card (the keyed EVAA emblem at its left). Big GOLD "$1,000" pops on "thousand" (14.90), a GREEN "NOT TERRIFIED" line pops on "not" (15.82), and a white "WAIT A YEAR" line pops on "wait" (16.88). It leaves in the 17.96-18.20 gap. | code | - |
| B4 | 20.40-22.24 (in at the end of the 19.72-20.48 breath; out after "because" at the start of "man") | "you're buying a Lambo because" | content | HOURGLASS: a gold-framed hourglass whose upper bulb has almost emptied its glowing indigo sand. In the lower bulb the sand has sculpted itself into a gleaming gold miniature Lamborghini ("in the long run"). | `broll-70x1-hourglass-lambo.png` (3:2) | - |
| base | 22.24-27.62 | "man you just, you're at a 70x and the chances are that this thing is going to do another 10x on top of this." | base (+ K3 + O1) | **THE RECEIPT**: the EVAA Mkt Cap / All hockey-stick chart. The chart area (y < 450) stays clear of cards. | - | - |
| K3 | 23.06-27.56 | "...a 70x ... another 10x on top of this." | code stamp (lower band) | big GREEN "70X" stamps on "70x" (23.10). At "another" (25.90) a second line slides in under it: "+ ANOTHER 10X" in GREEN, landing on "10x" (26.20). Never "700x". It leaves before B5. | code | - |
| O1 | 25.80-27.56 | "...do another 10x on top of this." | alpha overlay (~260 px wide x ~340 px tall; flame tail at the chart's spike tip near x ~745, y ~170, flying up and to the right toward the top edge; clear of the K3 band) | a glowing white-and-gold rocket with a neon-green flame trail on pure black. Stage 2 converts it alpha-from-luminance. The rocket blasts off the top of the 70x spike ("another 10x ON TOP of this"). If it hides the 292.08M tag, nudge it left of the tag; never cover the spike itself. | `broll-70x1-ovl-rocket.png` (1:1) | - |
| B5 | 27.62-29.96 (HARD in, in the 27.44-27.70 gap; out in the 29.82-30.10 gap) | "So we're talking major Lambo territory." | **FULL (climax)** | LAMBO KINGDOM: a vast golden city at night, its grand boulevard packed with hundreds of Lamborghinis in many colours (rivers of headlights), with gold and green fireworks. Searchlight beams project the EVAA emblem huge onto the night clouds like a hero's signal. (It was first drafted "like a rising sun" and changed, because sibling clip 3's climax is a Bitcoin sun rising over a city.) It covers his head-down moment. | `broll-70x1-climax-lambo-city.png` (9:16) | evaa.png |
| base | 29.96-31.28 | "Major Lambo territory." | base | his closing doubled line on cam, grinning toward the camera, with the EVAA chart above. Nothing is added: the button is his face. | - | - |

**Collision notes for stage 2.** Nothing starts under the frame-0 cover (the first graphic is at 1.30). The K cards stay in
the LOWER content band (y ~470-700: over the CMC AI row and the Markets header, above the pinned banner at y ~705-780, which
they may cover). The chart (y ~130-450) stays visible above them, and the O1 rocket lives in that chart band. That puts
K3 and O1 in different bands while they co-occur (25.80-27.56). Each card is fully gone before the next zone image covers
its band: K1 ends 11.26 < B3 11.30; K3 and O1 end 27.56 < B5 27.62. K2 (14.84-18.16) touches no image. No two cards share
a window. B1 -> B2 is a hard cut from full-screen to content-zone (the face returns, with no base flash in the content
zone). Pull QA frames one frame INSIDE each window (row 7b). Check the handoffs at 1.30, 3.50, 5.46, 11.30, 13.54,
20.40, 22.24, 25.80, 27.62 and 29.96.

## SFX (proposed: stage 2 picks and trims from `assets/sfx/library.json` and runs the ONE batched masking check)
Every row is a crest time. In code, `t` = crest - attack.
| crest (s) | cue | why |
|---|---|---|
| 0.04 | `transition_rapid_whoosh-tight.wav` (low) | cover -> base cut |
| 1.30 | `Cinematic Whoosh 06.wav` (trim the lead-in off "accumulating") + `Boom - Big Reveal-short.wav` (low) | hook full-screen: the summit reveal on "Look what we did" |
| 3.50 (gap 3.02-3.56) | `kinetic-text/fast-swoosh.wav` | B2: the car snaps the ribbon |
| 8.46 | `kinetic-text/pop-1.mp3` | K1 "$100" |
| 11.32 | `kinetic-text/fast-reverse-1.wav` (low) | B3: the rug is yanked |
| 13.54 (gap 13.48-13.60) | `downshifters/downshifter-slow-downlifter-1.wav` (short, low) or `Impacts/Kick_Impact_01-short.wav` | the rug pull lands, after "tomorrow" |
| 14.90 | `kinetic-text/knock-pop.wav` | K2 "$1,000" |
| 20.42 (end of the 19.72-20.48 breath) | `kinetic-text/whoosh-4.mp3` | B4 hourglass |
| 23.10 | `Impacts/card-impact-hit01-3-short.wav` (low; or crest at the 23.80 boundary if it masks "70x") | K3 "70X" stamp |
| 25.80 -> 27.60 | `Riser Sound Effect-2s.wav` (low), building under "another 10x on top of this" INTO the climax | O1 rocket lift-off -> payoff |
| 27.62 (gap 27.44-27.70) | `Boom - Big Reveal-short.wav` | climax full-screen, the Lambo kingdom |
| 29.96 (gap 29.82-30.10) | `kinetic-text/swoosh-2.wav` (low) or nothing | back to his face for the doubled button |

The likeliest maskers, for the one batched check: the 1.30 whoosh lead-in (over "accumulating. Look"), the K3 stamp on
"70x", and the riser under 25.8-27.4 (words all the way through). Try TIMING before gain (row 7). The riser is
decoration: delete it before you weaken the 27.62 boom.

## Zero orphans
Plan-time: 7 generated files, each used exactly once. T is frame 0. B1 and B5 are full-screens. B2, B3 and B4 are content
beats. O1 is the alpha overlay. K1-K3 are code-drawn. Every base row is intentional.

**Remap rules for stage 2** (an image still missing or FAILED after the visual-qa rounds is remapped, never regenerated
by the builder):
- B1 or B5 -> the other clean full-screen of this clip, or a code-drawn full-screen (the keyed emblem on indigo plus the beat's words).
- B2 or B4 -> a code-drawn card (the gold Lambo icon or the "LAMBO TERRITORY" type, opaque over 0..854), or base.
- B3 -> a code-drawn RED "RUG PULL" card, or base.
- T -> a clean full-screen of this clip (B5 or B1) under the code title.
- O1 -> a code-drawn green up-arrow.

A FAILED file leaves `render-assets/` for `_qa/rejected/`.

---

## Stage 2 (BUILD) as built, 2026-12-03

Composition **`SeventyXEvaaLambo`** (`remotion/src/SeventyXEvaaLambo.tsx`, constants
`constants-70x-evaa-70x-major-lambo-territory.ts`, captions `captionsSeventyXEvaaLambo.ts`), 938 frames @30 = 31.267 s.
Render: `remotion/out/70x/1-evaa-70x-major-lambo-territory.mp4` (ONE `render_short.py full`, crf 18, 84 s, no splice,
no audio fix). Gate: PASS (`_qa/gate.txt`).

**Images:** visual-qa round 2 passed all seven, so there are **no remaps**. Each file is used exactly once, with zero
orphans: T = frame 0; B1 and B5 are full-screens; B2, B3 and B4 are content beats; O1 is the alpha overlay
(alpha-from-luminance in place, hull and porthole filled solid, cropped to 941x1157; the original RGB is at
`_qa/build/broll-70x1-ovl-rocket.ORIGINAL-RGB.png`). The real EVAA mark is `logo-70x1-evaa.png`, a byte-identical copy
of the evaa-ath keyed emblem, drawn on an indigo tile in the cover pill and on K2.

**Beats as built** (every edge snapped to the 20 ms RMS envelope, `_qa/whisper/rms.py`):
| # | in-out (s) | frames | mode | note |
|---|---|---|---|---|
| T | frame 0 | 0 | cover | code title: EVAA pill (real mark) / GREEN 70X / + ANOTHER 10X? / GOLD chip MAJOR LAMBO TERRITORY, all above y 690 |
| B1 | 1.333-3.500 | 40-105 | FULL hook, hard | moved 1.300 -> 1.333 with the hook SFX fix (below) |
| B2 | 3.500-5.467 | 105-164 | content | hard in from B1, 0.12 s fade out |
| K1 | 8.400-11.267 | 252-338 | card | DEGEN PLAY / RED $100, the TERRIFIED stamp at 9.467 |
| B3 | 11.300-13.533 | 339-406 | content | |
| K2 | 14.800-18.100 | 444-543 | card | EVAA tile + GOLD $1,000, NOT TERRIFIED at 15.80, WAIT A YEAR at 16.867 |
| B4 | 20.400-22.233 | 612-667 | content | |
| K3 | 23.667-27.300 | 710-819 | stamp | GREEN 70X slams in AFTER "70x" (envelope 23.00-23.64); + ANOTHER 10X slides in at 25.90 and lands at 26.167; hard out into B5 |
| O1 | 25.800-27.300 | 774-819 | alpha overlay | the rocket lifts off in the empty chart space left of the spike (x 380-650, y ~95-425; the spike and the 292.08M tag stay clear) and launches out of the top from 26.95 |
| B5 | 27.300-29.867 | 819-896 | FULL climax, hard | moved earlier into the real 27.24-27.54 gap (speech restarts at 27.56) |

Coverage: B1 2.167 + B2 1.967 + B3 2.233 + B4 1.833 + B5 2.567 = **10.767 s / 31.267 s = 34.4 %** (65.6 % base),
2 full-screens. The longest stretch with no new graphic is 5.467-8.400 (2.93 s, while the EVAA page loads on the base).
The caption band is **capY 1000** (the bare wall between the lamp shade and his hair; his eyes are below y 1250).

**SFX (as built): 13 cues** after the ONE masking batch (`_qa/whisper/sfx_mask.py`, 44 staggered windows plus the
encode-matched control and a whole-file control decode, medium.en on CPU, 8.2 min):
cover whoosh 0.033 · hook boom crest 1.333 · B2 swoosh crest 3.38 · K1 pop crest 8.43 · Punch crest 9.47 ·
reverse swoosh crest 11.23 · kick crest 13.52 · ching crest 14.79 · whoosh-4 crest 20.41 · impact crest 23.67 ·
riser 25.267 -> 27.29 · knock-pop 26.133 · climax boom crest 27.30.
- **Hook fix (timing, row 7):** with a whoosh crest at 1.28 plus the boom crest at 1.30, the mix lost a soft "and"
  (1.16-1.33) in all 4 windows where the control kept it. The whoosh, whose build sat on "and", was DELETED and the boom
  moved after "and" (crest 1.333, the B1 cut moved with it). The caption verify on the render hears "accumulating and
  look" again.
- **Button whoosh at 29.88: DELETED.** The end windows went to garbage on the mix over the onset of the doubled
  "Major". There is no gap to retime into, and the cue was decoration.
- The climax-w0 diff ("about" / "land-borne") falls 0.4 s or more after the boom has ended (27.767): decoder variance,
  and climax-w1 matches the control.

**Captions (as built):** the canonical builder on `whisper-words-verified.json` (`_qa/whisper/make_verified.py` +
`build_caps.sh asis`): "and" INSERTED at 1.16-1.32 (the JSON omitted it), Ava -> evaa, D + -Gen -> degen (x2),
rub -> rug, the zero-length "just" given 22.38-22.54, and "So let's talk in" kept as heard (every decode). The builder
turns "a hundred dollars" into $100 and "a thousand dollars" into $1,000.
Caption verify on the final render (`_qa/whisper/caption_verify.py`, a whole-file decode plus 6 windows): 105 of 113
caption words matched in the whole-file decode. The diffs are the rug fix, decoder variance with no SFX within 0.5 s
("player", "you just"), "it" in "put it in", and garbles at the end of the whole-file decode; window 5 reads the
closing lines word for word.

QA on the render: no black frames, no freezes, -25.2 LUFS integrated, true peak -9.4 dBFS (the bare spine is -25.8
LUFS). Frames are at every handoff (`_qa/frames/`): no collisions, no base flash between B1 and B2, and K3 and O1 are
gone on the frame B5 cuts in.
