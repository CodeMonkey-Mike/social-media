# BROLL-PLAN: evaa-ath clip 6 `evaa-45-cents-to-18-59-impact` (impact)

Stage 1 (PLAN) authored 2026-11-30 by remotion-builder. The images are generated from `broll-images.json`
by the batch graph, checked by `visual-qa`, then built in stage 2. Nothing here is generated, composed or rendered.

- Title: "EVAA Was 8 Dollars on Stream. One Day Later It Hit $18.59"
- Spine: `shorts/evaa-ath/render-assets/evaa-45-cents-to-18-59-impact.mp4` (GOP-staged copy of `-final.mp4`),
  1080x1920, 25 fps nominal, video **28.080 s**, audio **28.074 s**, but only **694 decoded frames** (VFR, ~8 held
  frames at the desilence/tighten joins). OffthreadVideo seeks by timestamp: at 25 fps the comp is **702 frames**
  (28.08 s); at 30 fps (the clip-3 build's rate) **842 frames** (28.067 s, inside both tracks). Pass the matching
  `--expect-frames`. Last spoken word "amazing." ends **27.72**.
- Captions from `whisper-words.json` (the canonical builder, montserrat), patched first (see transcript notes).
  Public dir `video-creation/shorts/evaa-ath/render-assets`.
- Batch image code **`eath6`**: every file is `broll-eath6-*`. Checked `render-assets/` and every sibling worklist at
  plan time (`eat1`, `eat2`, `eath3`, `eath4`, `eath5`): no clash.
- Scoped directives (`clip_directives.py --batch evaa-ath --clip 6`): **none (0 of 0)** -> the full coverage
  budget applies, no exemption.
- **Measured seam = 854** (row-gradient scan at t 1 / 12 / 20 / 26: the strongest row jump is 854 every time). The
  content zone is **1080 x 854**, the webcam below. Pass `seam: 854` to `BrollLayer`; captions at the default
  `capY` 815 (band ~765-865), so every code card in the content zone ends above y ~740.
- Accent: EVAA electric indigo **`#3400EC`** (from `evaa.png`) for EVAA beats and card frames; GOLD for prices
  ($8, $18.59); GREEN for "more than double".
- **This clip's story is NOT clip 1's.** Clip 1 = market cap + the entries (45¢ -> $18.59). Clip 6 = the ONE-DAY
  double: $8 on stream, $18.59 a day later. Written copy (cover, cards) may say "ONE DAY LATER", **never
  "yesterday"** (clip-plan rule), never "408", never "112x".

## Stage 2: build of record (2026-12-01, remotion-builder stage 2)
Composition `EvaaAthOneDayDouble` (`remotion/src/EvaaAthOneDayDouble.tsx` + `constants-evaa-ath-evaa-45-cents-to-18-59-impact.ts`
+ `captionsEvaaAthOneDayDouble.ts`), 30 fps, **842 frames = 28.067 s**. Render `remotion/out/evaa-ath/6-evaa-45-cents-to-18-59-impact.mp4`.
Cuts placed on the spine RMS (20 ms hops, `_qa/whisper/rms.py`) and the base joins found by frame-diff (6.80, 10.20, 13.08,
18.12 face only, 22.92).

- **No remap.** visual-qa round 1 passed all 5 images; the stage-2 persona inspection agrees (no real face, no unrequested
  logo, plain coins, faceless silhouettes). Each image is used exactly once: T (frame 0), B1 + B3 (full), B2 (content),
  O1 (alpha overlay). Zero orphans. O1 converted alpha-from-luminance in place (RGB original `_qa/build/ovl-halo-original-rgb.png`);
  the EVAA mark for the code pieces is `render-assets/logo-eath6-evaa.png`, keyed from `reference/evaa.png` (`_qa/build/prep_assets.py`).
- **Caption band moved to capY 1000** (the bare wall + lamp shades between the seam and Mike's hair, top of hair y ~1140 at its
  highest, `_qa/build/fz_ruler.png`; same choice as sibling clips 1 and 2), so the cards may run to y ~810.
- **Retimes (inside the budget):** B1 6.80-10.20 exactly on the two joins (HARD); B2 13.08 -> **13.05** (first frame 392
  hides the 13.08 join), out 15.14 -> **15.30** (silence 15.26-15.32, the "t" of "eighteen"), HARD both edges; B3 25.58 ->
  **25.62** (first frame 769, the dip 25.60-25.70), HARD, holds to the last frame.
- **Code pieces:** K0 ring 0.90-2.40 (two pulses on "Look at that"); K1 punch-in 3.80-5.10 (1.00 -> 1.12 about the bubble,
  a muted second copy of the base clipped at the seam, with the base's scrim redrawn on it); K2 10.60-12.96, $8 stamps
  11.14 on "eight", ON STREAM chip 11.52 on "on" (card widened to x 120-960 after the layout still showed the chip
  overflowing); K3 15.30-21.44, cent reels spin from 17.04, "5" locks 19.80 on "fifty", "9" 20.18 on "nine", gold flash
  20.46, re-pop 21.02; O1 halo 24.30-25.58 at x ~227-552 / y ~157-296 (clear of the spike, the Buy/Sell buttons and the
  bump). Never two in one window; nothing under the frame-0 cover.
- **Coverage of record:** B1 3.40 + B2 2.25 + B3 2.43 = **8.08 s of 28.07 s = 28.8 %** (band 25-35), base 71.2 %.
  Full-screens 2 (hook-peak, climax), 15.4 s apart.
- **SFX as built (13 cues; crest = t + attack_sec):** 0.00 rapid-whoosh-tight (cover cut) · 0.90 knock-pop (K0) · 3.47
  fast-swoosh (K1, crest 3.72) · 6.77 Boom-short (B1, crest 6.80) · 9.84 whoosh-4 (B1 out, crest 10.18) · 10.91 punch-2
  ($8, crest 11.12) · 12.87 rapid-whoosh-tight (B2) · 15.30 knock-pop ($18) · 17.04 timpani-clicker (the reels) · 20.38
  Cash Register-ching ($18.59 lock, crest 20.50) · 22.74 rapid-whoosh-tight (the 22.92 base cut to the spike) · 23.61
  Riser-2s into · 25.60 Boom-short (B3, crest 25.63). The twinkle planned for O1 was not used (its 0.68 s rise would sit
  over "amazing, man", the cue clip 1 lost to masking); the riser carries O1.
- **ONE SFX-masking batch** (40 medium.en CPU decodes, 10 regions x 2 staggered windows x mix / encode-matched control,
  `_qa/whisper/sfx_mask.py`, `results.json`): every region SAME or the mix at least as complete, except (a) the punch-2 on
  the $8 stamp: planned crest 11.30 sat ON "eight" (window 9.4-12.9 read "go to a dollars"), fixed by TIMING (crest into
  the "to | eight" gap, tail cut to 0.09 s, gain 0.10 -> 0.09) and (b) a window-start-only diff at the B2 whoosh (trimmed
  0.10 -> 0.08 anyway). The clicker decoded the same words as the control: kept.
- **Captions** from `whisper-words-verified.json` (`_qa/whisper/make_verified.py` lists every fix): EVAA; "400 and..." then
  "460%." (he says "four hundred and eight" and corrects himself, so 408 never shows); the OMITTED 6.80-9.18 shout patched
  in ("Ooh!" 6.84-7.96, the cut-off first "Holy..." 8.28-9.08, then "Holy guacamole." 9.18-10.06); "8 dollars"; "Right."
  onset; "because it went to" (needs_review); digits; the closing "amazing." onset 26.36 -> 27.18 (found by the caption
  verify: he says "this is... this is amazing!").
- **QA:** ONE full render (81 s) + ONE splice of frames 512-643 and 791-841 (the reels' gold glow was clipped by the reel box
  into a lit rectangle; the closing caption retime). Untouched regions 50.7 / 51.5 dB PSNR; audio md5 identical before and
  after the splice. Caption verify on the final mix: 70 of 72 caption words matched (the diffs are the deliberate ones
  above). blackdetect none; mean -24.3 dB, peak -6.3 dBFS. Gate PASS.

### No-duplicate check (same topic as clip 1; same coin as clips 2, 3 and batch `evaa-again`)
Already used, NOT repeated here: clip 1 `eat1` = cracked copper coin hatching the emblem, mega-bubble, beanstalk,
vault, mine, bullet train, volcano, zigzag arrow; clip 2 `eat2` = Lambos, LAB geyser, boom, bailout, moon bag, bull;
clip 3 `eath3` = betting-table chips (casino), powder kegs, rotate arrows, cube tower, coin staircase; clip 4/5 =
X brawl, frozen Binance, candle mountain, blastoff, penguins. Batch `evaa-again`: emblem on a candle column, arena
monument + crowd, hourglass, rocket in a wasteland, reservoir tower, **cartoon avocado for "holy guacamole"**
(`eag1-guac-glow`, so NO avocado here), express elevator, Lambo, coin surfing a wave, hamster in a cardboard rocket.
This clip's concepts: **emblem rising like the sun at dawn** (cover), **a shocked cartoon raccoon trader** (hook,
the shout), **a door-frame height chart, grown more than double** (content), **heavens opening** (climax),
**golden halo with wings** (overlay).

## Base content zone (measured: frame-diff scan of the 1080x854 crop + stills at 0.5-27.8 s)
| t (s) | content zone (upper 854 px) |
|---|---|
| 0.00-10.20 | **Crypto bubbles**: the huge green-rimmed **EVAA +460%** bubble with the emblem (center ~x 630, y 300, radius ~215: x ~420-840, y ~80-520), the field of small bubbles around it (MET, QRL, NES +105%, PONS, DGAI...). The hook receipt: he says "This is EVAA. Look at that" and reads "four hundred sixty percent" off it. Small cursor moves only. |
| 10.20 | Hard cut (segment join, the face zone jumps too). |
| 10.20-18.12 | **CoinMarketCap, EVAA Protocol page, 24h price chart** (chart x ~200-800, y ~110-400; its LOW marker sits at the left, label **7.9188** at x ~200-230, y ~310, red dot ~x 425, y 315 = "eight dollars" a day earlier), CMC AI row (y ~490-560), the Markets table (y ~600-850), a Rainbet ad right (rotates). No tooltip. |
| **18.12-22.92** | **THE RECEIPT**: the same page, his cursor on the chart peak, tooltip box (x ~480-690, y ~125-190) reads **$18.1** at 18.2, then **Price: $18.59, 11/30/2026 3:45 PM, Vol 24h $612.93M** by **18.60**, held to the join. He says "Eighteen dollars and fifty nine cents" at 18.54-21.12. Must stay visible: base only, plus a card in the LOWER band (y >= 480). |
| 22.92 | Hard cut (segment join; he leans out of frame in the face zone 24.2-25.0). |
| 22.92-28.08 | **CMC 1M chart**: flat all month at ~$1.11, then a near-**vertical spike** at the right edge to the 15.9 price tag (spike x ~740-770, y ~135-330; price tags x > 760; timeframe tabs y < 110). A tooltip ("11/27/2026 Price $1.2623", x ~480-700, y ~110-210) is up until **~24.1**, gone after. The empty white area over the flat line (x ~220-560, y ~130-300) is clear. |

Face zone: no big reaction gesture anywhere (stills 5.6-27.2); the shouts (6.9-9.7, 26.0-27.6) are heard, not
acted. The two full-screens hide no reaction the base needs, and B1 sits exactly over two jump-cut joins (6.80, 10.20).

## Transcript notes for the stage-2 caption build (checked against THIS clip's `whisper-words.json` + RMS)
- **OMITTED SPEECH 6.80-9.18 (must patch).** The JSON has a zero-length "dude." at 6.78 and nothing until "Holy"
  at 9.18, but the audio there is his loudest speech of the clip (**-15 to -18 dB**, true pauses here sit below -45).
  This is the shouted peak the clip plan names ("Oh my god, dude. HOLY GUACAMOLE", STT once read "holy guacamole
  Jesus"). Decode 6.6-10.2 (one medium.en batch, CPU), patch the words into `whisper-words-verified.json` and caption
  from that (a PHRASE_CORRECTION cannot add missing words). If a word stays in doubt, needs_review with its time.
- STT fixes: "Ava." (0.54-0.88) -> **EVAA**. "because I went to" (14.38-14.58): the clip plan reads "because **it**
  went to", confirm by ear.
- **"four hundred and eight." (2.90-3.62)**: the clip plan reads "400 and... 460 percent (confirm by ear)". If it is
  not "eight", caption "four hundred and..."; never put "408" on screen.
- "Right." (13.10-13.12) is near zero length: let the canonical builder merge it.
- **Closing word "amazing." runs 26.36-27.72 (1.36 s, shouted to 27.6)**: the clip plan says Whisper once heard
  "this is amazing, holy..." here. Check the tail in the same batch; caption only what is clearly said.
- "something or another cents" (17.04-18.10) is already "cents" in this JSON (the clip-plan "sense" fix is not needed).

## Reference gate (run LIVE: `ls schedule-tweets/images/reference/`, 2026-11-30, 51 entries)
| project | named in the clip? | bucket | action |
|---|---|---|---|
| **EVAA** (EVAA Protocol) | yes, "This is EVAA" (0.54) and the whole clip | lesser-known WITH reference on disk: **`evaa.png`** (three white slanted slabs stacked into a stylized E, electric indigo `#3400EC` square) | EVERY image that shows the EVAA mark (T, B1, B2, B3) is generated WITH the ref attached, using the slab wording visual-qa passed on clips 1-3. No "EVAA" lettering in any image (the emblem IS the brand; generated lettering garbles); the word "EVAA" appears only in code type. |
| TON | no (EVAA runs on TON, `toncoin-ton.png` exists) | n/a | no beat, no image |
| PONS, QRL, NES, CoinMarketCap, Binance Alpha, Bitget, Gate, KuCoin, Rainbet | only on the base screen, never said (`pons.png` exists, not needed) | n/a | shown by the base, nothing generated |

## Budget
Zone/full-screen image beats: **3** -> B1 3.40 + B2 2.06 + B3 2.50 = **7.96 s of 28.08 s = 28.3 % b-roll,
71.7 % base** (band 25-35 / 65-75). Full-screens: **2** (hook-peak 6.80, climax 25.58; firm cap 3), 15.4 s apart, no
base-flash risk. Plus 1 alpha overlay over the base (O1, not zone coverage), 4 code-drawn pieces over the base
(K0-K3, not zone coverage) and the frame-0 cover.
**Images to generate: 5** (3 beats + 1 overlay source + 1 cover).

**Aspect choice (as clips 1 and 3):** the content zone is 1080 x 854 (1.26:1), so the one CONTENT-zone image (B2)
is requested **3:2 landscape** (cover-fit keeps all the height, ~84 % of the width, subject in the central 60 %).
Full-screens (T, B1, B3) are 9:16 vertical with subject positions given as percentages of the height. O1 is square
on pure black.

Longest base stretches (both deliberate, both carry code motion): **15.14-25.58 (10.44 s)** = the K3 counter over
the 24h chart, then the live **$18.59 tooltip receipt**, then the vertical 1M spike with the O1 halo; something changes
every 1-3 s there (card in 15.18, cents spin 17.04, join + tooltip 18.12/18.60, lock 20.22, card out 21.30, spike
chart 22.92, tooltip off 24.1, halo 24.30). **0.04-6.80 (6.76 s)** = the +460% bubble he is reading, with K0 and K1.

## Beats (times = seconds on the final spine)
| # | t in-out (s) | spoken line | mode | visual | file (render-assets/) | ref |
|---|---|---|---|---|---|---|
| T | frame 0 only | (cover) | thumb | Dawn over a dark sea: the EVAA emblem rising out of the horizon like the morning sun, golden glow, a glittering light path on the water, a crescent moon setting low at the left. Everything in the bottom half; the top 45 % empty dark night-blue sky for the CODE-DRAWN title (suggested: small indigo "EVAA" pill + huge gold "$8 → $18.59" + white "ONE DAY LATER"). Never "yesterday". | `broll-eath6-thumb.png` | evaa.png |
| base | 0.04-6.80 | "This is EVAA. Look at that. Oh my God. It just went up to four hundred and... Four hundred sixty percent. Oh my God, dude." | base (+ K0, K1) | the EVAA +460% bubble he is pointing at and reading from | - | - |
| K0 | 0.30-2.10 | "This is EVAA. Look at that." | code ring | a pulsing indigo ring just OUTSIDE the EVAA bubble's green rim (center ~630,300, r ~235), two pulses; never over the bubble's own "+460%" text | code | - |
| K1 | 3.80-5.10 | "Four hundred sixty percent." | code punch-in (content zone only) | the base content zone eases 1.00 -> 1.12 centered on the bubble, clipped at the seam (face zone untouched), back to 1.00 by 5.10. Fallback if the clipped second video layer is not clean: one green flash of the K0 ring on "sixty" (4.20). | code | - |
| B1 | 6.80-10.20 (HARD in/out, both on joins) | (shouted) "...HOLY GUACAMOLE." | **FULL (hook peak)** | Pixar: a fluffy cartoon raccoon in a tiny hoodie at a gaming desk at night, jaw dropped to the desk, paws clutching its head, fur blown back by its monitor, popcorn exploding; on the monitor one neon-green line runs flat then shoots straight up to the EVAA emblem. The reaction meme for the shout. | `broll-eath6-hook-jawdrop.png` | evaa.png |
| base | 10.20-13.08 | "I think I saw it go to eight dollars on stream yesterday." | base (+ K2) | the CMC 24h chart, its 7.9188 low at the left | - | - |
| K2 | 10.40-12.90 | "...eight dollars on stream..." | code stamp (lower band, y ~480-720) | big GOLD **"$8"** stamps on "eight" (11.24), small white **"ON STREAM"** above it; optional thin dotted pointer up to the chart's own 7.9188 low label (drop it if it reads as a claim about the exact moment). Never "YESTERDAY". | code | - |
| B2 | 13.08-15.14 (HARD in, masks the 13.08 micro-join) | "Right. And more than double, because it went to like" | content | Pixar: the glossy EVAA emblem standing against a white door frame like a kid being measured, an old pencil line low down (under half its height) and a fresh line at its top, a blank yellow tape measure, morning sun: grew more than double overnight | `broll-eath6-growth-marks.png` (3:2) | evaa.png |
| K3 | 15.18-21.30 | "eighteen dollars and something or another cents. / Eighteen dollars and fifty nine cents." | code counter (LOWER band only, y ~480-720: the tooltip above stays clear) | grey "$8" -> GREEN arrow -> GOLD **"$18.__"**: "$18" lands on "eighteen" (15.14), the two cent digits SPIN like slot reels through "something or another cents" (17.04-18.10), keep spinning across the 18.12 join, and LOCK to **"$18.59"** on "fifty nine" (19.82-20.62), the tooltip above already showing $18.59; re-pop after "cents." (21.12). Small GREEN line **"MORE THAN DOUBLE"** under it from card-in. Out 21.30. | code | - |
| base | 21.30-24.30 | "Man. Oh my God. / It's amazing, man." | base | the $18.59 tooltip clean, then the 22.92 cut to the vertical 1M spike | - | - |
| O1 | 24.30-25.50 | "This is godly, man." | alpha overlay (~300 px wide over the flat empty part of the 1M chart, x ~220-560, y ~130-330; clear of the spike at x > 700, the price tags and the tabs; the tooltip is gone from 24.1) | a glowing golden halo with small white angel wings, sparkles, on pure black -> stage 2 converts alpha-from-luminance; gentle float + fade | `broll-eath6-ovl-halo.png` | - |
| B3 | 25.58-28.08 (HARD in, in the gap after "man." 25.54; holds to the last frame) | "This is amazing." (shouted) | **FULL (climax)** | the heavens opening: storm clouds parting high over dark mountains, a colossal pillar of golden and indigo light beaming down, the EVAA emblem rising huge inside it with god-rays, plain gold coins drifting up like embers, faceless silhouettes on a hilltop with arms raised | `broll-eath6-climax-heavens.png` | evaa.png |

Collision notes for stage 2: nothing starts under the frame-0 cover (first graphic K0 at 0.30). K0 ends 2.10 before
K1 (3.80); K1 is back to 1.00 by 5.10, 1.7 s before B1. K2 (10.40-12.90) ends before B2 (13.08). K3 enters at 15.18,
after B2 has hard-cut out at 15.14, and lives only in the lower band so the $18.59 tooltip (y ~125-190) is never
covered; out 21.30. O1 (24.30-25.50) starts after the 1M tooltip is gone (24.1) and is fully gone before B3 (25.58).
No two code pieces share a window. Pull QA frames one frame INSIDE each window (row 7b); check K3 against the tooltip
at 18.6-21.3 and O1 against the spike at 24.4-25.4.

## SFX (proposed; stage 2 picks/trims from `assets/sfx/library.json` and runs the ONE batched masking check)
| t (s) | cue | why |
|---|---|---|
| 0.00 | `transition_rapid_whoosh-tight.wav` | cover -> base cut |
| 0.30 | `kinetic-text/pop-1.mp3` (low) | K0 ring on the EVAA bubble |
| 3.66 (gap 3.62-3.80) | `kinetic-text/fast-swoosh.wav` (low) | K1 punch-in |
| crest 6.78 (the -48 dB dip at 6.7) | `Boom - Big Reveal-short.wav`, tail trimmed to ~0.5 s | B1 hard cut onto the shout |
| 10.10 (gap 10.06-10.26) | `kinetic-text/whoosh-4.mp3` | out of B1, back to the CMC page |
| 11.24 | `Cash Register-ching.wav` (low) | K2 "$8" |
| 13.08 | `transition_rapid_whoosh-tight.wav` | B2 in |
| 15.14 | `kinetic-text/knock-pop.wav` (low) | K3 "$18" lands |
| 17.04-18.10 | `accents/accent-timpani-clicker-01-a.wav` (low, optional; delete if it masks) | the cents spinning |
| 21.14 (gap 21.12-21.32) | `TING SOUND EFFECT.mp3` or `Cash Register Kaching  Sound Effect HD.mp3`, tail cut before "Man." | $18.59 locks |
| 24.30 | `kinetic-text/twinkle.wav` (low) | O1 halo "godly" |
| 24.58 -> crest 25.58 | `risers/Tension_Rise_Logo_Reveal_3-1s.wav` (low) into `Boom - Big Reveal-short.wav` at 25.58 | climax full-screen |

Likeliest maskers for the one batched check: the 6.78 boom (the shout starts ~6.85), the 15.14 knock-pop on
"eighteen", the clicker under "something or another cents", and the 25.58 boom into "This is amazing". Try TIMING
before gain (row 7); a decoration cue that cannot be saved is deleted.

## Zero orphans
5 generated files, each used exactly once: T (frame 0), B1 + B3 (full), B2 (content) and O1 (alpha overlay). K0-K3
are code-drawn. Every base row is intentional. A failed image at stage 2 is remapped, never regenerated by the
builder: B1 -> a code-drawn full-screen (the real mark keyed from `evaa.png` on an indigo burst, big type for the
shout); B2 -> a code-drawn "MORE THAN DOUBLE" card (the real mark scaling from 1x to 2.3x beside a door-frame line)
or base; B3 -> a code-drawn full-screen of god-rays around the real mark; T -> a clean full-screen of this clip (B3 or
B1) under the code title; O1 -> a code-drawn SVG halo. Never reuse one file for two beats.
