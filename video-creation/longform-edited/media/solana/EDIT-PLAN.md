# solana - EDIT-PLAN  (time-ordered EVENT LOG, pre-build blueprint)

> AUTHORED 2026-12-13 by the edit-plan-author, refined from the graph's seed `_previews/EDIT-PLAN.seed.md` off `spine/ALL.d.enhanced.medium-words.json`
> + AS-RECORDED.md + COVER-PLAN.json (34 cover beats, the Envato benches applied) + MUSIC-PLAN.json + `assets/diagrams/_state-cues.md` +
> `assets/charts/*.spec.md` + `assets/whiteboard/WB1.cues.md` (format: `skills/edit-plan-and-cue-sheet/edit-plan-and-cue-sheet.md` §1; the comp is built TO this log).
> Watch file: `spine/ALL.d.enhanced.mp4` (281.47 s / 4:41.5, 30 fps nominal, 8436 frames: cue by timestamp). Timecodes = FINAL-spine seconds,
> PRE-card-pause and PRE-clip-insert. The CH2 card pause (about 1.5 s in the 45.89-46.34 trough) and CLIP-1 (5.0 s in the 139.48-139.64 trough)
> shift the final timeline via `sh()` at comp; no chain shift is ever re-applied to these numbers.
> Transition ids are RESOLVED from TRANSITION-PLAN.json (the transition-strategist writes it next). Container / chart / receipt swaps
> default to `hand:xfade-scale` 0.35 s (0.93 to 1); state swaps inside one diagram are the 6-frame still cross-swaps of `_state-cues.md`.
> SFX rows name the kit file, its mood_class and its MEASURED attack / tail (catalog rows, spot-checked with ffmpeg ebur128 2026-12-13);
> `file start` = the sound's first sample on the spine clock. Music + SFX are an ffmpeg post-mix (comp-build §9, mix_music.py), never in the comp.
> ZERO ORPHANS: every file in `assets/` is PLACED below or marked BENCH / REJECTED in "Orphan reconciliation" at the end.
> ENVATO BENCHED for the draft (PROJECT-LOG 2026-12-13 ~15:45, the envato-profile is signed out): the 8 BR slots run their own bench, no BR
> file is on disk; the restore list is at the end. Captions: ON over FACE windows F1 and F2 only (never over a cover), OFF under a keyword pop.
> Face: NO punch-in and NO light leak anywhere in this video (`spine/jumpcuts-final.json`: 0 punch points; each window's only join sits
> within 0.5 s of its edge). F1 to F3 air as the Higgsfield background swap only if the swap clips pass QA (not generated yet).

## CH1 - THE HOOK (0:00.0-0:46.2, Bed A `victory`, card OFF, gear 3)
```
0:00.0  [FACE] F1 opens ON face → 0:05.0 (0.000-5.000), no cut-in: the video opens here. Picture: the Higgsfield background swap
        (example 1, the Solana studio, his own sweater) IF the swap clip passes QA; assets/face-swap/ holds only its inputs so far
        (the F1 test waits for an idle run queue); a clip that fails QA does not air and the original F1 footage plays. Spine
        audio always. No punch-in, no light leak (the window's only join, 4.967, sits 0.03 s from its edge).
0:00.0  [CAPTION] ON → 0:04.2 (F1 hook, montserrat house style; OFF from 4.18 under the BUILDING pop). One listen first: the
        caption starts on "So" (p 0.29) or on "Wall".
0:00.0  [MUSIC] Bed A `victory` (Elision_Victory_instrumental_1_44-6.wav) row 1, source_in 0.831: the last 0.4 s of the file's riser, then
        chorus 1a + 1b straight through, then pad bar 15 → 0:38.8 · aggressive, 16.5 dB under VO, remotion_gain -29.3 dB, no fade-in
0:00.0  SAY:  "So Wall Street isn't talking about Solana anymore, it's building on it."
0:00.4  [MUSIC] HARD HIT 1: the file's own first hit lands on "Wall" (0.30 to 0.40). No SFX layered: the music hit IS the hit, and a
        kit sound here would sit on the hook's first word.
0:04.2  [KT-POP] kt-keyword-pop 'BUILDING' ON "building" 4.18, lower picture (~79 percent height), Solana green #14F195, house display
        font, ALL CAPS: appears at once, scale 100 → 110 over 0.20 s with the jiggle 0 / +2 / -2 / +1 / -0.5 / 0 degrees, then still;
        held to the face cut at 5.0 (0.82 s, under the device's 1.2 s floor: the screenplay's cue, see Open decisions) · captions OFF
        under it · guard 1: "building", never LIVE
0:04.2  [ACCENT] knock-pop (kinetic-text/knock-pop.wav, mood_class neutral, attack 0.00 s, measured tail 0.25 s to -40 dB) file start 4.18,
        ON the pop's first frame (the neutral-keyword sound; twinkle, the positive one, swells for 0.68 s and would ring over "on it.",
        the hook's last words) MIX GAIN -8 dB
0:05.0  [TRANSITION] face→cover F1 out → hand:film-burn (face-cut, 0.76s)
0:05.0  [CHART] C3 state A IN (5.0 → 13.0, 8.0 s), CH1 purple: header + the DTCC disc + the empty ring track (charts/C3-a-start.png),
        resting on DTCC alone under "DTCC" 5.54 · swap hand:xfade-scale
        BENCH APPLIED (COVER-PLAN 2026-12-13): opens 2.7 s early in the deferred stock slot. Never next to Solana, no currency sign (guard 2).
0:05.5  SAY:  "DTCC is the company that holds 114 trillion dollars of Wall Street's assets."
0:08.3  [CHART] C3 A sub-point: the ring fills 0 → 100 % and 114 counts up (integers, ease-out, T fixed) on "114 trillion" 8.28 → 10.00
0:10.0  [CHART] C3 A sub-point: IN CUSTODY comes in (opacity, 8 frames) on "trillion" 10.00 (charts/C3-a-mid.png)
0:11.6  [CHART] C3 A sub-point: WALL STREET'S ASSETS slides in 16 px from the left on "Wall" 11.56 (charts/C3-a-payoff.png), hold to 13.0
0:13.0  [RECEIPT] C9 IN (13.0 → 18.55, 5.55 s) R(article): the real DTCC press release, headline 'DTCC Tokenization Service to Connect with
        Solana' + its italic sub-headline (receipts/C9-dtcc-solana-headline.png) · treatment: highlight (the line states the release's
        claim: a settling push onto the sub-headline, then the wipe) · swap hand:xfade-scale
0:13.0  SAY:  "On November 12, 2026, it announced plans to connect to Solana."
0:13.2  [RECEIPT] C9 sub-point: date chip 'NOVEMBER 12, 2026' lands on "November" 13.24 (opacity only, silent)
0:16.2  [HIGHLIGHT] C9 sub-headline 'DTC-tokenized assets expected to be available on Solana in the second half of 2027.' wipes on
        "announced plans" 16.18, done by 17.6 (guard 1: a plan, never live)
0:18.6  [CHART] C4 state A IN (18.55 → 24.55, 6.0 s), CH1 purple: header + 7 ghost bank discs (opaque #0E0C14 bodies, dashed rims, names
        at 42 %; charts/C4-a-start.png) · swap hand:xfade-scale
0:18.7  SAY:  "Then there's Zelle, the payment network owned by seven of America's biggest banks."
0:19.6  [CHART] C4 A sub-point: the ZELLE disc comes in (disc layer 0.9 → 1, 10 frames) on "Zelle" 19.58 (charts/C4-a-zelle.png)
0:19.6  [MUSIC] HARD HIT 2: the file's own re-hit after its fill bar lands on "Zelle" (19.60 against 19.58): the second headline gets the
        second downbeat. No SFX layered (a kit hit would flam against it).
0:21.5  [CHART] C4 A sub-point: the 7 banks light one at a time clockwise every 0.41 s (21.46 / 21.87 / 22.29 / 22.70 / 23.11 / 23.53 /
        23.94), each spoke drawing out from ZELLE, on "owned by seven of America's biggest" (charts/C4-a-mid.png)
0:23.9  [CHART] C4 A sub-point: 7 OWNER BANKS inside the ZELLE disc on "banks" 23.94 (charts/C4-a-payoff.png), hold to 24.55
0:24.6  [RECEIPT] C13 IN (24.55 → 29.2, 4.65 s) R(other): one real WIDE frame of 'Breakpoint 2026: Zelle Goes Global', Alexandra Lang on
        Solana's stage, her name card on the big screen, no demo amount (receipts/C13-breakpoint-stage-wide.png) · treatment: push (the
        frame is read as the scene under a keyword pop, so a slow push and no camera move under the text) · swap hand:xfade-scale ·
        never THE SAME WEEK (guard 4)
0:24.6  [KT-POP] kt-keyword-pop '4 DAYS LATER' ON "Four" 24.58, lower picture (~79 percent height), white with the 4 in Solana purple,
        the same 0.20 s jiggle, then still; held 2.0 s, cut out at 26.6 on "stood" (inside the device's 1.2 to 2.2 s hold)
0:24.6  [ACCENT] knock-pop (kinetic-text/knock-pop.wav, mood_class neutral, attack 0.00 s, measured tail 0.25 s to -40 dB) file start 24.58,
        ON the pop's first frame MIX GAIN -8 dB
0:24.6  SAY:  "Four days later, it stood on Solana's stage and"
0:25.6  [RECEIPT] C13 sub-point: date chip 'NOVEMBER 16, 2026' lands top left on "later" 25.58 (opacity only, silent; never THE SAME WEEK)
0:28.8  SAY:  "it said it's building this digital dollar on Solana."
0:29.2  [IMAGE] IMG-1 IN (29.2 → 32.7, 3.5 s) the ChatGPT still: a metallic coin with an embossed dollar sign, half built from glowing purple
        and green blocks of light (img/IMG-1-half-built-dollar-coin.png); slow push 1.00 → 1.06 across the slot so the still never sits
        dead; no text, so no claim rides on it (guard 1) · ingress → lib:blocks-short-1 (glitch-still, 0.96s)
0:32.7  [TRANSITION] cover→face cut-in F2 → hand:film-burn (face-cut, 0.76s)
0:32.7  [FACE] F2 IN → 0:38.0 (32.700-38.033). Picture: the Higgsfield background swap if it passes QA, else the original footage. No
        punch-in, no light leak (its only join, 38.000, sits 0.03 s from the edge).
0:32.7  [CAPTION] ON → 0:38.0 (F2, 5.33 s; montserrat house style). One listen before the caption is built: "Smart money" (p 0.39 / 0.48)
        and "its" (p 0.58); the caption reads "Smart money", lower-case m.
0:32.9  SAY:  "Smart money is putting its chips down on Solana before the products even go live."
0:36.5  [MUSIC] HARD HIT 3: the band drops out by itself at 36.55 (the file's pad bar 15), so "the products even go live" is said over
        the pad alone, 4.6 s of dip before the drop. No SFX (a hit here would fill the dip the drop needs).
0:38.0  [TRANSITION] face→cover F2 out → hand:film-burn (face-cut, 0.76s)
0:38.0  [CHART] H0 IN (38.03 → 43.3, 5.27 s) the full-frame MoGraph motion card, CH1 purple: eyebrow THE SMART MONEY + the glowing SOLANA
        table tile with the purple to green edge (charts/H0-start.png) · text only, no number, price or target (guard 7)
0:38.2  SAY:  "And with that said, I believe it is set to explode in the coming years."
0:38.2  [CHART] H0 sub-point: the DTCC disc drops onto the tile on "And" 38.20 (translateY -700 → 0 over 12 frames, one 4 px settle,
        its floor glow on contact; charts/H0-dtcc.png)
0:38.8  [MUSIC] Bed A row 2, source_in 56.431: the bar-line splice pad bar 15 → pad bar 23 (both D minor), the rising pad bar → 0:41.2 ·
        dip, 22.1 dB under VO, the same gain -29.3 dB
0:39.0  [CHART] H0 sub-point: the ZELLE disc drops the same way on "said" 39.02 (charts/H0-zelle.png)
0:39.8  [CHART] H0 sub-point: BEFORE THE PRODUCTS GO LIVE types on from "believe" 39.84, one character per ~1.6 frames, done by 41.26
0:41.2  [MUSIC] Bed A row 3, source_in 78.025: CHORUS 3 from its entry hit, bars 32-33, then the bar-34 hit → 0:46.2 · aggressive, 16.2 dB
        under VO, -29.3 dB · HARD HIT 4, THE DROP of CH1: the file's chorus-3 hit 0.06 s before "explode" 41.26. No SFX layered (it is
        mid-line, on the word; the music owns the drop).
0:41.3  [CHART] H0 sub-point: GO LIVE (green) takes one glow flash on "explode" 41.26 (opacity / glow only; charts/H0-payoff.png); the
        table glow breathes to 43.3
0:43.3  [IMAGE] IMG-2 IN (43.3 → 46.05, 2.75 s) the ChatGPT still: glowing glass blocks sliding into one solid shape, the last block a breath
        from locking in (img/IMG-2-glass-blocks-locking.png); slow push, straight into the CH2 card; no text · ingress → lib:blocks-medium-2 (glitch-still, 0.96s)
0:43.4  SAY:  "So let's see how this all fits together."
0:46.0  [MUSIC] HARD HIT 5: the file's bar-34 hit closes "together." (ends 45.90); Bed A then runs out over 0.4 s from the card start
        (the card's impact owns the landing). No second hit on this frame.
```

