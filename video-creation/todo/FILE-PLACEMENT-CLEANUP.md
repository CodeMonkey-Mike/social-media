# File placement clean-up: status and next steps

_Started 2026-12-10 with Mike. This is the handoff file: a new session reads it first and continues with the next
phase. Update it at the end of every phase (status, the worklist, anything learned)._

## How to resume

1. Read this file, then the docstring of `scripts/check-file-placement.py` (what each rule means).
2. Start the phase's own branch from GitHub's master (each phase is one pull request, `playbooks/pull-requests.md`):
   `git fetch origin`, then `git -C .claude/worktrees/file-placement-rules switch -c file-placement-<phase> origin/master`.
   If the folder is gone: `git worktree add .claude/worktrees/file-placement-rules -b file-placement-<phase> origin/master`.
3. See the worklist: `python scripts/check-file-placement.py` (from the repo root, about 6 s).
4. Show Mike the next phase's plan (Phase D below) before changing anything.

## Where it stands (2026-12-10)

Phases A, B and C are done, merged into master and pushed (2026-12-10). From Phase D on, every change goes through a
pull request that `claude[bot]` reviews (roadmap K22, set up the same day before Phase D).

- **The rules** live in one file, `.claude/file-placement.json`; each rule's mode is `enforce` (blocks a commit, and
  is reported at the end of every Claude turn) or `report` (listed by a full scan only).
- **The check** is `scripts/check-file-placement.py`, run by `.githooks/pre-commit`, by the Stop hook in
  `.claude/settings.json`, and by hand. Tests: `python -m pytest -p no:cacheprovider scripts/test_check_file_placement.py` (36).
- **Enforced:** root, moved-out, path-bug, skills. **Report only until Phase E:** area-top, log-place, temp-folder,
  library, orphan-script, dead-pointer.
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
- **Worklist: 26 items** = 3 area-top (the repurpose scripts, Phase D) + 23 orphan scripts (Phase G). Logs, temp
  folders, the shared library and dead pointers: 0.

## Mike's decisions

- One-off scripts are deleted (git history keeps them).
- Run logs are kept 30 days (the plan: only `.log` files, and only for batches and projects marked complete).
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

## Phase D: the repurpose scripts (next)

Move `lane3_batch.py`, `queue_writer.py` and `render_carousel_v2.py` from `repurpose/` into `repurpose/scripts/`.
Nothing else in `repurpose/` moves (`SKILL.md`, `output/`).

**The risk is silent.** Each script works out the repo root from its own location, and after a move a wrong root
still runs: it reads and writes the wrong files instead of failing.
- `queue_writer.py:40`: `REPO_ROOT = Path(__file__).resolve().parents[1]` must become `parents[2]`. It sets where
  the queues and the images are (`DATA_DIR_DEFAULT`, `IMAGES_BASE_DEFAULT`, lines 41-42).
- `lane3_batch.py:37`: `REPO_ROOT = HERE.parent` must become `HERE.parents[1]`. It also sets the repo `scripts/` on
  `sys.path` (`:39`), the stage lock (`:50`), the folder a subprocess runs in (`:74`) and the `batches.json`
  registry (`:361`).
- `render_carousel_v2.py:42`: `ROOT = HERE.parent` must become `HERE.parents[1]`, and `:213`
  `HERE.parent / "scripts"` must become `ROOT / "scripts"` (after the move, `HERE.parent` is `repurpose/`).
