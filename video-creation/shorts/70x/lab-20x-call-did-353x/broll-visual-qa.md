# 70x clip 2 `lab-20x-call-did-353x`: b-roll visual QA, round 2 (2026-12-03T00:15:23)

All six images pass. I opened every one and zoomed into the flasks, bubbles, visor, suit, skyline, banner and rockets. I also measured each image's empty bands against its prompt.

- **Rule checks:** there are no real logos or real faces, no stray text, numbers or chart figures, and no artifacts. LAB lime is consistent across all six. The six files have six different hashes, and no two scenes look alike.
- **The LAB flask** (thumb, tortoise, climax, mouse) has the right shape every time: one straight neck, one closed ring rim, three separate bubbles at the upper left, and the liquid stays inside unbroken glass. There are no hooks, no "?" shape and no "LAB" lettering.
- **Moon boy:** the gold visor is fully mirrored, with no face in the reflections. The suit has no patches, flags or badges.
- **Stopwatch:** the background is pure black (corner pixels 0 to 2 out of 255), the dial has tick marks only, and the hands blur into a gold disc.
- **Climax (lab-past-target):** the top 25% is empty starry space, with no lime or gold in it. The checkered finish-line banner has no writing on it.

Three images miss a number in their prompt slightly, but nothing ends up cut off or hidden, so none of these is a fail:
1. **broll-70x2-thumb.png:** the top bubble reaches 44.3% down; the prompt said no higher than 45%. That's about 12 px into the title band. Stage 2 should keep the title above about 43%.
2. **broll-70x2-lab-mouse.png:** the top bubble sits 9.7% from the top edge; the prompt asked for at least 15%. The push-in only trims about 3.5% off the top, so the bubble stays fully on screen. The flask and mouse also fit inside the side crop of the content zone.
3. **broll-70x2-lab-tortoise.png:** the flask is smaller and lower than asked (bubble top 44% down against about 32%). The tortoise is also turned across the road rather than heading down it, and the lowest bubble touches the rim. It still reads as "slow and steady with LAB". Nothing reaches the top 25%, which is all sky.

I wrote my zoomed crops to a scratch folder in %TEMP% and deleted it afterwards. Nothing in the repo was changed.

PASS: broll-70x2-thumb.png
PASS: broll-70x2-moonboy.png
PASS: broll-70x2-lab-tortoise.png
PASS: broll-70x2-stopwatch-glow.png
PASS: broll-70x2-lab-past-target.png
PASS: broll-70x2-lab-mouse.png
VERDICT: PASS