## CH2 - DTCC (0:46.2-1:52.4, Bed B `fast-approaching-mayhem` carved, card ON "WALL STREET'S PLUMBING", gear 2)
```
0:46.1  [CARD] CH2 title card "WALL STREET'S PLUMBING" (title-slides/title-card-ch2.png), its own pause scene of about 1.5 s, zero spine time, baked in the trough 45.89-46.34 (the baker snaps to about 46.16; run lint-pause-silence on the source spine first) · [TRANSITION] card presentation → rmn:slide (card, 0.40s) · [IMPACT] card-impact-layered (Impacts/card-impact-layered.wav, mood_class epic, attack 0.03 s, measured tail 1.15 s to -40 dB, so it dies inside the pause; card-impact-hit01-3-short.wav rings 2.0 s and would run into "So what is DTCC?") lands on the card landing (card start + the card turn)
0:46.2  [MUSIC] Bed B `fast-approaching-mayhem` (Hill_Fast_Approaching_Mayhem_instrumental_3_14.mp3) row 1, source_in 25.345, breath 1.1 s
        before: the intro drone's last pulses swell in under the card for 1.2 s, the pad lifts 0.1 s before "So"; then pad A1 → A2 → A3
        once → 1:34.1 · subtle, 19.0 dB under VO, remotion_gain -23.1 dB
0:46.2  [DIAGRAM] C1 slot 1 IN (46.2 → 56.2) THE system-design diagram, CH2 purple, filling the frame: s1a, the big DTCC tile alone, → hand:xfade-scale (container-xfade, 0.35s)
        resting, on "So what is DTCC?" (diagrams/C1-s1a.png) · DIAGRAM_REFS: one diagram built across 4 slots, seen whole once (slot 3)
0:46.2  SAY:  "So what is DTCC?"
0:48.3  [DIAGRAM] C1 s1b: BUYER and SELLER with resting wires on "When a stock" 48.28 (diagrams/C1-s1b.png)
0:48.3  SAY:  "When a stock trades on Wall Street,"
0:48.9  [DIAGRAM] C1 overlay: a trade packet leaves BUYER on "trades" 48.88, runs hidden under the tile, re-emerges 50.16, reaches SELLER
        by 50.70 (look reference diagrams/C1-s1c-motion.png)
0:50.2  [DIAGRAM] C1 s1c: the DTCC tile goes HOT as the packet passes, wires lit, on "DTCC" 50.16 (diagrams/C1-s1c.png)
0:50.2  SAY:  "DTCC is the company behind the scenes that settles the trade and holds the asset."
0:52.4  [DIAGRAM] C1 s1d: CLEARING · SETTLEMENT · CUSTODY chips type on, the tile settles to lit, on "behind the scenes" 52.42
        (diagrams/C1-s1d.png)
0:53.8  [DIAGRAM] C1 s1e: SETTLEMENT lights on "settles" 53.76 (diagrams/C1-s1e.png)
0:55.0  [DIAGRAM] C1 s1f: CUSTODY lights too on "holds the asset" 55.00 (diagrams/C1-s1f.png), hold to 56.2
0:56.2  [CHART] C3 state B IN (56.2 → 63.6, 7.4 s), CH2 purple: the full ring, the small chip 114T IN CUSTODY, PROCESSED IN 2025, 3 packets
        orbiting the dashed ring for the whole slot (charts/C3-b-start.png) · MELT candidate (the DTCC tile reforms into the DTCC disc)
        → lib:melt-rgb-short-3 (MELT-transform, 0.44s)
        BENCH APPLIED: opens 2.0 s early in the deferred stock slot.
0:56.4  SAY:  "And in 2025 alone, it processed 4.7 quadrillion dollars of transactions."
0:58.9  [CHART] C3 B sub-point: 4.7 counts 0.0 → 4.7 (one decimal) on "4.7 quadrillion" 58.88 → 60.38
1:00.4  [CHART] C3 B sub-point: QUADRILLION comes in on "quadrillion" 60.38 (charts/C3-b-payoff.png), hold to 63.6
1:03.6  [DIAGRAM] C1 slot 2 IN (63.6 → 78.95, 15.35 s) s2a: the DTC node lit, the service tile resting with its date chip
        (diagrams/C1-s2a.png) · swap hand:xfade-scale
1:03.8  SAY:  "On October 28, 2026, DTCC switched on a service that can turn those assets into tokens."
1:04.0  [DIAGRAM] C1 s2a sub-point: the date chip 'OCTOBER 28, 2026' reads on "October" 63.98
1:07.5  [DIAGRAM] C1 s2b: the service HOT, LIVE · OCTOBER 28, 2026, the DTC → service wire + ELIGIBLE ASSETS, on "switched on" 67.54
        (diagrams/C1-s2b.png) · "can" stays true: no count of securities, nothing reads as all 114T moving (guard 2)
1:09.4  [DIAGRAM] C1 overlay: a certificate glyph rides the DTC → service wire and vanishes into the tile on "turn those assets"
        69.36 → 70.36 (look reference diagrams/C1-s2c-motion.png)
1:10.4  [DIAGRAM] C1 s2c: the chain trunk out of the service; a token disc scales in at the out-port on "into tokens" 70.36
        (diagrams/C1-s2c.png)
1:11.8  SAY:  "A token is a digital version of an asset that can move on a blockchain around the clock."
1:14.9  [DIAGRAM] C1 overlay: the token slides along the trunk to the junction and pulses once on "move" 74.86
1:16.0  [DIAGRAM] C1 s2d: 24/7 BETWEEN REGISTERED WALLETS lights on "around the clock" 75.98 (diagrams/C1-s2d.png)
1:17.3  SAY:  "It started on two networks."
1:18.1  [DIAGRAM] C1 s2e: CANTON + DTCC PRIVATE NETWORK, green LIVE chips, green wires draw on over 10 frames, on "two networks" 78.14;
        the token becomes the green packet stream on both live wires, looping through slot 3 (diagrams/C1-s2e.png + look reference
        diagrams/C1-s2e-motion.png)
1:18.9  SAY:  "Then on November 12, DTCC announced plans to bring it to Solana in the second half of 2027."
1:18.9  [RECEIPT] C11 IN, the post (78.95 → 81.1, 2.15 s) R(article): solana.com's own post, 'FINANCE · November 12, 2026 · by Solana → hand:xfade-scale (container-xfade, 0.35s)
        Foundation' + the headline 'DTCC Tokenization Service to Connect with Solana' + its hero art (receipts/C11-headline.png) ·
        treatment: pan (the page shown as an OBJECT: Solana's own post exists, dated the same day; no line is read off it) ·
        [MOTION] lib:motion-3d-pan-1-right fitted to the 2.15 s slot
1:21.1  [RECEIPT] C11 IN, the line (81.1 → 83.3, 2.2 s) R(article): the bullet box under 'Here is what the integration involves:' → hand:xfade-scale (container-xfade, 0.35s)
        (receipts/C11-bullets.png) · treatment: highlight (a settling push onto bullet 1)
1:22.1  [HIGHLIGHT] C11 bullet 1 'The DTCC Tokenization Service will connect with Solana in the second half of 2027.' wipes on
        "announced plans" 82.06, done by 83.2
1:23.3  [DIAGRAM] C1 slot 3 IN, THE MARQUEE (83.3 → 97.0, 13.7 s, the one time the whole diagram is on screen): s3a, the headline SOLANA IS
        ON THE ROADMAP, the live packets running (diagrams/C1-s3a.png) · SPIN candidate (back from the receipt into the diagram, the new
        facet: Solana) → lib:spin-corner-ease-short-lt (SPIN-newfacet, 0.44s)
1:24.2  [DIAGRAM] C1 s3b: the SOLANA tile lights LAST in the purple to green gradient, HOT, its DASHED purple wire draws on over 10 frames,
        NO packets on it ever, on "Solana" 84.20 (diagrams/C1-s3b.png)
1:24.9  [DIAGRAM] C1 s3c: chip PLANNED · SECOND HALF OF 2027 on "the second half" 84.92 (diagrams/C1-s3c.png); never a LIVE chip on
        Solana (guard 1)
1:27.2  SAY:  "So far, DTCC has named just five networks and Solana is one of them."
1:30.2  [DIAGRAM] C1 s3d: STELLAR 2027 and ARC 2027 arrive DIMMED on dashed dim wires, the bracket + 5 NETWORKS NAMED, on "five" 90.16;
        Solana settles to lit (diagrams/C1-s3d.png)
1:31.5  [DIAGRAM] C1 s3e: one pulse on the Solana tile, s3d → s3e → s3d over 18 frames, on "Solana is one of them" 91.50
        (diagrams/C1-s3e.png); one of five, never first or only (guard 2)
1:33.4  [DIAGRAM] C1 s3f0: the 20-firms ring track and its connector from the service, FIRMS SIGNED / FOR THE TOKENIZATION SERVICE, on
        "And" 93.38 (diagrams/C1-s3f0.png); the 20 signed for the SERVICE, never for Solana
1:33.4  SAY:  "And 20 firms have already signed up for that service,"
1:33.7  [DIAGRAM] C1 overlay: the ring fills 0 → 100 % (r60, stroke 14, #9945FF, from 12 o'clock) with the centre number counting 0 → 20
        on "20 firms ... signed up" 93.70 → 96.66
1:34.1  [MUSIC] Bed B row 2, source_in 57.245: the REMIX jump back 8 bars, accent to accent: A3 again, then bar 36's last accent and its
        natural decay → 1:52.1 · subtle, 18.0 dB under VO, -23.1 dB
1:36.7  [DIAGRAM] C1 s3f: the finished ring on 96.66 (diagrams/C1-s3f.png), hold to 97.0
1:37.0  [RECEIPT] C15 IN (97.0 → 101.8, 4.8 s) R(article): the real paragraph of the DTCC go-live release listing the 20 DTC Participants
        (receipts/C15-dtcc-20-firms.png, an 8.3:1 strip set large on a dark card) · treatment: highlight · swap hand:xfade-scale
1:37.1  SAY:  "including Bank of America, Citi, JPMorgan, Morgan Stanley, and Fidelity."
1:37.2  [HIGHLIGHT] C15 the five spoken names wipe one by one on the word: 'Bank of America' 97.16 · 'Citi' 98.56 · 'J.P. Morgan' 99.06 ·
        'Morgan Stanley' 99.96 · 'Fidelity Investments' 101.10 (the page spells J.P. Morgan; any text of ours spells JPMorgan)
1:41.8  [DIAGRAM] C1 slot 4 IN (101.8 → 107.4, 5.6 s) s4a: two REGISTERED WALLET tiles, resting lanes, NO retail or consumer tile (he says
        "isn't JUST retail trading"; diagrams/C1-s4a.png) · swap hand:xfade-scale
1:42.0  SAY:  "Now this isn't just retail trading."
1:44.5  [DIAGRAM] C1 s4b: wallets + lanes lit; overlay: 2 token discs ride the upper lane right, 1 the lower lane left, 1.6 s a pass,
        staggered, on "These tokens move" 104.50 (diagrams/C1-s4b.png + look reference diagrams/C1-s4b-motion.png)
1:44.5  SAY:  "These tokens move between registered institutions and"
1:45.9  [DIAGRAM] C1 s4c: the SAME PROTECTIONS AS THE REAL SHARES badge on "registered" 105.90 (diagrams/C1-s4c.png), hold to the FACE cut
1:47.4  [TRANSITION] cover→face cut-in F3 → hand:film-burn (face-cut, 0.76s)
1:47.4  [FACE] F3 IN → 1:52.0 (107.400-112.033); the picture opens inside "and" (107.14-107.58), as the blackout pass baked it. Picture:
        the Higgsfield background swap if it passes QA, else the original. No captions (4.63 s, under 5 s). No punch-in, no light leak
        (its only join, 111.933, sits 0.10 s from the edge).
1:47.6  SAY:  "the company that holds Wall Street's assets just puts Solana on its roadmap."
1:50.1  [MUSIC] HARD HIT 6: the last accent of the pad (file bar 36) under "puts Solana on its roadmap", then its own decay to the end of
        the chapter: that decay IS the CH2 → CH3 breath (no card). No SFX.
1:52.0  [TRANSITION] face→cover F3 out → hand:film-burn (face-cut, 0.76s)
```

