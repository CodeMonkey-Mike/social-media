# evaa-ath clip 7 `evaa-run-two-weeks-old-keep-a-moon-bag-impact`: b-roll visual QA, round 2 (2026-12-01T01:41:30)

All five images pass. None has text, invented numbers, real faces or logos the prompt didn't ask for, and none is a near-copy of another image in this clip or in the rest of the `evaa-ath` batch. I opened each one, zoomed in on the edges, the flask marks and the small figures, and simulated the last zoomed frame of the climax image.

Small points that don't fail anything:
- **Cover (`broll-eat7-thumb.png`):** The runners all run downhill to the left, heads ahead of their sacks and dust trailing uphill. The holder is centred and faceless, and the cliff on the right is empty. The top 45% is plain sky with faint stars. The moon's top edge sits at 45% height, not the prompt's 50%, but that matches the plan's 55/45 split for the title. The flask patch has a straight neck and no hook or question-mark shape, though there's a small knob on its rim. The bottom-left runner's head is about 3 px from the left edge but not cut off. A few tiny blurry figures near the summit are too small to notice.
- **Hook (`broll-eat7-hook-podium.png`):** The flask has one ball, one straight neck, one closed glowing rim, three bubbles and intact glass. The lower podium steps are empty and have no numbers. It sits at 23–52% of the height rather than the prompt's 15–45%, but it's centred and fully visible.
- **Moon bag (`broll-eat7-bag-on-moon.png`):** The coins and flag are blank, the boot prints lead to the bag, and there's no astronaut. The Earth's top is 10.5% from the top edge (the prompt asked 12%). Allowing for the crop to the 1080×854 zone and the zoom, the Earth, flag and bag all stay inside.
- **Sprout (`broll-eat7-ovl-sprout.png`):** The background corners measure at most 2 out of 255, so it's clean black. There's no soil or pot.
- **Climax (`broll-eat7-climax-bull-dawn.png`):** At full size the whole bear is inside the frame. But its back edge is only about 10–15 px (about 1%) from the left edge. By the end of this beat the image is zoomed in to 1.07, which crops about 31 px off each side. So in roughly the last second, which is the frame the short ends on, the bear's rump is cut by the left edge. Its head and the bull stay fully in frame and it reads like normal foreground framing, so I passed it. If you want it fixed, add "the bear at least 10 percent in from the left edge" to the prompt and regenerate.

I deleted my temporary zoom crops afterwards; nothing else was changed.

PASS: broll-eat7-thumb.png
PASS: broll-eat7-hook-podium.png
PASS: broll-eat7-bag-on-moon.png
PASS: broll-eat7-ovl-sprout.png
PASS: broll-eat7-climax-bull-dawn.png
VERDICT: PASS
