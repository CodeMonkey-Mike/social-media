# solana — PROJECT-LOG

Decision trail + resume pointer for this longform-edited video. Created 2026-12-13 by the longform
graph (`python video-creation/longform-edited/graph/run.py longform --project "solana"`); the graph
records its gate approvals in `GRAPH-PROGRESS.json` next to this file.

## Concept brief (LOCKED for GATE 1 — Mike rules on it together with the screenplay)

**Working title:** Smart Money Is Going All In on Solana (working title, Claude's; Mike names the final title at GATE 1).
**Track:** longform-edited (16:9), crypto channel. **Archetype:** bullish thesis / "the pieces are being put in place" video, news-anchored. **Runtime target: about 4:15 delivered** (accept 4:00 to 4:30, see the constraints).
**Spine architecture:** full-screen GATED face (house rule #6). Captions: the track default (the intro / hook + FACE holds over 5 s).
**Register:** gear 3 (energetic, declarative) for the hook and the close; gear 2 for the body, building toward the close.
**Look:** DARK mode for every deck card, chart, diagram and container, with a touch of Solana's own colors (the purple, the green / teal of its gradient) as the accent. Mostly black, Solana color as the highlight, never a rainbow.

**What Mike asked for (his words, 2026-12-13, lightly cleaned):**
- "I'd like to make another long-form edited video. This one will be about Solana. I want to talk about the bullish things about it."
- "There's recent news about a partnership with the DTCC and also the partnership with Zell." (Reading note, Claude's, not Mike's: "Zell" is ZELLE, the US bank payments network. Confirmed in a quick search before launch, every detail still to be sourced in DATA.md: on 2026-11-16, on stage at Solana's Breakpoint 2026 in London, Zelle announced its ZelleUSD stablecoin (issued by Anchorage Digital Bank) will run on Solana for international payments. And on 2026-11-12 DTCC said it plans to connect the DTCC Tokenization Service to Solana, DTC-tokenized assets expected on Solana in the second half of 2027. Both are PLANS, not live products: the script says "announced", "is building", "is coming", never "is live".)
- "I want to make the theme of the video about how smart money is investing in this, and it's going to be set to explode in the coming years. All the chips are being put down, everything is being put in place."
- "We can make the intro with the exciting, energetic style that we have, and then, for the whole duration of the video, we can have subtle music. It doesn't necessarily have to be a subtle track, but it could be any other music track, just with a subtle waveform from it. The waveform can go up towards the end of the video when we close."
- "We should make the color theme of this video the dark theme, with a little bit of the Solana colors, like the purplish colors."
- "I'd like to make sure we close this video off at about 4 to 4.5 minutes, so it's not too long of a video."
- "I would like to do some of the whiteboarding for this. Typically we do the neon ink style. This time I would like to try the MoGraph black style, except a little bit more with the Solana colors. Anywhere from 15 to 30 seconds. See where you can fit in some whiteboarding, but with Solana colors, especially with the animated charts and systems design charts. A lot of animation."

**Opening thesis (every claim to be verified in DATA.md before it airs):** the biggest names in traditional finance are not talking about Solana any more, they are building on it. The plumbing of Wall Street (DTCC, the clearing house behind the US securities market) and the payments app inside America's banks (Zelle) both picked Solana within the same week. Smart money is putting its chips down now, before the products go live, and when they do, Solana is set to explode in the coming years.

**Pillars (each needs DATA.md facts; if one cannot be sourced from primary material, the research says so):**
1. **DTCC picks Solana.** What DTCC is in one line a viewer gets (the clearing and settlement plumbing of the US market; the value of securities it holds, sourced). What was announced on 2026-11-12, from DTCC's own release / post: the Tokenization Service, Solana as one of the networks, the second half of 2027 timing, who can hold the tokens (DTC participants), which other networks are on the roadmap (Canton and DTCC's own private network went live first; Solana's place in that list). Why it matters: the institution that settles Wall Street chose Solana as a rail.
2. **Zelle picks Solana.** What Zelle is (owned by the big US banks, its user count and yearly volume, sourced from Early Warning Services). What was announced on 2026-11-16 at Breakpoint: ZelleUSD (ZLUSD) on Solana, Anchorage Digital Bank as issuer, international payments, the confidential (encrypted) transfers with compliance access, the devnet demo, the launch plan (a first corridor, if sourced). Why Solana (speed, cost, uptime, in their own words if quoted).
3. **The rest of the smart money (the "all the chips are being put down" pillar).** The research checks, sources and dates each lead, and drops any it cannot source: spot SOL ETFs in the US (which issuers, the flows to date), public companies holding SOL on their balance sheet (treasury companies, how much SOL), other institutions that announced building on Solana in 2025 to 2026 (payments, stablecoins, tokenized funds and stocks), Solana's stablecoin supply and real-world-asset value on chain (dated figures). Only the strongest three or four make the script; a short video picks its best proof.
4. **Everything is being put in place (the network itself).** The upgrades that make the institutional case (for example a new validator client and faster finality, ONLY as far as the research confirms what is shipped vs planned, with dates), plus the network's own live usage numbers (from the product's own stats pages, per the coin-research standard).
5. **Set to explode in the coming years.** The timeline that stacks up: what goes live when (Zelle's corridor, DTCC's second half of 2027, any ETF or upgrade milestones). This is the forward-looking close. Price talk is Mike's opinion and conviction in the first person, never a promise or a price target to the viewer.

**Research standard:** `video-creation/skills/coin-research/coin-research.md` for the Solana market snapshot, tokenomics, on-chain and the product's own live numbers. Every live-drift figure carries [VERIFY] and a timestamped snapshot.

**Chapter map (about 4:15), a proposal the screenplay-strategist may tighten:**
- CH1 (0:00 to about 0:40) THE HOOK, gear 3, in the energetic intro style: the two headlines in one breath (Wall Street's plumbing and the banks' payment app both chose Solana in one week), the thesis (smart money is putting its chips down before the products go live), what this video shows. FACE scenes live here mostly.
- CH2 (about 0:40 to 1:30) DTCC, gear 2, COVER: what DTCC is, what it announced, why it matters. Strong candidate for an animated system-design diagram (DTCC Tokenization Service -> networks, Solana lighting up).
- CH3 (about 1:30 to 2:20) ZELLE, gear 2, COVER: what Zelle is, ZelleUSD on Solana, the international angle, the private transfers.
- CH4 (about 2:20 to 3:20) THE CHIPS ON THE TABLE, gear 2 to 3, COVER: the rest of the smart money (ETFs, treasury companies, institutions, stablecoins and real-world assets on chain), animated charts. The WHITEBOARD beat (15 to 30 s) lives here or in CH2 / CH5, wherever the explanation is most visual (e.g. the money flow from TradFi rails into Solana).
- CH5 (about 3:20 to 4:15) SET TO EXPLODE, gear 3, building: the timeline of what goes live when, Mike's conviction, the close. Standard persona CTA close unless Mike calls a hard-out. The music rises here.

**Open decisions for Mike at GATE 1:** the title · the reading of "the energetic style we have" (read as: the energetic intro bed + the "Energetic" kinetic-text effects theme `kinetic-text-2023` for the CH1 kinetic text; confirm) · which of the pillar-3 proofs make the cut · CTA vs hard-out · anything the research could not source.

## Hard constraints (Mike)

- **Runtime: the DELIVERED video is about 4:00 to 4:30, never over 4:30** (Mike, 2026-12-13: "close this video off at about 4 to 4.5 minutes, so it's not too long"). That includes the title-card pauses and any clip insert. Write the screenplay to about 3:55 of speech at Mike's ~165 words a minute (about 650 words; accept 600 to 700) so the delivered cut lands in the window. Keep title cards few (at most 3) to save pause time. Mark trim-first lines.
- **Theme: smart money is putting its chips down on Solana, and it is set to explode in the coming years** (Mike). Anchored on the DTCC news and the Zelle news; the rest of the smart money is supporting proof.
- **Both headline deals are ANNOUNCED PLANS, not live products** (DTCC: second half of 2027; Zelle: no consumer launch date confirmed at research time unless DATA.md finds one). The script never says they are live. Accuracy beats hype; the hype comes from the delivery and the edit.
- **Music (Mike, 2026-12-13):** the INTRO (CH1) in the exciting, energetic style the channel already has. For the WHOLE rest of the video, SUBTLE music: it does not have to be a subtle track, any track works, using only its SUBTLE WAVEFORM (its low-energy sections) at bed level. The waveform RISES toward the end of the video when we close (the close takes the track's higher-energy section, building into the end). No aggressive or epic section in the body.
- **Look: DARK mode** for every deck card, chart, diagram and container (`--container-theme dark`), with a little of Solana's own colors (the purple, the green / teal of its gradient) as the accent, measured off solana.com. Mostly black; Solana color is the highlight.
- **Whiteboard: 15 to 30 seconds in total** (Mike), ONE beat, placed wherever the explanation is most visual. Pen: the **MoGraph black** style (`mograph-black` in `video-creation/whiteboard/styles/styles.json`: black, glossy rounded tiles with outer glow, ring charts, coin discs, bold caps labels with glow, no hand-drawn strokes) RE-COLORED to Solana's colors, as a new pen `mograph-solana` (the canton precedent: neon-ink re-colored = `neon-canton`). NOT the neon-ink pen this time. (Graph setting: `--whiteboard-share 0.055-0.115`.)
- **A LOT OF ANIMATION** (Mike): the animated charts and the system-design charts are the main cover, in the Solana colors, densely animated in the MoGraph direction (ring fills, count-ups, packets moving along paths, glow tiles lighting up), not static stills.
- **Verified claims only (persona `verified_claims_only`).** Every institution, date, dollar figure, user count and network number comes from DATA.md with a source; live-drift figures carry [VERIFY] and are refreshed before recording. "Set to explode" is Mike's conviction in the first person: no price target or return promised to the viewer, no "guaranteed".
- **No cold open:** the hook is Chapter 1 and nothing comes before it. **No em dashes** anywhere. No day-relative words in on-screen copy ("today", "this week"): use the date. Never call out another creator. No AI-pipeline detail (crypto channel).

## Decisions

- **2026-12-13 — created.** Working title: Smart Money Is Going All In on Solana. Folder laid out per comp-build.md
  section 13a (raw/ · spine/ · assets/ · _previews/); the brief + constraints above are the
  commission for `data-researcher` (DATA.md) and `screenplay-strategist` (SCREENPLAY.md).
- **2026-12-13, GATE screenplay approved** (Mike recorded from it: "you're good to go"). CH2 line reworded at his ask:
  "the company behind the scenes" (not "in the back"). He replaced both scripted "Here's the thing" lead-ins in the take:
  CH3 "But just remember...", CH5 "And interestingly..." (now persona `caveat_lead_ins`, PR #30).
- **2026-12-13, recording + GATE spine_review approved.** Raw master `raw/2026-12-13 12-41-29.mkv` (816 s), defumbled
  611 s, coarse desilence 0.7 s with pads 0.15 / 0.15 and face pauses kept = 281.5 s (4:41), 691 words. Mike listened:
  "It's pretty good", no bursts. Final silence definition = the coarse pass (`--sil-pre 0.7 --sil-post 0.7`, not
  persisted: pass it on every re-drive), so `ALL.c.desilenced.mp4` IS the final spine. No face-window pause over 0.8 s.
  Delivered estimate with CLIP-1 and the card: around 4:47 (reported to Mike as a fact, no trim offered).
- **2026-12-13, WAV handed to Mike** for Adobe Podcast Studio: `spine/solana FINAL.wav` (281.5 s). GATE spine waits on
  the enhanced file in `spine/` (any name with 'enhanced', or Adobe's export name), then `--resume --approve spine`.
- **2026-12-13, FACE SCENES 1 to 3 restyled with Higgsfield, asked by Mike** ("change the background of the first three
  face scenes to make it something similar to Solana ... a Solana logo, coins stacked on the shelves, the Solana colors";
  a shirt change optional, "give me a few example images before you make the videos"). Four Nano Banana Pro examples off
  a raw frame of F2 (`_previews/qa/bg-swap/examples/`, sheet `contact-sheet.jpg`). **PICKED: example 1** ("I like example
  one"): a dark studio, the glowing Solana logo sign upper left, lit floating shelves of coin stacks and plants on the
  right, HIS OWN dark navy sweater (no clothing change). Swap inputs in `assets/face-swap/`: `backdrop-reference-studio.png`
  (the empty room, made from example 1), `look/look-studio.png` (example 1, the look reference), `swap-prompt.txt` (a
  {line} template, clothing kept), `windows.json` (DRAFT: F1 0.0-5.0, F2 32.7-38.0, F3 107.4-112.0 from the coarse
  spine's blackdetect; re-check against AS-RECORDED.md's FACE windows first). NEXT, once AS-RECORDED.md exists (plan
  stage): `scripts/measure_face_reframe.py`, then `face_swap_batch.py ... --prep-only`, then F1 ALONE as the test
  (around 15 credits, 480p), Mike gates it, then F2 and F3. Higgsfield balance before: 2,988.
- **2026-12-13, enhanced audio in + GATE spine approved:** `spine/solana FINAL-esv2-83p-bg-3p-music-10p.wav` remuxed ->
  FINAL spine `ALL.d.enhanced.mp4`. AS-RECORDED.md (5 FACE windows, the face-swap windows match), COVER-PLAN (42 cover
  beats, CLIP-1, WB1 21.2 s), MUSIC-PLAN (victory CH1, fast-approaching-mayhem carved CH2 to CH5, its peak at the close).
- **2026-12-13, GATE plan approved AS PLANNED** ("I reviewed the markdown files, and I'm good to go"): every BROLL-PLAN
  hold stands as the plan wrote it: WB1 at 21.2 s (not the 28.9 s option), C7 prints 'AROUND 12.8 S', C6's first rung
  'BITWISE BSOL STARTS TRADING', Envato 8/15 and ChatGPT 2/5, CLIP-1 approved. He gave no "skip the queue" for the face
  swap, so it waits for an idle run queue (three cost-alert-system-wbv runs held the machine at the time).
- **2026-12-13 ~15:05, Mike away 5+ hours, PRE-APPROVED every gate up to the draft** ("I want to give you approval to
  go all the way through to the draft version ... when I come back, it will be nice if I can see the draft version").
  So: GATE blueprint is approved by me after its lints pass and I read EDIT-PLAN / CUE-SHEET / TRANSITIONS; the face-swap
  F1 test is QA'd by me instead of him (frames every second, eyes and face, SWAP-RETIME ok), then F2 and F3; a swap clip
  that fails QA does NOT air (that face scene plays the original footage) and is listed for him. The draft is HIS gate.
- **2026-12-13 ~15:45, ENVATO BLOCKED, benches applied for the draft.** The assets stage built everything but the 8 Envato
  clips: the envato-profile is signed out of Envato (Subscribe / Sign in box on BR-1's Download; screenshot
  `video-creation/cache/envato-broll/shots/envato-license-debug.png`), and only Mike can sign in. The 8 picks are made and
  checked (`_previews/envato/PICKS.md`, download commands written). For the draft I applied each slot's OWN `bench` from
  COVER-PLAN (BR-1 and BR-2 -> C3 opens early, BR-3 -> C4 state B early, BR-4 -> C12 holds, BR-5 -> C5 opens early,
  BR-6 -> C18 early, BR-7 -> C5 holds, BR-8 -> the end card holds): 34 cover beats, envato_list [], the 8 rows kept under
  `envato_deferred` and the original plan at `_previews/envato/COVER-PLAN.with-envato.json`. **TO RESTORE after the
  draft:** Mike runs `python video-creation/skills/envato-broll/setup_envato.py` and signs in; download the 8 from PICKS.md;
  put the original COVER-PLAN back; redo edit_plan / transitions / comp for those 8 beats in the post-draft fix round.
- **2026-12-13 17:25, GATE blueprint approved by me** (Mike's pre-approval): 12/12 docs, EDIT-PLAN 264 events, 46 scene
  changes (face cuts hand:film-burn, the one card rmn:slide, glitch only on IMG-1 / IMG-2, 2 melts + 2 spins on the
  marquees), every lint PASS, the one docset WARN is CLIPS-TO-WATCH.md in the root (harmless). The face swap F1 to F3
  runs FIRST, inside its own run-queue turn (`run_queue.turn()` wrapper, log `_previews/qa/bg-swap/face-swap-turn.log`),
  all three in one go (no Mike gate on F1 while he is away; my QA gates each), then the build stage takes the next turn.
- **2026-12-13 18:05, FACE SWAP F1 + F2 DONE, QA PASS (mine):** `assets/face-swap/F1-higgsfield-bg-swap.mp4` (6 s clip,
  window from 0.4) and `F2-...` (7 s), SWAP-RETIME ok on both (residual 10 ms, 100% of the speech windows locked); one frame
  a second checked (`_previews/qa/bg-swap/F1-sheet.jpg`, `F2-sheet.jpg`): the Solana sign, shelves, LEDs steady, his navy
  sweater, the mic and his gestures kept, his face reads as him. Previews with his voice: `_previews/qa/bg-swap/F1-preview-
  with-voice.mp4`, `F2-...`. Face reframe measured: scale 1.393. **F3 FAILED before any credit:** its window 107.4-112.033
  ran one frame into black (112.000); fixed to 107.4-111.967 and queued as its own turn (`--only F3`, log
  `_previews/qa/bg-swap/face-swap-turn-F3.log`). It runs AFTER the build stage's turn, so the draft shows F3 as filmed;
  F3's swap joins the post-draft fix round with the Envato clips.
- **2026-12-13 19:47, DRAFT v1 DELIVERED -> GATE draft (Mike's).** `_previews/solana-draft-v1-mix.mp4` (4:47.97, music + SFX
  mixed, peak -1.8 dBFS); build stage: 1 card pause 1.5 s + CLIP-1 baked (`ALL.f.paused.mp4`, 288.00 s), 7 caption groups,
  `Solana.tsx`, verify_comp 9 gates PASS. My pass: a frame every 6 s (`_previews/qa/draft-v1-sheet.jpg`): F1 + F2 in the
  Solana room, F3 / F4 / F5 as filmed, every container, receipt, the clip, WB1 and the end cards present. blackdetect: the
  ONLY black stretch is 159.37-160.50, WB1's own opening (a near-black canvas while the dollar coin draws on "Picture a
  dollar"), not a gap. **OPEN for the fix round:** (1) the 8 Envato slots (Mike signs in: `setup_envato.py`), (2) F3's swap
  (queued in its own turn), (3) the music plan's two listens (the 4.6 s pad dip in CH1, the 2 s stop before the close's
  drop), (4) whatever Mike notes on the draft. Resume after his notes: `run.py longform --project "solana" --resume
  --approve draft --sil-pre 0.7 --sil-post 0.7` only once the fix round is done and he approves.
- **2026-12-13 19:55, F3 face swap DONE, QA PASS (mine):** `assets/face-swap/F3-higgsfield-bg-swap.mp4` (6 s, window from 0.4),
  SWAP-RETIME ok (residual 10 ms, 100%), `_previews/qa/bg-swap/F3-sheet.jpg` matches F1 / F2 (room, sweater, mic, face).
  NOT in draft v1 (built before it existed): it goes into the comp in the fix round. Open item (2) is now just that.
- **2026-12-13 21:30, GATE draft APPROVED by Mike** ("this is great! please proceed with the final render"). Before the
  final: F3's swap added to `Solana.tsx` SWAPS (107.4-112.0, startAt 0.4; COVERS / FACE-REFRAME / COMP-IMPORTS lints PASS,
  tsc clean). The 8 Envato slots stay on their benches in the final (Mike did not sign in; a v2 can add them).
  The graph stops at definition_of_done (FINAL promoted to the root, then it waits on yt-delivery.json), so
  stage_longform (the longs.json queue rows + the _previews recycle) does NOT run until Mike asks for the metadata / staging.
- **2026-12-13 21:54, FINAL v1 DONE:** `solana-FINAL.mp4` at the project root (from `_previews/solana-final-v1-mix.mp4`, crf 18
  + music / SFX, 287.97 s, 1920x1080, -19.6 LUFS, peak -1.8 dBFS; verify_final + BROLL-MOTION PASS). F1, F2 and F3 checked
  in the final itself (`_previews/qa/final-faces.png`): the Solana room on all three. The graph stopped as planned at
  definition_of_done (no yt-delivery.json yet). NEXT, only when Mike asks: his metadata block (`yt-delivery.json` +
  `scripts/yt_delivery.py`), then a re-drive runs stage_longform (longs.json rows, the _previews recycle). Optional v2:
  the 8 Envato clips after he signs in. Graph run log: `_previews/final-run.log`.
- **2026-12-14, TITLE LOCKED by Mike:** "Wall Street Isn't Talking About Solana. It's Building On It." (his CH1 opening line;
  picked from 6 options, "i like 1"). It goes into `yt-delivery.json` `title` when he asks for the metadata.
- **2026-12-14, THUMBNAIL takes A to D** (Mike: "a thumbnail like this one" = his Pieverse thumbnail youtu.be/7x2CVZQG6WQ,
  text "It's Happening Now", the Solana logo in colour, Solana colours, the orange glow on him slightly purple). Built in
  code (`thumbnail/README.md`, `thumbnail/build/`), sheet `thumbnail/takes/takes-sheet.jpg`. **PICKED: take C** ("take C is good": black badge, stronger purple), delivered
  as `thumbnail/solana-thumb.png` + `thumbnail/solana-thumb-1920.jpg` (the upload file).
- **2026-12-14, METADATA delivered** ("Give me the metadata"): `yt-delivery.json` + `YT-DELIVERY.md` at the root, YT-DELIVERY ok
  (5 chapters, 2 music codes, 10 keywords + 4 misspellings, 209 tag chars). **TRAP:** yt-delivery.json now exists, so the next
  `run.py longform --project solana` re-drive passes definition_of_done and runs stage_longform at once (longs.json rows +
  the _previews recycle). Re-drive only when Mike asks to stage / queue it.

## Open flags (load-bearing)

- (none yet)
