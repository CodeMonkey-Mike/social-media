# solana - WATCH-ALONG CUE SHEET  (reconciled to the spine)

> Watch file: `spine/ALL.d.enhanced.mp4` (M:SS.s, 4:41.5, 281.47 s). Timecodes from the spine word-transcript
> (`spine/ALL.d.enhanced.medium-words.json`) + the blackdetect FACE / COVER spans in AS-RECORDED.md. Sibling of EDIT-PLAN.md (the event
> log, every sub-point row and every SFX file) + EDIT-PLAN-prep.md. Format: `skills/edit-plan-and-cue-sheet/edit-plan-and-cue-sheet.md` §2.
> FACE / COVER edges EXACT (blackdetect d=0.3, pix_th=0.10); word cues are Whisper word onsets (±0.1 s), frame-locked at comp.
> Ids: C1 / C6 = system-design diagrams (Type 2 stills + comp overlays) · H0 / C3 / C4 / C5 / C7 / ZLUSD-CARD = animated charts (Type 1,
> code) · C9 to C19B = receipts (real-site captures) · CLIP-1 = clip insert · WB1 = whiteboard · IMG-n = ChatGPT stills · BR-n = Envato.
> CH1 is first, nothing before it. Timeline shifters: the ONE card pause (CH2, about 1.5 s at 45.89-46.34) and CLIP-1 (5.0 s at
> 139.48-139.64), both baked by the graph's card_pauses node; the comp routes every cue through `sh()`. Delivered length about 4:48.
> ENVATO BENCHED for the draft: the 8 BR slots run their own bench (PROJECT-LOG 2026-12-13); the restore list is in EDIT-PLAN.md.

## FACE spans (baked spine shows the face; face appears ONLY here)   5 spans
- 0:00.0 → 0:05.0   CH1 hook, "So Wall Street isn't talking about Solana anymore, it's building on it."  (opens ON face; Higgsfield swap if it passes QA)
- 0:32.7 → 0:38.0   CH1 thesis, "Smart money is putting its chips down on Solana before the products even go live."  (swap if it passes QA)
- 1:47.4 → 1:52.0   CH2 landing, "(and) the company that holds Wall Street's assets just puts Solana on its roadmap."  (swap if it passes QA)
- 4:18.3 → 4:23.2   CH5 conviction, "And I believe Solana is set to explode in the coming year."
- 4:39.5 → 4:41.5   CH5 sign-off, "And I'm gonna catch you guys later."  (runs to the end of the spine)

