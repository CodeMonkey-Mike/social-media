# BROLL-PLAN: evaa-ath clip 3 `small-bets-compound-into-the-millions` (full)

Stage 1 (PLAN) authored 2026-11-30 by remotion-builder. The images are generated from `broll-images.json`
by the batch graph, checked by `visual-qa`, then built in stage 2.

- Title: "I Put $80 on LAB and It Did a 350x. Do That 3, 4, 5 Times and You're in the Millions"
- Spine: `shorts/evaa-ath/render-assets/small-bets-compound-into-the-millions.mp4` (GOP-staged copy of `-final.mp4`),
  1080x1920, **25 fps, 771 decodable frames** (last at 30.80 s, held: container video 31.08 s, audio 31.128 s).
  The last word "millions" ends at **31.04**, so the comp must run to at least **frame 777 (31.08 s)** with the last
  video frame held; never cut the audio short of 31.04.
- Public dir: `video-creation/shorts/evaa-ath/render-assets` · batch image code: **`eath3`** (every file is
  `broll-eath3-*`, a name no sibling clip uses; checked `render-assets/`: no `broll-*` file exists yet).
- Scoped directives (`clip_directives.py --batch evaa-ath --clip 3`): **none (0 of 0)** -> the full coverage
  budget applies, no exemption.
- **Measured seam = 854** (row-gradient scan at t 1 / 12 / 28, all three: row 853 = 11, row 854 = 95 luma):
  the screen-share content zone is **1080 x 854**, the webcam is below. Pass `seam: 854` to `BrollLayer`.
- Accent: LAB lime green (`#B5F23A`-ish, from `LAB.png`) for the LAB beats; EVAA electric indigo-blue
  (`#3A00E0`-ish, from `evaa.png`) for the EVAA beat; gold/yellow for the money numbers ($80, 350x, millions).
- No-duplicate note: clips 2 and 7 of this batch (`evaa-run-two-weeks-old-keep-a-moon-bag` + impact) also name
  LAB and EVAA. This clip's visuals are built on its OWN idea, small bets that stack: a tiny flask beside a gold
  mountain (cover), chips on a betting table (hook), powder kegs of cash ("dry powder"), a tower of stacked cubes
  ("build on top of each other") and a staircase of coin stacks (climax). Batch `evaa-again` already used a
  boiling / launching / colossal LAB flask and a LAB coin breaking a ceiling, so none of those are reused here. If
  a sibling's stage-1 plan lands on the same concept, stage 2 flags it.

## Base content zone (measured from frames of the spine)
| t (s) | content zone (upper 854 px) |
|---|---|
| 0.00-end | **Static.** The KaspaRocket "How the AMM Works" page (Deep Dive card, four numbered sections). It does NOT match the words (the clip plan says so). |
| 0.00-end | The viewer chat bubble **"@jhonnyg3225: should of put 1000 on evaa lol"** lower-left, **x 0-395, y 702-778**, on screen for the WHOLE clip. It is the HOOK's receipt: Mike reads it out at 0.00-3.34. |

Face zone: Mike talking to camera, lively, no big gestures. Because the screen-share is off-message, the budget
sits in the UPPER half of the band (33 %, below), and the base stretches carry code cards, but the content zone
still shows in real stretches (0.04-4.44 with the comment he reads, 7.05-15.28, 17.36-22.80, 25.60-28.40).

## Transcript notes for the stage-2 caption build (`whisper-words.json` checked against the audio)
- **OMITTED WORDS at 8.02-9.70:** the JSON jumps from "idea" (8.02) to "Like" (9.70), but 8.02-8.50 measures
  **-17.8 dB** and 8.50-9.00 **-22.7 dB** (his speech level; true pauses here are -60 dB and below). The tighten
  plan says the line reads "I had no idea **that it was going to be** like a 350x within five months". Decode that
  window, patch the words into `whisper-words-verified.json` and caption from it (a PHRASE_CORRECTION cannot add
  missing words).
