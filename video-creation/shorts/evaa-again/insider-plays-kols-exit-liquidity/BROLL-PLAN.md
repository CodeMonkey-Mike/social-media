# BROLL-PLAN: evaa-again clip 5 `insider-plays-kols-exit-liquidity` (full, spine 29.24 s @25 fps; comp 30 fps x 877 frames = 29.233 s, render_short.py renders at 30)

Spine: `insider-plays-kols-exit-liquidity-final.mp4` (staged as `render-assets/insider-plays-kols-exit-liquidity.mp4`, 1080x1920, 29.24 s, durations match).
Public dir `shorts/evaa-again/render-assets` · image code `eag5` (siblings: eag1, eag2, eag3, ea4; no file named `*eag5*` exists anywhere, checked 2026-11-30)
· accent GREEN (our plays pump) vs RED (their rug), teal on the "insider plays" receipts.
Times are SPINE seconds = comp seconds (`LivestreamShort` plays the base from 0 under a one-frame thumb).
Scoped directives for clip 5 (`clip_directives.py --batch evaa-again --clip 5`): **none (0 of 0)**, so the full budget applies, no coverage exemption.
Title (clip-plan): "Why KOLs Tell You to Stay Away From the Plays We Ride From 10 Million to Billions".
Framing (clip-plan callout): a group-level KOL critique, **no creator named or pictured**. Every KOL figure in every image is a
faceless pure-black silhouette (persona: never call out another creator; no real-person faces).

## Spoken lines (clip `whisper-words.json`, 101 words, no unexplained gaps: largest inter-word gap 0.30 s at 13.52-13.82)
| spine s | line |
|---|---|
| 0.00-5.72 | "We get in at 10 million, 20 million, maybe 60 million, and we watch them pump into the billions." |
| 5.80-7.86 | "Those are the type of plays that we get in my community." |
| 8.04-14.64 | "Right, you're not gonna come in, think you're gonna do 100x on a degen play, you know, in two weeks, which we did." |
| 14.90-19.74 | "But yeah, for the most part, we get into these more stable insider plays," |
| 19.86-23.00 | "the types that those KOLs try to tell you to stay away from," |
| 23.06-29.14 | "so they can get you to buy into their latest rug and be exit liquidity on some degen play." |

