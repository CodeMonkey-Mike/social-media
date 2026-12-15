# cost-alert-system: the vertical card set (brief for every builder)

Mike asked on 2026-12-13 for the vertical cut, then the 30 s short, then the YT post. The vertical is the SAME
`overlays/cues.json` rendered a second time at 1080x1920 (`cover_runs.py --vertical`). Every card window needs its
file rebuilt NATIVE VERTICAL under the SAME file name, in this folder:

| folder | what | builder |
|---|---|---|
| `assets/vertical/cards/` | the 12 text cards (PNG) | slide-builder |
| `assets/vertical/diagrams/` | the 13 system-design chart stills (PNG) | chart-builder (2: the flows family, the graph family) |
| `assets/vertical/charts/` | the 6 animated charts (time-driven HTML pages) | chart-builder (same 2) |
| `assets/vertical/whiteboard/` | the 3 whiteboard beats (MP4, rendered from a Remotion comp) | whiteboard-builder (1 per beat) |

## The rules (canonical: `video-creation/longform-presentation/skills/script/script.md` "The vertical cut", and
`video-creation/longform-edited/skills/vertical-repurpose/vertical-repurpose.md` section 1)

- **Frame 1080x1920, native.** The 16:9 file is the reference for CONTENT (the same words, numbers, states, lit parts,
  colours and style), never for layout. Re-compose for a tall frame: titles wrap, rows stack, a wide chart is drawn
  tall. Never a 16:9 card scaled, cropped or letterboxed onto a tall page.
- **Read on a phone.** Body text 40 px or more, titles bigger; nothing important under y 1500 (the lower ~20% is where a
  phone's interface sits: keep it light, background or a quiet tail only). Keep the top 120 px clear of text too.
- **Same states, same names.** A card with states (`whole-system-alert.png`, `guardrails-tools.png`) keeps every state,
  and the states differ only in what is lit, exactly as in 16:9, so the 6-frame cross-fade between them reads as a
  highlight moving, not a new layout. Stills and the animated chart that sits next to them in the same run share one
  vertical layout (e.g. `whole-system.alert` -> `alert-flow`), so the cut between them does not jump.
- **Never touch a 16:9 file.** The 16:9 sources (`assets/card-sources/**`, `assets/charts/*.html|js|css`, the 16:9
  Remotion comps) must render exactly as before. Build vertical sources BESIDE them (`*-vertical.html`, a vertical copy
  of a js/css file when it needs changes, a new `...V.tsx` comp). Precedents in this track:
  `media/standard/livestream-aws/assets/card-sources/charts/*-vertical.html`,
  `media/standard/additional-nodes/assets/card-sources/text/cards-code-vertical.html` and
  `media/standard/additional-nodes/assets/vertical/charts/`, the Remotion comp
  `remotion/src/whiteboard/beats/LongestBearSqueezeV.tsx` (imports the 16:9 scene's clock).
- **Screenshots** with this project's own shooter at the vertical size:
  `python assets/card-sources/<text|charts>/shoot.py <source.html> --out assets/vertical/<folder> --size 1080x1920 [--only ...]`
  (a wrong size FAILS; a font that did not load FAILS).
- **Animated charts:** the same contract as the 16:9 page (`window.setT(t)`, a pure function of t, no CSS
  transitions/animations/rAF), the SAME beat times (the 16:9 page's cue table, and its brief
  `assets/charts/<id>.brief.md` has the words in the window), the same frame count. `cover_runs.py` renders them with
  `html_clip.py --size 1080x1920`. While another video run holds the machine's run queue, QA with stills at a handful
  of t values (into `assets/vertical/charts/_qa/`), not full clip renders.
- **Naming and facts:** the company, accounts, budgets and figures are made up (the 16:9 card is the source; `RESEARCH.md`
  for anything else). Never "Backstage" (say "internal portal"), never Mike's employer or anything pointing to it. No em
  dashes anywhere.
- **Self-QA:** open every file you made (the Read tool on each PNG / QA still) and check it against the 16:9 file and
  these rules before you report. `visual-qa` clears the whole set after.
- **What is still missing:** `python video-creation/longform-presentation/skills/card-overlays/cover_runs.py
  "video-creation/longform-presentation/media/standard/cost-alert-system/overlays/cues.json" --vertical --step check`
  (run from the social-media repo root) lists every vertical file not there yet (other builders' files too).
- **Not yours:** the vertical render (`cover_runs.py --vertical` build/render), the short, commits. Do not run them.
