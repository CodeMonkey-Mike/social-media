# evaa-ath clip 5 `pengu-powerhouse-20-billion`: b-roll visual QA, round 2 (2026-12-01T00:45:29)

I opened all 6 images at full size plus zoomed crops, and measured the bands that must stay empty. All six pass.

- **No duplicates:** all 6 files have different md5 hashes. The two full-screen penguin scenes are clearly different (green ice ramp vs. snowboard through an ice wall with fireworks).
- **Sizes:** the cover, hook and climax are 941x1672 (9:16). The igloo and powerhouse are 1536x1024 (3:2). The crown is 1254x1254 (1:1).
- **Penguin and cat:** the penguin matches `pengu.webp` in every image (royal-blue head and flippers, white face, orange beak and feet, blue tuft). The Toshi cat matches `toshi.png`: stripes, sly eyes, orange hoodie with green drawstrings, peace sign.
- **No unrequested logos, faces, text or numbers:** every coin, the barbell plates and the VIP pass are plain gold. There's no text or numbers anywhere. The igloo crowd are faceless dark figures.
- **Empty bands for the on-screen text:**
  - Cover: the top half is completely empty, and the penguin's head starts at 56.6% of the height (the prompt says below 50%).
  - Hook: the top 32% holds only tiny stars.
  - Climax: the top 28% holds only stars, and the fireworks start at 33%.
- **Barbell margins:** the barbell and lightning span 19.7% to 78.8% of the width, so each side keeps more than 17% empty.
- **Crown background:** the edges measure 0 to 2 out of 255, so it's pure black and safe to key out.

Three small deviations that don't affect the edit:
- **Hook:** the penguin's tuft starts at about 42% of the height instead of the asked 45%, which still leaves the top band clear.
- **Crown:** it fills about 88% of the width instead of two-thirds. It gets scaled onto the Pengu mark anyway.
- **Igloo:** the penguin looks cute and neutral rather than "cool and knowing".

PASS: broll-eath5-thumb.png
PASS: broll-eath5-hook-iceslide.png
PASS: broll-eath5-insider-igloo.png
PASS: broll-eath5-powerhouse-lift.png
PASS: broll-eath5-ovl-crown.png
PASS: broll-eath5-climax-icebreak.png
VERDICT: PASS
