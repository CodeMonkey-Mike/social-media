# BROLL-PLAN: evaa-ath clip 7 `evaa-run-two-weeks-old-keep-a-moon-bag-impact` (impact)

Stage 1 (PLAN) authored 2026-11-30 by remotion-builder. The images are generated from `broll-images.json`
by the batch graph, checked by `visual-qa`, then built in stage 2. Stage 2 adds a "remaps of record" section
right here when it builds (that section wins over the stage-1 rows below).

- Title: "We Did a 353x on LAB. I Kept a Moon Bag, a Lot of My Members Did Not"
- Spine: `shorts/evaa-ath/render-assets/evaa-run-two-weeks-old-keep-a-moon-bag-impact.mp4` (GOP-staged copy of
  `-final.mp4`, probed 2026-11-30), 1080x1920, **25 fps, 501 frames = 20.04 s of video; audio 20.12 s**
  (44.1 kHz). The last word "started." ends at 20.02, inside the video. Stage 2 sets the comp length to cover
  the audio (20.12 s); the climax full-screen B3 holds to the comp's last frame, so the 0.08 s past the last
  video frame is covered by the image, never a frozen or black frame. One unbroken take (clip-plan seg
  521.10-547.62 of the stream, tightened + desilenced).
- Public dir: `video-creation/shorts/evaa-ath/render-assets` · batch image code: **`eat7`** (every file is
  `broll-eat7-*`; `ls shorts/*/render-assets/` 2026-11-30: no `broll-eat7` file exists in any batch; the
  siblings on disk use `eat1`, `eat2`, `eath3`, `eath4`).
- Scoped directives (`clip_directives.py --batch evaa-ath --clip 7`): **none (0 of 0)** -> the full coverage
  budget applies, no exemption.
- **Measured seam = 854** (row-gradient scan at t 0.5 / 7 / 14 / 19: the strongest step is at the 853/854
  boundary on all four, the same seam clip 2 measured on the same stream). The screen-share content zone is
  **1080 x 854**, the webcam is below. Pass `seam: 854` to `BrollLayer` in stage 2.
- Accent: LAB lime green (`#B5F23A`-ish, from `LAB.png`) for the LAB / run beats; gold for "353x" and the
  lesson's line 1; amber for the "85x / sold" pin (his own words, never framed red as a loss); white for the
  lesson's line 2.

## Base content zone (measured: 10 frames across the spine + a full-res crop at 7 s)
| t (s) | content zone (upper 854 px) |
|---|---|
| 0.00-20.04 | CoinMarketCap **EVAA Protocol** page, **1W** chart, static the whole clip: flat red line on the left (x ~200-600, y ~300-330), then the green climb up the right side to the "16.1" price tag (x ~600-790, y ~130-330), cursor tooltip parked on 11/28 (x ~395-600, y ~315-375), the "+443.53 % (1W)" header at the top left; below it the CMC AI row (y ~490-570) and the "EVAA Protocol Markets" exchange table (y ~590-854); the social column on the right (x > 830). |

It is not this clip's subject (the clip never says EVAA), but a green chart that is still climbing IS the
visual for "this is just the beginning", so the long base stretch 8.56-16.90 is kept deliberately, with the
two cards placed in the lower half of the zone (over the CMC AI row / the exchange table) so the climb stays
visible above them.

Face zone: webcam, Mike talking to camera the whole clip, no hand or prop moments (checked on 10 frames).

## Transcript notes for the stage-2 caption build
- STT fixes, checked against this clip's own words: "353X" (0.78-2.04) -> **353x**; "lab" (2.26-2.50) ->
  **LAB**; "85X" (4.56-5.32) -> **85x**.