- `HERE` (the script's own folder) stays: `lane3_batch.py:38`, `queue_writer.py:208` and `render_carousel_v2.py:212`
  use it to import each other, which keeps working because the three move together.

**Code that loads them:**
- `video-creation/livestream-repurpose/graph/repurpose_graph.py:45`: `LANE3 = REPO_ROOT / "repurpose" / "lane3_batch.py"`.
- `video-creation/livestream-repurpose/graph/batch_graph.py:286` and `:1739`, and `run.py:1073`: put
  `REPO_ROOT / "repurpose"` on `sys.path` to import `queue_writer`.
- `repurpose/output/` stays where it is (`batch_graph.py:92`, `run.py:1116`).
- Leave alone: `repurpose/output/_build_bb_plan.py` (a finished batch's one-off) and comments that only name a script.
- No test loads them.

**Docs:** paths or commands in `repurpose/SKILL.md` (3), `.claude/agents/lane3-drafter.md` (2),
`ORCHESTRATOR-PLAN.md` (2), `schedule-tweets/langgraph.html` (3), `persona/persona.json` (1), and the usage lines
inside the three scripts. The dead-pointer rule catches a path; also read every bare-name mention (the same files plus
`playbooks/livestream-repurpose.md`) and search for `python <name>.py` by hand (Phase C missed two printed hints).

**Steps:**
1. Record every path the three scripts work out: load each one without running its main code, its own folder first
   on `sys.path`, and save the roots, the queue and image folders, the stage lock and the `sys.path` additions (the
   Phase C probe did exactly this).
2. `git mv` the three into `repurpose/scripts/` and fix their roots.
3. Fix the four lines in the graph files.
4. Fix the docs, the agent, the dashboard page and the usage lines.
5. Test:
   - the path record comes out identical;
   - the graph's sandbox run on a past plan: `python video-creation/livestream-repurpose/graph/run.py repurpose
     --batch <b> --plan repurpose/output/<b>-lane3-plan.json --test-sandbox <temp folder>`. It sends the queues,
     images, chat registry and `batches.json` to the temp folder and makes placeholder images (no browser). Read the
     code first to confirm nothing else is written (its checkpoint database, the dashboard's run list);
   - `render_carousel_v2.py --plan <a plan with code-v2 slides> --images-base <temp folder>` (the `70x`,
     `evaa-again` and `evaa-ath` plans have them): this path imports from the repo `scripts/` folder;
   - the check shows 0 dead pointers and no repurpose item.
6. Before merging, also confirm no livestream batch is running: the graph loads these scripts by path.

## Phase E: turn the rules on

1. Set area-top, log-place, temp-folder, library and dead-pointer to `enforce` (orphan-script waits for Phase G).
2. Add a full-repo scan that prints a warning at commit time: git ignores logs, so the staged check never sees one.
3. Shorten "Where files go" in the root `CLAUDE.md` to about 5 lines that point at the check. The same rule is
   restated in `video-creation/CLAUDE.md`, `video-creation/cache/README.md`, `video-creation/skills/cache_path.py`
   and `.githooks/pre-commit`.
4. Run the full check on master: it must come back clean.

Check the Stop hook's speed after turning rules on (0.6 s today): the orphan and dead-pointer rules read every tracked
file (about 6 s for a full scan), so at the end of a turn they should judge only recently changed files.

## Phase F: retention in cleanup

1. Find out whether a pipeline resume reads its old run logs (`video-creation/*/graph/data/`).
2. Add a cleanup target that skips the batch-status sync.
3. Sweep files over 30 days old in each area's `tmp/`.
4. Sweep `.log` files in the two `graph/data/` folders only for batches and projects marked complete and over 30 days
   old. Never touch the databases or state files there.
5. Test the target against a stand-in folder, never the real ones.
6. Dry run, show Mike the list, run it for real only on his OK (everything goes to the Recycle Bin).
7. Update `cleanup/cleanup.md`, and the check's messages about temp output (they don't promise a cleanup yet).

## Phase G: the orphan scripts

1. Show Mike the 23 orphan scripts below for a yes or no each. Delete the yeses; list each no under
   `scripts.entry_points` in `.claude/file-placement.json` with the reason.
2. Set orphan-script to `enforce`.
3. Add a line to the roadmap log in `C:\Users\mnede\Documents\Claude\workflow-enhancements\ROADMAP.md` (item K4).

The 23 (2026-12-10). Nothing names them, except where noted:
- `schedule-tweets/data/_append_meme_coins.py`
- `schedule-tweets/scripts/_diag_fb_recent_videos.py`
- `schedule-tweets/scripts/remove-time-guards.ps1`
- `schedule-tweets/scripts/serve_images.py` (may be a tool run by hand: ask)
- `video-creation/livestream-repurpose/scripts/_find_phrase.py`
- `video-creation/livestream-repurpose/scripts/apply_silence.py`
- `video-creation/livestream-repurpose/scripts/apply_silence_all.py` (only the superseded cut-silences section named it)
- `video-creation/livestream-repurpose/scripts/longform_desilence_bestcoin.py`
- `video-creation/livestream-repurpose/scripts/redo_silence_124.py`
- `video-creation/livestream-repurpose/scripts/search_phrases.py`
- `video-creation/livestream-repurpose/scripts/trim_video5.py`
- `video-creation/longform-edited/scripts/face_swap_batch.py` (named only in one project's PROJECT-LOG)
- `video-creation/longform-edited/skills/container-reference/_light-mode-experiment/_build_light.py`
- `video-creation/shorts/_tooling/_build_captions_meme.py`
- `video-creation/shorts/_tooling/_caption_transcribe.py` (named only in `SHARED-TOOLKIT.md` B5, the plan to merge the
  transcription scripts: decide there)
- `video-creation/vertical-ai-persona/kaspa-wise-man/prototype-fl-07/_build_captions_fl07.py`
- `video-creation/vertical-ai-persona/kaspa-wise-man/prototype-fl-07/_white-1x1/matte_video.py`
- `video-creation/vertical-ai-persona/scripts/_fix_keyframe_names.py`
- `video-creation/yuli-y-ana/_build/training-set-yuli-v2/_gen-bodies.sh`
- `video-creation/yuli-y-ana/_build/training-set-yuli-v2/_gen-faces.sh`
- `video-creation/yuli-y-ana/studio/_gen-angles-pink.sh`
- `video-creation/yuli-y-ana/studio/_gen-angles.sh`
- `video-creation/yuli-y-ana/studio/_gen-bare-walls.sh`

## Phase H: the rule set in every repo (added by Mike, 2026-12-10)

1. Move the check, its tests and its hooks into claude-toolkit as the `file-placement` plugin (the same shape as
   `harness-check`), with a starter rules file and a short "add it to a repo" doc.
2. social-media switches to the plugin and keeps its own `.claude/file-placement.json`; the results must be the same
   before and after.
3. cryptorich-web and claude-toolkit get their own rules files; cryptorich-web also gets `knip` for orphan files
   (roadmap K4).
4. Record it in the roadmap under K4 and H5.

## Lessons from 2026-12-10

- Before moving a script, record every path it works out and require the same list after: a wrong root fails silently.
- A folder that becomes two levels deep needs `mkdir(parents=True)` (the GIF screenshots would have crashed).
- After a move or rename, search messages, hints and usage lines too, not only paths.
- A planted name in a test, an example in the check, or a list in a plan must not be a real script's name, or the
  mention keeps a real orphan "alive". That is why `video-creation/todo/` counts as history in the rules file.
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
- The Recycle Bin holds the 1.28 GB recycled in Phase B until it is emptied.
