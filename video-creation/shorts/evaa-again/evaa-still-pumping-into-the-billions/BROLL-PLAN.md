# BROLL-PLAN: evaa-again clip 1 `evaa-still-pumping-into-the-billions` (full)

> **STAGE 2 (BUILD, 2026-11-30) - what was built.** Composition `EvaaAgainStillPumping` (remotion/src/EvaaAgainStillPumping.tsx
> + constants-evaa-again-evaa-still-pumping-into-the-billions.ts + captionsEvaaAgainStillPumping.ts), 883 f @30 = 29.433 s,
> seam measured 854 (8/8 frames). **No remaps**: visual-qa round 2 passed all 6 images and the builder's persona check agrees
> (the EVAA marks, the TON logo and the Lamborghini badge were all requested; no faces, no unrequested logos). Coverage
> 2.60 + 2.90 + 1.70 + 2.173 = 9.37 s = **31.8 %** b-roll / 68.2 % base, 2 full-screens. Timing changes vs stage 1, all
> driven by measurement (Whisper's word times are late here; the real onsets come from the control's RMS + a medium.en
> decode): B2 in 8.30, K1 11.36, K2 16.40, K3 25.90-27.26, B4 HARD at 27.26; captions retime "and" 2.38 -> 2.98 and
> "140" 11.72 -> 11.42. The SFX table below is superseded by the constants file (final cue list + the masking notes).

Stage 1 (PLAN) written 2026-11-30 by remotion-builder. `image-gen` generates the images from
`broll-images.json`, `visual-qa` checks them, and stage 2 builds from them.

- Spine: `shorts/evaa-again/render-assets/evaa-still-pumping-into-the-billions.mp4` (the GOP-staged copy of
  `-final.mp4`), 1080x1920, 25 fps, video 731 frames = 29.24 s (container/audio 29.44 s).
- Public dir: `video-creation/shorts/evaa-again/render-assets` · batch image code: **`eag1`** (evaa-again
  clip 1). Every file below is `broll-eag1-*.png`, a name no other clip uses.
- Scoped directives (`clip_directives.py --batch evaa-again --clip 1`): **none (0 of 0)**, so the full
  coverage budget applies. No coverage exemption.
- Accent: EVAA electric indigo + white for the brand beats; captions in the house style with yellow on
  the numbers (140 million, 2.9 million, billions, 10, 20x), green on "pumping", red on "dumping".
- **Same-coin sibling:** clip 3 `evaa-8-dollars-lab-kept-going` is also EVAA. Per the no-duplicate rule
  this clip owns these concepts: EVAA coin surfing a green wave (cover), EVAA rocket launching out of a
  red wasteland (hook), EVAA reservoir feeding the TON network, EVAA express elevator above the clouds,
  EVAA-wrapped Lamborghini, glowing avocado overlay. Stage 2: diff against clip 3's `broll-images.json`
  and flag any near-duplicate composition.

## Base content zone (measured from frames of the spine itself)
Seam between the content zone and the webcam is at about **y 855** (from frame crops; measure it in stage 2).

| t (s) | content zone (upper part) |
|---|---|
| 0.00-6.70 | CoinMarketCap **EVAA Protocol** page, **1W** chart: a flat week, then a huge green spike at the right edge to 7.6. On-message: that spike is the "we are still pumping" the hook is about. |
| **6.72-6.84** | **A 3-frame flash of an Arnold Schwarzenegger photo** filling the content zone (a stream meme at the seg-0 join, spine frames ~168-170). A real person's face, so it must never show: **B1 covers it** with margin (4.60-7.20). |
| 6.84-~19.0 | Same page, **1M** chart (1.1 to 7.8). Stream chat popup "pick out you lambos lol" sits at the lower left of the zone from ~6.84. At **~11.2-13.5** Mike **highlights the market cap "$140.62M"** (tooltip $140,626,071.24): this is the RECEIPT for "140 million market cap", so it stays BASE. |
| ~19.0-23.4 | **1Y** chart (long flat red base, spike at the end). |
| ~23.5-29.44 | **All** chart (the launch spike, a year of red base, the new spike to 7.9) for "this thing goes into the billions". |

## Transcript notes for the stage-2 caption build
- STT garble: "Ava" (7.68-8.10) -> **EVAA** (token "evaa"; the montserrat preset is lowercase, so only the
  token matters). "ton" (10.66-10.80) stays "ton" on screen (casing is invisible).
