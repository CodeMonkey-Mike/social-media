# effects-library: an effect is motion + sound + graphics, grabbed as ONE unit, from a THEME

_Canonical, track-agnostic. Siblings: `../sfx-library/sfx-library.md` (owns the SOUND files), `../music-sourcing/SKILL.md`
(music), `../../assets/transitions/README.md` (transitions fire AT a cut; effects live OVER sustained footage). Mike,
2026-10-25: "I started to copy things from this video and put it into a library in the sfx folder but now I realize that
they are just effects, regardless of sound or not."_

## 1. The model

- **An EFFECT = a DEVICE.** One motion recipe + the sound(s) that fire with it (with the sound-to-motion offset) + the
  graphics it needs (a texture, an icon, a button animation). It is picked and placed as ONE thing: never the motion
  silent, never the sound on a static card, one sound per event, never two stacked. (Exception by source: a device its
  source fired SILENT, as most of `halloween-2022`, stays silent unless the screenplay pairs a catalog sound with it.)
- **Devices belong to a THEME.** A theme is the set of devices, palette, textures, graphics and sounds that make one
  look (first theme: `kinetic-text-2023`, Mike's 2023 "Growth Marketer vs Growth Hacker" video; second: `halloween-2022`,
  his 2022 "Bear Markets" video; third: `elegant-promo-2022`, the "Elegant Promo" AE montage in his 2022 "European Energy
  Crisis" video). **A video picks ONE theme and declares which of its devices it uses; a longer video may
  pick a theme per CHAPTER.** Flourishes inside a theme (the icons, the scatter words) are a per-video decision written in
  the screenplay, never sprinkled across every video by default.
- **Which theme:** `kinetic-text-2023` for a bright head-to-head / straight-to-the-point explainer; **`halloween-2022` for
  a horror / Halloween register** (a scary, high-stakes explainer); **`elegant-promo-2022` for a serious news-promo run of
  2 to 4 dated or labelled fact cards** over photos or footage (cool and measured, never loud); **`board-camera-2026`
  ("Board camera") for an animation-first explainer of how a system works**: one world of separate objects and one camera
  that never cuts, a whole passage at a time (its rules are `../../longform-edited/skills/board-camera/board-camera.md`,
  the theme row only catalogs the moves and plays the examples); **`electricity-2026` ("Electricity") for a serious
  "here is what actually happened" chapter told through documents**: a lightning hit on each big moment, a slow shake
  under each document, one droning bed; **`explainer-2026` ("Explainer") for a short walk-through, 1 to 2 minutes, of
  how to USE a piece of software or a web page**: the real page on one calm board, a large pointer that clicks and
  types, a chart and a calendar only where his words need a price or a date; **`documentary-2026` ("Documentary")
  for a true story about people, a company or a fight, told in scenes by a narrator who is never on screen**: cut-outs with
  real depth, one slow camera, one colour per side, one huge number on one huge hit; **`bright-bands-2026` ("Bright bands")
  for the part of such a story that explains how something works**: bright layers of paper, thick buttons, one thing that travels; **`robot-lab-2026` ("Robot lab") is only a
  BACKGROUND**, the lab behind him or his face in a circle, and sits under any other theme. One theme per video or per chapter, never
  two themes mixed inside one chapter (the one exception: bright bands inside a documentary chapter, through its paper tear). Each theme row's `rule` says how it is used whole.
- **The catalog of record is `video-creation/assets/effects/library.json`**: `devices` (keyed by id, the motion numbers at
  1920x1080, the sound ids and offsets, the asset paths, the source-video cues) + `themes` (keyed by id: source, look,
  cue sheet, textures, graphics, the device list, the rule for when to pick it). Theme files live beside it:
  `assets/effects/themes/<theme>/CUE-SHEET.md` (the time-ordered map of the source video), `textures/`, `graphics/`.
- **A theme may name its MUSIC** (Mike, 2026-12-20, on the kitchen video: "your choice of music for this type of video is
  awesome. maybe we should add them to the same effects page for this style"): `music: {rule, source_plan, tracks: [{id,
  bed, role, play_from_sec, seat, why}]}` on the theme row. `id` is a row of the MUSIC catalog
  (`assets/music/library.json`): the file stays there, as a sound stays in the SFX catalog. `rule` says what kind of bed
  carries the look and how it is seated; each track says what it did in the source video. The browse page plays every bed
  from the catalog's own file, started where the video used it; `effects_catalog.py check` fails on an id the music catalog
  does not hold. It is a record of what worked, not a licence to repeat: the usage ledger
  (`../usage-ledger/usage-ledger.md`) still asks a new video not to reuse the tracks of the video before it.
  **`music.options`** (Mike, 2026-12-20: "a few other music files that are similar to the ones you chose ... similar in
  style, such as mellow") are beds the source video did NOT use, offered beside the six: `{id, like, why}` plus an
  optional `caution`, `file` (another file of the same track in the catalog, such as its instrumental cut) and
  `play_from_sec`. `like` names the bed of the theme it sits closest to. They get their own card on the browse page,
  "Other beds that fit", so Mike can listen before one is used. They are picked on FIT alone, from the catalog's words and
  measurements, never by ear, and whether another video used a track is not a reason to leave it out (Mike: "just find
  what sounds good"). The check fails on a `like` that is not one of the theme's own beds and on a `file` the music
  catalog does not list for that track.
- **Sounds stay in the SFX catalog** (`assets/sfx/<set>/library.json`, every file a row, `sfx_catalog.py check`). A device
  names its sounds by catalog id; the edit plan's `[WHOOSH]` / `[ACCENT]` rows name the same id. The 2023 set is
  `assets/sfx/kinetic-text/`, the 2022 set `assets/sfx/halloween-2022/`, each row carrying `device`.
- **A theme may keep LOOKS on record** (Mike, 2027-01-01, on four looks drawn for one board: "put them on record in the gallery of
  the board camera effect in our assets, just so we can reference them in case I want to do that look in the future"). A device
  is a move; a look is the paint: the wall, the materials, the colours, the character. `looks: [{id, label, folder, what,
  pick_it_for, watch_out, used_in, pictures: [{file, shows}]}]` on the theme row, drawn first on the browse page. The folder is
  `themes/<theme>/looks/<id>/`: `look.md`, each picture's `.html` source with its CSS and JS (tracked), and the `.png` pictures
  (git-ignored; lost = open the `.html` at 1920x1080 and shoot it). Code: `scripts/effects_looks.py`; `check` fails on a missing
  file. First set, on `board-camera-2026`: `city-at-night`, `explorers-table`, `blueprint`, `subway-map`.
- **Motion engines are shared Remotion code** in `C:/Users/mnede/Documents/Claude/remotion/src/effects/<theme>/` (one component per device,
  parametric, imported by the comp; `lint_comp_imports.py` whitelists `./effects/*`). A device row names its `engine`
  file once one exists; until then the comp-builder builds the device in the project's own file to the row's numbers
  (never copied from another project's comp, memory `feedback_no_remotion_comp_references`).
- **Placement rules are per track.** longform-edited: `video-creation/longform-edited/skills/overlays/overlays.md` section 2
  (layer order, captions OFF under a pop, overlay vs transition, how a `[SHOW]` device line becomes `[KT-*]` rows in
  the EDIT-PLAN and a `## KINETIC TEXT` CUE-SHEET section; `[HW-*]` rows for halloween-2022). Shorts reuse the same
  devices through their own comp.

## 2. The tools

```
python video-creation/skills/effects-library/scripts/effects_gallery.py [--force] [--theme <id>]   # the BROWSE dashboard (Mike, 2026-10-31):
                                                                                   # assets/effects/browse/gallery.html -> one card per theme
                                                                                   # (by its `label`: Energetic, Halloween horror) ->
                                                                                   # browse/<label>/gallery.html = one card per device and
                                                                                   # per sub-variant, each with PLAY buttons: the engine's
                                                                                   # demo render (approved) AND the source-video excerpt at
                                                                                   # its `browse_cues`, both with sound; excerpts are cut
                                                                                   # once from the theme's `sources` videos (gitignored
                                                                                   # mp4s, tracked html), mirrors assets/transitions/browse/;
                                                                                   # a theme with `music` gets a last card, "Music for this
                                                                                   # look": each bed an audio player on the catalog's file
python video-creation/skills/effects-library/scripts/effects_catalog.py check      # EFFECTS-CATALOG PASS|FAIL: every device's
                                                                                   # sound ids exist in the SFX index, every asset
                                                                                   # path and engine file exists, every device has
                                                                                   # exactly one theme, every music id a theme names
                                                                                   # is in the music catalog; PENDING rows are WARNs; a
                                                                                   # `house_rule_conflict` row is DOCUMENTATION ONLY
                                                                                   # (WARN, and FAIL if it names an engine)
python video-creation/skills/effects-library/scripts/effects_catalog.py report [--theme <id>] [--grep <text>]   # the picker's view
python video-creation/skills/effects-library/scripts/effects_catalog.py engines    # which devices have a shared engine
```

Run `check` after editing the library, adding a sound a device names, moving a texture, or landing an engine; run the gallery after
adding a device, a `browse_cues` window or a demo render (it skips excerpts already cut; `--force` re-cuts them).

- **A theme has a `label`** = the name Mike thinks of the look by ("Energetic" = `kinetic-text-2023`, "Halloween horror" =
  `halloween-2022`); the id is the stable key every engine, doc and screenplay names, the label is what the dashboard, the reports and
  new screenplays say. A theme's `sources` are its source videos keyed by a short name (`main`, `skills`, `hw`) with the video path, the
  duration and the project; a device's `browse_cues` are `[{src, t0, t1, label}]` windows of those videos = what the dashboard plays
  as "source". A theme can have MORE THAN ONE source video (Energetic has 004, 005 and 007): the later source adds devices and variants to
  the same theme, it never starts a second theme (Mike, 2026-10-31: "it's all the same theme").

## 3. Picking (the screenplay step)

1. Pick the THEME for the video (or per chapter): `report --theme <id>` reads the rule and the device list.
2. For each line that carries a label, a verdict, a list, a headline word or the close, pick the DEVICE by its
   `trigger` (what the text does), then its SOUND by meaning from the device row (neutral / negative / money /
   positive / impact). Write it on the 🎬 `[SHOW]` line: device id + sound id.
3. Keep the theme's MOTION and SOUND pairing exactly; colours and typeface are the house look (house display font,
   the chapter accent) unless the video is a deliberate remake of the source look. `halloween-2022` IS such a look: its
   fonts and colours (Showcard Gothic #27FF14, Lato-Heavy, Montserrat Black #E60003, the blood plates) stay. A device that
   was silent in its source stays silent unless the [SHOW] line pairs a catalog sound (written there, by id).
4. The edit-plan author places every named device at the spoken word's onset (overlays.md section 2); an unplaced
   device is an orphan, exactly like an unplaced asset.
5. **An After Effects template device is OPTIONAL and never blocks a run (Mike, 2026-11-10, AI vs ML: "if there is any issue
   with using that effect, I don't want that to become a blocker. The effect is not worth it").** This covers `kt-wave-wall`,
   `kt-text-wall`, `kt-boxed-words`, `kt-emoji-pop`, `hw-subscribe-like-bell` and any later device whose `build` says render the
   template. Builders render with headless `aerender` only. Never open the After Effects app (`AfterFX.exe` / `AfterFX.com -r`,
   which pops the UI on Mike's screen), and never iterate on a template. If the one headless render fails or the template
   misbehaves, drop the device and use the COVER-PLAN `bench` for that beat, say so in the builder's report, and move on.
   Put a rendered template clip under `assets/kt-renders/`, not in a reconciled asset folder (an mp4 in `card-slides/` is
   an orphan for `verify_assets`).

## 4. Adding a device or a theme

1. A NEW DEVICE from a source video: read its keyframes from the source PROJECT (never eyeball a render for numbers),
   convert to 1920x1080 and seconds, write the row (`name` · `trigger` · `motion {sub-steps}` · `text_look_<source>` ·
   `assets {}` · `sound [{id, when}]` or `sound_by_meaning` · `reference_cues_main_sequence` · `used_in`), add its id to
   the theme's `devices`, add any new sound to the SFX catalog FIRST (`sfx_catalog.py build && check`), drop its
   textures / graphics under the theme folder, `effects_catalog.py check`.
2. A NEW THEME: `themes/<id>/` with `CUE-SHEET.md` (the time-ordered sound -> visual map of the source), `textures/`,
   `graphics/`; a `themes` row (source, look, cue_sheet, textures, graphics, devices, rule); its sound set as its own
   folder under `assets/sfx/` (`sfx-library.md` section 3).
3. A NEW ENGINE: `remotion/src/effects/<theme>/<Device>.tsx`, parametric (every number from the row is a prop with the
   row's value as default), plus a row in the theme's demo comp; set `engine` on the device row; `check` must PASS.

## 5h. State (2026-12-27)

- **NEW THEME `bright-bands-2026` (label "Bright bands"), captured 2026-12-28** from the 18 s test for the Robinhood documentary's
  chapter "Free", the day Mike approved it ("I like what you did"). It is the documentary's SECOND look, for the part that
  explains how something works; Mike wants a long documentary to trade looks from chapter to chapter. **7 devices, 1 music
  bed, 10 excerpts.** Engine: `bands.tsx` in `src/effects/documentary/` of the Remotion repo; three devices are drawn in
  `bandsDemo.tsx`, to copy. Files: `themes/bright-bands-2026/CUE-SHEET.md` and `_source/robinhood-free/` (git-ignored).
- **NEW THEME `documentary-2026` (label "Documentary"), captured 2026-12-27** from the 27 s style test for the Robinhood
  documentary, on the day Mike approved it ("I think it's amazing"). The style was measured from MagnatesMedia's PayPal
  documentary, which he named as the reference. **10 devices, 1 music bed + 5 options, 12 excerpts.**
  - The base: `dc-depth-stage` (every shot) and `dc-type-in-the-scene`. The ways from one shot to the next:
    `dc-sink-through-the-floor`, `dc-into-the-light`, `dc-colour-turn`, `dc-through-the-zero`. The set pieces:
    `dc-screen-wakes-up`, `dc-who-stands-between`, `dc-number-hit`, `dc-clock-runs`.
  - **Music: `tesseract`** (Cody Martin), the exact track Mike had in mind. The scene is timed backwards from its hit.
  - Engine: `src/effects/documentary/` in the Remotion repo (`DepthStage.tsx`, `parts.tsx`; `demo.tsx` is the whole test
    scene). Two devices (`dc-screen-wakes-up`, `dc-clock-runs`) have no engine: their parts are drawn in the demo, to copy.
  - Files: `themes/documentary-2026/CUE-SHEET.md` and `_source/robinhood-511/` (git-ignored: the clip, the layers, the recipe).
    Browse page: `browse/documentary/gallery.html`.
  - Not known yet: how loud the music sits under a voice (the test had none), and how real photos and footage are treated
    (it had none, and the reference is full of them). Both come from the first full video.

## 5g. State (2026-12-27)

- **NEW THEME `robot-lab-2026` (label "Robot lab"), captured 2026-12-27.** Mike: "I seem to be asking for that background a
  lot. Maybe we should add it to an effect", and the circle "just so we can save that on record". It is a BACKGROUND, so it
  sits under any other theme. **3 devices, 3 lights of one picture, no sound, no engine.**
  - `rl-lab-behind-him` (full screen), `rl-lab-in-the-panel` (the webcam corner of a screen share), `rl-face-circle` (his
    face in a round window over a chart).
  - "Bluish" = `lab-amber-blue.png`, the light Mike asks for.
  - Files: `themes/robot-lab-2026/CUE-SHEET.md`, the pictures in `graphics/`, the examples and the recipe zip in `_source/`
    (both git-ignored). Browse page: `browse/robot-lab/gallery.html`.
  - Not done: the scripts are still two projects' own, kept in the zip, not one shared tool.

## 5f. State (2026-12-26)

- **NEW THEME `explainer-2026` (label "Explainer", Mike's word), captured 2026-12-26** from the `trade-assister` video
  (crypto channel, a scripted standard presentation video, 2:06) on the day it was delivered. Mike: "can you add a new
  effect sections here ... called explainer. It would show and describe examples from this video." What it is: the REAL
  page of a piece of software on one calm board, with a large pointer that clicks and types. What the library holds for
  it: **16 devices** and **37 source excerpts**. No music and no sound: the video has neither.
  - On the page (9): `ex-real-page` (the site's own HTML and CSS in saved states, never redrawn), `ex-pointer-click`
    (a pointer 3 times normal size, a dip and a ring on each click), `ex-window-opens` (the window grows out of the
    click and fades where it stands), `ex-type-in` (a key on each syllable of the number), `ex-paste-in` (a copied
    value lands whole), `ex-row-lands` (a new row is laid on, the oldest lifts off), `ex-blue-frame` (ONE frame that
    glides to what he names), `ex-number-runs` (the price runs and the gap lands on its word), `ex-value-steps` (a cell
    shows again each value it had).
  - Beside the page (5): `ex-price-line` (the coin's real daily prices, drawn as he tells it), `ex-trade-dot` (red for
    a sell, green for a buy), `ex-calendar-page` (a date lands part by part), `ex-dot-and-row` (the chart beside the
    table, each trade landing in both at once), `ex-coin-tag` (a count the page does not show, hung on its edge).
  - The camera (2): `ex-calm-camera`, the ONE device with an engine, the board camera's `src/board/camera.tsx` at a
    calm pace (33 keys in 126.3 s, a move 0.85 to 2.05 s long, a rest while he types), and `ex-last-view` (the slow
    pull back and the small closing line).
  - Every number on the rows is READ from the video's own cue and part files, or measured on its render with
    `motion_read.py`: 36 moves, 28 zooms, no cut, a move every 3.51 s, longest rest 8.33 s. The gate passed.
  - It shares its camera and its order of work with `board-camera-2026`
    (`video-creation/longform-edited/skills/board-camera/board-camera.md`), but it is a theme of its own: calm where
    that one is quick, a real page where that one draws its parts, clicks and keys where that one has stamps and routes.
  - Files: `themes/explainer-2026/CUE-SHEET.md` (the video's camera plan, 51 rows, and which rows show which device)
    and `themes/explainer-2026/_source/trade-assister/trade-assister-FINAL-v1.mp4` (the finished video, git-ignored,
    the only copy once the project folder is deleted). Browse page: `browse/explainer/gallery.html`.
  - Not done: Mike had not ruled on FINAL-v1 when the examples were cut (re-cut with `--theme explainer-2026 --force`
    if a later version replaces it). The page capture tools and the page, window and pointer parts are still the
    trade-assister project's own files, not shared kit.

## 5e. State (2026-12-23)

- **NEW THEME `electricity-2026` (label "Electricity", Mike's word), captured 2026-12-23** when the quantum video was
  delivered (Mike: "we need to create the effects section in the effects library for the electricity theme that we have in
  that chapter"). What it is: lightning on the big moments of a chapter of documents, a slow shake under every document,
  one droning bed. What the library holds for it: **4 devices**, **8 lightning clips**, **7 zaps**, **15 source excerpts**,
  **4 demo clips** and **1 music bed**.
  - `el-lightning-hit`: a frame-filling bolt on a big moment with the cut under it (clips 06, 02, 08, 01; four in the
    quantum chapter). `el-lightning-shape`: a shaped bolt round the thing he shows (clips 03, 05, 07; the 046 video only).
    `el-document-shake`: the transitions rows `motion-shake-3d-1x / 2x / 4x` under a held document, run forward and back,
    with a slow push-in. `el-source-shakes`: DOCUMENTATION ONLY, the 046 video's tremble and hard shake, which Mike ruled
    out for a document ("a little bit too rapid to be showing a receipt").
  - Two sources: Mike's CodeMonkey 046 "best used car to buy" (the Lights Out passage, read from its Premiere project)
    and chapter 6 of the quantum video (read from its composition and edit plan). Both passages are copied into
    `themes/electricity-2026/_source/` (git-ignored), with his seven After Effects templates.
  - Sounds: the new set `assets/sfx/lightning/` (the zap inside each template). A zap starts on its clip's first frame
    and never sits on a word: its crack goes in a gap between two words, and a tail that would ring over the next word is
    cut short with a 0.30 s fade-out.
  - Music: `lights-out`, 18.8 dB under the voice, one level for the whole chapter.
  - The four demo clips (`_demo/el-*.mp4`) are cut from the sample Mike approved on 2026-12-22 ("The new example file is
    great. All three of them work"). NO SHARED ENGINE yet: the quantum video drew the lightning and the shake in its own
    files. A render never reads a clip from the shared assets folder: copy the clips a video uses into its own assets.
  - Files: `themes/electricity-2026/CUE-SHEET.md` (both time maps, what Mike said, how the clips were rendered from his
    templates). Browse page: `browse/electricity/gallery.html`. The longform-edited doc knows the same look by its bed, as
    the `lights-out` chapter theme.

## 5d. State (2026-12-20)

- **NEW THEME `board-camera-2026` (label "Board camera", Mike's to rename), captured 2026-12-20 from the `kitchen` video
  (AI Engineering Simplified, 12:27).** What it is: one world of separate objects and one camera that never cuts. What the
  library holds for it: **10 devices**, **21 source excerpts** and **6 music beds**.
  - Seven devices are camera moves, all ONE shared engine, `src/board/camera.tsx` in the Remotion repo (written
    `../board/camera.tsx` on the rows, because the check looks from `src/effects/`): `bc-push-in` (and its variant `dive`),
    `bc-pull-back-aside`, `bc-into-the-picture`, `bc-fast-travel`, `bc-big-pull-back`, `bc-follow`, and the modifier
    `bc-rest-drift`. Three are what happens ON the wall and have no shared engine (each video draws its own parts):
    `bc-arrive-on-word`, `bc-marks` (stamp, ring, highlighter, pen line), `bc-process-runs`.
  - Every number on the rows is READ from the kitchen composition's camera keys (153 of them over seven worlds; a move
    lasts 0.34 to 1.7 s, 0.56 s at the median) or measured on the finished file with `motion_read.py`.
  - All but one device were SILENT in the source. `bc-big-pull-back` carries the catalog whoosh `cinematic-whoosh-06`.
  - It is the first theme with `music` (section 1): the six beds of the kitchen's MUSIC-PLAN, seated about 23 dB under the
    voice, and ten `options` beside them (the catalog's closest mellow fits, one or more for each of the six).
  - Files: `themes/board-camera-2026/CUE-SHEET.md` (the kitchen's camera plan, every beat of the seven worlds) and
    `themes/board-camera-2026/_source/kitchen/kitchen-FINAL.mp4` (the finished video, git-ignored, the ONLY copy once
    the project folder is deleted). Browse page: `browse/board-camera/gallery.html`.
  - **The Charts group (2026-12-28, Mike):** 5 devices `bc-chart-*` from `strange-bitcoin`, under their own heading on the page (a
    device's `group` field). Rules: "Charts on a board" in the skill below.
  - The RULES of the look are not in this library: `video-creation/longform-edited/skills/board-camera/board-camera.md`
    (the look approved as parts, the camera plan in words, the motion test before the build, the gate). Not done: the two
    looks' stylesheets (order tickets, night kitchen) still live in the kitchen project's Remotion files and are not
    shared kit. A world is built by the `board-builder` agent (`.claude/agents/longform-edited/board-builder.md`) on
    the shared kit `src/board/` (the camera, the maths, the review composition, a demo world).

## 5. State (2026-11-09)

- **NEW THEME `elegant-promo-2022` (label "Elegant promo", Mike's to rename) captured 2026-11-09: the "Elegant Promo" After Effects
  montage (a Motion Array template, 3 of its 12 scene slots) in Mike's CodeMonkey 043 "European Energy Crisis in 2022 Explained" at
  1:07.200-1:27.020, ONE clip on V4 of `energy-crisis-final.prproj`. FIVE devices, NO ENGINE YET (the comp-builder builds them to the
  row): `ep-elegant-promo` (the composite: one picture per 7.007 s slot, slow push-in, white accents) and its parts `ep-iris-open` (a
  pinpoint circle opens the first picture out of a navy field), `ep-circle-burst` (six staggered circles carry the next picture in: the
  scene change), `ep-disc-sweep` (two translucent magenta discs scale in from beyond a corner or the top edge) and `ep-label-title`
  (teal-to-blue bar wipe, Roboto Black title tracking in, Roboto Regular caps sub-line). As for halloween-2022's templates, the AE
  keyframes live in the binary .aep, so every motion number was MEASURED on the clean render (`_source/render/Main-avi-crf6.mp4`:
  radial profiles, circle fits, colour masks, feature tracking) at the template's own pace; the Premiere placement (scale 201 percent,
  speed 118.96 percent, no transitions) and the bed level were read from the .prproj; text, fonts and the 8 Control colours from the
  .aep strings (Mike kept the template palette: magenta #C3264B, plum #1C0924, teal #38C1A9, blue #135FB5, navy field #04090F as
  rendered). Two facts the brief had wrong: the clip is rate-stretched, so the whole 23.657 s render plays (only its last 0.079 s is
  unused), and the 4K excerpt starts at main 57.057, not 58.0. SILENT in its source (no SFX in the window; `_source/sfx/` is reference
  only, nothing added to the SFX catalog); the 043 bed is `leatherface` (intro cut) at 0 dB clip level, ~7 dB under the voice. Time map
  `themes/elegant-promo-2022/CUE-SHEET.md`; sources `themes/elegant-promo-2022/_source/` (copied from the E: drive, now unplugged: the
  only local copies, gitignored); browse page `browse/elegant-promo/gallery.html` (14 source excerpts). Pick it for a serious
  news-promo run of 2 to 4 dated or labelled fact cards; first use planned: a serious, slow-paced AI-jobs video on the crypto channel.

## 5c. State (2026-11-09)

- **THIRD source of `kinetic-text-2023` ("Energetic") captured 2026-11-09: Mike's 2023 "How to choose between Growth Marketing and Growth
  Hacking" (GrowthMarketingMike 005, 1:09), decoded from `Delivery/Copied_choose revision/choose revision.prproj` (8 video + 6 audio tracks,
  16 nested sequences; the named Transform presets carry their own keyframes, all read). ELEVEN new devices, NO ENGINE YET (the
  comp-builder builds them to the row): `kt-versus-stack` (A / VS / B dropping in over the face under a dark-teal matte, whoosh-4 each),
  `kt-spin-cut` (the 0:27 "vortex": a full 360 in 5 to 8 frames, mirror-tiled, shutter 260), `kt-wave-wall` (the Scene_22 MOGRT, two phrases
  in alternating outlined / green rows: RENDER the template like `kt-text-wall`), `kt-meme-inset`, `kt-emoji-pop` (Smiles.aegraphic),
  `kt-boxed-words` (the Scene_11 MOGRT: CAN / SHOULD), `kt-camera-wobble` (a modifier: the 13-key 8.6 s drift every held card floats on),
  `kt-snap-zoom` (face jump cuts 100 <-> 120 / 130 in 2 frames), `kt-shake-cut`, `kt-grid-zoom-in` (the open) and `kt-topic-backdrop`
  (DOCUMENTATION ONLY: it keys the face). SIX variants: `kt-statement-over-broll.paper`, `kt-lower-third-band.verdict_pop`,
  `kt-side-panel.snap_reframe`, `kt-whip-cut.offset_pan`, `kt-caption-highlight.payoff_120`, `kt-icon-pop.cutout_sticker`. ONE new sound:
  `punch-2-2023` ("Punch 2.mp3", shared by 004 and 005; the catalog had logged it as a byte-twin of Punch 1 because the sizes match,
  but it is a different, louder hit, so 004's TECHNICAL SKILLS pop now names it too); every other 005 sound byte-matches the catalog. The bed
  was `concrete-mazes` at -15 -> -23 dB. "The aqua background" Mike asked about is the
  turquoise suede already in `textures/` (the 004 file): in a house video it backs the cards, panels and the versus stack, never a keyed face.
  Time map: the third section of `themes/kinetic-text-2023/CUE-SHEET.md`. The three template / texture files (the glitch-noise texture, Scene_11's .aep, the Smiles
  pack) were copied from D: once it was back, and the browse page carries the 005 excerpts. First video to pick from it: `longform-edited/media/AI vs ML` (AI Engineering channel).

## 5b. State (2026-10-31)

- **Second source of `kinetic-text-2023` ("Energetic") captured 2026-10-31: Mike's 2023 "Skills of a Growth Engineer" (GrowthMarketingMike
  007, 1:13), decoded from `Delivery2/Skills GM_1_1.prproj` (9 video + 5 audio tracks, 13 nested sequences; the AE templates measured on
  the render as the halloween ones were). SEVEN new devices, all keyframe-read, NO ENGINE YET (the comp-builder builds them to the row):
  `kt-caption-highlight` (the running caption line, hard cuts, lime key word, `open_stretch` on the first), `kt-typewriter-card` (paper
  card, lines wiped in left to right under `typing`, the key phrase pops blue on cash-register), `kt-stacked-list-over-broll` (headline +
  sub-line + skew-pop items on fast-reverse-5), `kt-statement-over-broll` (5 hovering lines over a 55 percent white matte),
  `kt-text-wall` (the Monument Extended MOGRT + the red punch word), `kt-keyword-sparkle` (a cartoon star burst on a caption word, ting),
  `kt-push-slide` (the 3-frame push cut, bucket 3). FOUR variants on existing rows: `kt-keyword-pop.chip` (a boxed label rising from
  below on cartoon-accent), `kt-headline-over-broll.zoom_drop` (250 -> 100 in 3 frames), `kt-icon-pop.image_sticker` (a picture on the
  chest / an animated sticker; the Wikimedia brain GIF is CC BY-SA, attribution required), `kt-subscribe-close.bar` (the keyed like /
  SUBSCRIBE / bell bar with its own click track + `mouse-click` on the playlist line). New theme assets: `textures/chevron-gray.webp`,
  `graphics/subscribe-bar-fill|key.mp4`, `graphics/thinking-brain-sticker.gif`, `graphics/_source/` (the AE templates, reference only).
  New sounds in `assets/sfx/kinetic-text/`: `typing`, `mouse-click`, `subscribe-bar-clicks`. Time map: the second section of
  `themes/kinetic-text-2023/CUE-SHEET.md`. The 007 bed was `get-it` (Raw Lew) at -20 / -25 dB, in the music library.
- **The browse dashboard** (`effects_gallery.py`, section 2) built the same day: `assets/effects/browse/gallery.html`, every device of both
  themes with its demo render and its source excerpt playable in place.
- First video to pick from the widened theme: `longform-edited/media/lets-get-rich` (crypto channel, 2026-10-31).

## 5a. State (2026-10-25)

- Theme `kinetic-text-2023`: 10 devices catalogued (`kt-signature-open` is a composite written as its parts, overlays.md
  section 2), ALL with keyframe-read numbers: the six read 2026-10-21 (side panel, keyword pop, headline over b-roll,
  word-by-word, lower-third band, whip cut) and the ones read 2026-10-25 from Mike's cues (`kt-list-card`, `kt-icon-pop`,
  `kt-subscribe-close`, `kt-scatter-words`, the band's `text_swap`, the side panel's `paper` variant, the keyword pop's
  `punch`). The 2023 icon artwork does not survive (the .aegraphic templates are AE shape layers only): a video that
  uses `kt-icon-pop` renders its own flat SVG icons to the row's sizes.
- Engines: ALL TEN promoted 2026-10-25 to `remotion/src/effects/kinetic-text/` (parametric, every row number a prop with the
  row's value as default; `KtClock` context for the comp clock; each engine exports a `kt...Sounds()` helper so a comp gets
  motion + sound together); demo comp `EffectsDemo` (prop `id`) in Root.tsx; 16 demo clips with sound + `gallery.html` in
  `assets/effects/_demo/` (render with `--public-dir C:/Users/mnede/Documents/Claude/social-media/video-creation/assets/effects/_demo/pub`, NEVER the whole assets tree: a multi-GB copy,
  refused by `remotion.config.ts` since 2026-12-09).
  Approximations noted in the README there: lens curvature capped at -60 (shared displacement map), the Ultra Key green
  key, measured text sizes where a row gave none. **APPROVED by Mike 2026-10-25 ("I approve of everything in the demo. I like
  what I see"): the 16 demo clips are the reference renders of the theme.** That approval settles the sound rule: a sound
  marked "ON the frame" is placed so its loudest sample (the catalog's `attack_sec`) lands on the frame, so a slow-attack
  file (twinkle, minecraft-damage, ea-glitch-21) STARTS 0.7 to 0.9 s before the frame. Never start-on-frame.
- First video on the full theme: `longform-edited/media/inference` (AI Engineering channel).
- Theme `halloween-2022` (added 2026-10-25, NOT yet reviewed by Mike): the look of "Bear Markets" (CodeMonkey 044), studied
  0:00-1:50 ONLY (Mike's hard rule: nothing after 1:50 of that video is reviewed, extracted or imitated). Time map
  `themes/halloween-2022/CUE-SHEET.md`, b-roll bench `BROLL-BENCH.md` (bears excluded; shots 15-17 DO NOT REUSE unless Mike
  clears them; 18, the alamy photo, NEVER). 10 rows: `hw-word-pop` (green Showcard Gothic word pop), `hw-zoom-slideshow`
  (the "Zooming Dynamic Slideshow" AE montage), `hw-blood-promo` + its parts `hw-split-panels` / `hw-blood-title` (the
  "Halloween Party Promo" AE montage), `hw-camera-shake` (the FACE-hold Motion Shake Optics: its data is the TRANSITIONS rows
  `motion-shake-optics-2x-long` / `-3x-long`, engine `MotionShake`), `hw-drop-bounce` (Finzar "Down"), `hw-zoom-punch` (Finzar
  "1. Zoom IN"), `hw-subscribe-like-bell` (the Scene_19 MOGRT, rendered with aerender, + `woosh9`) and `hw-keyed-presenter`, a
  DOCUMENTATION-ONLY row (`house_rule_conflict`: never key or matte Mike's face; no engine; the check prints it as such).
  Premiere numbers are keyframe reads; the two AE templates' motion is measured on their renders by feature tracking (their
  keyframes live in the binary .aep); the promo's panel stack is fitted to frames. Its fonts and colours ARE the look (a
  halloween-2022 video keeps them). Sounds: `assets/sfx/halloween-2022/` (`woosh9` only: every other device was SILENT in the
  source; the screenplay may pair a catalog sound, the sound helpers take it as `pair`). Engines: ALL NINE buildable devices
  in `remotion/src/effects/halloween-2022/` (same pattern: every row number a prop, KtClock, `hw...Sounds()`); alpha plates
  are FILL + KEY H.264 pairs composited with blend modes (`HwAlphaPlate`); 11 demo clips (9 devices, split panels in 3 variants) in `assets/effects/_demo/`
  (`hw-*.mp4`, in `gallery.html`).
