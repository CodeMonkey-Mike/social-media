# solana thumbnail (2026-12-14)

Mike's ask: a thumbnail like his published Pieverse one (youtu.be/7x2CVZQG6WQ, `refs/pieverse-thumb-published.jpg`), with
the words **IT'S HAPPENING NOW**, the **Solana logo in colour** in place of the Pieverse icon, the Solana theme and colours,
and the orange glow on him turned **slightly purple**. The video's title: "Wall Street Isn't Talking About Solana. It's
Building On It."

Everything is composed in CODE, no image model (the plan-to-make-millions recipe):

1. `python build/cut_mike.py` : cuts him out of the clean portrait plate behind the Pieverse thumbnail
   (`refs/mike-portrait-plate.png`, 2752x1536) -> `work/mike-cut.png`. rembg isnet-general-use -> trimap -> pymatting. 16 s.
2. `python build/compose_thumb.py [A B C D]` : the Pieverse layout rebuilt at 1920x1080. The charcoal plate (36, 32, 33)
   with its five grid lines, soft Solana purple pools, the chart line in the logo gradient (#9945FF to #19FB9B, measured
   on solana.com) ending on the white dot, the badge with the official colour mark (`refs/solana-logomark-tokenlist.png`,
   from Solana's token list on GitHub; solana.com refused the automated fetch), the words in Montserrat Black Italic ("NOW" in
   the gradient). His portrait is pixel-filtered only: the golden cast pulled back, the plate's teal cheek light turned to one
   smooth soft purple in Lab (`teal_to_purple`; a hue shift left a green-purple blotch), a purple wash + rim from the chart
   side and a purple glow behind him.

The chart line is ILLUSTRATIVE (a drawn climbing line in the Pieverse line's shape), not SOL's price: no axis, no number.

Takes (`takes/take-<X>.png` 1920x1080 + `take-<X>-1920.jpg` for the upload, sheet `takes/takes-sheet.jpg`):

| take | badge | purple on him |
|---|---|---|
| A | black disc, colour mark | lighter |
| B | white disc (the Pieverse look), colour mark | lighter |
| C | black disc | stronger, more purple in the room |
| D | white disc | stronger |

**The winner is take C (Mike, 2026-12-14: "take C is good"): the black disc and the stronger purple.** It is copied to `thumbnail/solana-thumb.png` + `solana-thumb-1920.jpg`, the ONLY `*thumb*.png` at
this level (`stage_longform` stages the last one alphabetically).
