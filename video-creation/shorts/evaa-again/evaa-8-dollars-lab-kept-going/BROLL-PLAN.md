# BROLL-PLAN: evaa-again clip 3 `evaa-8-dollars-lab-kept-going` (full)

Stage 1 (PLAN) authored 2026-11-30 by remotion-builder. The images are generated from `broll-images.json`
by the batch graph, checked by `visual-qa`, then built in stage 2.

## STAGE 2 (BUILD, 2026-11-30): remaps of record (this section wins over the stage-1 rows below)
visual-qa round 2 (`broll-visual-qa.md`) ended **FAIL** on two images. Neither was regenerated; both files were moved
to `_qa/rejected/*.rejected-final.png` (out of `render-assets/`) and their beats are now CODE-DRAWN, same windows:
| beat | failed image (reason) | remap (composition `EvaaAgainLabKeptGoing`) |
|---|---|---|
| **B4** 21.05-24.50 content | `broll-eag3-lab-launch.png` (a "?"-shaped hook on the flask neck) | **`LabLaunch`** code card, opaque over 0..854: the REAL LAB flask mark (`logo-eag3-lab-flask.png`, keyed from `reference/LAB.png`) climbing through cloud layers streaming down, lime exhaust plume + bubbles, **GOING** stamped on each "going" (21.94 / 22.90 / 23.86). Window extended 23.85 -> 24.50 so the third stamp lands ("going," ends 24.50). |
| **B5** 29.00-end FULL climax | `broll-eag3-lab-colossus.png` (liquid pouring through the glass) | **`LabClimax`** code full-screen, HARD in at 29.00 (K3 hard-outs into it): the REAL LAB flask mark colossal behind a code-drawn night skyline, light rays, bubbles rising to the stars, three firework bursts; the K3 counter carries on **$4B -> $5B ("growing") -> $6B ("and") -> $7B ("growing.")**. $7B is the title figure Mike set at the 4b gate (review_callouts (d)); he SAYS up to four billion (in needs_review). |
Other stage-2 changes: K1 in at 8.30 (crest of its ching in the breath before "$8"); a real LAB plate (`logo-eag3-lab.png` =
`reference/LAB.png`) is laid on B3 at 14.95-17.45 so the boiling flask reads as LAB; O1 converted to true alpha IN PLACE
with a soft dark disc baked behind it (reads on the white CMC page; original RGB in `_qa/build/hourglass-original-rgb.png`);
K3 is a lime counter card ($1B..$4B ON each number word) with a growing arrow, HARD out at 29.00.
**Coverage (stage 2):** B1 2.50 + B3 2.75 + B4 3.45 + B5 1.733 = **10.43 s of 30.733 s = 33.9 %** content zone covered,
66.1 % base (band 25-35 / 65-75). Full-screens 2 (hook, climax). Images used: thumb (frame 0), hook-reveal, lab-boil,
hourglass-glow (4 generated) + 2 logo files from the reference folder. **Zero orphans**: every `broll-eag3-*` file in
`render-assets/` is referenced exactly once; the two FAILED files are no longer in `render-assets/`.
**SFX shipped (11 cues, `SFX_EAG3`):** cover whoosh 0.033 (dur 0.30 + fade: TIMING fix, at 0.42 its tail rode the shouted
"Oh!") · Boom-short 3.37 (hook) · Cash Register-ching 8.18 (K1) · DING-093 9.75 (K1 re-pop) · timpani-clicker 11.98 (O1)
· whoosh 14.67 (B3) · sudden-shock-tight 18.86 (K2) · whoosh 20.84 (B4) · DING-093 25.32 (K3) · Riser-2s 26.98 ->
Boom-short 28.97 (climax). The ONE offline masking batch (`_qa/whisper/sfx_mask.py`, staggered windows vs the
encode-matched control, medium.en CPU): no cue masks a word (every other DIFF is window-edge noise or the mix reading
better than the control).
**Captions:** `_qa/whisper/build_caps.sh` (canonical builder, montserrat). The shouted opening **"Oh!" (0.30-0.96)** was
missing from `whisper-words.json` (its "Look" was stretched over it); both opening decodes of the control hear it, so it is
patched into `whisper-words-verified.json`; "Ava" -> EVAA. Caption verify on the final render: 87/93 whole-file, the
open words are in the build report's needs_review.

