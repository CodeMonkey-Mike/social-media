# File placement clean-up: status and next steps

_Started 2026-12-10 with Mike. This is the handoff file: a new session reads it first and continues with the next
phase. Update it at the end of every phase (status, the worklist, anything learned)._

## How to resume

1. Read this file, then the docstring of the check (what each rule means): the toolkit's
   `plugins/file-placement/scripts/check_file_placement.py` since Phase H.
2. Start the phase's own branch from GitHub's master (each phase is one pull request, `playbooks/pull-requests.md`):
   `git fetch origin`, then `git -C .claude/worktrees/file-placement-rules switch -c file-placement-<phase> origin/master`.
   If the folder is gone: `git worktree add .claude/worktrees/file-placement-rules -b file-placement-<phase> origin/master`.
3. See the worklist: `python scripts/check-file-placement.py` (from the repo root, about 6 s).
4. Show Mike the next phase's plan (Phase H below) before changing anything.

## Where it stands (2026-12-10)

Phases A to H are done, merged and pushed (2026-12-10): the whole plan. From Phase D on, every change went through a
pull request that `claude[bot]` reviews (roadmap K22, set up the same day before Phase D). The roadmap tracked the
phases as S18 (`C:\Users\mnede\Documents\Claude\workflow-enhancements\ROADMAP.md`), now ticked.

- **The rules** live in one file, `.claude/file-placement.json`; each rule's mode is `enforce` (blocks a commit, and
  is reported at the end of every Claude turn) or `report` (listed by a full scan only).
- **The check** is the claude-toolkit's `file-placement` plugin since Phase H. Here `scripts/check-file-placement.py`
  runs it, from `.githooks/pre-commit` and by hand, and the plugin's own Stop hook runs it at the end of each turn
  (switched on in `.claude/settings.json`). Tests: the check's 58 in the toolkit (`plugins/file-placement/tests`);
  this repo's rules file in `scripts/test_check_file_placement.py` (4).
- **Enforced:** every rule (the last, orphan-script, in Phase G). dead-pointer and orphan-script are checked at
  commit and by the full scan, not by the end-of-turn hook.
- **Phase B:** the 35 per-batch `cut_topics_*` / `tighten_clips_*` copies, the one-off scripts, 5 tracked post-step
  logs and `cut-silences.py` deleted; one `overlay-alpha` tool replaced six copies; 19 dead doc pointers fixed;
  1.28 GB recycled (the transitions `_qa` folder, `lib/_test` and `_blend-ab` from the shared library, and 16 stray
  logs).
- **Phase C:** the 7 x-reply-guy scripts are in `x-reply-guy/scripts/` (run from `x-reply-guy/` as
  `python scripts/<name>.py`); their debug screenshots go to the git-ignored `x-reply-guy/tmp/`.
- **Posting-run fixes, same day:** X GIF and image replies verify by X's "post was sent" toast
  (`x-reply-guy/scripts/reply_verify.py`); the three Instagram posters stop at once when Instagram is logged out.
- **To-do notes count as history (added with this file):** a mention in `video-creation/todo/` no longer makes a
  script look used, so the list in this file can't hide an orphan. That turned up one more,
  `_caption_transcribe.py`.