- Words to check by ear (do not guess): **5.34-6.44 "but it's not we sold a lot"** (the clip plan hears "even
  myself, I sold a lot of them"; clip 2's builder heard "but it's time we sold a lot"). Persona: caption what he
  says, never as a confession it is not. **9.80-11.18 "So we learned that lesson, right?"** (clip 2's plan
  wrote "learned that last time"): verify by ear.
- Word gaps measured (RMS in 50 ms steps): **13.55-13.85 holds a -27 dB event** between "much." (ends 13.52)
  and "This" (14.00): a breath or a short word Whisper dropped ("right?"). Listen; patch
  `whisper-words-verified.json` only if it is a word. 16.86-17.12: speech energy starts at ~17.00, so "we're"
  likely begins ~17.00, not 17.12 (this sets the climax cut, see B3). 3.62-3.98 is -33 dB (a breath). The head
  0.00-0.05 is -56 dB and "We" rises from 0.05: no stinger bleed at the in-point.
- On-screen claims stay what he SAYS: "353x", "85x", "sold a lot", "keep a moon bag", "don't sell too much".
  No generated image carries any number or word.

## Reference gate (run LIVE: `ls schedule-tweets/images/reference/`, 2026-11-30, 51 entries)
| project / brand | named in the clip? | bucket | action |
|---|---|---|---|
| **LAB** | yes, "We did that 353x on LAB" (0.78-2.50) | lesser-known WITH reference on disk: **`LAB.png`** (lime-green round-bottom flask with a liquid swirl, three bubbles over the mouth, the "LAB" wordmark, dark pixel-art backdrop) | Every LAB image (T cover, B1 hook) is generated WITH the ref attached: the flask ICON only, never the wordmark. The flask-shape fixes from batch `evaa-again` (where visual-qa failed two flasks) are baked into B1's prompt verbatim: one straight neck + one closed rim, no hook / "?" shape, glass intact. Code card K1 uses the REAL mark keyed from `reference/LAB.png` (stage 2 crops/copies it to `render-assets/` as `logo-eat7-lab.png`, its own file, not clip 3's `logo-eath3-*`). |
| EVAA | NOT said in this clip (only on the base page) | `evaa.png` exists | no beat, no image: the base already shows the real EVAA page |
| moon bag, bear market, bull | concepts, no project | n/a | generic approved; no reference exists or is needed (no project mark drawn) |
| CoinMarketCap, Binance Alpha, Bitget, Gate, KuCoin, Aster | only on the base page, never said | n/a | shown by the base, nothing generated |

## Budget
Zone / full-screen beats with an image: **3** -> B1 1.72 (0.80-2.52) + B2 1.56 (7.00-8.56) + B3 3.22
(16.90-20.12) = **6.50 s of 20.12 s = 32.3 % b-roll, 67.7 % base** (band 25-35 / 65-75).
Full-screens: **2** (hook B1 0.80, climax B3 16.90; firm cap 3), 14.4 s apart: no base-flash risk.
Plus 1 small alpha overlay over the base (O1, not zone coverage), 2 code-drawn cards over the base (K1, K2,
not zone coverage) and the frame-0 cover.
**Images to generate: 5** (3 beats + 1 overlay source + 1 cover).
A visual change lands at least every ~2 s (0.04, 0.80, 2.52, 2.70, 4.56, 5.88, 6.46, 7.00, 8.56, 10.56, 11.24,
12.40, 13.80, 14.00, 15.95, 16.90). Longest stretch without a zone image: **8.56-16.90 (8.3 s)**, deliberate:
the face carries "a lot of my members did not / so we learned that lesson", then the lesson card and the
"just the beginning" sprout sit on the still-climbing chart. Longest stretch with NO graphic change at all:
8.56-10.56 (2.0 s, the face beat).

**Aspect choice (as proven in batch `evaa-again` and clip 2):** the content zone is 1080 x 854 (1.26:1); a 9:16
image cover-fitted into it shows only the middle ~50 % of its height, so the one CONTENT-zone image (B2) is
requested as **3:2 landscape**. The full-screen images (T, B1, B3) are 9:16 vertical. `BrollLayer` zooms 1.00 ->
1.07 over a beat (~3.5 % cropped off every edge by the end), so every prompt keeps its subject well inside the
frame.