- STT fixes (clip-plan `stt_caption_fixes`, checked against this clip's own words): "a bar" (1.90-2.74) ->
  **EVAA**; "lab." (6.56-7.00) -> **LAB**; "sons of dry powder" (17.36) -> **tons** of dry powder; "able"
  (22.84-23.08) -> **EVAA**; "Rotated in to" -> rotated into; "million" (30.76) -> **millions** (the clip plan's
  line; confirm by ear); "$80" and "350x" stay as is. "is is" (26.54-27.32) and "like like" (27.84-28.46) are his
  own doublings: caption them as spoken unless the canonical stutter-collapse is the house call.
- He READS the chat at 0.00-3.34 ("Should have put a thousand on EVAA, man"); caption it as spoken.
- No generated image carries any number. Every figure ($80, 350x, 5 months, 3X/4X/5X, MILLIONS) is code-drawn.

## Reference gate (run LIVE: `ls schedule-tweets/images/reference/`, 2026-11-30, 51 entries)
| project | named in the clip? | bucket | action |
|---|---|---|---|
| **LAB** | yes, "I had only put $80 on LAB" (6.56) | lesser-known WITH reference on disk: **`LAB.png`** (lime-green round-bottom flask, liquid swirl, three bubbles at the upper left, "LAB" wordmark, dark pixel-art backdrop) | Every LAB image beat (T, B1) is generated WITH the ref attached. The flask ICON only, never the "LAB" wordmark (generated lettering garbles). The flask wording is the one visual-qa wrote after batch `evaa-again` got a "?"-shaped hook on the neck: ONE straight neck, ONE closed ring rim, no hooks. The code cards (K2, K3) use the REAL mark: stage 2 copies `reference/LAB.png` to `render-assets/logo-eath3-lab.png`. |
| **EVAA** (EVAA Protocol) | yes, twice: the chat line he reads (1.90) and "one of which was EVAA" (22.84) | lesser-known WITH reference on disk: **`evaa.png`** (three white slanted slabs stacked into a stylized E, on electric indigo-blue) | The EVAA image beat (B3) is generated WITH the ref attached; the emblem only, no "EVAA" lettering. K3 may use the real mark, copied to `render-assets/logo-eath3-evaa.png`. |
| Kaspa / KaspaRocket | not said; only the base page shows it | n/a | shown by the base, nothing generated |
| TON | not said (EVAA runs on TON, `toncoin-ton.png` exists) | n/a | no beat, no image |

## Budget
Zone/full-screen beats with an image: **4** -> B1 2.61 + B2 2.08 + B3 2.80 + B4 2.68 = **10.17 s of 31.08 s =
32.7 % b-roll, 67.3 % base** (band 25-35 / 65-75). Upper half of the band on purpose: the screen-share is an
unrelated page for the whole clip. Stage 2 must NOT lengthen any beat (B1-B4 are already at the ceiling a 35 % cap
allows, with ~0.7 s of slack). Full-screens: **2** (hook 4.44, climax 28.40; firm cap 3), 21 s apart, no
base-flash risk. Plus 1 small alpha overlay over the base inside a code card (O1, not zone coverage), 5 code-drawn
cards over the base or over a full-screen (K0-K4, not zone coverage) and the frame-0 cover.
**Images to generate: 6** (4 beats + 1 overlay source + 1 cover).

**Aspect choice (deliberate, from batch `ripping` + `evaa-again` QA):** the content zone is 1080 x 854 (1.26:1).
A 9:16 image cover-fitted into it keeps only the middle ~50 % of its height, so the two CONTENT-zone images
(B2, B3) are requested as **3:2 landscape** (cover-fitted, 3:2 keeps all of the height and ~84 % of the width,
the subject in the centre). Full-screens (T, B1, B4) are 9:16 vertical. O1 is 1:1 on pure black.
**Placement wording (from `evaa-again` QA, where three subjects came back higher than asked):** every prompt gives
the subject's position as percentages of the image height, and every full-screen that carries code text keeps a
named empty band for it.

## Beats (times = seconds on the final spine; frame = t x 25)
| # | t in-out (s) | spoken line | mode | visual | file (render-assets/) | ref |
|---|---|---|---|---|---|---|
| T | frame 0 only | (cover) | thumb | The small glossy 3D LAB flask glowing lime green on a dark reflective floor, dwarfed by a towering mountain of blank gold coins and plain gold bars right behind it; everything in the bottom 55 %, the top 45 % empty dark navy sky for the CODE-DRAWN title (suggested: big gold "$80 -> 350X" + white "NOW DO IT 3 TIMES") | `broll-eath3-thumb.png` | LAB.png |
| base | 0.04-4.44 | "Should have put a thousand on EVAA, man. Yeah, man." | base (+ K0) | frame 1 onward = the real base: Mike + the chat bubble he is reading. Deliberate base: the comment IS the hook. | - | - |
| K0 | 0.30-3.30 | (same) | code highlight | a pulsing yellow outline + short arrow on the REAL chat bubble (x 0-395, y 702-778), the arrow coming from the upper right; nothing covers the bubble's text. Check it against the caption band at the seam (the bubble's bottom edge is 76 px above 854). | code | - |
| B1 | 4.44-7.05 | "I had only put $80 on LAB." | **FULL (hook)** | a dark felt betting table seen from a low angle, a small stack of four plain lime-green chips sliding onto a glowing outlined square that shows the flat LAB flask icon; dark casino bokeh above (empty top 35 % for the K1 stamp) | `broll-eath3-hook-chips.png` | LAB.png |
| K1 | 5.40-7.00 | "$80 on LAB." | code stamp on B1 | big GOLD "$80" slam-in on "$80" (5.46) in the empty top third of B1, small white "ONLY" above it; gone by 7.00 (before B1 ends) | code | - |
| base | 7.05-15.28 | "I had no idea that it was going to be like a 350x within five months. I did the 350x," | base (+ K2) | the base; 7.05-9.70 pure base ("I had no idea that it was going to be"), then the counter | - | - |
| K2 | 9.70-14.70 | "like a 350x within five months. I did the 350x," | code counter card | lime counter "1X" ticking up to **"350X"** landing ON "350x" (10.98), the REAL LAB mark (`logo-eath3-lab.png`) beside it, a small white **"IN 5 MONTHS"** line on "five months" (12.16), re-pop of 350X on the second "350x" (13.70). Upper-middle of the content zone (y ~150-560), clear of the chat bubble; ends 14.70, before B2 | code | - |
| B2 | 15.28-17.36 | "loads and loads of dry powder," | content | "dry powder" taken literally: a dark old storehouse full of wooden powder kegs, lids off, every keg overflowing with blank gold coins and bundles of plain green cash, the front keg glowing brightest, gold dust in the light | `broll-eath3-powder-kegs.png` (3:2) | - |
| base | 17.36-22.80 | "tons of dry powder, and then I rotated into other plays, and one of which was" | base (+ K3) | 17.36-18.90 pure base, then the link card | - | - |
| K3 | 18.90-22.70 | "and then I rotated into other plays, and one of which was" | code link card + O1 | the REAL LAB mark pops on the left (18.94 "then"), the O1 glowing rotate arrows spin in the centre from 19.82 ("rotated"), three small blank "?" chips fan out on the right on "other plays" (21.04); "PROFITS ROTATED" small caps line under it. Upper-middle of the content zone, clear of the chat bubble; HARD out at 22.70 so B3's hard cut on "EVAA" reads as the answer | code + `broll-eath3-ovl-rotate.png` (alpha) | - |
| B3 | 22.80-25.60 | "EVAA. So they just build on top of each other." | content | a tower of three glossy glowing cubes on a dark stage: a lime-green cube at the bottom (LAB's colour, no mark), an electric indigo-blue cube on it carrying the white EVAA emblem, and a gold cube being lowered onto the top in a beam of light | `broll-eath3-evaa-stack.png` (3:2) | evaa.png |
| base | 25.60-28.40 | "All you gotta do is, is do that like, like" | base | deliberate breather before the climax; face carries it | - | - |
| B4 | 28.40-31.08 (end, HARD in) | "three, four or five times and you're in the millions." | **FULL (climax)** | five stacks of blank gold coins rising left to right like a staircase, each about twice as tall as the last, the fifth bursting into a fountain of gold coins and lime + gold fireworks, a small faceless silhouette with raised arms at the foot of the first; the top third empty starry sky for K4 | `broll-eath3-climax-stairs.png` | - |
| K4 | 28.46-31.08 | "three, four or five times and you're in the millions." | code counter on B4 | in B4's empty top third: **"3X"** on "three" (28.46), **"4X"** on "four" (28.78), **"5X"** on "five" (29.42), then a big gold **"MILLIONS"** slam on "millions" (30.76); each step replaces the last, one line at a time | code | - |

Collision notes for stage 2: nothing starts under the frame-0 cover (K0 starts 0.30). K0 ends 3.30, 1.14 s before
B1. K1 lives only on B1 (in at 5.40, out at 7.00, B1 out at 7.05). K2 (9.70-14.70) ends 0.58 s before B2. K3
(18.90-22.70) ends 0.10 s before B3, same region: it must be fully gone first (hard out, no fade tail past 22.70).
K4 lives only on B4. No two code cards ever share a time window. Every card avoids the chat bubble box
(x 0-395, y 702-778) and the caption band at the seam. Pull QA frames one frame INSIDE each window (row 7b).
Max stretch without a zone image: 7.05-15.28 (8.23 s), deliberately base: 7.05-9.70 pure base, then K2 runs over it.

## SFX (proposed; stage 2 picks/trims from `assets/sfx/library.json` and whisper-verifies masking)
| t (s) | cue | why |
|---|---|---|
| 0.04 | `transition_rapid_whoosh-tight.wav` | cover -> base cut |
| 0.30 | soft tick/pop from the library (low) | K0 highlight on the chat comment |
| ~4.1 (crest 4.44) | `Cinematic Whoosh 06.wav` | hook full-screen in, in the 0.56 s pause after "Yeah, man." |
| 5.46 | `Cash Register-ching.wav` | "$80" stamp |
| 10.98 | `Boom - Big Reveal-short.wav` (low; check "350x" survives it) | 350X lands |
| 13.70 | `DING-093.wav` (low) | second "350x" re-pop |
| 15.28 | `transition_rapid_whoosh-tight.wav` | dry-powder beat in |
| 19.82 | short whoosh / swish from the library | rotate arrows spin |
| 22.80 | `Cinematic Whoosh 02.wav` | EVAA tower in (the answer) |
| ~26.4 (crest 28.40) | `Riser Sound Effect-2s.wav` -> short impact at 28.40 | climax full-screen |
| 28.46 / 28.78 / 29.42 | one light ding per step (one shared cue, low) | 3X / 4X / 5X |
| 30.76 | `Cash Register Kaching  Sound Effect HD.mp3` or a gold-coin shower, AFTER the word if it masks "millions" | MILLIONS payoff |

All cues get the one batched masking check (row 7a). The likeliest maskers: the 10.98 boom on "350x", the step
dings on "three/four/five" and the closing cue on "millions" (move it off the word before lowering it).

## Zero orphans
6 generated files, each used exactly once: T (frame 0), B1, B2, B3, B4 (zone/full) and O1 (alpha overlay inside
K3). K0-K4 are code-drawn; `logo-eath3-lab.png` / `logo-eath3-evaa.png` are copies of the reference files for the
code cards (stage 2). Every base row is intentional. A failed image at stage 2 is remapped, never regenerated by the
builder: B2/B3 -> a code-drawn card (keg/cash card; the real EVAA mark on a stacked-cube card) or base; B1 -> a
code-drawn "$80 on LAB" card with the real LAB mark; B4 -> a code-drawn staircase counter; T -> a clean full-screen
image of this clip (B4 or B1) with the code title; O1 -> code-drawn rotate arrows (SVG).

## STAGE 2 BUILD RECORD (2026-11-30, remotion-builder): the plan of record as BUILT
Composition `EvaaAthSmallBets` (`remotion/src/EvaaAthSmallBets.tsx` + `constants-evaa-ath-small-bets-compound-into-the-millions.ts`
+ `captionsEvaaAthSmallBets.ts`), 1080x1920 @30, **933 frames = 31.100 s** (the spine's last video frame is pts 31.04,
held to 31.08, so the stage-1 "last at 30.80" note was a frame-count estimate; the comp stays inside both tracks).
Render `remotion/out/evaa-ath/3-small-bets-compound-into-the-millions.mp4` (ONE full render + ONE splice, see below).

**Images: all 6 visual-qa PASS, all used, no remap.** Persona-inspected again at stage 2: no real face, the only marks
are the requested LAB flask (B1 felt, cover) and EVAA emblem (B3), both generated from the reference files.
O1 `broll-eath3-ovl-rotate.png` converted IN PLACE to true RGBA (alpha-from-luminance); the checked RGB original is
`_qa/build/ovl-rotate-original-rgb.png`. Logos for the code cards: `logo-eath3-lab.png` (LAB.png as-is) and
`logo-eath3-lab-flask.png` (the flask keyed on its lime, 4x), `_qa/build/prep_assets.py`. The EVAA mark was not needed
in a code card (B3 carries it).

**Retimes vs the plan (measured on the spine's RMS + one medium.en word decode; all inside the 25-35 % band):**
| beat | plan | built | why |
|---|---|---|---|
| B1 FULL hook | 4.44-7.05 | **4.30-7.00** | the real "man. / I" gap is 4.24-4.36 (the JSON's zero-length "man." at 4.44 was wrong) |
| K1 "$80" | 5.40-7.00 | **5.38-6.92** | "$80" onset 5.40 (dip at 5.36) |
| K2 counter | 9.70-14.70 | **9.56-14.70**, lands 10.82, "IN 5 MONTHS" 12.10, re-pop 13.56 | measured onsets of "like" / "350x" / "five" / "350x" |
| K3 rotate card | 18.90-22.70 | **18.90-22.70**, spin 19.54, chips 20.86/21.00/21.14 | first render had it out at 22.64: frame 680 flashed the bare page between card and B3, fixed by splice |
| B3 EVAA tower | 22.80-25.60 | **22.70-25.56** (hard cut both edges) | the "was / EVAA" dip is at 22.66 |
| B4 FULL climax | 28.40-end | **28.26-end** (hard in) | silence 28.20-28.30 before "three" (onset 28.32) |
| K4 steps | 28.46/28.78/29.42/30.76 | **28.32 / 28.84 / 29.28 / 30.70** | measured onsets of three / four / five / millions |
Coverage: B1 2.70 + B2 2.08 + B3 2.86 + B4 2.84 = **10.48 s of 31.10 s = 33.7 % b-roll, 66.3 % base**. Full-screens 2.
Max stretch without a zone image 7.00-15.28 (8.28 s), deliberate base with the K2 card over 9.56-14.70. Zero orphans:
6 generated files, each referenced once (cover, B1-B4, O1 inside K3).

**Captions:** `whisper-words-verified.json` (built by `_qa/whisper/make_verified.py`, whose header lists every fix):
the omitted "that it was gonna be" (8.06-9.54) patched in; EVAA x2, tons, into; "million" captioned **millions** (the
clip-plan line) although both decodes hear "million" and the tail shows no sibilant: in needs_review.

## SFX (built; ONE offline masking batch, `_qa/whisper/sfx_mask.py`, 34 decodes, CPU medium.en)
| t (s) | cue | vol | dur/fade | for |
|---|---|---|---|---|
| 0.00 | transition_rapid_whoosh-tight | 0.10 | 0.28 / 0.10 | cover -> base cut |
| 4.27 | Boom - Big Reveal-short | 0.14 | 0.70 / 0.30 | hook B1 in (crest 4.30, in the gap) |
| 5.24 | Cash Register-ching | 0.10 | 0.55 / 0.25 | "$80" stamp |
| 10.63 | DING-093 | 0.07 | 0.45 / 0.20 | 350X lands |
| 15.10 | transition_rapid_whoosh-tight | 0.10 | 0.42 | B2 kegs in |
| 19.32 | transition_rapid_whoosh-tight | 0.08 | 0.42 | rotate arrows spin |
| 22.50 | transition_rapid_whoosh-tight | 0.10 | 0.42 | B3 EVAA tower in |
| 26.24 | Riser Sound Effect-2s | 0.20 | 2.08 | build into the climax |
| 28.23 | Boom - Big Reveal-short | 0.18 | **0.60 / 0.30** | climax B4 cut (TIMING fix: at 0.90 the tail rode "four or") |
| 30.58 | Cash Register-ching | 0.08 | 0.50 / 0.25 | MILLIONS slam |
Masking batch: 14 of 17 windows SAME as the encode-matched control; the 3 DIFF were a garbled control window
(k2ding-w0), a mix reading CLOSER to the truth than the control (rotate-w1), and climax-w2 (fixed by the timing cut
above). The step dings on three/four/five planned at stage 1 were left out (each would sit on its word).
