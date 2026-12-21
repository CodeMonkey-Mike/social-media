# longform-edited — routing (auto-loaded when working in this folder)

_Thin pointer. The canonical skills below own the rules; this file only routes to them and
surfaces the load-bearing ones. **Do not duplicate rules here** (they drift) — canonical sources
win on conflict. See the repo-root `CLAUDE.md` philosophy: "this file points, it does not duplicate."_

This is the **heavily-edited 16:9 longform** track (b-roll, music, motion graphics, punchy cuts).
Separate from `longform-presentation/` (frozen slide-deck track) — do not cross-contaminate.

## ⛔ PRE-RENDER GATE — RUN THIS CHECKLIST BEFORE EVERY REMOTION RENDER (Mike, 2026-06-21)
**Repeated rule-violations have wasted hours and pushed deliverables a full day. The cause: building a
REDUCED draft and deferring documented requirements as "open items," then QA-ing with shortcuts. STOP doing
that.** Build to the FULL spec the first time, and verify each item below against the comp BEFORE you render.
A render is a CONFIRMATION of the plan, never a discovery. If an item isn't met, FIX IT before rendering —
do NOT render-then-explain-it-as-an-open-item.

1. **No deferring.** Every documented requirement is IN this render — not "next pass." (face transitions,
   full-screen containers, music, SFX, captions-if-ON). If you're about to write "deferred/open item" for a
   documented rule, that's the violation — build it now.
2. **Containers FILL THE FRAME** (longform-edited.md #1): enlarge content to the content-body; NEVER small
   deck-sized cards floating in a big dark box. One spotlighted point at a time, large.
3. **FACE cuts use the video's PICKED face transition** (#5 + the video's `TRANSITIONS.md`): a **per-video pick
   between FILM BURN and the Blocks·Max glitch** (decide once, use it on every face cut), plus on faces > ~2s a
   **hard ~15-20% zoom punch-in** mid-beat. NEVER a plain cross-fade to the face. (Both are sanctioned; the pick
   is recorded in `TRANSITIONS.md`. Glitch is reserved for AI stills unless the video picks it for faces too.)
