# solana - SCREENPLAY

_Pre-production screenplay for GATE 1, written 2026-12-13. Format owner: `screenplay.md` (Convention 5); shape: `skills/doc-reference/SCREENPLAY.reference.md`; lint: `skills/doc-reference/lint_screenplay.py`. Every tagged line = emoji + backticked tag; a locked line = 🔒 `[SAY-EXACT]` then its gate; one job per line; no em dashes; no cold open._

- **Working title:** Smart Money Is Going All In on Solana (working title; alternates for Mike at GATE 1: "Wall Street Is Building on Solana" · "DTCC and Zelle Are Coming to Solana" · "Why I Think Solana Is Set to Explode")
- **Track:** longform-edited (16:9, heavily edited), crypto channel.
- **Archetype / register:** bullish thesis, news-anchored, "the pieces are being put in place". Gear map: **CH1 = gear 3** (energetic, declarative hook) → **CH2 = gear 2** (explainer, declarative edges) → **CH3 = gear 2** (explainer, one third voice) → **CH4 = gear 2 rising to 3** (rapid proof) → **CH5 = gear 3** (conviction close, the music rises).
- **Spine architecture:** full-screen GATED face (longform-edited.md house rule #6). **5 `[FACE]` beats in the whole video** (CH1: the locked hook, the locked thesis · CH2: the landing · CH5: the locked conviction line, the sign-off). Every other line is `[COVER]`.
- **Captions:** the track default (the hook and any face hold over 5 s).
- **Look (Mike, 2026-12-13):** DARK mode for every deck card, chart, diagram and container (`--container-theme dark`). Mostly black. Solana's own two colors are the only accents, measured off solana.com/branding: purple #9945FF and green #14F195. Never a rainbow.
- **Animation (Mike):** a LOT of it. The animated charts and the system-design diagram are the main cover, in the MoGraph direction: ring fills, count-ups, packets moving along paths, glow tiles lighting up. No static stills where a number can move.
- **Whiteboard (Mike):** ONE beat, WB1, in CH3 (the Zelle money flow), around 24 s, never more than 30 s in the whole video. Pen `mograph-solana` (the `mograph-black` style re-colored to Solana's purple and green). Graph setting `--whiteboard-share 0.055-0.115`.
- **Music (Mike, 2026-12-13):** the energetic bed plays in CH1 only. CH2 to CH4 ride the low-energy sections of ONE other track at bed level. That same track's higher-energy section comes in for the close and builds into the last word.
- **Target runtime:** around 4:08 delivered (window 4:00 to 4:30, HARD ceiling 4:30). Speech 662 words, around 4:01 at ~165 words a minute + CLIP-1 at 5.0 s + ONE card pause of around 1.5 s. That leaves around 20 s of headroom. Lines flagged 💬 trim-first come out first if a take runs long (together 63 words, around 23 s). Per-chapter budgets on each chapter header.
- **Fact source:** every number, date, name and quote traces to `DATA.md` in this folder (compiled 2026-12-13). Chart IDs C1 to C19 = DATA.md CHART-SOURCE INDEX. Both headline deals are ANNOUNCED PLANS: the script says "announced plans", "is building", "planned for", never "is live".

---

## THE HOOK / THESIS

Two pieces of the traditional financial system said they're coming to Solana, 4 days apart. On November 12, 2026, DTCC, the company behind clearing, settlement and custody for US securities (114T in custody, 4.7 quadrillion of transactions processed in 2025), announced plans to connect its Tokenization Service to Solana, planned for the second half of 2027 (DATA.md T1, T2). On November 16, 2026, on stage at Solana's Breakpoint conference in London, Zelle, the payment network owned by 7 of the largest US banks (1.2T+ sent in 2025), said Solana is the partner it chose and that it's building its dollar stablecoin, ZelleUSD, on Solana (T3, T4, T5). Neither is live. Around them, more is already in place: more than 1.3B of cumulative net flow into US spot SOL funds, Morgan Stanley's own fund, 24 public companies holding around 18.8M SOL, Western Union's dollar stablecoin live on Solana since May 4, 2026, more than 1.1M holders of real-world assets, and the Alpenglow upgrade live since October 21, 2026 (Pillars 3 and 4). What the sources support is institutions BUILDING on Solana and LISTING Solana products before the headline products go live. What they don't support is money pouring into SOL right now: the price is lower than on the day of the DTCC news (T8). So the thesis is said the way the facts allow: smart money is putting its chips down before the products go live, and Mike believes, in the first person, that Solana is set to explode in the coming years. No price target, no promise.

> [!WARNING]
> **DO NOT AIR "DTCC is live on Solana", "Wall Street stocks now trade on Solana", "Zelle is live on Solana" or "you can send ZelleUSD".** DTCC's own release says "announced plans" and "planned for the second half of 2027"; its service is live only on Canton and on its own private network. Zelle's own words on stage were "some of the testing that we are doing"; there's no launch date anywhere. Airable instead: "DTCC announced plans to connect its tokenization service to Solana, in the second half of 2027", "Zelle is building its digital dollar on Solana", "it's still being built and tested".

> [!WARNING]
> **DO NOT AIR "114 trillion is coming to Solana", "DTCC just put 30 trillion on-chain", or "DTCC chose Solana" said as if Solana is the only or the first network.** 114T is everything DTC holds; only eligible assets can be tokenized, only if a participant chooses to, and the Solana scope isn't specified. Around 30T is what is ELIGIBLE, not what is on a chain. Solana is the fifth network DTCC has named, and DTCC says more will follow. Never a count of securities at launch (DTCC's own materials say 25 and 34). Never "stocks on Solana in 2027" as a certainty: "tokenized securities" is DTCC's term. Airable instead: "DTCC holds 114 trillion dollars of assets, and Solana is on its roadmap", "so far DTCC has named just 5 networks, and Solana is 1 of them".

> [!WARNING]
> **DO NOT AIR the wrong Zelle lines.** Never "Zelle sent 1.25 million on Solana mainnet" (the figure is Solana Foundation's recap wording; the stage demo was a test between two test banks, and "devnet" is one secondary outlet). Never a USER count ("150 million users"): the company publishes ACCOUNTS, 100 million in one month. Never "over 2 billion transactions" (the company's release says 4.2 billion for 2025). Never Denise Leonhard's lines on why Zelle chose Solana (withdrawn at the Solana Foundation's request on 2026-11-23). Never "ZelleUSD launches in India on Solana" (no source links the three). Never "Zelle chose Solana for speed, low cost or uptime" as Zelle's words: its on-record reason is "to deliver payments at scale". Airable instead: Alexandra Lang's own words from the published stage video, "100 million accounts used it in a single month", "they tested a private transfer on stage".

> [!WARNING]
> **DO NOT AIR "both in the same week" as on-screen copy.** Thursday November 12, 2026 and Monday November 16, 2026 are 4 days apart, in two calendar weeks. Airable instead: "4 days apart", or the two dates.

