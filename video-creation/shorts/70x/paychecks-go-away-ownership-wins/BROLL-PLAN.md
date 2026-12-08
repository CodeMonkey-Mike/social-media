# BROLL-PLAN: 70x clip 3 `paychecks-go-away-ownership-wins` (full)

> **STAGE 2 (BUILD) 2026-12-03:** built as `SeventyXPaychecks` (`remotion/src/SeventyXPaychecks.tsx`,
> `constants-70x-paychecks-go-away-ownership-wins.ts`, `captionsSeventyXPaychecks.ts`). Two beats REMAPPED because their
> images still FAILED visual-qa after round 2 (B1 -> code-drawn, B2 -> the clean cover image), plus retimes and the SFX
> as built: see **"Stage-2 build record"** at the end, which supersedes the proposals above where they differ.

Stage 1 (PLAN) written 2026-12-02 by remotion-builder. The batch graph generates the images from `broll-images.json`,
`visual-qa` checks them, and stage 2 builds from them. Nothing here has been generated, composed or rendered.

- Title: "The Paychecks Are Going Away. Own Assets and You're One of the Winners"
- Spine: `shorts/70x/render-assets/paychecks-go-away-ownership-wins.mp4` (GOP-staged copy of `-final.mp4`), 1080x1920,
  nominal 25 fps, video **22.000 s** / audio **22.003 s**. The stream holds **545** decoded frames (avg 24.77 fps, VFR:
  ~5 held frames at the desilence joins). `render_short.py` pins **30 fps**, so build to **`durationInFrames` 660**
  (22.0 x 30) and pass `--expect-frames 660`. OffthreadVideo seeks by timestamp; eyeball the joins in frame QA.
- Captions from `whisper-words.json` (the canonical builder, montserrat). Public dir `video-creation/shorts/70x/render-assets`.
- Batch image code **`70x3`**: every file is `broll-70x3-*`, a name no other clip uses (sibling clips 1 `evaa-70x-major-lambo-territory`
  and 2 `lab-20x-call-did-353x` had no worklist on disk at plan time; their topics are EVAA and LAB, so no concept overlap).
- Scoped directives (`clip_directives.py --batch 70x --clip 3`): **none (0 of 0)**, so the full coverage budget applies, no exemption.
- **Measured seam = 854** (row-gradient scan at t 1 / 6 / 12 / 18 s: the brightness step is at row 853/854 every time,
  250 -> ~75). The content zone is **1080 x 854**, the webcam below. Pass `seam: 854` to `BrollLayer`.
- Accent colours (no project brand in this clip): **GOLD** `#FFC83D` for ownership / dividends / assets, **RED** `#FF3B30`
  for paychecks / jobs going away / labor share / losers, **GREEN** `#22E07A` for winners. Bitcoin orange only in B3.
- Same-thesis note: the clip-plan flags this as the thesis of earlier shorts (ripping `ai-jobs-own-assets` 2026-11-18;
  also aliens `every-job-at-risk-own-assets` and ai-takeover `robots-wont-need-the-people` in `data/shorts.json`). Their
  b-roll is no longer on disk (batches recycled), and those clips were robot / AI-takeover led. THIS clip has NO robot
  images. Its concepts: a paycheck burning into a coin stack (cover), a whirlwind sucking paychecks out of an emptied
  office (hook), a golden money tree paying a relaxed owner (dividends), a giant Bitcoin rising like the sun over a
  future city (climax), a gold trophy (overlay).

