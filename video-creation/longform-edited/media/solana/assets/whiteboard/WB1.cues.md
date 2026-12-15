# WB1 cues (solana): the Zelle money flow

_Written by the `whiteboard-builder` agent, 2026-12-13 (round 1, the builder's own three still rounds; visual-qa has not
seen it yet). The storyboard of the comp `SolanaWB1`
(`C:/Users/mnede/Documents/Claude/remotion/src/whiteboard/beats/SolanaWB1.tsx`, the `CUES` table). Re-derived from the
FINAL spine's word timings `spine/ALL.d.enhanced.medium-words.json`, not copied from the plan._

- **Window:** spine 152.500 to 173.700 s = 21.20 s = 636 frames at 30 fps. LOCAL 0 = spine 152.500.
- **Pen:** mograph-solana (mode `mograph`: glossy tiles, coin discs, glowing paths, bold caps Poppins; no hand-drawn
  strokes). **Canvas:** 1920x1080. No audio. No camera move. The compositor fades it in (11 frames) and out (0.3 s).
- **Hold:** the finished scene is settled at local 20.16 (spine 172.66, frame 605). The fade starts at local 20.90
  (spine 173.40), so the payoff holds 0.74 s before the fade and 1.04 s to the out. (The plan asked for "about 0.65 s".)
- **Idle motion, no SFX:** after it is drawn the scene keeps moving a little: a highlight runs along the arc (7.80,
  11.20, 14.60 and 18.00, 1.25 s each), the two sight lines' dashes run toward the coin (from 16.02), the tile glows
  breathe. None of that is an event.
- **On screen, words only:** THE PLAN · PRIVATE TRANSFER · US BANK ACCOUNT · ZELLE NETWORK · SOLANA · ANOTHER COUNTRY ·
  PUBLIC VIEW · HIDDEN · THE BANK · ZELLE NETWORK OPERATOR · VISIBLE (twice) · IN TESTING · NO LAUNCH DATE, plus "$" and
  ZLUSD on the coins. No number, no amount, no date, no country, no flag, no map, no bank name, no logo, no MAINNET /
  DEVNET / LIVE / LAUNCHED, no user count, no speed or cost claim.

## The cues

`ends` = when that event has finished drawing or landing (local s). An SFX goes on the `local s` / `spine s` of the row.
Nothing is drawn on a cue's own frame: the first pixels land one frame (0.03 s) after `local s`.

### State 1: the flow (left to right)

| # | local s | spine s | word | motion | what draws | ends |
|---|---|---|---|---|---|---|
| 1 | 0.56 | 153.06 | "dollar" | pop | A dollar coin disc ("$", pale face) pops in at the left | 0.88 |
| 2 | 1.44 | 153.94 | "US" (bank) | light-up | The tile US BANK ACCOUNT lights under the coin: glass body, bank icon chip, then the two-line name | 1.82 |
| 3 | 2.76 | 155.26 | "plan" | pop | The tag THE PLAN, top left, above the route | 3.08 |
| 4 | 3.78 | 156.28 | "becomes" | light-up + slide | The second tile lights (body and network icon, no name yet); the coin slides to it along a dotted link that draws behind it (at the tile 4.20); a chevron pops on the link | 4.45 |
| 5 | 4.18 | 156.68 | "Zelle" (USD) | flip | The tile's name ZELLE NETWORK fades in; the coin flips about its vertical axis (4.22 to 4.58), its new purple face reads ZLUSD from the half turn (4.40) | 4.58 |
| 6 | 5.68 | 158.18 | "travels" | draw-on + ride | The purple to green arc draws on from the Zelle tile toward the right (0.8 s); the coin leaves on it at 5.82, behind the drawing head | arc 6.48 |
| 7 | 6.40 | 158.90 | "Solana" | fade | SOLANA (purple to green letters) names the arc, centred under it | 6.62 |
| 8 | 7.40 | 159.90 | "lands" | land | The coin reaches the arc's far end (at rest 7.44); the end node rings once | 7.97 |
| 9 | 7.82 | 160.32 | "another" | light-up | The tile ANOTHER COUNTRY lights under the landed coin: body, globe icon, name | 8.20 |

