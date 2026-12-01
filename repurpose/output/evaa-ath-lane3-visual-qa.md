# evaa-ath: Lane 3 visual QA

Batch `evaa-ath`, 2026-11-30, 14 images. Checked against `repurpose/output/evaa-ath-lane3-plan.json` (each image
's prompt or code-v2 spec) and `repurpose/SKILL.md`: the "Visual style: X tweets and IG single-image posts"
section, the prompt-writing rules, the reference-style and watermark caveat, and "Version 2: Tom Bilyeu carousel
(code-rendered)".

**Result: 13 PASS, 1 FAIL.** The one must-fix is carousel slide 6. On the title, the comma of "Over," drops onto the
"i" of "pulling" on the next line.

## How each image was checked
- I opened every file at full size.
- Illustrations: I swept all four corners at 2.6x brightness for watermarks, signatures and stray text. I compared each
  coin or mascot logo at 2-3x zoom with its reference file (`evaa.png`, `pengu.webp`, `bittensor-tao.png`,
  `kaspa-logo.png`). I checked the official BTC and Binance marks against the real logos. I zoomed in on the surfaces
  the prompt says must stay plain: padlocks, pennant, sack, plates, tokens, doors and log.
- Sizes: every X image is 1254x1254 (1:1) and every IG image is 1122x1402 (4:5).
- Carousel (Version 2, code-rendered; the plan says code-v2 with no prompt and no reference): I compared the on-slide
  text with the spec word for word. I measured the teal hue, the text extents (margins) and the vertical gaps between
  text lines. I confirmed each "N OF 6" counter appears exactly once and that no spec string contains an en or em
  dash.
- Version 1 checks (chartreuse drift, baked counters) do not apply: this set is Version 2. The V2 teal measures 176.9°
  on all six slides (modal RGB 25,201,192), inside the documented healthy V2 range of 174.5-178.9°.
- Throwaway crops and test renders are in `video-creation/cache/visual-qa/evaa-ath/` (gitignored). No deliverable was
  changed.

## Per asset

### 1. `schedule-tweets/images/x/x-tweets-f49e9e38-bitcoin-holds-through-the-encryption-scare.png`: **PASS**
- Matches the prompt: a storm at night over the sea; cracked, glowing padlocks tumbling past; an orange BTC coin with
  arms crossed and a calm half-smile, standing on a sea wall of large plain stone blocks; blue lightning and an orange
  rim light.
- The BTC logo is correct at 3x: a tilted white B with both pairs of strokes.
- The padlocks, wall, waves and sky have no numbers, symbols or text. All four corners are clean.
- Defects: none.

### 2. `schedule-tweets/images/x/x-tweets-7630cf96-evaa-new-all-time-high-with-a-moon-bag.png`: **PASS**
- The EVAA logo is faithful to `evaa.png`: three white bars with a notch near the left, and the middle bar shorter on
  the right.
- The coin hue is 245° against 253° in the reference, so it is indigo as asked.
- Snowy summit, full moon, triumphant fist, blank indigo pennant, glowing plain sack. No text anywhere. Corners are clean.
- Nit, not blocking: the trail of footprints reads as small paired animal tracks, not the coin's boot prints. It also
  leaves the frame at the bottom left instead of "disappearing into the clouds far below".

### 3. `schedule-tweets/images/x/x-tweets-36c9ca48-pengu-the-powerhouse.png`: **PASS**
- The Pudgy Penguin is a faithful likeness: chubby, blue and white, with the head tuft, orange beak and orange feet.
- It holds a slightly bent barbell overhead with a determined grin. Pepe sits on a bench with his jaw open.
- The plates, bar, bench and rack are plain: no numbers, no logos, no text. All four corners are clean (no signature or
  initials, which the prompt asked for).
- Nits, not blocking:
  - The flippers were stretched into long arms so it can hold the bar overhead. The prompt itself asks for this.
  - The right sleeve of the barbell runs a few pixels past the right edge of the frame. This is a prop, not the subject.

### 4. `schedule-tweets/images/x/x-tweets-b548cdf0-tao-subnets-waiting-for-their-day.png`: **PASS**
- The tau emblem matches `bittensor-tao.png`: a top bar, with the stem curling right at the bottom. It sits on a
  white coin.
- Hands on hips, a calm and confident smile. Rows of violet-glowing pods run to the horizon, the nearest ones cracking,
  with a thin line of dawn.
- No text. All four corners are clean.
- Defects: none.

### 5. `schedule-tweets/images/x/x-tweets-6a036075-kaspa-dev-bag-locked-where-everybody-can-see.png`: **PASS**
- The Kaspa mark matches `kaspa-logo.png` (backwards K: bar on the right, arms meeting it at mid-height) and glows
  greenish-cyan.
- Clear glass safe with an overflowing sack of plain gold tokens (no symbols on any token at 1x crop). One large
  greenish-cyan padlock. The coin leans on the safe and points its thumb at the lock.
- The man in the hoodie strains at the handle with his eyes shut. No text or dials. Corners are clean.
- Defects: none.

### 6. `schedule-tweets/images/ig/ig-single-6a036075-kaspa-dev-bag-locked-where-everybody-can-see.png`: **PASS**
- The scene is the same at 4:5, and the Kaspa mark is correct at 2x.
- Tokens, padlock, safe and walls are plain. Corners are clean.
- Nits, not blocking:
  - The coin character here has black limbs and white cartoon gloves, while the X version has teal limbs. They are
    separate generations on separate platforms, so this is acceptable, but the two are not identical companions.
  - The man's hood and back reach the right edge of the frame without being cut.

### 7. `schedule-tweets/images/x/x-tweets-be0cf53c-kaspa-waits-out-the-bear-at-the-exchange-door.png`: **PASS**
- The Binance mark is correct: centre diamond, side squares, and top and bottom chevrons in yellow, half under snow, with
  no wordmark.
- Closed, frosted double doors with no text (checked at 2x). A snow-covered brown bear sleeps against them.
- The Kaspa coin sits on a log by a campfire with its arms crossed and a knowing smile. Its mark is correct and glows
  greenish-cyan.
- Corners are clean.
- Defects: none.

### 8. `schedule-tweets/images/ig/ig-single-be0cf53c-kaspa-waits-out-the-bear-at-the-exchange-door.png`: **PASS**
- The composition is the same at 4:5. The Binance mark is correct, and the doors (iced, with rivets) carry no text at 2x.
- The Kaspa mark is correct. The coin has black limbs and white gloves, the same limb mismatch with the X version as in
  item 6.
- Corners are clean.
- Defects: none.

### 9. `schedule-tweets/images/yt/yt-posts-7a3a0abe-01-hook.png`: **PASS**
- The text matches the spec word for word: "1 OF 6" / "EVAA: new all-time high" / "$18.69 on November 30. Is
  the run over?" / THE RUN SO FAR, followed by its 3 lines.
- The hyphen in "all-time" is a plain hyphen. The counter appears once, and the teal is on hue.
- Text extents are x 64-1194 and y 62-1175, so nothing is cut off. The figures agree with the fact check ($18.69,
  around $1.10 on November 14, $8 on November 29).
- Nits, not blocking:
  - The "g" of "high" comes within 11 px of the accent line.
  - The accent wraps and leaves "over?" alone on its second line.

### 10. `schedule-tweets/images/yt/yt-posts-9fc3e413-02-the-entry.png`: **PASS**
- The text matches the spec exactly.
- "Around 65x": $18.69 / $0.2818 = 66.3x. "Around 40x": $18.69 / $0.45 = 41.5x. Both agree with the fact check.
- Margins and spacing are clean.
- Defects: none.

### 11. `schedule-tweets/images/yt/yt-posts-a406b5bc-03-lab-looked-finished.png`: **PASS**
- The text matches the spec exactly. 67 cents to $6 is 9.0x, which agrees with the fact check.
- Margins and spacing are clean.
- Nit on content, not a visual defect: the box label "LAB, MAY 2026" sits over a first line that begins "April
  30".

### 12. `schedule-tweets/images/yt/yt-posts-41fe8cfe-04-lab-kept-going.png`: **PASS**
- The text matches the spec exactly. The box has 5 lines, which is the limit, and fits with margin.
- The title's two lines are 12 px apart with no collision.
- Nit, not blocking: the accent leaves "weeks" alone on its second line.

### 13. `schedule-tweets/images/yt/yt-posts-57ae22f8-05-moon-bag.png`: **PASS**
- The text matches the spec exactly.
- The "p" of "Keep" comes within 4 px of line 2 vertically but does not overlap it horizontally, so there is no
  collision.
- Margins are clean.
- Defects: none.

### 14. `schedule-tweets/images/yt/yt-posts-4a4fe5bb-06-question.png`: **FAIL**
- **Defect 1: text collides between lines.** The comma of "Over," hangs down from line 1 into the tall-letter zone of
  line 2 (it occupies x 482-525, y 314-374). It sits right beside the top of the "i" in "pulling", so the word
  reads as "pullíng" / "pulli'ng" at normal size.
  - Measured: the title's ink is continuous from y 149 to y 807, with no clear row between line 1 and line 2.
- **Defect 2: the title did not keep its authored line break.** The spec breaks the title into two lines ("Over, or"
  / "pulling a LAB?"). The renderer's auto-fit took the 230 px size cap and wrapped it into three lines instead
  ("Over, or" / "pulling a" / "LAB?").
  - Because of the extra line, the accent sits only 53 px above the box (about 180 px on slides 1-3 and 5). The last
    slide is visibly more crowded than the rest of the set.
  - The accent also leaves "run" alone on its second line.
- What is correct: the words match the spec, the counter "6 OF 6" appears once, the teal is on hue, nothing is cut
  off at the frame (x 64-1188), and there are no dashes.
- **Fix:**
  1. Remove the comma from the title in the plan spec, so it reads `"Over or\npulling a LAB?"`.
  2. Re-render only this slide, keeping the same image_id and path:
     `python repurpose/render_carousel_v2.py --spec <slide-6 spec json> --out schedule-tweets/images/yt/yt-posts-4a4fe5bb-06-question.png`
  - I tested this exact spec in `video-creation/cache/visual-qa/evaa-ath/try2.png`. The renderer reports OK at
    230 px, and the lines no longer touch.
  - It still wraps to three lines with "LAB?" on its own line. That reads as deliberate emphasis and is the
    renderer's normal behaviour at its size cap. If Mike wants exactly two lines, a shorter line 2 alone will not get
    there: the auto-fit always takes the largest size at which a wrapped title still fits. My test with "another
    LAB?" also wrapped, and its comma touched the "h".
  - The YT post's text does not change. Only the slide's title loses one comma.

## Renderer follow-up (outside this batch, not fixed here)
`render_carousel_v2.py` sets the title's line-height to 1.0. That lets any comma in a title line drop into the zone
of the tall letters on the next line. Any future V2 title with a comma above a tall letter (l, h, k, b, d, i, or a
capital) will collide the same way. Two possible fixes: add a gate that flags punctuation descending into the next line,
or set the title's line-height to about 1.05. Raising this so the gate can be added; per SKILL.md, the gate is never
loosened.

## Machine summary
```json
{
 "assets": [
  {
   "path": "schedule-tweets/images/x/x-tweets-f49e9e38-bitcoin-holds-through-the-encryption-scare.png",
   "verdict": "PASS",
   "defects": [],
   "fix": ""
  },
  {
   "path": "schedule-tweets/images/x/x-tweets-7630cf96-evaa-new-all-time-high-with-a-moon-bag.png",
   "verdict": "PASS",
   "defects": [
    "nit: footprint trail reads as animal tracks and exits bottom-left instead of disappearing into the clouds"
   ],
   "fix": ""
  },
  {
   "path": "schedule-tweets/images/x/x-tweets-36c9ca48-pengu-the-powerhouse.png",
   "verdict": "PASS",
   "defects": [
    "nit: right barbell sleeve runs a few px past the right frame edge (prop only)"
   ],
   "fix": ""
  },
  {
   "path": "schedule-tweets/images/x/x-tweets-b548cdf0-tao-subnets-waiting-for-their-day.png",
   "verdict": "PASS",
   "defects": [],
   "fix": ""
  },
  {
   "path": "schedule-tweets/images/x/x-tweets-6a036075-kaspa-dev-bag-locked-where-everybody-can-see.png",
   "verdict": "PASS",
   "defects": [],
   "fix": ""
  },
  {
   "path": "schedule-tweets/images/ig/ig-single-6a036075-kaspa-dev-bag-locked-where-everybody-can-see.png",
   "verdict": "PASS",
   "defects": [
    "nit: coin limbs black with white gloves vs teal limbs on the X companion"
   ],
   "fix": ""
  },
  {
   "path": "schedule-tweets/images/x/x-tweets-be0cf53c-kaspa-waits-out-the-bear-at-the-exchange-door.png",
   "verdict": "PASS",
   "defects": [],
   "fix": ""
  },
  {
   "path": "schedule-tweets/images/ig/ig-single-be0cf53c-kaspa-waits-out-the-bear-at-the-exchange-door.png",
   "verdict": "PASS",
   "defects": [
    "nit: coin limbs black with white gloves vs teal limbs on the X companion"
   ],
   "fix": ""
  },
  {
   "path": "schedule-tweets/images/yt/yt-posts-7a3a0abe-01-hook.png",
   "verdict": "PASS",
   "defects": [
    "nit: 'g' of 'high' 11 px above the accent; 'over?' alone on the accent's second line"
   ],
   "fix": ""
  },
  {
   "path": "schedule-tweets/images/yt/yt-posts-9fc3e413-02-the-entry.png",
   "verdict": "PASS",
   "defects": [],
   "fix": ""
  },
  {
   "path": "schedule-tweets/images/yt/yt-posts-a406b5bc-03-lab-looked-finished.png",
   "verdict": "PASS",
   "defects": [
    "nit: box label 'LAB, MAY 2026' over a first line dated April 30"
   ],
   "fix": ""
  },
  {
   "path": "schedule-tweets/images/yt/yt-posts-41fe8cfe-04-lab-kept-going.png",
   "verdict": "PASS",
   "defects": [
    "nit: 'weeks' alone on the accent's second line"
   ],
   "fix": ""
  },
  {
   "path": "schedule-tweets/images/yt/yt-posts-57ae22f8-05-moon-bag.png",
   "verdict": "PASS",
   "defects": [],
   "fix": ""
  },
  {
   "path": "schedule-tweets/images/yt/yt-posts-4a4fe5bb-06-question.png",
   "verdict": "FAIL",
   "defects": [
    "comma of 'Over,' hangs into line 2 beside the 'i' of 'pulling' (reads 'pullíng')",
    "the authored two-line title wrapped to three lines ('pulling a' / 'LAB?'), leaving the accent 53 px above the box vs ~180 px on slides 1-3 and 5"
   ],
   "fix": "remove the comma from the spec title ('Over or\\npulling a LAB?', tested clean in video-creation/cache/visual-qa/evaa-ath/try2.png) and re-render this one slide with render_carousel_v2.py --spec <slide-6 spec json> --out <same path>, same image_id"
  }
 ],
 "summary": {
  "checked": 14,
  "passed": 13,
  "failed": 1
 },
 "must_fix": [
  "schedule-tweets/images/yt/yt-posts-4a4fe5bb-06-question.png"
 ]
}
```
