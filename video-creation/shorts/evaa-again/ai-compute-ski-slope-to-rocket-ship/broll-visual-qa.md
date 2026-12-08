# evaa-again clip 2 `ai-compute-ski-slope-to-rocket-ship`: b-roll visual QA, round 2 (2026-11-30T08:17:53)

All five images pass.

**What I checked on every image:** I opened each one at full size, then zoomed in on the factory walls, the awning, every coin face, the rocket body, the robots' faces and the continents.
- **Logos, faces, text and numbers:** none anywhere. There is no real-person face, no crypto or brand logo, no invented number and no chart figure.
- **Coins:** every coin is plain gold with an abstract circuit pattern, as the prompts asked.
- **Duplicates and sizes:** all five files are byte-different (distinct md5s). The three 9:16 images are 941x1671 and the two square ones are 1254x1254, matching their prompts.
- **Cleanup:** I wrote the zoom crops to a temp folder and deleted it afterwards, so nothing in the project changed.

**Small things I noticed, none of them failing:**
- **thumb:** the robot rides a snowboard while holding ski poles (the prompt said skis). Its visor shows two "?" marks, which is how it draws the confused look, not stray text. The top 34% of the image is completely empty sky; the tower's glow starts at 34–36% on the left half only, so the two-line headline and chip still fit.
- **pain:** the mountain top and sunrise sit in the top ~11% of the image, and the snapped ski ends in the bottom ~10%. Fitting it into the 1080x854 zone cuts about 131 px off each end, so a centred crop would clip the summit and sun. At build, set objectPosition to about "center 25%". That keeps the summit and loses only the ski splinters. The robot's eyes are closed in a smile rather than looking up at the glow, and the head bandage has small dark-red stains. The beat still reads as "battered but hopeful".
- **rocket:** the red candle slope glows brightly instead of sitting in shadow. The red-down vs green-up contrast still reads clearly.
- **demand:** the front robot holds its bowl with one hand, not both.

PASS: broll-eag2-thumb.png
PASS: broll-eag2-demand.png
PASS: broll-eag2-civilization.png
PASS: broll-eag2-pain.png
PASS: broll-eag2-rocket.png
VERDICT: PASS
