# evaa-again: Lane 3 visual QA

Checked 2026-11-29 by the visual-qa gate against `repurpose/output/evaa-again-lane3-plan.json` (each image prompt or code-v2 spec) and `repurpose/SKILL.md` (tweet and IG image style; YT carousel Version 1 and Version 2 rules).
Report only: no asset was changed.

**Result: 17 checked, 14 PASS, 3 FAIL.** All three failures are on the Version 1 carousel (YT post 2, AI inference). Do not attach that carousel until they are fixed. Every X image, the IG image and the whole Version 2 carousel (YT post 1, EVAA) are clean.

## How it was checked
- Opened every file at full size, then zoomed in on every logo, face, counter, headline edge and image corner.
- **Hue measured with PIL** on the saturated pixels of every carousel slide:
  - **V1:** 112.5 to 122.5 degrees (house neon green is about 122.6). **No chartreuse (44 to 97 degrees) on any slide.**
  - **V2:** teal at 176.9 degrees on all five slides, the same as the V2 exemplars (177.5 to 178.7).
- **Text bounding boxes measured** against the 1254 px frame. No text is clipped anywhere.
- **Counters:** each of the ten slides shows its N OF 5 counter exactly once.
- **Corners:** all four corners of the seven illustrations checked. No signature, watermark or initials.
- **Aspect ratios:** X images are 1254x1254 (1:1). The IG image is 1122x1402 (0.8003, 4:5).
- **Em dashes:** none on any slide. The hyphens in CRYPTO-NATIVE and ALL-TIME are the spec text.

## Per-asset verdicts

### X tweet images

| # | File | Verdict | Notes |
|---|---|---|---|
| 1 | `images/x/x-tweets-8dc26523-bitcoin-ten-thousand-nine-years-later.png` | PASS | Matches the prompt: orange Bitcoin coin with the correct logo (two strokes top and bottom), scarf, scuffed, fists on hips, half smile, snowy stone stairs, tiny campfire on the low steps. No numbers or text anywhere. Advisory only: the coin is side-eyeing to the right instead of looking back down at the campfire, so the "look how far it climbed" idea is softer than the prompt asked. Not worth a regen. |
| 2 | `images/x/x-tweets-4ccdc272-bitcoin-island-in-the-caribbean.png` | PASS | Matches the prompt: coin plants a pole with a blank orange pennant, shades its eyes, wide grin. Rowboat, cloud-ringed volcanic peak, stars and moon are all there. No flag symbol and no text. |
| 3 | `images/x/x-tweets-9e848fee-evaa-bought-back-then-it-erupted.png` | PASS | Indigo EVAA coin rides the geyser with both fists up. The man has **green eyes**, dark hair and a black hoodie, laughing, and the rod line runs to the coin. Ice is shattered and the pines are there. The logo reads as the reference three-bar E, though the notch shapes are simplified. The flat blue square from the reference was not reproduced. No text. |
| 4 | `images/x/x-tweets-e8448503-tao-compute-demand-keeps-climbing.png` | PASS | White TAO coin with the tau emblem matching `bittensor-tao.png`, gripping the lever and looking up at the gauge. Needle pinned right. Server rows and violet light rivers are present. The dial has no numerals. Advisory only: one tick at the upper left of the dial is doubled (a ghost stroke), not text. The palette is more violet than navy but still dark. |
| 5 | `images/x/x-tweets-67191188-pieverse-does-not-want-to-go-down.png` | PASS | The cat matches `pieverse.jpg`: round white plush, black button eyes, whiskers, glowing band worn at the side like the reference. Balloons in one paw, three anchors on chains from a waist belt, storm, lightning and sea. No text. The top of the balloon bunch runs off the top edge, which is scenery bleed: the subject is fully inside the frame. |
| 6 | `images/x/x-tweets-5c4d0f4a-kaspa-waits-for-the-everything-pump.png` | PASS | Logo is the mirrored K (stem on the right, arms to the left), matching `kaspa-logo.png`, with a teal glow. Coin sits on the tallest rocket with arms crossed, calm grin, watching the lone rocket climb at upper right. Ignition glow under the field. Rockets carry no markings. Advisory only: no visible harness ("strapped in"), and the boot tongues carry a tiny unreadable tag that cannot be seen at feed size. |