> [!WARNING]
> **DO NOT AIR the flow and record overstatements.** Never "money is pouring into Solana ETFs" or "record inflows" (6 of the last 13 trading days were zero and the period nets slightly negative). Never "4 billion in Solana staking ETFs" (a stage figure that can't be reconciled with the US tracker). Never "stablecoins on Solana are at a record" (down around 18.6% from a year ago). Never "real-world assets at a record 5 billion" (4.44B at the read). Never "Morgan Stanley, the first US bank with a Solana ETF", "Visa settles in a Solana stablecoin" or "more than 19 banks are moving money on Solana" (single-source or unopened). Airable instead: "more than 1.3 billion dollars has gone into US spot Solana funds since they launched", "Morgan Stanley launched its own in July of 2026", "more than 1.1 million holders".

> [!WARNING]
> **DO NOT AIR the network overstatements.** Never "finality IS 150 milliseconds" as a measurement (Solana's page says it "targets roughly 150 milliseconds"). Never "a million transactions per second", "Solana never goes down", "100% uptime", "thousands of validators", "Firedancer runs X% of the network" or "staking pays 7%". Never the stage numbers that couldn't be reproduced (2.2 million daily wallets, 217 million transactions on the peak day, 370 million of quarterly app revenue). Airable instead: "the new target is around 150 milliseconds, down from around 13 seconds".

> [!WARNING]
> **DO NOT AIR a price target, a promised return, or "SOL pumped on the news".** SOL fell after both announcements, with the whole market (83.24 on 2026-11-12, 57.45 on 2026-12-13). No "guaranteed", no "you will", no multiple, no number for where SOL goes. Airable instead: "I believe Solana is set to explode, in the coming years", said as Mike's conviction, and the plain fact that the price is lower than on the day of the DTCC news.

---

## CHAPTER MAP

| CH | Production name | Job | Bed | Card | Budget |
|---|---|---|---|---|---|
| CH1 | THE HOOK | Hook (opens the video, no cold open): the locked line on Mike's face, the two headlines 4 days apart, the locked thesis, the handoff | Bed A starts (energetic, the only energetic bed) | OFF (pure hook, face is frame one) | ~36 s / ~98 words |
| CH2 | DTCC | What DTCC is, the tokenization service, the November 12, 2026 plan for Solana, the 20 firms signed up. The centerpiece animated system-design diagram C1 | Bed B starts (subtle: the low-energy sections of another track) | **ON: "WALL STREET'S PLUMBING"** | ~55 s / ~151 words |
| CH3 | ZELLE | What Zelle is, the clip of its executive on Solana's stage (CLIP-1), ZelleUSD, the money flow and the private transfer (whiteboard WB1), no launch date | Bed B continues, carved to its quiet plateau and its breakdown | OFF (no new bed) | ~58 s speech + 5 s clip / ~159 words |
| CH4 | THE CHIPS ON THE TABLE | 4 more proofs, counted out (the funds, the treasury companies, Western Union, the real-world asset holders), then the network upgrade. Animated tiles C5 and bars C7 | Bed B continues, carved to its slight lift | OFF (no new bed) | ~45 s / ~123 words |
| CH5 | SET TO EXPLODE | The line-up of what's live and what's planned (timeline C6), the price line, the locked conviction, the CTA (or hard-out, Mike's call) | Bed B continues, carved to its higher-energy section, RIGHT-ALIGNED to the last word | OFF (no new bed) | ~48 s / ~131 words |

The chapter map above is the spine; CH1 carries the hook and the opening, nothing comes before it.

---

## PRODUCTION CONVENTIONS

| Tag | Means |
|---|---|
| 👤 `[FACE]` | spoken, Mike full-screen to camera. SPARSE: one sentence as punctuation (tight pairs allowed) |
| 🗣️ `[COVER]` | spoken, VO over container / diagram / receipt / b-roll. The DEFAULT |
| 🔒 `[SAY-EXACT]` | spoken verbatim, the locked words. A locked line carries its gate written out: 🔒 `[SAY-EXACT]` 👤 `[FACE]` or 🔒 `[SAY-EXACT]` 🗣️ `[COVER]` |
| 🎬 `[SHOW]` | on-screen direction (chart, container, receipt, b-roll cue). Not spoken |
| 💬 `[NOTE]` | a note / recommendation to Mike, NOT in the video |
| 🔍 `[VERIFY]` | confirm before it goes on screen |
| 🎞️ `[INSERT]` | a third-party clip plays with its OWN voice while the spine pauses (Convention 6). Names its CLIP-<n> row. Not spoken |

**Title cards (Convention 2):** a card lands ONLY at a chapter that STARTS A NEW music bed; a chapter that continues a bed flows in cardless. The card set falls out of the MUSIC-MOOD-PLAN. This video has 2 beds, so it has ONE card (Mike's cap: at most 3):

| Chapter | Bed | Card |
|---|---|---|
| CH1 THE HOOK | Bed A starts | OFF (pure hook) |
| CH2 DTCC | Bed B starts | ON, "WALL STREET'S PLUMBING" |
| CH3 ZELLE | Bed B continues (a carve, not a bed change) | OFF |
| CH4 THE CHIPS ON THE TABLE | Bed B continues (a carve) | OFF |
| CH5 SET TO EXPLODE | Bed B continues (its higher-energy section) | OFF |

**FACE/COVER rules (Convention 3):** face is gated OFF by default; a face cut is ONE sentence (tight pairs allowed); the line after a face line is explicitly `[COVER]`; build to the transcript, omit beats he did not say.

**Explainer visuals (Convention 4):** system-design containers, code-rendered, one per talking point, spotlight-swapped, all in DARK mode with the two Solana accents. Never tables, never AI images for text. Charts guardrail: a number WE control = our own animated chart; real market or price data shown as proof = a real-site receipt, never restyled; no number ever comes from an image model. Receipts keep their real pixels. No logo is redrawn: bank and company names appear as text.

**On-screen copy:** no day-relative words ("today", "this week"): every card carries the date. Money is written the way Mike types it (114T, 1.38B, 18.8M), never with a currency sign.

**Whiteboard (this video only):** one beat, WB1, the Zelle money flow in CH3 Beat 4. MoGraph style, pen `mograph-solana`, full frame, around 24 s, never more than 30 s. No title-card pause and no clip insert falls inside its window.

**Clip inserts (Convention 6):** CONSIDERED on every video. PROPOSED for this video: ONE clip, CLIP-1, in CH3 Beat 2, after a set-up line that ENDS the sentence, then Mike's resume line. Mike never reads the clip's words. Every candidate is a row in `## CLIP-INSERTS` with a status. Never a muted cover.

---

## CH1 - THE HOOK
**Register:** gear 3, energetic and declarative. Short hammer sentences that assert. No "right?" tags, no hedge, no whole-video preview.
**Title card:** OFF. **Music:** Bed A starts at frame 0 (the video's one energetic bed; see MUSIC-MOOD-PLAN).
**Budget:** ~36 s, ~98 spoken words.

**Beat 1 - the hook (LOCKED opening)**

🔒 `[SAY-EXACT]` 👤 `[FACE]` **Wall Street isn't talking about Solana anymore. It's building on it.**
🎬 `[SHOW]` Frame one of the video is Mike, full screen, captions ON, for the locked pair only. On "building" a kinetic keyword pop, "BUILDING", in Solana green. Then cut to cover.

**Beat 2 - the two headlines, 4 days apart**

🗣️ `[COVER]` DTCC is the company that holds 114 trillion dollars of Wall Street's assets. On November 12th, 2026, it announced plans to connect to Solana.
🎬 `[SHOW]` C3 as an animated count-up tile (dark, purple glow): "DTCC" then "114T IN CUSTODY" counting up. On "November 12th" a 2 s flash of C9, the real DTCC press release headline, its sub-headline highlighted ("DTC-tokenized assets expected to be available on Solana in the second half of 2027."), with a date chip "NOVEMBER 12, 2026".
💬 `[NOTE]` DTCC is said letter by letter: D, T, C, C.
🗣️ `[COVER]` Then there's Zelle, the payment network owned by 7 of America's biggest banks. 4 days later, it stood on Solana's stage, and said it's building its digital dollar on Solana.
🎬 `[SHOW]` C4 opening state: a ring of 7 bank-name discs (text only: Bank of America, Capital One, JPMorgan Chase, PNC Bank, Truist, U.S. Bank, Wells Fargo) lighting one by one around "ZELLE". On "4 days later" a kinetic pop "4 DAYS LATER" and the date chip "NOVEMBER 16, 2026", then a 2 s flash of C13, the real frame of the stage video with Alexandra Lang on stage.

**Beat 3 - the thesis (LOCKED landing)**

🔒 `[SAY-EXACT]` 👤 `[FACE]` **Smart money is putting its chips down on Solana, before the products even go live.**
🔒 `[SAY-EXACT]` 🗣️ `[COVER]` And I believe it's set to explode, in the coming years.
🎬 `[SHOW]` Face for the first locked line only, captions ON. On "And I believe" cut to H0, a full-frame MoGraph motion card: two coin discs labelled "DTCC" and "ZELLE" drop onto a glowing Solana-gradient tile, and the text "BEFORE THE PRODUCTS GO LIVE" types on under it. Text only, no numbers.
🗣️ `[COVER]` So, here's how it all fits together.
💬 `[NOTE]` Handoff alternates for Mike are listed in OPEN QUESTIONS. Bed A leaves on this line; the CH2 card follows.

> [!IMPORTANT]
> CH1 verify list:
> - "Wall Street ... is building on it" = DATA.md T7: supported as "announced / is building / is planned" (DTCC "plans to enable", Zelle "is now building"). ZERO support for "is live". Never ad-lib "live".
> - "Holds 114 trillion dollars of Wall Street's assets" = DTCC's own release, 2026-11-12 and 2026-10-28 ("more than 114 trillion in assets under custody"). Never "114 trillion is coming to Solana".
> - "On November 12th, 2026, it announced plans to connect to Solana" = dtcc.com release of that date, verbatim "announced plans"; receipt C9.
> - "Owned by 7 of America's biggest banks" = Early Warning release, 2026-06-11 (the 7 names on the ring are its list, in its order).
> - "4 days later ... on Solana's stage ... building its digital dollar on Solana" = the stage video of 2026-11-16 (Breakpoint 2026, London) and Solana Foundation's recap of 2026-11-18. "Digital dollar" = ZelleUSD, a dollar-backed stablecoin. Never "the same week" on screen.
> - "I believe it's set to explode" is Mike's conviction, first person. No number rides with it, on screen or spoken.
> - The 2 face lines above, the CH2 landing and the 2 lines in CH5 are the video's ONLY face beats. Do not ad-lib another to camera.

---

## CH2 - DTCC
**Register:** gear 2 explainer, declarative edges. This chapter TEACHES: all cover, one face line at the end.
**Title card:** ON, "WALL STREET'S PLUMBING". **Music:** Bed B starts (subtle: the quiet plateau of a second track, at bed level).
**Budget:** ~55 s, ~151 spoken words.

**Beat 1 - what DTCC is**

🗣️ `[COVER]` So, what is DTCC? When a stock trades on Wall Street, DTCC is the company behind the scenes, that settles the trade, and holds the asset.
🎬 `[SHOW]` C1, THE system-design diagram, opens on its first node only and fills the frame (dark, MoGraph glow tiles): a trade packet travels from "BUYER" to "SELLER" through one big tile, "DTCC · CLEARING, SETTLEMENT, CUSTODY". The tile lights as the packet passes through it.
🗣️ `[COVER]` And in 2025 alone, it processed 4.7 quadrillion dollars of transactions.
🎬 `[SHOW]` C3, the count-up tile, over the same diagram: "4.7 QUADRILLION PROCESSED IN 2025", with "114T IN CUSTODY" held small beside it.
💬 `[NOTE]` Trim-first if CH2 runs long: this line (11 words, around 4 s). The tile then shows 114T only.

**Beat 2 - what it announced (the centerpiece diagram)**

🗣️ `[COVER]` On October 28th, 2026, DTCC switched on a service that can turn those assets into tokens. A token is a digital version of the asset, that can move on a blockchain, around the clock.
🎬 `[SHOW]` C1 grows its second node: "DTC · 114T IN CUSTODY" feeds "DTCC TOKENIZATION SERVICE · LIVE OCTOBER 28, 2026". A share certificate icon passes through the service tile and comes out as a glowing token disc. Small label on "around the clock": "24/7 BETWEEN REGISTERED WALLETS".
🗣️ `[COVER]` It started on 2 networks. Then, on November 12th, DTCC announced plans to bring it to Solana, in the second half of 2027.
🎬 `[SHOW]` C1, the network row draws on: arrows out of the service tile to "CANTON · LIVE" and "DTCC PRIVATE NETWORK · LIVE" (green LIVE chips, packets already moving). On "Solana" the Solana tile lights LAST, in the purple to green gradient, with the chip "PLANNED · SECOND HALF OF 2027" and a dashed path (no packets yet). 2 s flash of C9 on "announced plans".
🗣️ `[COVER]` So far, DTCC has named just 5 networks. Solana is 1 of them.
🎬 `[SHOW]` C1, the last two tiles fade in dimmed, "STELLAR · 2027" and "ARC · 2027", and a counter reads "5 NETWORKS NAMED". The Solana tile stays the bright one.

**Beat 3 - who's signed up, and what it means**

🗣️ `[COVER]` And 20 firms have already signed up for that service, including Bank of America, Citi, JPMorgan, Morgan Stanley and Fidelity.
🎬 `[SHOW]` C1 side panel: "20 FIRMS SIGNED" as a ring that fills to 20, the 5 spoken names popping as text chips. Then a 2 s flash of C15, the real paragraph of the DTCC go-live release listing the 20, highlighted.
💬 `[NOTE]` The 20 signed up for the service, NOT for Solana. The line says "that service" on purpose; keep it.
🗣️ `[COVER]` Now, this isn't retail trading. These tokens move between registered institutions.
🎬 `[SHOW]` C1 final state: token discs moving between two tiles marked "REGISTERED WALLET", label "SAME PROTECTIONS AS THE REAL SHARES".
👤 `[FACE]` The company that holds Wall Street's assets, just put Solana on its roadmap.

> [!IMPORTANT]
> CH2 verify list:
> - "Settles the trade, and holds the asset" = plain words for DTCC's own "clearing, settlement" and "custody and asset servicing" (release boilerplate, 2026-11-12).
> - "4.7 quadrillion dollars of transactions" in 2025 and "114 trillion" in custody = the same boilerplate, verbatim figures.
> - "On October 28th, 2026 ... switched on a service" = DTCC go-live release: "DTS launched on Oct. 28". "Can turn those assets into tokens" keeps the word CAN: only eligible assets, only if a participant chooses to.
> - "It started on 2 networks" = Canton Network and DTCC's private Besu network, both live 2026-10-28. On screen the second one reads "DTCC PRIVATE NETWORK".
> - "Announced plans to bring it to Solana, in the second half of 2027" = DTCC release 2026-11-12, verbatim "is planned for the second half of 2027".
> - "So far ... just 5 networks" = Canton, Besu, Stellar, Arc, Solana (DTCC release + its one-page PDF; coverage counts Solana as the fifth). "So far" stays in the line: DTCC says more networks will follow. The on-screen years for Stellar and Arc read "2027" only ("first half" for Stellar is unverified and stays off screen).
> - "20 firms ... including Bank of America, Citi, JPMorgan, Morgan Stanley and Fidelity" = DTCC go-live release, 20 DTC Participants signed to the service. Never "20 banks chose Solana".
> - "Between registered institutions" = DTCC PDF: transfers "between DTC-registered wallets", "compliance-enabled tokens with transfer restrictions". The label "SAME PROTECTIONS AS THE REAL SHARES" = Brian Steele's quote in the release.
> - "Put Solana on its roadmap" = announced plans, a dated roadmap item. Never "launched on Solana".

---

## CH3 - ZELLE
**Register:** gear 2 explainer. One third voice (the clip), then the whiteboard. All cover.
**Title card:** OFF (Bed B continues, so no card; the chapter flows in on "Now, Zelle."). **Music:** Bed B continues, carved to its quiet plateau, lowest under the whiteboard; it ducks on its own under the clip.
**Budget:** ~58 s of speech + the 5.0 s clip, ~159 spoken words. The whiteboard beat WB1 lives here: around 24 s, never more than 30 s.

**Beat 1 - what Zelle is**

🗣️ `[COVER]` Now, Zelle. It's the payment network built into more than 2,400 US banks and credit unions, and 7 of the biggest banks own it.
🎬 `[SHOW]` C4, the Zelle scale tiles (dark, green glow): "2,400+ BANKS AND CREDIT UNIONS" as a field of small dots filling in, then the ring of 7 owner-bank names from CH1 as a NEW state, closed and glowing.
🗣️ `[COVER]` In 2025, Zelle moved more than 1.2 trillion dollars. And 100 million accounts used it in a single month.
🎬 `[SHOW]` C4 count-ups, one per sentence: "1.2T+ SENT IN 2025", then "100M ACCOUNTS IN ONE MONTH · DECEMBER 2025". 2 s flash of C14, the real Early Warning release with its stat bullets highlighted.
💬 `[NOTE]` Trim-first if CH3 runs long: the second sentence, "And 100 million accounts used it in a single month." (10 words, around 4 s).

**Beat 2 - Zelle on Solana's stage (clip insert, Convention 6)**

🗣️ `[COVER]` Then, on November 16th, 2026, Zelle's Alex Lang walked onto Solana's main stage, in London. Here's what she said.
🎬 `[SHOW]` C12, the real Solana Foundation recap page, its Zelle bullet highlighted, with the date chip "NOVEMBER 16, 2026 · BREAKPOINT, LONDON".
💬 `[NOTE]` This is the set-up line. It ends the sentence. Take a breath after "said": that breath is the splice point. Don't read her words.
🎞️ `[INSERT]` CLIP-1: Alexandra Lang of Zelle, on stage at Breakpoint 2026, the tight cut, 5.0 s with her own voice, the spine pauses after the set-up line; burned caption "Alexandra Lang, Zelle · Solana Breakpoint, London · November 16, 2026 · announcing what Zelle is building, no launch date". Transition in and out.
🗣️ `[COVER]` That isn't a crypto company talking. That's the payment network of America's biggest banks.
🎬 `[SHOW]` Back to the C4 ring of 7 bank names, a single pulse on the whole ring, then out.

**Beat 3 - the digital dollar**

🗣️ `[COVER]` So here's what they're building. Zelle has its own digital dollar, called ZelleUSD, backed 1 to 1 by real dollars.
🎬 `[SHOW]` A dark coin-disc card: one disc marked "ZLUSD" spins up, labels "ZELLEUSD", "1 TO 1 WITH US DOLLARS", "ISSUED BY ANCHORAGE DIGITAL BANK", "UNVEILED JUNE 11, 2026". Text only.
💬 `[NOTE]` ZelleUSD is said "Zelle U S D".

**Beat 4 - the money flow, and the private transfer (WHITEBOARD WB1)**

🗣️ `[COVER]` Picture a dollar, sitting in a US bank. The plan is, it becomes ZelleUSD, it travels across Solana, and it lands in another country.
🗣️ `[COVER]` And on stage, they tested a private transfer. The public can't see the amount. But the bank, and Zelle's network operator, still can.
🗣️ `[COVER]` Here's the thing. This is still being built and tested, and there's no launch date yet.
🎬 `[SHOW]` WHITEBOARD WB1 (C2, the Zelle money flow; MoGraph style, pen `mograph-solana`, full frame, black). The window is these 3 spoken lines, around 24 s, never more than 30 s. It builds left to right as he names each step: a glossy tile "US BANK ACCOUNT" with a dollar coin disc · the coin flips to a disc marked "ZLUSD" as it passes a tile "ZELLE NETWORK" · it rides a glowing purple to green path labelled "SOLANA" · it lands on a tile "ANOTHER COUNTRY". Second state on "a private transfer": a second coin crosses with its amount shown as "HIDDEN" on the public path, while two small tiles above, "THE BANK" and "ZELLE NETWORK OPERATOR", each show an eye icon and the word "VISIBLE". Third state on "Here's the thing": a badge stamps on, "IN TESTING · NO LAUNCH DATE". No amount, no dollar figure, no "mainnet" or "devnet" anywhere. It ends on the finished scene.
💬 `[NOTE]` This is the video's only whiteboard beat. The pen `mograph-solana` is new and has to exist in the kit before the plan stage (OPEN QUESTIONS 12).

> [!IMPORTANT]
> CH3 verify list:
> - "More than 2,400 US banks and credit unions" = Alexandra Lang on stage, 2026-11-16, and Solana Foundation's recap (the February 2026 release said 2,300; 2,400 is the newer figure).
> - "7 of the biggest banks own it" = Early Warning release, 2026-06-11.
> - "More than 1.2 trillion dollars" in 2025 and "100 million accounts ... in a single month" (December 2025) = Early Warning release, 2026-02-11. ACCOUNTS, never "users".
> - "On November 16th, 2026 ... Solana's main stage, in London" = Breakpoint 2026, Olympia London, Day 1. "Zelle's Alex Lang" = her own introduction on the video ("I'm Alex Lang. I'm here representing Zelle"); her title (VP of Digital Asset Partnerships and Strategy) is from Solana Foundation's recap and goes in the caption only if wanted.
> - CLIP-1 words, checked against the audio: "Solana is a partner we chose because we're here to deliver payments at scale." It's the published stage video on Solana's channel, NOT the withdrawn Leonhard video.
> - "Its own digital dollar, called ZelleUSD, backed 1 to 1 by real dollars" = Early Warning release 2026-06-11 ("U.S. dollar-backed stablecoin") and Anchorage's page ("redeemable 1:1 for U.S. Dollars", "issued for Zelle by Anchorage Digital Bank, N.A.").
> - "The plan is ... travels across Solana ... lands in another country" = Solana Foundation's recap ("ZelleUSD will launch on Solana for international payments") and Lang on stage ("built for payments, to move across borders"). "The plan is" stays in the line. India is NOT named: no source ties the India corridor to ZelleUSD or to Solana.
> - "They tested a private transfer ... the public can't see the amount ... the bank, and Zelle's network operator, still can" = Lang on stage: "testing ... with confidential transfers", "the amount is hidden from the public chain", "visible to the Zelle network operator and the bank themselves". No dollar figure for the demo.
> - "No launch date yet" = checked 2026-12-13 (Early Warning newsroom, Zelle newsroom, the stage video, the recap). Check again on record day: if a date has been announced, this line changes.

---

## CH4 - THE CHIPS ON THE TABLE
**Register:** gear 2 rising to 3. Rapid, counted proof: 4 chips, one sentence or two each, then the network. All cover.
**Title card:** OFF (Bed B continues). **Music:** Bed B continues, carved to its slight lift, still subtle.
**Budget:** ~45 s, ~123 spoken words.

**Beat 1 - the count**

🗣️ `[COVER]` And they're not alone. 4 more chips are already on the table.
🎬 `[SHOW]` C5 opens (dark, MoGraph): a table-top view with the "DTCC" and "ZELLE" coin discs from H0 already down, and 4 empty glowing slots numbered 1 to 4.

**Beat 2 - the 4 chips (animated tiles, one at a time)**

🗣️ `[COVER]` First, the ETFs. More than 1.3 billion dollars has gone into US spot Solana funds since they launched, and Morgan Stanley launched its own in July of 2026.
🎬 `[SHOW]` C5 tile 1 drops into slot 1 and fills: a ring fill with the count-up "1.38B NET INFLOW · US SPOT SOL FUNDS · SINCE LAUNCH", then a chip "MORGAN STANLEY SOLANA TRUST · JULY 28, 2026". 2 s flash of C17, the real Farside table with its Total row highlighted. Small on-screen gloss: "ETF = a fund you buy in a brokerage account".
🔍 `[VERIFY]` 1,384M is cumulative net flow through 2026-12-11 (Farside). Re-pull on record day; the spoken "more than 1.3 billion" holds while the total stays above 1.3B.
🗣️ `[COVER]` Second, 24 public companies now hold SOL on their balance sheet, around 18.8 million SOL in total.
🎬 `[SHOW]` C5 tile 2 drops into slot 2: 24 small discs fan out, count-up "24 PUBLIC COMPANIES · 18.8M SOL".
🔍 `[VERIFY]` 24 companies, 18,822,495 SOL = CoinGecko public-treasury feed, 2026-12-13. Re-pull on record day and say the record-day numbers.
🗣️ `[COVER]` Third, Western Union. Its digital dollar has been live on Solana since May of 2026, issued by Anchorage Digital, the same bank behind Zelle's.
🎬 `[SHOW]` C5 tile 3 drops into slot 3 with a green LIVE chip: "WESTERN UNION · USDPT · LIVE ON SOLANA SINCE MAY 4, 2026", and a thin line links it to the "ZELLE" disc, labelled "SAME ISSUER: ANCHORAGE DIGITAL BANK".
🗣️ `[COVER]` And fourth, more than 1.1 million holders already own tokenized real-world assets on Solana.
🎬 `[SHOW]` C5 tile 4 drops into slot 4: count-up "1.1M+ HOLDERS · REAL-WORLD ASSETS ON SOLANA". Pull back to the full table: 6 chips down.
🔍 `[VERIFY]` 1,142,428 holders = rwa.xyz, 2026-12-13. Re-pull on record day. Never the dollar value as a "record".
💬 `[NOTE]` Trim-first if CH4 runs long: the fourth chip (14 words, around 5 s). The opener then says "3 more chips".

**Beat 3 - the network itself**

🗣️ `[COVER]` And the network itself just got an upgrade, called Alpenglow. A transaction used to take around 13 seconds to become final. The new target is around 150 milliseconds.
🎬 `[SHOW]` C7, the before and after bars (dark): a long purple bar "AROUND 12.8 S" shrinks to a sliver of green "AROUND 150 MS · TARGET", with the chip "ALPENGLOW · LIVE ON MAINNET OCTOBER 21, 2026". 2 s flash of C18, the real solana.com Alpenglow page header.
💬 `[NOTE]` Trim-first if the video runs long: this whole beat (28 words, around 10 s). Alpenglow is one word, said "alpen glow".

> [!IMPORTANT]
> CH4 verify list:
> - "More than 1.3 billion dollars has gone into US spot Solana funds since they launched" = Farside, 7 US funds, cumulative net flow 1,384M through 2026-12-11. LIVE-DRIFT. Never "pouring in", never "record inflows": recent days were flat to slightly negative.
> - "Morgan Stanley launched its own in July of 2026" = Morgan Stanley Solana Trust (MSOL), 2026-07-28 (The Block). Never "the first US bank". Only Bitwise and Morgan Stanley are confirmed issuers: no other issuer name or logo goes on screen.
> - "24 public companies ... around 18.8 million SOL" = CoinGecko public-treasury feed, 2026-12-13. LIVE-DRIFT.
> - "Western Union ... live on Solana since May of 2026, issued by Anchorage Digital" = Western Union IR release, USDPT launched 2026-05-04, issuer Anchorage Digital Bank N.A.; the same issuer as ZelleUSD (Anchorage's own page).
> - "More than 1.1 million holders ... real-world assets" = rwa.xyz, 1,142,428 holders, 2026-12-13. LIVE-DRIFT.
> - "An upgrade, called Alpenglow ... around 13 seconds ... the new target is around 150 milliseconds" = solana.com/upgrades/alpenglow: live on mainnet since 2026-10-21, "took about 12.8 seconds", "targets roughly 150 milliseconds". The word TARGET stays, spoken and on screen.

---

## CH5 - SET TO EXPLODE
**Register:** gear 3, conviction, declarative. All upside is Mike's belief, first person: no target, no promise.
**Title card:** OFF (Bed B continues). **Music:** Bed B continues, carved to its higher-energy section, RIGHT-ALIGNED so its ending hit lands on the last spoken word.
**Budget:** ~48 s, ~131 spoken words.

**Beat 1 - line it all up (the timeline)**

🗣️ `[COVER]` So line it all up. The funds are live. Western Union's dollar is live. The upgrade is live. Zelle is building. And DTCC is planned for the second half of 2027.
🎬 `[SHOW]` C6, the animated timeline (dark): rungs land one per sentence. Shipped rungs are SOLID green with a LIVE chip: "OCTOBER 28, 2025 · FIRST US SPOT SOL FUND", "MAY 4, 2026 · WESTERN UNION USDPT", "JULY 28, 2026 · MORGAN STANLEY SOLANA TRUST", "OCTOBER 21, 2026 · ALPENGLOW". The rest are OUTLINED purple: "ZELLEUSD ON SOLANA · BUILDING · NO DATE", "DTCC ON SOLANA · PLANNED · SECOND HALF OF 2027". A glowing packet travels the line and stops at the first outlined rung.

**Beat 2 - the price line**

🗣️ `[COVER]` Here's the thing. SOL is actually trading lower, than the day DTCC made its announcement. The whole market is down.
🎬 `[SHOW]` C19, a REAL-SITE capture of the SOL price chart, never restyled, with one highlight marker on November 12, 2026 and one on the record day. Then a 2 s real-site capture showing Bitcoin and Ethereum down over the same 30 days.
🔍 `[VERIFY]` LOAD-BEARING, record day: SOL must still be below its 2026-11-12 price (83.24; it was 57.45 on 2026-12-13) and the majors still down over 30 days. If not, this line and the next one are dropped (see the note).
🗣️ `[COVER]` And that's exactly when the smart money builds, while the price is down, and nobody's paying attention.
🎬 `[SHOW]` Back to the C5 table, all 6 chips down, a slow push in.
💬 `[NOTE]` If SOL is above its November 12, 2026 price on record day, drop both lines of this beat and go from the timeline straight to the locked lines. Never say a price, a low or a percent out loud here: the chart carries it.

**Beat 3 - the conviction (LOCKED landing)**

🔒 `[SAY-EXACT]` 🗣️ `[COVER]` All the chips are being put down. Everything is being put in place.
🔒 `[SAY-EXACT]` 👤 `[FACE]` **And I believe Solana is set to explode, in the coming years.**
🎬 `[SHOW]` The first locked line plays over the C6 timeline, every rung lit. Cut to Mike's face on "And I believe", held for that one sentence. The bed's step up lands on "All the chips".

**Beat 4 - close**

🗣️ `[COVER]` So click that like button, and comment below, tell me where you think Solana goes from here. And click the link in the description, to get involved in the best community ever.
🎬 `[SHOW]` End card (dark, Solana gradient edge): the community link lower-third on "click the link". No price, no membership tier.
👤 `[FACE]` I'm gonna catch you guys, later.
🎬 `[SHOW]` Face for the sign-off. Bed B's ending hit lands on "later" and the video ends on that word: no held still.
💬 `[NOTE]` If Mike calls a HARD-OUT instead of the CTA: the take ends on "set to explode, in the coming years." and the edit cuts to black on the hit, no end card.

> [!IMPORTANT]
> CH5 verify list:
> - "The funds are live" = US spot SOL funds trading since 2025-10-28 (Bitwise BSOL), Morgan Stanley's since 2026-07-28. "Western Union's dollar is live" = USDPT, 2026-05-04. "The upgrade is live" = Alpenglow on mainnet, 2026-10-21. "Zelle is building" = Solana Foundation's recap, verbatim "is now building". "DTCC is planned for the second half of 2027" = DTCC release, verbatim.
> - The timeline shows NO date for ZelleUSD on Solana (none exists) and never shows India.
> - "SOL is actually trading lower, than the day DTCC made its announcement" = CoinGecko daily series: 83.24 on 2026-11-12, 57.45 on 2026-12-13. LIVE-DRIFT, load-bearing. "The whole market is down" = Bitcoin minus 30.8% and Ethereum minus 24.4% in 30 days at the read. LIVE-DRIFT.
> - "Smart money builds, while the price is down" is Mike's read, said as his. It never becomes "money is pouring in".
> - "I believe Solana is set to explode, in the coming years" is locked, first person. Never "guaranteed", never "you will", never a number.
> - The CTA carries no price and no membership tier.

---

## CLIP-INSERTS

_Considered on every video (Convention 6; rule + pipeline in `skills/clip-inserts/clip-inserts.md`). A clip insert plays with its OWN voice while the spine pauses; never a muted cover. Mike rules each row at GATE 1. PROPOSED here: ONE clip, the tight 5.0 s cut of Zelle's own executive on Solana's stage. Zelle published no press release naming Solana, so her voice on the published stage video IS the primary source for the Zelle half of this video. With the 4:30 ceiling there's room for one short clip and no more._

| id | Who / what plays (verbatim words) | Source + timecodes | Length | Lands (chapter / beat, after which set-up line) | Burned caption | Status |
|---|---|---|---|---|---|---|
| CLIP-1 | Alexandra Lang, Zelle (VP of Digital Asset Partnerships and Strategy), the tight cut: "Solana is a partner we chose because we're here to deliver payments at scale." | https://www.youtube.com/watch?v=-1Hi3KdfY28 4:27.6-4:32.6 (the longer cut, 4:22.3-4:32.6, 10.3 s, adds "And so we're here today to talk about our partnership with Solana." in front) | 5.0 s | CH3 Beat 2, after "...Here's what she said." | Alexandra Lang, Zelle · Solana Breakpoint, London · November 16, 2026 · announcing what Zelle is building, no launch date | PROPOSED |
| CLIP-2 | Alexandra Lang, Zelle: "Because sending money around the world is a pain. It's complex, it's fragmented, and it's often unfamiliar." | same video, 3:26.7-3:34.7 | 8.0 s | none: it doesn't mention Solana, it only works paired with CLIP-1, and two clips don't fit under the 4:30 ceiling | Alexandra Lang, Zelle · Solana Breakpoint, London · November 16, 2026 | REJECTED |
| CLIP-3 | Lily Liu, President, Solana Foundation: "So today I want to share that Solana is out of beta." | https://www.youtube.com/watch?v=Hi41dED39O0 3:52.8-3:57.5 | 4.5 s | bench: CH4 Beat 3, only if Mike wants the 1.0 moment. Risk: a viewer hears a new upgrade, and Solana's own post says nothing changes for users. Words are from captions only, re-hear at capture | Lily Liu, Solana Foundation · Breakpoint, London · November 16, 2026 · the name change from "mainnet beta" to "mainnet" | HELD |
| CLIP-4 | Lily Liu, President, Solana Foundation: "And we have 150 millisecond finality. This is a big deal. Since Alpenglow just a few weeks ago, transactions are final in the blink of an eye, down from about 13 seconds." | same video, 5:32.2-5:43.5 | 11 s | none: 11 s is too long for this runtime, the words are from captions only, and she states 150 ms as achieved while Solana's own page calls it a target | Lily Liu, Solana Foundation · Breakpoint, London · November 16, 2026 | REJECTED |

No clip exists for DTCC: its November 12, 2026 announcement is a written release (DATA.md section 6), so the release itself is the receipt (C9). Denise Leonhard's video is not usable and is not hunted for.

## MUSIC-MOOD-PLAN

| Chapter | Mood + gear | Subtle / aggressive | Bed / carve (which section of the file plays, how it is extended or right-aligned) | Track shortlist (assets/music/library.json) |
|---|---|---|---|---|
| CH1 THE HOOK (0:00-0:36) | exciting, bright, driving; gear 3 | AGGRESSIVE: the video's one energetic bed, hits cold on word one | **Bed A starts at frame 0**: the file's opening chorus, 0:00 to around 0:38 of the instrumental master (cold-hot, levels 8 to 9 from its first second), one pass, no loop. The file's own small breath and re-lift (around 0:18 to 0:20) is the candidate to sit under the turn into the thesis; the file's own drop at 0:38 (level 9 down to 5) is the way out, under the CH2 card | pick `victory` (fresh; 100 bpm, Electronic / Synthwave / Pop, Fun / Happy, aggression 87, opening cold_hot; a 38 s first chorus for a 36 s chapter) · alternates `synthy-waves` (fresh; Synthwave, 100 bpm, aggression 98: an 8 s groove, then its drop on "DTCC") · `over-the-grey-skies` (fresh; Synthwave, 100 bpm, steadier at levels 7 to 8; its 0:37 section cut carries its own ending hit for the handoff) |
| CH2 DTCC (0:37-1:32) | measured, something big being set up; gear 2 | SUBTLE: the track's quiet plateau only, at bed level | **Bed B starts** (card ON): a swell in from the tail of the file's low intro (around 0:20) under the card, then its MID BED, 0:26 to 1:14 (levels 5 to 6, 48 s), one pass, extended to the chapter by a 4-bar remix loop inside that plateau | pick `fast-approaching-mayhem` (fresh; 120 bpm, Score / Cinematic, Suspenseful, building; 48 s of true mid bed, a breakdown, a mid build, then its peak and an `epic_hit` ending) · alternates `emerald-city` (brighter: Inspiring / Hopeful, 122 bpm, ending `epic_hit`; its low intro and mid build, 0:00 to 1:02; last used on golden-kitty, 2026-10-02) · `slide` (fresh; Electronic / Synthwave, Chill, ending `epic_hit`; closest to Bed A's sound, but only around 30 s of quiet material, so more looping) |
| CH3 ZELLE (1:32-2:36) | curious, steady; gear 2 | SUBTLE: stays in the plateau, lowest under the whiteboard | Bed B continues, a carve and not a bed change (no card): a second pass of the same MID BED by a bar-aligned jump back to 0:26. It ducks on its own under CLIP-1. Under WB1 it sits at its lowest: the file's own breakdown (1:14 to 1:28, levels 1 to 3) if the bars line up, otherwise a 2 dB dip written as one automation window | same track as CH2 (`fast-approaching-mayhem`) |
| CH4 THE CHIPS ON THE TABLE (2:36-3:20) | gathering, a slight lift; gear 2 rising to 3 | SUBTLE: one step up, still a bed | Bed B continues, a carve: the file's MID BUILD, 1:28 to 1:46 (levels 5 to 7), entered on "First", then held by a bar-aligned remix loop with the mid bed. The level 7 plateau that follows (1:46 to 2:18) never plays in the body (Mike: no aggressive or epic section in the body) | same track as CH2 (`fast-approaching-mayhem`) |
| CH5 SET TO EXPLODE (3:20-4:08) | rising conviction; gear 3 | RISING: the track's higher-energy section, building into the end | Bed B continues, a carve: RIGHT-ALIGNED to the last word. The second mid section (2:18 to 2:36) under the line-up and the price line; the step up into the FINAL PEAK (2:36, level 8) pinned on "All the chips"; the peak shortened by 4 or 8 bars on a bar line so the file's ending hit (around 3:10) lands on the last word "later" | same track as CH2 (`fast-approaching-mayhem`, ending `epic_hit`) |

**How this plan obeys Mike's music rule (2026-12-13).** One energetic bed, in CH1 only. From CH2 on, ONE other track, heard only through its low-energy sections at bed level (its mid bed, its breakdown, its mid build). Its high sections stay out of the body. The waveform rises once, at the close: the final peak enters on the locked conviction line and its ending hit lands on the last word. Music covers every chapter (longform-edited.md #10).

**Variety (usage ledger, run 2026-12-13).** BLOCKED: the previous video's track (cost-alert-system, recorded with no id, a meditation bed), so no drone or meditation track is shortlisted at all. Avoided: `emergence` (last 3 videos). The ledger carries no row for plan-to-make-millions (delivered 2026-11-23), so its 4 tracks (`focuser`, `what-we-must`, `oh-mega`, `sacral-i-feel-417-hz`) still read as fresh there; they're left out by hand. Both picks and 3 of the 4 alternates are `fresh` (never used); `emerald-city` was used once, on golden-kitty.

The first column is `CHn TITLE` as in the chapter heading; the `Bed / carve` column says WHICH SECTION of the file plays and how it is extended or right-aligned. A new BED is a new TRACK (and a card, Convention 2); another section of the same track is a carve, not a bed change. The region times above come from the catalog's 2 s energy windows and segments. Exact carving (bar lines, in-points, loop points, dB under the voice, the breaths, the automatic duck under the clip) is the `music-placement-strategist`'s job after the spine exists (`skills/music/music.md`, section ONE TRACK, CARVED).

## VISUAL-PLAN

### Chapter themes (Convention 4b: one lead accent per chapter, mirroring the beds; DARK palette, Solana's two brand colors only)
| CH | Accent | Image style | Note |
|---|---|---|---|
| CH1 | #9945FF (Solana purple), green pops on the hot words | dark photoreal cinematic, near-black, purple and teal rim light, text-free | Bed A: the energetic look. Kinetic keyword pops from the Energetic effects theme (`kinetic-text-2023`), re-colored for the dark palette |
| CH2 | #9945FF (Solana purple) | no generated images: the diagram carries it | Bed B starts: the calm MoGraph look. Purple = Solana and anything PLANNED; the green LIVE chip marks what already runs |
| CH3 | #14F195 (Solana green) | no generated images: tiles, the clip, the whiteboard | green = money moving; WB1 brings the `mograph-solana` pen |
| CH4 | #14F195 (Solana green) | no generated images: animated tiles | every chip here is live or counted, so green leads; C7 runs purple to green |
| CH5 | the purple to green gradient | dark photoreal cinematic for the end card edge only | the timeline: SOLID green = shipped, OUTLINED purple = planned |

One rule for the whole video: green #14F195 means LIVE, shipped or money moving. Purple #9945FF means Solana itself, and anything planned or being built. Everything else is black, white and grey.

- **C1, the centerpiece (CH2).** ONE animated system-design diagram, built in code, that GROWS through the chapter and holds while explained: the trade packet through "DTCC" → "DTC · 114T IN CUSTODY" feeding "DTCC TOKENIZATION SERVICE · LIVE OCTOBER 28, 2026" → the network row: "CANTON · LIVE", "DTCC PRIVATE NETWORK · LIVE", "STELLAR · 2027", "ARC · 2027", and "SOLANA · PLANNED · SECOND HALF OF 2027", the tile that lights last. Side panel "20 FIRMS SIGNED". Packets move only on the live paths; Solana's path is dashed. One node spotlighted per spoken line, never the whole diagram cold.
- **WB1, the whiteboard (CH3 Beat 4).** The Zelle money flow, around 24 s, the only whiteboard in the video. MoGraph style on black: glossy rounded tiles with outer glow, coin discs, bold caps labels, no hand-drawn strokes. Pen `mograph-solana` = `mograph-black` re-colored, as built in `video-creation/whiteboard/styles/styles.json` (2026-12-13, measured off solana.com): the key thing / money in a lifted Solana purple #A764FF, good in Solana green #14F195, networks in the logo gradient's blue #5497D5, headings purple #B47EFF. Sample: `video-creation/whiteboard/samples/mograph-solana.png`. Three states: the flow, the private transfer, the "IN TESTING · NO LAUNCH DATE" badge. No amounts.
- **C5, the chips table (CH4, called back in CH5).** Animated tiles dropping into 4 numbered slots beside the "DTCC" and "ZELLE" discs: ring fills and count-ups, one tile per spoken chip. Every number re-pulled on record day.
- **C6, the timeline (CH5 Beat 1 and Beat 3).** Rungs land one per sentence; shipped = solid green, planned = outlined purple; a packet travels the line. Second state for the locked line: every rung lit.
- **C3 and C4, the scale tiles (CH1, CH2, CH3).** Count-ups for DTCC (114T, 4.7 quadrillion) and Zelle (2,400+, 1.2T+, 100M accounts), and the ring of 7 owner-bank names, text only.
- **C7, the before and after bars (CH4 Beat 3).** Around 12.8 s shrinking to around 150 ms, with the word TARGET on the bar.
- **H0, the hook motion card (CH1 Beat 3).** Two coin discs, "DTCC" and "ZELLE", dropping onto a Solana-gradient tile, "BEFORE THE PRODUCTS GO LIVE". Text only, no numbers. The same two discs open C5 in CH4.
- **Receipts (real-site captures, real pixels, 2 s flashes):** C9 the DTCC release headline and sub-headline · C15 the paragraph listing the 20 firms · C12 Solana Foundation's Breakpoint recap, the Zelle bullet · C13 a frame of the stage video · C14 the Early Warning release with its stats · C17 the Farside table, Total row · C18 the solana.com Alpenglow page header · C19 the SOL price chart (CH5 Beat 2, only if the price line airs). solana.com rate-limits automation: capture its pages in a real browser.
- **Not used:** C8 (stablecoins on Solana: the shape is a big rise, then flat to down, and there's no room for it), C10 (the La Salla quote), C11 (Solana's own DTCC post; C9 is the primary), C16 (the DTCC one-pager predates the Solana news and doesn't show Solana).

## OPEN QUESTIONS / NEXT SESSION

1. **Title.** Scripted to the working title, "Smart Money Is Going All In on Solana". Alternates are in the header. One thing to know: "All In" is your title call; the sources support institutions building and listing, not money pouring into SOL right now.
2. **The thesis against the price (the one that matters).** SOL was 57.45 at the read, down around 31% since the DTCC news, with the whole market down. The script frames smart money as the institutions BUILDING before the products go live, and names the price in ONE beat (CH5 Beat 2: "SOL is actually trading lower, than the day DTCC made its announcement"), because it makes "before the products go live" land. Rule: keep that beat, or leave the price out of the video entirely.
3. **"4 days apart", not "the same week".** November 12 and November 16, 2026 fall in two calendar weeks, so the script says "4 days later".
4. **Zelle has no press release naming Solana.** The news rests on its executive on Solana's stage (the published video) and on Solana Foundation's recap. The on-screen receipts are those two, not a Zelle document. Fine to proceed?
5. **CLIP-1, in or out.** PROPOSED: the 5.0 s tight cut of Alexandra Lang, after "Here's what she said." Options: (a) as scripted; (b) the 10.3 s cut that opens on "our partnership with Solana" (5 more seconds of runtime); (c) out, and the resume line is reworded to carry her point in your words (saves around 6 s). Also rule the set-up wording.
6. **The 4 chips.** Scripted: the funds (1.38B net inflow, Morgan Stanley's own), 24 public companies with 18.8M SOL, Western Union's dollar live on Solana, 1.1M holders of real-world assets. Each is a count or a cumulative figure that doesn't read as wrong on a down day. Swap one, or cut the fourth (it's flagged trim-first)?
7. **The handoff line (CH1 close).** Scripted: "So, here's how it all fits together." (proposed, never used; it fits "everything is being put in place"). Alternates: "So, let's get into all of this." (approved, used longest ago) · "So, let's see how this will all play out." (approved) · "So, let's dive into all this." (approved).
8. **CTA or hard-out.** Scripted with the standard close (like, comment, the community link, "I'm gonna catch you guys, later."). The hard-out option is noted in CH5 Beat 4 and saves around 14 s.
9. **Music.** 2 beds, 1 card: `victory` (CH1, the only energetic bed) and `fast-approaching-mayhem` (CH2 to CH5: its quiet sections through the body, its peak and ending hit at the close). The second one is a suspenseful, building score. If you'd rather have a brighter close, `emerald-city` (Inspiring / Hopeful) does the same job; if you'd rather stay in the intro's synth sound, `slide`. Also: the usage ledger has no row for plan-to-make-millions, so I kept its 4 tracks off the list by hand.
10. **The one title card.** Cards land only where a new bed starts, so there's one: "WALL STREET'S PLUMBING" at CH2. If you want a card on ZELLE too, CH3 needs its own bed (around 1.5 s more runtime). If you want no card at all, CH2 flows in on "So, what is DTCC?".
11. **"The energetic style we have" (from the brief).** Read as: the energetic intro bed, plus the Energetic kinetic-text effects theme (`kinetic-text-2023`) for CH1's keyword pops, re-colored for the dark Solana palette. Confirm.
12. **The whiteboard.** WB1 sits in CH3 on the Zelle money flow (the most visual explanation: a dollar becoming ZelleUSD, crossing Solana, and the hidden amount). The alternative is CH2, with the DTCC diagram drawn as the whiteboard instead of C1. The pen `mograph-solana` is in styles.json since 2026-12-13 (sample `video-creation/whiteboard/samples/mograph-solana.png`). The Remotion whiteboard kit still has no MoGraph draw mode, so it gets added to the kit's pen file after you approve the look, before the plan stage (the plan check rejects a pen the kit doesn't have).
13. **Faces.** 5 face beats: the hook, the thesis, the CH2 landing, the conviction line, the sign-off. Say so if you want fewer (the CH2 landing is the first to go to cover).
14. **No "go back and rewatch" line is scripted.** The runtime is tight and the video is short. If you want one, it goes after CH2 Beat 2 (the DTCC diagram), with the J key wording.
15. **Left out on purpose.** The 1.25M demo figure and "devnet" (one is Solana Foundation's wording, the other a single secondary outlet). The India corridor (no source ties it to ZelleUSD or Solana). Solana 1.0 "out of beta" (a name change, it's on the bench as CLIP-3). The stage numbers that couldn't be reproduced. Which securities reach Solana (DTCC doesn't say). No unlock or derivatives data was researched, so there's no line on either.
16. **Runtime.** 662 words, around 4:01 of speech, around 4:08 delivered with the clip and the card. If a take runs long, the trim-first lines come out in this order: the Alpenglow beat (28 words), the fourth chip (14), the 4.7 quadrillion line (11), the 100 million accounts sentence (10).
17. **The live verify checklist for record day (from DATA.md):**
    - SOL price against its 2026-11-12 price of 83.24, and the 30-day change of Bitcoin and Ethereum (CH5 Beat 2, load-bearing).
    - US spot SOL funds, cumulative net flow (1,384M through 2026-12-11, Farside).
    - Public companies holding SOL (24 companies, 18,822,495 SOL, CoinGecko).
    - Holders of real-world assets on Solana (1,142,428, rwa.xyz).
    - The Early Warning and Zelle newsrooms: any launch date for ZelleUSD on Solana, and whether the India corridor went live.
    - Anything Solana or DTCC published after 2026-11-18 (the DTCC and Broadridge item of 2026-12-07 was seen, not opened).
    - CLIP-1's window, snapped to the silence at capture (the timing is within around half a second).
    - Stellar's "first half of 2027" (not on screen; only if it's ever added to C1).
