# BROLL-PLAN: evaa-ath clip 4 `kaspa-no-binance-in-a-bear-market` (full, spine 45.58 s @25 fps; comp 30 fps x 1367 frames = 45.567 s, render_short.py renders at 30)

## STAGE 2 (BUILD, 2026-11-30): remaps + retimes of record (this section wins over the stage-1 rows below)
visual-qa round 2 (`broll-visual-qa.md`) ended **FAIL on ONE image**, `broll-eath4-hook-x-brawl.png` (B1): unrequested Nike-style
swooshes on two sneakers + the X logo too high. Not regenerated: the file was moved out of `render-assets/` to
`_qa/rejected/broll-eath4-hook-x-brawl.rejected-final.png` (`_qa/build/prep_assets.py`), and the beat is now CODE-DRAWN, same role:

| beat | failed image (reason) | remap (composition `EvaaAthKaspaNoBinance`) |
|---|---|---|
| **B1** 2.40-5.45 FULL (hook) | `broll-eath4-hook-x-brawl.png` (sneaker swooshes = an unrequested real brand mark; X logo tips at 5 % height) | **`XBrawl`** code full-screen, HARD in/out: storm-purple sky with lightning, the real X mark (official path, drawn in code) slams on "X" (2.42) at y 150-320, the REAL Kaspa coin (`logo-eath4-kaspa.png` = `reference/kaspa-logo.png`) pops on "Kaspa" (2.92) at y ~300-930, then below the caption band a dust cloud of comic reply bubbles (grawlix only, no words put in anyone's mouth) + yellow bursts piles in from "I get so many people" (3.54), and a reply counter races up and lands **999+ REPLIES** on "fronting" (4.32). |

**"fighting" is NOT confirmed:** both medium.en decodes of the spine hear "I get so many people **fronting** on it" (`_qa/whisper/words-results.json`),
so the caption says "fronting" and nothing on screen claims a fight (the planned FIGHTING stamp became the neutral reply counter). In `needs_review`.
Other word findings (same batch, all in `_qa/whisper/make_verified.py`): "it **still** doesn't have Binance" (the word JSON omitted "still"; K1 types the
full line), "who the hell **would** launch" (not "will"), "you know," before "everybody" (25.36, omitted by the JSON), "a formal" = FOMO (no article),
"this Casper" = "lists Kaspa". The 19.02-20.42 murmur decodes to nothing in either pass (no words, B3 covers it; the caption "bear market?" holds).

**Retimes (all MEASURED on the spine RMS, `_qa/build/rms.py`):** B1 in 2.50 -> **2.40** (X is spoken 2.42-2.56, not 2.56); B3 17.54 -> **17.50**, out 20.36 ->
**20.46**; B4 28.00 -> **27.66** ("wow" 27.70); B4 -> B5 hard cut 31.32 -> **31.10** ("tops. | And" dip); B5 out 34.10 -> **34.24**; B6 42.45 -> **42.36**.
Code cards as built: K1 7.14-10.80 (types 8.96-10.30) · **K1b (new)** 12.82-14.12 icy chip "AT A TIME LIKE THIS?" (breaks the 3.4 s bare hold
10.86-14.26 into <= 2 s) · K2 14.26-17.10 (FAIR LAUNCH 14.86) · K3 21.30-23.82 · K4 FOMO 24.86-26.30 · K5 35.22-38.36 (click 35.50, push 37.50) ·
O1 card 38.40-40.62 ("IN A BEAR MARKET?" on "bear" 40.14). O1 converted to true alpha IN PLACE (bbox 963x1224; RGB original in `_qa/build/`).

**Coverage (stage 2):** B1 (code full) 3.05 + B3 2.96 + B4 3.44 + B5 3.14 + B6 3.207 = **15.80 s of 45.567 s = 34.7 %** covered, 65.3 % base (band
25-35 / 65-75). Full-screens 3 (hook B1 code, transition B3, climax B6), never adjacent (12.05 s and 21.9 s apart). Longest stretch with nothing
changing on screen: 2.37 s (the base-first open 0.033-2.40); the other bare base holds are 5.45-7.14 (1.69 s), 10.80-12.82 (2.02 s),
26.30-27.66 (1.36 s), 40.62-42.36 (1.74 s).
**Zero orphans (as built):** `render-assets/` holds 6 `broll-eath4-*` files (thumb, bear-frozen-binance, fomo-tops, binance-lists-kaspa,
ovl-frozen-rocket, climax-blastoff) + `logo-eath4-kaspa.png`, each referenced by the comp exactly once (the thumb at frame 0 only); every comp ref
exists on disk; the failed B1 file is out of `render-assets/`. The worklist `broll-images.json` is left as the image step's record (7 entries).

Spine: `kaspa-no-binance-in-a-bear-market-final.mp4` (staged as `render-assets/kaspa-no-binance-in-a-bear-market.mp4`, 1080x1920, 45.582 s, same duration verified).
Public dir `shorts/evaa-ath/render-assets` · image code `eath4` (checked: no file or reference anywhere uses it) · accent Kaspa TEAL (#00e5ff),
Binance GOLD only on the Binance beats, GREEN for the rally, cold blue for the bear market.
Times are SPINE seconds = comp seconds (`LivestreamShort` plays the base from 0 under a one-frame thumb).
Scoped directives for clip 4 (`clip_directives.py --batch evaa-ath --clip 4`): **none (0 of 0)**, so the full coverage budget applies, no exemption.
Title (clip-plan): "Kaspa Doesn't Have Binance? It'd Be Strange if a Fair Launch Got Listed in a Bear Market"

## Spoken lines (clip `whisper-words.json`, STT fixes applied in brackets)
| spine s | line |
|---|---|
| 0.00-5.36 | "I keep making these posts on [X] about [Kaspa] and I get so many people [fighting] on it, man." |
| 6.22-10.58 | "Just somebody today says something like, it doesn't have Binance." |
| 10.90-19.02 | "It would be strange to me if it did get Binance at a time like this, because proof of work fair launch wouldn't get listed on exchanges, nonetheless Binance, in a bear market?" |
| 20.42-25.24 | "They would do it when it's pumping so they can make tons of money. They build on [FOMO]." |
| 25.72-31.08 | "Everybody is getting into crypto like, wow, it's the hottest thing. I'm going to be rich. Let me buy the tops." |
| 31.32-38.40 | "And then Binance, Binance comes in, [lists Kaspa]. I'm like, oh my God, let me buy [Kaspa] right away. Let me push the price up." |
| 38.58-42.10 | "Who the hell will launch in a bear market? You got to launch into a rally." |
| 42.64-45.42 | "So just blast off. Just start ripping." |

Caption fixes for stage 2 (verify each against the clip's own words, clip-plan `stt_caption_fixes`): "Axe" (2.56) -> "X"; "Casper" (2.94, 33.22, 35.80) -> "Kaspa";
"fronting" (4.48) -> confirm by ear (clip-plan: likely "fighting"); "nonetheless. Binance in a bear market?" (16.94-19.02) -> "nonetheless Binance, in a bear market?";
"build on a formal" (24.26-25.24) -> "build on FOMO" (a TOKEN fix: "a formal" -> "FOMO"); "comes in this Casper" (32.46-33.82) -> "comes in, lists Kaspa";
"Who the hell will launch" (38.58) and "So just blast off / Just start ripping" (42.64-45.42): caption as spoken (clip-plan says confirm by ear).
Word-stream gaps (> 0.4 s): 5.36-6.22, 8.56-9.16, 42.10-42.64 are pauses (RMS -32..-42 dB, the 6.0-6.2 rise is the onset of "Just", which Whisper stamped at zero length).
**19.02-20.42 (1.40 s): a low murmur at 19.0-19.8 (-30..-40 dB vs ~-15 dB speech), no word in the JSON.** Stage 2: listen/whisper that window; if it is a word, patch
`whisper-words-verified.json`. B3 (full-screen) covers it either way, so no caption hole shows.

## Base video, measured (contact sheet every 3 s + full frames at 6 / 21 / 40 s in `_qa/plan/`)
| spine s | content zone (0..seam) | face zone |
|---|---|---|
| 0.00-45.58 | ONE static page the whole clip: **KaspaRocket "How the AMM Works"** (dark page of explanatory text: The Liquidity Pool / Buying = Price Goes Up / Selling = Price Goes Down / Always Ready to Trade) with a chat-overlay strip at the bottom ("it is a feature on Rocket making locking easy"). Kaspa-adjacent but unrelated to the words, low value | Mike on cam, blue wall, shifts in frame and leans right from ~15 s |

Seam (screen-share / webcam divider): **854 px** (row scan at 6 / 21 / 40 s: 854, 853, 853; stage 2 passes `seam` to `BrollLayer`).
No black frames, no stream inserts, no real-person face in the base to cover.
The page is off-message, which is NOT a licence to blanket it (contract row 4): the base stays the default state, and the base stretches carry
small CODE-DRAWN graphics (K1-K5) in the LOWER part of the content zone (over the page body text, roughly y 470-780) so something changes every 1-3 s
without counting as coverage. All graphics stay above the caption band at the seam.

## Reference gate (checked LIVE `schedule-tweets/images/reference/`, 2026-11-30)
| named project / brand | bucket | action |
|---|---|---|
| **Kaspa** (spoken 2.94, 33.22, 35.80; STT "Casper") | WELL-KNOWN, and ref **`kaspa-logo.png` IS on disk** (thick black coin, glowing greenish-cyan mirrored K mark: upright bar on the right, arms pointing left) | every Kaspa beat (T, B1, B5, B6) is named explicitly AND generated WITH the ref |
| **Binance** (spoken 10.12, 12.44, 17.60, 31.54, 32.02) | WELL-KNOWN (contract 2a lists Binance by name); no ref on disk, none needed | named explicitly ("the real Binance logo: the golden-yellow diamond mark"), mark only, no wordmark (T, B3, B5) |
| **X** (the platform, spoken 2.56, STT "Axe") | WELL-KNOWN | named explicitly in B1 ("the X logo, formerly Twitter") |
| CodeMonkey Mike mascot (`mike-profile-logo.jpg`) | on disk, not needed | the cover is the Kaspa coin, not the mascot (the clip is about Kaspa) |
| "everybody getting into crypto", the FOMO crowd | generic by design | faceless silhouettes, one BLANK coin (B4) |
| KaspaRocket (on screen only, not spoken) | lesser-known, not this clip's topic | not featured: the base shows it as filmed |
| Sibling overlap | no other clip in `evaa-ath` is about Kaspa or Binance (clips 1/2/3/6/7 EVAA + LAB, clip 5 Pengu) | every image is new and used once; file names carry `eath4` |

**Tone guard (clip-plan review callout):** the line "they would do it when it's pumping so they can make tons of money" is about how exchanges time a
listing, and Mike's reviewer must confirm it is not read as trashing Binance. So the pictures never make Binance a villain: frozen for the winter (B3),
a grand gate opening on listing day (B5), a sunrise on the horizon (T). The money line itself (20.42-23.82) stays on Mike's face with only a neutral
"WHEN IT'S PUMPING" chip, no money or greed imagery. B5 shows Mike's HYPOTHETICAL ("and then Binance comes in, lists Kaspa"): stage 2 lists it in
`needs_review` so Mike confirms the picture does not read as a real listing announcement.

## Beats
| # | spine in-out (s) | spoken line | mode | visual | file | ref |
|---|---|---|---|---|---|---|
| T | frame 0 | (cover) | thumb | The Kaspa coin upright on a frosty launch pad in a snowy bear-market night, its teal glow melting a ring in the snow; the golden Binance mark glowing on the horizon behind it like a sun about to rise. Top 45% empty sky for the CODE-DRAWN title (e.g. "KASPA HAS NO BINANCE?" + yellow chip "WAIT FOR THE RALLY") | broll-eath4-thumb.png | kaspa-logo.png |
| base | 0.033-2.50 | "I keep making these posts on" | **BASE** (base-first open, rule 5) | Mike on cam + the KaspaRocket page | - | - |
| B1 | ~~2.50~~ 2.40-5.45 | "X about Kaspa and I get so many people fronting on it, man." | **FULL (hook), CODE, stage-2 remap (`XBrawl`, see STAGE 2)** | a comic social-media brawl: a dust cloud of faceless silhouettes with flying fists, keyboards and phones; the Kaspa coin hovering above it all, calm and glowing; the X logo shining in the storm sky like a bat-signal | broll-eath4-hook-x-brawl.png | kaspa-logo.png |
| base | 5.45-17.54 | "Just somebody today says something like, it doesn't have Binance. It would be strange to me if it did get Binance at a time like this, because proof of work fair launch wouldn't get listed on exchanges," | **BASE** | code card **K1** 7.12-10.86: an anonymous reply bubble (grey avatar, no handle) pops on "says" with typing dots, its text **"it doesn't have Binance."** types in on "it" (9.16), out before "It would" (10.90). 10.86-14.26 stays bare on purpose: Mike's retort on his face. Code chip **K2** 14.26-17.00: **"PROOF OF WORK · FAIR LAUNCH"** (teal type, Kaspa K glyph drawn in code, NOT the ref image) | - | - |
| B3 | 17.54-20.36 | "nonetheless Binance, in a bear market?" (+ the 1.4 s beat after it) | **FULL (major transition: the core argument)** | deep bear-market winter: a colossal grizzly asleep in a snowy cave mouth, nightcap on, hugging a pile of cracked red candles; above it a huge golden Binance mark frozen inside a block of ice, icicles hanging, switched off for the winter | broll-eath4-bear-frozen-binance.png | - (Binance named) |
| base | 20.36-28.00 | "They would do it when it's pumping so they can make tons of money. They build on FOMO. Everybody is getting into crypto like," | **BASE** (the money line stays on Mike's face) | code chip **K3** 21.28-23.85: green up-candle + **"WHEN IT'S PUMPING"** (on "when"); code stamp **K4** 24.90-26.30: **"FOMO"** (yellow, punch-in on the word "FOMO", 24.98) | - | - |
| B4 | 28.00-31.32 | "wow, it's the hottest thing. I'm going to be rich. Let me buy the tops." | content | a neon-green candle mountain rising to one needle summit, a frenzied stampede of faceless glowing silhouettes clawing up it, all reaching for ONE blank golden coin balanced on the very tip, fireworks: buying the top | broll-eath4-fomo-tops.png | - (generic, blank coin) |
| B5 | 31.32-34.10 | "And then Binance, Binance comes in, lists Kaspa. I'm like," | content (HARD-CUT from B4: adjacent, `BrollLayer` cuts on the same frame) | listing day: a colossal golden gate with the Binance mark on its arch swings open, blinding gold light; the Kaspa coin rolls through onto a spotlit stage, gold and teal confetti, a green candle chart erupting behind | broll-eath4-binance-lists-kaspa.png | kaspa-logo.png |
| base | 34.10-42.45 | "oh my God, let me buy Kaspa right away. Let me push the price up. Who the hell will launch in a bear market? You got to launch into a rally." | **BASE** (Mike acts out the mock buyer) | code card **K5** 35.20-38.40: a green **"BUY KASPA"** button, a code cursor clicks it on "buy" (35.58), a green arrow shoots up on "push" (37.58). Alpha overlay **O1** 38.62-40.66: a little rocket frozen solid inside a glowing ice block, on "Who the hell will launch in a bear market?" (lower content band, centred). 40.66-42.45 bare: "You got to launch into a rally" on his face | broll-eath4-ovl-frozen-rocket.png (O1 only; generated on black, builder converts to alpha-from-luminance) | - |
| B6 | 42.45-45.567 | "So just blast off. Just start ripping." | **FULL (climax)**, holds to the last frame | the Kaspa coin blasting straight up like a rocket on a roaring teal-and-green flame through a rally sky of skyscraper-tall green candles, a shockwave ring, a cheering faceless crowd at the bottom | broll-eath4-climax-blastoff.png | kaspa-logo.png |

Story line of the pictures: the coin waits on a frozen pad (T) -> gets fought over on X (B1) -> Binance is frozen for the winter (B3) -> the crowd buys
the top (B4) -> listing day (B5) -> launching in a bear market goes nowhere (O1) -> launch into the rally and it rips (B6).

Thumbnail: frame 0 ONLY. If `broll-eath4-thumb.png` ends visual-qa FAILED, stage 2 remaps the cover to B6 (or B1) cover-cropped with the code title
(rule 5: a strong full-screen moment of the clip duplicated to the front). Every other image is used once.

## Budget
Generated b-roll on screen: B1 2.95 + B3 2.82 + B4 3.32 + B5 2.78 + B6 3.117 = **14.99 s / 45.567 s = 32.9% b-roll, 67.1% base** (band 25-35 / 65-75).
The alpha overlay O1 (2.04 s) and the code cards K1-K5 are small graphics over the base, not zone coverage (they never blanket the page).
**Full-screens: 3** (hook B1, transition B3, climax B6) = the firm cap; each 2.8-3.1 s, so Mike's face is never hidden past ~3 s.
Content-zone cutaways: 2 (B4 FOMO, B5 listing), butted into one hard-cut pair on the mock-quote run.
Images to generate: **7** (5 beats + 1 overlay source + 1 cover). Code-drawn, not generated: K1-K5 and the thumbnail title.
Change points (something changes on screen): 0.033, 2.50, 5.45, 7.12, 9.16, 10.86, 14.26, 17.00, 17.54, 20.36, 21.28, 23.85, 24.90, 26.30, 28.00, 31.32,
34.10, 35.20, 37.58, 38.40, 38.62, 40.66, 42.45. Longest hold: 10.86-14.26 (3.4 s, deliberate: the retort on his face); every other gap <= 3.32 s.
Full-screen to full-screen: B1 -> B3 is 12.1 s apart, B3 -> B6 22.1 s apart (no base flash). B4 -> B5 butt at 31.32 (hard cut, no base flash).
Overlay separation: nothing under the frame-0 thumb (first graphic K1 at 7.12); no card/overlay inside a b-roll window (K2 out 17.00 < B3 17.54;
K4 out 26.30 < B4 28.00; K5 in 35.20 > B5 out 34.10; O1 out 40.66 < B6 42.45); no two graphics share a time window
(7.12-10.86 · 14.26-17.00 · 21.28-23.85 · 24.90-26.30 · 35.20-38.40 · 38.62-40.66); all of them sit in the lower content band, above the seam.

## Image format notes (from the evaa-again visual-qa fails, 2026-11-30)
- Content beats (B4, B5) are prompted **Landscape 5:4** with the subject at the centre and the important parts inside the central 70% (outer 15% = background only):
  the comp cover-crops them into 1080x854 and Ken-Burns-zooms 1.07, which sliced the top off two square images in `evaa-again` clip 4.
- Full-screens (B1, B3, B6) keep their key subject out of the caption band at the seam (~40-50% height) and out of the outer 10% left/right (a 2:3
  output is cover-cropped to 9:16, ~8% off each side).
- The cover (T) keeps the top 45% empty for the code-drawn title; the coin's top edge below 52%.

## SFX (PLAN, stage 2 finalizes: `t` = crest - `attack_sec` from `assets/sfx/library.json`, one masking batch per contract row 7a)
| crest s | cue | why |
|---|---|---|
| 0.033 | transition_rapid_whoosh-tight.wav | thumbnail cut |
| 2.50 | transition_rapid_whoosh-tight.wav (or Impacts/Kick_Impact_01-tight.wav) | hook full-screen cut (lands in "on X": check it does not take "X") |
| 9.16 | Impacts/Kick_Impact_01-short.wav (low gain) | the FUD line lands in the reply card |
| 14.26 | accents/accent-timpani-clicker-01-a.wav | "PROOF OF WORK · FAIR LAUNCH" chip |
| 17.54 | Impacts/Impact_Hit_01-2-short.wav | Binance in a bear market (full-screen) |
| 24.98 | Punch 1.mp3 | "FOMO" stamp |
| 28.00 | transition_rapid_whoosh-tight.wav | B4 cutaway |
| 31.32 | Impacts/DSGNImpt-single_impact_sound_-Elevenlabs.mp3 | listing-day reveal (B5) |
| 35.58 | Cash Register-ching.wav | the "BUY KASPA" click |
| 38.62 | ding/sudden-shock-tight.wav | the frozen rocket |
| 41.45-42.45 | risers/Tension_Rise_Logo_Reveal_3-1s.wav | builds into the climax |
| 42.45 | Impacts/Impact_Hit_01-2.wav (tail runs out with the clip) | climax: blast off |

## Zero orphans (stage 2 reconciles)
Every beat above has exactly one asset; the 7 generated files are each referenced once; K1-K5 + the title are code; the worklist
`broll-images.json` lists exactly the 7 generated files and nothing else.

## SFX (built, stage 2: `SFX_EATH4` in `constants-evaa-ath-kaspa-no-binance-in-a-bear-market.ts`, 12 cues)
`t` = crest - attack_sec. The ONE offline SFX-masking batch (`_qa/whisper/sfx_mask.py`, 25 staggered windows, mix vs the encode-matched
48 kHz AAC control, medium.en CPU) found six real maskers; all were fixed by TIMING (or deleted), then the audio alone was re-rendered
(`render_short.py audio`, zero video frames) and the caption verify on the final render read every one of those words back:
| crest s | cue | as built |
|---|---|---|
| 0.18 | transition_rapid_whoosh-tight | cover cut; vol 0.07, dur 0.24 (gentler: the first syllable sat under it) |
| 2.38 | transition_rapid_whoosh-tight | XBrawl in; dur 0.22, tail ends 2.42 before "X" |
| 7.12 | kinetic-text/knock-pop | K1 reply card pops (SAME x2) |
| 8.92 | Impacts/Kick_Impact_01-short | the FUD line lands (SAME x2) |
| 14.20 | accents/accent-timpani-clicker-01-a | K2; was crest 14.26 on "proof" ("if it worked" vs "proof of work"); moved into the silence, ring cut at 14.33 |
| 17.50 | Impacts/Impact_Hit_01-2-short | B3 bear market (SAME) |
| 24.88 | Punch 1 | FOMO stamp; attack ramp moved off "on" |
| 27.64 | transition_rapid_whoosh-tight | B4 in (SAME) |
| 31.10 | Impacts/DSGNImpt | B5 listing day; was masking "And then" in both windows; cut to 0.16 s, gain 0.18 -> 0.14 |
| 35.42 | kinetic-text/knock-pop (dry click) | K5 click; REPLACED the Cash Register ching, which turned "buy" into "find" in both windows |
| ~~38.40~~ | ~~ding/sudden-shock-tight~~ | O1 stinger DELETED: both windows lost "Who the hell" under it; decoration, not a payoff |
| 42.34 | risers/Tension_Rise_Logo_Reveal_3-tail04 | REPLACED the 1 s riser, which turned "rally" into "rivalry"; now inside the silence after "rally." |
| 42.36 | Boom - Big Reveal-short | CLIMAX; full gain, cut to 0.26 s so it ends before "So" (42.58) |
Final mix: -21.1 LUFS integrated, peak -1.4 dBFS, LRA 10.9 LU.