### IG companion image

| # | File | Verdict | Notes |
|---|---|---|---|
| 7 | `images/ig/ig-single-5c4d0f4a-kaspa-waits-for-the-everything-pump.png` | PASS | 4:5 confirmed. Same scene, correct mirrored-K logo, teal glow, lone rocket at upper right, ignition under every rocket, no text. Advisory only: the character design differs from its X companion. Here the coin body is black with black limbs and white gloves; the X version has a teal body and teal limbs. Both are on-brand and match the prompt, so it is not a blocker. Mike may notice they are not the same character. |

### YT post 1 (EVAA): Version 2, code-rendered (`render: code-v2`)

| # | File | Verdict | Notes |
|---|---|---|---|
| 8 | `images/yt/yt-posts-19f5ea8e-01-hook.png` | PASS | Every word matches the spec. Counter "1 OF 5" appears once. Same layout as the V2 exemplars (teal counter, condensed white title, teal accent, dark rounded box with a teal label), teal 176.9 degrees. Content note for the operator, not a render defect: the hook says "Bought back at $1.30" while slide 3 and the ledger say "around $1.30". This is the spec as written. |
| 9 | `images/yt/yt-posts-9656e8d0-02-the-plan.png` | PASS | Matches the spec, "2 OF 5" once. Advisory only: the accent wraps with the single word "drop" alone on line 2 (inside the renderer limit of 2 lines). |
| 10 | `images/yt/yt-posts-c61cf7af-03-the-buy.png` | PASS | Matches the spec, "3 OF 5" once, all three box lines exact. |
| 11 | `images/yt/yt-posts-d67f9567-04-the-run.png` | PASS | Matches the spec, "4 OF 5" once. Title right edge at x=1199 (54 px margin), inside the frame. Advisory only: the accent breaks after "$10", leaving "hours later" on line 2. It still reads correctly. |
| 12 | `images/yt/yt-posts-f1a5d848-05-question.png` | PASS | Matches the spec, "5 OF 5" once. Title descender clears the accent line. Advisory only: "dump?" sits alone on accent line 2. |

### YT post 2 (AI inference): Version 1, ChatGPT, pinned to `version1/yt-posts-828eee71-01-hook.png`

