# todo/: project log

_What this folder is for: ideas and to-dos from any source (work demos, the AI Engineering Simplified channel, things
to fix or build in this repo for ourselves). An idea can fan out into any part of the repo. **A new chat session should
read this file first**, then the file for the area it's working on (table below)._

_Started 2026-11-17 from one long chat that ran 2026-11-06 to 2026-11-17. Add a dated entry when something is decided
or finished, and move items between "Open" and "Done" instead of rewriting history._

**This file is committed, and the repo is public.** Details from the work demos (people, internal tools, the company's
code) stay in `demos/`, which is gitignored. Here they are only summarized.

## Where things live

| Area | Read | Public? |
|---|---|---|
| AI Engineering Simplified: topic backlog, engineering gaps, video ideas | `aiEngineeringSimplified.md` | yes |
| Documentary-style video ideas for the crypto channel (six, none picked; 2026-12-27) | `DOCUMENTARY-VIDEOS.md` | yes |
| Ideas from work demo recordings (19 ideas, top three marked; 18 is Mike's pick of 2026-11-18) | `demos/ideas.md`, `demos/README.md` | **no**, gitignored |
| What each work demo showed | `demos/demo-notes.md` | **no** |
| Demo recordings kept on purpose (meeting D, 2026-11-18) | `demos/recordings/` | **no** |
| Our own code review agent (notes from a work reviewer's repo, do / don't lists) | `demos/code-review-agent/code-review-agent.md` | **no** |
| FinOps X recommendations doc (recreated) | `demos/finops-x-recommendations/` | **no** |
| Scripts for processing silent screen recordings (frames, OCR, stitching) | `demos/tools/`, recipe in `demos/README.md` | **no** |
| Shared toolkit: reusable skills out of this repo into one Claude Code plugin (plugin, not MCP; the audit, the Remotion repo; 2026-12-08) | `SHARED-TOOLKIT.md` | yes |
| Slimming the root CLAUDE.md (37.7 KB, loaded into every session here; 2026-12-08) | `SLIM-CLAUDE-MD.md` | yes |
| The clip-strategist eval score layer | `video-creation/livestream-repurpose/skills/clip-evals/clip-evals.md` | yes |
| System-design diagrams (Excalidraw, outside this repo) | `C:\Users\mnede\Documents\Claude\system-design\` (`livestream-evals/`, `simple-web-architecture/`) | outside the repo |

## Timeline (what happened, in order)

**2026-11-06: channel topics and this folder.**
- Asked which engineering concepts the channel hasn't covered yet (already covered: evals, guardrails, inference,
  LangGraph). That turned into `aiEngineeringSimplified.md`: 5 engineering gaps in the repo and 9 video ideas.
- Recalled what the evals video promised on camera: the eval score layer ("what I'm building next").
- Drew the evals flow as an Excalidraw diagram in the `system-design` folder. The viewer was changed to one port with a
  folder per diagram, instead of one port per diagram.
- First work demo recording tested: no need to maximize the window to record. `demos/` was made gitignored.

**2026-11-06 to 11-09: repo hygiene (security and identity).**
- Months of work were on a branch called `transitions-library`, so nothing counted on Mike's GitHub graph. It was merged
  and deleted. Rule since then: short-lived `type/topic` branches, merged into `master`.
- `linkedin-automation/` (it held LinkedIn members' records), an ElevenLabs Chrome profile and a music-search key were
  found in the public repo. All were purged from history and are ignored now.
- 2026-11-09: Mike deleted and recreated the GitHub repo with rewritten history. Every commit is now `CodeMonkey Mike`
  with the GitHub no-reply email. Old commit links are dead.
- New rules: **nothing is ever written to D:** (removable drive), and **where files go**: one video's files in its project
  folder, shared or throwaway files in `video-creation/cache/<tool>/`, enforced by `scripts/check-file-placement.py`.
  Stray folders like `_bad_transcript_kcc20/` and old chart data were cleaned out.

**2026-11-12 to 11-16: work demos mined for ideas** (details in `demos/`).
- Six recordings from three demo meetings were transcribed and turned into `demos/demo-notes.md` (12 demos) and
  `demos/ideas.md` (sorted by where each idea fits: this repo, the crypto site, the members area, a channel build, a
  talk-only topic). The videos were deleted after the notes were checked.
- 2026-11-12: Mike asked about a "what you missed" digest of the crypto community's Discord chats. Added as an idea,
  questions left open.
- 2026-11-13 and 11-16: two silent screen recordings of a work code-review agent's repo, plus two real review comments.
  Goal: our own code review agent for our GitHub repos. Documented only, not started.
- 2026-11-16: Mike's own "FinOps X 2026 Recommendations" document was recreated from a recording and became idea 17
  (video angles, and two parts that fit our repo: cost per agent and per video, and a cost estimate at the plan gate).

**2026-11-13 to 11-16: the eval score layer, built** (off camera, Mike's choice; branch `feat/clip-evals`, merged).
- Every clip kept or killed at the livestream gates (4b and 2nd) is recorded with the prompt version, in the
  append-only `video-creation/livestream-repurpose/evals/clip-verdicts.jsonl` (committed, never recycled).
- `clip_evals.py`: `list`, `score` (precision per prompt version and model), `replay --batch <b>`, `missed` (recall:
  `--missed "..."` on a gate approval), `why` (the reason a clip was killed, added 2026-11-15).
- Backfill: 168 records from 20 old batches.
- Noise runs: the same prompt replayed on the same transcripts scored differently run to run (100% on one run, 83.3% on
  the next). So a prompt change only counts when it moves the score by more than that.
- The dashboard got an **Evals** page (`http://localhost:8766/evals.html`), with replay listed there as an available
  option (Mike: he probably won't use it, but wants it visible).
- First real run: batch `peach` (2026-11-16). All clips approved, one missed topic named.
- Finding: 11 of the 17 backfilled kills were one half of a full / impact pair where the other half was kept.

**2026-11-16 to 11-17: the clip-evals video** (AI Engineering Simplified; project
`video-creation/longform-presentation/media/standard/clip-evals/`).
- Track chosen: longform-presentation, standard format, **scripted** (its first real run). One video, any length.
- The script format was changed to match the longform-edited screenplay (`[COVER]` / `[SCREENSHARE]` tags, `[SHOW]`
  lines) after Mike couldn't read the first draft. The parser, lint and docs changed with it.
- Approved, recorded (67 min raw), edited to 18:22. Delivered:
  - `clip-evals FINAL-v1.mp4`
  - `clip-evals FINAL-v1-LINKEDIN.mp4` and `clip-evals VERTICAL-v1-LINKEDIN.mp4`, both 8:59 (the vertical is the one for
    LinkedIn this time)
  - `clip-evals-SHORT-30s.mp4`
  - `thumbnail/clip-evals-thumb.jpg` (text "Eval Harness")
  - `YT-DELIVERY.md`
- Title: **"Evals in Production: Turning Human Verdicts Into a Score"**. Suggested short title: "Same Prompt, Same
  Model: 100% Then 83.3%".
- Lessons that became rules: a screen-share scene always shows content beside the webcam (paint the deck area if it was
  recorded empty, never ask); extract the WAV of a batched-desilenced edit with `aresample=async` or it drifts.

**2026-11-17: the longform-presentation track got a short.**
- The longform-edited short lane now accepts a presentation project:
  `python video-creation/longform-edited/graph/run.py short --project "<project folder>"`. It's the same lane, not a
  copy. It was tested by reproducing the clip-evals short byte for byte.
- The YouTube-post lane no longer mistakes a `-LINKEDIN` file for the FINAL.

**2026-11-17: clip-evals is live, its short is approved, and the AI channel got its own YouTube-post queue.**
- The video is live on AI Engineering Simplified: https://youtu.be/U26NDilqCDo
- Mike approved the short (`clip-evals-SHORT-30s.mp4`).
- The YouTube-post lane (`run.py ytpost`) now picks its queue by the channel the live video is on, for a longform-edited
  or a longform-presentation video: the crypto channel stays on `schedule-tweets/data/yt-posts.json`, AI Engineering
  Simplified goes to the new `schedule-tweets/data/ai-yt-posts.json`, shown in a new dashboard tab, **AI YouTube
  Posts**. Nothing posts that queue yet: Mike posts by hand. The cleanup tool scans the new queue too.
- First test, clip-evals: `ai-yt-post-2026-11-17-clip-evals-video` is queued (`pending`), 10 slides, every number
  checked against the final transcript, visual-qa PASS. The first build failed QA on the face (a narrow crop of the
  Python-video picture), so the picture is now used full width with that video's title cleared from the blue backdrop
  in code (`clip-evals/thumbnail/yt_post_face.py`; Mike's pixels unchanged), and two image slides became text rows.

**2026-11-17: one agent per decision, plain code for the rest (a design talk about the livestream graph).**
- Mike asked why the clip-evals slide "Six agents work inside this graph" has no desilencer. The livestream batch graph
  removes silence in code (`desilence.py` at the lane's fixed setting). There is nothing to decide there, so an agent
  would only add time and tokens.
- The shorts' ChatGPT b-roll has no agent of its own either: each clip's `remotion-builder` writes the image prompts,
  runs the generator (`repurpose/gen_batch.py`) itself and judges its own images.
- The design rule from that talk: one agent per decision, plain code where there's nothing to decide. By that rule the
  images should be their own step. Keeping them inside the builder has cost us:
  - a build that quit: on archie-promo (2026-09-24) a builder found another one using the ChatGPT browser, said "I'll
    continue when it finishes" and exited. The fix is only a line in the builder's prompt.
  - no independent check: in the batch graph, visual-qa opens only Lane 3's images, where it caught ChatGPT inventing
    chart numbers (batch `johnny`).
  - the wrong price: the image work runs at the builder's Opus / xhigh tier, while `image-gen` runs on Sonnet.
- The cost, accepted: two builder runs per clip, the BROLL-PLAN becomes a file one agent hands the other, and a builder
  that dislikes an image sends it back instead of redoing it.
- Decided: build it the next time Mike has a livestream to process (Open, "Livestream pipeline").

**2026-11-18: a fourth demo meeting, kept as a video** (details in `demos/`, private).
- Two recordings of one meeting were joined into one MP4 with a repeated 24 s cut out: 36:52, 92 MB instead of 1.9 GB,
  screen text still readable. Mike asked to keep this one, so it's in `demos/recordings/` (gitignored) and the D:
  originals weren't touched. Transcript in `demos/transcripts/2026-11-18.txt`, 18 screenshots, notes as demos 13-15.
- Three demos: an AI tools portal (give a license back, no double requests, your own usage), a workflow that upgrades
  a self-hosted app with an agent reading the release notes, and a Claude Code skill that reviews **how the person
  prompts** from their local session logs (Mike's favourite).
- Became ideas 18 and 19 in `demos/ideas.md`, plus an addition to idea 8 (members area). Video idea 10 in
  `aiEngineeringSimplified.md`.

**2026-11-18 to 11-19: the image-agent split, built and run live on batch `ripping`.**
- Built before the build step of that batch (`_build_clip` in the batch graph): the builder plans and stops, the
  graph takes the ChatGPT browser lock in code, `image-gen` generates, visual-qa checks, the builder builds.
- Live result, 7 shorts, all built with PASS gates and staged (no long-form, every clip under 60 s by Mike's brief):
  - First image check: clips 2 and 5 passed, five failed. After one fix round clips 3 and 4 passed. Clips 1, 6 and 7
    failed twice and their builders remapped the beat (two code-drawn cards, one base-showing beat, one cover made
    from a crop of another image). Nothing shipped with a failed image.
  - What the independent check caught: a made-up brand label on a tool (clip 3), a cartoon face added to the
    Ethereum coin (clip 4), a satchel and bedroll the model invented on the Pieverse mascot in all five images of
    clip 6, and subjects placed where the content-zone crop cuts them (clips 1, 6, 7).
  - Time: the build ran 21:56 to 02:34 (4 h 38 min, three clips at a time). The ChatGPT browser was busy for about
    3.9 h of it: 168 min for the first rounds (about 4 min an image) and 67 min for fix rounds. The builder's plan
    stage takes about 4 min a clip, its build stage 20 to 30 min.
  - No builder waited on the browser lock or quit, the failure the split was built to end.
- One change after the run: a re-driven batch no longer regenerates images for a clip that already used its two
  rounds; it resumes at the fix round or goes straight to the build.
- Found by a builder, fixed the same night: clip 7's out point sat inside the word "unemployed", so the short ended
  on "find yourself unem". The cut was moved to the dip after the word (1739.17 to 1739.45), the clip re-tightened
  alone (`tighten_clips.py --only`), rebuilt and re-staged; the old version is in the clip's `_qa/pre-recut/`.
- The text and image lane's drafter listed Bitcoin and Solana as missing references and drew them as blank coins.
  Mike: "solana and bitcoin are common. there is no need for their images". The drafter's rule now names well-known
  brands and asks for the real logo; the two tweet images were regenerated.

**2026-11-23: three video skills and the Topic Radar builder moved to Python** (commit `43717ee5`, on `master`, pushed).
- Mike picked four folders for the day: `higgsfield-voice`, `elevenlabs-lipsync`, `music-sourcing`, `topic-radar`. 41 JS
  files and one shell script went; 34 Python files replace them. The work was done in a separate git worktree, because
  a livestream batch (`evaa-pieverse`) was building on `master` in the main folder the whole time.
- Not everything was ported. Three Higgsfield scripts tied to the page layout before 2026-10-17 and five Soundstripe
  probes from the 2026-06-04 mapping were deleted; each is listed, with the reason, in its skill doc.
- Each port was compared with the JS before the JS was deleted. The Topic Radar page came out byte for byte the same
  (that day's live data, and stress inputs). The script-match gate, Soundstripe search and the playlist steps gave the
  same results. The Higgsfield and ElevenLabs probes, fetches and gates behaved the same on the live sites.
- Two bugs in the ports, caught by the live runs and fixed: the Soundstripe `download` command crashed before it started
  (an event handler written in a form the Python browser library rejects), and the ElevenLabs login helper quit at
  once when run with no keyboard.
- Three scripts whose JS had quietly stopped working do work again: `_generate.py` (Higgsfield stopped mounting the
  audio element it waited for), `_grab_recent.py` (ElevenLabs moved the renders off the Assets page) and
  `_login_probe.py` (the site's "Login" button is "Get started" now).
- **Still to prove live, and each needs Mike:** the Higgsfield Generate step (the `hfbot-profile` is logged out of
  Higgsfield and of Google, and it spends credits), ElevenLabs `--generate` (spends the video allowance), and a real
  Soundstripe download (signed out: `python video-creation/skills/music-sourcing/scripts/soundstripe.py login`). The
  download's mechanics passed against a local stand-in for the site. Details: the "2026-11-23" section of each skill doc.

**2026-11-27: the 4 shorts build steps became real LangGraph nodes** (commit `e37c9012`, on `master`, pushed).
- `lane2_build` was one node that ran plan, images, image check and build as plain Python in thread pools. The 4 steps
  are now the nodes of a `clip_build` subgraph, one run per short, fanned out with `Send` (map-reduce). The image
  check's retry is a conditional edge back to `images`, and `lane2_build_join` fans back in and verifies every short from
  `progress.json`. A subgraph, not 4 nodes in the batch graph: with super-steps, every short would wait for the slowest.
- The scheduling did not change (up to 4 shorts in steps 1 to 3, 2 builds, remakes first). LangGraph's
  `max_concurrency` is one number per run, so the two limits are semaphores in code. The to-do entry predated the
  2026-11-23/24 two-pool change, so the design was checked against the code as it stood that day.
- The proof: `scripts/check-lane2-build.py`, 69 checks in around 15 s, the real batch graph with fake agents, generator,
  lock and heartbeat. It passed on the old one-node step and on the subgraph, and caught 6 deliberate breakages of the
  new one. Built in the worktree `.claude/worktrees/sg`, rebased onto `master` and merged the same day.
- **Still to prove live:** no livestream has run through it yet. The next batch is its first real test.
- The deck-lecture folder `Crypto vs. The Traditional Financial System/` is now `traditional/` (commit `1cefee26`, Mike's
  rename): it held the repo's deepest path, which capped a worktree's folder name at 2 or 3 letters. The cap is 35 now.

**2026-11-27: most of the JavaScript left outside Remotion went** (branch `js-to-python`, 13 commits, merged into
`master` and pushed the same day).
- Mike drove it one step at a time: one commit per step, and a check that a file was not needed before it was deleted.
  Tracked `.js` files outside `remotion/`: 224 that morning, **15 on `master` after the merge**. 9 of the 15 run in a
  browser page and stay JS, so 6 are left to act on (the list is under "Repo housekeeping" in the Open section). The
  work was done in the worktree `.claude/worktrees/js-to-python`.
- **Already replaced, so only deleted (15):** the 5 frozen twins of the longform lints, `cache-path.js`, the 3
  `envato-broll` scripts, `receipt-capture/capture.js`, 4 in `repurpose/`, and `scripts/setup-batch-render-assets.js`
  (replaced in August by `livestream-repurpose/scripts/setup_render_assets.py`).
- **`repurpose/`:** 6 tools ported (`generate_image.py`, `generate_asset.py`, `setup_chatgpt.py`, `diag_chatgpt.py`,
  `list_chats_api.py`, `probe_first_prompts.py`), 6 more deleted because the Python image stack already did their job,
  7 one-time scripts deleted with no port. Then all 50 dead JS in `repurpose/archive/` went (its 149 lists and prompt
  files stay). `x-reply-guy/generate_reply_images.js` starts `gen_batch.py --fresh` now.
- **`ai-engineering/`:** what the folder is FOR is written down, in its `CLAUDE.md` and the root one: the AI VOICE-OVER
  track (Mike's cloned voice over deck containers, nothing for him to record), used for the channel's first three videos.
  Its two finished projects were deleted, after what the next video needs was kept: the decks
  (`skills/deck-and-containers/reference-decks/`), the voiced scripts (`covered-topics/`) and ONE shared Python
  screenshotter (`skills/deck-and-containers/render_containers.py`) in place of the copy each project carried.
- **Transition pack:** the 86 one-time extract / build / QA scripts were deleted with no port (their one use was in
  July). Each is recorded in `video-creation/assets/transitions/PACK-EXTRACTION-RECORD.md`: what it read and wrote, its
  own header notes, how to get it back from git, what a redo needs. The gallery builder was ported (`_gen_galleries.py`).
- **Cleanup tool:** `cleanup/` (4 files) and the batch reconciler it runs first are Python:
  `python cleanup/cleanup.py --target all --dry-run`, `scripts/reconcile_batch_status.py`. Three bugs of the JS were
  found and not carried over: a mistyped flag ran LIVE (it stops the run now); a file name with an accent, a curly
  quote or an emoji was skipped while the run still said "Done. Recycled N"; and a file that could not be moved (open
  in a player) was reported as recycled. Detail: `cleanup/cleanup.md`, "Python since 2026-11-27".
- **How the ports were checked:** each ran next to its JS on the same input before the JS was deleted. Gallery pages:
  all 149 byte for byte. Screenshotter: within 0.02% of the pixels of the July PNGs. Cleanup: the dry-run reports
  identical on a test tree (nine sets of options) and on the real repo (198 lines), and a live run in a test tree moved
  exactly the 69 planned paths. Reconciler: the same table, and the rewritten `batches.json` byte for byte.
- **Still to prove live:** `generate_image.py`, `generate_asset.py`, the reply-guy image step and the three read-only
  ChatGPT tools have run in the generator's `--fake` sandbox only, never against the live `chatgpt-profile`. A LIVE
  cleanup has not run on the real repo (dry-run only there). `_gen_galleries.py` has not run on the real clip tree
  (the worktree had no clips): run it in the main folder the next time the galleries are needed.

**2026-12-05: the last JavaScript that needed a port is Python, the dead files are gone and the docs point at
Python** (branch `clean-up`, two passes the same day; the first seven points are the first pass).
- Tracked JavaScript outside `remotion/`: 22 files that morning (the 15 of 2026-11-27, the 6 chart scripts the
  `additional-nodes` video added, and the After Effects `.jsx` the earlier count left out), **16 after**. All 16 run
  in a browser page or in After Effects, so they stay.
- **Ported (3):** `x-reply-guy/generate_reply_images.py` (the reply-guy image step), and the two explainer build
  tools, `build_timeline.py` and `stitch_narration.py` in `video-creation/ai-engineering/skills/remotion-explainer-build/`.
  The two build tools are no longer templates each video copies and edits: there is one shared copy of each, the
  video's folder and its two names go on the command line, and the gap between chunks is written in one place.
- **Deleted with no port (3):** `gen-pvt-assets.js`, `gen-v34-assets.js` and `generate-broll-batch.js` in the
  `video-creation/` root (Mike: let them go). `video-creation/SKILL.md` names `repurpose/gen_batch.py` in its B-roll
  step and its image-generation notes now.
- **Node leftovers:** `repurpose/package.json` and its lock file are deleted (those three generators were the last
  to use that install). The 16 `node -e` queue-reset snippets in the posting docs (`schedule-tweets/skills/`) are
  Python, and so are the commands in the re-auth and fast-mode notes. The root `CLAUDE.md` rule says to edit
  `data/*.json` with Python.
- **How it was checked:** each port ran next to its JS on the same input before the JS was deleted.
  - Reply images: an 89-entry queue built from the 53 real image replies, with a stand-in for the generator. The
    items list, the queue file and the console output matched byte for byte in a dry run, a clean run and a run
    where the generator failed.
  - Timeline: three test projects. The `.ts` file is the same apart from the script's name on line 1, and the
    rounding rules agree with Node on 42,017 numbers.
  - Narration: the stitched mp3 is the same to the byte.
  - Reset snippets: all 16, Node next to Python (in bash and in PowerShell), on copies of the real queue files. Same
    data every time.
- **Two things the Python does differently, on purpose:** a mistyped flag on the reply-image step stops the run (the
  JS ignored it and generated for real). And a load-and-save in Python leaves a queue file exactly as it was, where
  Node rewrote `63.0` as `63` in `shorts.json` and dropped the file's last newline.
- **Still to prove live:** `generate_reply_images.py` against the real `chatgpt-profile` (a stand-in generator so
  far), and the two build tools on a real voiced video (test tones so far).
- **Kept on purpose:** `schedule-tweets/package.json` and its `node_modules`. Four LinkedIn JS files load Playwright
  from there (`lib/_li-session.js` and three probes), so they go when LinkedIn has its own install or no JS.
- **Second pass (Mike: port the one left, delete the dead files, update every doc that points at JavaScript):**
  - **One more port, which the file count could not show:** `video-creation/longform-edited/graph/ytpost_graph.py`
    kept 15 lines of JavaScript in a string and ran them with `node -e` to add the promo carousel's row to the YT post
    queue. It is the Python function `upsert_row` in that file now, and no tracked Python runs Node any more except
    to drive Remotion. Checked next to the JavaScript on copies of both real queues (`yt-posts.json`,
    `ai-yt-posts.json`), 22 cases: 20 give the same file to the byte and the same result. The 2 that differ are the
    JavaScript losing data (it rewrote `63.0` as `63`, and it dropped `created_at` when the row it replaced had
    none). The real `y_queue` step was then driven end to end in a throwaway copy, both channels: a new row is
    appended, a second run replaces it in place with the same image ids, a posted row is not touched. One thing
    added: the queue is written beside itself and swapped in, so a crash cannot leave half a file.
  - **Dead files deleted:** the six Remotion files of the two deleted ai-engineering videos (`NeedLangGraph*.tsx`,
    `SaveTokens*.tsx`, their two timeline files) and their 8 lines in `Root.tsx` (TypeScript check: the same 11
    errors before and after, all inside installed packages, none in `src/`); `remotion/_render-offsetgeo.js`, the
    batch renderer of the transition gallery's demo clips (what it did and how to get it back:
    `assets/transitions/PACK-EXTRACTION-RECORD.md`); `repurpose/archive/`, 149 old image lists and prompt files.
  - **Docs:**
    - `schedule-tweets/skills/SKILL.md`: every command and every check, recapture and re-auth tool in the dated
      notes has its Python name (63 changes). 88 `.js` names, nearly all of them posters, are left in those notes on purpose: each
      records what the JavaScript poster did that day, and several of those defects are fixed in the Python poster
      (the ledger at the top of that file says which), so the Python name there would pin a fixed bug on the Python
      file. The note above the dated notes says so.
    - `schedule-tweets/docs/retrofit-suggestions.md`: its 23 script names are the Python files.
    - One line each: the pipeline diagram in `playbooks/livestream-repurpose.md`, `scripts/publish-shorts.py`,
      `rumble-post-vertical.md` and `x-post-vertical.md`, the clip-selection-dashboard skill (it names the one
      builder, `shorts/_tooling/build_clip_dashboard.py`), `yt-post.md`, the edit-plan skill, `skills/README.md`,
      `scripts/persona-lint.py`, `LANGCHAIN-LANGGRAPH-TOPICS.md`, the Topic Radar page footer.
    - `repurpose/SKILL.md`: retiring a chat is `python repurpose/delete_chats.py --retire`, and pausing an image
      batch stops `python.exe` running `gen_images.py` / `gen_batch.py` (it stopped `node.exe` by the names of
      deleted scripts).
    - **Two rules reworded:** `README.md` and the Python-first rule in the root `CLAUDE.md` name LinkedIn as the
      only JavaScript subsystem left (`x-reply-guy/` has none).
  - **Not touched, on purpose:** the dated logs (this one, the two other `PROJECT-LOG.md`, `ORCHESTRATOR-PLAN.md`,
    `claudeisnaughty.md`, the pack extraction record), the `X.js was deleted` and `Python port of X.js` lines that
    say where a Python file came from, and the notes fields of the queue files.
- **Merged and pushed the same day:** `master` and the remote are at `1af7f1de` (`43d15835` the ports and the docs,
  `b1a2bf67` the dead files). In the main folder, two leftovers git does not track went to the Recycle Bin:
  `repurpose/node_modules` (15 MB, nothing loads it any more) and the 41 old log files still sitting in
  `repurpose/archive/`.
- **What is next:** moving `linkedin-automation/` and `video-creation/remotion/` out into their own repos ("What is
  left" under Repo housekeeping has what each move touches).

**2026-12-05: the LinkedIn folder is its own repo** (Mike: move it out, a private repo, the agent goes with it).
- **Moved:** `linkedin-automation/` left this repo's folder for `C:\Users\mnede\Documents\Claude\linkedin-automation`, beside it.
  1,602 files and 408.9 MB before the move, the same after. It was already ignored by git here, so nothing left this
  repo's history.
- **It is a git repo now:** first commit `276df7d`, 62 files. Its `private/` folder is ignored except its README, so
  nothing that names a member, no log, no resume and no job-radar data is in git.
- **What changed inside it:** three path roots that pointed at the old parent (the lane graph, the job finder, the
  apply assistant), the four JavaScript files that loaded Playwright from `schedule-tweets/node_modules` (it has its
  own install now, the same version, 1.59.1), and the commands in its docs, which are relative to its own root. The
  `/find-jobs` command and the `job-fit-reviewer` agent moved into its `.claude/` folder.
- **Checked there, nothing run against LinkedIn:** all 20 Python and 22 JavaScript files parse, the lane graph finds
  its 9 scripts and its data, the job finder resolves the paths it hands the reviewer, and the reviewer agent
  answered one harmless question when started from the new repo.
- **This repo after the move:**
  - The dashboard reads the LinkedIn feed from the folder beside this repo (`LINKEDIN_AUTOMATION_DIR` names another
    place). Fetched through the real server: 383 run records, the live progress file, and `members.json` refused.
  - `/find-jobs` is still a command here, and only points at the real one in the LinkedIn repo.
  - `schedule-tweets/package.json` and its lock file are deleted, and its `node_modules` (230 MB) went to the Recycle
    Bin: the LinkedIn files were the last thing loading it.
  - `scripts/check-file-placement.py` no longer allows a `linkedin-automation` folder in the repo root, and the
    `.gitignore` line stays so a copy put back here can never be committed. The Fable check finds 2 spawners here now.
  - The Python-first rule in the root `CLAUDE.md` reads: JavaScript only for Remotion, and reached on this date.
- **Not done: the GitHub side.** The GitHub command-line tool is not installed on this machine, so the new repo has
  no remote yet and exists only on this disk. Create an empty PRIVATE repo named `linkedin-automation` on GitHub,
  then in that folder: `git remote add origin https://github.com/CodeMonkey-Mike/linkedin-automation.git` and
  `git push -u origin master`.
- **Still to prove live:** a lane run and a full `/find-jobs` run from the new place.

**2026-12-09: the shared toolkit repo exists, with `/watch` and Excalidraw in it** (phase 1 of 3; branch
`toolkit-split`, commit `654919fc`, merged into `master` the same day as `644d4c0d`, not pushed yet). The full
record, and the steps of phases 2 and 3: `C:\Users\mnede\Documents\Claude\workflow-enhancements\toolkit-split.md`.
- **New repo beside this one:** `C:\Users\mnede\Documents\Claude\claude-toolkit`, a plugin repo. One small plugin per
  tool, each off by default; a project switches on what it uses in `.claude/settings.json`. `watch` is on everywhere,
  `excalidraw-diagram` is on here and in `system-design`. Both were clones in `~/.claude/skills/` holding edits of
  Mike's that were never committed; the edits are commits in the toolkit now.
- **This repo:** `video-creation/SKILL.md` runs `watch.py` from the toolkit. The rule "do not rely on any skill outside
  this repo" (`video-creation/CLAUDE.md`) now reads "a skill lives in ONE place, never two". `SKILLS-SETUP.md` installs
  the toolkit on a fresh machine. `.claude/settings.json` keeps the Word skill on here (it is off by default now).
- **`scripts/reconcile_batch_status.py` moved to `cleanup/`**: only cleanup runs it. Its dry-run output is the same
  before and after (87 lines), and a cleanup dry run still starts it. The other 8 files in `scripts/` are repo-wide
  checks and tools, so the folder stays.
- **What every session stopped loading:** 15 skill descriptions (40 down to 25 in a folder with no project), the two
  dead uploader agents, and the two `/watch` startup lines. Detail: `workflow-enhancements/trim-the-harness.md`.
- **Next, not started:** phase 2, the ChatGPT image tools into the toolkit; phase 3, Remotion into its own repo.
  Status and plan: `SHARED-TOOLKIT.md`.

**2026-12-15: `SHRINK-MY-SHARE.md` deleted (Mike).** Measured over 2026-12-01 to 12-15: Mike's own messages start
about 5% of the re-reading in his video sessions. The rest is the session's own steps (about 15-20 per message), each
re-reading a conversation that grows to 470k-700k tokens on a screenplay. So the saving is in how sessions are used,
which needs nothing built: start a run and leave (every run detaches; the run queue sends a desktop notification at a
gate, a failure or the end), open a NEW session after the screenplay is approved and for each gate (resuming the old
one re-reads all of it), and pre-approve gates with `--approve`. Mike: "My own actions can cause the biggest savings
of tokens." The file is in git history (`git log --all -- video-creation/todo/SHRINK-MY-SHARE.md`).

**2026-12-27: documentary-style video ideas for the crypto channel (`DOCUMENTARY-VIDEOS.md`).** Mike wants to try a
documentary-style video, maybe with a new type of editing. Ripple vs. the SEC felt too old to him. Six ideas are
saved for later: Telegram, Tether, Tornado Cash, Operation Chokepoint 2.0, money before Bitcoin, and Robinhood (his
own). None picked yet.

## Open (where we left off)

**AI Engineering Simplified**
- **additional-nodes (new, 2026-11-27): the script is at Mike's gate.** A scripted standard video, at most 3 minutes,
  that keeps langgraph-updates' teaser ("those 4 steps become real LangGraph nodes"). Folder
  `video-creation/longform-presentation/media/standard/additional-nodes/`: `RESEARCH.md` and `SCRIPT.md` (487 spoken
  words, around 2:44, lint PASS), committed `2da31f21`. Open: the silence definition and Enhance Speech (written in as
  the track preset and on), then the 8 cards and 3 deck slides. No extras named. Its close says the change hasn't run
  on a real livestream: record with that line, or after the next batch with a new close.
- **langgraph-updates (new, 2026-11-19): at Mike's gate.** A freeform recording on the image-agent split, set up as the
  first AI-channel session of the longform-discussion track (`"channel": "ai"`, with `code` tabs that open a repo file
  at a line in VS Code). Folder: `video-creation/longform-discussion/media/langgraph-updates/`: `TOPICS.docx` (9 topics,
  11 tabs, around 16 minutes), 5 single-slide tabs in `slides/`, the numbers and term lists in `research/`. Next: Mike
  narrows the document, then `discussion.py approve langgraph-updates --from-doc`. The code tabs show uncommitted
  changes: a commit before he records empties VS Code's green "added line" view, and any edit to those files means
  `discussion.py render langgraph-updates` to re-check the line numbers. Thumbnail (2026-11-19): four takes in
  `thumbnail/takes/take-a.jpg` to `take-d.jpg`, the dark look of his "Do You Actually Need LangGraph?" thumbnail with
  his exact picture from the "Python over JavaScript" one, composed in code (`thumbnail/build.py`, `cut_mike.py`).
  Mike picked take C ("ONE AGENT PER DECISION", the four steps in a row): `thumbnail/langgraph-updates-thumb.jpg`.
  He uploads it himself with the video.
- clip-evals: the video is live and the short is approved. Still to upload by hand if not done yet: the LinkedIn cut
  and the short (the metadata is in `YT-DELIVERY.md`).
- Heads-up: the JS crypto poster still uploads to the page's first file input, so it fails once the crypto account
  gets YouTube's new search box (fixed in the Python poster).
- Next video topic: see "Video ideas, in recommended order" in `aiEngineeringSimplified.md`. Prompt injection is #2,
  and its fix comes first (engineering gap 1).
- Possible later video: a results piece showing what the score said about a real prompt change.
- The FinOps X idea (17) and the talk-only topics (15) in `demos/ideas.md` are still candidates.

**Livestream pipeline**
- **The image-agent split is live** (Done; the 2026-11-18 timeline entry has the numbers). Two things the first run
  showed, for Mike to decide:
  - Framing fails cost the most and never got fixed by regenerating: ChatGPT does not place a subject where a
    prompt says, so clips 1, 6 and 7 each spent a fix round (14 to 30 min of browser time) and still ended in a
    remap. Option: the image check reports a framing defect as "the builder fixes it with the crop position"
    instead of FAIL, and only content defects (wrong subject, invented logo or text, off-model mascot) go back to
    `image-gen`.
  - The browser is the bottleneck of the whole build (3.9 h of 4.6 h), so the fix-round policy sets the batch time.
- **The 4 build steps are real LangGraph nodes** (Mike's to-do of 2026-11-22, built 2026-11-27; the timeline entry has
  the details). Open: its first live batch. The old twelve-case fake-agent test is replaced by
  `scripts/check-lane2-build.py`; run it after any change to the build step.
- The cut tool has no single-clip redo (`cut_topics.py` re-cuts every clip), so clip 7's raw `-full.mp4` on the
  clip-review dashboard is still the old cut. The tightened, final and staged files are the repaired ones.
- The tighten-strategist took 46 min for four clips, most of it re-transcribing with Whisper large-v3 to check its
  own cuts, and its check still passed clip 7's out point inside a word. Worth a look at that agent's method.
- Noted, not decided: the longform-edited graph's first silence pass (`desilence_coarse`) has nothing to decide and
  could be plain code instead of the desilencer agent. Its final pass keeps the agent: when Mike gives two silence
  settings without a split point, the agent finds where the hook ends.

**Eval score layer**
- Learn how much the score moves on its own, then edit the clip-strategist's prompt and check the score.
- Add a `--why` option on the gate approval itself (held back on 2026-11-15 because a batch was running).
- Commit `video-creation/livestream-repurpose/evals/` with each batch, or the new verdicts exist only on this machine.
- Not started: feed kept and killed examples back into the prompt, and test whether a cheaper model picks as well as
  Fable (gap 5).

**Repo engineering gaps** (full list in `aiEngineeringSimplified.md`)
- 1, prompt injection: agents that read the open web run with skipped permissions. Fix before filming.
- 2 to 5: token and cost tracking, tracing inside agents, native structured outputs, cost-based model routing.
- 2 and 3, the plan (added 2026-11-24): the token data already exists in each headless agent's session file, only
  the link to the agent and batch is missing. Steps a to d: pass a `--session-id` per spawn and report from the
  session files, live progress via `stream-json`, a start and a duration per step in `lane_runs.json`, and never commit
  a raw session file.

**Ideas from the work demos** (in `demos/ideas.md`, nothing started)
- Top three there: a token and cost dashboard for the agent pipelines, a health report for our agents and settings,
  tool health checks with one alert per outage.
- The Discord "what you missed" digest: questions left open on purpose.
- **Review my own prompting (idea 18, Mike's pick from 2026-11-18):** a skill that reads Mike's Claude Code
  sessions for this repo and reports the habits that cost turns, quoted, each with its cost and a one-line fix, plus
  a trend verdict. Our addition: every correction loop gets an owner, either the prompt or **the repo doc that should
  have prevented it**, so the report doubles as a fix list for the skills. Scale is the engineering problem (about
  1,000 sessions a month, many of them headless agents to filter out). First step: the plain-code turn extractor on
  the last 7 days. No further recording needed.
- **Upgrade agent for our dependencies (idea 19):** plain code finds what moved, one version step at a time, and a
  model reads only the release notes against how we use the package; branch, snapshot, checks, smoke test on Mike's
  OK. First step: write the runbook for one risky package (torch with CUDA).
- **Our own code review agent:** a proposal exists (a rules file plus a local review command before merging, with an
  evaluation set from our own past mistakes; later maybe a GitHub action). Questions for Mike: which repos, pull
  requests or local merges, advise only or ever block, and whether it's also a channel video.

**Repo housekeeping**
- **Shared toolkit (new, 2026-12-08, Mike: soon, not now):** move the skills other projects could use (image gen,
  Higgsfield, ElevenLabs, Envato, music, transcription, /watch, ...) into ONE plugin repo, not an MCP server. Starts
  with an audit of every skill here (toolkit or stays). Plan and checklist: `SHARED-TOOLKIT.md`.
- **Slim the root CLAUDE.md (new, 2026-12-08, Mike: another time):** 200 lines but 37.7 KB, re-read on every turn of
  every session here. Sort each line into check, structure or judgment; keep only a routing table; move area rules to
  path-scoped rule files. Checklist: `SLIM-CLAUDE-MD.md`.
- **Change the JavaScript files over to Python** (Mike, 2026-11-17: "this is a python repo. we should not be using
  javascript unless it is a remotion file"). 315 tracked `.js` files outside `remotion/` on 2026-11-17, 265 on
  2026-11-22 after `schedule-tweets/scripts/` was done (first row), **224 on 2026-11-23** after `higgsfield-voice`,
  `music-sourcing`, `elevenlabs-lipsync` and `topic-radar`, **15 on 2026-11-27** on `master`, after the
  `js-to-python` branch was merged (`repurpose/`, its `archive/`, the frozen lint twins, five skill tools, the two
  finished `ai-engineering` projects, the transition-pack scripts and the cleanup tool: the timeline entry of that day
  tells it), **16 on 2026-12-05** (the last 3 ported and 3 one-time generators deleted, while the `additional-nodes`
  video added 6 chart scripts; the timeline entry of that day tells it).

  **What is left (as of 2026-12-05, after the LinkedIn move):**
  - **Port: nothing. Delete: nothing. Docs: done.** No tracked Python runs Node except to drive Remotion.
  - **LinkedIn: moved out on 2026-12-05** (the timeline entry of that day). Two things are open: its GitHub remote
    (the repo is on this disk only until then), and the 13 JavaScript files there with no Python version, which are
    that repo's job now.
  - **The remainder is ONE folder, to move out of this repo into its own (Mike, 2026-12-05):**
    - **Remotion** (`video-creation/remotion/`, 371 tracked files, its code all TypeScript). 100 tracked files outside it
      name its path, 15 of them Python (the chunked renderer, the short renderer and the graphs start Remotion
      with that folder as the working directory). Its config reads the shared assets from `../assets`, and every
      per-video render passes a public folder relative to it. Six Remotion files live outside it and go with the
      move or get a new home: `Comp.template.tsx` (ai-engineering) and five per-video `captions.raw.ts`.
      `lensMap.ts` and `sphereMap.ts` in its transition engines still say "AUTO-GENERATED by" two deleted
      scripts (the maps are frozen; the pack extraction record holds the model).
  - **Stays JS / TS in this repo, nothing to do (22 tracked files):** `schedule-tweets/vendor/mermaid.min.js` and
    14 per-video chart scripts (they run in a browser page), one After Effects script
    (`effects-library/scripts/render_text_wall.jsx`), and the six Remotion files named above.
  - **Still to prove live:** the list at the end of the 2026-11-27 timeline entry (the ChatGPT image tools, a live
    cleanup on the real repo, the gallery builder on the real clips), three from 2026-12-05 (the reply-image step
    on the real ChatGPT profile, the two build tools on a real voiced video, the YT promo post's queue step on a
    real video), plus the older ones in the rows below.

  Per folder (the rows marked DONE say what happened; where a Python twin exists, same name with `_` for `-`, the work
  was switching callers and docs to the Python one and retiring the JS):

  | Folder | JS files | Python twin exists | Note |
  |---|---|---|---|
  | `schedule-tweets/scripts/` | **0** | all | **DONE 2026-11-22** (branch `chore/schedule-tweets-js-to-python`): all 49 JS files deleted. 19 already had a twin, 14 were ported that day (the read-only check and diagnostic tools + `yt_reauth.py`), 16 were deleted with no port (banned, a one-off, or already replaced: the table in `schedule-tweets/skills/SKILL.md`). Ten posters have not posted live in Python yet (that doc's live-proof ledger); the new check tools have not been run yet either. |
  | `video-creation/assets/transitions/` | **0** | 1 | **DONE 2026-11-27** (Mike: no reason to port one-time tools whose one use happened in July). 1 ported: `_gen_galleries.py` (the gallery pages; run next to the JS on one tree, all 149 pages identical byte for byte). 86 deleted with no port: the extract / build / QA scripts and one-off probes that turned the Swiftly pack into `library.json` (pack complete 2026-07-14). Every one is recorded in `assets/transitions/PACK-EXTRACTION-RECORD.md` (what it read and wrote, its own header notes, how to restore it, what a redo needs); the extracted `_*-clips.json` data stays. `lensMap.ts` / `sphereMap.ts` in the Remotion engines still say "AUTO-GENERATED by" two of the deleted scripts: the maps are frozen, the record holds the model. |
  | `repurpose/archive/` | **0** | none | **DONE 2026-11-27** (commit `b566782e`): all 50 deleted with no port (the 43, plus 7 one-time scripts moved in from `repurpose/` the same day). Nothing ran, loaded or pointed at any of them. The 149 gen lists and prompt files in the folder stay. |
  | per-video files (`longform-edited/media/`, `longform-presentation/media/`) | 8 | n/a | 8 chart scripts of two presentation videos (`livestream-aws` 2, `longest-bear` 6). They run in a browser page, so they stay JS, and they go with each project folder after publish. The 39 files of the pieverse research bundle went with that project (commit `f63e1fe0`). |
  | `repurpose/` | **0** | all | **DONE 2026-11-27** (commits `6fddeb4c`, `2fe6b67d`): 6 ported (`generate_image.py`, `generate_asset.py`, `setup_chatgpt.py`, `diag_chatgpt.py`, `list_chats_api.py`, `probe_first_prompts.py`), 10 deleted because the Python stack already did the job (`gen_images.py`, `gen_batch.py`, `chat_pool.py`, `chat_delete.py`, `delete_chats.py`, `test_chat_lifecycle.py`), 7 one-time scripts deleted with no port. `x-reply-guy/generate_reply_images.js` now runs `gen_batch.py --fresh`. Tested in the generator's `--fake` sandbox only: the two single-image tools and the reply-guy image step have not run against the live ChatGPT profile in Python yet. |
  | `video-creation/skills/higgsfield-voice/` | **0** | all | **DONE 2026-11-23** (commit `43717ee5`): 16 ported, 3 deleted with no port (tied to the page layout before 2026-10-17), plus the shell script that drove one of them. The Generate step has not run live in Python yet: it spends credits and the profile is logged out. |
  | `video-creation/skills/music-sourcing/` | **0** | all | **DONE 2026-11-23**: 9 ported, 5 one-off probes deleted with no port. A real download has not run in Python yet (Soundstripe was signed out); its mechanics passed against a local stand-in for the site. |
  | `video-creation/ai-engineering/media/` | **0** | n/a | **DONE 2026-11-27**: both finished projects deleted (Mike). Kept first: their decks (`ai-engineering/skills/deck-and-containers/reference-decks/`), their voiced scripts (`ai-engineering/covered-topics/`), and the container screenshotter as ONE shared Python tool, `ai-engineering/skills/deck-and-containers/render_containers.py` (commit `fa89f3ee`; its output matches the July PNGs to within 0.02% of pixels). The other 6 JS were per-video copies of the two build templates still in `ai-engineering/skills/remotion-explainer-build/`. |
  | `video-creation/skills/elevenlabs-lipsync/` | **0** | all | **DONE 2026-11-23**: all 7 ported. `--generate` has not run live in Python yet (it spends the video allowance). |
  | `video-creation/longform-edited/skills/` | **0** | all | **DONE 2026-11-27** (commit `6fddeb4c`): the 5 frozen twins of the Python lints deleted; the graphs already ran only the Python ones. |
  | everything else (`x-reply-guy/`, `video-creation/` root, a few skills) | **1** | all | 2026-11-27 (commit `6fddeb4c`): the 5 with twins deleted (`cache-path.js`, the 3 `envato-broll` scripts, `receipt-capture/capture.js`). **`cleanup/` and `scripts/` DONE 2026-11-27** (commits `7dff47cf`, `7b0ab35f`, `0f3b5210`): the cleanup tool is `cleanup/cleanup.py` + `lib.py` + `targets/schedule_tweets.py` + `targets/video_creation.py`, the batch reconciler it runs first is `scripts/reconcile_batch_status.py`, and `scripts/setup-batch-render-assets.js` is deleted (replaced in August by `livestream-repurpose/scripts/setup_render_assets.py`). Run side by side with the JS: the dry-run reports matched line for line on a test tree and on the real repo, and the rewritten `batches.json` matched byte for byte. Three safety changes (`cleanup/cleanup.md`, "Python since 2026-11-27"): an unknown flag stops the run, a file name with an accent or emoji is recycled (the JS skipped it and still said done), and a move is checked on disk. A LIVE cleanup has run in a test tree only, not on the real repo yet. **The last 6 DONE 2026-12-05:** `x-reply-guy/generate_reply_images.js` and the 2 in `ai-engineering/skills/remotion-explainer-build/` ported (each run next to its JS first, results identical), the 3 one-time generators in the `video-creation/` root deleted. Left: `schedule-tweets/vendor/mermaid.min.js`, which runs in a browser page and stays JS. `topic-radar/` left this row on 2026-11-23: its builder is `build_dashboard.py` now, checked byte for byte against the JS one |

  First steps: (1) DONE 2026-11-22: the crypto channel's YT posts go through `post_yt_community.py` (the JS poster is
  deleted; the first live crypto post through it is still to come); (2) HALF DONE 2026-11-22: `CLAUDE.md`'s
  Python-first rule no longer lists the `schedule-tweets` posters as a JS exception. DONE 2026-12-05 (Mike: remove them): the
  "edit data/*.json with Node" line says Python now, and the 16 `node -e` queue-reset snippets in the posting docs
  are Python. The rule names LinkedIn as the only JavaScript subsystem left since 2026-12-05 (`x-reply-guy/` has no JS).
  `schedule-tweets/package.json` + `node_modules` are gone since 2026-12-05: the LinkedIn JS files were the
  last to load Playwright from there, and LinkedIn has its own install in its own repo now. `repurpose/package.json` had no user left and is deleted. Recount with
  `git ls-files "*.js"` minus `remotion/`.
- Orphan Markdown files: Mike wants to go through them one by one before deleting any ("maybe there's some information
  that we wanted to put in there").
- The clip-evals video, the short-lane change and the AI channel's YouTube-post queue are **not committed yet**. Commit
  on a branch when Mike asks. Also uncommitted since 2026-11-19: the image-agent split (`batch_graph.py`, the
  `remotion-builder`, `image-gen` and `lane3-drafter` agent files, the shorts build `SKILL.md`), batch `ripping`'s
  queue rows and its new eval verdicts.
- Batch `ripping`, Pieverse YT post: the hook slide (`schedule-tweets/images/yt/yt-posts-d8d4c59b-01-hook.png`)
  failed its image check (a shield badge copied from the exemplar) and is still queued as it is. Regenerate that
  one slide before the post goes out.
- Small known bug: `cover_runs.py --vertical` writes a pixel aspect a hair off square. `linkedin_cut.py` corrects it,
  but the vertical master still has it.
- Short lane, not automated yet: joining a mishear to match a card ("live streams" to "livestreams"), and starting the
  first caption on frame 0. The lane's final visual check wasn't run in the test.
- ElevenLabs: Mike signs in with Google. After the Chrome-profile exposure, the advice was to sign out of all sessions
  (and review the Google account's connected sessions). Mike thinks it's fine.

## Done (closed, for reference)

- The shorts' ChatGPT b-roll has its own agent: built 2026-11-18, proven live on batch `ripping` (7 shorts built and
  staged, 2026-11-19). Spec: `video-creation/livestream-repurpose/skills/remotion-shorts-build/SKILL.md`, "One clip
  = FOUR steps".
- Livestream batch `ripping` run end to end: 7 shorts staged, 16 text and image entries queued (2026-11-19).
- The shorts build steps as a per-short LangGraph subgraph, with `scripts/check-lane2-build.py` (2026-11-27, commit
  `e37c9012`; not yet run on a live batch).

- Topic backlog file created (2026-11-06).
- Branch cleanup, repo recreated with clean identity, secrets and private data purged (2026-11-06 to 11-09).
- No-D: rule and file-placement rule, with a checker and a Stop hook (2026-11-08 to 11-09).
- Fourth demo meeting joined into one small MP4 and kept, notes and ideas 18-19 written (2026-11-18).
- First batch of work demos processed, videos deleted (2026-11-12). Code-review repo recordings and the FinOps document
  processed (2026-11-13, 11-16).
- Eval score layer, kill reasons, dashboard Evals page, noise runs, first live batch (2026-11-13 to 11-16).
- Clip-evals video delivered with its LinkedIn cuts, thumbnail, metadata and 30 s short (2026-11-16 to 11-17).
- Short lane works on presentation projects (2026-11-17).
- Clip-evals live (https://youtu.be/U26NDilqCDo) and its short approved by Mike (2026-11-17).
- YouTube-post queue for AI Engineering Simplified (`ai-yt-posts.json`) and the dashboard's AI YouTube Posts tab
  (2026-11-17).
- The AI channel's YT poster, `python -u schedule-tweets/scripts/post_yt_community.py --channel ai` (its own
  `ai-ytbot-profile` signed in as @aiEngineeringSimplified, CDP 9225, a wrong-account guard, the same delays as the
  crypto posts). First post, the clip-evals carousel, 10/10 images (2026-11-17):
  https://www.youtube.com/post/UgkxGCVWtK3K2PQoaVcU6L147fneXwkssnse. Two earlier runs failed before the Post click
  (YouTube's search box has a hidden image input that comes first on the page; the posts page took over 30 s to
  load); both fixed in the poster.