- Title: "EVAA Just Hit 8 Dollars. Everyone Said LAB Would Dump Here Too, Then It Went to 7 Billion"
- Spine: `shorts/evaa-again/render-assets/evaa-8-dollars-lab-kept-going.mp4` (GOP-staged copy of `-final.mp4`),
  1080x1920, **25 fps, 764 frames = 30.56 s of video** (container/audio 30.76 s). Captions from `whisper-words.json`.
- Public dir: `video-creation/shorts/evaa-again/render-assets` · batch image code: **`eag3`** (every file is
  `broll-eag3-*`, a name no sibling clip uses).
- Scoped directives (`clip_directives.py --batch evaa-again --clip 3`): **none (0 of 0)** -> the full coverage
  budget applies, no exemption.
- **Measured seam = 854** (row-gradient scan at t 0.5 / 9.0 / 20.0, all three = 853/854): the screen-share
  content zone is **1080 x 854**, the webcam is below. Pass `seam: 854` to `BrollLayer` in stage 2.
- Accent: EVAA electric indigo-blue (`#3A1FE0`-ish, from `evaa.png`) for the EVAA beats; LAB lime green
  (`#B5F23A`-ish, from `LAB.png`) for the LAB beats; yellow/gold for the "$8" and the billion counter.
- No-duplicate note: clip 1 of this batch (`evaa-still-pumping-into-the-billions`) is also an EVAA clip. This
  clip's EVAA images are an emblem-on-candle-column cover and an arena reveal with a shocked crowd; LAB carries
  the rest. If clip 1's plan lands on the same concept, stage 2 flags it.

## Base content zone (measured from frames of the spine)
| t (s) | content zone (upper 854 px) |
|---|---|
| 0.00-~2.9 | CoinMarketCap **EVAA Protocol** page, **All-time** chart (long red stretch then the spike to 7.7). Chat bubble "@jhonnyg3225: pick out you lambos lol" lower-left (y ~700-780) until ~7.5. |
| ~3.0-~7.5 | Same page, **1M** chart: green, the late spike to 7.6. He is showing it: "look what it is right now". |
| ~7.5-end | Same page, **1W** chart: flat red/green then the vertical spike to the **8.0** price tag (top right, x ~760-790, y ~150-170). This is the "$8" RECEIPT. Market cap $142.84M on the left rail. Static to the end. |
| ~11.0-~11.6 | Chat bubble "@saulhernandez620: time to Dump" pops lower-left. Mike answers it on the next line ("Yeah man, it is gonna dump") -> that beat stays BASE so the trigger shows. |