| # | File | Verdict | Defects | Fix |
|---|---|---|---|---|
| 13 | `images/yt/yt-posts-1e1fc2b2-01-hook.png` | PASS | None. Headline exact (white, then green "UP 7.5X SINCE JANUARY."), "1 OF 5" once, green 121.0 degrees. Chart line and bars climb with no labels or numbers. Server row at the bottom. No coins copied from the exemplar. Advisory only: headline right margin is 36 px, against about 84 px on the exemplar. Inside the frame. | none |
| 14 | `images/yt/yt-posts-3db243d2-02-the-number.png` | **FAIL** | (a) **The picture contradicts the stat.** It shows **eight** server towers under a headline that says "ACROSS SEVEN CRYPTO-NATIVE PROVIDERS", and the prompt asked for exactly seven towers. Counted at zoom. (b) The rightmost (8th) tower runs into the right border of the panel. (c) Headline green is 112.5 degrees (RGB about 46,246,18), warmer than the 120 to 122 degrees on the other four slides. Not chartreuse, but a visible step in the set. The headline text itself is exact and "2 OF 5" appears once. | Regenerate this one slide **by itself** (one item per invocation, same 828eee71 reference, same prompt), with "exactly seven server towers, no more and no fewer" added. On the new file: count the towers, check the counter, re-measure the hue (rotate to 122.6 degrees in place if it lands warm), and check by pixels that the result is not a capture of the reference. |
| 15 | `images/yt/yt-posts-001aec67-03-one-percent.png` | **FAIL** | **Stray mark in the counter.** A white underline sits under "OF", so the counter reads "3 O&#818;F&#818; 5". It spans about x=70 to 124, y=57 to 59. No other slide has it. Everything else is clean: headline exact, green 119.8 degrees, pie sliver about 1%, no labels. Advisory only: the period of "IS." ends 21 px from the right edge, the tightest margin in the set but inside the frame. | The counter text is correct, so this is NOT the "wrong counter = regenerate" case. Fill the underline in place with the near-black background: box x=68 to 126, y=57 to 61. The headline starts at y=80, so it has clearance. Check at 4x that the bottom of the "OF" letters is intact. If they get nipped, regenerate the slide alone instead. |
| 16 | `images/yt/yt-posts-5756633e-04-the-gap.png` | PASS | Headline exact, with green first ("USAGE UP 7.5X.") then white as the spec says. "4 OF 5" once, green 121.9 degrees. Left panel bars grow; right panel white ski-slope line falls. No numbers or labels. "HIGH." ends 27 px from the right edge, fully inside (checked at 3x). | none |
| 17 | `images/yt/yt-posts-c018595c-05-question.png` | **FAIL** | (a) **Two-tone headline (the green drifts).** In "OPPORTUNITY OR WARNING?", the letters "UNITY OR" turn mint or spring green: hue climbs to about 150 degrees (RGB about 8,246,118) between x=420 and 780, y=285 to 375. "OPPO" and "WARNING?" stay at 120 degrees. It is visible at full size. This is the opposite direction from chartreuse, but it is the same house-green rule. (b) A 2 to 3 px grey speck sits in the gap between "USAGE" and "IS" (about x=572, y=133). The rest is clean: text exact, "5 OF 5" once, one question mark, rising green line against falling white line. | Fix in place, no regenerate. In the box x=400 to 790, y=285 to 375, rotate every saturated pixel above 124 degrees back to about 121 degrees, keeping saturation and value (the measured-hue-rotation method from SKILL.md). Paint the speck out with the background. Re-measure: the green line should come out at 119 to 123 degrees end to end. |

