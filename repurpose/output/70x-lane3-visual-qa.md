# Batch 70x, Lane 3 visual QA

Date: 2026-12-02. Gate: visual-qa (report only, nothing was changed).
Checked against: repurpose/output/70x-lane3-plan.json (every prompt and every code-v2 spec),
repurpose/SKILL.md (X / IG visual style, prompt-writing rules, carousel versions, Version 2 code-rendered),
the V2 exemplars in schedule-tweets/images/reference/carousels/version2/, and the reference logos the plan cites
(evaa.png, pengu.webp, bittensor-tao.png, kaspa-logo.png).

Method: every file opened full frame, then cropped at 3x to 5x on logos, faces, edges, corners and anything that
could carry text; pixel checks for size and aspect, logo hue against the reference, slide teal hue against the
exemplar range, and glyph collisions on every carousel slide (connected components of the title text, plus the
gap between the title and the accent line in each column).

## Result: 13 checked, 12 PASS, 1 FAIL

| # | Asset | Verdict | One line |
|---|---|---|---|
| 1 | x-tweets-af85a493 bull / broken four-part wheel | PASS | clean, on prompt |
| 2 | x-tweets-ccf7cf54 Monad climber / Binance doors | PASS | Binance mark correct, no Monad logo invented |
| 3 | x-tweets-9c228652 EVAA beanstalk | PASS | EVAA mark matches ref, gardener has green eyes |
| 4 | x-tweets-4f7d535e Pengu / Pepe / SHIB podium | PASS | penguin faithful to ref, no signature |
| 5 | x-tweets-628a11bd TAO honeycomb | PASS | tau emblem matches ref, cells carry no glyphs |
| 6 | x-tweets-cbd2513f Kaspa base camp (1:1) | PASS | mirrored K exact, teal on brand |
| 7 | ig-single-cbd2513f Kaspa base camp (4:5) | PASS | exact 4:5; two tiny boot-tag marks (optional paint-out) |
| 8 | yt-posts-971ab5db 01-hook | PASS | spec verbatim, 1 OF 6 once |
| 9 | yt-posts-3a41da51 02-it-took-a-year | PASS | spec verbatim, 2 OF 6 once |
| 10 | yt-posts-ff5b9585 03-the-exceptions | PASS | spec verbatim, 3 OF 6 once |
| 11 | yt-posts-4954de9c 04-degen-vs-insider | **FAIL** | title lines collide: "g" fused into the "i" dot below |
| 12 | yt-posts-3fa2265c 05-known-to-lowball | PASS | spec verbatim, 5 OF 6 once |
| 13 | yt-posts-7621f83f 06-question | PASS | spec verbatim, 6 OF 6 once |

## Batch-level checks

- Sizes: all six X images 1254x1254 (1:1); the IG companion 1122x1402 (exactly 4:5); all six slides 1254x1254.
- Binding: each of the seven generated images shows its own slug subject (no swapped files), and none is a copy
  of its reference image.
- V1 chartreuse drift: not applicable. This batch has no V1 slides; the one carousel is Version 2, code-rendered
  from six specs (plan carousel_versions).
- V2 exemplar match: near-black textured background, teal tracked counter top-left, heavy white condensed title,
  teal accent line, dark rounded box with a teal tracked label and white body. Same layout as the version2
  exemplars. Teal measured 176.9 deg on every slide, inside the exemplar range of 174.5 to 178.9. Anton + Inter
  instead of the old exemplar face is the documented code-v2 look (2026-11-11), not drift.
- Counters: each slide carries its own "N OF 6" exactly once, in sequence 1 to 6; no stray or duplicate counter.
- Spec fidelity: every title, accent, box label and box line was read against the plan; all six match
  word for word, every figure as written ($20.26, 70x, 28 cent, seven / eleven months, $1 billion, three days,
  114x, five weeks, 20x, 353x). No em or en dashes anywhere.
- Edges: no slide text closer than 64 px to any frame edge (text spans x 64 to 1186 of 1254). Nothing clipped
  in any X or IG image.

## Per asset