## Base content zone (measured from frames of the spine at 0.5 / 2.5 / 5 / 7.5 / 10.5 / 13.5 / 17 / 19.5 / 21.5 s)
| t (s) | content zone (upper 854 px) |
|---|---|
| 0.00-22.00 | **One static TradingView screen for the whole clip**: Bitcoin / U.S. Dollar, 1W, Bitstamp. Weekly candle chart top-left (x ~0-740, y ~40-540), the last weeks a run of RED candles dumping; RSI panel below it (y ~540-830); watchlist right (x ~765-1080: TOTAL, OTHERS, BTCUSD, ETHUSD, SOLUSD, BTC.D, KASUSD, USDT.D, XAUUSD...), BTCUSD price block **59,1xx** at y ~560. Only the price digits tick. Nothing he says refers to it (clip-plan: "a Bitcoin candle chart that has nothing to do with the words"). |

Face zone: Mike talks to camera 0-18.6 s (eyes half closed, leaning in at ~18.8). From ~19.3 s to the end he is turned
in profile to his left, a round mic ring in front of his mouth. No hand gesture or reaction the base must show. The face
zone holds the wall and two lamp shades at the top (y ~854-960), and his hair top is at y ~1080-1170 depending on the lean.
Stage 2 places the caption band (measure `capY` against these frames; every content-zone card ends above the band top).

**How the off-message chart is handled (canon wins over the clip-plan note):** the clip-plan says to cover the chart with
b-roll. The canonical budget (SKILL.md "B-roll coverage budget", HALVED 2026-07-14) says an off-message screen-share is
NOT a license to blanket. So: 3 image beats at ~32 %, and the base stretches carry code-drawn cards in the LOWER content
band (over the RSI panel) plus one alpha overlay, so the zone still changes every 1-3 s without blanketing it.

## Transcript (whisper-words.json, spine seconds) + notes for the stage-2 caption build
| t (s) | words |
|---|---|
| 0.00-1.48 | The paychecks are going to go away. |
| 1.66-3.88 | A lot of jobs that people are used to are going to go away. |
| 4.04-8.98 | And we're going to go into a world where the labor share of the economy is going to be so much lower. |
| 9.40-12.04 | And people will be making their money based on ownership and dividend. |
| 12.20-15.82 | If you're here right now, you're probably going to be one of the winners in the future world. |
| 16.00-18.18 | Anybody who's checked out, they're going to be the losers. |
| 18.64-20.22 | So yeah, you got to play things right, man. |
| 20.30-21.94 (end 22.00) | You got to buy these assets, man. |

- STT fixes from the clip-plan, checked against THIS clip's words: "go into a war where" is already **"world"** here
  (5.14-5.40); "making and their money" is already **"making their money"** (10.00-10.34); "anybody hears right now" was
  tightened out (the clip reads "If you're here right now," 12.20-13.12). Nothing to patch for those three.
- **"dividend." (11.78-12.04)**: the clip-plan hears "dividends". Confirm by ear / the caption verify; caption
  "dividends" only if he says it.
- Word gaps: largest 18.18-18.64 (0.46 s) and 8.98-9.40 (0.42 s), both real pauses at sentence ends (the clip-plan text
  matches). No sign of omitted speech; still run the caption verify on the final render.
- Zero-length Whisper words ("So" 18.64, "You" 18.96 and 20.30, "man." 21.94): caption timing comes from the canonical
  builder; check those groups in frame QA.
- He never says "AI" in the clip (the AI sentence was cut for length, clip-plan note). Only the cover may carry it, as
  the clip-plan suggests; captions never invent it.

## Reference gate (run LIVE: `ls schedule-tweets/images/reference/`, 2026-12-02, 51 entries)
| project | named in the clip? | bucket | action |
|---|---|---|---|
| (none) | No project, coin or ticker is spoken. The words are paychecks, jobs, labor share, economy, ownership, dividends, winners, losers, assets. | n/a | no reference image needed for any beat |
| **Bitcoin** | not spoken; it is the asset on the base screen (BTC/USD chart) for the whole clip | WELL-KNOWN brand | B3 (climax "buy these assets") makes Bitcoin the subject ON PURPOSE: the prompt NAMES it and asks for the real Bitcoin logo, no ref file needed (none on disk either; gate 2a). **The Bitcoin mark in B3 is REQUESTED, not contamination** (visual-qa: judge by the prompt). Every other coin in every other image is specced plain/unmarked, so a logo appearing on those IS contamination. |
| TradingView, Bitstamp, the watchlist tickers (ETH, SOL, KAS, USDT, XAU...) | only on the base screen, never said | n/a | shown by the base, nothing generated |

