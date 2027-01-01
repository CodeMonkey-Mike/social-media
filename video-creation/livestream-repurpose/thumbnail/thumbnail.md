# thumbnail: livestream thumbnails, composed in code

**What it is:** how a livestream gets its YouTube thumbnail. Mike asks for one after each stream
(first: "Best Time To Buy", 2026-10-23). The thumbnail is COMPOSED IN PYTHON (PIL) from a source
image, never asked of an image model: Higgsfield kept putting the headline over the coin logos no
matter how the prompt was phrased, while code puts every element exactly where it is told and a
change re-runs in seconds.

## Layout

```
thumbnail/
  thumbnail.md              this file
  thumb_kit.py              shared pieces: plates, person cut-out, headline, coin badges, rows layout, export
  blue.png                  Mike's blue style reference (a third-party thumbnail, never shipped as-is)
  plates/ai-live-mike.png   Mike's cut-out for the AI Engineering Simplified streams
  plates/blue.png           that reference with its person + text removed: THE background (make_plate)
  <YYYY-MM-DD>-<slug>/      one folder per stream
    source.png              the starting image, if any (logos lifted from it)
    assets/                 Mike's photo + the cutouts and logos this stream needs
    build.py                the stream's composition (imports thumb_kit)
    thumbnail.jpg           the deliverable
```

A stream's folder is deleted once its thumbnail is published (Mike, 2026-12-15). The `build.py` files the notes
below reuse are in git history: `git show 0a329c0c:video-creation/livestream-repurpose/thumbnail/<folder>/build.py`.
These folders are one-off video work, so the repo's checks (types, Ruff, code limits) skip them.

## The house look (Mike-approved on "Best Time To Buy")

- **Background** `plates/blue.png`, the mottled royal blue of Mike's reference (2026-10-23), with no
  room behind him. A new reference becomes a plate once via `make_plate(example, out)`.
- **Mike** from a SHARP real photo of him (a full-res earlier thumbnail plate is ideal), cut out with
  `cut_person` (isnet-general-use; the human-seg model dragged in a door) and set on the right with
  `place_person(scale, dx)`, measured so his hair clears the headline and the coins (a shoulder going
  off-frame is fine). Never his face from an AI render or a stream frame: they are soft, and
  upscaling them does not fix it. The one exception is a thumbnail where Mike asks for an
  EXAGGERATED or hyperreal version of himself: see "Mike made hyperreal" below.
