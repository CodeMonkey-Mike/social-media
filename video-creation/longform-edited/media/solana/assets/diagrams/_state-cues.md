# solana: SYSTEM-DESIGN diagram state cues (chart-builder)

Every diagram is a set of stills cloned from ONE template in its `<id>.html`, so shared elements are pixel-identical; a state only flips opacity
and lit / hot / dim classes. Swap = a 6-frame cross-fade between stills unless noted. Things that MOVE (packets, the certificate, token discs) are
NOT in the swap stills: the comp draws them as overlays on the paths below, in the look shown by the `-motion` reference stills (those are a
look reference, not swap bases). Packet look: white core r7-8 + a glow disc r~17 of the wire colour at 55 % blurred 8 px (green #14F195 on live
wires). DARK theme + accents/solana.css; lit colour = the chapter accent. Times are the FINAL spine (COVER-PLAN clock; the comp maps them through
the card pauses). Text never scales on entry (opacity only).

## C1, THE system-design diagram (CH2 purple #9945FF; LIVE chips green), 4 slots, seen whole once (slot 3)
Guards: never a LIVE chip on Solana (guard 1); Solana is one of five, never first or only (guard 2); the 20 firms signed for the SERVICE, not
for Solana; no count of securities; no retail tile; "can" stays true (the DTC -> service wire is labelled ELIGIBLE ASSETS).
Geometry: DTC node x110 y425 310x190 · service tile x600 y380 440x280 (out-port 1040,520) · trunk 1040 -> 1090 at y520 · network tiles x1195
w420 h100 at y 296 / 414 / 532 / 650 / 768 (CANTON, DTCC PRIVATE NETWORK, STELLAR, ARC, SOLANA) · branch path to a tile at centre y c:
`M1090,520 C1150,520 1135,c 1195,c` · counter bracket x1640-1676 · 20-firms ring centre (690,842) r60 stroke 14 · slot 4 wallets x170 / x1270
y400 480x240, lanes y492 (->) and y548 (<-) from x650 to x1270.

### Slot 1, CH2@46.05-56.20 (after the WALL STREET'S PLUMBING title card). "So what is DTCC? When a stock trades on Wall Street, DTCC is the company behind the scenes that settles the trade and holds the asset."
| state | lands at | on the words | file |
|---|---|---|---|
| s1a | 46.20 | "So what is DTCC?" (the big DTCC tile alone, resting) | C1-s1a.png |
| s1b | 48.28 | "When a stock" (BUYER, SELLER, resting wires) | C1-s1b.png |
| packet | 48.88 -> 50.70 | "trades": a packet leaves BUYER (430,555) -> enters the tile at 580, hidden under it, re-emerges at 1340 on 50.16 -> SELLER (1490,555), fades | C1-s1c-motion.png (look) |
| s1c | 50.16 | "DTCC" (the tile goes HOT as the packet passes; wires lit) | C1-s1c.png |
| s1d | 52.42 | "behind the scenes" (CLEARING · SETTLEMENT · CUSTODY chips type on, tile settles to lit) | C1-s1d.png |
| s1e | 53.76 | "settles" (SETTLEMENT on) | C1-s1e.png |
| s1f | 55.00 | "holds the asset" (CUSTODY on too; hold to 56.20) | C1-s1f.png |

### Slot 2, CH2@63.60-78.95. "On October 28, 2026, DTCC switched on a service that can turn those assets into tokens. A token is a digital version of an asset that can move on a blockchain around the clock. It started on two networks."
| state | lands at | on the words | file |
|---|---|---|---|
| s2a | 63.60 (date read 63.98) | "On October 28, 2026" (DTC node lit; the service tile resting with its date chip) | C1-s2a.png |
| s2b | 67.54 | "switched on" (service HOT, LIVE · OCTOBER 28, 2026, the DTC -> service wire + ELIGIBLE ASSETS) | C1-s2b.png |
| cert | 69.36 -> 70.36 | "turn those assets": a certificate glyph (44x56) rides the DTC -> service wire x430 -> 590 at y520 and vanishes into the tile | C1-s2c-motion.png (look) |
| s2c | 70.36 | "into tokens" (the chain trunk out of the service); overlay: a token disc (r24) scales in at the out-port (1066,520) and rests | C1-s2c.png |
| token | 74.86 | "move": the token slides along the trunk to the junction (1090,520) and pulses once | |
| s2d | 75.98 | "around the clock" (24/7 BETWEEN REGISTERED WALLETS lights) | C1-s2d.png |
| s2e | 78.14 | "two networks" (CANTON + DTCC PRIVATE NETWORK, green LIVE, green wires draw on 10 frames); overlay: the token rides the CANTON branch and becomes the packet stream: green packets loop on BOTH live wires (one per wire every 1.2 s, 0.9 s each), and keep looping through slot 3 | C1-s2e.png + C1-s2e-motion.png (look) |