### 1. x-tweets-af85a493-bull-climbs-past-the-broken-four-part-wheel.png: PASS
Muscular grinning Pixar bull charging up a stone staircase from a dark, misty valley toward a gold sunrise above
the clouds, with the stairs running on out of sight. At the foot of the stairs, half sunk in mud, is a mossy
stone wheel cracked into four wedge pieces. The bull faces up the stairs, away from the wheel. Wheel, stairs and
corners zoomed: no numbers, symbols, lettering or watermark. Horn tips sit about 30 px inside the top edge.
- Non-blocking: the wheel catches warm gold light instead of the cold blue shadow the prompt asked for, so the
  warm-bull / cold-wheel contrast is weaker than written.

### 2. x-tweets-ccf7cf54-funded-climber-at-the-canyon-floor-exchange-doors.png: PASS
Scuffed climber in a purple jacket and purple helmet at the canyon floor, with a huge pack overflowing with gold
bars. Heavy riveted doors stand open in the canyon wall with warm light and a staircase inside, a rope hangs
down the left wall, and the climber has a violet rim light. The Binance mark above the doors, zoomed: all five
elements present (top and bottom chevrons, centre square, two side squares), yellow, no wordmark. It is slightly
skewed by the wall perspective but reads as Binance. The gold bars are plain (scratches only). No Monad logo was
invented, which matches missing_references.
- Non-blocking: a faint, illegible emblem or scuff on the upper left sleeve and a tiny metal tag on one pack
  strap. Neither reads as text at post size.

### 3. x-tweets-9c228652-evaa-beanstalk-after-a-year-of-watering.png: PASS
Dark glass greenhouse at night with a shattered roof. A glowing beanstalk bursts from the centre pot, and a row
of small pots with sprouts sits on a wooden bench. An indigo EVAA coin character at the top of the stalk punches
the sky. A gardener sits on a stool with a plain metal watering can; his eyes are bright green (checked at 4x).
Logo against evaa.png: three stacked white bars, each with the chevron notch at the left third, middle bar
shortest. It matches, and the flat blue square of the reference is not reproduced. Pots, bench and can carry no
labels. The raised fist is about 15 px inside the top edge; boots and stool are fully inside the bottom left.
- Non-blocking: the gardener looks UP at the coin instead of at the waiting sprouts, so the second half of the
  metaphor ("the rest are still being watered") is weaker. The coin stands on the stalk rather than holding on
  with one hand.

### 4. x-tweets-4f7d535e-pengu-climbs-the-podium-past-pepe-toward-shib.png: PASS
A tan-and-cream Shiba Inu lounges on the top block, eyes shut, yawning. Pepe stands one step down, sweating, with
wide nervous eyes on the penguin. The Pudgy Penguins penguin climbs from below with a flipper on Pepe's step and a
determined face. Likeness against pengu.webp: chubby blue-and-white body, white face mask, orange beak and feet,
head tuft. Faithful. All four corners zoomed: no signature, watermark or initials. The arena walls are bare
(arches and blue lights, no signage). The Shiba ear sits about 15 px inside the top edge.
- Non-blocking: the podium has four tiers, not the three-step podium in the prompt. The penguin is one tier below
  Pepe rather than right beside him, and it looks across at Pepe instead of up at the top step. The order (SHIB
  on top, Pepe in the middle, Pengu climbing) still reads at a glance.

### 5. x-tweets-628a11bd-tao-steps-toward-the-subnet-honeycomb.png: PASS
A white TAO coin character with a cool white rim light shades its eyes with a curious grin at the start of a stone
bridge. The bridge leads into a cavern of glowing hexagonal cells in violet, blue and amber, with light trails
running between them. Emblem against bittensor-tao.png: flat top bar with the stem curling right at the foot.
Match. Cells zoomed: lit windows only, no glyphs, signs or numbers.
- Non-blocking: the front boot is already planted on the first bridge stones, while the prompt has the coin
  about to step on with one foot lifted.

### 6. x-tweets-cbd2513f-kaspa-at-base-camp-under-the-hundred-x-mountain.png: PASS
A Kaspa coin character with a pack, a coiled rope and an ice axe stands at a snowy base camp with a tent and a
lantern. Footprints lead toward a colossal mountain whose summit catches the first light. Glyph against
kaspa-logo.png: mirrored K, stem on the right and arms converging from the left. Exact. Glyph hue measures 175.2
deg against 176.0 on the reference: teal, on brand, no green drift.
- Non-blocking: one boot tongue carries a small tan tag with faint marks (about 25 px, illegible). The summit
  shows through the cloud instead of disappearing above it. The tent is cropped by the left edge (scene framing,
  nothing meaningful lost).