## CH3 - ZELLE (1:52.4-2:53.7, Bed B continues as a carve, card OFF, gear 2)
```
1:52.0  [CHART] C4 state B IN (112.03 → 125.6, 13.57 s), CH3 green: ZELLE lit, the 7 banks resting (brightness .55 at opacity 1, opaque
        bodies), spokes dim, the open dashed guide ring (charts/C4-b-start.png)
        BENCH APPLIED: opens 3.27 s early in the deferred stock slot.
1:52.1  [MUSIC] Bed B row 3, source_in 25.245: the pad starts over from its barest bars (A1, then A2 up to the clip), 3 dB down; it plays on
        under CLIP-1, ducked by the mixer, and runs out over 0.3 s as the clip ends → 2:19.7 · subtle, 20.0 dB under VO, -23.1 dB ·
        HARD HIT 7: the carve change on "Now Zelle" (no card). No SFX.
1:52.4  SAY:  "Now Zelle is the payment network built into more than 2,400 US banks and"
1:55.8  [CHART] C4 B sub-point: the dot field reveals as a circle growing from the ZELLE centre (20 frames) and 2,400+ counts 0 → 2,400 on
        "2,400" 115.84 → 117.82; BANKS AND CREDIT UNIONS at 116.90 (charts/C4-b-field.png)
1:57.6  SAY:  "credit unions and seven of the biggest banks own it."
1:58.9  [CHART] C4 B sub-point: the closed ring draws on clockwise (0.8 s), the banks go rest → lit in the same sweep, spokes light, on
        "seven ... own it" 118.94 → 120.64 (charts/C4-b-ring.png)
2:01.1  SAY:  "In 2025, Zelle moved more than 1.2 trillion dollars and"
2:03.9  [CHART] C4 B sub-point: 1.2T+ counts 0.0 → 1.2 on "1.2 trillion" 123.92 while the 2,400+ block dims to 36 %; SENT IN 2025 at
        124.84 (charts/C4-b-payoff.png), hold to 125.6
2:05.6  [RECEIPT] C14 IN (125.6 → 129.75, 4.15 s) R(article): the real Early Warning release on Zelle's 2025 results (February 11, 2026),
        its stat bullets (receipts/C14-ews-zelle-stats.png) · treatment: highlight · swap hand:xfade-scale · ACCOUNTS, never users (guard 3)
2:06.6  SAY:  "100 million accounts use it in a single month."
2:06.6  [HIGHLIGHT] C14 'A record 100 million bank and credit union accounts used Zelle in December' wipes on "100 million" 126.58
        (the 1.2 trillion bullet stays readable above it)
2:09.8  [RECEIPT] C12 IN, the recap (129.75 → 134.1, 4.35 s) R(article): solana.com's 'Day 1 at Breakpoint 2026: Mainnet 1.0, Zelle, and → hand:xfade-scale (container-xfade, 0.35s)
        London's Crypto Moment' with its hero photo of the Zelle-branded stage (receipts/C12-headline.png; no Highlights bullet and no
        1.25 million in frame) · treatment: pan (the recap shown as an OBJECT: the event happened, on Solana's stage) ·
        [MOTION] lib:motion-3d-orbit-2-right-up fitted to the 4.35 s slot (not C11's pan)
2:09.9  SAY:  "Then on November 16, 2026,"
2:10.7  [RECEIPT] C12 sub-point: event chip 'NOVEMBER 16, 2026 · BREAKPOINT, LONDON' on "November" 130.70 (the EVENT day he says; the page
        itself is dated November 18, so the chip never labels the page)
2:13.3  SAY:  "Zelle's Alex Lang walked into Solana's main stage in London."
2:14.1  [RECEIPT] C12 IN, the paragraph (134.1 → 138.48, 4.38 s) R(article): the body paragraph 'Owned by seven of the largest US banks ... → hand:xfade-scale (container-xfade, 0.35s)
        It is now building ZelleUSD ... on Solana' (receipts/C12-paragraph.png) · treatment: highlight
        BENCH APPLIED: C12 holds the deferred London stock slot (136.10-139.48), so the recap splits in two.
2:15.5  [HIGHLIGHT] C12 'It is now building ZelleUSD ... on Solana' wipes on "Solana's" 135.52, done by 136.8 (building, never live)
2:18.5  [RECEIPT] CLIP-1 LEAD-IN → 2:19.5: the clip's FIRST frame held as a still (Alexandra Lang on stage, its burned caption band
        'Alexandra Lang, Zelle · Solana Breakpoint, London · November 16, 2026 / announcing what Zelle is building, no launch date')
        under the set-up line "Here's what she said." from 138.48 · treatment: push (a 1.0 s held still) · swap hand:xfade-scale
2:18.5  SAY:  "Here's what she said."
2:19.5  [INSERT] CLIP-1 SPLICED CLIP, 5.0 s: the spine PAUSES in the trough after "said." (139.48 → 139.64; the dry-run snaps about
        139.43; lint-pause-silence on the source spine first) and assets/clip-inserts/CLIP-1-lang-zelle-solana.mp4 plays FULL-FRAME with
        Alexandra Lang's (Zelle, VP of Digital Asset Partnerships and Strategy) OWN voice: "Solana is a partner we chose because we're
        here to deliver payments at scale." (baked into the VO track by scripts/bake_clip_insert.py, card_pauses node) · its burned
        context caption · Mike never reads her words · [TRANSITION] insert-in / insert-out → hand:fade (insert-in, 0.50s)
2:19.5  [DUCK] HARD HIT 8: Bed B ducks 14 dB under CLIP-1 by itself (bed-duck-expr.py / mix_music.py read the paused-spine sidecar; no
        automation row is written); no SFX, no bed change, no hit under her voice; the pad re-enters on the first word after the clip
2:19.5  [RECEIPT] CLIP-1 LEAD-OUT → 2:21.6: the clip's LAST frame held as a still under the resume line "That isn't a crypto company
        talking." (139.64 → 141.62) · treatment: push (a held still, slow push)
2:19.6  SAY:  "That isn't a crypto company talking."
2:19.7  [MUSIC] Bed B row 4, source_in 62.845: the re-entry as a 0.15 s swell 0.4 s before the bar-31 line (pinned to the first word after
        the clip), the last 5 bars of A3, then bar 36's accent and decay → 2:32.1 · subtle, 18.0 dB under VO, -23.1 dB
2:21.6  [CHART] C4 state C IN (the slot 139.48 → 144.8; the ring shows from 141.62 after the lead-out), CH3 green: the closed ring, both → hand:xfade-scale (container-xfade, 0.35s)
        stats at 36 % (charts/C4-c-ring.png) · the third and last C4 state, a deliberate callback (CONTAINER SCATTER justified)
2:21.8  SAY:  "It's the payment network of America's biggest banks."
2:23.1  [CHART] C4 C sub-point: ONE pulse, ring stroke 6 → 10 and every disc hot over 18 frames, on "America's" 143.10
        (charts/C4-c-pulse.png), back to the ring, hold to 144.8
2:24.8  [CHART] ZLUSD-CARD IN (144.8 → 152.5, 7.7 s), CH3 green: header WHAT ZELLE IS BUILDING + the dashed ghost of the coin
        (charts/ZLUSD-CARD-start.png) · swap hand:xfade-scale
2:25.1  SAY:  "So here's what they're building."
2:26.7  SAY:  "Zelle has its own digital dollar called ZelleUSD backed one to one by real dollars."
2:27.5  [CHART] ZLUSD sub-point: the coin spins up as ONE layer (2 turns, decelerating, face-on by ~148.3), its halo on, on "digital"
        147.52 (charts/ZLUSD-CARD-coin.png)
2:28.9  [CHART] ZLUSD sub-point: ZELLEUSD rises 16 px into place on "ZelleUSD" 148.94 (charts/ZLUSD-CARD-name.png)
2:30.6  [CHART] ZLUSD sub-point: 1 TO 1 WITH US DOLLARS slides in from the left on "one" 150.64 (charts/ZLUSD-CARD-peg.png)
2:31.1  [CHART] ZLUSD sub-point: ISSUED BY ANCHORAGE DIGITAL BANK on "to one by" 151.12
2:31.5  [CHART] ZLUSD sub-point: UNVEILED JUNE 11, 2026 on "real" 151.50 (charts/ZLUSD-CARD-payoff.png), hold to 152.5; no supply figure, no
        chain on the coin, no launch date
2:32.1  [MUSIC] Bed B row 5, source_in 9.245: the INTRO DRONE (bars 4-11), a low F pulsing every half second, on its own gain → 2:47.6 ·
        dip, 22.0 dB under VO, remotion_gain -16.8 dB, the lowest seat of the video · HARD HIT 9: the pad ends on its decay and the
        drone sits alone under WB1. No SFX in the music.
2:32.3  [WHOOSH] transition_rapid_whoosh-tight (transition_rapid_whoosh-tight.wav, mood_class neutral, attack 0.18 s, measured tail 0.24 s
        to the file end) file start 152.32: its peak on WB1's sheet entry 152.50, gone by 152.74, inside the breath 152.28-152.72, never
        over "dollars." or "Picture" MIX GAIN -12 dB
2:32.5  [WHITEBOARD] WB1 IN (152.5 → 173.7, 21.2 s) assets/whiteboard/WB1.mp4 (from: 0.00), comp SolanaWB1, the Zelle money flow, full frame,
        pen mograph-solana on black, one continuous row (no FACE, no pause, no clip inside) · the sheet comes in over 11 frames and goes
        out over 0.3 s from 173.40 (bucket 3 container move) → hand:paper-sheet (container-xfade, 0.37s) · 18 draw-on cues from assets/whiteboard/WB1.cues.md below
        (its idle motion carries no SFX; the 2 badge stamps carry the only sounds)
2:32.7  SAY:  "Picture a dollar sitting in a US bank."
2:33.1  [WHITEBOARD] WB1 cue 1: a dollar coin disc pops in at the left on "dollar" 153.06
2:33.9  [WHITEBOARD] WB1 cue 2: the tile US BANK ACCOUNT lights under the coin on "US" 153.94
2:35.1  SAY:  "The plan is it becomes ZelleUSD."
2:35.3  [WHITEBOARD] WB1 cue 3: the tag THE PLAN on "plan" 155.26
2:36.3  [WHITEBOARD] WB1 cue 4: the second tile lights and the coin slides to it along a dotted link on "becomes" 156.28
2:36.7  [WHITEBOARD] WB1 cue 5: the name ZELLE NETWORK, the coin flips to ZLUSD, on "ZelleUSD" 156.68
2:38.0  SAY:  "It travels across Solana and it lands in another country."
2:38.2  [WHITEBOARD] WB1 cue 6: the purple to green arc draws on and the coin rides it on "travels" 158.18
2:38.9  [WHITEBOARD] WB1 cue 7: SOLANA names the arc on "Solana" 158.90
2:39.9  [WHITEBOARD] WB1 cue 8: the coin lands at the far end, the end node rings once, on "lands" 159.90
2:40.3  [WHITEBOARD] WB1 cue 9: the tile ANOTHER COUNTRY on "another" 160.32 (no country named, guard 3)
2:41.0  SAY:  "And on stage, they tested a private transfer."
2:42.5  [WHITEBOARD] WB1 cue 10: a second dollar coin pops on the bank tile on "tested" 162.50
2:43.0  [WHITEBOARD] WB1 cue 11: the tag PRIVATE TRANSFER; the second coin flips to ZLUSD and rides to the arc's middle on "private" 163.00
2:44.4  SAY:  "The public can't see the amount, but the bank and"
2:44.4  [WHITEBOARD] WB1 cue 12: the plate PUBLIC VIEW (a struck eye) under the stopped coin on "public" 164.42
2:45.5  [WHITEBOARD] WB1 cue 13: HIDDEN snaps on and its padlock closes on "amount" 165.52 (no amount, no figure)
2:46.5  [WHITEBOARD] WB1 cue 14: the small tile THE BANK lights, a dim eye in it, on "bank" 166.46
2:47.0  SAY:  "Zelle's network operator still can."
2:47.0  [WHITEBOARD] WB1 cue 15: the small tile ZELLE NETWORK OPERATOR lights on "Zelle's" 167.02
2:47.6  [MUSIC] Bed B row 6, source_in 24.745: sample-continuous with the drone (the mixer merges them), the gain steps back to the body
        seat over 167.60-168.10 and the pad lifts out of the drone at the bar-12 line 168.10 → 2:58.1 · subtle, 21.0 dB under VO, -23.1 dB
2:48.1  [MUSIC] HARD HIT 10: the pad lifts out of the drone exactly as the file plays it, into "But just remember". No SFX.
2:48.3  [WHITEBOARD] WB1 cue 16: both eyes turn green and pulse, a green VISIBLE plate under each tile, a dashed sight line from each
        down to the coin, on "still (can)" 168.26 (the beat's one highlight)
2:49.2  SAY:  "But just remember, this is still being built and tested."
2:50.8  [WHITEBOARD] WB1 cue 17: the badge stamps on, bottom centre, IN TESTING, on "still" 170.78 (the plate lands 170.94)
2:50.9  [ACCENT] accent-timpani-clicker-01-a (accents/accent-timpani-clicker-01-a.wav, mood_class neutral, attack 0.05 s, measured tail 1.95 s
        to -40 dB) file start 170.89, its hit ON the plate landing 170.94, seated well under the VO MIX GAIN -20 dB
2:52.3  SAY:  "There's no launch day yet."
2:52.3  [WHITEBOARD] WB1 cue 18: the badge grows its second line, NO LAUNCH DATE, on "There's" 172.32 (crisp 172.49); the finished scene
        holds to the sheet's exit at 173.40 (it reads DATE: Whisper's "day" is a probable mishear)
2:52.5  [ACCENT] accent-timpani-clicker-01-b (accents/accent-timpani-clicker-01-b.wav, mood_class neutral, attack 0.06 s, measured tail 1.8 s
        to -40 dB) file start 172.43, its hit ON the line-2 landing 172.49 MIX GAIN -20 dB
```