### Slot 3 (the marquee), CH2@83.30-97.00. "...to bring it to Solana in the second half of 2027. So far, DTCC has named just five networks and Solana is one of them. And 20 firms have already signed up for that service,"
| state | lands at | on the words | file |
|---|---|---|---|
| s3a | 83.30 | (frame in after the C11 receipt; headline SOLANA IS ON THE ROADMAP; live packets running) | C1-s3a.png |
| s3b | 84.20 | "Solana" (the SOLANA tile lights LAST in the purple to green gradient, HOT; its DASHED purple wire draws on 10 frames; NO packets on it, ever) | C1-s3b.png |
| s3c | 84.92 | "the second half" (chip PLANNED · SECOND HALF OF 2027) | C1-s3c.png |
| s3d | 90.16 | "five" (STELLAR 2027 and ARC 2027 fade in DIMMED with dashed dim wires; bracket + 5 NETWORKS NAMED; Solana settles to lit) | C1-s3d.png |
| s3e | 91.50 | "Solana is one of them": one pulse s3d -> s3e -> back to s3d's look over 18 frames (8 up, 10 down) | C1-s3e.png |
| s3f0 | 93.38 | "And" (the 20-firms ring track, its connector from the service, FIRMS SIGNED / FOR THE TOKENIZATION SERVICE) | C1-s3f0.png |
| ring | 93.70 -> 96.66 | "20 firms ... signed up": overlay ring fill 0 -> 100 % on centre (690,842) r60 stroke 14 #9945FF (start 12 o'clock) with the centre number counting 0 -> 20 (JetBrains Mono 600 46px #B47EFF) | |
| s3f | 96.66 | swap to the finished ring (hold to 97.00) | C1-s3f.png |

### Slot 4, CH2@101.80-107.40. "Now this isn't just retail trading. These tokens move between registered institutions and"
| state | lands at | on the words | file |
|---|---|---|---|
| s4a | 101.80 | (two REGISTERED WALLET tiles, resting lanes; NO retail or consumer tile) | C1-s4a.png |
| s4b | 104.50 | "These tokens move" (wallets + lanes lit); overlay: 2 token discs (r26) on the upper lane moving right x650 -> 1270, 1 on the lower lane moving left, 1.6 s per pass, staggered | C1-s4b.png + C1-s4b-motion.png (look) |
| s4c | 105.90 | "registered" (SAME PROTECTIONS AS THE REAL SHARES badge; hold to the FACE cut at 107.40) | C1-s4c.png |

## C6, the animated timeline (CH5 gradient), 2 slots
SOLID green dot + LIVE = shipped; OUTLINED purple dot = building or planned. LIVE never touches Zelle or DTCC (guard 1). No India, no ZelleUSD date.
Mike's gate ruling: the first rung reads BITWISE BSOL STARTS TRADING. Rail y640, x150 -> 1770 (solid green to x1212, dashed purple after, arrow);
rungs at x 330 / 582 / 834 / 1086 / 1338 / 1590 (labels alternate above / below).

### State A, CH5@227.15-239.60. "So line it all up. The funds are live. Western Union's dollar is live. The upgrade is live. Zelle is building. And DTCC is planned for the second half of 2027."
| state | lands at | on the words | file |
|---|---|---|---|
| start | 227.15 | (header + legend, no rail) | C6-start.png |
| rail | 227.44 -> 228.08 | "line it all up": the rail draws left -> right (reveal by a growing clip, ends on this still) | C6-rail.png |
| funds | 228.90 | "The funds are live" (rungs 1 BITWISE BSOL and 3 MORGAN STANLEY SOLANA TRUST land together: dot pops, stem + label fade, 8 frames) | C6-funds.png |
| wu | 230.46 | "Western Union's dollar" (rung 2) | C6-wu.png |
| alpenglow | 232.58 | "The upgrade" (rung 4) | C6-alpenglow.png |
| zelle | 234.22 | "Zelle is building" (rung 5, outlined, BUILDING, NO DATE) | C6-zelle.png |
| dtcc | 235.62 | "DTCC is planned" (rung 6, outlined, PLANNED, SECOND HALF OF 2027) | C6-dtcc.png |
| packet | 235.62 -> 237.40 | overlay: a glowing packet travels the rail from x150 and STOPS just before the first outlined rung (x1298, y640), then pulses slowly to 239.60 | C6-dtcc-motion.png (look) |

### State B, CH5@254.30-258.30. "The chips are being put down. Everything is being put in place."
| state | lands at | on the words | file |
|---|---|---|---|
| lit | 254.30 | every rung lit; the planned rungs STAY OUTLINED but now glow (bed B steps up at 254.46); overlay packet resting at the DTCC rung (x1550, y640), slow pulse; hold to the FACE at 258.30 | C6-lit.png + C6-lit-motion.png (look) |
