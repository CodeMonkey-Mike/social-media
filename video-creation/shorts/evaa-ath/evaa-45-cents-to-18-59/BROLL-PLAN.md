# BROLL-PLAN: evaa-ath clip 1 `evaa-45-cents-to-18-59` (full)

Stage 1 (PLAN) authored 2026-11-30 by remotion-builder. The images are generated from `broll-images.json`
by the batch graph, checked by `visual-qa`, then built in stage 2. Nothing here is generated, composed or rendered.

- Title: "We Got Into EVAA Around 45 Cents. It Just Ran to $18.59"
- Spine: `shorts/evaa-ath/render-assets/evaa-45-cents-to-18-59.mp4` (GOP-staged copy of `-final.mp4`), 1080x1920,
  25 fps, video + audio both **47.32 s** -> `durationInFrames` **1183** (47.32 x 25). NOTE for stage 2: the stream
  holds only **1174** decoded frames over those 47.32 s (VFR, ~9 held frames at desilence joins); OffthreadVideo seeks
  by timestamp, so build to 1183 and pass `--expect-frames 1183`, but eyeball the joins in frame QA.
- Captions from `whisper-words.json` (the canonical builder, montserrat). Public dir `video-creation/shorts/evaa-ath/render-assets`.
- Batch image code **`eat1`**: every file is `broll-eat1-*`, a name no sibling clip uses.
- Scoped directives (`clip_directives.py --batch evaa-ath --clip 1`): **none (0 of 0)** -> the full coverage
  budget applies, no exemption.
- **Measured seam = 854** (row-gradient scan at t 2.5 / 10 / 25 / 40, all four = 853/854): the screen-share
  content zone is **1080 x 854**, the webcam below. Pass `seam: 854` to `BrollLayer`. Captions at the default
  `capY` 815 (band ~765-865), so every code card in the content zone ends above y ~740.
- Accent: EVAA electric indigo **`#3400EC`** (sampled from `evaa.png`, RGB 52,0,236) for EVAA beats and card
  frames; GOLD for prices ($, cents); GREEN for the multiple and the gains.
- No-duplicate note: clip 6 (`evaa-45-cents-to-18-59-impact`) is the same topic and shares the 0-5 s hook and the
  18.59 line. THIS clip's concepts are: cracked copper coin hatching the emblem (cover), mega-bubble shoving the
  bubble field (hook), beanstalk, opening vault, miner uncovering the emblem crystal at the bottom of a mine, boarding
  bullet train, erupting volcano (climax), neon zigzag arrow (overlay). Clip 6 must use different ones. Checked
  against the sibling worklists on disk at plan time (clips 2, 3, 4: `eat2`/`eath3`/`eath4` names, no clash): B5 was
  moved off a candle-bar staircase because clip 4 (`fomo-tops`, a candle-bar mountain) and clip 3 (`climax-stairs`)
  sit too close to it. Prior EVAA batches
  (`evaa-again`) already used: emblem on a candle column, arena monument + crowd, rocket launch in a wasteland,
  reservoir tower, express elevator, Lambo, coin surfing a wave: none of those is repeated here.

## Stage 2: remaps + retimes of record (2026-12-01, remotion-builder stage 2)
Composition `EvaaAth45Cents` (`remotion/src/EvaaAth45Cents.tsx` + `constants-evaa-ath-evaa-45-cents-to-18-59.ts` +
`captionsEvaaAth45Cents.ts`), 30 fps, **1420 frames = 47.333 s** (the render tool renders at 30; the 25 fps spine is
resampled by OffthreadVideo). Every time below is in seconds; cuts were placed on the spine RMS (20 ms hops, `_qa/whisper/rms.py`).

- **B3 REMAP (the one image FAIL after 2 rounds):** `broll-eat1-beanstalk.png` (emblem top at ~8-9 % of the height,
  ~17 % wide, under the platform top UI) is NOT used. Beat B3 is the code-drawn `EvaaRunUp` card (see the beat table),
  opaque over the content zone like a content-mode image, every element in y 170-830. The failed file left
  `render-assets/` for `_qa/rejected/broll-eat1-beanstalk.FAILED-final.png` (zero orphans). Never regenerated here.
