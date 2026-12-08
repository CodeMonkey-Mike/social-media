# BROLL-PLAN: evaa-ath clip 5 `pengu-powerhouse-20-billion` (full)

Stage 1 (PLAN) authored 2026-11-30 by remotion-builder. The images are generated from `broll-images.json`
by the batch graph, checked by `visual-qa`, then built in stage 2.

- Title: "Pengu Is a Powerhouse. 20 Billion Is Realistic, and Toshi to 3 Billion Is a 100x"
- Spine: `shorts/evaa-ath/render-assets/pengu-powerhouse-20-billion.mp4` (GOP-staged copy of `-final.mp4`),
  1080x1920, **25 fps, 719 decodable frames** (last at 28.72 s; container 28.88 s, audio 28.887 s, 44.1 kHz).
  The last word "ripping" ends at **28.86**, so the comp must run to at least **frame 722 (28.88 s)** with the
  last video frame held (suggested `durationInFrames` 723); never cut the audio short of 28.86.
- Public dir: `video-creation/shorts/evaa-ath/render-assets` · batch image code: **`eath5`** (every file is
  `broll-eath5-*`; checked `render-assets/`: only `broll-eath3-*` exists, no sibling uses `eath5`).
- Scoped directives (`clip_directives.py --batch evaa-ath --clip 5`): **none (0 of 0)** -> the full coverage
  budget applies, no exemption.
- **Measured seam = 854** (row-luma scan at t 1 / 10 / 20 / 27, all four: row 853 = 221-249, row 854 = 94-96):
  the screen-share content zone is **1080 x 854**, the webcam is below. Pass `seam: 854` to `BrollLayer`.
- Accent: Pengu royal blue + ice blue (`#2F7BFF` / `#8FD8FF`-ish, from `pengu.webp`) with the penguin's orange
  beak as a spark colour; Toshi electric blue + hoodie orange for the Toshi card; gold for the money numbers
  ($20B, $3B, 100X, $280M); bright green for "ripping" / alt season.
- No-duplicate note: no other clip in `evaa-ath` names Pengu, Toshi or Pepe (clips 1/2/3/6/7 = EVAA + LAB,
  clip 4 = Kaspa + Binance). Sibling concepts checked and NOT reused here: rockets (clips 2, 4), volcano, beanstalk,
  vault, mine, train, Lambos, sleeping bear, coin staircase, powder kegs, cube tower, casino chips, flask, up-arrow,
  boom, rotate arrows. This clip's own visual idea is the PENGUIN ON ICE: belly-slide up a green ice ramp (hook),
  an insiders' igloo club, a weightlifting powerhouse, a crown (alpha), and a snowboard smash through an ice wall
  (climax).

## Base content zone (measured: scene-change scan on the upper 850 px + frames at 0.5 s steps)
| t (s) | content zone (upper 854 px) | on message? |
|---|---|---|
| 0.00-7.92 | **Toshi CoinMarketCap page** (red 1M chart; market cap **"$33.2M"** in the left stat column at about x 84-160, y 198-216; from 3.08 a BC.GAME casino ad sits in the right column, about x 836-1080, y 472-702) | YES for "Toshi... 3 billion... 100x" (4.76-7.90): **$33.2M -> $3B is his 100x**. This is a receipt. |
| 7.92-12.08 | an X post: "$TOSHI is my #1 mainstream meme next to $PEPE" with a YouTube thumbnail of a real woman ("MAINSTREAM MEME TOSHI") | NO: a Toshi post while he talks Pengu. Covered by B2. |
| 12.08-12.48 | CMC search box "pengu", Pudgy Penguins on top | (0.4 s) covered by B3 |
| 12.48-13.28 | the EVAA Protocol CMC page (green chart) | NO, confusing on a Pengu short. Covered by B3. |
| 13.28-13.76 | "Loading data... Pudgy Penguins Markets" | covered by B3 |
| 13.76-end | **Pudgy Penguins (PENGU) CoinMarketCap page**: price $0.004462 -38.57% (1M), red 1M chart (x 200-800, y 120-470), market cap **"$280.49M"** in the left stat column at about x 60-165, y 165-187, **Mike's mouse cursor sits on it at 19.6**, "Pudgy Penguins Markets" table below, X feed right | YES for the whole call: "20 billion... 280 million... ripping". Base-showing default. |

