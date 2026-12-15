# solana - AS-RECORDED (build the edit to THIS, not the plan)

_Written 2026-12-13 by the as-recorded author, after GATE spine. Format owner: `screenplay.md` § "AS-RECORDED.md - the as-BUILT variant"; shape: `skills/doc-reference/AS-RECORDED.reference.md`; lint: `skills/doc-reference/lint_as_recorded.py`. Quote what was SAID; only Whisper mishears are corrected; timecodes are FINAL-spine seconds; no em dashes._

_Authoritative as-built script, transcribed from the FINAL spine after the full spine-prep chain (compress -> defumble -> cover-blackout -> coarse desilence 700 ms min-silence, pads 0.15 / 0.15, face pauses kept -> Mike's Adobe Podcast Studio Enhance Speech, remuxed). At the spine review Mike called no bursts and set the final silence definition to the coarse pass (`--sil-pre 0.7 --sil-post 0.7`), so there was no burst removal, no second desilence and no content cut. Per longform-edited house rule #6 the edit is cued off THIS, not SCREENPLAY.md. Divergences are listed at the bottom._

- **Final spine:** `spine/ALL.d.enhanced.mp4` - 281.47s (4:41.47), 1080p30 (1920x1080, nominal 30 fps; 8436 frames, so the stream averages 29.97 fps: cue by timestamp). LOCKED.
- **Transcript (cue source):** `spine/ALL.d.enhanced.medium-words.json` (Whisper medium, word-level, 691 words, NOT hand-edited; byte-identical to `ALL.c.desilenced.medium-words.json`, because the enhance pass changed the audio only). Human-review breakdown: `spine/ALL.d.enhanced.segments.txt`.
- **Timecode chain:** `raw/2026-12-13 12-41-29.mkv` (816.43s) -> `ALL.lowbps.mp4` (re-encode, same clock, 816.43s) -> `ALL.a.defumbled.mp4.spans.json` (lowbps -> a: 21 fumble spans cut, 22 keeps, 816.43s -> 611.37s) -> `ALL.b.blackout.mp4.cover.json` (a -> b: NO time shift; 4 cover spans blacked, 5 face windows left as filmed, 611.37s) -> `ALL.c.desilenced.map.json` (b -> c: 51 silence cuts, 330.12s removed, pads on cover only, the 5 face pauses kept, 611.37s -> 281.48s; the map's own `out_total` reads 281.25s, but the words were transcribed off the spine file itself, so no remap applies to them) -> `ALL.d.enhanced.mp4` (c -> d: audio remux only, NO time shift, 281.47s). There is no `.cuts.json` in `spine/` (no burst removal, no content cut). **Every timecode below is already a FINAL-spine coordinate; the comp cues directly off them.**
- **Spine-prep chain in `spine/`:** `lowbps` -> `a.defumbled` -> `b.blackout` -> `c.desilenced` -> `d.enhanced` (plus `solana FINAL.wav`, the WAV handed to Adobe, and the enhanced WAV it came back as).

## FACE windows

From `blackdetect` (d=0.3, pix_th=0.10) on `ALL.d.enhanced.mp4` (non-black = FACE). Everything else is BLACK VIDEO and must be covered in the comp. Face 21.87s of 281.47s = **7.8% / cover 92.2%**. Zero orphans: every window lands on a scripted `[FACE]` beat, and all 5 scripted face beats have a window (the screenplay's cap is 5). The windows match the DRAFT in `assets/face-swap/windows.json` (F1 0.0-5.0, F2 32.7-38.0, F3 107.4-112.0), so the Higgsfield background swap can use them as they are.

| # | window (s) | content (as spoken) | scripted beat |
|---|---|---|---|
| 1 | 0.000-5.000 | "So Wall Street isn't talking about Solana anymore, it's building on it." (words 0.00-5.10; Whisper's end pad runs past the picture) | CH1 Beat 1 `[FACE]` (locked hook) |
| 2 | 32.700-38.033 | "Smart money is putting its chips down on Solana before the products even go live." (words 32.94-38.06) | CH1 Beat 3 `[FACE]` (locked thesis) |
| 3 | 107.400-112.033 | "(and) the company that holds Wall Street's assets just puts Solana on its roadmap." (the picture opens inside "and", 107.14-107.58) | CH2 Beat 3 `[FACE]` (the landing) |
| 4 | 258.300-263.233 | "And I believe Solana is set to explode in the coming year." (words 258.34-263.26) | CH5 Beat 3 `[FACE]` (locked conviction) |
| 5 | 279.500-281.467 | "And I'm gonna catch you guys later." (words 279.56-281.32; the picture runs to the end of the spine) | CH5 Beat 4 `[FACE]` (sign-off) |

Captions (track default: the hook and any face hold over 5 s): window 1 (5.00 s, the hook) and window 2 (5.33 s) are captioned; windows 3 (4.63 s), 4 (4.93 s) and 5 (1.97 s) fall under 5 s.

## Whisper mishears to FIX in any captions / on-screen text

One line per correction, wrong -> right, with the timecode. The word-time JSON stays un-edited; this list is re-applied at caption build.

- 32.94-33.34 "Smart Money" -> "Smart money" (Whisper capitalized "Money"; a common noun, as at 249.10. This is the CAPTIONED thesis face line: see Flags for the one listen it needs).
- 58.88-59.48 "$4" ".7" -> "4.7" (Whisper split one number into two word tokens; join them at caption build). Same split at 115.84 "2" ",400" -> "2,400" · 123.92 "$1" ".2" -> "1.2" · 180.28 "$1" ".3" -> "1.3" · 195.56 "18" ".8" -> "18.8" · 210.68 "1" ".1" -> "1.1".
- 8.28, 58.88, 123.92, 180.28 the "$" Whisper writes in front of a spoken "... dollars" is transcript text, not on-screen copy: on screen, money is written the way Mike types it (114T, 4.7 QUADRILLION, 1.2T+, 1.38B), never with a currency sign (SCREENPLAY "On-screen copy").
- 99.06-99.28 "JP Morgan" -> "JPMorgan" (the bank's own spelling, SCREENPLAY CH2).
- 148.94-149.36 "Zelle USD" -> "ZelleUSD" (the product name; said "Zelle U S D").
- 13.58 "12" -> "12," (the date "November 12, 2026": Whisper wrote "12," and the caption builder dropped the comma; short visual-qa 2026-12-14).
- 8.28 "$114" -> "114" (on-screen money carries no currency sign, the 8.28 note above; the short's caption read "holds $114", 2026-12-14).
- 156.68-157.06 "Zelle USD" -> "ZelleUSD" (same).
- 193.40 "Sol" -> "SOL" (the ticker).
- 197.36 "Sol" -> "SOL" (the ticker).
- 241.66 "Sol" -> "SOL" (the ticker; its word time is collapsed, see Flags).
- 279.92-280.00 "going to" -> "gonna" (Whisper's normalization: "going" is 80 ms; the cover-blackout pass heard "gonna"; the screenplay line is "I'm gonna catch you guys").
- 173.00 "day" -> "date" (PROBABLE, p 0.91: the t of "date" drops before "yet"; the checked fact is "no launch date yet"; WB1's badge reads "IN TESTING · NO LAUNCH DATE" either way. Confirm with one listen if the line is ever captioned).
- Persona `terminology_rules` checked: ZERO hits in this spine (tau, Casper, Caspie, Cassie, Cappy, ghost, WMA, scion, NYX, Perps Pad). Names Whisper heard right, no fix: "Alex Lang" (her own on-stage introduction), "Alpenglow" (one word), "Anchorage Digital", "Western Union", "Citi", "Fidelity".

## AS-RECORDED beats (timecodes = FINAL spine)

Guard numbering below = the SCREENPLAY's seven `[!WARNING]` blocks in order: [!WARNING 1] never "live" for DTCC or Zelle · [!WARNING 2] 114T is not coming to Solana, Solana is not the only network · [!WARNING 3] the wrong Zelle lines (users, 1.25M, mainnet, India, Leonhard, speed and cost as Zelle's words) · [!WARNING 4] never "the same week" · [!WARNING 5] flow and record overstatements · [!WARNING 6] network overstatements (150 ms is a TARGET) · [!WARNING 7] no price target, no promise, no "pumped".

### CH1 - THE HOOK (0.00-46.20) · card OFF · Bed A

Measured 46.2 s against the ~36 s budget.

| TC | as recorded (the actual words) | vs screenplay |
|---|---|---|
| 0.00 | [FACE] "So Wall Street isn't talking about Solana anymore, it's building on it." | KEPT (locked `[SAY-EXACT]` `[FACE]`; minor drift: a leading "So", p 0.29, heard by both transcription passes; the two sentences run as one) · guard [!WARNING 1] HELD ("building", never "live") |
| 5.54 | "DTCC is the company that holds $114 trillion of Wall Street's assets." | KEPT (said "114 trillion dollars") · guard [!WARNING 2] HELD |
| 13.04 | "On November 12, 2026, it announced plans to connect to Solana." | KEPT · guard [!WARNING 1] HELD ("announced plans") |
| 18.70 | "Then there's Zelle, the payment network owned by seven of America's biggest banks." | KEPT |
| 24.58 | "Four days later, it stood on Solana's stage and it said it's building this digital dollar on Solana." | CHANGED ("and it said it's building this digital dollar" for "and said it's building its digital dollar") · guards [!WARNING 4] HELD ("Four days later") and [!WARNING 1] HELD ("building") |
| 32.94 | [FACE] "Smart money is putting its chips down on Solana before the products even go live." | KEPT (locked `[SAY-EXACT]` `[FACE]`, word for word as transcribed; low confidence on "Smart money" and "its", one listen before the caption, see Flags) |
| 38.20 | "And with that said, I believe it is set to explode in the coming years." | CHANGED (locked `[SAY-EXACT]` `[COVER]`: "And with that said, I believe it is" for "And I believe it's") · guard [!WARNING 7] HELD (first person, no number) |
| 43.42 | "So let's see how this all fits together." | CHANGED (handoff: "So let's see how this all fits together." for "So, here's how it all fits together.") |

### CH2 - DTCC (46.20-112.36) · card ON "WALL STREET'S PLUMBING" · Bed B

Measured 66.2 s against the ~55 s budget. The card pause goes in the 300 ms gap between "together." (ends 45.90) and "So" (46.20).

| TC | as recorded (the actual words) | vs screenplay |
|---|---|---|
| 46.20 | "So what is DTCC?" | KEPT |
| 48.28 | "When a stock trades on Wall Street, DTCC is the company behind the scenes that settles the trade and holds the asset." | KEPT ("behind the scenes" = Mike's own GATE 1 rewording, said as approved) |
| 56.36 | "And in 2025 alone, it processed $4.7 quadrillion of transactions." | KEPT (the trim-first line, said; "4.7 quadrillion dollars") |
| 63.82 | "On October 28, 2026, DTCC switched on a service that can turn those assets into tokens." | KEPT ("can" kept) |
| 71.76 | "A token is a digital version of an asset that can move on a blockchain around the clock." | KEPT (minor drift: "an asset" for "the asset") |
| 77.26 | "It started on two networks." | KEPT |
| 78.92 | "Then on November 12, DTCC announced plans to bring it to Solana in the second half of 2027." | KEPT · guard [!WARNING 1] HELD ("announced plans", "second half of 2027") |
| 87.16 | "So far, DTCC has named just five networks and Solana is one of them." | KEPT (minor drift: one sentence, "and Solana is") · guard [!WARNING 2] HELD ("So far", one of five) |
| 93.38 | "And 20 firms have already signed up for that service, including Bank of America, Citi, JPMorgan, Morgan Stanley, and Fidelity." | KEPT ("that service" kept, as the NOTE asked: the 20 signed up for the service, not for Solana) |
| 102.00 | "Now this isn't just retail trading." | CHANGED (adds "just": "isn't just retail trading" for "isn't retail trading"; see Flags for the on-screen framing) |
| 104.50 | "These tokens move between registered institutions and" | KEPT (runs on into the face line with "and") |
| 107.58 | [FACE] "the company that holds Wall Street's assets just puts Solana on its roadmap." | KEPT (minor drift: "puts" heard, p 0.28, where the script and the cover-blackout pass have "put"; the line starts as the tail of the "and" sentence) · guard [!WARNING 1] HELD ("on its roadmap") |

### CH3 - ZELLE (112.36-173.72) · card OFF · Bed B (continues, a carve)

Measured 61.4 s of speech (+ CLIP-1, 5.0 s) against the ~58 s + 5 s budget. WB1's window = 152.72-173.48 (20.8 s, inside Mike's 15 to 30 s); no card pause and no clip falls inside it.

| TC | as recorded (the actual words) | vs screenplay |
|---|---|---|
| 112.36 | "Now Zelle is the payment network built into more than 2,400 US banks and credit unions and seven of the biggest banks own it." | KEPT (minor drift: "Now Zelle is the payment network" for "Now, Zelle. It's the payment network") |
| 121.10 | "In 2025, Zelle moved more than $1.2 trillion and 100 million accounts use it in a single month." | KEPT (the trim-first sentence, said; joined with "and"; "use" heard, p 0.66, for "used") · guard [!WARNING 3] HELD ("accounts", never "users") |
| 129.88 | "Then on November 16, 2026, Zelle's Alex Lang walked into Solana's main stage in London." | CHANGED ("walked into" for "walked onto", p 0.94: what he said) |
| 138.48 | "Here's what she said." | KEPT (the CLIP-1 set-up line; it ends the sentence) |
| 139.48 | (clip insert CLIP-1 lands here; the set-up line ends "...main stage in London. Here's what she said.") | KEPT · INSERT CLIP-1 (5.0 s, the speaker's own voice; the splice is the trough after "said") · "said." ends 139.48, "That" starts 139.64: a 160 ms trough |
| 139.64 | "That isn't a crypto company talking." | KEPT |
| 141.76 | "It's the payment network of America's biggest banks." | CHANGED ("It's" for "That's") |
| 145.06 | "So here's what they're building." | KEPT |
| 146.66 | "Zelle has its own digital dollar called ZelleUSD backed one to one by real dollars." | KEPT |
| 152.72 | "Picture a dollar sitting in a US bank." | KEPT (WB1 opens) |
| 155.14 | "The plan is it becomes ZelleUSD." | KEPT ("The plan is" kept) |
| 157.96 | "It travels across Solana and it lands in another country." | KEPT · guard [!WARNING 3] HELD (no India named) |
| 161.02 | "And on stage, they tested a private transfer." | KEPT · guard [!WARNING 3] HELD (no 1.25M, no mainnet or devnet) |
| 164.36 | "The public can't see the amount, but the bank and Zelle's network operator still can." | KEPT |
| 169.20 | "But just remember, this is still being built and tested." | CHANGED ("But just remember," for "Here's the thing."; Mike's own lead-in, RESOLVED in PROJECT-LOG) · guard [!WARNING 1] HELD |
| 172.32 | "There's no launch day yet." | KEPT ("day" is a probable mishear of "date", see the mishears; "and" dropped, a new sentence) · guard [!WARNING 1] HELD |

### CH4 - THE CHIPS ON THE TABLE (173.72-227.26) · card OFF · Bed B (continues, a carve)

Measured 53.5 s against the ~45 s budget. Every trim-first line in this chapter was said.

| TC | as recorded (the actual words) | vs screenplay |
|---|---|---|
| 173.72 | "And they're not alone." | KEPT |
| 174.92 | "Four more chips already on the table." | KEPT (minor drift: no "are" heard; it may be contracted) |
| 177.96 | "First, ETFs." | KEPT (minor drift: "ETFs" for "the ETFs") |
| 179.82 | "More than $1.3 billion has gone into US spot Solana funds since they launched." | KEPT · guard [!WARNING 5] HELD ("has gone into", never "pouring", never "record") |
| 186.66 | "And Morgan Stanley launched its own in July of 2026." | KEPT · guard [!WARNING 5] HELD (never "the first US bank") |
| 190.26 | "Second, 24 public companies now hold SOL on their balance sheet." | KEPT |
| 195.22 | "Around 18.8 million SOL in total." | KEPT |
| 198.70 | "Third, Western Union." | KEPT |
| 200.90 | "Its digital dollar has been live on Solana since May of 2026." | KEPT · guard [!WARNING 1] HELD ("live" said of Western Union's USDPT, which IS live; never of DTCC or Zelle) |
| 205.26 | "Issued by Anchorage Digital, the same bank behind Zelle's." | KEPT |
| 209.22 | "And fourth, more than 1.1 million holders already hold tokenized real world assets on Solana." | CHANGED ("hold" for "own"; the trim-first chip, said) · guard [!WARNING 5] HELD (holders, never a dollar "record") |
| 215.34 | "And the network itself just got an upgrade called Alpenglow." | KEPT (the trim-first beat, said) |
| 220.50 | "A transaction used to take around 13 seconds to become final." | KEPT |
| 224.40 | "The new target is around 150 milliseconds." | KEPT · guard [!WARNING 6] HELD ("target") |

### CH5 - SET TO EXPLODE (227.26-281.47) · card OFF · Bed B (continues, rising to the close)

Measured 54.2 s against the ~48 s budget. CTA close, not the hard-out: the take runs on past the conviction line into the CTA and the sign-off.

| TC | as recorded (the actual words) | vs screenplay |
|---|---|---|
| 227.26 | "So line it all up." | KEPT |
| 228.90 | "The funds are live." | KEPT |
| 230.46 | "Western Union's dollar is live." | KEPT |
| 232.58 | "The upgrade is live." | KEPT |
| 234.22 | "Zelle is building." | KEPT · guard [!WARNING 1] HELD |
| 235.46 | "And DTCC is planned for the second half of 2027." | KEPT · guard [!WARNING 1] HELD |
| 239.82 | "And interestingly, SOL is actually trading lower than the day DTCC made its announcement." | CHANGED ("And interestingly," for "Here's the thing."; Mike's own lead-in, RESOLVED in PROJECT-LOG) · guard [!WARNING 7] HELD (no price, low or percent said) |
| 246.24 | "The whole market is down." | KEPT |
| 247.68 | "And that's exactly when smart money builds." | KEPT (minor drift: "smart money" for "the smart money"; a new sentence) · guard [!WARNING 5] HELD (never "pouring in") |
| 250.52 | "When the price is down and nobody is paying attention." | KEPT (minor drift: "When" for "while", "nobody is" for "nobody's") |
| 254.46 | "The chips are being put down." | KEPT (locked `[SAY-EXACT]` `[COVER]`; heard as "The chips" for "All the chips": "The" runs 380 ms, so "All the" may be squeezed into it; one listen, see Flags) |
| 256.32 | "Everything is being put in place." | KEPT (locked `[SAY-EXACT]` `[COVER]`) |
| 258.34 | [FACE] "And I believe Solana is set to explode in the coming year." | CHANGED (locked `[SAY-EXACT]` `[FACE]`: "year" for "years", p 0.98, and the cover-blackout pass heard "year" too) · guard [!WARNING 7] HELD (first person, no number) |
| 263.36 | "So click that like button and comment below." | KEPT |
| 266.16 | "And tell me where you think Solana goes from here." | KEPT |
| 268.96 | "And click that link in the description if you want to get involved with one of the most successful by many metrics, one of the most successful crypto communities ever." | CHANGED ("if you want to get involved with one of the most successful by many metrics, one of the most successful crypto communities ever" for "to get involved in the best community ever"; the repeated "one of the most successful" is him restating on purpose, not a typo) · CTA guard HELD (no price, no membership tier) |
| 279.56 | [FACE] "And I'm gonna catch you guys later." | KEPT (adds a leading "And") |

## Divergences from SCREENPLAY.md

- **Dropped:** NONE. Every scripted spoken line was said, including all four trim-first lines (the 4.7 quadrillion line at 56.36, the 100 million accounts sentence at 121.10, the fourth chip at 209.22, the Alpenglow beat at 215.34). The CTA was said, so the hard-out option is not in play.
- **Changed, RESOLVED by Mike 2026-12-13 (PROJECT-LOG):** 169.20 "But just remember," and 239.82 "And interestingly," replace both scripted "Here's the thing." lead-ins (now persona `caveat_lead_ins`). 48.28 "behind the scenes" is his GATE 1 rewording, said as approved.
- **Changed, built as said (Mike listened to the whole spine at GATE spine_review, "It's pretty good", and approved GATE spine, 2026-12-13):** 24.58 "and it said it's building this digital dollar" · 43.42 the handoff "So let's see how this all fits together." · 102.00 "isn't just retail trading" · 129.88 "walked into" · 141.76 "It's the payment network" · 209.22 "hold" for "own" · 268.96 the CTA wording.
- **Changed on a LOCKED line, OPEN (the spine gate is already approved, so these ride to GATE plan):** 38.20 the locked COVER line gained "And with that said," and reads "I believe it is set to explode in the coming years." (meaning and guard intact) · 258.34 the locked FACE line ends "in the coming year." singular, against "years" in the script and in his own line at 38.20; the edit builds to the take, and any caption, kinetic pop or end-card text that quotes the line quotes "year" unless Mike rules otherwise · 254.46 "The chips" vs the locked "All the chips": one listen (the music plan's step-up cue is 254.46 either way).
- **Added (ad-libs):** 0.00 "So" in front of the locked hook · 38.20 "And with that said," · 102.86 "just" · 273.02-279.30 "one of the most successful by many metrics, one of the most successful crypto communities ever" · 279.56 "And" in front of the sign-off. All kept as content (a long ad-lib is content, not overrun); no trim guidance.
- **Guards:** all seven `[!WARNING]` blocks HELD on the take. [!WARNING 1] at 0.00, 13.04, 24.58, 78.92, 107.58, 169.20, 172.32, 234.22, 235.46 ("live" is said only of the funds, Western Union's dollar and the upgrade, all live per DATA.md) · [!WARNING 2] at 5.54, 87.16 (no 30T, no securities count, Solana one of five) · [!WARNING 3] at 121.10, 157.96, 161.02 (accounts not users; no 1.25M, mainnet, devnet, India or Leonhard; no speed or cost reason put in Zelle's mouth) · [!WARNING 4] at 24.58 ("Four days later") · [!WARNING 5] at 179.82, 186.66, 209.22, 247.68 · [!WARNING 6] at 224.40 ("target") · [!WARNING 7] at 38.20, 239.82, 258.34 (first person, no number, no target; "coming year" is still a belief with no number).
- **Clip inserts (Convention 6):** CLIP-1 set-up line said -> KEPT at 139.48, splice in the trough after "said" (139.48 -> 139.64). Its row in SCREENPLAY `## CLIP-INSERTS` still reads PROPOSED; GATE screenplay was approved as a whole on 2026-12-13 and PROJECT-LOG's delivered estimate counts CLIP-1, so it rides in. CLIP-2 and CLIP-4 were REJECTED in the screenplay and CLIP-3 is HELD on the bench (no set-up line was scripted or said for any of them): none is placed.

## Flags carried into the edit

- 5.54 fact-framing trap: the VO says "holds $114 trillion of Wall Street's assets"; the graphic shows "114T IN CUSTODY" next to DTCC, never next to Solana, and never "COMING TO SOLANA" ([!WARNING 2]).
- 24.58 the VO says "Four days later"; the on-screen pop is "4 DAYS LATER" with the date chip "NOVEMBER 16, 2026", never "THE SAME WEEK" ([!WARNING 4]).
- 102.00 fact-framing trap: the VO says "this isn't JUST retail trading", which on its own could suggest retail is part of it; the DTCC tokens move only between DTC-registered wallets, so C1's final state keeps "REGISTERED WALLET" and never shows a retail or consumer tile.
- 107.58 the VO says "puts Solana on its roadmap"; C1's Solana tile stays "PLANNED · SECOND HALF OF 2027" on a dashed path, never a LIVE chip ([!WARNING 1]).
- 121.10 the VO says "100 million accounts use it in a single month" (present tense); the graphic reads "100M ACCOUNTS IN ONE MONTH · DECEMBER 2025", accounts and never users ([!WARNING 3]).
- 129.88 the VO says "Zelle's Alex Lang"; CLIP-1's burned caption reads "Alexandra Lang, Zelle": both are her (her own on-stage introduction is "Alex Lang").
- 179.82 the VO says "more than $1.3 billion"; C5 tile 1 shows "1.38B NET INFLOW · US SPOT SOL FUNDS · SINCE LAUNCH" (Farside, 1,384M through 2026-12-11), never "RECORD" or "POURING IN" ([!WARNING 5]).
- 190.26 / 195.22 the VO says "24 public companies" and "around 18.8 million SOL", the CoinGecko read of 2026-12-13, the record day; the graphic shows the numbers he SAID, dated, even if a render-day re-pull drifts.
- 209.22 the VO says "more than 1.1 million holders"; the graphic shows "1.1M+ HOLDERS", never the dollar value as a record ([!WARNING 5]).
- 220.50 fact-framing trap: the VO says "around 13 seconds"; the screenplay's C7 bar reads "AROUND 12.8 S" (solana.com's own figure). Both are sourced (DATA.md conflicts list: "Either, rounded"); keep "AROUND" on the bar either way.
- 224.40 the VO says "the new target is around 150 milliseconds"; the C7 bar keeps the word "TARGET", never a measured "150 MS FINALITY" ([!WARNING 6]).
- 239.82 the VO says no number; C19 (a real-site capture, never restyled) carries the price. Capture it dated to the record day (2026-12-13, SOL 57.45 against 83.24 on 2026-11-12) so the spoken line stays true on screen ([!WARNING 7]).
- 258.34 vs 38.20: "in the coming year" (face, singular) and "in the coming years" (cover, plural). Any on-screen text quotes each one as said; no number rides with either.
- 268.96 the CTA says "one of the most successful crypto communities ever"; the end card stays the community link lower-third only, with no superlative printed and no price or tier.
- 0.00 ambiguous audio: "So" (p 0.29) on frame one of the captioned hook; both transcription passes heard it, so it is quoted; one listen decides whether the caption starts on "So" or "Wall".
- 32.94-33.86 ambiguous audio: "Smart money" (p 0.39 / 0.48) and "its" (p 0.58) in the CAPTIONED thesis face line; the cover-blackout pass heard "So my money is putting this chips down". One listen before the caption is built.
- 110.30 ambiguous audio: "puts" (p 0.28) vs "put" (the script and the cover-blackout pass); uncaptioned face window (4.63 s), matters only if a caption or text quotes it.
- 128.02 low-confidence word: "use" (p 0.66) vs "used"; cover line.
- 174.92 "Four more chips already on the table.": no "are" heard; check at captions if ever captioned.
- 241.66 cue trap: "SOL" has a collapsed 20 ms word time (p 0.03). Cue off "interestingly" (240.10-241.04) or "is" (241.68), never off "SOL".
- 244.40 low-confidence word: "made" (p 0.17), consistent with the script.
- 254.46 ambiguous audio: "The" (380 ms) vs the locked "All the"; one listen; the music step-up cue is 254.46 either way.
- Picture cuts: face window 1 ends at 5.00 while Whisper ends "it." at 5.10 (its end pad); face window 3 opens at 107.40 inside "and" (107.14-107.58). Both are the picture as the cover-blackout pass baked it.
- Splice points: the CH2 card pause sits in the 300 ms gap 45.90 -> 46.20; CLIP-1 sits in the 160 ms gap 139.48 -> 139.64. Run `lint-pause-silence.py` on the source spine before either is baked.
- `[VERIFY]` items from DATA.md still open at render: the US spot SOL fund flow (Farside 1,384M through 2026-12-11) · the public-company holdings (CoinGecko, 24 companies, 18,822,495 SOL) · the real-world asset holders (rwa.xyz, 1,142,428) · SOL against 83.24 and the 30-day change of Bitcoin and Ethereum (C19, load-bearing) · any ZelleUSD launch date or India go-live in the Early Warning and Zelle newsrooms · anything Solana or DTCC published after 2026-11-18 · CLIP-1's window snapped to the silence at capture · the issuer names behind FSOL, GSOL, VSOL, SOEZ and TSOL (no issuer logo on screen beyond Bitwise and Morgan Stanley) · Stellar's "first half of 2027" (off screen) · "devnet" (off screen).
- Runtime measured: the spine is 4:41.47 (281.47 s, 691 spoken words against 662 scripted). With CLIP-1 (5.0 s) and the one CH2 card pause (about 1.5 s) the delivered video measures about 4:48, against the 4:00 to 4:30 window and its hard 4:30 ceiling, so about 18 s over. Per chapter: CH1 46.2 s (budget ~36), CH2 66.2 s (~55), CH3 61.4 s + 5.0 s clip (~58 + 5), CH4 53.5 s (~45), CH5 54.2 s (~48). Mike was told the 4:47 estimate at the spine review (PROJECT-LOG). Measurement only.