- **Retimes (all inside the plan's budget):** B3 in 11.00 -> **10.80** (the "cap. | And" dip 10.74-10.80); B4 17.18 ->
  **17.12** (silence 17.09-17.15), out 19.58 -> **19.50**, HARD both edges on the kick; B5 24.10 -> **23.74** (the
  "Right. | So" dip, so the mine lands on "So the lowest", not mid-"the"); B6 30.00 -> **29.90** (silence 29.88-29.96),
  out **31.93**; B7 41.20 -> **41.18** (silence 41.18-41.36), HARD both edges.
- **Cards:** K1 6.74-10.70 (stamp 8.74); K2 13.94-17.06 (lands 15.42, the "six | million" dip); K3 22.50-23.68
  ("MORE LIKE 65X"); K4 28.10-29.86 (re-pop 29.36); K5 31.97-41.18 (re-pop 34.56, arrow 35.72, counter from 36.34,
  lands **38.80** in the "nine | cents" dip, the tooltip shows $18.59 from ~38.92; flash 39.76 after "man."), HARD out
  on B7's cut. No card ever shows 112x; no multiple he did not say.
- **Caption band moved to capY 1000** (the bare wall + lamp shades between the seam and Mike's hair, y ~1150+ all
  clip; same choice as sibling clip 2 on the same webcam), so the K cards may run to y ~806 without touching a caption.
- **O1** arrow alpha-from-luminance in place (RGB original `_qa/build/ovl-arrow-original-rgb.png`), 44.70 -> the end,
  left 205 / top 100 / width 380: the arrow draws at x ~239-552, y ~110-328 over the chart's left half, clear of the
  price labels (x >= 765).
- **Coverage of record:** B1 1.54 + B3 card 3.10 + B4 2.38 + B5 3.26 + B6 2.03 + B7 3.42 = **15.73 s of 47.33 s =
  33.2 %** (band 25-35), base 66.8 %. Full-screens 2 (hook, climax). Generated images used: 6 of the 7 PASS images
  in beats + the cover (T) + O1 = every PASS image exactly once.

## Base content zone (measured from frames of the spine, frame-diff scan of the 1080x854 crop)
| t (s) | content zone (upper 854 px) |
|---|---|
| 0.00-4.92 | **Crypto bubbles**: a huge green-rimmed **EVAA +460%** bubble (with the emblem) center-top, the field of small red/green bubbles around it (QRL, NES +105%, PONS...). This IS the hook receipt: he says "This is EVAA. Look at that" and reads "460 percent" off it. |
| 4.92 | Hard cut (segment join) to the **CoinMarketCap EVAA Protocol** page. |
| 4.92-36.40 | CMC page, **24h price chart** (x ~200-800, y ~110-380; price tags at x ~765-795, y ~150-180, ~16.1-16.3), left rail with Market cap ~$288M, CMC AI row (y ~490-560), the **Markets table** (Binance Alpha, Bitget, Gate, KuCoin, Aster; y ~600-850), a Rainbet ad block right (rotates every few s). Static apart from the ads. |
| **36.40-41.20** | **THE RECEIPT**: his cursor hovers the chart peak, tooltip box (x ~470-690, y ~120-190) reads **$18.1** at 36.4 then **Price: $18.59, 11/30/2026 3:45 PM, Vol 24h $612.93M** from **~38.92** (lands on "fifty nine cents", 38.16-39.48). Must stay visible: base only, plus a card in the LOWER band (y >= 480). |
| 41.20 | Hard cut (join; the whole frame jumps). |
| 41.20-47.32 | The same CMC 24h chart, no tooltip. |

Face zone: no hands-over-face reaction in this clip (frames at 0.5-46.5 s); he looks at the screen in the hook and
at the camera from ~25 s on. The two full-screens (2.16, 41.20) do not hide a reaction the base needs.

## Transcript notes for the stage-2 caption build
- STT fixes (clip-plan `stt_caption_fixes`, checked against THIS clip's words): "Ava" (0.54-0.88) -> **EVAA**;
  "2" + ".9" (8.76-9.76) -> **2.9 million**; the clip-plan's "holy rock amoria" is already "Holy guacamole" here (42.32-43.40).
- **"four hundred and eight." (2.90-3.56)**: the clip plan reads this line as "400 and... 460 percent (confirm by
  ear)". "eight" may be a mis-hear of a cut-off word. Confirm by ear / the caption verify; if it is not "eight",
  caption "400 and..." and never put "408" on screen.
- **112x**: he says "instead of a hundred and twelve X is more like a sixty five X" (19.64-23.54). Per the clip-plan
  callout, NOTHING written for this clip (cover, cards, overlays) says 112x; only the spoken caption carries it.
- Restarts: "If you're, if you're buying" (32.96-33.78) and "this is going to, this is going to keep going"
  (45.62-47.32): stage 2 decides collapse vs as-spoken via the canonical stutter rules.
- Word gaps: none over 0.35 s (largest 39.48-39.72 and 41.98-42.32): no sign of omitted speech, still run the
  caption verify on the final render.

## Reference gate (run LIVE: `ls schedule-tweets/images/reference/`, 2026-11-30, 50 entries)
| project | named in the clip? | bucket | action |
|---|---|---|---|
| **EVAA** (EVAA Protocol) | yes, "This is EVAA" (0.54) and the whole clip | lesser-known WITH reference on disk: **`evaa.png`** (three white slanted slabs stacked into a stylized E, electric indigo `#3400EC` square) | EVERY EVAA-branded image (T, B1, B3, B4, B5, B6, B7) is generated WITH the ref attached. No "EVAA" lettering (the emblem IS the brand; generated lettering garbles). |
| TON | no (EVAA runs on TON; `toncoin-ton.png` exists, tonviewer.com sits on the CMC rail) but never said | n/a | no beat, no image |
| CoinMarketCap, crypto-bubbles tickers (QRL, NES, PONS...), Binance Alpha, Bitget, Gate, KuCoin, Aster, Rainbet | only on the base screen, never said | n/a | shown by the base, nothing generated |

## Budget
Zone/full-screen image beats: **6** -> B1 1.54 + B3 2.90 + B4 2.40 + B5 2.90 + B6 1.95 + B7 3.40 = **15.09 s of
47.32 s = 31.9 % b-roll, 68.1 % base** (band 25-35 / 65-75). Full-screens: **2** (hook 2.16, climax 41.20; firm
cap 3), 37.5 s apart, no base-flash risk. Plus 1 alpha overlay over the base (O1, not zone coverage), 5 code-drawn
number cards over the base (K1-K5, not zone coverage) and the frame-0 cover.
**Images to generate: 8** (6 beats + 1 overlay source + 1 cover).

**Aspect choice (deliberate):** the content zone is 1080 x 854 (1.26:1). A 9:16 image cover-fitted into it shows
only the middle ~50 % of its height, so the four CONTENT-zone images (B3, B4, B5, B6) are requested as **3:2
landscape** (cover-fit shows ~84 % of the width and all of the height; every prompt keeps its subject in the central
band). The full-screens (T, B1, B7) are 9:16 vertical; O1 is square on black.

Longest base stretches (both deliberate): **31.95-41.20 (9.25 s)** = the 45-cent card, then the live $18.59 tooltip
receipt with the K5 card evolving under it; **3.70-11.00 (7.30 s)** = the +460% bubble he is reading, the cut to the
CMC page, then K1 from 6.70.

## Beats (times = seconds on the final spine; frame = t x 25)
| # | t in-out (s) | spoken line | mode | visual | file (render-assets/) | ref |
|---|---|---|---|---|---|---|
| T | frame 0 only | (cover) | thumb | A small plain unmarked copper coin cracked open like an egg on a dark floor, the EVAA emblem bursting up out of it in indigo light with gold sparks and copper shards; top 45 % empty dark sky for the CODE-DRAWN title (suggested: small indigo "EVAA" pill + huge gold "45¢ → $18.59" + white "MOST OF US GOT IN HERE"). Never "112x". | `broll-eat1-thumb.png` | evaa.png |
| base | 0.04-2.16 | "This is EVAA. Look at that. Oh my God." | base | the EVAA +460% bubble he is pointing at | - | - |
| B1 | 2.16-3.70 (HARD in/out) | "It just went up to four hundred and..." | **FULL (hook)** | A colossal green-rimmed glass bubble holding the EVAA emblem swells in deep space and shoves a field of smaller empty red/green bubbles aside, shockwave ring (the 3D version of the screen he is on) | `broll-eat1-hook-bubble.png` | evaa.png |
| base | 3.70-11.00 | "Four hundred sixty percent. The lowest you could have gotten in terms of market cap would have been around 2.9 million market cap." | base (+ K1) | back on the +460% bubble exactly as he says it (3.78), then the cut to the CMC page (4.92) | - | - |
| K1 | 6.70-10.90 | "...in terms of market cap ... around 2.9 million market cap." | code card (lower band) | indigo-framed card, label "LOWEST ENTRY · MARKET CAP" pops on "market" (6.76), big GOLD "$2.9M" stamps on "2" (8.76) | code | - |
| B3 | ~~11.00-13.90~~ **10.80-13.90** | "And it ran up. So far it ran up to..." | content | **REMAPPED at stage 2 (image FAILED visual-qa round 2): code-drawn `EvaaRunUp` card**, opaque over 0..854: night chart panel, a green price line that draws up on each "ran up", the REAL EVAA mark (keyed from `evaa.png`) riding its tip. The failed `broll-eat1-beanstalk.png` was moved to `_qa/rejected/broll-eat1-beanstalk.FAILED-final.png`. | code (`logo-eat1-evaa.png`) | evaa.png (keyed in code) |
| K2 | 13.95-17.05 | "three hundred and twenty six million of a market cap." | code counter (lower band) | "$2.9M" (small, grey) -> GREEN arrow -> GOLD counter rolling up to **"$326M"**, landing on "million" (15.50) | code | - |
| B4 | 17.18-19.58 | "There were unlocks and there was token dilution." | content | A huge round steel vault door, the EVAA emblem embossed on it, swinging open, padlocks and chains bursting off, an avalanche of plain glowing indigo tokens pouring out and spreading thin | `broll-eat1-unlock-vault.png` (3:2) | evaa.png |
| base | 19.58-24.10 | "So instead of a hundred and twelve X is more like a sixty five X. Right." | base (+ K3) | CMC page | - | - |
| K3 | 22.45-23.95 | "...a sixty five X." | code stamp (lower band) | big GREEN "≈65x" stamp with a small grey "THE REAL MULTIPLE" line. Never "112x" anywhere. | code | - |
| B5 | 24.10-27.00 | "the lowest possible entry point that any of us could have had" | content | At the very bottom of a dark mine, a faceless miner silhouette with a headlamp and pickaxe has just uncovered the EVAA emblem as a blazing indigo crystal in the rock, a ladder rising out of frame above (found at the bottom) | `broll-eat1-mine-bottom.png` (3:2) | evaa.png |
| K4 | 28.05-29.92 | "in my community is twenty eight cents. Twenty eight cents." | code stamp (lower band) | GOLD "28¢" with small "LOWEST ENTRY" label, pop on "twenty" (28.12), re-pop on the repeat (29.36) | code | - |
| B6 | 30.00-31.95 | "I think most of us got in at around..." | content | A sleek indigo bullet train with the EVAA emblem on its nose at a night platform, faceless silhouettes boarding, the glowing track ahead curving steeply up into the stars | `broll-eat1-boarding-train.png` (3:2) | evaa.png |
| K5 | 32.00-41.12 | "forty five cents. If you're, if you're buying something at forty five cents and it runs to eighteen dollars and fifty nine cents, man. Oh my God." | code card (LOWER band only, y ~480-720: the tooltip above must stay clear) | GOLD "45¢" with "MOST OF US GOT IN" (pop 31.98, re-pop 34.56) -> at "runs to" (35.72) a GREEN arrow grows right -> GOLD **"$18.59"** counts up and lands at **38.92**, the frame the tooltip shows $18.59, re-pops after "cents," (39.50). Holds to 41.12. No multiple he did not say (no "41x"). | code | - |
| B7 | 41.20-44.60 (HARD in on the join) | "It's crazy. Holy guacamole. That is absolutely insane." | **FULL (climax)** | A colossal volcano erupting a geyser of indigo light and plain gold coins into the night sky, the EVAA emblem blazing at the top of the column, faceless silhouettes on a ridge grabbing their heads | `broll-eat1-volcano.png` | evaa.png |
| base | 44.60-47.32 | "And I do think this is going to, this is going to keep going." | base (+ O1) | his conviction close on cam, the CMC 24h chart above | - | - |
| O1 | 44.70-47.24 | "...keep going." | alpha overlay (~380 px wide, over the LEFT/middle of the chart, x ~200-600, y ~120-420; clear of the price tags at x > 740) | thick glowing neon-green zigzag arrow climbing to the upper right with sparkles, on pure black -> stage 2 converts alpha-from-luminance | `broll-eat1-ovl-arrow.png` | - |

Collision notes for stage 2: nothing starts under the frame-0 cover (first graphic 2.16). Every K card lives in the
LOWER content band (y ~480-720, over the CMC AI row / markets table) so the chart and the $18.59 tooltip stay
visible above it, and each card is fully gone before the next zone image covers that band: K1 ends 10.90 < B3 11.00;
K2 ends 17.05 < B4 17.18; K3 ends 23.95 < B5 24.10; K4 ends 29.92 < B6 30.00; K5 ends 41.12 < B7 41.20. O1 starts
44.70, after B7 out at 44.60. No two cards share a window. Pull QA frames one frame INSIDE each window (row 7b), and
check K5 against the tooltip at frames 975-1028.

## SFX (proposed; stage 2 picks/trims from `assets/sfx/library.json` and runs the ONE batched masking check)
| t (s) | cue | why |
|---|---|---|
| 0.04 | `transition_rapid_whoosh-tight.wav` | cover -> base cut |
| crest 2.16 | `Cinematic Whoosh 06.wav` (lead-in rides "Oh my God": keep it low or trim the lead) | hook full-screen in |
| 2.18 | `Boom - Big Reveal-short.wav` (low) | the mega-bubble reveal |
| 3.70 | `kinetic-text/fast-swoosh.wav` | back to the +460% bubble |
| 8.76 | `kinetic-text/knock-pop.wav` | K1 "$2.9M" |
| 11.00 | `Cinematic Whoosh 02.wav` | B3 beanstalk "it ran up" |
| 16.20 (after "million") | `Cash Register-ching.wav` | K2 lands $326M |
| 17.18 | `Impacts/Kick_Impact_01-short.wav` | the vault clunks open |
| 22.60 | `DING-093.wav` (low) | K3 65x |
| 24.10 | `kinetic-text/swoosh-2.wav` | B5 |
| 28.12 / 29.36 | `kinetic-text/pop-1.mp3` x2 | K4 28¢ + re-pop |
| 30.00 | `kinetic-text/whoosh-4.mp3` | B6 boarding |
| 32.00 | `kinetic-text/knock-pop.wav` | K5 45¢ |
| 35.72 -> 38.92 | `Riser Sound Effect-2s.wav` building into the landing | "it runs to eighteen dollars and..." |
| 39.50 (gap after "cents," 39.48-39.72) | `TING SOUND EFFECT.mp3` or `Cash Register Kaching  Sound Effect HD.mp3` (trim the tail before "man.") | $18.59 lands |
| crest 41.20 (gap 41.18-41.38) | `Boom - Big Reveal-short.wav` | climax full-screen |
| 44.70 | `kinetic-text/twinkle.wav` (low) | O1 arrow "keep going" |

Likeliest maskers for the one batched check: the 2.16 whoosh lead-in (over "God."), the riser under 35.7-38.9
(words all the way), and the 39.50 ting tail (into "man."). Try TIMING before gain (row 7).

## SFX (built, stage 2: 17 cues; source of truth = `SFX_EAT1` in the constants file)
Every `t` = crest - attack (library.json). The ONE SFX-masking batch (`_qa/whisper/sfx_mask.py`, 11 regions x 2
staggered windows, mix vs encode-matched 48 kHz AAC control, 44 medium.en CPU decodes, 715 s): every window SAME or the
mix at least as good as the control, except the O1 twinkle (window 43.2-46.4 lost "absolutely insane. And"; the
0.18 s gap before "And" leaves no timing fix; decoration, DELETED). k2b4-w1 "and it was" vs "and there was" is decoder
variance (no cue sounds in 18.06-18.72; the kick ends 17.38).
| crest (s) | cue | vol / dur / fade | event |
|---|---|---|---|
| 0.18 | `transition_rapid_whoosh-tight.wav` | 0.08 / 0.28 / 0.10 | cover -> base |
| 2.17 | `Boom - Big Reveal-short.wav` | 0.14 / 0.35 / 0.20 | B1 hook full-screen in |
| 3.72 | `kinetic-text/fast-swoosh.wav` | 0.10 / 0.45 / 0.15 | B1 out, back on the +460 % bubble |
| 6.77 | `kinetic-text/pop-1.mp3` | 0.12 / 0.70 / 0.20 | K1 card on "market" |
| 8.67 | `kinetic-text/knock-pop.wav` | 0.14 / 0.22 / 0.08 | K1 $2.9M stamp (silence before "2.9") |
| 10.81 | `kinetic-text/whoosh-4.mp3` | 0.12 / 0.55 / 0.15 | B3 EvaaRunUp card in |
| 15.42 | `DING-093.wav` | 0.07 / 0.40 / 0.20 | K2 lands $326M ("six / million" dip) |
| 17.12 | `Impacts/Kick_Impact_01-short.wav` | 0.16 / 0.45 / 0.20 | B4 vault clunks open |
| 22.53 | `kinetic-text/pop-1.mp3` | 0.12 / 0.70 / 0.20 | K3 MORE LIKE 65X |
| 23.73 | `kinetic-text/swoosh-2.wav` | 0.10 / 0.45 / 0.15 | B5 mine |
| 28.13 / 29.37 | `kinetic-text/pop-1.mp3` x2 | 0.12, 0.10 / 0.70 / 0.20 | K4 28¢ + re-pop |
| 29.91 | `kinetic-text/whoosh-4.mp3` | 0.10 / 0.50 / 0.15 | B6 train |
| 31.93 | `kinetic-text/knock-pop.wav` | 0.14 / 0.22 / 0.08 | K5 45¢ |
| 38.79 | `Riser Sound Effect-2s.wav` | 0.12 / 2.02 / - | builds through "18 dollars and 59" into the landing |
| 38.89 | `Cash Register-ching.wav` | 0.12 / 0.30 / 0.12 | $18.59 lands ("nine / cents" dip) |
| 41.20 | `Boom - Big Reveal-short.wav` | 0.18 / 0.50 / 0.25 | B7 climax full-screen |

## Zero orphans
STAGE 2 OF RECORD: 7 PASS files, each used exactly once: T (frame 0), B1 + B7 (full), B4, B5, B6 (content) and O1
(alpha overlay); B3's FAILED beanstalk is out of render-assets (`_qa/rejected/`) and B3 is the code-drawn EvaaRunUp card.
Plan-time text: K1-K5 are code-drawn. Every base row is intentional. A failed image at stage 2 is remapped, never
regenerated by the builder: B3/B4/B5/B6 -> a code-drawn EVAA card (the emblem keyed from `evaa.png` + the beat's
number) or base; B1/B7 -> the other clean full-screen of this clip or a code-drawn full-screen; T -> a clean
full-screen of this clip (B1 or B7) under the code title; O1 -> a code-drawn green arrow.
