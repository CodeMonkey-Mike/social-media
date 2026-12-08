# BROLL-PLAN: evaa-again clip 4 `one-in-ten-rugs-who-cares` (full, spine 25.36 s @25 fps; comp 30 fps x 760 frames = 25.33 s, render_short.py renders at 30)

Spine: `one-in-ten-rugs-who-cares-final.mp4` (staged as `render-assets/one-in-ten-rugs-who-cares.mp4`, 1080x1920, 25.36 s).
Public dir `shorts/evaa-again/render-assets` · image code `ea4` · accent GREEN (pump) vs RED (rug), Kaspa teal only on the Kaspa beat, LAB lime on the LAB beat.
Times are SPINE seconds = comp seconds (`LivestreamShort` plays the base from 0 under a one-frame thumb).
Scoped directives for clip 4 (`clip_directives.py --batch evaa-again --clip 4`): **none (0 of 0)**, so the full budget applies, no coverage exemption.
Title (clip-plan): "When You're Hitting 50x and 350x, Who Cares if 1 in 10 Plays Rugs?"

## Spoken lines (clip `whisper-words.json`, no unexplained gaps: largest inter-word gap 0.14 s)
| spine s | line |
|---|---|
| 0.00-3.24 | "It's a nice surprise when you get pumps like this in a bear market." |
| 3.36-6.90 | "There's gonna be a day when there's gonna be an alt season and Kaspa's gonna pump." |
| 7.00-14.02 | "And I keep saying, if one out of 10 of all the plays in my community fail and just rug and lose your money," |
| 14.14-20.68 | "if you're doing like freaking 50x's and all the others, and like 350x on LAB and stuff like that," |
| 20.76-25.34 | "and like, who the hell cares if one out of 10 of them just like drops off the face of the earth." |

