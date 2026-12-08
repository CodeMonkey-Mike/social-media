# evaa-ath clip 4 `kaspa-no-binance-in-a-bear-market`: b-roll visual QA, round 2 (2026-11-30T23:18:35)

I opened all seven images and zoomed in on the logos, coin faces, speech bubbles, sneakers and crowds. One image fails: the brawl image (B1). All seven files are different (no duplicate hashes), and every Kaspa K and Binance mark matches the real logo. I deleted my temporary zoom crops; nothing else was changed.

PASS: broll-eath4-thumb.png
FAIL: broll-eath4-hook-x-brawl.png | Two real brand marks the prompt did not ask for: both big sneakers carry a white Nike-style swoosh (the flying low-top at x 25-140, y 1290-1405, which also sits inside the left 10% margin, and the high-top at x 640-765, y 1440-1560, which looks like an Air Jordan 1). Also, the X logo sits too high: its tips are at y 83 of 1671 (5.0%), not at least 9% as the prompt asked. The comp zooms full-screens from 1.0 to 1.07 around the centre (`_kit.tsx` line 103), so by the end of the shot the X ends about 36 px from the top of the 1920 frame, under the Shorts top bar. | Change "flying sneakers" to "plain unbranded sneakers in one solid colour: no stripes, no swoosh, no logos or markings on any shoe" (or drop the sneakers and use flying pillows). Give the X exact edges: "the X logo's top edge at 11 percent and its bottom edge at 19 percent of the image height, and above it at least 11 percent of empty sky". Keep the coin at 38% width so its rim stays clear of the caption band at about 44%.
PASS: broll-eath4-bear-frozen-binance.png
PASS: broll-eath4-fomo-tops.png
PASS: broll-eath4-binance-lists-kaspa.png
PASS: broll-eath4-ovl-frozen-rocket.png
PASS: broll-eath4-climax-blastoff.png
VERDICT: FAIL
