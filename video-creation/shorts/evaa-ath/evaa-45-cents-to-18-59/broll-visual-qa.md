# evaa-ath clip 1 `evaa-45-cents-to-18-59`: b-roll visual QA, round 2 (2026-12-01T00:34:40)

7 of the 8 images pass. The beanstalk (beat B3) fails: its emblem is drawn correctly but sits higher and smaller than the prompt's "important" size-and-place rule. I opened every image, zoomed into every emblem, coin, token and figure, and changed no files. My zoom crops were deleted afterwards.

What I checked on all 8:
- **Emblem shape:** all 7 EVAA emblems match `evaa.png`. Each has three slabs with the V-notch on the left. The top and bottom slabs are the same length, the middle one is shorter, and nothing joins the slabs. On the train nose the emblem is slanted because it sits on a curved surface, but the shape is right.
- **Logos, faces, text, numbers:** I found no logo the prompts didn't ask for, no real faces, no text, numbers or price labels. Every crowd member, miner and volcano figure is faceless or seen from behind.
- **Coins and bubbles:** the cracked copper coin, the vault tokens and the volcano coins are all plain. Every small bubble is empty.
- **Duplicates:** all 8 hashes differ and all 8 scenes are different concepts.
- **Cover (thumb):** the top 45% is empty dark sky (the brightest pixel there is 21 of 255). The emblem's top edge starts at 51% of the height and the emblem is 51% of the width.
- **Arrow overlay:** the background is pure black (corner pixels reach at most 1 of 255), so the luminance key will be clean. The arrow is centred and has no text.

**The beanstalk defect:** the prompt asks for the emblem's top edge at least 15% down from the top and an emblem 22–25% of the width. It came back with the top at about 8–9% and a width of 17%, and the beanstalk tip ends at about 36% of the height instead of just below the middle. In the content zone this puts the emblem's top slab about 66–150 px from the top of the frame. TikTok's centred top tabs ("Following | For You") likely sit in that band. If B3 isn't regenerated, the plan falls back to a code-drawn EVAA card or the base screen.

PASS: broll-eat1-thumb.png
PASS: broll-eat1-hook-bubble.png
FAIL: broll-eat1-beanstalk.png | emblem misses the prompt's "important" size/place spec: its top edge sits at ~8-9% of the image height (spec: at least 15%), it is only ~17% of the image width (spec: 22-25%), and the beanstalk tip ends at ~36% of the height (spec: just below the middle); in the 1080x854 zone this puts the top slab at frame y ~66-150 px, under the platform top UI, and the logo renders ~220 px wide | keep the EMBLEM SHAPE block word for word (the shape is now exact) and rewrite the placement as layered bands: "The image is in three horizontal bands. TOP FIFTH: empty open night sky only, no emblem, no light rays, no glow touching the top edge. MIDDLE: the emblem, about one quarter of the image width, its center at about 40 percent of the image height. BOTTOM HALF: the beanstalk and the small hill; the beanstalk tip ends at the middle of the image height, directly under the emblem."
PASS: broll-eat1-unlock-vault.png
PASS: broll-eat1-mine-bottom.png
PASS: broll-eat1-boarding-train.png
PASS: broll-eat1-volcano.png
PASS: broll-eat1-ovl-arrow.png
VERDICT: FAIL