### 7. ig-single-cbd2513f-kaspa-at-base-camp-under-the-hundred-x-mountain.png: PASS
Exactly 4:5 (1122x1402). The same scene, recomposed: coin left, tent and lantern right, footprints up the middle
to the mountain. Mirrored K correct, glyph hue 173.8 deg. The backpack clears the left edge.
- Non-blocking: (a) both boot-tongue tags carry white garbled pseudo-lettering, about 27x12 px and 17x10 px at
  source size. It cannot be read at feed size, but it is stray "text" under the no-text rule. (b) The top of the
  K stem butts into the coin character's smile, so up close the logo looks like it starts at the mouth.
- Optional fix, only if Mike wants it spotless: paint the two boot tags out in place with the surrounding
  boot-tongue colour (two patches of about 30 px). No regeneration needed.

### 8. yt-posts-971ab5db-01-hook.png: PASS
"1 OF 6" / "What’s the / next EVAA?" / accent "Ask this first: how long did EVAA take?" / THE RUN box with three
lines, all exactly as specced. Title to accent gap 46 px, no collisions.
- Non-blocking: the accent wraps with "take?" alone on line 2. Cosmetic, inside the 2-line gate.

### 9. yt-posts-3a41da51-02-it-took-a-year.png: PASS
"2 OF 6" / "It took / a year" / "Most of my calls made me wait" / FROM MY CALL TO THE RUN box with four lines, all
exact.
- Non-blocking: the tightest gap in the set. The "y" descender of "year" ends 17 px above the accent line; no
  contact.

### 10. yt-posts-ff5b9585-03-the-exceptions.png: PASS
"3 OF 6" / "The / exceptions" / "Sometimes it runs right at the call" / THE FAST ONES box with three lines, all
exact. The "p" descender clears the accent by 31 px.

### 11. yt-posts-4954de9c-04-degen-vs-insider.png: FAIL
Text matches the spec word for word, but the title is set wrong:
- **Glyph collision.** The descender of the "g" in "Degen" (line 1) is fused into the dot of the first "i" in
  "insider" (line 2). Measured: one connected white shape at x 267 to 362, y 163 to 358, where every other title
  glyph ends between y 313 and 338. The second "i" dot is a separate shape, as it should be. The "p" of "plays"
  ends 3 px above the "d" of "insider". At feed size the two lines read as jammed together.
- **Authored break not honoured.** The spec "Degen plays\nvs insider plays" rendered as three lines: "Degen plays
  / vs insider / plays". The accent also wraps to a lone "plays", so the word "plays" sits stranded twice, one
  above the other (title line 3 and accent line 2).
- **Fix:** re-spec the title so it lands on two lines with no descender in the upper line over a dot or ascender
  in the lower one. For example "Insider vs\ndegen plays" (line 1 has no descenders) or "Two kinds\nof plays"
  (the box already spells out degen and insider). This is a copy change, so it is the drafter's or Mike's call.
  Update the 4954de9c spec in the plan to match. Then re-render this slide only with
  python repurpose/render_carousel_v2.py --spec <that one spec as json> --out schedule-tweets/images/yt/yt-posts-4954de9c-04-degen-vs-insider.png
  The file path stays the same, so the YT post and IG carousel rows need no edit. Re-QA it: open it, and confirm
  no title glyph is taller than about 1.25x the median glyph height. Optional: shorten the accent so it fits on
  one line.

### 12. yt-posts-3fa2265c-05-known-to-lowball.png: PASS
"5 OF 6" / title "I’ve been known\nto lowball" / "I expected a 20x on LAB. It did a 353x" / WHY I WAIT box with
three lines, all exact. The title wrapped to three lines ("known" alone), but lines 1 and 2 have no descenders,
so there is a clean 30 px between title lines and 43 px to the accent. "353x" alone on the second accent line
reads as emphasis.

### 13. yt-posts-7621f83f-06-question.png: PASS
"6 OF 6" / "Could you / wait / a full year?" / "Or do you need the pump right away?" / TELL ME IN THE COMMENTS box
with one line, all exact. The "y" of "you" descends beside "wait", not over it. The "y" of "year?" clears the
accent by 31 px. The accent ends at x 1186, leaving a 68 px right margin, so nothing is clipped.

