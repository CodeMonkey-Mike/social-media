# ZLUSD-CARD animation spec (chart-builder, solana)

Type 1 ANIMATED, CH3 green #14F195. Beat CH3@144.80-152.50 (7.7 s). Source: DATA.md pillar 2 (Early Warning 2026-06-11: ZelleUSD unveiled;
Anchorage Digital: issued by Anchorage Digital Bank, N.A., redeemable 1:1 for US dollars). No supply figure, no chain named on the coin, no launch date.
Geometry (`ZLUSD-CARD.html`): coin centre (1430,610) r236, rim 10 px green, dashed inner ring; halo r270. Left column x110: ZELLEUSD (108px) at y318,
fact rows at y478 / 604 / 730 (DM Sans 800 42px, green left rule).
Spoken: "So here's what they're building. Zelle has its own digital dollar called ZelleUSD backed one to one by real dollars."

| t | word | what moves | still |
|---|---|---|---|
| 144.80 | (frame in) | header WHAT ZELLE IS BUILDING + the dashed ghost outline of the coin | ZLUSD-CARD-start |
| 147.52 | "digital" | the coin spins up: opacity 0 -> 1 in 6 frames while it turns on its vertical axis (scaleX = cos) 2 full turns, decelerating, landing face-on at ~148.3; halo fades in. Spin the coin as ONE layer | ZLUSD-CARD-coin |
| 148.94 | "Zelle(USD)" | ZELLEUSD fades in with a 16 px rise | ZLUSD-CARD-name |
| 150.64 | "one" | row 1 TO 1 WITH US DOLLARS slides in from the left (opacity + 24 px, 8 frames) | ZLUSD-CARD-peg |
| 151.12 | "to one by" | row ISSUED BY ANCHORAGE DIGITAL BANK | |
| 151.50 | "real" | row UNVEILED JUNE 11, 2026 | ZLUSD-CARD-payoff |
| to 152.50 | | hold; WB1 opens blank at 152.50 | |

Flag: rows 2 and 3 get about 1.0 to 1.4 s on screen before WB1. Planned as the plan words it; if it reads rushed in the draft, land both with row 1 at 150.64.