## CH4 - THE CHIPS ON THE TABLE (2:53.7-3:47.3, Bed B continues as a carve, card OFF, gear 2 to 3)
```
2:53.7  [CHART] C5 IN (173.7 → 186.4, 12.7 s), CH4 green: the table, the DTCC + ZELLE discs down (H0's discs, purple, PLANNED / BUILDING → hand:paper-sheet (container-xfade, 0.30s)
        tags), 4 dashed slots numbered 1 to 4, the panel empty (charts/C5-s0-table.png) · swap hand:xfade-scale out of the whiteboard
        BENCH APPLIED: opens 3.95 s early on the empty table in the deferred stock slot.
2:53.7  SAY:  "And they're not alone."
2:54.9  SAY:  "Four more chips already on the table."
2:58.0  [CHART] C5 slot 1: chip 1 drops into slot 1 (from 60 px above, 10 frames, a 3 px settle), the slot HOT, the panel shows the ETF
        ring track, on "First" 177.96 (charts/C5-s1-drop.png)
2:58.0  SAY:  "First, ETFs."
2:58.1  [MUSIC] Bed B row 7, source_in 89.245: the MID BUILD, all 8 bars, one low drum hit on every bar line → 3:14.1 · subtle, 19.6 dB
        under VO, remotion_gain -24.6 dB · HARD HIT 11, the one step up of the body: the drum enters on "First". No SFX (the drum IS the
        chip's hit; a kit hit 0.2 s after it would flam).
2:58.8  [CHART] C5 sub-point: the gloss 'ETF = a fund you buy in a brokerage account' under the ring on "ETFs" 178.76
2:59.8  SAY:  "More than 1.3 billion dollars has gone into US spot Solana funds since they launched."
3:00.3  [CHART] C5 sub-point: the ring fills and 1.38B counts 0.00 → 1.38 (B fixed) on "1.3 billion" 180.28 → 181.74; NET INFLOW at 181.74
        (charts/C5-s1-count.png); never RECORD, never POURING IN (guard 5)
3:03.0  [CHART] C5 sub-point: US SPOT SOL FUNDS · SINCE LAUNCH on "US" 182.98; THROUGH DECEMBER 11, 2026 at 183.48; the chip MORGAN
        STANLEY SOLANA TRUST · JULY 28, 2026 at 184.46 (charts/C5-s1-payoff.png), hold to 186.4
3:06.4  [RECEIPT] C17 IN (186.4 → 190.2, 3.8 s) R(other): the real Farside SOL fund flow table, its ticker header (BSOL VSOL FSOL TSOL SOEZ
        MSOL GSOL) and the Total row 1,384 through 11 Dec 2026 (receipts/C17-farside-sol-total.png) · treatment: push (a figure table
        read off the screen: push in on the Total row; the type is small at a 16:9 fit) · swap hand:xfade-scale · [VERIFY] re-pull on
        capture day: the total must still read above 1,300
3:06.7  SAY:  "And Morgan Stanley launched its own in July of 2026."
3:06.8  [RECEIPT] C17 sub-point: the code chip 'MORGAN STANLEY SOLANA TRUST (MSOL) · JULY 28, 2026' lands on "Morgan" 186.84 (never "the
        first US bank"; only Bitwise and Morgan Stanley are named by us)
3:10.2  [CHART] C5 slot 2 IN (190.2 → 215.3, 25.1 s, a new tile about every 8 s): the table back, chip 1 lit (not hot), chip 2 drops into
        slot 2 (hot), the panel = the SOL disc, on "Second" 190.26 (charts/C5-s2-drop.png) · swap hand:xfade-scale
3:10.3  SAY:  "Second, 24 public companies now hold SOL on their balance sheet."
3:11.6  [CHART] C5 sub-point: 24 small discs fan out from the SOL disc to their two rings (8 + 16, staggered), 24 counts 0 → 24 on "24
        public companies" 191.58; PUBLIC COMPANIES at 192.36 (charts/C5-s2-count.png)
3:14.1  [MUSIC] Bed B row 8, source_in 43.245: back to the pad on the bar line, the last 7 bars of A2 and all of A3 → 3:44.1 · subtle,
        18.5 dB under VO, -23.1 dB
3:15.2  SAY:  "Around 18.8 million SOL in total."
3:15.6  [CHART] C5 sub-point: 18.8M SOL counts 0.0 → 18.8 on "18.8 million" 195.56; ON THEIR BALANCE SHEETS at 196.88; DECEMBER 13, 2026 at
        197.36 (charts/C5-s2-payoff.png) · [VERIFY] the numbers he SAID stay on the tile, dated, even if a render-day pull drifts
3:18.7  [CHART] C5 sub-point: chip 3 drops (hot, its own small LIVE chip), the panel swaps to the USDPT coin, WESTERN UNION + USDPT · ITS
        DIGITAL DOLLAR by 199.94, on "Third" 198.70 (charts/C5-s3-drop.png)
3:18.7  SAY:  "Third, Western Union."
3:20.9  SAY:  "Its digital dollar has been live on Solana since May of 2026."
3:22.2  [CHART] C5 sub-point: LIVE ON SOLANA SINCE MAY 4, 2026 pops in (opacity), its dot pulses twice, on "live" 202.22
        (charts/C5-s3-live.png); LIVE is true of Western Union only (guard 1)
3:25.3  [CHART] C5 sub-point: the dotted link draws from the USDPT coin down to the ZELLE disc (14 frames), ZELLE lights PURPLE, the chip
        SAME ISSUER: ANCHORAGE DIGITAL BANK, on "Issued" 205.26 (charts/C5-s3-issuer.png)
3:25.3  SAY:  "Issued by Anchorage Digital, the same bank behind Zelle's."
3:29.2  SAY:  "And fourth, more than 1.1 million holders already hold tokenized real"
3:29.5  [CHART] C5 sub-point: chip 4 drops (hot), the link gone, ZELLE back to resting, the holders dot disc fills from the centre, on
        "fourth" 209.54 (charts/C5-s4-drop.png)
3:30.7  [CHART] C5 sub-point: 1.1M+ counts 0.0 → 1.1 on "1.1 million" 210.68; HOLDERS at 211.64; REAL-WORLD ASSETS ON SOLANA at 213.54;
        DECEMBER 13, 2026 at 214.12 (charts/C5-s4-payoff.png); holders, never a dollar record (guard 5)
3:33.9  SAY:  "world assets on Solana."
3:34.5  [CHART] C5 sub-point: the pull back to the full table: the panel goes (1 → 0.96), the row glides up to y476, the labels ANNOUNCED
        / ALREADY ON THE TABLE, DTCC + ZELLE purple, chip 4 lit, on "on Solana" 214.52 (charts/C5-full.png), hold to 215.3
3:35.3  [RECEIPT] C18 IN (215.3 → 220.4, 5.1 s) R(other): the real solana.com Alpenglow page header: 'Live on Mainnet', 'Alpenglow', '~150ms → hand:xfade-scale (container-xfade, 0.35s)
        Target finality, down from 12.8 seconds' (receipts/C18-alpenglow-live.png) · treatment: pan (the upgrade's own page shown as an
        OBJECT under "the network itself just got an upgrade called Alpenglow": it exists, it is live; no line is read off it) ·
        [MOTION] lib:motion-3d-pan-2-left fitted to the 5.1 s slot (C12's orbit sits between the two pans)
        BENCH APPLIED: opens 2.7 s early in the deferred stock slot.
3:35.3  SAY:  "And the network itself just got an upgrade called Alpenglow."
3:40.4  [CHART] C7 IN (220.4 → 227.15, 6.75 s), CH4 green: header, the green LIVE chip ALPENGLOW · LIVE ON MAINNET OCTOBER 21, 2026, the empty
        track, BARS DRAWN TO SCALE (charts/C7-start.png) · MELT candidate (the page's 12.8 seconds reforms into the bar) → lib:melt-rgb-short-4 (MELT-transform, 0.44s)
3:40.5  SAY:  "A transaction used to take around 13 seconds to become final."
3:41.7  [CHART] C7 sub-point: the purple bar grows 0 → 1500 px on "around 13 seconds" 221.74; BEFORE ALPENGLOW at 221.74, AROUND 12.8 S at
        222.10 (charts/C7-before.png; Mike's gate ruling: print 12.8, AROUND kept)
3:44.1  [MUSIC] Bed B row 9, source_in 89.245: the MID BUILD a second time (bars 44-51), 3 s inside CH4, through the line-up → 4:00.1 ·
        subtle, 19.6 dB under VO, -24.6 dB · HARD HIT 12: the drum hits return under "The new target". No SFX.
3:44.4  SAY:  "The new target is around 150 milliseconds."
3:44.5  [CHART] C7 sub-point: the bar shrinks 1500 → 18 px (to scale, 24 frames) crossing purple → green, the dashed ghost of the old
        length behind it, the old labels to 36 %, on "new target" 224.48 → 225.28
3:45.3  [CHART] C7 sub-point: AROUND 150 MS · TARGET comes in as one block on "around 150" 225.28 (charts/C7-payoff.png); TARGET stays on
        the bar (guard 6); hold to 227.15
```

