# social-media — orchestrator routing table

_Auto-loaded every session. This is the **intent → command / where-to-look** map for the whole repo._
_For the human-facing overview see `README.md`; for why this file exists + the build plan see
`ORCHESTRATOR-PLAN.md`. Detail lives in `playbooks/` and each folder's own `SKILL.md`/`CLAUDE.md` —
**this file points, it does not duplicate. Canonical sources win on conflict.**_

## Pipeline (what feeds what)

A livestream re-encodes to a `LOW BPS` master, then fans out into **3 lanes** (full map: `playbooks/livestream-repurpose.md`).

```
INTAKE (ONE invocation): livestream → re-encode "LOW BPS" master → verticalize → transcribe
   ├─►(1) long-form   : desilence LOW BPS → schedule-tweets/longform/ → data/longs.json   (off LOW BPS, before verticalize)
   ├─►(2) vertical shorts: clip select → cut / tighten / caption / render → data/shorts.json
   └─►(3) repurpose   : tweets / threads / IG & YT posts (+ images) → data/*.json
                 all three feed ↓
   schedule-tweets/  (queues: data/*.json) → post_*.py → X · IG · FB · TikTok · Rumble · BitChute · YT
```

**Lanes 2 and 3 are SIBLINGS off the intake transcript, never parent and child — run them in
PARALLEL.** The transcript is produced by INTAKE (segment 1) and is a shared artifact; lane 2's own
work is segments 2-5 and lane 3's is segment 6. Lane 3's only precondition is its own
`repurpose/output/<batch>-lane3-plan.json`. Wording like "lane 3 runs off lane 2's transcript"
describes *which artifact*, NOT an ordering, and must never be read as one. (Mike, 2026-08-15, after
lane 3 was needlessly serialized behind lane 2 and burned wall-clock.)

## Capabilities → where to go