Caption fixes for stage 2 (verify against the clip's own words): "Casper's" (6.04) -> "Kaspa's"; "all season" (5.02-5.60) -> "alt season";
"players" (10.60) -> "plays" (clip-plan says confirm by ear); "lab" (19.36) -> "LAB"; "50 X's" / "350 X" -> "50x's" / "350x".
Claim note (clip-plan review callout b): LAB's record is 353x; the line is captioned as SPOKEN (350x), and no image carries a number.

## Base video, measured (contact sheet every 2 s + full frames at 2 / 12 / 22 s in `_qa/plan/`)
| spine s | content zone (0..seam) | face zone |
|---|---|---|
| 0.00-25.36 | ONE static page the whole clip: **dexscreener ORBIO/NVDA (Market Cap) on Uniswap, 4h chart** (Robinhood chain, "The inference layer for the agentic economy"). The chart (y ~40-400) shows the pump from the entry arrow + smiley at Sep up past 60M, now 14.51M; the transactions table (y ~440-850) and the right stats column are low-value | Mike, framed low (chin near the bottom edge, per clip-plan callout) |

Seam (screen-share / webcam divider): **~854 px** (row scan at 12 s; stage 2 re-measures and passes `seam` to `BrollLayer`).
No black frames or stream inserts to cover. The chart IS the receipt for the opening line ("pumps like this"), so the clip opens on it.
Code cards + the alpha overlay sit in the LOWER part of the content zone (over the transactions table, roughly y 470-760) so the
pump chart stays readable and they stay clear of the caption band at the seam.

## Reference gate (checked LIVE `schedule-tweets/images/reference/`, 2026-11-30)
| named project | bucket | action |
|---|---|---|
| Kaspa (spoken 6.04, STT "Casper's") | WELL-KNOWN, and ref `kaspa-logo.png` IS on disk (black coin, glowing greenish-cyan K mark) | B2 named explicitly ("Kaspa coin, backwards-K Kaspa logo, greenish-cyan") AND generated WITH the ref |
| LAB (spoken 19.36) | lesser-known WITH ref `LAB.png` (round lime-green chemistry flask with bubbles, green swirl inside + "LAB" wordmark) | B3 generated WITH the ref, flask mark only on the coin, no wordmark |
| CodeMonkey Mike (Mike's brand, frame-0 cover) | own mascot WITH ref `mike-profile-logo.jpg` (monkey, spiky black hair, black sunglasses with teal chart reflections, black hoodie) | thumbnail T generated WITH the ref |
| "the plays in my community" (unnamed) | generic by design: not a named asset | plain BLANK coins (no symbol, no logo) in T, the overlay and B4 |
| ORBIO, Robinhood, Uniswap, dexscreener | on screen only (the base), not spoken, not this clip's topic | not featured: the base shows them as filmed |
| Sibling overlap | clip 3 (`evaa-8-dollars-lab-kept-going`) is also about LAB | B3 is a distinct treatment (lab-bench flask geyser through the ceiling), own file; no image shared with any clip |

## Beats
| # | spine in-out (s) | spoken line | mode | visual | file | ref |
|---|---|---|---|---|---|---|
| T | frame 0 | (cover) | thumb | **STAGE-2 REMAP** (broll-ea4-thumb.png ended visual-qa FAILED: its coin grid rose into the title band; retired to `_qa/rejected/broll-ea4-thumb.rejected-final.png`). Cover = the CLIMAX image (B4, PASS) cover-cropped to 1080x1920 by code (Phase 7 rule 5: a strong full-screen moment of the clip duplicated to the front); code-drawn title "1 IN 10 RUGS?" / "WHO CARES" + chip "WHEN THE OTHER 9 DO 50X" in the band between the rocketing coins and the flat Earth (y ~872-1240) | broll-ea4-thumb-cover.png | - |
| base | 0.033-2.70 | "it's a nice surprise when you get pumps like this in a" | **BASE** (base-first open: the ORBIO pump chart IS "this") | Mike on cam, chart with his entry arrow visible | - | - |
| B1 | 2.70-4.62 | "bear market. there's gonna be a day when" | **FULL (hook)** | frozen bear-market wasteland in a blizzard, a colossal sleepy grizzly carved from ice and cracked red candlesticks; one neon GREEN candle erupts up through the ice like a rocket and the bear's eyes snap open in surprise | broll-ea4-hook-bear.png | - (generic scene, no brand) |
| B2 | 4.62-6.92 | "there's gonna be an alt season and kaspa's gonna pump" | content (HARD-CUT from B1: B1 `hard`, card cuts in on the same frame) | **STAGE-2 REMAP to a code-drawn KaspaCard** (broll-ea4-kaspa-altseason.png ended FAILED: the coin sat high and the 1080x854 crop sliced its top; retired to `_qa/rejected/`). Code card over 0..seam: a swarm of blank green altcoins rocketing up on flames, a spring sunrise glow, the REAL Kaspa coin (the reference, alpha-from-luminance) rising into the middle, "ALT SEASON" on "alt" (5.02), "KASPA PUMPS" on "Kaspa's" (6.04) | logo-ea4-kaspa.png (code card) | kaspa-logo.png (used directly) |
| base | 6.92-18.06 | "and i keep saying if one out of 10 of all the plays in my community fail and just rug and lose your money. if you're doing like freaking 50x's and all the others and like" | **BASE** (ORBIO chart, Mike talking) | code card **"1 IN 10"** 8.30-11.10 (a row of ten code-drawn coin dots, nine green, one red with an X; lower content band); alpha overlay **cracked blank coin tumbling off a yanked red rug + red down arrow** 11.56-13.90 on "fail and just rug" (right half of the lower content band); code badge **"50X"** 15.62-17.80 on "50x's" (green type, lower content band) | broll-ea4-ovl-rug.png (overlay only; generated on black, builder converts to alpha) | - |
| B3 | 18.06-20.10 | "350x on lab and stuff" | content | **STAGE-2 REMAP to a code-drawn LabCard** (broll-ea4-lab-350x.png ended FAILED: the coin's top rim was shaved by the crop + zoom; retired to `_qa/rejected/`). Code card over 0..seam: lime bubbles boiling up a dark lab grid, "350X" stamped on "350" (18.14), the REAL LAB logo plate on "LAB" (19.36) | logo-ea4-lab.png (code card) | LAB.png (used directly) |
| base | 20.10-23.40 | "like that. and like who the hell cares if one out of 10 of them just like" | **BASE** (Mike's face delivers the punchline) | nothing on top: the face sells "who the hell cares" | - | - |
| B4 | 23.40-25.33 | "drops off the face of the earth" | **FULL (climax)**, holds to the last frame | comic cosmic payoff: one small blank coin with a shocked cartoon face tumbles off the edge of a flat Earth into the starry void while nine glowing green coins blast past it toward the moon | broll-ea4-climax-drop.png | - (generic coins) |

Thumbnail: frame 0 ONLY, the climax image re-cropped as the cover (rule 5 sanctions a strong moment of the clip duplicated to the front). Every other image is used once.

Build timing as shipped (stage 2): "1 IN 10" card 8.34-11.10 (tIn moved to the "one" onset), "50X" chip 15.70-17.80 (tIn on the "50" onset, sub "ON THE OTHER 9").

## Budget
Generated b-roll on screen (B1-B4): 1.92 + 2.30 + 2.04 + 1.93 = **8.19 s / 25.33 s = 32.3% b-roll, 67.7% base** (band 25-35 / 65-75).
The alpha overlay (2.34 s) and the code cards are small graphics over the base, not zone coverage (they never blanket the chart).
Full-screens: **2** (hook B1, climax B4), cap 3. Content-zone cutaways: 2 (Kaspa, LAB), each tied to the line that names it.
Longest stretch without a generated image: 6.92-18.06 (11.1 s), deliberately the base (ORBIO chart + Mike) broken by the
three graphics: something changes at 6.92, 8.30, 11.10, 11.56, 13.90, 15.62, 17.80, 18.06 (no change gap over 2.8 s).
The 20.10-23.40 (3.3 s) stretch stays bare on purpose: Mike's face on the punchline.
Full-screen to full-screen: B1 and B4 are 18.8 s apart (no base flash). B1 -> B2 butt at 4.62 (hard cut, `BrollLayer` adjacency).
Overlay separation: nothing under the frame-0 thumb; no card/overlay inside a b-roll window; the three graphics never share a
time window (8.30-11.10 · 11.56-13.90 · 15.62-17.80), the "50X" badge is out 0.26 s before B3 covers the content zone;
all graphics sit above the caption band at the seam.

## SFX (FINAL, stage 2; every `t` = crest - attack_sec from `assets/sfx/library.json`)
One offline whisper-masking batch (medium.en, CPU, 36 decodes: two staggered windows per cue, the spine through the render's
48 kHz AAC chain as the control, zero renders). Results in `_qa/build/mask-results.json`.
| crest s | cue | vol | why | masking result |
|---|---|---|---|---|
| 0.21 | transition_rapid_whoosh-tight.wav | 0.10 | thumbnail cut | identical to control |
| 2.70 | transition_rapid_whoosh-tight.wav | 0.10 | hook full-screen cut | the planned Kick_Impact_01-tight (0.14) MASKED "in **a** bear" -> "in **the** bear" on both windows; swapped for this cue at the gain that read clean twice |
| 4.62 | transition_rapid_whoosh-tight.wav | 0.10 | B1 -> KaspaCard hard cut | identical to control |
| 8.34 | DING-093.wav (dur 0.6, fade 0.2) | 0.08 | "1 IN 10" card pop | identical |
| 11.56 | ding/sudden-shock-tight.wav | 0.12 | the rug-pull overlay on "fail" | no regression ("fail and just rug and lose" intact) |
| 15.70 | Cash Register-ching.wav | 0.12 | "50X" chip | identical |
| 18.06 | Impacts/Impact_Hit_01-2-short.wav | 0.14 | LAB 350x launch (LabCard in) | identical |
| 23.40 | Boom - Big Reveal-short.wav (fade 0.3) | 0.08 | climax: the coin drops off the face of the earth | identical (a whoosh candidate also read clean; the boom carries the payoff) |
The downshifter ideas were dropped: 13-15 s files with a 1.6-3 s swell, no room in a 25 s clip.

## Zero orphans (as built, stage 2)
In the comp, each once: broll-ea4-thumb-cover.png (frame 0), broll-ea4-hook-bear.png (B1), broll-ea4-climax-drop.png (B4),
broll-ea4-ovl-rug.png (overlay, converted in place to alpha-from-luminance and cropped to its bbox 1135x1199; the original is
kept in `_qa/build/broll-ea4-ovl-rug.orig.png`), logo-ea4-kaspa.png (KaspaCard), logo-ea4-lab.png (LabCard), the 6 SFX files.
Retired FAILED images (moved out of render-assets, NOT referenced): `_qa/rejected/broll-ea4-thumb.rejected-final.png`,
`broll-ea4-kaspa-altseason.rejected-final.png`, `broll-ea4-lab-350x.rejected-final.png`. Never regenerated by the builder.
The worklist `broll-images.json` is left as the stage-1 generation record.