## CH5 - SET TO EXPLODE (3:47.3-4:41.5, Bed B continues and rises to the close, card OFF, gear 3)
```
3:47.2  [DIAGRAM] C6 state A IN (227.15 → 239.6, 12.45 s) the animated timeline, CH5 purple to green: header + legend, no rail
        (diagrams/C6-start.png) · SPIN candidate (from the one upgrade to the whole timeline) → lib:spin-corner-ease-short-lb (SPIN-newfacet, 0.44s)
3:47.3  SAY:  "So line it all up."
3:47.4  [DIAGRAM] C6 sub-point: the rail draws left → right on "line it all up" 227.44 → 228.08 (diagrams/C6-rail.png)
3:48.9  [DIAGRAM] C6 sub-point: rungs 1 BITWISE BSOL STARTS TRADING (OCTOBER 28, 2025) and 3 MORGAN STANLEY SOLANA TRUST (JULY 28, 2026) land
        together, SOLID green + LIVE, on "The funds are live" 228.90 (diagrams/C6-funds.png)
3:48.9  SAY:  "The funds are live."
3:50.5  [DIAGRAM] C6 sub-point: rung 2 WESTERN UNION USDPT (MAY 4, 2026) on "Western Union's dollar" 230.46 (diagrams/C6-wu.png)
3:50.5  SAY:  "Western Union's dollar is live."
3:52.6  [DIAGRAM] C6 sub-point: rung 4 ALPENGLOW (OCTOBER 21, 2026) on "The upgrade" 232.58 (diagrams/C6-alpenglow.png)
3:52.6  SAY:  "The upgrade is live."
3:54.2  [DIAGRAM] C6 sub-point: rung 5 ZELLEUSD ON SOLANA · BUILDING · NO DATE, OUTLINED purple, on "Zelle is building" 234.22
        (diagrams/C6-zelle.png)
3:54.2  SAY:  "Zelle is building."
3:55.5  SAY:  "And DTCC is planned for the second half of 2027."
3:55.6  [DIAGRAM] C6 sub-point: rung 6 DTCC ON SOLANA · PLANNED · SECOND HALF OF 2027, OUTLINED, on "DTCC" 235.62 (diagrams/C6-dtcc.png);
        overlay: a glowing packet travels the rail 235.62 → 237.40 and STOPS just before the first outlined rung, then pulses slowly to
        239.6 (look reference diagrams/C6-dtcc-motion.png); LIVE never touches Zelle or DTCC (guard 1)
3:59.6  [RECEIPT] C19 IN (239.6 → 246.1, 6.5 s) R(other): the REAL CoinGecko SOL price chart, 3M view, cropped to the chart, never restyled
        (receipts/C19-coingecko-sol-3m.png); our two markers ride on it · treatment: push (a figure read off the screen: push toward the
        two markers) · swap hand:xfade-scale · LOAD-BEARING [VERIFY]: SOL must still sit under its November 12 price (83.24) on capture
        day; the VO says no number, the chart carries it (guard 7); cue off "interestingly" 240.10, never off the collapsed "SOL"
3:59.8  SAY:  "And interestingly, SOL is actually trading lower than the day DTCC"
4:00.1  [MUSIC] Bed B row 10, source_in 137.245: the BRIDGE (bars 68-75), then its own dead stop → 4:17.5 · subtle, 18.8 dB under VO,
        -23.1 dB · HARD HIT 13: the file's two hits at 240.10 and 241.11, on "interestingly" and the pause after it, then the bed sinks to
        a low drone under "The whole market is down". No SFX (the bridge IS the comedown).
4:00.1  [RECEIPT] C19 sub-point: marker 1 'NOVEMBER 12, 2026' lands on the chart on "interestingly" 240.10
4:02.4  [RECEIPT] C19 sub-point: marker 2 (the capture day) on "lower" 242.42; the push settles between the two markers
4:04.4  SAY:  "made its announcement."
4:06.1  [RECEIPT] C19B IN (246.1 → 247.6, 1.5 s flash) R(other): the real TradingView crypto heatmap, Performance 1M, BTC / ETH / SOL → hand:xfade-scale (container-xfade, 0.35s)
        readable, one glance of red (receipts/C19B-tradingview-heatmap-1m.png) · treatment: push (a flash under 2 s) · [VERIFY] the
        figures drift from DATA.md; the VO says no number
4:06.2  SAY:  "The whole market is down."
4:07.6  [CHART] C5 callback IN (247.6 → 254.3, 6.7 s): the full chips table with the gradient table edge, a slow push 1.00 → 1.06 on the → hand:xfade-scale (container-xfade, 0.35s)
        centre of the row across the slot, nothing new to read (charts/C5-callback.png) · the third C5 slot, a deliberate callback
        (CONTAINER SCATTER justified) · never POURING IN (guard 5)
        BENCH APPLIED: holds through the deferred stock slot (250.45-254.3).
4:07.7  SAY:  "And that's exactly when smart money builds."
4:08.1  [MUSIC] HARD HIT 14: the bridge's two hits on "exactly" (248.10) and "smart" (249.12), then the drone rises. No SFX (the file
        hits by itself).
4:10.5  SAY:  "When the price is down and nobody is paying attention."
4:14.3  [DIAGRAM] C6 state B IN (254.3 → 258.3, 4.0 s): every rung lit, the planned rungs STAY OUTLINED but now glow; overlay: the packet → hand:xfade-scale (container-xfade, 0.35s)
        resting at the DTCC rung, a slow pulse; hold to the FACE (diagrams/C6-lit.png + look reference diagrams/C6-lit-motion.png) · no
        text quotes the line, so "The chips" against "All the chips" stays off screen
4:14.5  SAY:  "The chips are being put down."
4:16.1  [MUSIC] HARD HIT 15, THE VIBE CUT (the one in this video): the file's own DEAD STOP on the tail of "down" (256.11), then 2.0 s of
        composed silence under "Everything is being put in place." Nothing plays in the silence: no SFX, no riser, no duck row (the music
        stops by itself).
4:16.3  SAY:  "Everything is being put in place."
4:17.5  [MUSIC] Bed B row 11, source_in 154.645: sample-continuous with the bridge (merged), the gain steps to the peak seat INSIDE the
        silence (257.50-258.00) → 4:22.1 · aggressive, 16.0 dB under VO, remotion_gain -26.5 dB
4:18.1  [MUSIC] HARD HIT 16, THE DROP: the final peak of the file out of the silence at 258.10, 0.2 s before the cut to the conviction face:
        the one rise of the video. No SFX layered: a kit hit here would land on the tail of "place", the line's last word.
4:18.3  [TRANSITION] cover→face cut-in F4 → hand:film-burn (face-cut, 0.76s)
4:18.3  [FACE] F4 IN → 4:23.2 (258.300-263.233) the locked conviction line, said "year", singular: any on-screen text quotes "year".
        The original footage (the swap covers F1 to F3 only). No captions (4.93 s, under 5 s). No punch-in, no light leak (its only join,
        263.033, sits 0.20 s from the edge).
4:18.3  SAY:  "And I believe Solana is set to explode in the coming year."
4:22.1  [MUSIC] Bed B row 12, source_in 171.245: RIGHT-ALIGNED to the last word: bar 79 out, bar 85 in, bars 85-93, then the ENDING bar →
        4:41.5 · aggressive, 16.0 dB under VO, -26.5 dB
4:23.2  [TRANSITION] face→cover F4 out → hand:film-burn (face-cut, 0.76s)
4:23.2  [CONTAINER] CTA-LIKE-COMMENT IN (263.23 → 268.9, 5.67 s) CTA card A, dark with the Solana gradient edge: s1, YOUR TURN with the
        LIKE and COMMENT pills unlit and the question ghosted (card-slides/CTA-LIKE-COMMENT-s1.png) · swap hand:xfade-scale
4:23.4  SAY:  "So click that like button and comment below."
4:24.1  [CONTAINER] CTA s2: the LIKE pill lights on "like" 264.08 (card-slides/CTA-LIKE-COMMENT-s2.png)
4:24.1  [ACCENT] pop-1 (kinetic-text/pop-1.mp3, mood_class neutral, attack 0.40 s, measured tail 0.15 s to -40 dB) file start 263.68, its pop
        ON the pill 264.08 MIX GAIN -16 dB
4:25.3  [CONTAINER] CTA s3: the COMMENT pill lights on "comment" 265.28 (card-slides/CTA-LIKE-COMMENT-s3.png)
4:25.3  [ACCENT] pop-1 (kinetic-text/pop-1.mp3, mood_class neutral, attack 0.40 s, measured tail 0.15 s to -40 dB) file start 264.88, its pop
        ON the pill 265.28 MIX GAIN -16 dB
4:26.2  SAY:  "And tell me where you think Solana goes from here."
4:26.4  [CONTAINER] CTA s4: 'Where does Solana go from here?' types on from "tell" 266.38 (card-slides/CTA-LIKE-COMMENT-s4.png, the same
        pixels as the base card-slides/CTA-LIKE-COMMENT.png), hold to 268.9; no price, no target (guard 7)
4:28.9  [CONTAINER] END-CARD-COMMUNITY IN (268.9 → 279.5, 10.6 s) End card B, dark with the gradient edge: GET INVOLVED, 'Join the
        community', the community icon, the lower-third ghosted (card-slides/END-CARD-COMMUNITY-s1.png); a slow push across the hold so
        the card never sits dead · swap hand:xfade-scale · no superlative printed, no price, no tier
        BENCH APPLIED: holds through the deferred stock slot (276.15-279.5).
4:29.0  SAY:  "And click that link in the description if you want to get involved with one of"
4:29.4  [CONTAINER] END-CARD lower-third 'LINK IN THE DESCRIPTION' slides in from the left on "click that link" 269.36 (the transparent
        overlay card-slides/END-CARD-COMMUNITY-lower-third.png over 8 frames, settling on the s2 look card-slides/END-CARD-COMMUNITY-s2.png,
        the same pixels as the base card-slides/END-CARD-COMMUNITY.png)
4:29.4  [WHOOSH] fast-swoosh (kinetic-text/fast-swoosh.wav, mood_class neutral, attack 0.25 s, measured tail 0.25 s to -40 dB) file start
        269.11, its peak ON the slide-in 269.36 MIX GAIN -16 dB
4:33.4  SAY:  "the most successful by many metrics,"
4:36.2  SAY:  "one of the most successful crypto communities ever."
4:39.5  [TRANSITION] cover→face cut-in F5 → hand:film-burn (face-cut, 0.76s)
4:39.5  [FACE] F5 IN → 4:41.5 EOF (279.500-281.467), the sign-off, running to the end of the spine. The original footage. No captions
        (1.97 s). No punch-in, no light leak (its only join, 281.233, sits 0.23 s from the end).
4:39.6  SAY:  "And I'm gonna catch you guys later."
4:41.1  [MUSIC] HARD HIT 17: the ending bar, its stroke on "catch" (280.12) and the BANG (file 190.255) on "later" at 281.11; the video ends
        0.36 s after it. No SFX (the file hits by itself).
4:41.5  [END] the video ends ON the sign-off face at 281.467: no out-transition, nothing after the line (the end card already played
        under the CTA).
```