- "2" + ".9" (18.16-18.96) -> merge to **"2.9"**; "10, 20 X" (26.12-26.94) -> "10, 20x".
- The word stream has no unexplained gap (largest 0.46 s at 14.00-14.46 and 25.66-26.12, both real pauses).
  "and" runs 2.38-3.74 (1.36 s): a drawn-out "and", check it by ear before grouping. Seg 0 (0-7.1) has a
  faint intro-music bed under the VO (clip plan note), so whisper-verify that stretch on the mix.

## Reference gate (run LIVE: `ls schedule-tweets/images/reference/`, 2026-11-30, 51 entries)
| project | bucket | action |
|---|---|---|
| **EVAA** (said "Ava" by the STT) | lesser-known WITH a reference on disk: **`evaa.png`** (white stacked letter E of three slanted parallelogram bars on an electric indigo-blue square) | EVERY EVAA beat is generated WITH the ref attached: T, B1, B2, B3, B4. No "EVAA" lettering in any image (the stacked-E mark IS the brand; the name is code-drawn). |
| **TON network / Toncoin** | WELL-KNOWN brand (named in the skill's bucket list), and a reference IS on disk: **`toncoin-ton.png`** (white split downward triangle on a bright sky-blue circle) | named explicitly in B2's prompt AND the ref attached (B2 carries both refs, EVAA first). |
| **Lambo** (Lamborghini) | WELL-KNOWN non-crypto brand | named explicitly in B4's prompt; no ref needed. Its own badge is allowed. |
| "the market" | generic, no project | code badge K0, no logo |
| Arnold Schwarzenegger photo | in the BASE screen share, not ours | covered by B1 (see above); never generated |

## Budget
Image beats: B1 2.60 + B2 2.40 + B3 1.70 + B4 2.14 = **8.84 s of 29.44 s = 30.0 % b-roll, 70.0 % base**
(band 25-35 / 65-75). Full-screens: **2** (hook 4.60, climax 27.30; firm cap 3), 20 s apart, so no
base-flash risk. On top of the base: 1 small alpha overlay (O1) and 4 code badges (K0-K3), which are not
zone coverage. Plus the frame-0 cover. **Images to generate: 6** (4 beats + 1 overlay source + 1 cover).
Something changes on screen every ~1-2.5 s: the longest stretches with no new layer are 19.70-22.20
(the chart flips 1M to 1Y at ~19.0 inside it) and 23.90-26.10 (the All chart arrives at ~23.5).

## Beats (times = seconds on the final spine)
| # | t in-out (s) | spoken line | mode | visual | file (render-assets/) | ref |
|---|---|---|---|---|---|---|
| T | frame 0 only | (cover) | thumb | Giant glossy EVAA coin surfing up a curling neon-green wave out of a stormy sea of crumbling red candles; clean dark top third for the CODE-DRAWN title (e.g. "MARKET DUMPS. EVAA PUMPS." + yellow "$140M TO BILLIONS?") | `broll-eag1-thumb.png` | evaa.png |
| base | 0.04-0.90 | "But the market" | base | Mike on cam + the 1W EVAA chart (base from frame 1, rule 5) | - | - |
| K0 | 0.90-2.60 | "is dumping again" | code badge | RED pill "THE MARKET: DUMPING" with a down triangle, lower left of the zone (over the CMC AI row, NOT over the green spike, so it can't read as EVAA dumping) | code | - |
| base | 2.60-4.60 | "and nonetheless," | base | the 1W chart's green spike shows right on "nonetheless": the real contrast | - | - |
| B1 | 4.60-7.20 | "we are still pumping, right?" | **FULL (hook)** | Indigo EVAA rocket blasting off a launch pad in a scorched wasteland of toppled red candles, neon-green exhaust cutting up through the storm into a clear starry sky. **Covers the Arnold flash at 6.72-6.84.** | `broll-eag1-hook-launch.png` | evaa.png |
| base | 7.20-8.30 | "This is EVAA." | base | the CMC "EVAA Protocol" page (names the coin on screen) | - | - |
| B2 | 8.30-11.20 (stage 2: in at 8.30, the pause after "evaa.") | "liquidity provider for the TON network" | content | Huge glowing indigo reservoir tower stamped with the EVAA mark pouring rivers of liquid blue light into a floating network of platforms, a giant Toncoin coin at the hub lighting up | `broll-eag1-ton-liquidity.png` | evaa.png + toncoin-ton.png |
| base | 11.20-14.40 | "140 million market cap, man." | base (+ K1) | THE RECEIPT: he highlights "$140.62M". Never covered. | - | - |
| K1 | 11.36-13.70 (stage 2: "140" really starts at 11.42) | "140 million market cap" | code badge | YELLOW stamp "$140M MARKET CAP", right of centre over the CMC AI / markets rows (x 415-805, y ~488-700), never over the highlighted number (x 60-165, y ~185-200) and above the caption band | code | - |
| O1 | 14.40-16.20 | "Holy guacamole, man." | alpha overlay (300 px wide at x 215, y 118, over the flat LEFT part of the 1M chart, not the spike) | glowing neon-green cartoon avocado half with a golden pit and a shocked face, sparkles, on pure black -> stage 2 converted it IN PLACE (alpha-from-luminance with the body kept opaque, cropped to its bbox; sibling clip 4 precedent, so the filename and the worklist's skip-existing stay valid; original kept at `_qa/build/broll-eag1-guac-glow.orig.png`) | `broll-eag1-guac-glow.png` | - |
| K2 | 16.40-19.70 | "We had it as low as 2.9 million market cap." | code badge (on base) | GREEN card (stage 2: teal reads as Kaspa in an EVAA clip) "WE HAD IT AT $2.9M" (sub "MARKET CAP"), lower left of the zone, clear of the chat popup and the caption band | code | - |
| base | 19.70-22.20 | "I think this is going to go into the billions." | base | the chart flips to 1Y (~19.0): he is presenting it | - | - |
| B3 | 22.20-23.90 | "I think it's going to go into the billions." | content | Indigo glass express elevator with the EVAA mark on its door shooting up the outside of a gold-and-glass supertall tower far above the clouds, sunrise on the curve of the earth | `broll-eag1-billions-elevator.png` | evaa.png |
| base | 23.90-26.10 | "This thing goes into the billions." | base | the All chart arrives (~23.5): the year of red base and the new spike. Deliberate base. | - | - |
| K3 | 25.90-27.26 | "10, 20x from here." | code stamp | big YELLOW "10-20X FROM HERE" punch-in over the chart body; cut (no fade) on B4's hard in | code | - |
| B4 | 27.26-29.433 (end), HARD in | "This is definitely like Lambo territory." | **FULL (climax)** | Lamborghini wrapped in glossy EVAA indigo with the white stacked-E decal on the hood, scissor doors up, on a neon rooftop helipad, gold coins raining, gold and green fireworks | `broll-eag1-lambo.png` | evaa.png |

Collision notes for stage 2: nothing starts under the frame-0 cover (K0 at 0.90). Every badge/overlay sits
only on base and none overlaps another in time (K0 2.60 < B1 4.60; K1 13.70 < O1 14.40; O1 16.20 < K2 16.60;
K3 27.20 < B4 27.30). Badges stay above the caption band at the seam (~y 855). B4 runs past the last frame
(no fade-out at the end).

## SFX (FINAL, stage 2; 10 events, `t` = crest - attack, crests in real pauses; masking batch in `_qa/whisper/results-sfx.json`)
| t (s) | cue | vol / dur | why |
|---|---|---|---|
| 0.033 | `transition_rapid_whoosh-tight.wav` | 0.06 / 0.42 | cover -> base cut (gain halved: it took "But" in 1 of 2 windows; now ~-42 dB under it) |
| 0.50 | `kinetic-text/fast-reverse-1.wav` | 0.10 / 0.55 | K0 pill in (0.90) |
| 4.01 | `Cinematic Whoosh 06.wav` | 0.22 / 1.00 | hook full-screen B1 in, crest 4.60 in the real 4.55-4.74 pause |
| 8.12 | `transition_rapid_whoosh-tight.wav` | 0.12 / 0.42 | B2 TON cutaway in (8.30) |
| 11.18 | `DING-093.wav` | 0.12 / 0.24 | $140M stamp; crest in the 11.32-11.39 pause, silent by "140" (11.42). At 11.35/0.40 it read "under the 40" |
| 13.84 | `kinetic-text/cartoon-accent.mp3` | 0.15 / 0.75 | avocado pop (14.40) |
| 16.29 | `Impacts/card-impact-hit01-3-short.wav` | 0.16 / 0.55 | $2.9M card (16.40) |
| 21.86 | `kinetic-text/whoosh-4.mp3` | 0.14 / 0.50 | B3 elevator in (22.20), real pause 21.89-22.20 |
| 25.78 | `Cash Register-ching.wav` | 0.14 / 0.42 | "10-20X" stamp (25.90) |
| 27.08 | `Impacts/Kick_Impact_01-short.wav` | 0.18 / 0.25 | climax B4 hard cut 27.26; tail cut so "This is" survives (at 27.11/0.50 it read "from here is") |

## Zero orphans
6 generated files, each used exactly once: T (frame 0), B1, B2, B3, B4 (full/zone) and O1 (the alpha overlay,
converted in place). K0-K3 are code-drawn. Every base row is intentional.