| You want to… | Read first | Playbook |
|---|---|---|
| Repurpose a whole livestream (the 3 lanes, end to end) | `playbooks/livestream-repurpose.md` | `playbooks/livestream-repurpose.md` |
| Turn a transcript into tweet/thread/IG/YT drafts | `repurpose/SKILL.md` | `playbooks/repurpose.md` |
| Generate images for posts (or any ChatGPT image: b-roll, one image to a path) | `repurpose/SKILL.md` (image section; the tools are the `chatgpt-image` plugin in the monkeystack repo, on here) | `playbooks/image-gen.md` |
| Post pending queued content to a platform | `schedule-tweets/skills/SKILL.md` | `playbooks/posting.md` |
| Make/render a vertical short or AI-persona video (Mike's likeness) | `video-creation/SKILL.md` · `video-creation/vertical-ai-persona/SKILL.md` | `playbooks/video.md` |
| Make a **Yuli y Ana** video (AI face + AI voice of two people who are NOT Mike; vertical OR longform) | `video-creation/yuli-y-ana/CLAUDE.md` (channel router: persona bible + which track each format inherits; longform runs the longform graph BY PATH, `--project video-creation/yuli-y-ana/media/<project>`) | `playbooks/video.md` |
| Make an **AI VOICE-OVER explainer** video (the `ai-engineering` track: Mike's CLONED voice reads the script over full-frame deck containers, no camera, nothing for him to record. That was the intention of this track, Mike 2026-11-27; used for the channel's first three videos so far. A video he records himself is NOT this track, even for the AI Engineering Simplified channel) | `video-creation/ai-engineering/CLAUDE.md` (track router + the channel's brief, title bank and series backlog; Remotion build `skills/remotion-explainer-build.md`; voice: the `higgsfield-voice` skill, toolkit `higgsfield` plugin) | `playbooks/video.md` |
| Source stock video b-roll (Envato Elements) | `video-creation/skills/envato-broll/SKILL.md` | `playbooks/video.md` |
| **Research a COIN** for any video, session or post (market snapshot, tokenomics + unlocks, on-chain, derivatives, peers, risks, and the PRODUCT'S OWN live usage numbers from its home page / `/v1/stats`; every track, same standard; a "NOT FOUND" needs a checked-list, a "not public" claim needs proof) | `video-creation/skills/coin-research/coin-research.md` (called by the `data-researcher` agent, longform-presentation `RESEARCH.md`, longform-discussion Flow B, `lane3-drafter`) | `playbooks/video.md` |
| Keep music + transitions VARIED across videos (what did the last videos use? what is fresh?) | `video-creation/skills/usage-ledger/usage-ledger.md` (`usage_ledger.py report`; the longform graph gates + records it) | `playbooks/video.md` |
| Use a kinetic-text EFFECT (a motion + sound + graphic device: keyword pop, side panel, lower-third band, list card, icon pop, subscribe close, the signature open, the caption line, the typewriter card, the stacked list, the statement, the text wall, the sparkle, the push slide, the versus stack, the spin cut + wave wall, the boxed words, the paper statement, the snap zoom, the camera wobble) or pick an effects THEME for a video / chapter ("Energetic" = `kinetic-text-2023`, "Halloween horror" = `halloween-2022`, "Elegant promo" = `elegant-promo-2022`, "Board camera" = `board-camera-2026`: one world and a camera that never cuts, with the music that carried it, "Electricity" = `electricity-2026`: lightning hits and a slow shake under documents, "Explainer" = `explainer-2026`: the real page of a piece of software on one calm board, a large pointer that clicks and types, "Robot lab" = `robot-lab-2026`: the robotics lab behind Mike, or his face in a circle; bluish light by default, "Documentary" = `documentary-2026`: a story told in scenes by a narrator who is never on screen, layered cut-outs with depth, with the music Mike picked it for, "Bright bands" = `bright-bands-2026`: the documentary's second look, for the part that explains how something works), or BROWSE every effect with play buttons | `video-creation/skills/effects-library/effects-library.md` (catalog `video-creation/assets/effects/library.json`; sounds stay in the SFX catalog; longform placement rules `video-creation/longform-edited/skills/overlays/overlays.md` §2) · dashboard `video-creation/assets/effects/browse/gallery.html` (rebuild: `python video-creation/skills/effects-library/scripts/effects_gallery.py`) | `playbooks/video.md` |
| Make a video's **thumbnail** from a saved example (no face, dark mode in the video's looks; 14 concepts + the code kit), or BROWSE the examples | `video-creation/skills/thumbnail-concepts/thumbnail-concepts.md` · browse `video-creation/assets/thumbnail-concepts/browse/gallery.html` | `playbooks/video.md` |
| Find/pick music for a video (or source new tracks) | `video-creation/skills/music-sourcing/SKILL.md` (§2c: PICK from the analyzed catalog `assets/music/library.json`, no listening; longform bed plans → `music-placement-strategist` agent) · too quiet: `skills/loudness/` | `playbooks/video.md` |
| Make a **livestream thumbnail** (composed in Python, never by an image model) | `video-creation/livestream-repurpose/thumbnail/thumbnail.md` (one `<date>-<slug>/` folder per stream, `build.py` on the shared `thumb_kit.py`) | `playbooks/video.md` |
| See / pause / reorder the VIDEO RUN QUEUE (one video-production run owns the machine at a time; the next starts on its own at a gate / done / failure; "pause the queue" for a meeting; "skip the queue" = `--skip-queue`), or render a longform Remotion comp by hand | `video-creation/skills/run-queue/run-queue.md` · `video-creation/skills/chunked-render/chunked-render.md` (every longform render = 1-minute resumable chunks + watchdog + desktop notifications) | `playbooks/video.md` |
| Give Mike a finished video's YouTube METADATA ("give me the metadata"): title, 2-sentence description (the first an open loop) + 2-3 hashtags, chapters, music code(s), the channel name + 1-2 "<channel> <topic>" keywords, 10 keywords + common misspellings | fill `media/<project>/yt-delivery.json` (fields + rules: the docstring of `video-creation/longform-edited/scripts/yt_delivery.py`), run `python video-creation/longform-edited/scripts/yt_delivery.py <project folder>`, paste the printed block exactly · any track (no MUSIC-PLAN: `chapter_stamps` + `music_track_ids`) · spec `video-creation/longform-edited/skills/comp-build/comp-build.md` §12a.5 | `playbooks/video.md` |
| Make the **LinkedIn version** of an AI Engineering Simplified video (STANDARD for every FINAL on that channel, any track, never the crypto channel: LinkedIn caps at 10 min, so cut in a pause at a real ending + a 10 s "Watch the full video on YouTube / @aiEngineeringSimplified" end card) | `video-creation/skills/linkedin-cut/linkedin-cut.md` (`linkedin_cut.py "<FINAL>" --list`, then `--cut-after "<words>"` -> `<FINAL stem>-LINKEDIN.mp4`; a FINAL under 10:00 uploads as is) | `playbooks/video.md` |
| Make the VERTICAL (9:16) cut of a finished longform video | run **`/vertical-repurpose <project folder>`** · canonical `video-creation/longform-edited/skills/vertical-repurpose/vertical-repurpose.md` | `playbooks/video.md` |
| Make a longform 16:9 video (slide presentation OR heavily-edited) | `video-creation/longform-presentation/longform-presentation.md` (FOUR formats, pick first; each has its own `media/<format>/` folder: deck-lecture · desilence-only · vscode-coding · standard: slide-deck lecture = defumble -> preset desilence -> transcribe -> **spotlight** render, `skills/spotlight/spotlight.md`, one deck container at a time cued to the narration, as-filmed head/tail stitched back · crypto-chart screen share = desilence only · **VS Code coding = NO edit, music only** `skills/music-bed/` + series thumbnail `skills/thumbnail/` · **deck screen share + a few overlays inside the deck area** = defumbler agent -> desilencer agent (preset) -> Mike's Enhance Speech -> transcribe -> `skills/card-overlays/`, ONE ffmpeg render, no Remotion; or SCRIPTED, chosen at the start: a light `SCRIPT.md` in the longform-edited screenplay's own format (`[COVER]` / `[SCREENSHARE]` lines, a `[SHOW]` line naming each card), cards built before he records, `skills/script/script.md`, v1 2026-11-14; a SCRIPTED video can also carry a CLIP MONTAGE (`[INSERT]`, other people's clips with their own voice, no names, no captions: `video-creation/longform-presentation/skills/clip-insert/clip-insert.md`) and a DRONE bed (`skills/music-bed/drone_bed.py`), both 2026-11-25; its optional EXTRAS, named by Mike at the start or asked for later, never built unasked: a vertical cut (`cover_runs.py --vertical`), a YT post, a short (`run.py short --project <the project folder>`, after the vertical, 2026-11-17), 2026-11-15) · `video-creation/longform-edited/longform-edited.md` (evolving, edit-driven) | `playbooks/video.md` |
| Make a **code-rendered whiteboard / explainer** video (Shapiro-class: VO only, no camera, no generated images, rough.js SVG kit in Mike's OWN style) or pick / lock the whiteboard STYLE | `video-creation/whiteboard/whiteboard.md` (2026-10-30 six-video research + the style picker: `python video-creation/whiteboard/scripts/render_styles.py` -> `video-creation/whiteboard/style-dashboard.html`; pick for the first demo = hand-drawn-with-hair vocabulary + paper-pastel pen, demos rendered `video-creation/whiteboard/demo/whiteboard-demo-paper-pastel.mp4` + `whiteboard-test2-horse-15to38.mp4` (the Shapiro horse-video beats re-drawn), Remotion kit `remotion/src/whiteboard/` in the Remotion repo beside this one (pen.ts, Sketch.tsx, vocab.tsx, farm.tsx); every other pen/vocabulary stays an option) | `playbooks/video.md` |
| Make an **animation-first "board" video** (Mike: "like Jesse Eckel's": ONE world of objects and a camera that never cuts, zooming in and out; never full-screen pages joined by a slide) | `video-creation/longform-edited/skills/board-camera/board-camera.md` (measure the reference, stills are parts not screens, a ~10 s motion test BEFORE the build, `motion_read.py --gate board`) · to SEE it: the effects dashboard's "Board camera" page, `video-creation/assets/effects/browse/board-camera/gallery.html` · a world is built by the **`board-builder`** agent | `playbooks/video.md` |
| Splice a third-party clip (its OWN voice) into a longform-edited video, or decide whether one belongs (considered on EVERY longform-edited video, NONE written down otherwise) | `video-creation/longform-edited/skills/clip-inserts/clip-inserts.md` (the graph owns the chain: DATA.md candidates -> screenplay `## CLIP-INSERTS` -> COVER-PLAN `clip_inserts` -> capture with audio -> bake -> comp) | `playbooks/video.md` |
| Defumble a recording (remove false starts/retakes, no clipped words) | `video-creation/skills/defumbler/defumbler.md` (canonical, track-agnostic) | `playbooks/video.md` |
| Desilence / tighten pacing (remove silence, rapid-fire) | `video-creation/skills/desilencer/desilencer.md` (canonical, track-agnostic; ALL tracks use it) | `playbooks/video.md` |
| Run the X reply-guy loop | `x-reply-guy/CLAUDE.md` | `playbooks/reply-guy.md` |
| Research things Mike can TALK about on the crypto channel (freeform recording over browser tabs he shares: articles, X posts, charts, downloaded clip sections), or scan an influencer's video into the ongoing "what to point out, and when" dataset | `video-creation/longform-discussion/longform-discussion.md` (Flow A = ingest a video · Flow B = a session; Mike gates the topic list before any download; `python video-creation/longform-discussion/scripts/discussion.py scan` = what is live now; an AI Engineering Simplified session is `"channel": "ai"`: slides + `code` tabs that open a repo file at a line; a running SERIES no one video owns, e.g. health and medical breakthroughs a month per episode from Jan 2024: `series/<name>/SERIES.md`, `discussion.py series <name>` = the next month) | `playbooks/video.md` |
| Work on the LinkedIn automation or find JOBS (the outreach lanes, the job radar, the job dashboard) | NOT in this repo since 2026-12-05: its own private repo beside this one, `C:\Users\mnede\Documents\Claude\linkedin-automation` (its `CLAUDE.md` is the router; open that folder to work in it) · **`/find-jobs`** here only points there | — |
| SCORE the clip-strategist (did a prompt change make its picks better?), read the record of every clip kept or killed at the 4b / 2nd gates, or REPLAY an old livestream transcript under the current prompt | `video-creation/livestream-repurpose/skills/clip-evals/clip-evals.md` (to LOOK at it: the dashboard's **Evals** page, `http://localhost:8766/evals.html`; `clip_evals.py list \| score \| replay --batch <b> \| missed \| why` (`why` = the reason a clip was killed, in Mike's words); the record `video-creation/livestream-repurpose/evals/clip-verdicts.jsonl` is written by the gates, append-only, committed, never recycled) | `playbooks/livestream-repurpose.md` |

## Quick commands (one-liners)

Prefix every command with `cd C:\Users\mnede\Documents\Claude\social-media &&` (bash cwd does not persist).

| Task | Command / pointer |
|---|---|
| **Repurpose a livestream (ALL 3 lanes, one command)** | `python video-creation/livestream-repurpose/graph/run.py batch --source "<recording>" [--lane3-brief "..."] [--clip-brief "..."]` · author `longform-meta.json` next to the recording first · exit 2 = Mike's gate, resume `run.py batch --batch <b> --resume --approve 4b\|2nd [--delete N,N] [--missed "MM:SS-MM:SS what it should have found; ..." \| --missed none]` (every verdict lands in the evals record) · `run.py status --batch <b>` any time · slash command **`/repurpose-livestream`** wraps this |
| **Make a longform-edited video (the LangGraph, 2026-09-17)** | `python video-creation/longform-edited/graph/run.py longform --project <name> [--brief-file <md>] [--constraints-file <md>] [--face-max N] [--enhance-speech on]` (the last = Mike's Adobe Podcast Studio pass: the graph drops `spine/<project> FINAL.wav` at GATE spine and remuxes the enhanced track back) · ONE StateGraph per video: pre-production -> spine -> plan -> build -> deliver, 5 HITL gates (screenplay · spine · plan · blueprint · draft); exit 2 = waiting on Mike, resume `--resume --approve <gate>`; steps not automated yet are artifact-aware placeholders (`--done <node>`), so the ORDER is the graph's, never prose · `run.py status --project <name>` any time · first video through it: `kaspa-vprogs` |
| **Vertical (9:16) cut of a DELIVERED longform-edited video** | `python video-creation/longform-edited/graph/run.py vertical --project <name>` · exit 2 = Mike's gate, resume `--resume --approve vertical` · output `<project>-VERTICAL.mp4` at the project root (not queued) · rules `video-creation/longform-edited/skills/vertical-repurpose/vertical-repurpose.md` |
| **Short (~30 s) cut of a delivered VERTICAL** | `python video-creation/longform-edited/graph/run.py short --project <name> [--seconds 30]` · NO gates: plans, builds and delivers in one run, Mike watches the delivered short after (2026-10-29) · output `<project>-SHORT-<N>s.mp4` at the project root (not queued) · the CTA is the shared take `video-creation/assets/vo/cta-watch-full.mp3` · rules `video-creation/longform-edited/skills/longform-to-short/longform-to-short.md` |
| **YT promo post for a LIVE longform-edited or longform-presentation video** (the optional last step: a square carousel in the video's own look, Mike's real picture on slide 1, queued by the channel the video is on: crypto -> `data/yt-posts.json`, AI Engineering Simplified -> `data/ai-yt-posts.json`, the dashboard's **AI YouTube Posts** tab, 2026-11-17) | `python video-creation/longform-edited/graph/run.py ytpost --project <name or presentation folder> --url <youtube link>` · NO gate: the queued `pending` row is the review; Mike's YT post run publishes the crypto queue; the AI queue posts with `python schedule-tweets/scripts/post_yt_community.py --channel ai` (its own `ai-ytbot-profile`, 2026-11-17) · the link is checked against the project title (a wrong link fails) · rules `video-creation/longform-edited/skills/yt-post/yt-post.md` |
| **Video run queue** (what runs / waits; pause for a meeting) | `python video-creation/skills/run-queue/run_queue.py status \| pause \| resume \| cancel <id> \| front <id>` · a run that must overlap: add `--skip-queue` to its `run.py` command · posting, LinkedIn, reply-guy, find-jobs never queue |
| Start dashboard (port 8766) | `python schedule-tweets/scripts/serve_dashboard.py` → http://localhost:8766 · left nav: **Social** (pending posts) · **LangGraph** (live LinkedIn lane state, node-by-node, + profile-view budget; read from the `linkedin-automation` repo beside this one) · **Evals** (the clip-strategist's score: every clip kept or killed at the gates, replays, noise) · detail `schedule-tweets/skills/dashboard.md` |
| Count pending across all queues | see `schedule-tweets/skills/pending-social-posts.md` |
| Post next YT Quiz ("post next YT Quiz" = post the single next `pending` entry, no preview, one attempt, then report) | `cd schedule-tweets && python scripts/post_yt_quiz.py` (queue `schedule-tweets/data/yt-quizzes.json`) · the only quiz poster (every JS file in `schedule-tweets/scripts/` was deleted 2026-11-22) · full procedure `schedule-tweets/skills/yt-post-quiz.md` |
| Move a finalized render batch into the queue | `python scripts/publish-shorts.py <batch> [--date YYYY-MM-DD] [--dry-run]` · detail `video-creation/PUBLISH-SHORTS.md` |
| Lint queue data (persona/format) | `python scripts/persona-lint.py [--file <path>] [--fix]` |
| **Find new topics** / refresh the Topic Radar dashboard | `python video-creation/topic-radar/build_dashboard.py` → open `video-creation/topic-radar/dashboard.html` · full procedure `video-creation/topic-radar/CLAUDE.md` (topic-finding doctrine: `video-creation/topic-radar/PLAYBOOK.md`) |
| **Find jobs** / refresh the Job Radar dashboard | **`/find-jobs`** (it points at the `linkedin-automation` repo, `C:\Users\mnede\Documents\Claude\linkedin-automation`: from that folder, `python skills/find-jobs/find_jobs.py run`; procedure + criteria in its `skills/find-jobs/find-jobs.md`) · uses the `li-bot-profile` Chrome: never alongside a LinkedIn lane |
| **Mike declares a video project complete: clear the video caches** (After Effects + Remotion; deletes NOTHING if another video is in progress) | `/clear-video-caches <project>` · `python video-creation/skills/cache-cleanup/cache_cleanup.py check \| complete <project> --note "..." \| run` · rules `video-creation/skills/cache-cleanup/cache-cleanup.md` |
| Recycle no-longer-needed assets | `python cleanup/cleanup.py --target all --dry-run` (ALWAYS dry-run first; targets: schedule-tweets / video-creation / logs-and-temp (run logs + tmp/ files over 30 days) / claude-sessions (Claude Code sessions not used for 14 days) / all) · detail `cleanup/cleanup.md` |
| Defumble a recording (map its takes) | `python video-creation/skills/defumbler/scripts/chunk_map.py "<recording>"` → read `<name>._chunkmap.txt` · full procedure `video-creation/skills/defumbler/defumbler.md` |
| Desilence a recording (tighten pacing) | `python video-creation/skills/desilencer/scripts/desilence.py "<defumbled>" --out "<out>" --split 18 --sil-pre 0.25 --sil-post 0.5` · full procedure `video-creation/skills/desilencer/desilencer.md` |
| Desilence a **longform-presentation** recording (track preset: 800 ms min-silence, 300 ms left between sentences = 200 ms after the sentence + 100 ms before the next, pinned in code; DECK LECTURES (`media/deck-lecture/`) default to 500 ms between sentences = 300 + 200, and 900 ms at each slide change found in the picture, Mike 2026-11-08) | `python video-creation/longform-presentation/skills/desilence/desilence_preset.py "media/<format>/<project>/<master .mkv or DEFUMBLED>" [--dry-run]` → `<project> EDIT.mp4` + `.map.json` (no LOW BPS pass for a no-deck deliverable) · policy `video-creation/longform-presentation/skills/desilence/desilence.md` |
| **Music under a VS Code coding video** (longform-presentation format 3: no edit, intro sting 0 -> -40 dB from 0:00 + random elevator bed after Mike's cue line, -32 dB, remix-looped, end-aligned, picture stream-copied) | `python video-creation/longform-presentation/skills/music-bed/music_bed.py "media/vscode-coding/<p>/raw/<timestamp>.mkv" --cue-phrase "<his cue words>" --out "media/vscode-coding/<p>/<p> FINAL-v1.mp4" [--track <id>] [--dry-run]` · procedure `video-creation/longform-presentation/skills/music-bed/music-bed.md` · thumbnail `video-creation/longform-presentation/skills/thumbnail/thumbnail.md` |
| **Spotlight-render a longform-presentation DECK recording** (one container at a time cued to the words, a `chapter_pause` breath before every chapter card, EDIT head/tail kept) | after the spine is final + transcribed: `python video-creation/longform-presentation/skills/spotlight/cue_scenes.py "media/deck-lecture/<p>/<p>.scenes.json" --words "media/deck-lecture/<p>/<p> EDIT.medium-words.json" --edit "media/deck-lecture/<p>/<p> EDIT.mp4" --emit-ts C:/Users/mnede/Documents/Claude/remotion/src/<Comp>Data.ts` → `render_spotlight.py --project ... --comp <Comp>` (parts, detached) → `stitch.py --edit ... --project ... --out "<p> FINAL-v1.mp4"` · a FIX ROUND = `splice.py --prev-resolved <saved resolved.vN.json> --prev-final "<p> FINAL-vN.mp4" --out "<p> FINAL-vN+1.mp4"` (re-renders only the moved windows, never the whole middle) · procedure `video-creation/longform-presentation/skills/spotlight/spotlight.md` |
| **Overlays INSIDE the deck area of a screen-share spine** (longform-presentation format 4 "standard": a few moments, one overlay each = a deck card, a system-design chart still, an animated chart clip or a whiteboard beat clip, only over the deck area; Mike's webcam + the CTA stay visible at full size (2026-10-31; FREE TALK only: a SCRIPTED video's covers hide them by design, `video-creation/longform-presentation/skills/script/script.md`); audio stream-copied, no video comp, no draft) | `python video-creation/longform-presentation/skills/card-overlays/card_overlays.py "media/standard/<p>/overlays/cards.json" [--step pages\|shoot\|render\|qa]` · spec + card bodies + agent briefs in `media/standard/<p>/overlays/` · procedure `video-creation/longform-presentation/skills/card-overlays/card-overlays.md` |
| **Vertical (9:16) cut of a SCRIPTED presentation video** (an extra, only when Mike asks for it: the same cues at 1080x1920, a vertical card set in `assets/vertical/`, screen-share scenes re-stacked as slide over webcam; the 16:9 files untouched) | `python video-creation/longform-presentation/skills/card-overlays/cover_runs.py "media/standard/<p>/overlays/cues.json" --vertical [--step check\|build\|render\|qa] [--deck-rect x,y,w,h] [--cam-rect x,y,w,h]` -> `<p> VERTICAL-v1.mp4` + the layout proof in `_qa/` (open it) · rules `video-creation/longform-presentation/skills/script/script.md` "The extras" · a free-talk FINAL is re-stacked whole (`card-overlays.md`, "The vertical cut") |
| **A whiteboard BEAT inside a video** (15 to 30 s hand-drawn SVG scene, rough.js kit, cued to Mike's words; both longform tracks) | brief -> shared **`whiteboard-builder`** agent (Fable/max; designs, authors kit objects, writes the Remotion scene comp at the canvas size, still-frame QA) -> `visual-qa` -> `chunked_render.py --comp <Comp> --no-audio` -> composite (standard format: `kind: clip` card; SCRIPTED standard: a `whiteboard` card kind, `assets/whiteboard/<id>.mp4`, 2026-11-25; longform-edited: a `whiteboard` cover row) · contract `video-creation/skills/whiteboard-beat/whiteboard-beat.md` · the kit + style decisions `video-creation/whiteboard/whiteboard.md` |
| Remove ONE anomalous sound burst (throat-clear/cough/click between two words) | `python video-creation/skills/burst-removal/scripts/burst_profile.py "<file>" <start> <end>` to find the silence troughs, then cut end-of-word-A → start-of-word-B · full procedure `video-creation/skills/burst-removal/burst-removal.md` |

## Global hard rules (authoritative copies live where cited — do not violate)

- **Never write anything to D: (Mike, 2026-11-08).** D: is a removable drive he often has unplugged. No scratch,
  renders, bundles, staging, backups or work dirs there; use C: (the project folder or `%TEMP%`) and free space on C:
  instead. Reading his own source assets from `D:\Dropbox\...` is fine only when he says it's plugged in.
- **Every change reaches master through a pull request (Mike, 2026-12-10).** Branch in a worktree, review it
  yourself, push, `gh pr create`; `claude[bot]` reviews it; fix or answer its findings; then the session merges and
  fast-forwards the main checkout. Only pipeline output (queue data, run records) is committed straight to master.
  Flow: `playbooks/pull-requests.md`; the counts: `python scripts/pr_stats.py`.
- **Where files go (Mike, 2026-11-09).** One video's files go in its project folder; shared files and a tool's
  throwaway diagnostics in `video-creation/cache/<tool>/` (the path: `video-creation/skills/cache_path.py`); never the
  repo root, a `skills/` folder or D:. A Chrome profile lives only in `%LOCALAPPDATA%\Google\Chrome\<name>-profile`
  (quote Windows paths). The rules: `.claude/file-placement.json`, enforced at every commit and turn end by the
  toolkit's `file-placement` plugin (`scripts/check-file-placement.py` runs it); detail in
  `video-creation/cache/README.md`.
- **Sequential posting only** — never run two posting scripts in parallel, for any reason. (`schedule-tweets/skills/SKILL.md`)
- **One attempt per posting script** — if it seems stuck, READ THE LOG; never relaunch (shared Chrome profiles collide and kill the in-flight post).
- **YouTube Shorts are posted via the API ONLY** (`python -u scripts/post_yt_short_api.py`). There is **NO Playwright/browser fallback** — the old browser uploader was deleted 2026-11-22 and none may be rebuilt, do NOT re-encode to dodge an upload-size limit, do NOT improvise. If the API fails (e.g. `invalid_grant` = expired OAuth token, which needs Mike to re-auth), mark it failed and **report it at the end of the run.** A failed step is reported, never worked around. (`schedule-tweets/skills/yt-post-vertical.md`)
- **No em dashes** in anything written to a queue file (titles/hooks/captions) — use comma/period/colon. (persona)
- **Never auto-retry a "failed" reply-guy entry** — it usually already posted; retry = duplicate. (`x-reply-guy/CLAUDE.md`)
- **Every image is unique** — never reuse an image_id/file across posts. (`repurpose/SKILL.md`)
- **Seedance video = 480p ONLY, never higher — HARD RULE, no exceptions.** Every Higgsfield Seedance generation (`seedance_2_0`: image-to-video, talking-head, lip-sync, AND every test/probe/throwaway) MUST pass `--resolution 480p`. Never omit it (the model default is higher) and NEVER use 720p or 1080p. Remotion upscales 480p → 1080×1920 for FREE, so higher res buys nothing and only burns credits: 480p=33cr vs 720p=49cr vs 1080p=99cr. 720p tests already drained most of a balance once (2026-06-15). If a single finished clip genuinely needs more detail, STOP and get Mike's explicit OK first. (`video-creation/vertical-ai-persona/SKILL.md` §3)
- Edit `data/*.json` with **Python (`json.dumps(..., ensure_ascii=False)`, the file read and written as UTF-8), never PowerShell `ConvertFrom/To-Json`** (mangles emoji). Node did this job until 2026-12-05; the queue-reset snippets in the posting docs are Python now.
- **Python-first for NEW code (Mike, 2026-07-23).** This is a Python repo: write any new standalone script/tool in Python whenever Python can do the job — browser automation included (Playwright's Python API is fully capable; the existing JS browser scripts are historical convention, not a constraint). JavaScript ONLY where structurally required: Remotion compositions (React/TS, no alternative), plus the few files that run in a browser page or in After Effects. The two JS subsystems this rule once allowed are gone from this repo: `x-reply-guy` is all Python since 2026-12-05, and `linkedin-automation` moved out to its own repo the same day (its JS is frozen there, then ported). **`schedule-tweets/scripts/` is no longer one of them: it is Python only since 2026-11-22 (Mike: "we should not have any js files in that folder"), every poster and check tool there is a `.py` file run with `python -u`, and no `.js` file may be added to it.** Endpoint = **all-Python except Remotion**, reached in this repo on 2026-12-05. (`ORCHESTRATOR-PLAN.md` §"Phase 2 direction chosen", 2026-07-23.)
- **Defumble ONLY via `video-creation/skills/defumbler/defumbler.md`** — never cut fumbles from a whole-file Whisper transcript or word timestamps (it HIDES retakes and DRIFTS → missed fumbles + clipped words; failed silverscript 3x). Always: chunk-map → cut only inside silence → get Mike's text cut-plan approved BEFORE rendering. `detect_fumbles.py`/`audit_coverage.py` are diagnosis only.
- **Desilence ONLY via `video-creation/skills/desilencer/desilencer.md`** (the ONE tool, `desilence.py`, every track) — NEVER write a new silence script or use single-threshold `silencedetect` (it clips words / misses clean pauses). Detection is dual-threshold RMS (silence <−57 dB, audio >−52 dB) + 8 ms declick; those thresholds are the fixed method, the **min-silence duration is the only knob**. Defumble first (separate step), then desilence the master.
- **Every longform Remotion render is CHUNKED + WATCHED, and every video run is QUEUED + SUPERVISED (Mike, 2026-10-27).**
  Renders go through `video-creation/skills/chunked-render/`, never a direct `npx remotion render`
  (`scripts/check-remotion-render.py` fails on one; livestream shorts exempt). Runs take the machine-wide turn
  (`video-creation/skills/run-queue/`, which re-drives a failed node once, then tells Mike); never hand-roll a "wait
  for the other session" launcher.
- **The shared assets folder is NEVER a Remotion public folder (Mike, 2026-12-09).** Remotion copies the whole
  `--public-dir` into every render, and `video-creation/assets` is 18 GB: name the video's own small folder. Two guards
  refuse it (`remotion.config.ts` in the Remotion repo, `check_public_dir` in `scripts/sibling_repos.py`): never remove
  or bypass them. The Remotion repo: `C:\Users\mnede\Documents\Claude\remotion`, found with `remotion_dir()`.
- **Livestream shorts render ONCE at full quality, no draft (Mike, 2026-10-05).** `render_short.py full` has no draft
  mode (crf 18 pinned in code); a QA defect is fixed with `render_short.py splice --frames A-B` or `audio`, never a
  second full render unless the defect is clip-wide
  (`video-creation/livestream-repurpose/skills/remotion-shorts-build/SKILL.md` row 7).
- **Foundation first, and written to be read cold (Mike, 2026-12-04).** Anything written for Mike to say out loud or to
  learn from (a script, a screenplay line, a system-design doc, an answer in chat) opens with the foundation: what the
  thing is, what the system HAS and HOW MANY (counted from the code or the record), and only then the detail. A spoken
  line is written the way he talks, never a page-style sentence he has to stop and decipher. The rule, with his own
  rewordings as the examples: `persona/persona.json` -> `spoken_voice.written_for_the_ear`. Its gates: rule 20 of
  `video-creation/longform-edited/skills/doc-reference/lint_screenplay.py` (a FAIL in the scripted presentation gate), and
  the COLD READ by a fresh agent before a script reaches him
  (`video-creation/longform-presentation/skills/script/cold-read.md`). Why: he recorded 9 chapters of a script he had to
  decipher, and learned on day 2 that the system has ONE eval, on 1 of 7 agents, because nothing had ever said it.
- **The blast-radius plugin enforces part of these limits** before each tool call (`.claude/blast-radius.json`, 2026-12-17):
  force pushes and writes to D: are refused for everyone; posting, the pipelines, renders, spending and pipeline data
  only for the kitchen's agents, so Mike's own sessions run them as before.
- **Code design: four of the five SOLID rules (Mike, 2026-12-20).** New code, and the part of old code a change
  touches: (1) one job per function and module (reading files, calling a service and deciding are separate
  functions); (2) a new case doesn't grow an `if/elif` on a kind string (a handler table, or a function passed in);
  (3) a subclass or wrapper takes what its parent takes and passes the rest on (`**kwargs`); (4) a function takes only
  the values it uses (`project_dir`, not the whole state; a LangGraph node takes the state by design, its helpers
  don't). Dependency inversion is left out on purpose. Old code that breaks them is fixed as roadmap item D6.

## Persona
All voice / terminology / brand rules: **`persona/persona.json`** (single source of truth). Read before drafting any content.

## Orchestrator status
**Phase 2 BATCH ORCHESTRATOR IS BUILT (2026-09-10)** — `video-creation/livestream-repurpose/graph/batch_graph.py`,
invoked as **`python video-creation/livestream-repurpose/graph/run.py batch --source "<recording>"`**.
ONE invocation owns all three lanes: intake → Lane 3 launched CONCURRENTLY (its own process:
lane3-drafter agent → repurpose graph → visual-qa) → Lane 2 (clip-strategist → cut → **4b HITL
interrupt** → tighten-strategists → tighten → **2nd-review HITL interrupt** → finish → remotion-builders →
publish) → join Lane 3 → verify. Judgment steps spawn HEADLESS agents (`claude -p --agent`) and are
verified from disk. It **refuses DONE while any lane is pending**, and every segment report + `run.py
status --batch <b>` prints the BATCH LANES footer. Exit 2 = waiting on Mike; resume with
`run.py batch --batch <b> --resume --approve 4b|2nd [--delete N,N]`. Per-run overrides ride in as
`--lane3-brief` / `--clip-brief` (persisted on the batches.json entry). `--until 4b|2nd|finish|build|publish`
scopes Lane 2 (Lane 3 still runs to done).
**HARD RULE (Mike, 2026-09-10, after Lane 3 of batch `kaspa` was never started by hand):** a livestream
batch is driven by `run.py batch`, never by hand-invoking segments one at a time. Hand-running a
single segment is for repairs only, and the footer it prints tells you what is still pending.
History + design: `ORCHESTRATOR-PLAN.md` (Phase 2 ledger).

### Advisor/executor model routing (authoritative — self-contained, no memory needed)
The pipeline runs on an **advisor/executor split**, so any fresh checkout behaves the same:
- **Executor / orchestrator = the Opus main loop.** It holds the shared context and the task list,
  runs the mechanical pipeline and Lanes 1 & 3 inline, and executes the plans the subagents return.
  The reusable entry point is the slash command **`.claude/commands/repurpose-livestream.md`**
  (`model: opus`, `effort: medium`) — path is the only arg, trailing text = per-run overrides.
- **Specialist subagents live in `.claude/agents/`**, each a single Mike-reviewed slice, versioned with
  the repo. Two kinds, split by whether the slice is judgment or execution:
  - **Fable/max advisors (read-only, return a JSON plan):**
    - **`clip-strategist.md`** — selects shorts from the transcript, scatter-gathers segments scattered
      across the stream into one short (Lane 2 / Phase 3-4).
    - **`tighten-strategist.md`** — authors the Phase 5 tighten removal spans for a clip.
    - **`longform-edited/transition-strategist.md`** — authors the whole `TRANSITIONS.md` plan from the
      CUE-SHEET/EDIT-PLAN placement + the `assets/transitions/library.json` meta: assigns every scene
      change across the 3 buckets AND strategically reserves the library's MELT (transform/reform) and
      SPIN (new-facet turn) families for the marquee diagram/chart reveals (text containers stay quiet).
  - **Executor agents (build/capture assets or code, self-QA, Mike gates). Tier per Mike's rule
    (2026-07-24): formulaic execution = medium · diligence-heavy mechanical = sonnet/xhigh · design
    judgment = max:**
    - **`remotion-builder.md`** — builds ONE short's Remotion composition + render (Phase 7). opus/xhigh
      because the composition code is bug-sensitive (frame math, overlay collisions).
    - **The longform-edited ASSET FACTORY (`.claude/agents/longform-edited/`, added 2026-07-24):**
      `slide-builder` (opus/medium, title+card slides off the locked stylesheet) · `chart-builder`
      (opus/max, system-design chart stills + animated-chart design states/specs) · `receipt-capturer`
      (sonnet/xhigh, verified real-site captures/recordings) · `envato-sourcer` (opus/medium, b-roll
      clip picking + canonical download tooling) · `image-gen` (sonnet/xhigh, ChatGPT browser-pipeline
      images). All five outputs gate through `visual-qa` before Mike.
- **The full agent registry IS `.claude/agents/`** (`shared/` = track-agnostic spine-prep/QA:
  defumbler, cover-blackout, desilencer, burst-removal, transcriber, captions-builder, visual-qa, plus
  **`whiteboard-builder`** (Fable/max, 2026-10-31: designs + builds ONE whiteboard beat for either longform track);
  `longform-edited/` = the strategists + asset factory + **`board-builder`** (Fable/max, 2026-12-20: builds ONE
  board world; the session dispatches it)). When planning any phase, check the registry
  before doing the work inline — these agents exist so slices are NOT hand-rolled in the main loop.
- **Fable allowance fallback is AUTOMATIC, for EVERY Fable agent (Mike, 2026-09-14; all spawners, 2026-10-10):** an
  agent that dies on the Fable-limit message is respawned ONCE with `--model opus` by the toolkit's one launcher
  (`monkeystack/plugins/headless-agent`, `run_with_fallbacks`). Every headless spawner, new ones too, goes through
  it; **`python scripts/check-fable-fallback.py`** proves it (run it after touching a spawner). The main loop does the
  same for Agent-tool dispatches (`model: opus`) without asking. Never stall a run on the Fable quota. Re-drive a
  failed batch with a fresh `run.py batch --batch <b>` (nodes are redo-safe); `--resume` is for gates.
- These ARE allowed and versioned on purpose; they are NOT the deferred DAG automation (no auto-spawning
  fleet). Rule of thumb: judgment slice -> Fable/max advisor; intricate execution slice -> Opus/high executor.