Face zone: he covers his face with both hands in disbelief around **~19-22 s** and **~24.5-28 s** (during "of
course it's gonna dump soon" and the billion count). Those beats use CONTENT-zone or code visuals only, never a
full-screen, so the reaction stays visible.

## Transcript notes for the stage-2 caption build
- Possible OMITTED word at the very top: `whisper-words.json` starts at 0.58 "Look", but 0.30-0.58 measures
  **-15.4 dB** (speech level; 0.00-0.30 is -28.4 dB). The clip plan says seg 0 opens on a shouted "OH!". Verify
  by ear/Whisper and patch it into `whisper-words-verified.json` if it is there.
- STT fixes (clip-plan `stt_caption_fixes`, checked against this clip's own words): "Ava" (5.32-5.88) -> **EVAA**;
  "Lab" (14.92-15.26) -> **LAB**; "$8" stays "$8". The clip plan's "three billion, four billion, it just kept
  going" is "three billion, four billion, it just kept growing and growing" in this clip's words: caption what
  he says.
- Other word gaps (7.92-8.36, 10.78-11.36, 14.08-14.42, 24.50-24.70, 28.78-29.02) all measure -24 to -30 dB:
  breaths, not dropped words.
- Claim on screen: the count he SPEAKS stops at "four billion, it just kept growing". The title's "7 billion"
  is Mike's 4b-gate correction (clip-plan `review_callouts` (d)); no generated image carries any number.

## Reference gate (run LIVE: `ls schedule-tweets/images/reference/`, 2026-11-30, 50 entries)
| project | named in the clip? | bucket | action |
|---|---|---|---|
| **EVAA** (EVAA Protocol) | yes, "this is EVAA" (5.32) | lesser-known WITH reference on disk: **`evaa.png`** (three white slanted slabs stacked into a stylized E, on electric indigo-blue) | EVERY EVAA beat (cover T, hook B1) is generated WITH the ref attached. No invented logo, no "EVAA" lettering (the emblem IS the brand). |
| **LAB** | yes, "when LAB went on that run" (14.92) | lesser-known WITH reference on disk: **`LAB.png`** (lime-green round-bottom flask with a liquid swirl and three bubbles, "LAB" wordmark, dark pixel-art backdrop) | EVERY LAB beat (B3, B4, B5) is generated WITH the ref attached. The flask ICON only, never the "LAB" wordmark (generated lettering garbles). |
| TON | no (EVAA runs on TON, `toncoin-ton.png` exists, but TON is never said in this clip) | n/a | no beat, no image |
| CoinMarketCap, Binance Alpha, Gate, Bitget, KuCoin, MEXC | only on the base page, never said | n/a | shown by the base, nothing generated |

## Budget
Zone/full-screen beats with an image: **4** -> B1 2.50 + B3 2.75 + B4 2.80 + B5 1.76 = **9.81 s of 30.76 s =
31.9 % b-roll, 68.1 % base** (band 25-35 / 65-75). Full-screens: **2** (hook 3.40, climax 29.00; firm cap 3),
29 s apart, no base-flash risk. Plus 1 small alpha overlay over the base (O1, not zone coverage), 3 code-drawn
badges over the base (K1-K3, not zone coverage) and the frame-0 cover.
**Images to generate: 6** (4 beats + 1 overlay source + 1 cover).

**Aspect choice (deliberate):** the content zone is 1080 x 854 (wider than tall, 1.26:1). A 9:16/2:3 image
cover-fitted into it shows only the middle ~50 % of its height (batch `ripping` lost two images to exactly that
crop). So the two CONTENT-zone images (B3, B4) are requested as **3:2 landscape**: cover-fitted, 3:2 shows ~84 %
of the width and all of the height. The full-screen images (T, B1, B5) stay 9:16 vertical.

## Beats (times = seconds on the final spine; frame = t x 25)
| # | t in-out (s) | spoken line | mode | visual | file (render-assets/) | ref |
|---|---|---|---|---|---|---|
| T | frame 0 only | (cover) | thumb | The EVAA emblem as a huge glossy 3D object glowing indigo-blue, blasting up on a towering column of green candlesticks out of a dark city, shockwave ring + gold confetti; clean dark sky in the top third for the CODE-DRAWN title (suggested: big gold "EVAA HIT $8" + "THEY SAID LAB WOULD DUMP TOO") | `broll-eag3-thumb.png` | evaa.png |
| base | 0.04-3.40 | "(Oh!) Look at that man, and look what it is right now." | base | he points at the EVAA chart (All -> 1M) on frame 1 onward; the "lambos" chat shows | - | - |
| B1 | 3.40-5.90 | "Holy guacamole, this is EVAA." | **FULL (hook)** | EVAA emblem as a colossal 3D monument unveiled in a blinding indigo-blue light burst over a dark arena, green chart streaks behind, a crowd of small faceless silhouettes below grabbing their heads in shock | `broll-eag3-hook-reveal.png` | evaa.png |
| base | 5.90-14.85 | "It's still going up man. $8 man, $8. Yeah man, it is gonna dump, we just don't know when. Like when" | base (+ K1, O1) | the 1M chart rising, then the 1W chart's spike to **8.0** (the receipt), then the "time to Dump" chat he is answering. Deliberate base: this whole stretch IS the screen. | - | - |
| K1 | 8.36-10.90 | "$8 man, $8." | code stamp | big GOLD "$8" punch-in (pop on 8.36, re-pop on the second "$8" at 9.96), left/middle of the chart area, **never over the chart's 8.0 tag** (x ~760-790, y ~150) and above the chat bubble band | code | - |
| O1 | 11.90-14.05 | "it is gonna dump, we just don't know when." | alpha overlay (small, ~260 px, upper-middle of the chart area over the flat part, clear of the spike at x > 700 and of the chat bubble lower-left) | glowing electric-blue hourglass with red-orange sand trickling, on pure black -> stage 2 converts alpha-from-luminance | `broll-eag3-hourglass-glow.png` | - |
| B3 | 14.85-17.60 | "LAB went on that run, it was in the hundreds" | content | the LAB flask (glossy 3D glass) on a dark lab bench starting to boil over, lime bubbles + steam rising, a wall monitor behind with a green line just beginning to climb (no numbers) | `broll-eag3-lab-boil.png` (3:2) | LAB.png |
| base | 17.60-21.05 | "of millions, and it's like yeah of course it's gonna dump soon," | base (+ K2) | face zone: hands over his face (~19-22). Content: the EVAA spike. | - | - |
| K2 | 19.15-21.00 | "yeah of course it's gonna dump soon," | code quote card | RED quote card "“IT'S GONNA DUMP SOON”" with a small grey "EVERYONE, ON LAB" line (the title's "everyone said"), upper-middle of the content zone; ends before B4 | code | - |
| B4 | 21.05-24.50 | "and it just kept on going and going and going," | content (CODE, stage-2 remap) | `LabLaunch`: the real LAB flask mark climbing through clouds on a lime exhaust, GOING x3 | ~~`broll-eag3-lab-launch.png`~~ FAILED -> code | LAB.png (keyed mark) |
| base | 24.50-29.00 | "and it just grew like one billion, two billion, three billion, four billion," | base (+ K3) | face zone: hands over his face again (~24.5-28). Content: the EVAA chart under the counter. | - | - |
| K3 | 25.50-28.95 | "one billion, two billion, three billion, four billion," | code counter card | GOLD/lime counter "LAB" + "$1B" -> "$2B" -> "$3B" -> "$4B", each number popping ON its word (25.56 / 26.36 / 27.22 / 28.38), a green up-arrow growing with it; mid/lower content zone, ~70 % width, base visible around it; ends before B5. It stops at what he SAYS ("$4B"); any "7B" is stage 2's call against the title correction, never invented. | code | - |
| B5 | 29.00-30.80 (past the last frame, HARD in) | "it just kept growing and growing." | **FULL (climax), CODE, stage-2 remap** | `LabClimax`: the real LAB flask mark colossal behind a night skyline, rays, bubbles, fireworks, counter $4B -> $7B | ~~`broll-eag3-lab-colossus.png`~~ FAILED -> code | LAB.png (keyed mark) |

Collision notes for stage 2: nothing starts under the frame-0 cover. K1 (8.36-10.90) and O1 (11.90-14.05) sit
only on base and never overlap each other. O1 ends 0.80 s before B3. K2 ends at 21.00, before B4 at 21.05 (same
region: it must be fully gone first). K3 ends at 28.95, before B5 at 29.00. The two content beats B3/B4 are 3.45 s
apart (no flash issue, they are content-mode). Pull QA frames one frame INSIDE each window (row 7b).
Max stretch without a zone image: 5.90-14.85 (8.95 s), deliberately base: the EVAA chart + the 8.0 tag + the chat
line he answers, broken up by K1 and O1.

## SFX (proposed; stage 2 picks/trims from `assets/sfx/library.json` and whisper-verifies masking)
| t (s) | cue | why |
|---|---|---|
| 0.04 | `transition_rapid_whoosh-tight.wav` | cover -> base cut |
| ~2.9 (crest 3.40) | `Cinematic Whoosh 06.wav` | hook full-screen in on "Holy guacamole" |
| 3.40 | `Boom - Big Reveal-short.wav` (low; check it does not mask "Holy guacamole") | the EVAA reveal |
| 8.36 | `Cash Register-ching.wav` | "$8" stamp |
| 9.96 | `DING-093.wav` (low) | second "$8" re-pop |
| 11.90 | soft tick/accent from `accents/` (or none if it masks "it is gonna dump") | hourglass |
| 14.85 | `transition_rapid_whoosh-tight.wav` | LAB beat in (the topic turn) |
| 19.15 | `WAIT WHAT  SOUND EFFECT.mp3` or a short accent, AFTER "soon" only if it masks | the doubters' quote |
| 21.05 | `Cinematic Whoosh 02.wav` | LAB launch |
| 25.56 / 26.36 / 27.22 / 28.38 | light ding per counter step (one shared cue, low) | the billion count |
| ~27.0 (crest 29.00) | `Riser Sound Effect-2s.wav` -> `Impacts/` short kick at 29.00 | climax full-screen |

All cues get the one batched masking check (row 7a); the count dings and the 3.40 boom are the likeliest maskers.

## Zero orphans
6 generated files, each used exactly once: T (frame 0), B1, B3, B4, B5 (zone/full) and O1 (alpha overlay).
K1-K3 are code-drawn. Every base row is intentional. A failed image at stage 2 is remapped (B3/B4 -> a code-drawn
LAB card or base; B1/B5 -> the other clean full-screen of the same brand or a code card; T -> a clean full-screen
image of this clip), never regenerated by the builder.
