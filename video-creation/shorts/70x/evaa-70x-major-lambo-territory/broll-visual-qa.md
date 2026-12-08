# 70x clip 1 `evaa-70x-major-lambo-territory`: b-roll visual QA, round 2 (2026-12-03T01:11:13)

I opened all seven images, zoomed in on the emblems, badges, coins, figures and corners, and measured the rocket background and the cover's empty top. None has a defect that fails, so all seven pass.

- **EVAA emblem (cover, hook, climax):** it matches `evaa.png` in all three: three separate slabs, the notch near the left, a shorter middle slab, left ends lined up, and nothing extra.
- **Real faces and logos:** none were added. The only logos are Lamborghini bull badges, and the prompts asked for Lamborghini. The cover car also has a second, tiny Lamborghini shield on its side, about 9 px when rendered. No crypto logos, invented numbers, plates or stray text appear.
- **Rug pull:** the coins and the green paper are blank, and the bottom-right corner is plain red mist with no signature.
- **Rocket:** the background is pure black (corners measure 0 to 1) and the flame doesn't touch any edge.
- **Duplicates:** all seven files are different (md5), and no two images look alike.

Small departures from the prompts that I judged not worth failing:
- **Hourglass:** its top rim reaches about 3% of the height, not the 15% asked for, so it may sit under the TikTok or Shorts tabs. The gold Lambo itself is clear.
- **Climax city:** the caption band (40 to 55% of the height) is busy with gold towers and a bridge, where the prompt wanted it quiet. Stage 2 should check caption readability there.
- **Hook summit:** the climbers are lit and wear brown suits rather than being dark silhouettes. They are seen from behind and show no faces.
- **Rocket:** it tilts about 35° rather than "slightly", which suits the plan's up-and-to-the-right path.
- **Earlier EVAA videos:** the cover (an indigo Lambo with doors up, the emblem glowing on a dark wall) is close to `evaa-ath` `broll-eat2-hook-lambos.png` and `evaa-again` `broll-eag1-lambo.png`. `evaa-again` also used an hourglass (`broll-eag3-hourglass-glow.png`), which the plan's no-repeat list leaves out. Neither is near-identical; Mike can decide if they're too close.

PASS: broll-70x1-thumb.png
PASS: broll-70x1-hook-summit.png
PASS: broll-70x1-lambo-ribbon.png
PASS: broll-70x1-rug-trench.png
PASS: broll-70x1-hourglass-lambo.png
PASS: broll-70x1-ovl-rocket.png
PASS: broll-70x1-climax-lambo-city.png
VERDICT: PASS