Caption fixes for stage 2 (clip-plan `stt_caption_fixes`, verify against the clip's own words): "DJ" (11.12 and 28.56) -> "degen";
"eggs and liquidity" (27.32-27.96, three tokens) -> "exit liquidity" (a SHORTER replacement, so a phrase correction is allowed);
"100X" (10.14) -> "100x". "pump into the billions" is already right in this clip's words.
Claim note (clip-plan review callout a): "100x on a degen play in two weeks, which we did". The receipt on screen is Mike's own
PerpsPad call, **114x** (persona `perpspad_spelling`: "one of Mike's community calls (114x, 2026)"), which Mike himself highlighted on
stream. The two-week window is NOT verified, so it is captioned as spoken and **no card or image prints a time window**.
The only number a code graphic marks is the 114x already on screen.

## Base video, measured (contact sheet every 2 s + full frames at 1 / 6 / 12 / 18 / 24 / 28.5 s in `_qa/plan/`)
| spine s | content zone (0..seam) | face zone |
|---|---|---|
| 0.00-29.24 | ONE static page the whole clip, no scroll: **Mike's calls showcase table** ("Price Change / Multipliers / Called by"). Rows (full-res y centers, ~45 px pitch): 353x Insider Alert ~139 · 130x Insider Alert ~184 · **114x PERPSPAD, Called by Mike ~231** · 89x Insider Alert ~274 · 58x Insider Alert ~320 · 17x / 15x / 13x Mike ~366-458 · 13x Insider Alert ~502 · 9x, 9x, 8x, 6x, 6x Mike ~546-728. Columns: Price Change x ~170-290, Multipliers x ~505-560, Called by x ~730-880. Token names are cropped off the left edge ("SPAD", "NK"). | Mike, framed low (chin near the bottom edge, per clip-plan callout) |
| 0.00-14.64 | Mike's blue text-selection highlight sits on the **114x PERPSPAD row** (y 220-242, measured every 0.25 s) with the browser's selection toolbar floating just above it (y ~170-195, x ~260-480) | |
| 14.70-29.24 | the highlight moves to the 13x (Mike) row (y 448-468) after the cut between segments 1 and 2 | |

Seam (screen-share / webcam divider): **~854 px** (row luminance scan at 12 s: 20 lum to y 824, a second table's header strip 832-850, webcam from ~854;
stage 2 re-measures and passes `seam` to `BrollLayer`). No black frames, no stream inserts, no chat to redact.
The table IS the receipt for the whole clip: "those are the type of plays", "100x ... which we did" (the 114x row), and "insider plays"
(the "Insider Alert" calls: Insider Alert is the community's insider-activity bot, per `longform-edited/media/plan-to-make-millions/DATA.md`).
So the base carries the receipt beats, and the code graphics point AT the table instead of covering it.
The table's lower rows (9x-6x, y ~530-750) are the low-value band: the entry chips and the bait overlay sit there, above the caption band at the seam.

## Reference gate (checked LIVE `schedule-tweets/images/reference/`, `ls -la` 2026-11-30, 53 files)
| named project | bucket | action |
|---|---|---|
| CodeMonkey Mike (Mike's brand, frame-0 cover) | own mascot WITH ref `mike-profile-logo.jpg` (monkey, spiky black hair, black sunglasses with teal chart reflections, black hoodie) | thumbnail T generated WITH the ref |
| PerpsPad (on screen as the 114x row "...SPAD"; NOT spoken) | lesser-known, NO ref on disk (no perpspad file) | never drawn by a model: the real on-screen row is the visual (code ring on it), nothing invented |
| "KOLs" (spoken 20.78) | not a project, a group of people | faceless pure-black silhouettes only, no names, no faces |
| "degen play", "their latest rug", "insider plays" (unnamed) | generic by design | plain BLANK coins (no symbol, no logo) in every image |
| Insider Alert (on screen, "Called by" column) | Mike's community bot, on screen only | code-drawn teal boxes on the real cells, no image |
| Sibling / same-topic overlap | in-batch: clip 4 uses the mascot thumb, a yanked-rug overlay, a flat-earth coin drop; clip 1 a billions elevator and an EVAA launch. The nvidia batch's `insider-plays-kols-avoid` (2026-11-24) folder is recycled, its images are not on disk to compare | every image here is a distinct concept (watch party, cardboard rocket, ring-light gatekeepers, fishing-hook bait, carnival-tent exit); no file shared with any clip |

No well-known brand is in this clip, so no prompt names one.

## Beats
| # | spine in-out (s) | spoken line | mode | visual | file | ref |
|---|---|---|---|---|---|---|
| T | frame 0 | (cover) | thumb | CodeMonkey mascot rides one big neon-GREEN blank coin blasting upward, grinning, a cheeky salute back down; in the bottom corners two faceless ring-lit influencer silhouettes shout into megaphones holding red stop-hand signs, ignored; top 45% empty dark sky for the code-drawn title, proposed "WHY KOLs SAY STAY AWAY" / "10M TO BILLIONS" (green) | broll-eag5-thumb.png | mike-profile-logo.jpg |
| base | 0.033-4.02 | "we get in at 10 million, 20 million, maybe 60 million," | **BASE** (base-first open: the calls table is the proof) | code chips **"10M"** at 1.12, **"20M"** at 2.22, **"60M"** at 3.16 step in left to right as an entry ladder (green type on dark pills), lower content band y ~580-740; all out at 4.00 | - | - |
| B1 | 4.02-5.80 | "and we watch them pump into the billions." | **FULL (hook)** | night watch party: five friends seen from behind as faceless silhouettes in camping chairs with popcorn on a hilltop; a colossal neon-green blank coin rockets up a giant stepped green chart line past the clouds toward a golden galaxy | broll-eag5-hook-watch.png | - (generic coin) |
| base | 5.80-8.04 | "those are the type of plays that we get in my community." | **BASE** (bare: "those plays" = the table) | nothing on top: the table of 353x / 130x / 114x reads as the answer | - | - |
| B2 | 8.04-10.14 | "right, you're not gonna come in, think you're gonna do" | content | the naive dream: a starry-eyed cartoon hamster in a cardboard-box rocket with a single sparkler for an engine, dreaming of a golden treasure moon; it has not left the kitchen floor | broll-eag5-cardboard-rocket.png | - |
| base | 10.14-16.58 | "100x on a degen play, you know, in two weeks, which we did. but yeah, for the most part, we get into" | **BASE** (the receipt: Mike's 114x row is highlighted on screen until 14.64) | code **receipt ring**: a green ring snaps around the "114x" cell at 10.14, widens to frame the whole 114x row incl. "Mike" at 12.32; a green **check-mark stamp** (icon only, no text) pops right of "Mike" (x ~900) at **14.64, after "did."**; ring + check out at 15.60 | - | - |
| base | 16.58-20.44 | "these more stable insider plays, the types that" | **BASE** (the receipts again) | code **teal glow boxes** pop one by one on the five "Insider Alert" cells of the Called-by column (353x, 130x, 89x, 58x, 13x rows), 16.58-18.66, landing the last on "insider" (18.66); all out at 20.30 | - | - |
| B4 | 20.44-23.06 | "those KOLs try to tell you to stay away from," | content | the gatekeepers: three faceless pure-black influencer silhouettes, ring-lit, selfie sticks, block an alley to an open bank vault of calm teal light with red stop hands, while slyly pointing to a garish striped carnival tent | broll-eag5-kol-gatekeepers.png | - |
| base | 23.06-26.52 | "so they can get you to buy into their latest" | **BASE** with the alpha overlay | alpha overlay **golden fishing hook baited with a blank gold coin**, lowered in from above over the right half of the lower content band 23.16-26.30 (the bait = "get you to buy into"; the table's top rows stay readable) | broll-eag5-ovl-bait.png (overlay only; generated on black, builder converts to alpha, `blend: 'normal'`) | - |
| B5 | 26.52-29.233 | "rug and be exit liquidity on some degen play." | **FULL (climax)**, holds to the last frame | **STAGE-2 REMAP (visual-qa round 2 FAIL), code-drawn `ExitLiquidity` card, same window:** inside a dim carnival tent, a faceless pure-black silhouette (hoodie, gold chain) runs into a glowing green EXIT door hugging two sacks of blank gold coins, coins spilling behind him (top); text "THEIR LATEST / RUG" stamps on "rug" (26.52), then "YOU BECOME / EXIT" on "exit" (27.30) and "LIQUIDITY" on "liquidity" (27.60), centred y ~490-880; the red rug is yanked out to the right from 26.60 and the faceless crowd standing ON it topples back, cracked red coins spilling from their bags (bottom, y ~1370-1900). The caption band (y ~950-1070) stays clear. | ~~broll-eag5-climax-exit.png~~ -> code (`EvaaAgainKolsExitLiquidity.tsx` `ExitLiquidity`) | - |

Thumbnail: its own image (T), code-drawn title over its empty top band, frame 0 ONLY. Every image is used once. No em dashes on screen.

## Budget
Generated zone / full-screen b-roll on screen (B1, B2, B4, B5): 1.78 + 2.10 + 2.62 + 2.713 = **9.21 s / 29.233 s = 31.5% b-roll, 68.5% base**
(band 25-35 / 65-75). The bait overlay (3.14 s, about a third of the content zone's width) and the code graphics are small graphics over
the base, not zone coverage: the table stays readable under all of them.
Full-screens: **2** (hook B1, climax B5), cap 3. Content-zone cutaways: 2 (the naive 100x dream, the KOL gatekeepers), each tied to its line.
Something changes at 0.033, 1.12, 2.22, 3.16, 4.02, 5.80, 8.04, 10.14, 12.32, 14.64, 15.60, 16.58 (then each box to 18.66), 20.30, 20.44,
23.06, 23.16, 26.30, 26.52: the longest hold is 3.14 s (the bait overlay, which bobs on its line) and the longest bare base is 5.80-8.04 (2.24 s, on purpose).
Full-screen to full-screen: B1 and B5 are 20.7 s apart (no base flash).
Overlay separation: nothing under the frame-0 thumb; the chips leave at 4.00 before B1; the ring/check (10.14-15.60), the Insider boxes
(16.58-20.30) and the bait overlay (23.16-26.30) never share a time window, and none sits inside a b-roll window (the boxes are out 0.14 s
before B4, the overlay 0.22 s before B5). The ring sits at y ~215-250, clear of the selection toolbar (x ~260-480, y ~170-195). All graphics
sit above the caption band at the seam (stage 2 measures capY).

## SFX (tentative, final picks + whisper-masking checks in stage 2, from `assets/sfx/library.json`)
| spine s | cue | why |
|---|---|---|
| 0.033 | transition_rapid_whoosh-tight.wav | thumbnail cut |
| 1.12 / 2.22 / 3.16 | kinetic-text/pop-1.mp3 (low gain) | entry chips; they sit on the spoken numbers, so check masking and move each pop to the word's end if needed |
| 4.02 | Impacts/Kick_Impact_01-short.wav + a light whoosh | hook full-screen B1 |
| 8.04 | kinetic-text/cartoon-accent.mp3 | the cardboard-rocket comic beat ("right" starts 8.04: check masking, try timing first) |
| 10.14 | kinetic-text/mouse-click.mp3 (quiet) | receipt ring snaps onto 114x |
| 14.64 | DING-093.wav | check stamp, in the 0.26 s pause after "which we did." (after the line, never over it) |
| 20.44 | transition_rapid_whoosh-tight.wav | cut to the KOL gatekeepers |
| 23.16 | kinetic-text/knock-pop.wav | the bait drops in |
| 26.52 | Impacts/Impact_Hit_01-2-short.wav + downshifters/downshifter-slow-downlifter-1.wav (trimmed) | climax: the rug and the exit ("rug" starts 26.52: sweep timing, then gain) |

## Stage 2 (BUILD, 2026-11-30): remaps + reconciliation
- Image check (`broll-visual-qa.md`, round 2): PASS thumb, hook-watch, cardboard-rocket, kol-gatekeepers, ovl-bait;
  **FAIL climax-exit** (invented emblems on coins specced blank; the crowd beside the rug, not on it).
- **B5 remapped to the code-drawn `ExitLiquidity` full-screen card** (this plan's documented fallback), same window
  26.52-29.233, no regeneration. The failed file was moved out of `render-assets/` to
  `_qa/rejected/broll-eag5-climax-exit.rejected-2.png`, so nothing references it and it is not an orphan.
- Bait overlay converted IN PLACE to RGBA (alpha = smoothstep of the max channel 14..80, colour un-premultiplied);
  the original RGB is kept at `_qa/build/broll-eag5-ovl-bait.orig-rgb.png`. The comp draws its line up to the frame
  top and adds a red "BAIT" tag on "buy" (24.70), so the 3.14 s bait hold has a change inside it.
- The Insider Alert beat adds a teal "INSIDER PLAYS" tag on "insider" (18.66), in the low-value rows (y ~600-672).
- Composition `EvaaAgainKolsExitLiquidity` (877 f @30). Coverage unchanged: 9.21 s / 29.233 s = 31.5 %, 2 full-screens.

## SFX AS SHIPPED (stage 2; 17 events, `SFX_EAG5`; `t` = crest - attack_sec)
One offline SFX-masking batch (`_qa/whisper/sfx_mask.py`: mix vs encode-matched control, two staggered windows per
cue, medium.en on CPU, 68 decodes). Result: every cue SAME as the control or a punctuation / window-edge decoder diff,
EXCEPT the B2 cartoon boing (crest 8.04, vol 0.08), which erased "Right," in BOTH windows. It was replaced (timing
first, no re-gain): the tight whoosh that read clean on two word onsets here (B1, B4), crest in the 7.86-8.04 gap,
cut to 0.36 s with a 0.10 s fade. The final render's caption verify hears "Right," again (8.02-8.12).
| crest s | cue | vol | why |
|---|---|---|---|
| 0.21 | transition_rapid_whoosh-tight (dur 0.30, fade 0.08) | 0.10 | cover cut |
| 1.12 / 2.22 / 3.16 | kinetic-text/pop-1 | 0.12 | entry chips 10M / 20M / 60M |
| 4.02 + 3.99 | transition_rapid_whoosh-tight + Impacts/Kick_Impact_01-short | 0.11 / 0.14 | hook full-screen B1 |
| 7.98 | transition_rapid_whoosh-tight (dur 0.36, fade 0.10) | 0.10 | B2 cardboard rocket (replaces the masking boing) |
| 10.14 | kinetic-text/knock-pop | 0.18 | receipt ring snaps onto 114x |
| 14.68 | DING-093 (dur 0.45, fade 0.20) | 0.08 | check stamp, in the pause after "did." |
| 16.58 | kinetic-text/pop-1 | 0.10 | first Insider Alert box |
| 18.66 | kinetic-text/knock-pop | 0.16 | INSIDER PLAYS tag |
| 20.44 | transition_rapid_whoosh-tight | 0.11 | cut to the KOL gatekeepers (B4) |
| 23.40 | kinetic-text/whoosh-4 | 0.10 | the bait drops in |
| 24.70 | kinetic-text/pop-1 | 0.12 | BAIT tag on "buy" |
| 26.52 | Riser Sound Effect-2s (from 24.50) | 0.22 | builds into the climax |
| 26.52 | Impacts/Impact_Hit_01-2-short | 0.16 | climax cut on "rug" (B5) |
| 27.30 | Boom - Big Reveal-short (dur 0.80, fade 0.40) | 0.12 | EXIT LIQUIDITY slams in |

## Zero orphans
6 generated images (thumb T + beats B1, B2, B4, B5 + the bait alpha overlay), each used exactly once.
**After the stage-2 remap: 5 images used (T, B1, B2, B4, bait overlay), each exactly once; B5 is code. 5 files on disk
in `render-assets/` named `*eag5*`, 5 referenced by the comp, 0 orphans either way.** The entry chips, the receipt ring +
check and the Insider Alert boxes are code-drawn, not images. Worklist: `broll-images.json` (6 items).
If an image is still FAILED after the visual-qa rounds, stage 2 remaps that beat: T -> a frame of B1 or B5 with the code title (a captured
full-screen frame is an allowed cover); B1 -> a code-drawn full-screen "10M TO BILLIONS" card; B2 -> a base beat (the receipt ring starts at
8.04); B4 -> a code-drawn content-zone "KOLs: STAY AWAY" card; B5 -> a code-drawn full-screen "EXIT LIQUIDITY" card; overlay -> a code-drawn
red "BAIT" badge.