Face zone: Mike talking to camera, glasses, turns toward the screen from ~24 s. No big gestures.

## Transcript notes for the stage-2 caption build (`whisper-words.json`, no gap > 0.15 s in the word stream)
Clip-plan `stt_caption_fixes` for clip 5, mapped onto THIS clip's word times:
- "100x" (1.00-1.64, 7.46-7.90) stays "100x"; "to like to 3 billion" (5.66-6.80) is his own doubling, caption
  as spoken or let the canonical stutter-collapse handle it.
- **15.66-17.18 "with potential for the Pepe"**: the clip plan reads this line as **"will potentially flip
  Pepe" (confirm by ear)**; this Whisper pass reads "with potential for the Pepe". Decide BY EAR in stage 2; if
  still in doubt, caption what is audible and put the timestamp in `needs_review`. The code card K2 is worded
  "UP THERE WITH PEPE" so it is correct under both readings (17.18-18.10 "it'll be up there" is clear).
- "mini multipliers" (22.08-23.00) -> **"many multipliers"**.
- "our cycle top scenario" (24.70-26.20): confirm by ear ("a cycle top"?); "all season" (26.20-26.98) ->
  **"alt season"**.
- "Pengu" everywhere (Pingu / pangu heard in the long transcript), "Toshi" capitalised.
- No generated image carries any number or word. Every figure ($20B, $33M, $3B, 100X, $280M) and every word
  (ALT SEASON, UP THERE WITH PEPE, JUST A MEME) is code-drawn.

## Reference gate (run LIVE: `ls schedule-tweets/images/reference/`, 2026-11-30, 51 entries)
| project | named in the clip? | bucket | action |
|---|---|---|---|
| **Pengu** (Pudgy Penguins, PENGU) | yes, 5x: 0.56, 8.68, 12.44, 27.48 (+ the base page from 13.76) | lesser-known-ish NFT/meme brand WITH a reference on disk: **`pengu.webp`** (2400x1456: a chubby glossy 3D penguin, royal-blue head/back/flippers, white face + belly, big black glossy eyes, small orange beak, orange feet, a blue feather tuft, sitting on a gold coin pedestal, dark navy starry backdrop) | EVERY penguin image (T, B1, B2, B3, B4) is generated WITH `pengu.webp` attached and the mascot described feature by feature. The code cards use the REAL mark: stage 2 converts `reference/pengu.webp` to `render-assets/logo-eath5-pengu.png` (circle crop on the penguin). |
| **Toshi** (TOSHI, the Base memecoin cat) | yes, "maybe Toshi can make it to like 3 billion" (4.76) | lesser-known WITH reference on disk: **`toshi.png`** (982x946 RGBA: a blue cartoon cat with sky-blue stripes, white muzzle, sly half-closed eyes, smug smile, orange hoodie with green drawstrings, a peace-sign paw, on electric blue) | The only Toshi IMAGE is the cover (T), generated WITH `toshi.png` attached (with `pengu.webp`: two refs, an array). The Toshi BEAT itself is the real Toshi CMC page on the base (receipt) + code card K1 with the REAL mark: stage 2 copies `reference/toshi.png` to `render-assets/logo-eath5-toshi.png`. |
| **Pepe** (PEPE) | yes, once, "for the Pepe / flip Pepe" (16.72; wording uncertain, see above) | WELL-KNOWN meme coin, no reference on disk (live grep: none) | No image beat (the line is a sub-clause and its wording is unconfirmed). Named only as code TEXT in K2 ("UP THERE WITH PEPE"). No generated frog, so no invented or garbled Pepe art. |
| EVAA | not said; its CMC page flashes in the base 12.48-13.28 | n/a | covered by B3, nothing generated |
| Base / Coinbase / Binance | not said; only visible in the base pages' tables | n/a | shown by the base, nothing generated |

## Budget
Zone/full-screen beats with an image: **4** -> B1 1.72 + B2 3.44 + B3 1.72 + B4 2.68 = **9.56 s of 28.88 s =
33.1 % b-roll, 66.9 % base** (band 25-35 / 65-75). Placement is driven by the base: the images cover exactly the
stretch where the screen-share is OFF message (the Toshi X post, the EVAA page flash, the loading screen,
8.64-13.80) plus the two full-screens; the base shows where the screen is ON message (the Toshi page with its
$33.2M for the Toshi line, the PENGU page with its $280.49M for the whole call). Stage 2 must NOT lengthen any
beat (about 0.55 s of slack under the 35 % cap).
Full-screens: **2** (hook 1.00, climax 26.20; firm cap 3), 23.5 s apart, no base-flash risk. B2 -> B3 butt
together (hard cut at 12.08, zero gap, both content zone).
Plus 1 small alpha overlay inside a code card (O1 crown, not zone coverage), 6 code-drawn elements (KS, K1-K5,
not zone coverage) and the frame-0 cover.
**Images to generate: 6** (4 beats + 1 overlay source + 1 cover).