### State 2: the private transfer

| # | local s | spine s | word | motion | what draws | ends |
|---|---|---|---|---|---|---|
| 10 | 10.00 | 162.50 | "tested" | pop | A second dollar coin pops on the bank tile | 10.32 |
| 11 | 10.50 | 163.00 | "private" | pop + slide + flip + ride | The tag PRIVATE TRANSFER (under THE PLAN); the second coin slides to the Zelle tile (10.50 to 10.90), flips to ZLUSD (to 11.20) and rides the arc to its middle, where it stops | 11.88 |
| 12 | 11.92 | 164.42 | "public" | pop | The tag PUBLIC VIEW (a struck eye) under the stopped coin, on the chain's side of the arc | 12.24 |
| 13 | 13.02 | 165.52 | "amount" | slide + snap | The tag slides left and the white plate HIDDEN snaps on at its right, where the amount would be; its padlock closes (13.28 to 13.48) | 13.48 |
| 14 | 13.96 | 166.46 | "bank" | light-up | The small tile THE BANK lights above the arc, a dim eye in it | 14.28 |
| 15 | 14.52 | 167.02 | "Zelle's" | light-up | The small tile ZELLE NETWORK OPERATOR lights beside it, a dim eye in it | 14.90 |
| 16 | 15.76 | 168.26 | "still" (can) | pulse + pop + shoot | Both eyes turn green and pulse once (to 16.21); a green plate VISIBLE lands under each tile (15.88 and 15.96); a dashed sight line shoots from each plate down to the coin (16.02 and 16.08), arrowheads on the coin by 16.52 ("can." is 16.16). This is the beat's one highlight (the chapter's Solana green) | 16.52 |

### State 3: the payoff

| # | local s | spine s | word | motion | what draws | ends |
|---|---|---|---|---|---|---|
| 17 | 18.28 | 170.78 | "still" (being built and tested) | stamp | The badge stamps on, bottom centre: IN TESTING (the plate lands 18.44, the words crisp 18.48, its shock ring gone 18.92) | 18.92 |
| 18 | 19.82 | 172.32 | "There's" (no launch day yet) | stamp | The badge grows a second line that stamps on: NO LAUNCH DATE (crisp 19.99, its flash gone 20.16). The finished scene holds to the fade (20.90) | 20.16 |

## Where the cues differ from the plan's proposal, and why

- **ZELLE NETWORK's name** comes on "Zelle" (4.18), not on "becomes" (3.78): the tile body lights on "becomes" as the
  coin slides to it, its name waits for the word.
- **VISIBLE** lands on "still (can)" (15.76 to 15.96), not with each tile at 13.96 / 14.52: he has not said they can see
  yet when he names them. The tiles carry a dim eye until then; the eyes turning green, the plates and the sight lines
  are the "still can" moment. The plan's separate "both eye icons pulse once" cue is this same row.
- **PUBLIC VIEW and HIDDEN are one plate in two parts** under the stopped coin (it reads PUBLIC VIEW, padlock, HIDDEN),
  rather than a tag on the path and a plate on the coin: one sentence instead of two labels a coin's width apart.
- **IN TESTING** hangs on "still" (18.28) instead of "is" (18.18): 0.10 s later, on the clause's key word.
- **NO LAUNCH DATE** hangs on "There's" (19.82), the clause's first word, 0.12 s before "no" (19.94), for the hold
  before the fade (whiteboard-beat.md, Lessons). The badge reads DATE although the words file has "day" (the brief:
  a probable mishear).

## QA stills (the builder's own, on pixels)

`_previews/qa/whiteboard/WB1/WB1-f<frame>.png`, 22 frames: 0 (blank), 20 (the first pop), 60, 100, 122 (the slide), 131
(mid flip), 150, 190 (riding the arc), 250 (state 1 landed), 310, 335, 375, 405, 440, 478, 485 (the sight lines
shooting), 500 (state 2 landed), 553 (the stamp's landing flash), 570, 600 (line two landing), 627 (the fade's first
frame), 635 (the last frame).
