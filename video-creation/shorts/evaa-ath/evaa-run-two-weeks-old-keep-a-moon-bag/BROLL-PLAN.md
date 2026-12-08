# BROLL-PLAN: evaa-ath clip 2 `evaa-run-two-weeks-old-keep-a-moon-bag` (full)

Stage 1 (PLAN) authored 2026-11-30 by remotion-builder. The images are generated from `broll-images.json`
by the batch graph, checked by `visual-qa`, then built in stage 2. Stage 2 adds a "remaps of record" section
right here when it builds (that section wins over the stage-1 rows below).

- Title: "If EVAA Does What LAB Did, That's Lambo Territory. Its Run Just Started 2 Weeks Ago"
- Spine: `shorts/evaa-ath/render-assets/evaa-run-two-weeks-old-keep-a-moon-bag.mp4` (GOP-staged copy of
  `-final.mp4`), 1080x1920, **25 fps, 1564 frames = 62.56 s of video; audio 63.01 s** (44.1 kHz). The last word
  "started." ends at **62.86, past the last video frame (62.56)**: stage 2 sets the comp length to cover the last
  word, and the climax full-screen B6 holds to the comp's end, so the 0.3 s where the base video has run out is
  covered by the image, never a frozen or black frame. Captions from `whisper-words.json` (see transcript notes).
- Public dir: `video-creation/shorts/evaa-ath/render-assets` · batch image code: **`eat2`** (every file is
  `broll-eat2-*`; `ls shorts/*/render-assets/` 2026-11-30: no `broll-eat*` file exists in any batch).
- Scoped directives (`clip_directives.py --batch evaa-ath --clip 2`): **none (0 of 0)** -> the full coverage
  budget applies, no exemption.
- **Measured seam = 854** (row-gradient scan at t 0.5 / 6 / 20 / 47: the strongest step is at the 853/854
  boundary on all four). The screen-share content zone is **1080 x 854**, the webcam is below. Pass `seam: 854`
  to `BrollLayer` in stage 2.
- Accent: EVAA electric indigo-blue (`#3A1FE0`-ish, from `evaa.png`) for the EVAA beats; LAB lime green
  (`#B5F23A`-ish, from `LAB.png`) for the LAB beats; gold for the "$7B" and the Lambos; red for "85x / sold".

## Stage 2: remaps + retimes of record (2026-11-30, remotion-builder; this section WINS over the stage-1 rows below)

Composition `EvaaAthRunTwoWeeks` (`remotion/src/EvaaAthRunTwoWeeks.tsx` + `constants-evaa-ath-evaa-run-two-weeks-old-keep-a-moon-bag.ts`
+ `captionsEvaaAthRunTwoWeeks.ts`), 1888 frames @30 = 62.933 s (covers the last word "started." to 62.86; B6 holds past
the last base-video frame 62.56).

**REMAP (image FAILED visual-qa round 2): B2 `broll-eat2-lab-geyser.png` -> the code-drawn `LabErupt` card** (the plan's own
fallback, the `evaa-again` `LabLaunch` pattern): opaque over the content zone 0..854 exactly like a content-mode beat, the
REAL LAB flask (`logo-eat2-lab-flask.png`, keyed from `reference/LAB.png`) on a dark bench, trembling, then a lime geyser +
ballistic bubbles + spray blasting out of its mouth on "exploded" (16.44), an "IT EXPLODED!" stamp at 16.50. The failed
file was moved OUT of render-assets to `_qa/rejected/broll-eat2-lab-geyser.FAILED-final.png` (zero orphans). No other
image was remapped: the other 7 passed visual-qa and were persona-inspected again here (no real face, no unrequested
logo; the EVAA emblem on T / B1 / B3 is the requested mark).