**Aspect choice (deliberate, from batch `ripping` + `evaa-again` QA, as in the sibling plans):** the content zone
is 1080 x 854 (1.26:1). The two CONTENT-zone images (B2, B3) are requested as **3:2 landscape** (cover-fitted they
keep all of the height and ~84 % of the width, subject centred). Full-screens (T, B1, B4) are 9:16 vertical, the
subject kept inside the central 80 % of the width (the 2:3 output is side-cropped by the cover fit). O1 is 1:1 on
pure black. Every prompt gives subject positions as percentages of the image height, and every full-screen that
carries code text keeps a named empty band for it.

## Beats (times = seconds on the final spine; frame = t x 25)
| # | t in-out (s) [frames] | spoken line | mode | visual | file (render-assets/) | ref |
|---|---|---|---|---|---|---|
| T | frame 0 only | (cover) | thumb | The Pengu penguin (big, left, flippers up) on a tall glowing tower of blank gold coins beside the Toshi cat (smaller, right, peace sign) on a shorter gold tower; both in the bottom 58 %, the top 40 % empty dark navy sky for the CODE-DRAWN title (suggested: big white "PENGU TO $20B" + gold "TOSHI 100X") | `broll-eath5-thumb.png` | pengu.webp + toshi.png |
| base | 0.04-1.00 [1-24] | "I'm giving Pengu" | base | frame 1 onward = the real base: Mike + the Toshi page. Rule 5: start base-first. | - | - |
| B1 | 1.00-2.72 [25-67] | "100x to 20 billion," | **FULL (hook)** | the Pengu penguin belly-sliding UP a colossal glowing emerald-green ice ramp that rises like a price chart, ice crystals and blank gold coins spraying behind it, snowy night peaks below; top 32 % empty starry sky for KS | `broll-eath5-hook-iceslide.png` | pengu.webp |
| KS | 1.92-2.68 | "20 billion" | code stamp on B1 | big GOLD **"$20B"** slam-in on "20" (1.92) in B1's empty top band, a small white "PENGU" over it; gone by 2.68 (before B1 ends). NO "100X" next to Pengu (280M -> 20B is ~71x; the clip plan keeps the 100x on Toshi). | code | - |
| base | 2.72-8.64 [68-215] | "but realistically maybe Toshi can make it to like to 3 billion, and that'll give it 100x, but definitely" | base (+ K1) | the Toshi CMC page = the receipt for the Toshi call. 2.72-4.76 pure base. From 7.92 the base itself switches to the X post (0.72 s, that is Mike scrolling; B2 covers it from 8.64). | - | - |
| K1 | 4.76-7.88 | "Toshi can make it to like to 3 billion, and that'll give it 100x" | code receipt card | a pulsing yellow outline on the REAL "$33.2M" (measure the box in stage 2, ~x 84-160, y 198-216) on "Toshi" (4.76); a card with the REAL Toshi mark (`logo-eath5-toshi.png`) + **"$33M -> $3B"** landing on "3 billion" (6.30) and a gold **"= 100X"** on "100x" (7.46). Prefer placing the card over the right column (x ~836-1080, y ~472-702 is where the BC.GAME casino ad sits) or the lower table, NOT over the outlined number; clear of the caption band. Hard out 7.88 (the base changes page at 7.92). | code | - |
| B2 | 8.64-12.08 [216-301] | "Pengu is another one for me because it's an insider token, man." | content | an exclusive insiders' igloo club at night: glowing gold-lit ice igloo, red velvet rope on gold posts, the Pengu penguin INSIDE the rope in the doorway wearing a plain gold VIP pass on a lanyard, faceless silhouettes waiting outside in the cold | `broll-eath5-insider-igloo.png` (3:2) | pengu.webp |
| B3 | 12.08-13.80 [302-344] | "I think Pengu is a powerhouse." | content (HARD cut from B2) | the Pengu penguin on a round gold pedestal (the reference's own pedestal) pressing a huge barbell loaded with thick blank gold-coin plates over its head, crackling ice-blue electricity around it, dark arena spotlights | `broll-eath5-powerhouse-lift.png` (3:2) | pengu.webp |
| base | 13.80-26.20 [345-654] | "I would realistically say 20 billion with potential for the Pepe, it'll be up there. You might think oh it's 280 million, it's a meme, so that means you're not going to get many multipliers, but I don't think so. When we get into our cycle top scenario," | base (+ K2, K3, K4) | the PENGU CMC page, ON message, Mike's cursor on the market cap. Deliberate base (12.4 s, the longest stretch without a zone image, on purpose: this is the page he is talking about); 13.80-14.90 and 23.98-26.20 pure base. | - | - |
| K2 | 14.90-18.10 | "20 billion with potential for the Pepe, it'll be up there" | code target card + O1 | REAL Pengu mark (`logo-eath5-pengu.png`) + a gold **"$20B"** slam on "20" (15.00); on "Pepe" (16.72) the O1 glowing crown pops onto the Pengu mark and a small white **"UP THERE WITH PEPE"** line types in under it. Lower area of the content zone (about x 190-830, y 490-780: the CMC AI row + markets table), so the chart stays visible; clear of the caption band. Out by 18.10. | code + `broll-eath5-ovl-crown.png` (alpha) | - |
| K3 | 18.30-20.60 | "You might think oh it's 280 million," | code receipt highlight | a pulsing yellow outline + short arrow (from the right) on the REAL **"$280.49M"** market cap (measure in stage 2, ~x 60-165, y 165-187; Mike's cursor is on it), peaking on "280" (19.30); a tiny "MARKET CAP NOW" tag beside the arrow. Nothing covers the number itself. | code | - |
| K4 | 20.70-23.94 | "it's a meme, so that means you're not going to get many multipliers, but I don't think so." | code quote chip | a grey quote chip **"JUST A MEME?"** pops on "meme" (20.68), a smaller grey line "NO MULTIPLIERS" on "multipliers" (22.34), then a thick red strike-through across both on "don't" (23.42), gone at 23.94. Lower area again (y ~560-760), same box family as K2, never at the same time. | code | - |
| B4 | 26.20-28.88 [655-722, end] | "alt season, I think Pengu is going to be ripping." | **FULL (climax)** | the Pengu penguin on a glowing snowboard bursting toward the camera through a shattering wall of ice, ice shards and blank gold coins exploding around it; multicoloured fireworks (alt season) in the middle band; top 28 % dark sky for K5 | `broll-eath5-climax-icebreak.png` | pengu.webp |
| K5 | 26.24-28.88 | "alt season... ripping" | code text on B4 | a gold **"ALT SEASON"** stamp on "alt" (26.20) in B4's empty top band; a small green "PENGU RIPPING" line on "ripping" (28.72) is optional. Lives only on B4. | code | - |

Collision notes for stage 2: nothing starts under the frame-0 cover (first card KS at 1.92). KS lives only on B1
(1.92-2.68, B1 out 2.72). K1 (4.76-7.88) is base-only and ends 0.76 s before B2. K2 (14.90-18.10), K3
(18.30-20.60) and K4 (20.70-23.94) never share a time window (0.20 / 0.10 s gaps: hard outs, no fade tail past the
listed out). K2 and K4 share the lower box region on purpose, never at once. K5 lives only on B4. Every card avoids
the caption band at the seam (~y 780-950) and never covers the outlined receipt numbers. Pull QA frames one frame
INSIDE each window (row 7b): B1 frame 26, B2 frame 217, B3 frame 303, B4 frame 656, and the B2->B3 hard cut at
frames 301/302.
Max stretch without a zone image: 13.80-26.20 (12.40 s), deliberately base on the PENGU page he is pointing at
(K2-K4 run over it). Second: 2.72-8.64 (5.92 s) on the Toshi page receipt (K1 over it).

## SFX (proposed; stage 2 picks/trims from `assets/sfx/library.json` and runs the one batched masking check)
| t (s) | cue | why |
|---|---|---|
| 0.04 | `transition_rapid_whoosh-tight.wav` | cover -> base cut |
| ~0.75 (crest 1.00) | `Cinematic Whoosh 06.wav` (low) | hook full-screen in between "Pengu" and "100x" (no pause there: check masking) |
| ~1.96 | `Impacts/card-impact-hit01-3-short.wav` (low) | "$20B" stamp (on "20": move off the word before lowering) |
| 4.76 | `kinetic-text/pop-1.mp3` (low) | K1 outline on the real $33.2M |
| 6.30 | `kinetic-text/knock-pop.wav` (low) | "$33M -> $3B" |
| 7.46 / after 7.90 | `DING-093.wav` (low, prefer just after "100x" ends at 7.90) | "= 100X" |
| 8.64 | `transition_rapid_whoosh-tight.wav` | insiders' igloo in |
| 12.08 | `kinetic-text/fast-swoosh.wav` (low) | hard cut to the powerhouse lift |
| 13.80 (after "powerhouse." ends 13.78) | `Impacts/Kick_Impact_01-tight.wav` | the title line lands, B3 out |
| 15.00 | `Boom - Big Reveal-short.wav` (low; check "20 billion" survives it) | "$20B" target slam |
| 16.72 | `kinetic-text/twinkle.wav` | crown pops on the Pengu mark |
| 20.14 (after "million") | `Cash Register-ching.wav` (low) | $280M receipt |
| 23.94 (after "so.") | `kinetic-text/punch-2.mp3` | strike-through, "I don't think so" |
| ~24.2 (crest 26.20) | `Riser Sound Effect-2s.wav` -> `Impacts/Impact_Hit_01-2-short.wav` at 26.20 | climax full-screen, alt season |
| 28.86 (after "ripping.") | optional short `Cash Register Kaching  Sound Effect HD.mp3` tail-trimmed, or nothing | end button |

All cues get the one batched masking check (row 7a, medium.en, `--device cpu`). The likeliest maskers: the 1.00
whoosh into "100x", the 1.96 hit on "20 billion", the 15.00 boom on "20 billion" and the 26.20 impact on "alt"
(move each off the word before lowering it).

## Zero orphans
6 generated files, each used exactly once: T (frame 0), B1, B2, B3, B4 (zone/full) and O1 (alpha overlay inside
K2). KS and K1-K5 are code-drawn; `logo-eath5-pengu.png` / `logo-eath5-toshi.png` are copies of the reference
files for the code cards (stage 2). Every base row is intentional. A failed image at stage 2 is remapped, never
regenerated by the builder: B2 -> a code-drawn "INSIDER TOKEN" card with the real Pengu mark behind a velvet-rope
line drawing (or base: the X post is off message, so prefer the card); B3 -> a code-drawn "POWERHOUSE" card with
the real Pengu mark and an SVG lightning aura; B1 -> a code-drawn "$20B" full-screen card with the real Pengu mark;
B4 -> a clean full-screen of this clip (B1) with the code "ALT SEASON" text, or a code-drawn full-screen; T -> a
clean full-screen image of this clip (B4 or B1) with the code title; O1 -> a code-drawn SVG crown.

## Stage 2 (BUILD) record, 2026-12-01

Composition `EvaaAthPenguPowerhouse` (`remotion/src/EvaaAthPenguPowerhouse.tsx` + `constants-evaa-ath-pengu-powerhouse-20-billion.ts`
+ `captionsEvaaAthPenguPowerhouse.ts`), 1080x1920 @30, **867 frames = 28.900 s** (last frame 28.867 s, inside the video to
28.88 and the audio to 28.887; "ripping." ends 28.86). Render `remotion/out/evaa-ath/5-pengu-powerhouse-20-billion.mp4`.

- **Images: all 6 visual-qa PASS (round 2), persona-inspected again at stage 2, every one used exactly once. NO remap.**
  T = frame-0 cover, B1 hook full, B2 + B3 content, B4 climax full, O1 crown (alpha-from-luminance in place, RGB original in
  `_qa/build/ovl-crown-original-rgb.png`) inside K2. Zero orphans. Real marks built by `_qa/build/prep_assets.py`:
  `logo-eath5-pengu.png` (pengu.webp circle crop) and `logo-eath5-toshi.png` (toshi.png as-is).
- **Beats as built (no beat lengthened):** B1 1.00-2.72 full HARD; B2 8.64-12.08 content (fade in, hard cut out); B3
  12.08-13.80 content HARD; B4 26.20-end full HARD. Coverage 9.58 s of 28.90 s = **33.1 %**, base 66.9 %, 2 full-screens.
- **Code pieces as built (stage-2 retimes vs the table above):** KS 1.98-2.68 (the measured "20" onset is 1.99-2.01, the
  JSON's 1.92 sits in silence); K1 4.76-7.88 hard out (base page switch measured 7.92-7.94), outline box x 68-174, y 190-224
  on the real "$33.2M +4.38%" (glyphs x 84-122, y 203-209, unmoved 4.6-7.9), card x 110-970, y 486-786, "$33M -> $3B" on
  6.30, "~100X" on 7.46 (33.2M -> 3B is ~90x; the tilde keeps his round number honest); K2 14.90-18.10, card x 120-960,
  y 486-786, "$20B" slam 15.00, crown + "UP THERE WITH PEPE" typed from 16.72; K3 18.30-20.60, outline x 62-174, y 160-192 on
  the real "$280.49M +1.97%" (glyphs x 72-124, y 169-186, unmoved 13.9-24), arrow from (372, 262), "$280M / MARKET CAP NOW"
  chip on 19.30; K4 20.68-23.94 hard out ("THEY SAY / JUST A MEME? / NO MULTIPLIERS?", red strikes on 23.42); K5 "ALT
  SEASON" from 26.20 (with the B4 cut, was 26.24), "PENGU RIPPING" from 28.44 (with the "be ripping." caption group).
- Caption centre y 1000 (the wall + lamp shades above Mike's head; hair from y ~1116-1210). Captions from
  `whisper-words-verified.json` (see `_qa/whisper/make_verified.py`): "any mini" -> "many", "all" -> "alt", stops, "up
  there." merged.

### SFX (built): 16 cues, gains/timing from the ONE offline masking batch (`_qa/whisper/sfx_mask.py`, 53 medium.en CPU decodes)
| crest (s) | cue | vol / dur / fade | note |
|---|---|---|---|
| 0.18 | transition_rapid_whoosh-tight | 0.10 / 0.28 / 0.10 | cover -> base |
| 1.00 | Cinematic Whoosh 06 | 0.12 / 0.80 / 0.25 | B1 hook cut |
| 1.97 | Impacts/card-impact-hit01-3-short | 0.12 / 0.50 / 0.25 | KS "$20B", crest in the "to / 20" silence (1.87-1.99) |
| 4.76 | kinetic-text/pop-1 | 0.10 / 0.55 / 0.10 | K1 outline |
| 6.30 | kinetic-text/knock-pop | 0.10 / 0.35 / 0.10 | "-> $3B" |
| 7.46 | DING-093 | 0.07 / 0.45 / 0.20 | "~100X" |
| 8.64 | transition_rapid_whoosh-tight | 0.10 / 0.42 | B2 in |
| 12.08 | kinetic-text/fast-swoosh | 0.10 / 0.50 | B2 -> B3 |
| 13.76 | Impacts/Kick_Impact_01-tight | 0.14 / 0.30 / 0.08 | B3 out. MOVED from 13.80 (its tail rang into "I", 13.88; window 12.4-14.8 lost "I would realistically") into the measured gap 13.60-13.86 |
| 15.00 | Boom - Big Reveal-short | 0.12 / 0.45 / 0.25 | K2 slam. Tail TRIMMED 0.60 -> 0.45 (window 14.2-16.4 lost "with potential of") |
| 16.80 | DING-093 | 0.07 / 0.30 / 0.15 | crown. REPLACED the twinkle, whose 0.68 s swell sat on the in-doubt "potential for the Pepe"; crest in the dip after "Pepe" (16.79-16.83) |
| 19.30 | Cash Register-ching | 0.08 / 0.50 / 0.25 | K3 chip on "280" |
| 20.68 | kinetic-text/knock-pop | 0.08 / 0.30 / 0.10 | K4 chip |
| 23.42 | kinetic-text/punch-2 | 0.10 / 0.50 / 0.20 | strike-through on "don't" (window decodes kept every word) |
| 26.20 | Riser Sound Effect-2s | 0.16 / 2.02 | riser stops AT the crest (was 2.08) |
| 26.20 | Impacts/Impact_Hit_01-2-short | 0.16 / 0.36 / 0.16 | climax. Tail TRUNCATED 0.55 -> 0.36 (window 26.0-28.5 lost "all season"; no gap under "alt" to move into). Gain kept |
