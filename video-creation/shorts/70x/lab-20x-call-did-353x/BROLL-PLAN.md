# BROLL-PLAN: 70x clip 2 `lab-20x-call-did-353x` (full)

Stage 1 (PLAN) authored 2026-12-02 by remotion-builder. The images are generated from `broll-images.json`
by the batch graph, checked by `visual-qa`, then built in stage 2.

- Title: "I Thought LAB Would Do a 20x Over 2 Years. It Did a 353x in 7 Months"
- Spine: `shorts/70x/render-assets/lab-20x-call-did-353x.mp4` (GOP-staged copy of `-final.mp4`), 1080x1920,
  **25 fps, 712 video frames = 28.48 s**. The container/audio runs **28.65 s** and the last word "happens."
  ends at 28.66, i.e. AFTER the last video frame: stage 2 sets `durationInFrames` to cover the audio
  (717 = 28.68 s, the base holding its last frame) so the final word is not cut.
- Public dir: `video-creation/shorts/70x/render-assets` · batch image code: **`70x2`** (every generated file is
  `broll-70x2-*`, a name no sibling clip uses; clips 1 and 3 get `70x1` / `70x3`).
- Scoped directives (`clip_directives.py --batch 70x --clip 2`): **none (0 of 0)** -> the full coverage budget
  applies, no exemption.
- **Measured seam = 854** (row-gradient scan at t 0.5 / 12 / 27, all three = 854, jump ~49-51): the screen-share
  content zone is **1080 x 854**, the webcam is below. Pass `seam: 854` to `BrollLayer` in stage 2.
- Accent: LAB lime green (`#B5F23A`-ish, from `LAB.png`) for every LAB beat; GOLD for the big numbers (20x,
  353x); a dull grey for "the call" (the lowball) against lime/gold for "the result".