## Follow-up for the renderer owner (report only, not changed)
In repurpose/render_carousel_v2.py the title CSS uses line-height 1.0 (line 103). The render gates check title
against box, accent wrap length and title against counter, but nothing checks for collisions between title
lines. That is how slide 04 passed the render gate. A collision gate (or more leading for multi-line titles)
would catch this at render time instead of at QA.

## Machine-readable verdict

    {
      "assets": [
        {"path": "C:/Users/mnede/Documents/Claude/social-media/schedule-tweets/images/x/x-tweets-af85a493-bull-climbs-past-the-broken-four-part-wheel.png", "verdict": "PASS", "defects": [], "fix": ""},
        {"path": "C:/Users/mnede/Documents/Claude/social-media/schedule-tweets/images/x/x-tweets-ccf7cf54-funded-climber-at-the-canyon-floor-exchange-doors.png", "verdict": "PASS", "defects": [], "fix": ""},
        {"path": "C:/Users/mnede/Documents/Claude/social-media/schedule-tweets/images/x/x-tweets-9c228652-evaa-beanstalk-after-a-year-of-watering.png", "verdict": "PASS", "defects": [], "fix": ""},
        {"path": "C:/Users/mnede/Documents/Claude/social-media/schedule-tweets/images/x/x-tweets-4f7d535e-pengu-climbs-the-podium-past-pepe-toward-shib.png", "verdict": "PASS", "defects": [], "fix": ""},
        {"path": "C:/Users/mnede/Documents/Claude/social-media/schedule-tweets/images/x/x-tweets-628a11bd-tao-steps-toward-the-subnet-honeycomb.png", "verdict": "PASS", "defects": [], "fix": ""},
        {"path": "C:/Users/mnede/Documents/Claude/social-media/schedule-tweets/images/x/x-tweets-cbd2513f-kaspa-at-base-camp-under-the-hundred-x-mountain.png", "verdict": "PASS", "defects": [], "fix": ""},
        {"path": "C:/Users/mnede/Documents/Claude/social-media/schedule-tweets/images/ig/ig-single-cbd2513f-kaspa-at-base-camp-under-the-hundred-x-mountain.png", "verdict": "PASS", "defects": [], "fix": "optional: paint out the two boot-tongue tags (white pseudo-lettering, about 27x12 and 17x10 px) in place; no regen"},
        {"path": "C:/Users/mnede/Documents/Claude/social-media/schedule-tweets/images/yt/yt-posts-971ab5db-01-hook.png", "verdict": "PASS", "defects": [], "fix": ""},
        {"path": "C:/Users/mnede/Documents/Claude/social-media/schedule-tweets/images/yt/yt-posts-3a41da51-02-it-took-a-year.png", "verdict": "PASS", "defects": [], "fix": ""},
        {"path": "C:/Users/mnede/Documents/Claude/social-media/schedule-tweets/images/yt/yt-posts-ff5b9585-03-the-exceptions.png", "verdict": "PASS", "defects": [], "fix": ""},
        {"path": "C:/Users/mnede/Documents/Claude/social-media/schedule-tweets/images/yt/yt-posts-4954de9c-04-degen-vs-insider.png", "verdict": "FAIL",
         "defects": ["title glyph collision: the g in Degen (line 1) is fused into the dot of the first i in insider (line 2); one connected shape at x 267-362, y 163-358; the p of plays ends 3 px above the d of insider",
                     "authored break not honoured: spec Degen plays / vs insider plays rendered as 3 lines with plays alone on line 3, and the accent also wraps to a lone plays, so plays is stranded twice, stacked"],
         "fix": "re-spec the title to two lines with no descender over a dot or ascender (e.g. Insider vs / degen plays, or Two kinds / of plays), update the 4954de9c spec in the plan, re-render this slide only with render_carousel_v2.py --spec ... --out <same path>, then re-QA"},
        {"path": "C:/Users/mnede/Documents/Claude/social-media/schedule-tweets/images/yt/yt-posts-3fa2265c-05-known-to-lowball.png", "verdict": "PASS", "defects": [], "fix": ""},
        {"path": "C:/Users/mnede/Documents/Claude/social-media/schedule-tweets/images/yt/yt-posts-7621f83f-06-question.png", "verdict": "PASS", "defects": [], "fix": ""}
      ],
      "summary": {"checked": 13, "passed": 12, "failed": 1},
      "must_fix": ["C:/Users/mnede/Documents/Claude/social-media/schedule-tweets/images/yt/yt-posts-4954de9c-04-degen-vs-insider.png"]
    }