## TRANSITIONS (chapters + face + b-roll; MANDATORY; the full per-cut list lives in TRANSITIONS.md)
RESOLVED 2026-12-13 from TRANSITION-PLAN.json (46 scene changes, every one in TRANSITIONS.md §5): card = `rmn:slide` on both chapter cards · face cut in/out = `hand:film-burn` (hand:film-burn, hand:film-burn, hand:film-burn, hand:film-burn, hand:film-burn, hand:film-burn, hand:film-burn, hand:film-burn) · AI stills = lib:blocks-short-1 @0:29.2, lib:blocks-medium-2 @0:43.3 · marquees = lib:melt-rgb-short-3 @0:56.2 (MELT-transform), lib:spin-corner-ease-short-lt @1:23.3 (SPIN-newfacet), lib:melt-rgb-short-4 @3:40.4 (MELT-transform), lib:spin-corner-ease-short-lb @3:47.2 (SPIN-newfacet) · Envato video = hand:fade · container / diagram swaps = hand:xfade-scale · punch-ins = hand:punch.
CHAPTER cards (ON only at a bed change; one pick for the one card):
- 0:46.1  CH2 "WALL STREET'S PLUMBING" (+ the Bed A → Bed B change + the about 1.5 s card pause)
FACE cut-ins (at each black → face edge; 0:00.0 opens ON face, not a cut):
- in: 0:32.7 · 1:47.4 · 4:18.3 (the vibe cut's crash cut, 0.2 s after the music's drop) · 4:39.5
- out: 0:05.0 · 0:38.0 · 1:52.0 · 4:23.2   (no out after F5: the video ends on the face)
Intra-FACE punch-ins: NONE. `spine/jumpcuts-final.json` finds 0 punch points: each window's only join sits within 0.5 s of its edge
(4.967 · 38.000 · 111.933 · 263.033 · 281.233), so no window gets a punch and none gets a leak.
VIDEO b-roll transitions: none this draft (Envato deferred; when restored, each BR slot = a fade / dissolve).
AI IMAGE ingresses: 0:29.2 IMG-1 · 0:43.3 IMG-2 (into the card).
CLIP insert: 2:19.5 CLIP-1 insert-in / insert-out (the spine paused), between its lead-in still (2:18.5) and lead-out still (to 2:21.6).
WHITEBOARD: 2:32.5 WB1 sheet in over 11 frames, out over 0.3 s from 2:53.4.
CONTAINER / CHART / RECEIPT swaps = `hand:xfade-scale` 0.35 s (0.93 to 1); the states inside C1 and C6 are 6-frame still cross-swaps.
MARQUEE (reserved MELT / SPIN, the strategist's call):
- MELT candidate 0:56.2  C1 slot 1 → C3 state B: the DTCC tile reforms into the DTCC disc and its count-up → CHOSEN `lib:melt-rgb-short-3`
- MELT candidate 3:40.4  C18 Alpenglow page → C7: the page's "down from 12.8 seconds" reforms into the bar → CHOSEN `lib:melt-rgb-short-4`
- SPIN candidate 1:23.3  C11 receipt → C1 slot 3, THE marquee: back into the diagram for its new facet, the Solana tile lighting last → CHOSEN `lib:spin-corner-ease-short-lt`
- SPIN candidate 3:47.2  C7 → C6: from the one upgrade to the whole timeline, "So line it all up" → CHOSEN `lib:spin-corner-ease-short-lb`

## CHAPTER cards begin  (ON only at a bed change)   1 card
- 0:00.0  CH1 "THE HOOK", NO card (first chapter) ;  0:46.1 CH2 "WALL STREET'S PLUMBING" (title-slides/title-card-ch2.png, card impact) ;
  1:52.4 CH3 "ZELLE", NO card (Bed B carves on) ;  2:53.7 CH4 "THE CHIPS ON THE TABLE", NO card ;  3:47.3 CH5 "SET TO EXPLODE", NO card

## CONTAINER / DIAGRAM / CHART spotlights begin  (one row per sub-point, FILL THE FRAME)   19 placements of 11 code assets
> CHART(anim) = code-built WITH motion (the PNGs are the per-state design spec) · DIAGRAM(sysdesign) = swap stills + comp-drawn packets ·
> SLIDE(card) = the CSS card states. Every sub-point time below is the word onset; the EDIT-PLAN carries one row per state.
- 0:05.0  CHART(anim) C3 A, DTCC disc alone (bench: early) · ring + 114 count-up @0:08.3 · IN CUSTODY @0:10.0 · WALL STREET'S ASSETS @0:11.6
- 0:18.6  CHART(anim) C4 A, 7 ghost banks · ZELLE @0:19.6 · banks light every 0.41 s @0:21.5 → 0:23.9 · 7 OWNER BANKS @0:23.9
- 0:38.0  CHART(anim) H0, the SOLANA table tile · DTCC disc drops @0:38.2 · ZELLE disc @0:39.0 · BEFORE THE PRODUCTS GO LIVE types @0:39.8 ·
  GO LIVE glow flash on "explode" @0:41.3
- 0:46.2  DIAGRAM(sysdesign) C1 slot 1, DTCC tile alone (s1a) · BUYER / SELLER @0:48.3 · packet @0:48.9 · tile HOT @0:50.2 · CLEARING /
  SETTLEMENT / CUSTODY @0:52.4 · SETTLEMENT @0:53.8 · CUSTODY @0:55.0
- 0:56.2  CHART(anim) C3 B, PROCESSED IN 2025 + orbiting packets (bench: early) · 4.7 count-up @0:58.9 · QUADRILLION @1:00.4
- 1:03.6  DIAGRAM(sysdesign) C1 slot 2 (s2a), date chip @1:04.0 · service LIVE @1:07.5 · certificate @1:09.4 · token disc @1:10.4 · token
  moves @1:14.9 · 24/7 BETWEEN REGISTERED WALLETS @1:16.0 · CANTON + DTCC PRIVATE NETWORK LIVE, packets @1:18.1
- 1:23.3  DIAGRAM(sysdesign) C1 slot 3, THE MARQUEE, whole diagram once · SOLANA tile lights last @1:24.2 · PLANNED · SECOND HALF OF 2027
  @1:24.9 · STELLAR / ARC dimmed + 5 NETWORKS NAMED @1:30.2 · Solana pulse @1:31.5 · 20-firms ring track @1:33.4 · ring 0 → 20 @1:33.7 ·
  finished @1:36.7
- 1:41.8  DIAGRAM(sysdesign) C1 slot 4, two REGISTERED WALLET tiles, no retail tile · tokens move @1:44.5 · SAME PROTECTIONS @1:45.9
- 1:52.0  CHART(anim) C4 B, ZELLE lit, banks resting (bench: early) · dot field + 2,400+ @1:55.8 · ring closes @1:58.9 · 1.2T+ @2:03.9
- 2:21.6  CHART(anim) C4 C callback (after the CLIP-1 lead-out), closed ring · ONE pulse @2:23.1
- 2:24.8  CHART(anim) ZLUSD-CARD, ghost coin · coin spins up @2:27.5 · ZELLEUSD @2:28.9 · 1 TO 1 @2:30.6 · ANCHORAGE @2:31.1 · JUNE 11 @2:31.5
- 2:53.7  CHART(anim) C5 slot 1, the empty table (bench: early) · chip 1 drops @2:58.0 · ETF gloss @2:58.8 · 1.38B count-up @3:00.3 · SINCE
  LAUNCH + MORGAN STANLEY chip @3:03.0   `[VERIFY 1,384M Farside at render]`
- 3:10.2  CHART(anim) C5 slot 2, chip 2 · 24 discs @3:11.6 · 18.8M SOL @3:15.6 · chip 3 WESTERN UNION @3:18.7 · LIVE @3:22.2 · SAME ISSUER
  @3:25.3 · chip 4 @3:29.5 · 1.1M+ HOLDERS @3:30.7 · full table @3:34.5   `[VERIFY 24 / 18.8M / 1.1M+, dated as said]`
- 3:40.4  CHART(anim) C7, LIVE chip + empty track · AROUND 12.8 S bar @3:41.7 · shrinks to the green sliver @3:44.5 · AROUND 150 MS · TARGET @3:45.3
- 3:47.2  DIAGRAM(sysdesign) C6 A, header · rail @3:47.4 · funds rungs @3:48.9 · Western Union @3:50.5 · Alpenglow @3:52.6 · Zelle outlined
  @3:54.2 · DTCC outlined + the packet stops @3:55.6
- 4:07.6  CHART(anim) C5 callback, the full table, slow push (bench: holds the stock slot)
- 4:14.3  DIAGRAM(sysdesign) C6 B, every rung lit, planned rungs still outlined, packet resting at DTCC
- 4:23.2  SLIDE(card) CTA-LIKE-COMMENT s1 · LIKE @4:24.1 · COMMENT @4:25.3 · the question @4:26.4
- 4:28.9  SLIDE(card) END-CARD-COMMUNITY s1 (bench: holds the stock slot) · LINK IN THE DESCRIPTION lower-third slides in @4:29.4

## RECEIPTS / inserts begin   12 receipt captures + 1 clip insert   (typed R(article) / R(other); treatment per receipt)
- 0:13.0  C9 R(article) DTCC release headline + sub-headline · treatment: highlight (wipe @0:16.2 on "announced plans") · date chip @0:13.2
- 0:24.6  C13 R(other) the wide Breakpoint stage frame · treatment: push · '4 DAYS LATER' pop @0:24.6 · date chip NOVEMBER 16, 2026 @0:25.6
  `[VERIFY the frame sits outside the CLIP-1 window]`
- 1:18.9  C11 R(article) solana.com's post, headline + date · treatment: PAN `lib:motion-3d-pan-1-right`
- 1:21.1  C11 R(article) the bullet box · treatment: highlight (wipe @1:22.1 on "announced plans")
- 1:37.0  C15 R(article) the 20-firms paragraph · treatment: highlight (five names wipe @1:37.2 → 1:41.1)
- 2:05.6  C14 R(article) Early Warning stat bullets · treatment: highlight ('100 million ... accounts' @2:06.6)
- 2:09.8  C12 R(article) the Breakpoint Day 1 recap, headline + hero photo · treatment: PAN `lib:motion-3d-orbit-2-right-up` · event chip @2:10.7
- 2:14.1  C12 R(article) the recap paragraph (bench split) · treatment: highlight ('It is now building ZelleUSD ... on Solana' @2:15.5)
- 2:18.5  CLIP-1 LEAD-IN, its first frame held as a still under "Here's what she said." · treatment: push
- 2:19.5  ⏸ [INSERT] CLIP-1 (5.0 s, Alexandra Lang of Zelle in her OWN voice, spine paused, Bed B ducks 14 dB by itself, insert-in /
  insert-out, burned context caption)
- 2:19.5  CLIP-1 LEAD-OUT, its last frame held under "That isn't a crypto company talking." to 2:21.6 · treatment: push
- 3:06.4  C17 R(other) the Farside total row + MSOL column · treatment: push · MSOL chip @3:06.8   `[VERIFY total above 1,300 on capture day]`
- 3:35.3  C18 R(other) the Alpenglow page header (bench: early) · treatment: PAN `lib:motion-3d-pan-2-left`
- 3:59.6  C19 R(other) CoinGecko SOL 3M chart, never restyled · treatment: push · markers @4:00.1 and @4:02.4
  `[VERIFY LOAD-BEARING: SOL under 83.24 on capture day]`
- 4:06.1  C19B R(other) TradingView 1M heatmap, 1.5 s flash · treatment: push
- Pans 3 of 14 receipt rows (the object receipts: a post, a recap, an upgrade page); no pan twice in a row (pan-1-right, orbit-2, pan-2-left).

## WHITEBOARD beats (hand-drawn clips, full frame)   1 beat · 21.2 s
- 2:32.5 → 2:53.7  WB1 the Zelle money flow (assets/whiteboard/WB1.mp4, comp SolanaWB1, pen mograph-solana, from 0.00; sheet in 11 frames,
  out 0.3 s from 2:53.4) · 18 draw-on cues @2:33.1 dollar coin · 2:33.9 US BANK ACCOUNT · 2:35.3 THE PLAN · 2:36.3 ZELLE NETWORK · 2:36.7 ZLUSD
  flip · 2:38.2 the arc · 2:38.9 SOLANA · 2:39.9 lands · 2:40.3 ANOTHER COUNTRY · 2:42.5 second coin · 2:43.0 PRIVATE TRANSFER · 2:44.4
  PUBLIC VIEW · 2:45.5 HIDDEN · 2:46.5 THE BANK · 2:47.0 ZELLE NETWORK OPERATOR · 2:48.3 VISIBLE + sight lines · 2:50.8 IN TESTING stamp ·
  2:52.3 NO LAUNCH DATE stamp · SFX: a tight whoosh into the sheet (2:32.3) and a timpani clicker on each stamp (2:50.9, 2:52.5); the idle
  motion is silent

## VIDEO b-roll begins  (Envato + AI clips)   0 this draft · 8 deferred
- None placed: the envato-profile is signed out (PROJECT-LOG 2026-12-13). The 8 picked slots and their benches: BR-1 0:05.0 (C3 A early) ·
  BR-2 0:56.2 (C3 B early) · BR-3 1:52.0 (C4 B early) · BR-4 2:16.1 (C12 holds) · BR-5 2:53.7 (C5 early) · BR-6 3:35.3 (C18 early) ·
  BR-7 4:10.5 (C5 callback holds) · BR-8 4:36.2 (the end card holds). BR-1 alone carries the LINE-CAPTION 'DTCC IS THE COMPANY THAT HOLDS'.

## IMAGE b-roll begins  (stills + photos)   2 placed · 0 BENCH
- 0:29.2  IMG-1 the half-built dollar coin, "it's building this digital dollar on Solana" (3.5 s, slow push)
- 0:43.3  IMG-2 the glass blocks locking, "So let's see how this all fits together." (2.75 s, slow push into the card)

## KINETIC TEXT (2023 motion + sound pairs; overlays.md section 2)   0 panels + 2 pops
- keyword pops (`kt-keyword-pop`, theme `kinetic-text-2023`, re-coloured for the dark Solana palette): 0:04.2 'BUILDING' over F1 (green;
  knock-pop, file start 4.18; captions OFF under it; held 0.82 s to the face cut) · 0:24.6 '4 DAYS LATER' over C13 (knock-pop, file start
  24.58; held 2.0 s)

## LIGHT LEAKS (on a FACE punch-in at a desilencer join; overlays.md section 1)   0
- None: no FACE window has an interior join (see TRANSITIONS above), so no punch-in and no leak; never a mid-hold pulse.

## IMPACTS + RISERS (audio, mixed on with ffmpeg, NOT in the comp)   1 impact · 0 risers · 8 accents / whooshes
- 0:46.1  CH2 card impact `Impacts/card-impact-layered.wav` (epic, measured tail 1.15 s, dies inside the card pause), on the card landing
- 0:04.2 · 0:24.6  `kinetic-text/knock-pop.wav` on the two keyword pops (neutral)
- 2:32.3  `transition_rapid_whoosh-tight.wav` into WB1, inside the breath 152.28-152.72 (neutral)
- 2:50.9 · 2:52.5  `accents/accent-timpani-clicker-01-a.wav` / `-01-b.wav` on WB1's two badge stamps, seated well under the VO (neutral)
- 4:24.1 · 4:25.3  `kinetic-text/pop-1.mp3` on the CTA pills (neutral) ;  4:29.4  `kinetic-text/fast-swoosh.wav` on the lower-third (neutral)
- RISERS: none. The music carries every other hit: Wall @0:00.4 · Zelle @0:19.6 · the dip @0:36.5 · the CH1 drop @0:41.2 · bar 34 @0:46.0 ·
  the drums on "First" @2:58.1 and @3:44.1 · the bridge hits @4:00.1 and @4:08.1 · THE VIBE CUT, the dead stop @4:16.1 with 2.0 s of silence ·
  the drop @4:18.1 · the BANG on "later" @4:41.1. No kit sound in the silence, none on the drop (it would sit on "place"), none on 4:41.1.
- Every SFX sits under the VO; the MIX GAIN on each row is a starting seat, judged by ear on the draft chunks (video-qa: short-term + peak,
  never integrated LUFS alone).

## MUSIC beds (bed · chapters · level · fades; license codes → YT description ONLY)   2 beds, 15 rows
- 0:00.0 → 0:46.2   Bed A `victory` (Elision, instrumental master WAV), CH1: chorus 1 from a 0.4 s swell (first hit on "Wall"), the pad dip
  0:36.5 → 0:41.2, chorus 3 drop on "explode", the bar-34 hit on "together", out 0.4 s at the card · -29.3 dB (16.2 to 16.5 under VO)
  `EPZWHIBAAIGEWI9Z`
- 0:46.2 → 4:41.5   Bed B `fast-approaching-mayhem` (Hill, instrumental mp3), CH2 to CH5, ONE track carved: the pad (A1 / A2 / A3) in the
  body at -23.1 dB (18 to 21 under), the intro drone under WB1 2:32.1 → 2:47.6 at -16.8 dB (22 under, the lowest seat), the mid-build
  drums 2:58.1 → 3:14.1 and 3:44.1 → 4:00.1 at -24.6 dB, the bridge 4:00.1 → 4:16.1, the dead stop, the final peak from 4:18.1 to the BANG
  at -26.5 dB (16 under: the one rise, the close)   `8QCSGGERTNLPP1HM`
- Breath / changes: the CH2 card is the one bed change and the one breath (Bed B's drone swells in under the card); CH2 → CH3 breathes in the
  pad's own decay (1:50.1 → 1:52.1); CH3 → CH4 → CH5 are carves with no breath. CLIP-1: the pad ducks 14 dB by itself (bed-duck-expr.py),
  no row. No automation row anywhere. Levels measured against the VO at -19.6 LUFS (the mixer's +2 dB voice).

## CAPTIONS  (ON over FACE windows ONLY, never over a cover)
- 0:00.0 → 0:04.2  F1, the hook (OFF 4.18 → 5.0 under the BUILDING pop) · one listen: does it start on "So" (p 0.29) or "Wall"
- 0:32.7 → 0:38.0  F2, the thesis · one listen first: "Smart money" (lower-case m) and "its"
- F3 (4.63 s), F4 (4.93 s) and F5 (1.97 s) are under 5 s: no captions. Style per skills/captions (captions-builder at comp time).
- Mishears to re-apply at caption build: AS-RECORDED "Whisper mishears" (Smart money, the split numbers, JPMorgan, ZelleUSD, SOL, gonna).

## Open decisions that move these cues
- ENVATO RESTORE (after Mike signs in): 8 slots return and every benched start moves: C3 A to 0:07.7, C3 B to 0:58.2, C4 B to 1:55.3, C12
  ends 2:16.1 (and loses its paragraph split), C5 to 2:57.7, C18 to 3:38.0, the C5 callback ends 4:10.5, the end card ends 4:36.2.
- Face swap F1 to F3: picture only, no cue moves; a clip that fails QA does not air.
- The card pause length (about 1.5 s) and its snap (about 46.16), and CLIP-1's snap (about 139.43): every final-timeline cue after each
  shifts by the baked amount (sh()).
- The BUILDING pop holds 0.82 s (under the device's 1.2 s floor) because the face cuts at 5.0; the option is to carry it 0.4 s over the
  face-out onto C3's opening frame (C3 shows only the DTCC disc until 5.54).
- No kit impact on the vibe cut (the MUSIC-PLAN keeps the 2 s silence silent and the drop is the file's own; an impact on 4:18.1 lands on
  "place"). If Mike wants a bigger hit, the slot is the face cut 4:18.3 with `Impact_Hit_01-2-tight.wav` (0.3 s, gone before "I believe").
- The C11 split (pan on the post 1:18.9, highlight on the line 1:21.1) and the C12 split at 2:14.1 (bench only): one capture each if Mike
  prefers fewer cuts.
- The transition-strategist's marquee picks (MELT 0:56.2 / 3:40.4, SPIN 1:23.3 / 3:47.2) and the face pick.
- MUSIC listens (MUSIC-PLAN): the 4.6 s CH1 dip, the 2 s silence before the drop, drums in the body. None moves an SFX row.
- `[VERIFY]` at render: C19 is load-bearing (SOL under 83.24 on capture day, or Mike rules on the line); C17, C5's numbers, C13's frame.
- Runtime, measured only: about 4:48 delivered against the 4:30 ceiling (Mike was told at the spine review).