4. **Music covers EVERY chapter** (#10): `loop` any bed shorter than its span; no silent stretch. Verify by
   checking the music floor in a no-VO breath of each bed, not just "loudness is non-zero."
5. **SFX QA = render the chunk and LISTEN** + short-term/peak vs VO (video-qa.md). NEVER integrated-LUFS-only
   (it averages a loud transient in with the voice). Every impact/riser over speech sits UNDER the VO.
6. **EDIT-PLAN (time-ordered event log) + CUE-SHEET exist and the comp is reconciled to them** + house rules
   #1/#5/#10, with ZERO orphans, BEFORE the render.
6b. **MECHANICAL GATE — run `python skills/comp-build/lint_covers.py <comp.tsx>` and it MUST pass (exit 0) before any render**
   (Python since 2026-09-28; the JS twin `lint-covers.js` was deleted 2026-11-27).
   It enforces the cover-layer rules in CODE (no memory): #12 no reused b-roll, #2 no clip >4s (>5s if `lead:true`),
   captions never over a cover. A non-compliant comp does not get rendered. (Added 2026-06-30 because these rules
   kept being violated when they lived only as prose — the linter is the prevention, not "remember to check".)
   **It ALSO surfaces WARNs you MUST review, not just exit 0** (added 2026-06-30 after the whole-slide / repeated-
   slide / repeated-whitepaper round): **CONTAINER SCATTER** (a deck/receipt ref in >2 separate spots — confirm
   each is a deliberate callback, not a lazy repeat) and **LONG HOLD** (a container held >35s — a system-design
   DIAGRAM may hold while explained, but a TEXT container/slide must spotlight ONE sub-point at a time, never the
   whole slide; sub-spotlight or break it). An unjustified WARN is a violation — clear or justify every one.
6c. **FOUR MORE MECHANICAL GATES (added 2026-06-30 after Mike: "the violations are really, really bad… doubles
   the production time"). The plan-linter (6b) checks the PLAN; these check the PIXELS / AUDIO it could not see:**
   - `python skills/comp-build/lint-deck-containers.py <comp.tsx> <assets/deck>` — **FAILS** if a deck PNG is a WHOLE
     SLIDE (2+ card-boxes) instead of one container (caught the bio slide AND the s9 comparison). Declare real
     diagrams `// DIAGRAM_REFS: …`, deliberate A-vs-B contrasts `// COMPARISON_REFS: …`, and deliberate
     all-cards-at-once overviews (~ONE per chapter, comp-build §5) `// OVERVIEW_REFS: …` in the comp to exempt;
     end the declaration lines with a plain comment (e.g. `// (end declared refs)`) so the last ref parses clean.
   - `python skills/comp-build/lint-pause-silence.py <comp.tsx> <source-spine.mp4>` — **FAILS** unless every card-pause/clip
     INSERT point sits INSIDE a silence dip (containment at the cut itself, ~30ms guard — upgraded 2026-07-19
     after the tao CH2 pause split the word "Now": the old dip-within-±150ms proximity check passed a cut that
     landed ON a word onset 140ms after the real trough; on failure it prints the trough to snap to). Also
     point is MID-WORD (no silence dip within ±150ms). Run on the SOURCE spine BEFORE baking pauses/clips. (Would
     have caught the CH4 pause splitting "ago".)
   - `DUCK=$(python skills/comp-build/bed-duck-expr.py <comp.tsx>)` — derives the music-bed duck windows from the comp's clip
     inserts; the bed mix MUST use this expression so the bed always drops under the talk (never hand-type the
     windows). Prevention by construction for "the bed played over the R-TALK clip."
   - `python skills/comp-build/lint_transition_assets.py <comp.tsx> <public-dir> [TRANSITIONS.md]` (Python since 2026-09-28) — **FAILS** if a
     transition PLANNED in `TRANSITIONS.md` is never referenced by the comp, or if a referenced transition's
     plate/tile/mask/SFX assets are missing from the project's lean `assets/transitions/`. (Added 2026-08-01
     after ethereum-rwa shipped v6 AND v7 with both planned badsignal ingresses silently absent — `STILL_FX`
     declared but never consumed — and their tile sets never copied. Neither failure errors at render time;
     the effect is just missing. Engines read the dirs out of `row.params`, NOT off the row, which is why
     eyeballing top-level keys passes on a broken render.) Deliberate supersessions declare
     `// TRANSITIONS_WAIVED: <id> — reason` in the comp.
   - `python skills/comp-build/lint_face_reframe.py <comp.tsx> <assets/face-reframe.json>` (2026-10-01, Mike) — **FAILS** unless the
     comp centres and zooms the face with the MEASURED transform (`scripts/measure_face_reframe.py` -> `assets/face-reframe.json`:
     face on the horizontal centre, eye line ~40% down, small headroom, bars out of frame). Standard on every gated-face comp
     (comp-build.md §3a); the graph measures in `comp_build` and gates in `verify_comp`.
   - `python skills/comp-build/lint_comp_imports.py <comp.tsx>` (2026-09-28, Mike) — **FAILS** if the comp imports ANY React file
     from another project: only packages, the shared `./transitions/*` + `./captions/*` infra and its own `<Project>*.tsx`
     files are allowed (old comps are recycled after publish; a cross-project import is a time bomb + copy drift).
   - `python skills/comp-build/lint_slide_balance.py <comp.tsx>` (Python since 2026-09-28) — **FAILS** if the slide/container BALANCE breaks: a full
     diagram slide (`kind: 'deck'`) shown more than ONCE (the "over and over" repeat), OR a comp that is ALL
     slides / ALL containers (the swing). Enforces "⛔ THE BALANCE" (broll-and-containers.md): a rich slide once,
     then broken up into spotlight containers. (Added 2026-07-10 after the Clarity Act container swing cost a
     full day of rework.)
7. **video-qa.md passes on 10s CHUNKS (motion + audio), not stills**, before you call it done or hand it off.
8. **B-ROLL MOTION on the FULL render (Mike, 2026-10-17):** `python skills/video-qa/check_broll_motion.py <render> <comp.tsx>
   <assets>` must print `BROLL-MOTION PASS` (verify_final enforces it). Render ONLY through `scripts/render_comp.py`, which is CHUNKED + WATCHED since 2026-10-27 (`video-creation/skills/chunked-render/`: 1-minute resumable chunks, stall kill + retry, desktop notifications; the run takes the run-queue turn) (3 GB
   OffthreadVideo cache since 2026-10-20, a memory trial: 4 GB passed, a motion FAIL at 3 GB = back to 4 GB; the old 400 MB cap made ~60% of b-roll frames stale repeats over a long render, invisible in chunks).

## ⛔ A NEW VIDEO IS DRIVEN BY THE GRAPH (2026-09-17) — never by hand-running the phases
`python video-creation/longform-edited/graph/run.py longform --project <name> [--brief-file <md>]
[--constraints-file <md>] [--face-max N]` owns the whole track as ONE LangGraph StateGraph
(`graph/longform_graph.py`): pre-production (init · research → DATA.md · screenplay-strategist →
SCREENPLAY.md · **gate screenplay**) → recording → spine (compress · defumble · cover_blackout ·
desilence_coarse 700 ms · **gate spine_review: Mike listens, gives --bursts AND the final silence definition --sil-pre/--sil-post (asked for at this gate, never defaulted silently; Mike 2026-10-10)** · burst_removal ·
desilence_final two-zone · transcribe · verify · **gate spine**) → plan (as_recorded · coverage · music_plan · **gate
plan** · assets = the five builders IN PARALLEL + visual-qa · verify_assets reconcile · edit_plan · transitions · reconcile · lint_docset · **gate blueprint**)
→ build (card_pauses (+ clip inserts) · captions · comp_build · verify_comp · **gate draft**) → deliver (final render ·
verify · definition of done · stage). Exit 2 = waiting on Mike (the report prints the resume command);
a step that is not automated yet interrupts with its how-to and passes on its own once its artifact
exists (or `--done <node>`). Every node verifies FROM DISK against the §13 doc set / §13a layout;
`GRAPH-PROGRESS.json` in the project root records approvals. Hand-running a single phase is for
repairs only. Background + ledger: `ORCHESTRATOR-PLAN.md` (its appendix is claudeisnaughty, the failure log).

## Read FIRST, by what you're doing

| You are… | Read first (canonical) |
|---|---|
| **Writing / outlining a video's script** | **`screenplay.md`** (this folder) — how to write `SCREENPLAY.md` |
| **Editing / building the Phase-4 render** | **`longform-edited.md`** (this folder) + its **`skills/`** rules |
| **Repurposing a finished 16:9 into a vertical (9:16) cut** | **`skills/vertical-repurpose/vertical-repurpose.md`** — run it with the slash command **`/vertical-repurpose <project folder>`** (`.claude/commands/vertical-repurpose.md`) |
| **Condensing a finished VERTICAL cut into a ~40s short** | **`skills/longform-to-short/longform-to-short.md`** — run it with the slash command **`/longform-short <project folder> [seconds]`** (`.claude/commands/longform-short.md`) |
| **Splicing a third-party clip (its OWN voice) into a video, or deciding whether one belongs** | **`skills/clip-inserts/clip-inserts.md`** (considered on EVERY video, NONE written down otherwise; `screenplay.md` Convention 6; comp recipe `skills/comp-build/comp-build.md` §3d) |
| **Planning or building ANIMATION-FIRST visuals** ("like Jesse Eckel's", "one board", "zoom in and out") | **`skills/board-camera/board-camera.md`**: one world of objects and one camera that never cuts. A still is approved as a LOOK, never as a screen, and a ~10 s motion test comes BEFORE the build; no pre-approval covers it |
| **Resuming a specific video** | that video's `media/<project>/SCREENPLAY.md` + `PROJECT-LOG.md` |

`screenplay.md` governs the SCRIPT; `longform-edited.md` governs the EDIT. They are siblings.

## Local skills (`skills/`)

_ONE FOLDER PER SKILL (Mike, 2026-09-28): `skills/<name>/<name>.md` + that skill's scripts, lints and
reference files inside the same folder, no orphan files at the `skills/` level (same convention as
`video-creation/skills/`). Index: `skills/README.md`._

- **`skills/comp-build/comp-build.md`** — the canonical, **self-contained** Remotion COMP architecture (spine `OffthreadVideo`
  + `CUTS`/`sh()`, COVER layer, captions gating, the 3-bucket transitions, animated charts, render-assets layout,
  render command with `--video-bitrate`). Read before building any comp. **§13 lists the full per-video document
  set** (every file a `media/<project>/` folder must carry); **§14 is the `TRANSITIONS.md` skeleton.** Survives
  any project deletion; the `src/` comps are non-authoritative examples.
- **`skills/edit-plan-and-cue-sheet/edit-plan-and-cue-sheet.md`** — the ONE canonical format for **`EDIT-PLAN.md`** (§1 time-ordered
  event log) and **`CUE-SHEET.md`** (§2 layer-grouped watch-along). Read it BEFORE writing either; the format is
  fixed across all videos — do NOT invent a per-video shape. Both formats are embedded as self-contained skeletons
  (no project dependency). CUE-SHEET FACE spans come from `blackdetect` on the baked spine. `gen_editplan.py` SEEDS
  the event log pre-build (Python port of the retired JS generator, 2026-09-28); `lint_edit_plan.py` gates both files.
- **`skills/video-qa/video-qa.md`** — the mandatory render-QA gate (see PRE-RENDER GATE above).
- **`skills/clip-inserts/clip-inserts.md`** (2026-10-09, Mike) — CLIP INSERTS: a third-party clip spliced in WITH ITS OWN
  VOICE while the spine pauses, CONSIDERED on every video (DATA.md `Clip candidates` -> SCREENPLAY `## CLIP-INSERTS`, lint-gated,
  NONE + reason when none -> COVER-PLAN `clip_inserts` with the splice point dry-run against the silence trough -> capture with
  audio via `capture_clip_insert.py` -> `scripts/bake_clip_insert.py` in `card_pauses` -> comp §3d -> automatic bed duck).
  Never a muted cover.
- **`skills/doc-reference/PROJECT-FOLDER.reference.md`** (2026-09-29) — the FULL per-video folder layout with the node that
  makes each file (documents, spine chain, assets, previews, deliverables, the vertical lane). Read it instead of any old project.
- **`skills/doc-reference/`** (2026-09-17) — the canonical SHAPE of every per-video document, one lint-clean
  reference file each (`SCREENPLAY.reference.md`, `DATA.reference.md`, `PROJECT-LOG.reference.md`, more as their
  graph nodes land) + a README naming each document's format owner and code gate. Sibling of
  `container-reference/`. Agents and the graph's prompts read the reference FIRST; no project folder is ever the
  reference (project folders are deleted after publish).
- **The mechanical gates are Python (2026-09-28, Mike's port rule):** `skills/doc-reference/lint_docset.py` (pre-build, `--stage plan|build`),
  `lint_covers.py`, `lint_slide_balance.py`, `lint_transition_assets.py`, `lint_animated_charts.py`, `check_spine_fps.py`,
  next to the older Python `lint-deck-containers.py` / `lint-pause-silence.py` / `bed-duck-expr.py`. Each prints one machine
  line (`<NAME>-LINT PASS|FAIL ...`) the graph parses. The `.js` / `.sh` twins are FROZEN rollback: identical rules,
  parity-tested on Kaspa40Bps / TaoRenderVirtuals / CarryTradeFull (same exit codes and findings).
- **`scripts/render_cover_plan.py`** (2026-09-28) — COVER-PLAN.json -> `BROLL-PLAN.md` (Envato / ChatGPT-with-Reference /
  RECEIPTS / CHARTS / SLIDES worklists + bench) and `EDIT-PLAN-prep.md` (per-chapter beat tables), deterministic; the graph's
  `coverage` node runs it right after it verifies the strategist's plan. Refuses to overwrite hand-edited files without `--force`.
- **`skills/doc-reference/lint_as_recorded.py`** (2026-09-27) — the AS-RECORDED.md format gate in code (required sections, every
  beat row marked KEPT / CHANGED / AD-LIB / DROPPED, timecodes within the final spine, FACE budget); the graph runs
  it in its `as_recorded` node right after the `as-recorded-author` agent writes the file.
- **`../skills/usage-ledger/usage-ledger.md`** (2026-10-01) — VARIETY across videos. The graph reads and gates the usage
  ledger (`video-creation/assets/usage-ledger.json`): `music_plan` and `transitions` FAIL a plan that repeats the previous
  video's tracks, card move, melt look or spin look (waiver = Mike's `usage_waivers` in the plan), and `stage_longform`
  records the delivered video. Strategists read `usage_ledger.py report` before they pick.
- **`skills/doc-reference/lint_screenplay.py`** (2026-09-17) — the SCREENPLAY.md FORMAT gate in code (Convention 5 tag form
  with backticked tags, one job per line, beat signposts, required sections, no cold open, no em dashes,
  `--face-max N`); the longform graph runs it in its `screenplay` node, `--fix` repairs the mechanical class.
- **`skills/vertical-repurpose/vertical-repurpose.md`** — turning an APPROVED 16:9 longform-edited video into a vertical
  (1080×1920) cut: native-vertical assets (article/receipt screenshots captured in MOBILE VIEW, not
  landscape-cropped), the vertical comp, ONE chunked render (the old split-and-concat for the ~frame-14436 stitch
  ceiling is retired: `video-creation/skills/chunked-render/`), reuse of the 16:9 mix, and
  vertical-specific QA (concat seam + framing + audio parity). The content is locked; the vertical is a
  reframe, not a re-edit.
- **`skills/longform-to-short/longform-to-short.md`** — condensing an APPROVED vertical cut into a **~40s short** with a
  spoken CTA outro: the two sources and their one clock (master VIDEO + spine VO, which also sheds the
  master's ~42.7 ms AAC priming lag), the hook/body/kicker/CTA shape, the span rules and their mechanical
  gate (`skills/longform-to-short/lint-short-spans.py`), the burned-caption trap (the longform captions FACE beats only, so
  COVER-sourced spans need a caption track added), and the Higgsfield MIKE-CLONE outro line. The cut plan
  is authored by the **`short-cut-strategist`** agent (fable/max), NOT inline.
- **`skills/board-camera/board-camera.md`** (2026-12-20, Mike, after the kitchen draft built as slides) — the rule for an
  ANIMATION-FIRST video: ONE world of separate objects and ONE camera that never cuts (a push into the thing he names, a
  pull back for the next), never full-screen pages joined by a slide or lit up from grey. The order of work (measure the
  reference with `motion_read.py` and `frame_sheets.py`, parts not screens, the camera plan, a motion test before the
  build, `motion_read.py --gate board` on our render) and the shared camera `src/board/camera.tsx` in the Remotion repo.
- **`skills/charts/charts.md`** — the canonical method for **data charts / animated data-graphics** (DATA.md
  chart-source index · the code/screencap/restyle build-mode decision · the never-AI-as-the-source-of-a-number
  guardrail · animate-for-real vs reveal-a-bitmap). Durable so it survives a project folder being deleted;
  smartmoney-backing-kaspa is the worked exemplar, not the source of truth.
- **`skills/presentation/presentation.md`** (yt-presentation, added 2026-06-23) — a tested design system for building
  **dark cinematic, scroll-based HTML** slide decks / explainer visuals (one self-contained `.html`,
  scroll-snap slides, JetBrains-Mono numbers, on-brand accent palette). Use it when building HTML
  deck/explainer graphics or as a **styling reference for code-rendered explainer containers + data
  charts** (Convention 4 / the system-design-container rule). Note: a full slide-DECK *video* belongs to
  the `longform-presentation/` track; in this track the skill is for HTML container/chart styling.

## The conventions that get violated most (full text lives in the canonical files)

- **SAY-vs-direction (screenplay.md, Convention 1):** a plain Outline bullet **IS what Mike says**;
  **`(parentheses)` = a direction/note to Mike, NOT spoken**; **`>` blockquote = say it verbatim**.
  A **bold label** at the front of a bullet is a sanctioned signpost (still spoken). A bare,
  unsayable instruction mixed into a line is the bug — wrap it in parens.
- **FACE / COVER gating (screenplay.md Convention 3 / longform-edited.md #6):** gated face, OFF by
  default. `[FACE]` = ONE sentence as punctuation; tag the next line `[COVER]`. Most runtime is COVER.
- **Explainer visuals = SYSTEM-DESIGN containers (Convention 4):** code-rendered HTML/SVG, one per
  talking point, spotlight-swapped. NOT tables, NOT AI images (text must be pixel-accurate).
- **EDIT-PLAN hard gate (longform-edited.md):** no editing/Remotion work starts until
  `media/<project>/EDIT-PLAN.md` exists — every beat, every layer, every asset placed or REJECTED,
  zero orphans. The render CONFIRMS the plan; it never DISCOVERS what's missing.
- **Build to the TRANSCRIPT, not the screenplay (#6):** the recorded take diverges; cue every beat
  off the Phase-2 word-timings and omit beats he didn't say.
- **`skills/video-qa/video-qa.md` is the MANDATORY gate** before calling any render done (QA 10s chunks first).
- **Transitions = THREE separate buckets (canonical list: `../assets/transitions/README.md`):**
  (1) **chapter / title cards** → pick ONE per video from the handful (slide · flip · cube · book-flip · swap)
  and use it for EVERY title card (a `@remotion/transitions` presentation on the self-contained title-card
  scene); (2) **glitchy-fast hits** (AI/atmosphere stills, hype beats) → the glitch library
  `../assets/transitions/library.json` (Blocks / Cinematic Bad Signal); (3) **b-roll + container overlays
  over the face spine** → hand-rolled fade / cross-warp / film-burn (`longform-edited.md` #5, never
  `TransitionSeries` on the locked spine). Do NOT collapse all three into the glitch library.

## Agents for this track (registry: `.claude/agents/` — check BEFORE doing a phase inline)
- **Spine-prep + cleanup (shared/):** `defumbler` → `cover-blackout` → `desilencer` (+ on-demand
  `burst-removal`) → `transcriber`; `captions-builder` at comp time. Outputs per comp-build.md §13a.
- **Advisors (read-only plans, Mike gates):** `screenplay-strategist` · `coverage-strategist` ·
  `music-placement-strategist` · `transition-strategist` · `short-cut-strategist` (the ~40s short's cut
  plan off a finished vertical) (+ repo-root `tighten-strategist`).
- **Build stage (longform-edited/, 2026-09-28):** `comp-builder` (opus/xhigh) builds the Remotion comp TO the
  blueprint and renders the draft; `edit-plan-author` (opus/high) authors the blueprint pair before it.
- **Asset factory (longform-edited/, added 2026-07-24 — build the plan's assets, `visual-qa` gates
  every output):** `slide-builder` (title/card slides) · `chart-builder` (system-design stills +
  animated-chart design states) · `receipt-capturer` (verified captures/recordings) · `envato-sourcer`
  (video b-roll) · `image-gen` (ChatGPT images). Dispatch with EXACT §10 output paths.
- **Board worlds (longform-edited/, 2026-12-20):** `board-builder` (fable/max) builds ONE board passage: the camera plan
  in words, the world's files, its own frame check. The session dispatches it, renders and measures
  (`skills/board-camera/board-camera.md`, "Who builds a world"); the graph does not spawn it.
- **After the video is LIVE (optional, 2026-11-11):** `yt-post-author` writes the YouTube promo carousel spec for
  `run.py ytpost` (`skills/yt-post/yt-post.md`).

## Per-video folder

Each video is `media/<project>/` and carries the **FULL document set** (if one is missing, that's a gap to fill,
not a choice to skip — the complete list + format owners is in **`skills/comp-build/comp-build.md` §13**):
`SCREENPLAY.md` · `DATA.md` · `BROLL-PLAN.md` · `EDIT-PLAN-prep.md` · `CUE-SHEET.md` · **`TRANSITIONS.md`**
(the per-video transition plan — skeleton in `comp-build.md` §14) · `EDIT-PLAN.md` (generated event-log) ·
`PROJECT-LOG.md` · plus the master `.mkv` / `LOW BPS` / `EDIT` / `FINAL` mp4s and these folders
(canonical layout + full detail: **comp-build.md §10 + §13a**; the old separate `render-assets/` is
retired for new projects, Mike 2026-07-24):
```
raw/            camera masters ONLY          spine/          spine-prep chain (§13a letter naming)
assets/         MERGED sources + comp inputs (= the per-render --public-dir):
  title-slides/ · card-slides/               (the two slide types, PNGs + state variants)
  charts/ (Type 1 ANIMATED, png+html) · diagrams/ (Type 2 SYSTEM-DESIGN, png+html)
  receipts/ · img/ · vid/ · slide-sources/ (containers.html + driver) · transitions/ · spine.mp4
_previews/      render outputs + logs, NEVER inside assets/
```

## Non-negotiables (canonical copies cited above — do not violate)

- **No em dashes** anywhere (titles, captions, on-screen text) — persona rule.
- **Defumble** only via `../skills/defumbler/defumbler.md`; **desilence** only via
  `../skills/desilencer/desilencer.md` (one tool each, every track). Never single-threshold `silencedetect`.
- **Sync-safe `filter_complex` only** for every cut/concat (never the concat-demuxer A/V-drift method).
- **Never edit or delete the master `.mkv`**; deletions go to the Recycle Bin.