| beat | stage-1 plan | BUILT | why |
|---|---|---|---|
| T | frame 0 | frame 0: `broll-eat2-thumb.png` + code title "IF EVAA DOES / WHAT LAB DID / LAMBO / TERRITORY" + chip "ITS RUN JUST STARTED" (sky y < 960) | as planned |
| K1 | 0.70-5.30 | 0.70-5.40, lower band (y 486-806) | the "man, / that's" dip is 5.48-5.60 |
| B1 FULL | 5.45-8.62 | **5.50**-8.62 | cut in the dip 5.48-5.60 |
| K2 | 9.30-11.20 | **9.24**-11.16, lower band | "seven" onset 9.26 (dip 9.22); out before the LAB page (11.28) |
| B2 content | 16.00-19.60 image | **16.30**-19.60 code `LabErupt` | REMAP above; cut in the silence 16.28-16.40 before "exploded" |
| O1 overlay | 24.20-26.10 | **24.10**-26.10 at x 578-768, y 100-290 | the "Then / boom" dip 24.04; beside the spike cluster (x ~520-570), right of the tooltip (x ~325-470), left of the axis labels (x >= 765) |
| K3 | 27.10-34.60 | 27.10-**34.66** (HARD out on B3's cut), lower band | no base flash between the card and the full-screen |
| B3 FULL | 35.00-37.96 | **34.66**-37.96, hard both edges | the "run. / So" dip 34.56-34.68 |
| K4 | 40.90-42.66 | **41.32**-42.66, lower band | on "two" (dip 41.30) |
| K5 | 42.72-45.25 | **42.70-45.12** (HARD out on B4's cut), lower band | count from "three" 43.26, LANDS 353X on the "x" (44.50, dip 44.48-44.52) |
| B4 content | 45.30-49.08 | **45.12**-49.08, hard | the "LAB, / but" dip 45.10 |
| B5 content | 49.08-51.40 | 49.08-51.40 (hard cut from B4, adjacent) | as planned |
| K6 | 53.80-56.70 | **53.72**-56.70, lower band | "Try" onset 53.76 (dip 53.68) |
| B6 FULL | 59.45-end | **59.50**-end (63.30 > comp end), hard in | the silence 59.48-59.62 before "We're" |

All six K cards sit in the LOW-VALUE lower band of the CoinMarketCap page (the "CMC AI" prompts + the Markets table, y ~480-850),
never over the chart, the cursor or its tooltip (y ~110-470), which keep playing above them.

Coverage BUILT: B1 3.12 + B2 3.30 + B3 3.30 + B4 3.96 + B5 2.32 + B6 3.43 = 19.43 s of 62.93 s = **30.9 % b-roll, 69.1 % base**.
Full-screens 3 (B1 hook, B3 turn, B6 climax), 26 s and 25 s apart.

### SFX (built): 18 cues, from `assets/sfx/library.json`, every `t` = crest - attack_sec
| crest (s) | cue | vol / dur / fade | event |
|---|---|---|---|
| 0.18 | transition_rapid_whoosh-tight | 0.10 / 0.28 / 0.10 | cover -> base cut |
| 0.72, 3.28 | pop-1 (kinetic-text) | 0.14 / 0.70 / 0.20 | K1 EVAA mark, LAB mark |
| 5.52 | Boom - Big Reveal-short | 0.14 / **0.35** / 0.20 | hook full-screen B1 |
| 9.24 | Cash Register-ching | 0.10 / 0.55 / 0.25 | K2 $7B stamp |
| 16.32 | Impact_Hit_01-2-short | 0.20 / 0.55 / 0.25 | B2 LabErupt in, before "exploded" |
| 24.06 | Boom - Big Reveal-short | 0.12 / 0.45 / 0.25 | O1 burst on "boom" |
| 28.40, 29.86, 30.94 | knock-pop (kinetic-text) | 0.14 / 0.25 / 0.10 | K3 MAY / JUNE / +1 WEEK OF JULY blocks |
| 34.64 | transition_rapid_whoosh-tight | 0.10 / 0.42 | B3 the LAB-to-EVAA turn |
| 41.32 | pop-1 | 0.14 / 0.70 / 0.20 | K4 2 WEEKS IN |
| 44.50 | DING-093 | 0.07 / 0.45 / 0.20 | K5 lands 353X |
| 45.12 | transition_rapid_whoosh-tight | 0.10 / 0.42 | B4 bail-out in |
| 49.08 | twinkle (kinetic-text) | 0.16 / 1.20 / 0.40 | B5 moon bag |
| 54.00 | DING-093 | 0.08 / 0.45 / 0.20 | K6 the lesson |
| 59.52 | Riser Sound Effect-2s | **0.14** / 2.08 | build into the climax |
| 59.52 | Boom - Big Reveal-short | 0.18 / 0.55 / 0.30 | climax full-screen B6 |

The ONE SFX-masking batch (`_qa/whisper/sfx_mask.py` + `whisper_jobs.py --device cpu`, medium.en, 27 staggered windows on the
offline mix vs the encode-matched control + one whole-file control decode, 55 jobs, 864 s on a loaded CPU): 19 windows SAME, 8
DIFF, of which 5 are window-edge decoder variance or punctuation (no cue in the differing span, or the mix reads BETTER than the
control). Two fixes, TIMING first: the hook boom's tail (0.60 -> 0.35 s; one window read "that's the Lambo") and the climax
riser 0.18 -> 0.14 (decoration; one window read "begin in anyway"). The payoff boom at 59.52 keeps its gain. Final mix checked
by the one caption verify on the render.

### Words (built): the decode batch found speech the word JSON OMITTED (patched into `whisper-words-verified.json`)
"That's a," 31.38-31.78 (his restart before "that's a long time") · "right?" 40.66-41.02 (after "November") · "right?"
53.72-53.96 (after "last time"; K6 moved to "Try" 54.04) · **"right? This is like," 58.44-59.46** (the stage-1 note called
58.42-59.56 a breath: it is quiet speech, -34..-40 dB). The 17.24-18.70 gap holds no word in any decode (a non-word sound);
"Holy" onset 18.70 -> 18.28. Fixes and their evidence: `_qa/whisper/make_verified.py` header.

### Render + QA (built)
ONE full render (`render_short.py full`, 1888 f, 157 s) -> `remotion/out/evaa-ath/2-evaa-run-two-weeks-old-keep-a-moon-bag.mp4`.
Frame QA (78 frames, one or more frames INSIDE every window + both sides of every handoff) found three pop-in overshoots, fixed
by SPLICE, audio untouched (audio stream md5 identical before/after): the "IT EXPLODED!" stamp clipped at the right frame edge
(now grows leftward from its right edge, 1.9 -> 1.5), K5's "353X" running over the LAB plate + card edge on landing (180 px /
1.3 -> 160 px / 1.12), K6's first line overflowing the card (1.5 -> 1.12). Splice 1 patched only the pop frames and left visible
seams (the old springs had not settled; K5's font size changed card-wide), so splice 2 re-rendered 492-540, the WHOLE K5 card
1280-1353 and 1619-1665 (untouched regions 50-53 dB PSNR). No black frames; I -23.9 LUFS, peak -3.0 dBFS. Caption verify on the
render: 204/213 caption words match the whole-file decode; the rest are number formatting / decoder variants confirmed by the
windows, except the two words in needs_review ("billions" 21.34, "last time" 53.42).

## Base content zone (measured: content-zone scene detection + frames of the spine)
| t (s) | content zone (upper 854 px) |
|---|---|
| 0.00-1.16 | Crypto Rich **"Top Performing Assets"** table (dark page): the top row is the **353x** call ("+35248.9 %, 353x, Insider Alert"). |
| 1.16-11.28 | CoinMarketCap **EVAA Protocol** page, **1M** chart: flat, then the vertical spike at the right edge (price tag ~16-17). Static. |
| 11.28-36.76 | CoinMarketCap **LAB** page, **All-time** chart. **Mike walks the cursor along the run while he tells it**: 05/01 -> 05/22 -> 05/31 (the rise, 12-17 s), 06/02 -> 06/05 -> 06/08 (the peaks, "went into the billions", 19-23 s), 06/27 (the second spike, "boom, explosion", ~24.5 s), **07/14 (the end of the run, "a week in July", 27.5-32 s)**, back to 05/23 (~34 s). The cursor tooltip (date / price / vol) floats beside it. This whole stretch is him POINTING: it stays base except one LAB cutaway on the reaction words. |
| 36.76-~43 | Same EVAA page, **1M** chart, the cursor parked on **11/14/2026** (tooltip "11/14/2026, Price $1.8914") = the RECEIPT for "this run just started on the 14th of November". |
| ~43-end | Same EVAA page, **1W** chart (red, then the green climb to ~15.8), cursor on 11/28. Static. |

Face zone: webcam, Mike talking to camera the whole clip, no hand or prop moments (checked on 24 frames).

## Transcript notes for the stage-2 caption build
- STT fixes, checked against this clip's own words: "Ava" (0.72-1.04, 35.36-35.62) -> **EVAA**; "lab"
  (3.28, 12.06, 44.88) -> **LAB**; "353X" / "85X" -> **353x** / **85x**; "into the building" (21.34-21.50) ->
  **"into the billions"** (clip plan + context); "To ask the full month" (27.04-27.54) -> **"That's the full
  month"** (clip plan). Verify by ear, caption what he says.
- Words to check by ear (do not guess): 1.04-2.26 "goes to ends up doing" (the clip plan hears "if EVAA ends up
  doing the LAB": it may be his own restart); 8.62-9.16 "I think goes to" (plan: "if it goes to"); 16.04 "they
  exploded" (plan: "it exploded"); **47.94-49.08 "but it's time we sold a lot"** (clip 7's notes hear "even
  myself, I sold a lot of them"; persona: caption it as said, never as a confession it is not).
- Word gaps: **17.24-18.70 measures mean -30.5 dB but peaks at -10.7 dB** (the seg 3/seg 4 join, where the "oh
  my god" stinger was cut): listen for a dropped word or laugh and patch `whisper-words-verified.json` if there is
  one. 58.42-59.56 measures -38.8 dB (a breath, no word). 31.34-31.96 measures -32.4 dB (a breath).
- On-screen claims stay what he SAYS: "$7B" (he says seven billion), "353x", "85x", "May / June / a week in July",
  "14th of November", "two weeks". No generated image carries any number.

## Reference gate (run LIVE: `ls schedule-tweets/images/reference/`, 2026-11-30, 50 entries)
| project / brand | named in the clip? | bucket | action |
|---|---|---|---|
| **EVAA** (EVAA Protocol) | yes, "if EVAA ends up doing the LAB" (0.72), "what EVAA can do right now" (35.36) | lesser-known WITH reference on disk: **`evaa.png`** (three white slanted slabs stacked into a stylized E, on electric indigo-blue) | EVERY EVAA beat (T, B1, B3) is generated WITH the ref attached. The emblem only, never "EVAA" lettering (the emblem IS the brand). |
| **LAB** | yes, "doing the LAB" (3.28), "So this is LAB" (12.06), "353x on LAB" (44.88) | lesser-known WITH reference on disk: **`LAB.png`** (lime-green round-bottom flask, liquid swirl, three bubbles, "LAB" wordmark, dark pixel-art backdrop) | The LAB image beat (B2) is generated WITH the ref attached: the flask ICON only, never the wordmark, and the batch `evaa-again` flask fixes are baked into the prompt (one straight neck + one closed rim, no hook / "?" shape, liquid only out of the mouth, glass intact; visual-qa failed two flask images there for exactly these). The code cards K1 / K5 use the REAL marks keyed from `reference/evaa.png` and `reference/LAB.png` (stage 2 copies them into `render-assets/` as `logo-eat2-evaa.png` / `logo-eat2-lab.png`). |
| **Lamborghini** | yes, "Lambo territory", "multiple Lambos" (6.28, 8.18) | WELL-KNOWN brand | Named explicitly in the prompts (T, B1); the cars' own Lamborghini badge is allowed. No reference needed. |
| CoinMarketCap, Crypto Rich, Binance Alpha, Bitget, Gate, KuCoin | only on the base page, never said | n/a | shown by the base, nothing generated |
| TON (EVAA's chain) | not said in this clip (`toncoin-ton.png` exists) | n/a | no beat, no image |

## Budget
Zone / full-screen beats with an image: **6** -> B1 3.17 + B2 3.60 + B3 2.96 + B4 3.78 + B5 2.32 + B6 3.11
(59.45 -> 62.56, the last video frame) = **18.94 s of 62.56 s = 30.3 % b-roll, 69.7 % base** (band 25-35 / 65-75).
Full-screens: **3** (hook B1 5.45, the LAB-to-EVAA turn B3 35.00, climax B6 59.45; firm cap 3), 26 s and 21 s
apart: no base-flash risk. Plus 1 small alpha overlay over the base (O1, not zone coverage), 6 code-drawn cards
over the base (K1-K6, not zone coverage) and the frame-0 cover.
**Images to generate: 8** (6 beats + 1 overlay source + 1 cover).
Longest stretch without a zone image: **19.60-35.00 (15.4 s)**, deliberate: it is the LAB chart walk, Mike moving
the cursor along the run as he narrates it, broken up by O1 (24.20) and K3 (27.10). Every other base stretch is
under 9 s.

**Aspect choice (deliberate, proven in batch `evaa-again`):** the content zone is 1080 x 854 (1.26:1). A 9:16
image cover-fitted into it shows only the middle ~50 % of its height, so the three CONTENT-zone images (B2, B4, B5)
are requested as **3:2 landscape** (cover-fitted, 3:2 shows ~84 % of the width and all of the height). The
full-screen images (T, B1, B3, B6) are 9:16 vertical.

## Beats (times = seconds on the final spine; frame = t x 25 on the spine, t x 30 in the comp)
| # | t in-out (s) | spoken line | mode | visual | file (render-assets/) | Reference |
|---|---|---|---|---|---|---|
| T | frame 0 only | (cover) | thumb | Two Lamborghinis racing up a giant glowing green chart line like a highway ramp into the night: a LIME-green one in front (LAB's colour, no logo), an electric indigo-blue one right behind it with the white EVAA emblem decal on its hood, catching up. Everything in the bottom 55 %; clean dark sky in the top 45 % for the CODE-DRAWN title (suggested: big gold "EVAA DOING A LAB?" + white "= LAMBO TERRITORY") | `broll-eat2-thumb.png` (9:16) | `evaa.png` |
| base | 0.04-5.45 | "Man, if EVAA ends up doing the LAB, if it ends up doing that, man," | base (+ K1) | the 353x table, then the EVAA 1M spike | - | - |
| K1 | 0.70-5.30 | "if EVAA ends up doing the LAB, if it ends up doing that" | code card | the REAL EVAA mark pops on "EVAA" (0.72), a lime arrow, then the REAL LAB flask mark pops on "LAB" (3.28): "EVAA -> LAB?" plate, upper-middle of the content zone, clear of the EVAA spike (right edge). Ends before B1. | code (`logo-eat2-evaa.png`, `logo-eat2-lab.png`) | evaa.png, LAB.png (the marks themselves) |
| B1 | 5.45-8.62 | "that's Lambo territory. Those are like multiple Lambos," | **FULL (hook)** | A row of six gleaming Lamborghinis (indigo, gold, white, black, lime, silver) on spotlit turntables in a huge futuristic night showroom, a colossal glowing EVAA emblem on the back wall, light beams and gold confetti; low wide angle | `broll-eat2-hook-lambos.png` (9:16) | `evaa.png` |
| K2 | 9.30-11.20 | "I think it goes to seven billion. Holy guacamole." | code stamp | GOLD "$7B" punch-in on "seven" (9.38), a small EVAA mark beside it; over the EVAA 1M chart, never over the spike's price tag; out before the content zone switches to LAB at 11.28 | code | - |
| base | 8.62-16.00 | "So this is LAB. So you're thinking, ah, it's not going anywhere. And then, man, man," | base | the LAB chart appears at 11.28 on "So this is LAB"; he walks the cursor up the May rise | - | - |
| B2 | 16.00-19.60 | "they exploded. (pause) Holy guacamole," | content | The LAB flask (glossy 3D glass) on a dark lab bench ERUPTING: a huge geyser of glowing lime-green liquid and bubbles blasting straight up out of its mouth into the air, splashes and sparks, a cheering burst of light; the glass intact | `broll-eat2-lab-geyser.png` (3:2) | `LAB.png` |
| base | 19.60-35.00 | "dude, man. And then this went into the billions and it came back down. Oh man, it's all over. Then boom, explosion, man. It's crazy. That's the full month of May and the full month of June and then a week in July. That's a long time to be on this type of run." | base (+ O1, K3) | **the LAB chart walk**: cursor on the June peaks, the dip, the second spike (06/27), the end of the run (07/14). Deliberate base: he is pointing at every one of these. | - | - |
| O1 | 24.20-26.10 | "Then boom, explosion, man." | alpha overlay (small, ~280 px) | glowing lime/gold comic explosion burst on pure black -> stage 2 converts alpha-from-luminance; placed BESIDE the chart's second spike (06/27), never over the spike, the cursor or its tooltip (measure them in stage 2) | `broll-eat2-ovl-boom.png` (1:1) | - |
| K3 | 27.10-34.60 | "That's the full month of May and the full month of June and then a week in July. That's a long time to be on this type of run." | code card | LAB lime "run calendar": a bar that fills block by block, **MAY** pops on "May" (28.40), **JUNE** on "June" (29.86), **+1 WEEK OF JULY** on "July" (30.94), small LAB mark at its left; holds through "a long time to be on this type of run" (to 34.62). Lower-middle of the content zone, clear of the cursor at 07/14 and its tooltip. | code | - |
| B3 | 35.00-37.96 | "So what EVAA can do right now, this run just started" | **FULL (the LAB-to-EVAA turn)** | The EVAA emblem as a glossy 3D monument at the START line of an enormous race track at night, the starting lights just switched to green, the track ahead rising into a long glowing green chart line that climbs over hills and disappears into the clouds far away: a long, long way to go. Hides the content-zone switch at 36.76; base returns on "on the 14th of November" with the cursor on 11/14 (the receipt). | `broll-eat2-evaa-start.png` (9:16) | `evaa.png` |
| base | 37.96-45.30 | "on the 14th of November. So that's two weeks. That's two weeks. We did that 353x on LAB," | base (+ K4, K5) | the EVAA 1M chart with the cursor ON 11/14/2026: the receipt, then the 1W chart | - | - |
| K4 | 40.90-42.66 | "So that's two weeks. That's two weeks." | code card | indigo "EVAA: 2 WEEKS IN" with a short bar (a fraction of K3's LAB bar, same visual scale), pop on "two" (41.36), re-pop on the second "two weeks" (42.10). Clear of the 11/14 tooltip. | code | - |
| K5 | 42.72-45.25 | "We did that 353x on LAB," | code counter | the REAL LAB mark + lime "353x" counter rolling up, landing on "353X" (43.38-44.60). Ends before B4. | code (`logo-eat2-lab.png`) | LAB.png (the mark) |
| B4 | 45.30-49.08 | "but a lot of us, we were at an 85x, but (...) sold a lot." | content | A glowing lime-green rocket ship still blasting up through the clouds toward the stars, while lots of small faceless dark silhouettes jump OUT of it early and parachute down hugging plain money sacks; the rocket keeps climbing far above them | `broll-eat2-bailout.png` (3:2) | none exists (generic approved: no project is drawn, the lime colour only nods to LAB) |
| B5 | 49.08-51.40 (HARD cut from B4) | "I kept a moon bag. I did keep a moon bag." | content | A small cloth drawstring sack with a glowing crescent moon stitched on it, bulging with glowing lime-green coins (plain, no symbols), resting proudly on a velvet pedestal on a rooftop at night under a gigantic glowing full moon | `broll-eat2-moon-bag.png` (3:2) | none exists (generic approved: a concept, no project mark) |
| base | 51.40-59.45 | "A lot of my members did not. So we learned that last time. Try to keep a moon bag. Don't sell too much. This is just the beginning anyway." | base (+ K6) | the EVAA 1W chart, face cam | - | - |
| K6 | 53.80-56.70 | "Try to keep a moon bag. Don't sell too much." | code card | the LESSON card: yellow "KEEP A MOON BAG" pops on "Try" (53.84), white "DON'T SELL TOO MUCH" slides in under it on "Don't" (55.28); upper-middle of the content zone, clear of the chart's climb at the right | code | - |
| B6 | 59.45-end (holds to the comp's last frame) | "We're in a bear market right now, the bull hasn't even started." | **FULL (climax)** | A night arena in falling snow: a big grizzly bear dozing in the foreground (the bear market), and behind it a colossal glowing green bull made of light pawing the ground behind a CLOSED starting gate, steam from its nostrils, about to burst out; tiny faceless silhouettes waiting in the stands | `broll-eat2-climax-bull.png` (9:16) | none exists (generic approved: market-wide line, no project named in it) |

Collision notes for stage 2: nothing starts under the frame-0 cover. K1 (0.70-5.30) ends before B1 (5.45). K2
(9.30-11.20) is out before the LAB page lands (11.28). O1 (24.20-26.10) and K3 (27.10-34.60) never overlap, and
K3 is out before B3 (35.00). K4 (40.90-42.66) ends before K5 (42.72); both sit on base, in the same region, never
together. K5 ends 45.25, before B4 (45.30). B4 -> B5 hard-cut at 49.08 (content -> content, no base between). K6
(53.80-56.70) is out 2.75 s before B6. Pull QA frames one frame INSIDE each window (row 7b). Captions sit at the
seam band (y ~854); no b-roll image carries text, so captions never cover b-roll text.

No-duplicate notes: batch `evaa-again` (also 2026-11-30) already shipped an indigo Lamborghini with the EVAA decal
on a rooftop helipad under raining gold coins (`broll-eag1-lambo.png`), an EVAA arena reveal, an emblem rocket on a
candle column, and a boiling / launching / colossal LAB flask. This clip's images are a different scene for each:
two Lambos racing up a chart ramp (T), a six-car showroom (B1), a flask GEYSER on the bench (B2), a race-track
start line (B3), a rocket bail-out (B4), a moon-bag pedestal (B5), a bull behind a starting gate (B6). Clip 7 of
THIS batch (`-impact`) is the moon-bag section on its own: its builder must not reuse B4 / B5 / B6 or their
concepts (it gets its own treatment of the moon bag and the bull line).

## SFX (proposed; stage 2 picks/trims from `assets/sfx/library.json` and whisper-verifies masking)
| t (s) | cue | why |
|---|---|---|
| 0.04 | short tight whoosh | cover -> base cut |
| 0.72 / 3.28 | light pop (low) | K1 EVAA mark, LAB mark |
| ~5.0 (crest 5.45) | cinematic whoosh -> short boom/impact at 5.45 (low; check it does not mask "that's Lambo") | hook full-screen, "Lambo territory" |
| 9.38 | cash-register ching | "$7B" stamp |
| 16.00 | whoosh + explosion/impact on "exploded" (16.40) | LAB geyser in |
| 24.28 | short boom on "boom" (24.28-24.70), trimmed tail | O1 burst |
| 28.40 / 29.86 / 30.94 | light tick per month block (one shared cue, low) | K3 calendar |
| ~34.5 (crest 35.00) | whoosh | the LAB-to-EVAA turn full-screen |
| 41.36 | ding (low) | "two weeks" |
| 43.38 | rising counter tick -> ding at the landing | "353x" |
| 45.30 | whoosh | bail-out cutaway |
| 49.08 | soft sparkle/chime | moon bag |
| 53.84 | DING | the lesson card |
| ~57.5 (crest 59.45) | riser 2 s -> impact at 59.45 (in the breath 58.42-59.56, never over "anyway" or "We're") | climax full-screen |

All cues get the one batched masking check (row 7a); the 5.45 impact, the 16.40 explosion and the 43.38 ding sit
closest to words.

## Zero orphans
8 generated files, each used exactly once: T (frame 0), B1, B2, B3, B4, B5, B6 (zone/full) and O1 (alpha
overlay). K1-K6 are code-drawn (the two logo plates are copies of the reference files, not generated). Every base
row is intentional. A failed image at stage 2 is remapped, never regenerated by the builder: T -> a clean
full-screen of this clip (B1) with the code title over it; B1 / B3 -> the other clean EVAA full-screen or a
code-drawn EVAA card on the real mark; B2 -> a code-drawn LAB card on the real flask mark (the `evaa-again`
`LabLaunch` pattern) or base; B4 / B5 -> base (K-cards carry the words); B6 -> a code-drawn bull/arena card or the
cleanest other full-screen; O1 -> dropped (the SFX alone).