## Beats (times = seconds on the final spine; frame = t x 25 on the spine, t x 30 in a 30 fps comp)
| # | t in-out (s) | spoken line | mode | visual | file (render-assets/) | Reference |
|---|---|---|---|---|---|---|
| T | frame 0 only | (cover) | thumb | A lone small faceless silhouette on the summit of a glowing lime-green chart mountain at night, hugging a bulging glowing sack with the flat LAB flask icon patch on it, while many small faceless silhouettes run back DOWN the slope with plain sacks; a huge full moon rising right behind the summit. Everything in the bottom 55 %; clean dark sky in the top 45 % for the CODE-DRAWN title (suggested: big gold "353x ON LAB" + white "I KEPT A MOON BAG" + small lime "A LOT OF MY MEMBERS DID NOT") | `broll-eat7-thumb.png` (9:16) | `LAB.png` |
| base | 0.04-0.80 | "We did that" | base | face + the EVAA 1W chart (playback opens on the base, rule 5) | - | - |
| B1 | 0.80-2.52 | "353x on LAB," | **FULL (hook)** | The glossy 3D LAB flask standing as the CHAMPION on the top step of a gold winner's podium in a packed night stadium: floodlights, a lime + gold light burst behind it, lime and gold confetti, faceless crowd silhouettes cheering; the two lower steps empty | `broll-eat7-hook-podium.png` (9:16) | `LAB.png` |
| base | 2.52-7.00 | "but a lot of us, we were at an 85x, but (...) we sold a lot. I kept a" | base (+ K1) | face + the EVAA chart; K1 sits in the lower half of the content zone | - | - |
| K1 | 2.70-6.46 | "but a lot of us, we were at an 85x, but (...) we sold a lot." | code card | the LAB "RUN" bar: the REAL LAB mark at its left, a lime bar draws left to right to a gold **353x** end label (2.70-3.60, the scale of the whole run); on "85X" (4.56) an amber pin drops onto the bar at its true position (85 / 353 = 24 % along) labelled **85x**; on "sold" (5.88) a small amber **SOLD A LOT** tag pops under the pin. Lower half of the content zone (y ~470-760, over the CMC AI row and the table head), clear of the chart's climb and its tooltip above, clear of the caption band at the seam. Out at 6.46, before B2. | code (`logo-eat7-lab.png`) | LAB.png (the mark itself) |
| B2 | 7.00-8.56 | "moon bag. I did keep a moon bag." (in on "moon", 7.06) | content | A bulging drawstring satchel stuffed with glowing lime-green coins sitting on the grey cratered surface of the Moon, a blank lime flag planted beside it, boot prints leading to it, the blue Earth glowing in the black sky: the bag made it all the way to the Moon | `broll-eat7-bag-on-moon.png` (3:2) | none exists (generic approved: a concept, no project mark) |
| base | 8.56-16.90 | "A lot of my members did not. So we learned that lesson, right? Try to keep a moon bag. Don't sell too much. This is just the beginning anyway, right? This is like," | base (+ K2, O1) | face + the still-climbing EVAA chart. 8.56-10.56 is a pure face beat (his members line) on purpose | - | - |
| K2 | 10.56-13.80 | "lesson, right? Try to keep a moon bag. Don't sell too much." | code card | the LESSON list card on a dark rounded plate: a small white "THE LESSON" header pops on "lesson" (10.56); line **1. KEEP A MOON BAG** (gold) ticks in on "Try" (11.24); line **2. DON'T SELL TOO MUCH** (white) ticks in on "Don't" (12.40); holds to 13.80. Lower half of the content zone (y ~470-760), same region as K1 but 4 s later, never together; a list layout, not clip 2's pop + slide. | code | - |
| O1 | 14.00-15.95 | "This is just the beginning anyway, right?" | alpha overlay (small, ~300 px) | a glowing neon-green seedling sprout bursting upward with sparkles at its base, on pure black -> stage 2 converts alpha-from-luminance; placed over the FLAT left part of the chart (x ~250-560, y ~120-420), right at the foot of the climb, never over the climb itself, the price tag or the tooltip (measure them in stage 2): the run is just sprouting | `broll-eat7-ovl-sprout.png` (1:1) | - |
| B3 | 16.90-20.12 (holds to the comp's last frame) | "we're in a bear market right now that the bull hasn't even started." | **FULL (climax)** | Snowy winter night: a grizzly bear on a ridge in the foreground looks back over its shoulder at the horizon, where a colossal glowing neon-green bull is just beginning to RISE over the mountains like the dawn sun, only its head, horns and the tops of its shoulders up, green rays across the snowy valley: the bull hasn't even started | `broll-eat7-climax-bull-dawn.png` (9:16) | none exists (generic approved: market-wide line, no project named in it) |

Collision notes for stage 2: nothing starts under the frame-0 cover. B1 (0.80-2.52) is a full-screen with no
card over it. K1 (2.70-6.46) starts after B1 is gone and ends before B2 (7.00); K1 and B2 never overlap (B2 covers
the whole zone, K1 is gone 0.54 s before). K2 (10.56-13.80) and O1 (14.00-15.95) never overlap in time and sit in
different regions (K2 lower half of the zone, O1 on the chart's flat part above it). O1 is out 0.95 s before B3.
Pull QA frames one frame INSIDE each window (row 7b): 0.84, 2.56, 2.74, 4.60, 5.92, 6.42, 7.04, 8.52, 8.60,
10.60, 12.44, 13.76, 14.04, 15.91, 16.94, 20.08. Captions sit at the seam band (y ~854); no b-roll image
carries text, so captions never cover b-roll text; both cards keep their bottom edge above y ~770.

No-duplicate notes: clip 2 of THIS batch (`evaa-run-two-weeks-old-keep-a-moon-bag`, same topic, its last 20 s
ARE this clip) uses two Lambos on a chart ramp (cover), a six-Lambo showroom, a LAB flask geyser, a comic BOOM
burst, the EVAA emblem at a race start line, a rocket bail-out with parachuters (its "sold at 85x" beat), a
moon-crescent sack on a velvet rooftop pedestal (its moon bag), a dozing bear + a bull behind a closed starting
gate (its climax), and code cards: a 353x counter, a LAB run calendar, a pop + slide lesson card. This clip gives
every shared line its own treatment: the lone holder on a moonlit summit (cover), the flask as podium champion
(353x), a to-scale run bar with an 85x pin (sold), a satchel on the Moon's surface (moon bag), a numbered
lesson list (the lesson), a sprout (just the beginning), and an AWAKE bear watching the bull rise like the dawn
(climax, no gate). Batch siblings checked too: clip 3's tiny flask beside a gold mountain and chip table, clip
4's grizzly asleep in a snowy cave with Binance frozen in ice, clip 1's volcano / bullet train / zigzag arrow:
none reused. Batch `evaa-again`'s boiling / launching / colossal LAB flask and LAB coin breaking a ceiling: none
reused.

## SFX (proposed; stage 2 picks/trims from `assets/sfx/library.json` and whisper-verifies masking)
| t (s) | cue (library type) | why |
|---|---|---|
| 0.04 | short tight whoosh (`transition-rapid-whoosh-tight`-class), low | cover -> base cut; "We" rises at 0.05, keep it quiet |
| 0.80 | whoosh crest + SHORT impact (a `-short` / trimmed boom), on the cut | hook full-screen B1 lands on "353X" (0.78-2.04): masking check MUST, the hit sits on the word, so trim its tail first |
| 2.70 | light swipe/tick, low | K1 bar draws |
| 4.56 | light pop/thunk | the 85x pin drops (on "85X"; low, check masking) |
| 5.88 | small stamp/accent (optional) | SOLD A LOT tag; drop it if it crowds "sold a lot" |
| 7.00 | soft sparkle/chime (`ting`/`ding` class) | moon bag lands (B2) |
| 11.24 | DING | lesson line 1 |
| 12.40 | lighter tick/ding | lesson line 2 |
| 14.00 | soft sparkle | the sprout pops (O1) |
| ~15.9 -> 16.90 | 1 s riser (`riser-sound-effect`-class, trimmed) -> impact crest at 16.90 | climax full-screen B3. The riser runs under "This is like," (16.04-16.86) and the impact lands in the gap before "we're" (speech energy from ~17.00): truncate the impact's tail so it is down before "bear" (17.50) |

At least 2 SFX events is met with room (10 proposed). All cues get the one batched masking check (row 7a); the
0.80 hit, the 4.56 pop and the 16.90 impact sit closest to words.

## Zero orphans
5 generated files, each used exactly once: T (frame 0), B1 (full), B2 (content), B3 (full) and O1 (alpha
overlay). K1 and K2 are code-drawn (K1's logo is a crop of the reference file, not generated). Every base row is
intentional. A failed image at stage 2 is remapped, never regenerated by the builder: T -> a clean full-screen
of this clip (B1, else B3) with the code title over it; B1 -> a code-drawn full-screen LAB card on the real mark
with a gold "353x" (the `evaa-again` `LabLaunch` pattern); B2 -> base, with a small code-drawn "I KEPT A MOON
BAG" plate in its place; O1 -> dropped (the SFX alone); B3 -> a code-drawn dark bear/bull card or the cleanest
other full-screen of this clip.

## Stage 2: build of record (2026-12-01, remotion-builder; this section WINS over the stage-1 rows above)

Composition `EvaaAthMoonBagKept` (`remotion/src/EvaaAthMoonBagKept.tsx`, constants
`constants-evaa-ath-evaa-run-two-weeks-old-keep-a-moon-bag-impact.ts`, captions `captionsEvaaAthMoonBagKept.ts`),
1080x1920 @30, **603 frames = 20.100 s**. Render `remotion/out/evaa-ath/7-evaa-run-two-weeks-old-keep-a-moon-bag-impact.mp4`
(ONE full render, crf 18, no splice, no audio fix needed after it).

**Remaps: none.** All 5 images passed visual-qa round 2 and are used exactly once each (T, B1, B2, O1, B3); the builder's
own persona inspection agrees (no real face, no unrequested logo, the LAB flask is the requested mark, coins + flag
blank, every figure faceless). The only note carried over: B3's bear rump sits ~1 % from the left edge, so the last
~1 s of the 1.00 -> 1.07 zoom trims it (head and bull stay in frame; visual-qa passed it).

### Beats as built (retimed to the spine RMS, 20 ms hops, `_qa/whisper/rms.py`)
| # | frames (t) | mode | file | change vs stage 1 |
|---|---|---|---|---|
| T | 0 | cover | `broll-eat7-thumb.png` + code title (WE DID / 353X / ON [real LAB flask] LAB / I KEPT A MOON BAG / A LOT OF MY MEMBERS DID NOT) | - |
| base | 1-17 (0.03-0.57) | base | - | "We did that" on the face + CMC page |
| B1 | 18-74 (0.600-2.467) | FULL hook, hard both edges | `broll-eat7-hook-podium.png` | in 0.80 -> 0.59: the "that \| three" dip 0.52-0.62, so the hook lands on the first syllable of "353x"; out 2.52 -> 2.49 (dip after "LAB," 2.48-2.52) |
| K1 | 2.64-6.46 | code card | `logo-eat7-lab.png` (real flask keyed from `reference/LAB.png`) | bar draws 2.70-3.62, gold 353X lands 3.62 (silence after "us,"); 85X pin 4.40 -> 4.34 (the "an \| eighty-five" gap); SOLD A LOT 5.90 |
| B2 | 210-256 (7.000-8.533) | content | `broll-eat7-bag-on-moon.png` | out 8.56 -> 8.54 (the -87 dB dip at 8.52) |
| base | 8.54-9.74 | base (face beat) | - | "A lot of my members did not." |
| K2 | 9.74-13.56 | code card | - | in 10.56 -> 9.74 (the "not. \| So" dip): the SFX-masking batch showed its pop on the disputed "last time" word; line 1 on "Try" 11.22, line 2 on "Don't" 12.38; out 13.80 -> 13.56 (before the "um") |
| O1 | 14.00-15.95 | alpha overlay, 236 px at (368, 86) | `broll-eat7-ovl-sprout.png` (alpha-from-luminance in place; RGB original `_qa/build/ovl-sprout-original-rgb.png`) | moved from 250 px at (360, 74): the first layout still had the right leaf within a few px of the page's Compare button |
| B3 | 504-602 (16.800-20.067) | FULL climax, hard in, to the last frame | `broll-eat7-climax-bull-dawn.png` | in 16.90 -> 16.79: "like," ends 16.62, the true silence is 16.64-16.84 |

**Coverage:** B1 1.900 + B2 1.567 + B3 3.300 = 6.767 s of 20.100 s = **33.7 % b-roll, 66.3 % base** (band 25-35);
**2 full-screens** (hook, climax), 14.3 s apart. Zero orphans: 5 generated files + 1 keyed logo, each referenced once,
every reference on disk (gate PASS).

### SFX (built) - 13 cues, crest-aligned (`t` = crest - library attack_sec)
| t | cue | vol / dur / fade | event |
|---|---|---|---|
| 0.00 | transition_rapid_whoosh-tight | .08 / .28 / .10 | cover -> base |
| 0.55 | Boom - Big Reveal-short | .14 / .35 / .20 | B1 hook cut, crest in the 0.52-0.62 dip |
| 2.32 | transition_rapid_whoosh-tight | .07 / .30 / .10 | B1 out (2.50) |
| 3.54 | Cash Register-ching | .08 / .40 / .15 | K1 bar lands on 353X (silence 3.62-3.74) |
| 4.34 | kinetic-text/knock-pop | .10 / .12 / .06 | 85X pin (tail cut from .20 after the batch) |
| 5.68 | Impacts/Kick_Impact_01-tight | .09 / .30 / .08 | SOLD A LOT (crest in the 5.83-5.91 dip) |
| 6.80 | transition_rapid_whoosh-tight | .07 / .28 / .10 | B2 in; REPLACES the planned twinkle (window moon-w1 read "moon by" x2 under it) |
| 9.34 | kinetic-text/pop-1 | .10 / .55 / .10 | K2 in; MOVED from 10.28 (it sat on the disputed word) |
| 11.03 | DING-093 | .07 / .45 / .20 | lesson line 1 (silence 11.12-11.22) |
| 12.34 | kinetic-text/knock-pop | .09 / .20 / .08 | lesson line 2 (dip 12.29-12.37) |
| 13.52 | kinetic-text/pop-1 | .10 / .55 / .10 | O1 sprout (pop occupies 13.88-14.02) |
| 16.32 | risers/Tension_Rise_Logo_Reveal_3-1s | .10 / .50 / .06 | riser INTO the climax, stopped at its crest |
| 16.77 | Boom - Big Reveal-short | .18 / .40 / .25 | B3 climax cut, crest in the 16.64-16.84 silence |

The ONE SFX-masking batch (row 7a): 31 medium.en CPU decodes, 15 staggered windows x mix / encode-matched control + a
whole-file control (`_qa/whisper/results.json`). Every window SAME or the mix reading at least as many words, except
the twinkle and the K2 pop (fixed by timing, above) and two window-start diffs whose staggered partners were SAME.
Climax boom + riser: window climax-w0 decodes BETTER on the mix than the control, w2 SAME.

### Captions
`whisper-words-verified.json` (fixes in `_qa/whisper/make_verified.py`'s header): 353x / 85x; onsets for "353x" (0.60),
"85x" (4.41), "we're" (16.86); "not" -> **"time"** ("but it's time we sold a lot", 5 of 6 decodes hear "it's");
"lesson" -> **"last time"** (no decode in the SFX batch heard "lesson", the final render's whole-file decode does; same caption as clip 2; FLAGGED for Mike); "like," -> "like..." so
"we're in a bear market" lands with the climax cut. The "um" at 13.58-13.88 is dropped by the caption cleanup. Built by
`_qa/whisper/build_caps.sh` (montserrat, max-short 4, max-secs 1.3). Caption verify on the final render: 75/81 words
match the whole-file decode; the 6 misses are number spelling (353x, 85x) and the two flagged phrases.
