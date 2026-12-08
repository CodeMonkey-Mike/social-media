# evaa-again clip 3 `evaa-8-dollars-lab-kept-going`: b-roll visual QA, round 2 (2026-11-30T09:29:21)

Two of the six images fail: **lab-launch** has a hook growing out of the flask neck, and **lab-colossus** has liquid pouring through the glass. The other four pass. I opened every image at full size and zoomed into the risky areas. I changed nothing; the temp crops I made are deleted.

- **thumb:** passes. The top 45% is empty dark sky and the emblem's top sits at 48% down. One small difference from the reference: only the top slab has the V notch, and on the middle and bottom slabs only the lower edge kinks. It still reads clearly as the EVAA emblem.
- **hook-reveal:** passes. The emblem matches the reference closely, and the crowd is seen from behind with no faces.
- **hourglass-glow:** passes. The background is pure black, which suits the planned luminance key. The hourglass fills a bit more than the two-thirds asked for, but it isn't cut off anywhere.
- **lab-boil:** passes. The monitor line has no numbers and the background glassware has no markings. The top bubble sits about 5% from the top edge, outside the band the prompt asked for, but the 3:2 image shows its full height in the content zone, so nothing gets cut.
- **No duplicates:** all six files are different, and none is a near-copy of clip 1's EVAA images (a coin on a wave, and a rocket).
- **Remapping the failures:** the plan says to replace B4 with a code-drawn LAB card or the base. For B5, the plan's first choice is the other clean LAB full-screen image, and there isn't one, so it falls to a code card.

PASS: broll-eag3-thumb.png
PASS: broll-eag3-hook-reveal.png
PASS: broll-eag3-hourglass-glow.png
PASS: broll-eag3-lab-boil.png
FAIL: broll-eag3-lab-launch.png | malformed flask neck: the reference's flat curled lip line is drawn as a solid "?"-shaped hook standing up out of the right side of the rim (it reads as a stray question-mark glyph), and the mouth is not one closed ring; this is the hook defect the colossus prompt was already rewritten to forbid | replace the flask description with the colossus wording: "ONE single short straight cylindrical glass neck at the top of the sphere, ending in ONE thick closed glowing lime-green ring rim around the open mouth; the two little curled line ends at the top of the neck in the flat reference drawing are only the lip of that one rim: do NOT turn them into hooks, horns, tubes or a question-mark shape; nothing sticks up out of the mouth except the three small separate bubbles"
FAIL: broll-eag3-lab-colossus.png | liquid pours through the glass, which the prompt forbids: a thick stream starts at the underside of the liquid swirl INSIDE the sphere (lower left of centre), falls through the glass and out of the bottom, and more liquid drains out of the round bottom, so the bottom of the sphere is broken up by liquid and hard to see. The neck, rim, faceless rooftop silhouettes and city are all correct | keep the prompt and add: "every stream of liquid starts at the rim of the mouth and runs down the OUTSIDE of the neck, then down the far LEFT and far RIGHT sides of the sphere only; the front and the whole lower half of the sphere are clean, clear, unbroken glass, the swirl inside stays calm with nothing dripping from it, and the round bottom outline is fully visible with no liquid coming out of it"
VERDICT: FAIL