- **Phase D (PR #4):** the three repurpose scripts are in `repurpose/scripts/`; see the Phase D section.
- **Phase F (PR #8):** `python cleanup/cleanup.py --target logs-and-temp` recycles run logs and `tmp/` files older
  than 30 days; see the Phase F section.
- **Phase G (PR #9):** the orphan scripts are gone (23 deleted, 2 tools named in their guides), and a commit that
  leaves a script nothing uses is blocked; see the Phase G section.
- **Phase H (toolkit PR #1, this repo's PR #11, cryptorich-web PR #46):** the check is the claude-toolkit plugin
  `file-placement`, and the toolkit, this repo and cryptorich-web each run it with their own rules file; see the
  Phase H section.
- **Worklist: 0.** The full check is clean on every rule.

## Mike's decisions

- One-off scripts are deleted (git history keeps them).
- Run logs are kept 30 days, and so are the files in each area's `tmp/` (built in Phase F). No schedule: the sweep
  runs when Mike triggers his regular cleanup (`--target all` includes it).
- Each area has one git-ignored `tmp/`; video-creation keeps its `cache/<tool>/`.
- `video-creation/assets/` is a shared library: no working folders (`_qa`, `_tmp`, `_test`, A/B checks, rejects);
  the library's own kinds of folder are `_source`, `_waveforms` and `_demo`.
- The 103 x-reply-guy screenshots were taken out of git; git history was not rewritten.
- Every change reaches master through a pull request: the session opens it, fixes or answers `claude[bot]`'s review,
  and merges (2026-12-10; until then nothing was pushed).
- Slimming the root `CLAUDE.md` (`video-creation/todo/SLIM-CLAUDE-MD.md`) comes after these phases, not before.

## Every phase works the same way

1. Work on the phase's branch in the worktree and commit there (the pre-commit hook runs the checks).
2. Push it and open the pull request; fix or answer `claude[bot]`'s findings until it approves
   (`playbooks/pull-requests.md`).
3. Before merging, confirm: the run queue is empty (`video-creation/skills/run-queue/state/queue.json`); no posting,
   pipeline or image-generation script is running; no file the merge touches has local changes in the main checkout
   (another session often works there).
4. `gh pr merge <n> --merge`, fast-forward the main checkout (`git merge --ff-only origin/master`), then run the check
   in main.
5. Update this file (in the phase's own pull request, before it merges).

## Phase D: the repurpose scripts (done 2026-12-10, PR #4)

`lane3_batch.py`, `queue_writer.py` and `render_carousel_v2.py` moved from `repurpose/` into `repurpose/scripts/`;
`SKILL.md` and `output/` stayed.

- **What changed:** each script's repo root (`queue_writer.py` `parents[2]`; `lane3_batch.py` and
  `render_carousel_v2.py` `HERE.parents[1]`, and `render_carousel_v2.py` adds `ROOT / "scripts"` to `sys.path`, no
  longer `HERE.parent / "scripts"`); the four graph lines that load them (`repurpose_graph.py:45`,
  `batch_graph.py:286` and `:1739`, `run.py:1073`); 21 paths in docs and usage lines (`repurpose/SKILL.md`, the
  lane3-drafter agent, `ORCHESTRATOR-PLAN.md`, the dashboard's `langgraph.html`, `persona/persona.json`, a comment in
  `yt_delivery.py`, and the three scripts' own lines).
- **How it was proved:** the record of every path the three work out (the repo root, the queues, the images, the
  stage lock, the `sys.path` additions, the toolkit plugin) came out identical apart from their own folder. The
  graph's sandbox run on the `70x` plan passed end to end inside a temp folder: 13 images (6 of them code-drawn
  slides), 13 queue entries, lint clean, finalize. `render_carousel_v2.py --plan` drew the six slides. The agent's
  two validate commands and `batch_graph.queue_counts` / `_plan_valid` ran against the real queues, read only.
- **Learned:** (1) the sandbox's other writes (the checkpoint database, `lane_runs.json`, `lane_progress.json`) go
  to `graph/data/` next to the script, so a sandbox run from the worktree lands in the worktree: undo them there
  before committing, and the main checkout is never touched. (2) The check cannot see a path built from parts: the
  agent ran `python -c "...sys.path.insert(0,'repurpose')..."`, which would have failed after the move with "No
  module named queue_writer". Search for the folder name in quotes too, not only `<folder>/<name>.py`.

## Phase E: turn the rules on (done 2026-12-10: the check, PR #6; the CLAUDE.md trim, PR #7)

- **On:** area-top, log-place, temp-folder, library and dead-pointer block a commit; orphan-script waits for Phase G.
  Nothing on master tripped them: the full check was already clean for all five.
- **dead-pointer at commit:** the files being committed must not name a missing script, and a commit that deletes or
  renames a script is blocked while any tracked file still names its old path (Phase D's risk). It is not in the
  end-of-turn hook: even the files changed in the last day cost ~0.6 s every turn, and a pointer matters only once
  it is committed.
- **A warning at commit** for logs, temp folders and the library's working folders out of place anywhere: git ignores
  them, so no commit would show them. It never blocks.
- **Speed:** the end-of-turn hook went from 0.54 s to 0.8 s on the main checkout; a full scan takes ~4 s. Three
  speed-ups leave every result unchanged (old and new compared on the real repo: 4,257 script names, 130,656 glob
  answers): one `git check-ignore` call for all temp folders, each glob list compiled once, and the sibling repos'
  file lists read only when a name is not found here.
- **Tests:** 42 (6 new; the 4 commit-time ones fail on the old check).
- **The CLAUDE.md trim (PR #7, Mike's OK):** 1,797 of 38,828 characters (4.6%), only from the five rules a check, a
  guard or the code enforces: "Where files go", the chunked render, the assets folder as a Remotion public folder,
  the one-render shorts rule, and the Fable fallback. Every removed detail already lived in the doc or code the rule
  points to. The last 0.4% would have meant cutting a rule that needs judgment: that waits for Mike's own review
  after these phases. The four restatements of "Where files go" point at the rules file now.

## Phase F: run logs and temp files kept 30 days (done 2026-12-10, PR #8)

`python cleanup/cleanup.py --target logs-and-temp [--dry-run]`, also part of `--target all`. The policy:
`cleanup/cleanup.md` and `cleanup/targets/logs_and_temp.py`.

- **What goes:** files older than 30 days in each area's `tmp/` (today `schedule-tweets/tmp/` and `x-reply-guy/tmp/`),
  and run logs older than 30 days in the two `graph/data/` folders, with the files written beside them, unless the
  log's name holds a batch or project still in progress. "In progress" is the cache-cleanup skill's definition,
  imported so the two never drift. Never: anything git tracks, the checkpoint databases, `lane_runs.json`, the
  heartbeats, the `.pid` files.
- **Nothing reads an old log:** both pipelines resume from their checkpoint database, `batches.json` /
  `progress.json` and the `.pid` files; the dashboard reads only `lane_runs.json` and the heartbeats.
- **No batch-status sync** for this target alone; `--target all` still syncs, for the other two.
- **Two changes from the plan** (proposed with it, 2026-12-10): (1) a log goes unless its batch or project is in
  progress, not only once it is marked complete: 21 of the 22 longform projects with logs were never marked (their
  folders are simply gone), so their 610 old logs would never have gone; (2) `video-creation/cache/` is not swept: it
  holds the saved Soundstripe sign-in, the face-tracking model and fonts that thumbnail builders read.
- **Git stopped tracking 140 run leftovers** in the two `graph/data/` folders (97 agent prompt briefs, 29 `.pid`
  files, 14 exit-code and error files) that came in through "sync" commits; ignore lines keep them out. The files
  stayed on disk.
- **Tests:** `python -m pytest -p no:cacheprovider cleanup/test_logs_and_temp.py` (18, on a stand-in repo; seven
  deliberate breaks of the code each made at least one fail).
- **The dry run before the merge:** 998 files, 16.1 MB (65 temp files; 323 + 610 logs); kept: 70x's 20 logs (in
  progress), 339 newer logs, 34 newer temp files, 111 tracked files.
- **The first live run** (2026-12-10, on Mike's OK to the list): 1,078 items (17.1 MB) went to the Recycle Bin, with
  the 25 MB checkpoint backup from 2026-10-15 (`graph_checkpoints.sqlite.bak-20261015`), which Mike said can go. The
  two log folders went from 1,441 entries to 428, and a dry run afterwards found nothing left. The list had grown
  from 998 after the merge: the 140 files git stopped tracking joined it.
- **Learned:** a file taken out of git (`git rm --cached`) is deleted from every other checkout that pulls the commit,
  because git removes a tracked file the commit deletes. Copy those files aside before fast-forwarding the main
  checkout, and put them back after.

## Phase G: the orphan scripts (done 2026-12-10, PR #9)

Mike's answer: delete every one-off whose job is done or that a newer tool replaced (his standing rule; git history
keeps them).

- **Deleted, 23.** 14 of the 23 listed: `_append_meme_coins.py`, `remove-time-guards.ps1` (its OneDrive targets no
  longer had the section), `serve_images.py` (the dashboard server does it), `_find_phrase.py`, `apply_silence.py` and
  `apply_silence_all.py` (the desilencer is the one silence tool), `longform_desilence_bestcoin.py`,
  `redo_silence_124.py`, `search_phrases.py`, `trim_video5.py`, `_build_light.py`, `_build_captions_meme.py`,
  `_caption_transcribe.py`, `_fix_keyframe_names.py`. The 7 persona build scripts, done one-offs: Yuli's
  `_build/training-set-yuli-v2/` and `studio/` generators, and the Kaspa Wise Man prototype fl-07's captions and matte
  scripts. And 2 the check could not see, `_transcribe_batch.py` and `_caption_transcribe_tightened.py`: only
  `transcribe_clips.py`'s docstring named them, to call them stale, and that mention counted as a use.
- **Kept, 2 tools still in use, now named in their guides:** `longform-edited/scripts/face_swap_batch.py` (the face
  background swap for many windows in one run; run 8 times on 2026-11-24 for plan-to-make-millions) in
  `skills/comp-build/face-bg-swap.reference.md`, and `schedule-tweets/scripts/_diag_fb_recent_videos.py` (lists the
  page's recent videos, read-only, so a short stuck at `posting` is not posted twice; last run 2026-11-20) in
  `schedule-tweets/skills/fb-post-vertical.md`.
- **Searched before deleting:** all 7 git repos in the Claude folder, the 12 folders there that are not repos, the
  memory notes, and the 872 session transcripts (2026-11-06 to 2026-12-10, as far back as they go). Only the two kept
  tools had been run in that time.
- **orphan-script is enforced.** At commit time it blocks an orphan the commit makes: a script it adds that nothing
  names, or a script that only a file it changes or deletes named; a commit that changes the rules must leave none.
  An orphan from before the commit gets a warning. A commit that can't make one (no script added, no mention taken
  away, the rules unchanged) skips the scan, which costs about 3 s. Like dead-pointer it stays out of the
  end-of-turn hook: it judges committed files only.
- **Tests:** 49 (7 new: 6 fail on the old check; the seventh proves an ordinary commit skips the scan).
- **Learned:** (1) switching a rule to enforce did nothing at commit time, again: the commit check had no orphan
  logic, as it had no dead-pointer logic in Phase E. Check what a rule does in each mode before switching it on.
  (2) A line that names an old script, even to call it stale, counts as a use. (3) Session transcripts reach back
  only as far as Claude Code keeps them, so "not run" means not run since the oldest one.

## Phase H: the rule set in every repo (added by Mike, 2026-12-10; done)

1. **Done in claude-toolkit PR #1:** the `file-placement` plugin (the check, its Stop hook, a starter rules file, a
   guide, 58 tests). It works in any repo: a rule a repo doesn't use is `off` and its settings may be left out; the
   messages are generic, and a repo keeps its own wording in its rules file (`fix`, `fix_footer`). Three bugs fixed
   on the way, all in the old check too: inside a commit hook, git's `GIT_DIR` / `GIT_INDEX_FILE` leaked into the
   lookup in a sibling repo (a doc naming another repo's script blocked a commit); the commit check listed its orphans
   in a random order; and at commit, dead-pointer read only added files, so an edit naming a missing script passed
   every commit since Phase E (only the full check saw it). The toolkit runs it on itself (step 3 for claude-toolkit).
2. **This step, social-media switches:** `scripts/check-file-placement.py` is a wrapper that finds the toolkit
   (`sibling_repos.toolkit_dir()`) and runs the plugin on this repo; its own wording of the fixes moved into
   `.claude/file-placement.json`; the end-of-turn check is the plugin's hook. Proved the same: on a stand-in breaking
   every rule (all four modes) and on this repo itself (full check, paths, end of turn), the old and the new check
   print the same thing and exit the same way. Merge it only after the toolkit PR, once the plugin is installed
   (`claude plugin install file-placement@mike-tools`, off at user level, on here).
3. **Done in cryptorich-web PR #46** (approved by `claude[bot]`, which PR #47 set up there; merged on Mike's OK):
   its own rules file and commit hook (`git config core.hooksPath .githooks`, set in Mike's clone), `knip` at
   commit when a commit touches the code (Mike, 2026-12-10), the 7 unused files and 9 unused packages removed on
   Mike's yes, and `.dockeringore` renamed `.dockerignore`. Proved with `next build` (the same compiled code, only
   webpack ids renumbered), all 13 pages pixel-identical in a hidden browser, and the production Docker image
   built before and after. Next.js copies `.env` into its standalone output, so the typo had put the server's
   `.env` into every image; `OPENAI_MODEL` and `WHOP_SANDBOX` now come through `docker-compose.yml`.
4. Recorded in the roadmap: S18 and its Phase H ticked; K4, K22 and H5 updated.

## Lessons from 2026-12-10

- Before moving a script, record every path it works out and require the same list after: a wrong root fails silently.
- A folder that becomes two levels deep needs `mkdir(parents=True)` (the GIF screenshots would have crashed).
- After a move or rename, search messages, hints and usage lines too, not only paths.
- A planted name in a test, an example in the check, or a list in a plan must not be a real script's name, or the
  mention keeps a real orphan "alive". That is why `video-creation/todo/` counts as history in the rules file. The
  same goes for a docstring that names the scripts it replaced: write "the one-off scripts this replaced" instead.
- Posting while another session is active: one attempt per script, in the foreground, under 10 minutes (with 2 to 6
  minutes between replies, `post_replies.py --limit 2` fits). An "uncertain" reply is checked by evidence (the
  screenshot, the toast), never retried.
- Both Meta logins (Instagram and Facebook) had expired on 2026-12-10. Mike signs in by hand in the bot's own Chrome
  profile: the `Start-Process` line in `schedule-tweets/skills/ig-post-carousel.md` opens `igbot-profile` (use
  `fbbot-profile` for Facebook). Close that window, reset the failed queue row to `pending`, and post again.

## Loose ends

- The reply archive keeps `uncertain_gif` and `uncertain_image` for the 2026-12-10 replies to @MustStopMurad and
  @const_reborn; both were verified live.
- The posting data from 2026-12-10 (queues, reply archive, feeds, the poster image) is uncommitted in the main
  checkout, as after every posting run.
- The dashboard server may still be running on port 8766.
- The Recycle Bin holds what Phase F recycled (about 42 MB) until it is emptied; Phase B's 1.28 GB had already gone
  from it by the evening of 2026-12-10.