## Budget
Image beats over the zone: **3** -> B1 2.39 + B2 2.92 + B3 1.80 = **7.11 s of 22.00 s = 32.3 % b-roll, 67.7 % base**
(band 25-35 / 65-75). Full-screens: **2** (hook 1.57, climax 20.20; firm cap 3), 16.2 s apart, so no base-flash risk.
Plus 1 alpha overlay over the base (O1, not zone coverage), 2 code-drawn cards in the lower content band (K1, K2, not
zone coverage) and the frame-0 cover.
**Images to generate: 5** (3 beats + 1 overlay source + 1 cover).

**Aspect choice (deliberate):** the content zone is 1080 x 854 (1.26:1). A 9:16 image cover-fitted into it would show
only the middle ~50 % of its height, so the one CONTENT-zone image (B2) is requested **3:2 landscape** (cover-fit shows
~84 % of the width and all of the height; the prompt keeps the subject in the central 70 %). The full-screens (T, B1, B3)
are 9:16 vertical; O1 is square on black.

Longest base stretches (both deliberate): **12.12-20.20 (8.08 s)** = his direct address to the people watching ("If
you're here right now... anybody who's checked out... play things right"), the face carries it, K2 + O1 change the zone
inside it (13.40 / 14.48 / 17.78), and the climax lands right after; **3.96-9.20 (5.24 s)** = "we're going into a world
where the labor share...", K1 draws the falling labor share from 5.84.

## Beats (times = seconds on the final spine; 30 fps frame = t x 30)
| # | t in-out (s) | spoken line | mode | visual | file (render-assets/) | ref |
|---|---|---|---|---|---|---|
| T | frame 0 only | (cover) | thumb | A blank paycheck on a dark desk burning into embers that re-form as a gleaming stack of plain gold coins: the wage turning into owned wealth. Everything in the bottom half; top 45 % empty dark for the CODE-DRAWN title (suggested: big white "THE PAYCHECKS" + red "ARE GOING AWAY", gold "OWNERS WIN", optional small pill "THE AI ECONOMY" per the clip-plan note). No em dashes. | `broll-70x3-thumb.png` | - |
| base | 0.04-1.57 | "The paychecks are going to go away." | base | talking-head open on the base (frame 1 onward), BTC chart above | - | - |
| B1 | 1.57-3.96 (HARD in/out, gaps 1.48-1.66 and 3.88-4.04) | "A lot of jobs that people are used to are going to go away." | **FULL (hook)** | **STAGE-2 REMAP (image FAILED visual-qa round 2: fake writing on the checks): CODE-DRAWN full-screen `B1Storm`**: blank paychecks (pale green, ornamental border, three empty ruled lines, an empty amount box, NO writing) and plain envelopes spiral up into a storm vortex over a dark red sky; "JOBS" slams on "jobs" (1.96), red "GOING AWAY" pops on "go away" (3.46) | code (was `broll-70x3-hook-paychecks.png`, now `_qa/rejected/broll-70x3-hook-paychecks.failed-final.png`) | - |
| base | 3.96-9.20 | "And we're going to go into a world where the labor share of the economy is going to be so much lower." | base (+ K1) | back on cam + chart | - | - |
| K1 | **6.20-9.20** (stage 2: in on "labor"; HARD out = B2's hard in, same frame) | "...the labor share of the economy is going to be so much lower." | code card (LOWER band, x 60-1020, y 470-806, over the RSI panel) | dark card, white label "LABOR SHARE of the economy"; a thick RED line draws 6.52-8.60 from upper-left to lower-right and lands its arrowhead on "lower" (8.60) with the red LOWER stamp (silent); the CRASH (shake + red flash + the punch SFX) lands at 9.04, after the word. No numbers (he gives none). | code | - |
| B2 | 9.20-12.12 (HARD in/out, gaps 8.98-9.40 and 12.04-12.20) | "And people will be making their money based on ownership and dividend." | content | **STAGE-2 REMAP (image FAILED visual-qa round 2: dollar signs on the coins): the clean COVER image of this clip**, cover-fitted to its LOWER half (`pos: 'center 86%'`): the blank paycheck burning into embers that re-form as a stack of plain gold coins = the wage turning into owned wealth. Cropped like this it never reads as the frame-0 card again (no title, the empty dark wall is out of frame) | `broll-70x3-thumb.png` (the T file, 2nd use; was `broll-70x3-dividend-tree.png`, now `_qa/rejected/broll-70x3-dividend-tree.failed-final.png`) | - |
| base | 12.12-20.20 | "If you're here right now, you're probably going to be one of the winners in the future world. Anybody who's checked out, they're going to be the losers. So yeah, you got to play things right, man." | base (+ K2, O1) | his direct address on cam, chart above | - | - |
| K2 | **14.44-18.50** (stage 2: in WITH the WINNERS pop, so the card never sits half empty) | "...one of the winners... they're going to be the losers." | code card (LOWER band, x 60-1020, y 470-806), split in two halves + a VS disc | left half GREEN "WINNERS" + white "HERE NOW" pops on "winners" (14.44); right half shows a dim "?", white "CHECKED OUT" pops on "checked out" (16.44), red "LOSERS" slams on "losers" (17.78) with a shake and the left half dims to 45 %; out in the 18.18-18.64 pause | code | - |
| O1 | 14.44-16.10 | "...one of the winners in the future world." | alpha overlay (~300 px wide, UPPER content band: x ~120-420, y ~70-380, over the left of the candle chart; clear of K2 below it) | big glowing gold trophy cup with sparkles, on pure black -> stage 2 converts alpha-from-luminance; spring pop in on "winners", fade out before "Anybody" (16.00 + 0.1) | `broll-70x3-ovl-trophy.png` | - |
| base | 18.50-20.20 | "So yeah, you got to play things right, man." | base | on cam (turning to profile ~19.3), chart above, nothing over it | - | - |
| B3 | 20.20-22.00 (HARD in, in the dip after "man." 20.22 / before "You" 20.30; runs to the last frame) | "You got to buy these assets, man." | **FULL (climax)** | A colossal Bitcoin coin (the real Bitcoin logo, REQUESTED) rising like the sun over a gleaming futuristic city at dawn, gold light rays across the sky, a faceless silhouette on a rooftop raising a fist toward it | `broll-70x3-climax-btc-sunrise.png` | - (well-known brand, named) |

Collision notes for stage 2: nothing starts under the frame-0 cover (first graphic B1 at 1.57). K1 and K2 live in the
LOWER content band (y ~470-800) and end above the caption band (measure `capY`; move the cards up if the band sits higher
than ~820); O1 lives in the UPPER band (y ~70-380), so K2 and O1 share time (14.44-16.10) but never space. K1 ends 9.14
< B2 in 9.20. No card or overlay runs under a full-screen (B1 1.57-3.96, B3 20.20-22.00). Pull QA frames one frame
INSIDE each window (row 7b): frames ~48, 118, 177, 262, 277, 364, 403, 436, 534, 607, 655.

## SFX (proposed; stage 2 picks/trims from `assets/sfx/library.json` and runs the ONE batched masking check)
| t (s) | cue | why |
|---|---|---|
| 0.04 | `transition_rapid_whoosh-tight.wav` (low) | cover -> base cut |
| crest 1.57 (gap 1.48-1.66) | `Boom - Big Reveal-short.wav` | B1 hook full-screen in (the paychecks flying) |
| 3.96 (gap 3.88-4.04) | `kinetic-text/fast-swoosh.wav` | B1 out, back on cam |
| 6.24 | `kinetic-text/swoosh-2.wav` (low) | K1 label pops on "labor" |
| 9.00 (after "lower.", gap 8.98-9.40) | `kinetic-text/minecraft-damage.wav` (low, NEGATIVE keyword pop) | the red line's drop landing |
| 9.20 | `kinetic-text/swoosh-3.wav` | B2 money tree in |
| 12.06 (after "dividend.", gap 12.04-12.20; trim the tail before "If") | `Cash Register-ching.wav` | the dividends payoff, on the B2 out |
| 14.48 | `DING-093.wav` or `ding/ding.mp3` (trimmed, low) | WINNERS + trophy pop |
| 18.20 (after "losers.", gap 18.18-18.64) | `kinetic-text/minecraft-damage.wav` or `kinetic-text/punch-2.mp3` | LOSERS lands |
| crest 20.22-20.26 | `Boom - Big Reveal-short.wav` | B3 climax full-screen in |
| 21.70 (after "assets,", gap 21.66-21.94; optional) | `Cash Register-ching.wav` (short) | "buy these assets" button, before the final "man." |

Likeliest maskers for the one batched check: the 9.00 hit (into "And people"), the 12.06 ching tail (into "If you're
here"), the 14.48 ding (it crests ON "winners"; try moving it to 14.42 or trimming before lowering it), the 20.24 boom
(0.08 s gap before "You got to buy"), and the optional 21.70 ching (into "man."). Try TIMING before gain (row 7). A
decoration cue that cannot be saved by timing or gain is DELETED; the boom at 1.57 and the climax boom are the payoff hits.

## Zero orphans + remap plan (stage 2; never regenerated by the builder)
Plan-time: 5 files, each used exactly once: T (frame 0), B1 + B3 (full), B2 (content), O1 (alpha overlay). K1 and K2
are code-drawn. Every base row is intentional. If an image is still missing or FAILED after the visual-qa rounds:
- **B1** -> a code-drawn full-screen (dark office red wash, blank paycheck shapes flying out, code-drawn) or, second
  choice, cut B1 and leave base (coverage then ~21 %: say so in the report).
- **B2** -> a code-drawn opaque content-zone card (gold coins dropping into a basket under "OWNERSHIP + DIVIDENDS"),
  every element in y 40-820.
- **B3** -> a code-drawn full-screen (dark, a big code-drawn Bitcoin-orange coin rising with rays, "BUY THE ASSETS"
  in gold), or T's clean image under that headline if T is not also needed at frame 0.
- **T** -> a clean full-screen of this clip (B1 or B3) under the code title at frame 0.
- **O1** -> a code-drawn gold trophy glyph / green check in the same box.
A FAILED file leaves `render-assets/` for `<clip>/_qa/rejected/` so the gate sees zero orphans.

## Stage-2 build record (2026-12-03, remotion-builder stage 2)

### Image check outcome and remaps (never regenerated by the builder)
`broll-visual-qa.md` round 2 ended **FAIL** on two of the five images. Both files left `render-assets/` for
`_qa/rejected/*.failed-final.png` (the gate sees zero orphans) and their beats were remapped:

| beat | image | visual-qa round 2 | stage-2 remap |
|---|---|---|---|
| T cover | `broll-70x3-thumb.png` | PASS | used (frame 0 only, code-drawn title) |
| B1 hook FULL | `broll-70x3-hook-paychecks.png` | **FAIL** (scribbled fake writing on two big checks; funnel inside the ceiling) | **code-drawn full-screen** `B1Storm` (blank checks + envelopes spiralling into a storm vortex, "JOBS" / "GOING AWAY"), same window 1.57-3.96, HARD in/out |
| B2 content | `broll-70x3-dividend-tree.png` | **FAIL** (dollar signs on the coins) | **the clean T image**, cover-fitted to its lower half (`center 86%`): the paycheck burning into a coin stack, same window 9.20-12.12, HARD in/out |
| B3 climax FULL | `broll-70x3-climax-btc-sunrise.png` | PASS | used (the Bitcoin mark is REQUESTED, the subject of the beat) |
| O1 overlay | `broll-70x3-ovl-trophy.png` | PASS | used: keyed to RGBA in place (`_qa/build/prep_assets.py`, un-premultiplied alpha from the max channel so the gold holds over the WHITE chart; original kept as `_qa/build/ovl-trophy-original-rgb.png`), drawn over a dark radial backdrop |

Persona inspection at stage 2 (all files used): no real face, no unrequested logo; the only real mark is B3's Bitcoin.

### Final timeline (frames at 30 fps)
| t (s) | zone | what |
|---|---|---|
| frame 0 | cover | T image + code title: pill "IN THE AI ECONOMY" (clip-plan note: the cause sentence was cut), "THE PAYCHECKS" / red "ARE GOING AWAY" / gold chip "OWNERS WIN", block y ~250-660 (inside the IG 3:4 grid crop) |
| 0.03-1.57 | base | talking head + BTC chart |
| 1.57-3.96 | **B1 FULL (code)** | paycheck storm, JOBS 1.96, GOING AWAY 3.46 |
| 3.96-6.20 | base | |
| 6.20-9.20 | base + K1 (lower band) | labor-share line, LOWER 8.60, crash 9.04 |
| 9.20-12.12 | **B2 content** | T image lower half, gold divider |
| 12.12-14.44 | base | "If you're here right now..." |
| 14.44-16.10 | base + O1 (upper band, x 110-430, y 70-390) + K2 (lower band, y 470-806) | trophy + WINNERS: different bands, never the same space |
| 16.10-18.50 | base + K2 | CHECKED OUT 16.44, LOSERS 17.78 |
| 18.50-20.20 | base | "So yeah, you got to play things right, man." |
| 20.20-22.00 | **B3 FULL** | Bitcoin sunrise + a 0.3 s gold flash on the cut |

Coverage: B1 2.39 + B2 2.92 + B3 1.80 = **7.11 s / 22.00 s = 32.3 % b-roll, 67.7 % base** (band 25-35 / 65-75).
Full-screens: 2 (hook, climax), 16.2 s apart. Longest pure-base stretch 2.32 s (12.12-14.44); the zone changes every
1.5-3 s. Caption band centre **capY 1015** (measured: lamp shades end y ~960, hair top y 1080-1120, eyes y ~1450-1500).

### Captions
`_qa/whisper/build_caps.py` -> canonical `build_captions.py --style montserrat` (defaults) -> `captionsSeventyXPaychecks.ts`.
Word source `whisper-words-verified.json` = `whisper-words.json` unchanged (no fix needed): the word stream has no
unexplained gap; **"dividend"** stays singular: the encode-matched control decodes read "dividend" in both windows (the
clip-plan's "dividends" was the 12.06 ching's transient, see below). Colours: red paychecks / jobs / away / lower /
losers, gold (y) money / ownership / dividend / assets, green winners.

### SFX (built) and the ONE SFX-masking batch
Batch: `_qa/whisper/sfx_mask.py` on the 12-cue proposal, 18 staggered windows x (mix, control) = 36 medium.en CPU
decodes, 385 s, results in `results-batch1-12cues.json` (mix.m4a / jobs.json were rebuilt afterwards for the 8 cues and
not re-decoded). Plus a 20 ms RMS envelope of the spine (`rms.py`), which showed this spine is **quiet (-27.4 LUFS)** and
that Whisper's word ends are late in two places ("man." really 19.90-20.17; the last "man." 21.72-21.95).
Findings -> action:
- lower-w1: "so much **more**" vs control "so much lower" (punch crest ON "lower" 8.60) -> TIMING: crest moved to 9.04
  (after the word core), cut to 0.40 s; the visual crash moved with it, LOWER still pops on the word (silent).
- divid-w0/w1: mix "dividend**s**" vs control "dividend" (the ching right after the word) -> DELETED (decoration).
- climax-w0 + end-w0: "man." (19.90-20.17, -41 dB) lost under the 2 s riser's peak -> DELETED the riser (decoration);
  the climax boom (the payoff) keeps its gain, crest moved 20.24 -> 20.20 into the real 20.18-20.20 dip.
- end-w0 + end-w1: the last "man." lost under the 21.72 ching -> DELETED (decoration).
- the B1-out swoosh: crest moved 3.96 -> 3.89, into the real dip 3.86-3.92 before "And".
- the B2-in whoosh: DELETED (the K1 crash 0.16 s earlier carries that cut).
- cover / hook / k1in / winners / losers-w0 windows: mix = control.

| t (crest) | cue | vol | for |
|---|---|---|---|
| 0.18 | transition_rapid_whoosh-tight | 0.08 | cover -> base cut |
| 1.57 | Boom - Big Reveal-short | 0.16 | B1 hook full-screen in |
| 3.89 | kinetic-text/fast-swoosh | 0.12 | B1 out |
| 6.20 | transition_rapid_whoosh-tight | 0.06 | K1 card in |
| 9.04 | kinetic-text/punch-1 | 0.18 | K1 crash (LOWER) |
| 14.46 | DING-093 | 0.08 | WINNERS + trophy |
| 17.80 | kinetic-text/punch-1 | 0.18 | LOSERS slam |
| 20.20 | Boom - Big Reveal-short | 0.18 | B3 climax full-screen in |

### Reconcile (zero orphans)
Comp refs: `broll-70x3-thumb.png` (T + B2), `broll-70x3-climax-btc-sunrise.png` (B3), `broll-70x3-ovl-trophy.png` (O1),
the spine, 5 SFX. Every plan beat has its asset or its code; every `broll-70x3-*` file in `render-assets/` is referenced;
the two FAILED files are out of `render-assets/`.

### Render + QA (2026-12-03)
- ONE full render: `render_short.py full ... --expect-frames 660` -> `remotion/out/70x/3-paychecks-go-away-ownership-wins.mp4`
  (660 f, 1080x1920 @30, h264 crf 18, 72 s, render lock taken at once).
- Frame QA (`_qa/qa_render.py`, 47 frames inside every window + both sides of every handoff, `_qa/frames/`): cover, base
  handoff, B1 in/out, K1 -> B2 same-frame handoff (no base flash), B2 out, K2 + O1 (different bands), B3 in, last frame
  all clean; captions never over the eyes. DEFECT: four slam pops overshot (f59-60 JOBS off both frame edges, f258-259
  LOWER clipped by its card, f434-436 WINNERS past its panel, f534-535 LOSERS over the VS disc) -> overshoots capped and
  fixed by **splice** 59-84 / 258-275 / 434-554 (kept regions 49.9-52.1 dB PSNR), then a 2nd splice 434-464 (WINNERS
  still overshot 10 % at f437-439 -> critically damped). Audio untouched by both. 660 frames verified after each.
- blackdetect: none. Levels: mean -28.9 dB, max -9.1 dBFS, -26.8 LUFS integrated (quiet spine, flagged for Mike).
- Caption verify on the final mix (`_qa/whisper/caption_verify.py`, medium.en CPU, whole file + 5 windows, 114 s):
  **98/99 caption words**; "lower", "dividend", "right, man" and the last "man." all come back (the deleted riser /
  chings were the maskers). The one doubt: 9.68 "will" (window 2 hears "will", the whole-file pass "are going to") ->
  needs_review for Mike, no further sweep (Whisper QA budget).
- Gate: `finalized_short_gate.py --clip 3` PASS (`_qa/gate.txt`).