---

## SFX layer (summary; every row above names its file, mood_class and measured tail)
Fewer, bigger hits: the MUSIC-PLAN carves the music itself to hit on the key words (17 hard hits: Wall, Zelle, explode, the card, First,
interestingly, exactly / smart, the dead stop, the drop, later), so the kit is used only where the music does nothing.
- PLACED (9 rows): `card-impact-layered.wav` (epic) on the CH2 card · `knock-pop.wav` (neutral) on the two keyword pops, BUILDING and
  4 DAYS LATER · `transition_rapid_whoosh-tight.wav` (neutral) into WB1 · `accent-timpani-clicker-01-a.wav` / `-01-b.wav` (neutral) on
  WB1's two badge stamps · `pop-1.mp3` (neutral) x2 on the CTA pills · `fast-swoosh.wav` (neutral) on the end card's lower-third.
- No `dark` sound anywhere (a bullish video: the bed is energetic in CH1, subtle then rising after it).
- CONSIDERED, LEFT OUT (one line each):
  - more impacts / booms (`Impact_Hit_01-*`, `Boom - Big Reveal*`): every big reveal (the C1 Solana tile 84.20, the CH1 drop, the conviction
    drop) lands mid-line or on a word where the music file already hits.
  - risers (`risers/`, `Riser Sound Effect*`, `ding/rising-dramatic-riser-sfx.mp3`): into the card one would peak over "fits together.",
    and the 2 s before the final drop is the file's composed silence the MUSIC-PLAN keeps silent.
  - braams (`braams/`, epic): the one candidate is "4.7 quadrillion dollars of transactions." over C3 B, but a braam needs a spine pause
    of about 3.5 to 4 s and the delivered cut already measures about 4:48 against Mike's 4:30 ceiling; the body is his "subtle" bed too.
  - downshifters (`downshifters/`, tense): "SOL is actually trading lower" is the natural beat, but the bridge of Bed B does that
    comedown itself (two hits, then the low drone); a 13 to 15 s downlifter would double it under the VO.
  - drones (`drones/`, tense): under WB1 Bed B already plays its own intro drone at the lowest seat.
  - dings / stingers (`ding/`): `dramatic-shocked` is dark and `sudden-shock` tense, the wrong register; a ding per C5 chip was weighed,
    but the mid build's drum hit already marks chips 1 and 2, and a ding on 3 and 4 only would read uneven.
  - cash registers (hype): the money count-ups (114T, 4.7 QUADRILLION, 1.2T+, 1.38B) sit on the spoken numbers, and a ka-ching reads
    comedic in the "Wall Street's plumbing" register.
  - reactions (`MGS Alert.mp3`, `WAIT WHAT`), `halloween-2022`: meme register / wrong theme.
  - tension builders and textures: no such folder in the kit (tension builds = the risers folder, considered above).