- No-duplicate note: the same anecdote shipped as evaa-reveal clip 3 (2026-11-22, folder recycled) and LAB
  imagery shipped in evaa-again clip 3 (flask boiling, flask rocketing through clouds, colossal flask over a
  city) and evaa-ath clip 7 (flask on a winner's podium, chart-mountain summit). This clip's concepts are new:
  a moon-boy astronaut, a tortoise carrying the flask down a two-year road, a stopwatch, the flask far past a
  tiny finish-line flag in space, a nervous lab mouse hiding behind the flask. Sibling clip 1 (EVAA, "Lambo
  territory") has no plan yet; if it lands on an astronaut/moon concept, stage 2 flags it.

## Base content zone (measured from frames of the spine, t 0.5 / 4 / 8 / 12 / 15 / 18 / 21 / 24 / 27 / 28.4)
| t (s) | content zone (upper 854 px) |
|---|---|
| 0.00-~27.5 | His **gems list table**, dark theme, static: rows **KAS, TAO, ARB, LTC, JCT, PENGU** (ticker left x ~0-60, green/red % change at x ~330-400, gold "$120M" / "Seed" / "$11M" at x ~840-900). The mouse cursor drifts over the TAO/ARB rows. **It does not show LAB** and nothing on it matches the words (clip-plan notes say so too). |
| ~27.5-end | The table scrolls up one row (TAO at the top, a new **CC** row "+21.8% / $135M" at the bottom). |

Face zone: he talks to the side (looking left/right off camera) the whole clip, no hand gestures that a
full-screen would bury. Because the base content is off-message, the NUMBERS (20x, 7 months, 353x) are carried
by code-drawn cards over the base (K1-K4), and the generated images carry the story; the table still shows in
real stretches (budget below), never blanketed.

## Transcript notes for the stage-2 caption build (this clip's own `whisper-words.json`)
Words: "On one hand, I might sound like a moon boy, on the other hand, I've been known to lowball these plays.
The classic example is that I thought we were gonna do a 20x on lab over the course of 2026 and 2027. Lo and
behold, after only seven months, seven months, we're at a 353x, so I was like, I'd be lowballing these things,
man. I'm scared to say we're gonna do so many multipliers, but it happens, man, it happens."
- **Possible OMITTED word at 19.06-19.44** (between "months," and "we're"): it measures **-26 to -30 dB**
  (speech level; the "353x" run is -30 dB) with an onset at ~19.10. The clip plan's STT flag reads this spot as
  "right what a 353 X" -> "right, we did a 353x (confirm by ear)". Verify by ear/Whisper; if "right," is there,
  patch it into `whisper-words-verified.json` (a `PHRASE_CORRECTION` cannot add it). Same check for
  "we're at a" vs "we did a" (19.44-20.02).
- 13.68-14.52 (between "2027." and "Lo") has bursts at -24 dB around 13.85-14.00 and 14.40+: most likely a
  breath + the early onset of "Lo"; check it is not a dropped word.
- Clip-plan flag "I'll be low ball on these things" -> "I lowball these things (confirm by ear)": this clip's
  words read "so I was like, I'd be lowballing these things, man." Caption what he SAYS, confirmed by ear.
- "lab" (10.24) -> **LAB** (the montserrat preset lowercases on screen, so it is invisible either way).
  "20x" / "353x" stay as tokens. "moon boy" stays two words.
- Zero-length word "I" at 21.54-21.54: give it a sane span when grouping.
- Other gaps (3.44-3.48, 5.58-5.98, 15.30-15.54, 17.70-17.86, 21.92-22.18, 28.04-28.28) are -28 to -55 dB:
  breaths / pauses, not dropped words.
- Claim on screen: every number on a card is what he SAYS (20x, 2026 and 2027, seven months, 353x). No
  generated image carries any number or letter.

## Reference gate (run LIVE: `ls schedule-tweets/images/reference/`, 2026-12-02, 51 entries)
| project | named in the clip? | bucket | action |
|---|---|---|---|
| **LAB** | yes, "a 20x on LAB" (10.24) and the whole story | lesser-known WITH reference on disk: **`LAB.png`** (lime-green round-bottom flask with a lime liquid swirl and three small bubbles above the mouth at its upper left, the "LAB" wordmark, dark pixel-art lab backdrop) | EVERY image that shows the LAB mark (T, B3, B5, B6) is generated WITH the ref attached. The flask ICON only, never the "LAB" wordmark (generated lettering garbles). The flask wording is the one visual-qa proved on evaa-again clip 3 (one straight neck, one closed ring rim, the curled lip lines are NOT hooks / a "?"; glass intact, the liquid stays inside), because that clip lost two LAB images to exactly a hooked neck and liquid pouring through the glass. No LAB image here asks the flask to pour, launch or spill. Stage 2 keys the real mark from `reference/LAB.png` for the code cards and the cover title. |
| KAS, TAO, ARB, LTC, JCT, PENGU, CC | only on the base table, never said | n/a | shown by the base, nothing generated |
| EVAA | not in this clip (cut at "it happens") | n/a | no beat, no image |
| "moon boy" | a crypto slang term, not a project | n/a | B1 is a generic astronaut, no logo, no patch |

No well-known brand is named in this clip, so no prompt names one.

## Budget
Zone/full-screen beats with an image: **4** -> B1 1.50 + B3 3.00 + B5 2.30 + B6 2.20 = **9.00 s of 28.48 s =
31.6 % b-roll, 68.4 % base** (band 25-35 / 65-75). Full-screens: **2** (hook 0.80, climax 19.40; firm cap 3),
17 s apart, no base-flash risk. Plus 1 small alpha overlay over the base (O1, not zone coverage), 4 code-drawn
cards over the base (K1-K4, not zone coverage; each sized so the table shows around it) and the frame-0 cover.
**Images to generate: 6** (4 beats + 1 overlay source + 1 cover).
If stage 2 snaps edges to word dips, keep the total under ~9.9 s (35 %).

**Aspect choice (deliberate):** the content zone is 1080 x 854 (wider than tall, 1.26:1). A 9:16 image
cover-fitted into it shows only the middle ~50 % of its height. So the two CONTENT-zone images (B3, B6) are
requested as **3:2 landscape** with the subject in the central 60 % of the width and kept off the top edge
(BrollLayer's 1.00 -> 1.07 push-in trims ~33 px). The full-screen images (T, B1, B5) are 9:16 vertical.

## Beats (times = seconds on the final spine; frame = t x 25)
| # | t in-out (s) | spoken line | mode | visual | file (render-assets/) | ref |
|---|---|---|---|---|---|---|
| T | frame 0 only | (cover) | thumb | The glossy 3D LAB flask standing proudly on top of a giant glowing lime bar of a two-bar chart: a tiny dull grey stub bar beside it (the lowball call) vs the towering lime bar (the result); lime + gold sparks and confetti, low dark city skyline. All of it in the bottom ~55 %; top 45 % clean dark sky for the CODE-DRAWN title (suggested: white "MY 20X CALL ON" + the real LAB mark + "LAB", big GOLD "DID 353X", lime chip "IN 7 MONTHS") | `broll-70x2-thumb.png` | LAB.png |
| base | 0.04-0.80 | "On one hand," | base | frame 1 opens on his face + the gems table (rule 5: playback starts on the base) | - | - |
| B1 | 0.80-2.30 | "I might sound like a moon boy, on" | **FULL (hook)** | A cartoon "moon boy": a small astronaut kid in a chunky white suit, fully mirrored gold visor (no face), straddling a giant glowing green candlestick like a rocket, one fist in the air, lime fire trail, blasting at an enormous full Moon. Hard in on "I", out in the "on / the" join (~2.28) | `broll-70x2-moonboy.png` | - (no brand) |
| base | 2.30-8.70 | "the other hand, I've been known to lowball these plays. The classic example is that I thought we were gonna" | base (+ K1) | face + the table. Deliberate base: the contrast is carried by K1. | - | - |
| K1 | 2.45-5.85 | "(the) other hand, I've been known to lowball these plays." | code card (upper-middle of the content zone, ~70 % width, y ~180-620, table visible around it) | white "MOON BOY?" pops at 2.45, a lime strike line draws through it on "hand" (2.62); a GOLD/lime **"LOWBALLER"** stamp slams in below it on "lowball" (4.40), slight shake. Out by 5.85 (well before K2). | code | - |
| K2 | 8.70-10.05 | "do a 20x on" | code stamp (same upper-middle band) | small grey label "MY CALL" + big GOLD **"20x"** pop on "20x" (9.12). Fully gone by 10.05, before B3 covers that region at 10.15. | code | - |
| B3 | 10.15-13.15 | "LAB over the course of 2026 and" | content | A friendly cartoon tortoise plodding down a long, straight, empty road that runs to a far horizon at sunrise, the glossy LAB flask strapped upright on its shell, blank mile-marker posts: slow and steady, a two-year plan | `broll-70x2-lab-tortoise.png` (3:2) | LAB.png |
| base | 13.15-15.50 | "2027. Lo and behold," | base | his face on the pivot line "Lo and behold" (the turn lands on him, not on an image) | - | - |
| O1 | 15.50-19.30 | "after only seven months, seven months, (right,)" | alpha overlay (small, ~300 px, upper-LEFT of the content zone, x ~80-380, y ~90-390) | a glowing lime stopwatch whose gold hands spin so fast they blur, on pure black -> stage 2 converts alpha-from-luminance; a slight spin-wobble animation | `broll-70x2-stopwatch-glow.png` | - |
| K3 | 16.40-19.30 | "seven months, seven months," | code stamp (to the RIGHT of / below O1: x ~420-1000, y ~200-560, never over O1) | small white "ONLY" + big lime **"7 MONTHS"** pop on "seven" (16.46), re-pop with a shake on the second "seven" (17.86). O1 and K3 both gone by 19.30, before B5 at 19.40. | code | - |
| B5 | 19.40-21.70 | "we're at a 353x," | **FULL (climax)**, HARD in | The glossy LAB flask soaring high in deep starry space, lime + gold fireworks around it, the full Moon BELOW it to one side; a huge glowing lime chart line runs from it all the way down to a tiny plain checkered finish-line banner on a small hill at the very bottom (the old target, left far behind). Top 25 % clean dark sky: stage 2 lays a code-drawn GOLD counter there that rolls "20x" -> **"353x"**, landing on the onset of "353x" (20.02). Designed composite, not a collision: the counter lives only in that empty band. | `broll-70x2-lab-past-target.png` | LAB.png |
| base | 21.70-24.10 | "so I was like, I'd be lowballing these things, man. I'm scared" | base | his face on the admission; the table above | - | - |
| B6 | 24.10-26.30 | "to say we're gonna do so many" | content | A small nervous cartoon lab mouse in a tiny lab coat hiding behind the glossy LAB flask on a lab bench, peeking out with big worried eyes, while through the big window behind it dozens of plain lime rockets streak up into the night sky at once ("so many multipliers", and he is scared to say it) | `broll-70x2-lab-mouse.png` (3:2) | LAB.png |
| K4 | 26.45-28.48 (end) | "multipliers, but it happens, man, it happens." | code receipt card (upper-middle of the content zone, ~80 % width, y ~150-650) | two lines: grey "CALLED: 20x IN 2 YEARS" (pops 26.50, a grey strike draws through it on "but", 27.04) then GOLD/lime "DID: 353x IN 7 MONTHS" (pops on "happens", 27.60), small real LAB mark at the left of line 2. Holds to the last frame. | code | - |

Collision notes for stage 2: nothing starts under the frame-0 cover. K1 (2.45-5.85) and K2 (8.70-10.05) share
the upper-middle band but never the same moment (2.85 s apart). K2 is fully out before B3 (10.15). O1 and K3
co-occur on purpose in DIFFERENT bands (O1 upper-left, K3 right/lower), both out by 19.30, before B5 (19.40).
The B5 counter sits only in the image's empty top band. K4 starts 0.15 s after B6 ends. Captions stay in the
middle band at the seam (~854); no card reaches below y ~660. Pull QA frames one frame INSIDE each window
(row 7b): e.g. frames 21, 255, 487, 586, 611, 662, 708.
Max stretch without a zone image: 2.30-10.15 (7.85 s), deliberately base (face + table) broken up by K1 and K2;
13.15-19.40 (6.25 s), the pivot on his face then O1 + K3.

## SFX (proposed; stage 2 picks/trims from `assets/sfx/library.json` and whisper-verifies masking)
| t (s) | cue | why |
|---|---|---|
| 0.04 | `transition_rapid_whoosh-tight.wav` | cover -> base cut |
| 0.80 (start ~0.62, attack 0.18) | `transition_rapid_whoosh.mp3` (low, it sits under "I might") | hook full-screen in |
| 2.62 | `accents/accent-timpani-clicker-01-a.wav` (low) | the strike through "MOON BOY?" |
| ~4.95 (AFTER "lowball", in the 5.58-5.98 breath if it masks) | `Punch 1.mp3` | the LOWBALLER stamp (place the hit off the word: rule "SFX after the line") |
| 9.12 | `DING-093.wav` | "20x" pop |
| 10.15 | `transition_rapid_whoosh-tight.wav` | B3 in (LAB named) |
| 14.52 | `Cinematic Whoosh 06.wav` (low) | the "Lo and behold" pivot |
| 16.46 / 17.86 | `accents/accent-timpani-clicker-01-b.wav` / `-c.wav` | the two "seven months" pops |
| ~17.38 (crest 19.40) | `Riser Sound Effect-2s.wav` -> | builds into the climax |
| 19.40 (start 19.26, attack 0.14) | `Impacts/Impact_Hit_01-2-short.wav` | B5 climax full-screen in |
| ~20.02 | `Cash Register-ching.wav` (low, or none if it masks "353x") | the counter lands on 353x |
| 24.10 | `transition_rapid_whoosh-tight.wav` | B6 in |
| 27.60 | `Impacts/Kick_Impact_01-short.wav` (or `ding/ding.mp3`) | the "DID: 353x" receipt line on "it happens" |

All cues get the one batched masking check (row 7a); the 0.80 whoosh, the climax impact on "we're" and the
20.02 ching under "353x" are the likeliest maskers. Timing first, then gain, then delete if decoration.

## Zero orphans
6 generated files, each used exactly once: T (frame 0), B1, B3, B5, B6 (zone/full) and O1 (alpha overlay).
K1-K4 are code-drawn. Every base row is intentional.
Remaps if an image is still FAILED at stage 2 (never regenerated by the builder): B3 / B6 -> a code-drawn LAB
card built on the keyed real mark (`reference/LAB.png`) or base; B5 -> a code-drawn climax (keyed LAB mark +
starfield + the 20x -> 353x counter) or the other clean LAB image; B1 -> a code-drawn moon card or base (it is
the hook, so keep a full-screen if any clean one exists); O1 -> a code-drawn stopwatch; T -> a clean
full-screen image of this clip (B5 first) under the code title.

---

## STAGE 2 (BUILD) AS BUILT, 2026-12-03 (remotion-builder)
Composition `SeventyXLab353x` (`remotion/src/SeventyXLab353x.tsx` + `constants-70x-lab-20x-call-did-353x.ts` +
`captionsSeventyXLab353x.ts`), registered in `Root.tsx`, **30 fps, 860 frames = 28.667 s** (the stage-1 "717 @25"
note is superseded: `render_short.py` renders and verifies at 30 fps; frame 859 at 28.633 s sits inside the video
(last pts 28.60 + 0.04) and the audio (28.647)). Render: `remotion/out/70x/2-lab-20x-call-did-353x.mp4` (ONE full
render, crf 18, no splice, no audio fix). Seam 854 (stage-1 measurement), caption band centre **y 1035** (the bare
wall between the ceiling lamp y 854-954 and the top of his hair y >= ~1130, `_qa/build/lower_sheet.jpg`).

**Image check: all six PASS (visual-qa round 2). No remaps.** Persona re-check at build: no real logos (the LAB flask
is the requested brand), no faces (gold visor mirrored, mouse/tortoise are cartoon animals), no lettering.
Stopwatch O1 converted glow-on-black -> alpha-from-luminance IN PLACE (original RGB kept as
`_qa/build/broll-70x2-stopwatch-glow.ORIGINAL-RGB.png`). Real LAB marks for the code cards: `logo-70x2-lab.png` /
`logo-70x2-lab-flask.png` in render-assets (byte-identical copies of the evaa-again pair keyed from
`schedule-tweets/images/reference/LAB.png`).

**Every edge was snapped to the spine's MEASURED speech envelope** (20 ms RMS, gaps listed in the constants file):
Whisper's word times run up to 0.16 s late on this clip ("353x" onsets at 19.86, not 20.02; "Lo" at 14.40).

| # | as built (s) | mode | change vs plan |
|---|---|---|---|
| T | frame 0 | code-titled cover over `broll-70x2-thumb.png`: "MY 20X CALL ON / [LAB flask] LAB / IT DID / 353X / IN 7 MONTHS" (title above y ~800) | wording as planned |
| B1 | 0.867-2.267 | FULL hook, HARD both edges | in at the 0.86-1.02 gap after "I" |
| K1 | 2.30-6.90 | code card: "MOON BOY?", strike 2.74, gold LOWBALLER stamp **5.62** | stamp moved from "lowball" (4.40) to the digital silence AFTER "lowball these plays." (hit after the line) |
| K2 | 8.90-10.40 | code card: "MY CALL 20x" (8.90, gap before "20x"), "ON [flask] LAB" at 9.84 | LAB line added on "on lab" |
| B3 | 10.467-13.20 | content: tortoise + real LAB plate (10.57-13.08) + "MY PLAN 2026 → 2027" chip (12.20-13.08) | in at the 10.40-10.58 gap after "lab" (K2 now carries the LAB word) |
| O1 | 15.633-19.70 | alpha stopwatch, spin-wobble, HARD out into B5 | in at the 15.62-15.70 gap |
| K3 | 16.40-19.70 | code card "ONLY 7 MONTHS", re-pop 17.90, HARD out into B5 | pops in the gaps before each "seven" |
| B5 | 19.70-21.80 | FULL climax, HARD both edges; counter grey 20x -> GOLD 353x lands 21.20, "IN 7 MONTHS" chip 21.22 | cut moved to the 19.63-19.85 gap right before "353x" |
| B6 | 24.033-26.533 | content: nervous lab mouse | in at the 23.92-24.10 gap after "I'm" |
| K4 | 26.567-end | receipt card: grey "MY CALL 20x IN 2 YEARS", red strike + GOLD "IT DID 353x IN 7 MONTHS" (flask mark) at 27.00 | line 2 at the 26.94-27.05 dip before "but" |

Coverage: B1 1.400 + B3 2.733 + B5 2.100 + B6 2.500 = **8.733 s / 28.667 s = 30.5 % b-roll, 69.5 % base**; 2
full-screens. Longest stretch without a zone image: 2.267-10.467 (8.2 s), broken by K1 (2.30-6.90) and K2
(8.90-10.40); the longest stretch with nothing over the base is 6.90-8.90 (2.0 s). Zero orphans: the six `broll-70x2-*`
files are each referenced once.

### SFX (as built): 13 cues, every crest in a measured gap/dip
whoosh-tight 0.033 (cover cut, vol 0.08) · whoosh-tight 0.70 (B1, 0.12) · timpani clicker-a 2.69 (strike, 0.10) ·
Punch 1 5.38 (LOWBALLER, 0.30) · DING-093 8.77 (20x, 0.10) · clicker-a 15.59 (stopwatch, 0.10) · clicker-b 16.36 /
clicker-c 17.85 (7 MONTHS pops, 0.12) · Riser-2s 17.70 (into the climax, 0.14) · Impact_Hit_01-2-short 19.58 (B5 cut,
0.22) · Cash Register-ching 21.10 (353x lands, 0.12) · whoosh-tight 23.86 (B6, 0.10) · Kick_Impact_01-short 26.83
(receipt line 2, 0.22). Durations/fades in the constants file.
**Masking batch (ONE, row 7a, medium.en CPU, 40 staggered-window decodes, control = spine through 48k AAC):** the
only regression was **"20x on lab" -> "20x on loud"** (window 8.2-10.9) under the planned B3 whoosh (t 10.30, its
0.18 s build riding the tail of "lab"). LAB is the named project and the cue was decoration on a content-zone entry,
so it was **DELETED** (`_qa/whisper/sfx_cues.json` still lists it as S5; the constants file does not). Every other
window decoded the same as the control or better. The final render's caption verify reads "20x on lab" in the whole
file (p 0.82) and both 8-11 s windows.

### Captions (as built)
Canonical builder, montserrat, on `whisper-words-verified.json` (`_qa/whisper/build_caps.sh`, `--max-short 4
--max-secs 1.4`): "we're at a 353x" -> "right? what a 353x" (the JSON omitted the word at 19.08-19.28), the zero-length
"I" (21.54) -> "it", "lab" -> "$lab", "Lo" onset 14.40. See needs_review in the build report for the two words the
decodes split on.

### QA on the render
gate PASS (`_qa/gate.txt`) · blackdetect: none · loudness -24.2 LUFS / peak -7.4 dBFS (spine -24.6 / -7.4) ·
60 handoff frames (`_qa/frames/sheet_0-5.jpg`), pop frames (`_qa/frames/pops/pops.jpg`): no collisions; the LOWBALLER
slam (f169-171) and the K4 line-2 pop (f810-811) overshoot by design for 2-3 frames and settle by f176 / f816.
