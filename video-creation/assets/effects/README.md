# assets/effects: the EFFECTS library (devices = motion + sound + graphics, grouped into themes)

Skill (the rules, the tool, how to pick and how to add): **`video-creation/skills/effects-library/effects-library.md`**.
Catalog of record: **`library.json`** here (`devices` + `themes`). Tool: `python video-creation/skills/effects-library/scripts/effects_catalog.py check | report | engines`.

```
library.json                         devices (keyed by id) + themes (keyed by id)
themes/<theme>/CUE-SHEET.md          the time-ordered sound -> visual map of the theme's source video
themes/<theme>/textures/             backgrounds the devices sit on (paper, suede, animated texture)
themes/<theme>/graphics/             the graphics devices need (arrow, subscribe button animation, icons/)
```

Sounds are NOT here: they stay in `../sfx/<set>/` with their catalog rows (a device names them by id).
Motion engines are NOT here: they are Remotion code in `C:/Users/mnede/Documents/Claude/remotion/src/effects/<theme>/`.
Placement rules per track: longform-edited `video-creation/longform-edited/skills/overlays/overlays.md` section 2.

Themes:
- `kinetic-text-2023`: Mike's 2023 "Growth Marketer vs Growth Hacker" look (GrowthMarketingMike 004). Sounds in
  `../sfx/kinetic-text/`. Remade on growth-vs-product (signature open + side panels, 2026-10-23) and, in full, on
  `longform-edited/media/inference` (2026-10-25).
- `halloween-2022`: Mike's 2022 "Bear Markets" horror look (CodeMonkey 044, studied 0:00-1:50 only). Pick it for a horror /
  Halloween register. Sounds in `../sfx/halloween-2022/` (woosh9; the other devices were silent). `themes/halloween-2022/`
  also holds `BROLL-BENCH.md` (the reusable b-roll of the source; bears excluded, licence flags). Its alpha plates (blood
  splats, the subscribe MOGRT) are FILL + KEY pairs (`*-fill.mp4` premultiplied colour + `*-key.mp4` alpha as luma).
- `elegant-promo-2022` ("Elegant promo", 2026-11-09): the "Elegant Promo" After Effects montage at 1:07.2-1:27.0 of Mike's 2022
  "European Energy Crisis in 2022 Explained" (CodeMonkey 043). Pick it for a serious news-promo run of 2 to 4 dated or labelled
  fact cards. Silent in its source. No engine yet (the comp-builder builds to the rows). `themes/elegant-promo-2022/_source/`
  holds the ONLY local copies of its sources (the AE template, the clean render, the Premiere projects, the 2022 sounds and
  the source video): the E: drive they came from is gone.

- `board-camera-2026` ("Board camera", 2026-12-20): one world of separate objects and one camera that never cuts, captured from
  the `kitchen` video (AI Engineering Simplified). 10 devices: 7 camera moves on the shared engine `src/board/camera.tsx` in the
  Remotion repo, 3 for what happens on the wall. Silent but for one whoosh. The first theme that names its MUSIC (6 beds of the
  music catalog and 10 options beside them, all played on its browse page). `themes/board-camera-2026/CUE-SHEET.md` is the kitchen's camera plan;
  `_source/kitchen/` holds the finished video (git-ignored). The rules of the look:
  `video-creation/longform-edited/skills/board-camera/board-camera.md`.

- `electricity-2026` ("Electricity", 2026-12-23): lightning on the big moments, a slow shake under every document and one droning
  bed, from Mike's CodeMonkey 046 video and chapter 6 of the quantum video. 4 devices: `el-lightning-hit`, `el-lightning-shape`,
  `el-document-shake` (the transitions library's Shake 3D rows, run forward and back) and `el-source-shakes` (documentation only:
  the 046 video's own rapid shakes, which Mike ruled out for a document). `themes/electricity-2026/graphics/` holds the 8 lightning
  clips (clear background), `_source/` his 7 After Effects templates and the two source passages, `CUE-SHEET.md` both time maps
  and how the clips were rendered. Zaps: `../sfx/lightning/`. Music: `lights-out`. No shared engine yet.

- `explainer-2026` ("Explainer", 2026-12-26): the real page of a piece of software on one calm board, captured from the
  `trade-assister` video (crypto channel, 2:06, the whole video one world with no cut). 16 devices: 9 on the page (the real
  page, the large pointer, the window, typing, pasting, a row landing, the one blue frame, a number that runs, a value that
  steps), 5 beside it (the price line, the trade dots, the calendar page, dot and row together, the coin tags) and 2 for the
  camera (the calm camera on the shared engine `src/board/camera.tsx`, the last view). Silent, no music.
  `themes/explainer-2026/CUE-SHEET.md` is the video's camera plan; `_source/trade-assister/` holds the finished video
  (git-ignored).

`_demo/`: one demo clip per device (`kt-*.mp4`, `hw-*.mp4`, with sound) + `gallery.html`; `_demo/pub/` is the minimal
public dir the demos render with (it mirrors these theme paths, the sfx folders, the shake track data and the demo photos).

**`browse/gallery.html`: the BROWSE dashboard (Mike, 2026-10-31), like `../transitions/browse/`.** One card per theme by its `label`
(Energetic, Halloween horror) -> one page per theme with every device and sub-variant: the demo render and the SOURCE-VIDEO excerpt
(`browse/<theme>/src/`, cut once from the theme's `sources`), both playable with sound. Rebuild:
`python video-creation/skills/effects-library/scripts/effects_gallery.py` (mp4s gitignored, html tracked).

- `kinetic-text-2023` ("Energetic") has TWO sources since 2026-10-31: 004 "Growth Marketer vs Growth Hacker" and 007 "Skills of a Growth
  Engineer" (its devices: the caption line, the typewriter card, the stacked list, the statement, the text wall, the sparkle, the push
  slide + variants); `themes/kinetic-text-2023/CUE-SHEET.md` carries both time maps, `graphics/_source/` the AE templates (reference only).

- `robot-lab-2026` ("Robot lab", 2026-12-27): the robotics lab behind Mike (three lights of one picture; "bluish" is
  `lab-amber-blue.png`), full screen or in the webcam panel, and his face in a circle over a chart. 3 devices, from kitchen,
  quantum and chatgpt-recommends. A background: it goes under any other theme.

- `documentary-2026` ("Documentary", 2026-12-27): a true story told in scenes by a narrator who is never on screen. Cut-outs at
  different depths, one slow camera, one colour per side, huge type inside the scene, one number on one huge hit. 10 devices from
  the 27 s Robinhood style test. Music: `tesseract`, Mike's own pick for it, and 5 options. Engine: `src/effects/documentary/` in
  the Remotion repo; its demo's public folder is `themes/documentary-2026/_source/robinhood-511/pub/` (git-ignored).

- `bright-bands-2026` ("Bright bands", 2026-12-28): the documentary's second look, for the part that explains how something works.
  Bright layers of paper, a camera that drops from one to the next, thick buttons, one thing that travels. 7 devices from the 18 s
  Robinhood test. Engine: `bands.tsx` in `src/effects/documentary/`; its demo's public folder is `_source/robinhood-free/pub/`.