## Output block
```json
{
  "assets": [
    {"path": "schedule-tweets/images/x/x-tweets-8dc26523-bitcoin-ten-thousand-nine-years-later.png", "verdict": "PASS", "defects": [], "fix": ""},
    {"path": "schedule-tweets/images/x/x-tweets-4ccdc272-bitcoin-island-in-the-caribbean.png", "verdict": "PASS", "defects": [], "fix": ""},
    {"path": "schedule-tweets/images/x/x-tweets-9e848fee-evaa-bought-back-then-it-erupted.png", "verdict": "PASS", "defects": [], "fix": ""},
    {"path": "schedule-tweets/images/x/x-tweets-e8448503-tao-compute-demand-keeps-climbing.png", "verdict": "PASS", "defects": [], "fix": ""},
    {"path": "schedule-tweets/images/x/x-tweets-67191188-pieverse-does-not-want-to-go-down.png", "verdict": "PASS", "defects": [], "fix": ""},
    {"path": "schedule-tweets/images/x/x-tweets-5c4d0f4a-kaspa-waits-for-the-everything-pump.png", "verdict": "PASS", "defects": [], "fix": ""},
    {"path": "schedule-tweets/images/ig/ig-single-5c4d0f4a-kaspa-waits-for-the-everything-pump.png", "verdict": "PASS", "defects": [], "fix": ""},
    {"path": "schedule-tweets/images/yt/yt-posts-19f5ea8e-01-hook.png", "verdict": "PASS", "defects": [], "fix": ""},
    {"path": "schedule-tweets/images/yt/yt-posts-9656e8d0-02-the-plan.png", "verdict": "PASS", "defects": [], "fix": ""},
    {"path": "schedule-tweets/images/yt/yt-posts-c61cf7af-03-the-buy.png", "verdict": "PASS", "defects": [], "fix": ""},
    {"path": "schedule-tweets/images/yt/yt-posts-d67f9567-04-the-run.png", "verdict": "PASS", "defects": [], "fix": ""},
    {"path": "schedule-tweets/images/yt/yt-posts-f1a5d848-05-question.png", "verdict": "PASS", "defects": [], "fix": ""},
    {"path": "schedule-tweets/images/yt/yt-posts-1e1fc2b2-01-hook.png", "verdict": "PASS", "defects": [], "fix": ""},
    {"path": "schedule-tweets/images/yt/yt-posts-3db243d2-02-the-number.png", "verdict": "FAIL",
     "defects": ["8 server towers drawn under a SEVEN PROVIDERS headline (prompt asked for exactly seven)", "rightmost tower runs into the right border of the panel", "headline green 112.5 deg, warmer than the 120-122 deg on the other slides (not chartreuse)"],
     "fix": "regenerate this slide alone on the 828eee71 reference, adding: exactly seven server towers; count the towers, check the counter, re-measure the hue (rotate to 122.6 in place if warm), check by pixels it is not a reference capture"},
    {"path": "schedule-tweets/images/yt/yt-posts-001aec67-03-one-percent.png", "verdict": "FAIL",
     "defects": ["stray white underline under OF in the 3 OF 5 counter (x 70-124, y 57-59)"],
     "fix": "fill box x 68-126, y 57-61 with the near-black background in place; check the OF baseline at 4x; regenerate the slide alone if the letters get nipped"},
    {"path": "schedule-tweets/images/yt/yt-posts-5756633e-04-the-gap.png", "verdict": "PASS", "defects": [], "fix": ""},
    {"path": "schedule-tweets/images/yt/yt-posts-c018595c-05-question.png", "verdict": "FAIL",
     "defects": ["green headline drifts to mint on UNITY OR (hue up to 150 deg vs 120 deg on the rest of the line)", "2-3 px grey speck between USAGE and IS (about 572,133)"],
     "fix": "rotate pixels above 124 deg back to 121 deg in place inside x 400-790, y 285-375 (keep S/V); paint out the speck; re-measure"}
  ],
  "summary": {"checked": 17, "passed": 14, "failed": 3},
  "must_fix": [
    "schedule-tweets/images/yt/yt-posts-3db243d2-02-the-number.png",
    "schedule-tweets/images/yt/yt-posts-c018595c-05-question.png",
    "schedule-tweets/images/yt/yt-posts-001aec67-03-one-percent.png"
  ]
}
```

**Order of must_fix:**
1. Slide 02 is first: it is the only content error (the picture contradicts the number on the slide) and the only fix that needs a regenerate.
2. Slide 05 is next: the off-palette headline is visible at a glance.
3. Slide 03 is last: a small stray mark with a cheap in-place fix.

After the fixes, re-run visual QA on these three slides only before YT post 2 gets its images.

Zoom crops and the corner contact sheet used for this check: `video-creation/cache/visual-qa/evaa-again/` (gitignored diagnostics).

## Re-check 2026-11-30 (after Mike asked to regenerate the AI-inference slides)

Slides 2, 3 and 5 of the Version 1 carousel (YT post 2) were regenerated one item per invocation, with the fixes from the rows above added to each prompt, and re-checked by visual-qa.

| # | File | Verdict | Notes |
|---|---|---|---|
| 14 | `images/yt/yt-posts-3db243d2-02-the-number.png` | PASS (after in-place fix) | Exactly seven towers, all clear of the panel border, counter once, text exact. The regen's green line came back warm (110.9 deg); fixed by measured hue rotation in place (+11.9 deg on the green line only), re-measured at 121.4 deg median, 120.0 to 124.2 deg across the line. |
| 15 | `images/yt/yt-posts-001aec67-03-one-percent.png` | PASS | Underline under the counter is gone; green 119.8 deg; text exact. |
| 17 | `images/yt/yt-posts-c018595c-05-question.png` | PASS | Green line uniform at 122.4 deg (no mint drift); no specks between words; text exact. |

All five slides of YT post 2 now pass.