- **Canvas** 1920x1080. (`clean_left` remains for a one-off that keeps a source's own background.)
- **Headline** top left, ONE idea per line ("Best Time" / "To Buy"), as big as fits (`headline`):
  Impact, smooth gold gradient (top 250,222,120 -> mid 247,205,80 -> bottom 250,180,8, sampled from
  Mike's original), thin near-black outline, soft dark glow and drop shadow. Not Arial Black (too
  wide, Mike rejected it), and the gradient is smooth per line, never a hard two-tone split.
- **Coins** BELOW the headline, never under or behind it, as equal-size round badges
  (`badge`): gradient disc, light ring, white or cut-out icon, drop shadow. Two staggered rows
  (3 + 2, `rows_layout`) when one row leaves empty space; Mike asked for larger coins over a single
  thin row.
- **Arrow** (callout from the headline to one coin, first on "30x" 2026-10-26): `arrow(p0, p1, p2)`,
  a curved white Bezier with a triangular head, dark outline + drop shadow. Put the target coin
  where the curve can reach it clear of the other coins (top row, right end).
- **Export** JPG q94 4:4:4, about 600 KB (YouTube cap 2 MB).

## Icons

- Draw simple marks in code: `icon_text('?')`, `icon_kaspa()` (the flat K: stem right, square-ended
  arms left, as Mike picked from a reference).
- Lift a logo letter off the source with `icon_glyph` (threshold, then upscale; `grow` thickens thin
  strokes).
- Cut a figure out with `cutout` (rembg). It fails when the object matches its background (the
  teal Kaspa coin on a teal backdrop vanished), so draw those instead.
- A logo Mike links from a paid stock site (IconScout etc.) is a reference for the SHAPE only:
  redraw it, never paste the file in.

## Editing an earlier thumbnail (2026-11-04, 11-07, 11-09)

When Mike says "model it after this one" and links a stream's thumbnail, keep that scene and change only what he names.
Fetch it from `https://img.youtube.com/vi/<id>/maxresdefault.jpg` (1280x720) into `<folder>/source.jpg`; there is no
kit layout, the stream's `build.py` does the edit. Reuse the `2026-11-09-my-100x-plays` build (in git history, see above):

- `make_plate`: takes the white headline out (mask = white pixels + a 47 px halo, smooth low-res fill, the sky's own
  grain added); no ghost of the text at 1:1. LaMa is not installed, and this was enough on a smooth sky.
- Swapping a coin's face: `old_coin` gets the coin's silhouette by colour and fits a rotated ellipse to it; `logo_coin`
  builds the new coin to that exact ellipse (face + side swept along the short axis) and clips it to the old silhouette,
  so the dirt in front, the bowl behind and the tilt stay as they were. Shade it toward the ground so it sits in the dirt.
  A logo that comes as a profile picture is square on black: scale it so its farthest point sits inside the face.
- Headline: white Impact, one line if it is one idea (size it to clear Mike's hair, about x 1215 on this scene); a
  second line here runs into the NFT card.

### Swapping what Mike holds (2026-11-15, `peach/build.py`: cocktail glass -> Minute Maid bottle)

- The new object goes BEHIND his fingers: `hands_matte` (GrabCut on a 2x crop, seeded by hand: finger cores = hand, glass
  interior / wall / shirt = not) puts the source's own fingers back on top. Glass glints caught between two fingers are
  taken out of the matte by colour (`GLINTS` boxes).
- `make_plate` takes out the old object and the old headline words with `_fill` (pull-push, never Telea: Telea dragged the
  dark top of the wall down as a band); fingers and the gold lettering are switched off as fill sources.
- `bottle_rgba` cuts a product shot off white row by row as two smooth edge curves (stair-steps, a shop badge and a
  watermark out), makes the empty neck see-through and lights it like the scene. `TAKES` holds size / position / tilt, one
  `take-<n>.jpg` each; Mike picks.
- A rotated headline word is matched to the source first (font, size, angle, baseline: the values sit at the top of the
  file), then only the text and the fill colour change. Fit it by template match on the de-rotated letters, not by a
  brute-force render search (that ran 10 minutes for nothing).

### Re-editing a thumbnail that was itself built here (2026-11-19, the `2026-11-19-token-reveal` build)

- Start from the earlier build's own pieces (its `source.jpg`, `clean-plate.png`, `hands-matte.png`, imported by path),
  never from YouTube's re-compressed copy of the result.
- Recolouring a glowing object (the Kaspa flame): hue-rotate it in HSV, keeping each pixel's S and V, weighted by hue
  (flame cyan in, the wall's royal blue ~212 deg out) and by a soft ellipse around it. Bright cores stay near white.
- A drawn object in his hand (a coin): built at 4x in code (face gradient, raised rim, reeded edge, embossed glyph), put
  behind the same hands matte, with the same finger contact shadows.

### A logo on the drawn coin in his hand (2026-12-01, the `2026-12-01-alt-coins` build: "?" -> the EVAA mark)

- Loads the 11-19 build by path and reuses its plate, flame, coin and finger shadows; only the coin's glyph changes.
- A flat logo from a small profile picture (400 px) is TRACED, not upscaled: `findContours` on an 8x cubic upscale, then
  `approxPolyDP` (1 logo px), redrawn as polygons at 4x. The upscaled bitmap left stair-steps on the slanted edges.
- Squeezed to the face's aspect like the "?", and nudged right (`LOGO_DX`) so his fingertips do not hide the mark's
  telltale part (EVAA: the notched left ends of the bars).

### Swapping a coin for a ready-made 3D coin PNG (2026-11-21, the `2026-11-21-39x-while-everyone-cries` build)

- When Mike hands over a finished coin render (transparent PNG, e.g. his teal Kaspa coin), paste it as is, never rebuilt:
  fill the old coin out of the plate first (its colour mask + a halo, low-res Telea), then set the PNG a touch larger than
  the old coin so none of it shows, and cut it along the old coin's DIRT LINE (its lowest pixel per column where it was
  buried, held flat where its own round edge takes over), shaded toward the ground.
- A logo coin on a coloured logo (white glyph on violet): the face takes the logo's own ground colour as a gradient, and
  the scene's warm tint stays light (1.03 / 1.0 / .96) so the white glyph does not turn cream.
- A headline line ending just over a scene object (the bull's horn tips): switch that area off in the plate mask.

### Old text over DETAIL: take the real pixels from his other thumbnails (2026-11-22, the `2026-11-22-awesome-buys` build)

- A fill (LaMa, Telea, low-res) is only good under text that sat on sky. "Get Ready For Pumps" (lBFMVBWR87o) had its second
  line over the bulls, and the 2026-11-04 LaMa plate turned them into dust clouds: Mike saw it at once ("there should be a
  couple of bulls"). Under old text that covered animals, faces or objects, never ship a fill.
- Mike reuses a background across streams with the headline in a different place each time, so the hidden pixels exist in
  another thumbnail. Find the DONORS: list the channel's streams (`yt-dlp --flat-playlist --print "%(id)s\t%(title)s"
  <channel>/streams`), fetch each `mqdefault.jpg`, rank them by template match on a patch of the scene nothing covers,
  look at the top ones, fetch `maxresdefault.jpg` of the ones that show the hidden part. The bull scene has 9 (3 used here).
- `register`: SIFT on the shared background -> a similarity transform donor -> source (each donor is the same picture at
  0.97 to 0.99x; 95 to 260 inliers). `donor_bad`: what each donor hides itself (its headline + halo, the object in its bowl).
  `make_plate`: under the old text each pixel = the first donor that shows it, its tone pulled onto the source's by the
  smooth difference where both are clean; the LaMa plate only where every donor is covered too (sky). Here 99.9% of the
  bulls' rows came out real.
- Measure the old headline's halo before masking it (darkening vs a donor, by distance from a white letter): 21 px here,
  so the mask is the letters grown by 22.
- The source's own feather stays: green pixels in the bowl, closed over its dark slit, a 2 px soft rim.
- Two short words go on two lines like the source ("Awesome" / "Buys", size 270): on one line they only fit at 190.

### Swapping a coin for a MASCOT, and a donor in a different grade (2026-11-29, the `2026-11-29-39x-2nd-time` build)

- Re-edit of 2026-11-21: loads that `build.py` by path (`importlib`) and reuses its plate, violet logo coin and
  `white_headline` (set `LINE1` / `LINE2` / `L2_SCALE` on the module, then call it).
- The 11-21 plate had only a low-res smear under the old coin (the Kaspa coin hid it all). A narrower object (Pip, the
  Pieverse cat) leaves it showing, so the spot is rebuilt from a DONOR: "THE NEXT 10X" (FjEKAfWxhko) is the same bull scene
  in a GREY grade. Register (SIFT + CLAHE, 701 inliers), then a 2nd-order RGB polynomial fit donor -> source on a clean ring
  around the hole (mean error ~8/255), plus the low-frequency residual carried in by normalised convolution. Real bull leg,
  tail and dirt come out in the red grade.
- A mascot from the project's own site (pieverse.io OG image, a 3D render on navy) is cut by COLOUR, not rembg: rembg left
  dark fringes and a half-transparent tail. Upscale 4x first, fill the holes (eyes, ear insides), un-premultiply the navy.
  To set it in the scene: gamma 1.3 for form, a warm tint, a thin red rim from the top left only (a full rim reads as a
  sticker outline), darker toward the ground, the feet sunk ~18 px behind a ragged dirt line, a contact shadow.
- A long headline: line 2 at full size would cut the bull's right horn tip, so it is set at 0.86 and starts past it.
- A re-used plate can still carry the OLDER headline's drop shadow below where its text was. Hidden under a headline of the
  same height, it shows as a dark band floating under a new line that is shorter or placed differently (Mike: "doesn't
  belong there"). LIFT it rather than fill it (`lift_old_shadow`). Per column, ramp the haze's brightness between a clean
  row above and below. Measure the band tight (it is a row of per-letter blotches) and the anchors wide, then brighten by
  the ratio. Objects inside the band (horn tips) get the same lift; they are only left out of the estimate, read wider there.

### Combining pieces of three earlier builds (2026-12-02, the `2026-12-02-my-next-70x` build)

- Scene + plate from 11-09 ("my 100x plays"), the EVAA logo coin from 11-21 (`logo_coin`, built to the 11-09 green coin's
  ellipse), both loaded by path; nothing re-derived from YouTube copies.
- A coin from a SIBLING thumbnail on the same scene (the textured blue "?" of 11-22) keeps the size and place it has THERE
  (Mike, 2026-12-02: a first take scaled into the old coin's corner was "too small"). Register the sibling onto this scene
  (the 11-22 `register` on the two clean plates: scale 1.028, 264 inliers) and bring the coin over with that transform, cut
  by colour, edge colours pushed out from inside, tone-matched by the smooth difference where both show the same
  background. The foreground dirt differs between thumbnails, so the old coin's spot and the dirt in front of the new
  coin's buried bottom (a band under its lowest pixel per column, faded) come from the sibling too.

### An object over a REGULAR GRID, and a drawn glowing object (2026-12-08, `2026-12-08-quantum-chips/build.py`)

- Re-edit of Xb4Z_nsSXMY (built before this folder): the flying Tesla over the calendar -> a glowing blue chip with
  electricity, "NOVEMBER" -> "JANUARY".
- Under the car was a calendar, not sky: rebuild whole CELLS from clean cells of the same column (grid lines measured),
  the donor's day number erased, tone set by a PAPER MAP (normalised convolution of the clean light pixels, coarse to fine,
  each scale blended in by its support; a global polynomial left the cells by Mike's red rim light grey, a hard scale switch
  drew the car's outline). Day numbers redrawn in Bahnschrift Bold (the calendar's DIN face). Keep the car's silver edge out
  of the paper samples (31 px band) and Mike's hair out of the donors.
- A month swap: fill the word row by row, set the new word right-aligned to the old one so the gap to "202" and his hair
  over the last digit stay as they were; width per cap height matched to the old word.
- The chip and bolts are drawn in code (additive glow, branching midpoint-displacement bolts, haze + cyan + white core).
  Keep bolts off the headline and other text ("CRASH!"); Mike is put back on top from his rembg mask.

### Mike made hyperreal: a ChatGPT edit of only him (2026-12-12, `2026-12-12-mic-hell/build.py`)

Use this when Mike asks to look exaggerated: fiercer, angrier, sweating, a different shirt, more vivid skin.
Mike approved the result ("This one actually looks very good").
- **What failed first.** A code-only grade of the stream frame (`look.py`, kept for comparison) failed on every count:
  - the sweat looked like "balls of pearls" and the drips looked like scratches
  - the clarity made the skin crunchy
  - a recoloured shirt leaked green onto his neck and hands
  - fixing the cheek's colour cast left a blocky patch
  - his rim light read as an outline behind his hair
- **What worked.** A ChatGPT image edit of only him, through the `chatgpt-image` plugin's `generate_asset.py`:
  - Pass the best frame as `--reference-image`, with `--purpose thumbnail-edit`.
  - Hold the `chatgpt` stage lock (`video-creation/shorts/_tooling/stage_lock.py acquire|release chatgpt`).
  - The prompt is `ai-prompt.txt`.
  - Everything else stays in code: the layout, headline, icons and background.
- **The prompt says:**
  - 16:9, same framing, pose and camera angle
  - keep his exact face, identity, curly hair, the gap in his teeth and his expression
  - the changes, numbered: hyperreal detail and stronger anger (veins, frown lines); flushed red skin with the webcam's
    teal cast removed; photographic sweat sheen and trickles, "not cartoon droplets"; the new shirt; keep the mic and
    his fists
  - a **plain flat grey background**, so `cut_person` gives a clean edge with no halo
- **Write the prompt on ONE line.** With line breaks, the composer only took the first 200-300 characters and nothing
  was sent.
- **Place the take with its own scale, dx and dy** (`AI_PLACE`). The edit comes back at a different size (1672x941).
  Lower it until his arm runs off the bottom edge with no hard diagonal cut.
- **Check the likeness before handing it over.** The model can age or roughen his skin. Tell Mike to judge whether it
  still looks like him.

## The AI Engineering Simplified livestream look (Mike, 2027-01-01)

That channel's streams have their own look, apart from its other playlists (blue with yellow blocks, navy for Python,
black and green for LangGraph). Everything above is the crypto channel's. First stream: "100 PRs a week",
`2027-01-01-100-prs-a-week/build.py`.

- **What repeats every stream:** the orange background with print dots, one giant white leaning word BEHIND Mike
  (Montserrat Italic 900), the rest of the hook in black under it, the "LIVESTREAM" tag top left.
- **What changes:** only `WORD`, `SUB` and `WORD_WIDTH` at the top of `build.py`. Copy the file into the new stream's
  folder (from git history if the first folder is gone: `git log --all -- "*100-prs-a-week/build.py"`).
- **The word is 3 or 4 characters.** At `WORD_WIDTH` 1400 his head covers half the last one: fine for a 0 or an X, but
  "RAG" read as "RAC". Use 1240 when the last letter needs its right side (G, S, R).
- **Mike** is `plates/ai-live-mike.png`: his own pixels from the kitchen video's thumbnail (youtu.be/1QIBQBsBlIQ), hair
  cleaned, the shoulder its old text block covered painted back, already in position. On the machine, not in git;
  how it was made: `cut_mike.py`, then `mike()` and `clean_hair()` in `takes.py` (which also holds the looks he passed on).
- **Why orange:** he turned down purple (GitHub's merge colour) because a series colour can't depend on one stream's
  topic, and blue sits too close to the channel's other videos.

## Steps

1. New folder `thumbnail/<date>-<slug>/`; the photo of Mike to use goes in `assets/` (copy it in:
   project folders are deleted after publish).
2. Copy the latest stream's `build.py` in as the template; change the photo, its `scale`/`dx`, the
   coins, the headline lines.
3. `python build.py`, then OPEN `thumbnail.jpg` and check: every word spelled right, nothing
   overlapping, no ghost of the old text at the feather, icons readable at 640x360.
4. Give Mike the path. He uploads it himself; nothing is queued.