## Orphan reconciliation (every file in assets/, PLACED or BENCH / REJECTED)
Source files (.html / .py / .css / .json / .md / .txt) are exempt as comp inputs (comp-build §10): charts/*.html, charts/_build.py,
charts/_chart_c5.py, charts/_charts_t1.py, charts/_charts_t2.py, charts/_kit.py, diagrams/C1.html, diagrams/C6.html,
diagrams/_state-cues.md, slide-sources/containers.html, slide-sources/_shot.py, whiteboard/WB1.brief.md, whiteboard/WB1.cues.md,
charts/*.spec.md, VISUAL-QA.json, broll-images.json, face-swap/windows.json, face-swap/swap-prompt.txt, face-swap/backdrop-reference-studio.gen.json.

**PLACED:**
- img (2): IMG-1-half-built-dollar-coin.png @0:29.2 · IMG-2-glass-blocks-locking.png @0:43.3.
- receipts (12): C9-dtcc-solana-headline.png @0:13.0 · C13-breakpoint-stage-wide.png @0:24.6 · C11-headline.png @1:18.9 ·
  C11-bullets.png @1:21.1 · C15-dtcc-20-firms.png @1:37.0 · C14-ews-zelle-stats.png @2:05.6 · C12-headline.png @2:09.8 ·
  C12-paragraph.png @2:14.1 · C17-farside-sol-total.png @3:06.4 · C18-alpenglow-live.png @3:35.3 · C19-coingecko-sol-3m.png @3:59.6 ·
  C19B-tradingview-heatmap-1m.png @4:06.1.
- clip-inserts (1): CLIP-1-lang-zelle-solana.mp4 @2:19.5 (+ its first and last frames as the lead-in / lead-out stills).
- whiteboard (1): WB1.mp4 @2:32.5.
- title-slides (1): title-card-ch2.png @0:46.1.
- card-slides (9): CTA-LIKE-COMMENT-s1.png @4:23.2 · CTA-LIKE-COMMENT-s2.png @4:24.1 · CTA-LIKE-COMMENT-s3.png @4:25.3 ·
  CTA-LIKE-COMMENT-s4.png @4:26.4 · CTA-LIKE-COMMENT.png (the base, byte-identical to s4: placed through the s4 row) ·
  END-CARD-COMMUNITY-s1.png @4:28.9 · END-CARD-COMMUNITY-lower-third.png @4:29.4 (the slide-in overlay) · END-CARD-COMMUNITY-s2.png @4:29.4
  (the settled look) · END-CARD-COMMUNITY.png (the base, byte-identical to s2: placed through the s2 row).
- diagrams, Type 2 swap stills (29: C1 x21, C6 x8), each on its state row: C1-s1a.png · C1-s1b.png · C1-s1c.png · C1-s1d.png · C1-s1e.png · C1-s1f.png ·
  C1-s2a.png · C1-s2b.png · C1-s2c.png · C1-s2d.png · C1-s2e.png · C1-s3a.png · C1-s3b.png · C1-s3c.png · C1-s3d.png · C1-s3e.png ·
  C1-s3f0.png · C1-s3f.png · C1-s4a.png · C1-s4b.png · C1-s4c.png · C6-start.png · C6-rail.png · C6-funds.png · C6-wu.png ·
  C6-alpenglow.png · C6-zelle.png · C6-dtcc.png · C6-lit.png.
- diagrams, LOOK REFERENCES for the comp's motion overlays (named on their rows, never swap bases): C1-s1c-motion.png · C1-s2c-motion.png ·
  C1-s2e-motion.png · C1-s4b-motion.png · C6-dtcc-motion.png · C6-lit-motion.png.
- charts, Type 1 ANIMATED (H0, C3, C4, C5, C7, ZLUSD-CARD are built in CODE with useCurrentFrame; comp-build §7 forbids holding a chart PNG,
  so each still is the DESIGN SPEC of the state row that names it, the frame the code must match): H0-start.png · H0-dtcc.png ·
  H0-zelle.png · H0-payoff.png · C3-a-start.png · C3-a-mid.png · C3-a-payoff.png · C3-b-start.png · C3-b-payoff.png · C4-a-start.png ·
  C4-a-zelle.png · C4-a-mid.png · C4-a-payoff.png · C4-b-start.png · C4-b-field.png · C4-b-ring.png · C4-b-payoff.png · C4-c-ring.png ·
  C4-c-pulse.png · ZLUSD-CARD-start.png · ZLUSD-CARD-coin.png · ZLUSD-CARD-name.png · ZLUSD-CARD-peg.png · ZLUSD-CARD-payoff.png ·
  C5-s0-table.png · C5-s1-drop.png · C5-s1-count.png · C5-s1-payoff.png · C5-s2-drop.png · C5-s2-count.png · C5-s2-payoff.png ·
  C5-s3-drop.png · C5-s3-live.png · C5-s3-issuer.png · C5-s4-drop.png · C5-s4-payoff.png · C5-full.png · C5-callback.png ·
  C7-start.png · C7-before.png · C7-payoff.png.

**REJECTED as comp inputs (deliberately not placed):**
- face-swap/backdrop-reference-studio.png and face-swap/look/look-studio.png: INPUTS to the Higgsfield background swap of F1 to F3; the
  swapped clips are what air (not generated yet; until they pass QA, the original footage plays).

**BENCH:** none on disk. ChatGPT slots 3 to 5 of the 5-image cap were never needed (the screenplay's themes rule out generated images in
CH2 to CH4).

**DEFERRED, not on disk (Envato, 8 clips; picks made and checked in `_previews/envato/PICKS.md`):** BR-1 (5.0-7.7, Wall Street sign, carries
the one LINE-CAPTION 'DTCC IS THE COMPANY THAT HOLDS') · BR-2 (56.2-58.2) · BR-3 (112.03-115.3) · BR-4 (136.1-139.48, London) · BR-5
(173.7-177.65, poker chips) · BR-6 (215.3-218.0) · BR-7 (250.45-254.3) · BR-8 (276.15-279.5). TO RESTORE after Mike signs in
(`setup_envato.py`): download the 8, put `_previews/envato/COVER-PLAN.with-envato.json` back, re-run edit_plan for those 8 slots (C3 A then
opens 7.70, C3 B 58.20, C4 B 115.30, C12 ends 136.10 with no paragraph split, C5 177.65, C18 218.00, the C5 callback ends 250.45, the end card
ends 276.15), then transitions and the comp.
