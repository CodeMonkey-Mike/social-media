# Order D3-2: every remaining file within the size limits

_From: Mike, 2026-12-27: "let's get cracking and just tackle them all" (roadmap Track D, D3). It takes over the four tickets
D3-1 left (its T17, T18, T38, T39). Start it from the main checkout with
`python C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/kitchen/scripts/run_order.py
.claude/kitchen/orders/d3-size-limits-run-2.md`._

## What I want

The size list, `.claude/code-limits-baseline.json`, holds 390 entries in 148 files. Limits: 500 lines a file, 80 a function,
complexity 12, nesting 4 (`.claude/code-limits.json`). At the end only the four check files named under "Not in this order"
are on it. **What the scripts do stays exactly the same:** the same files written, the same prompts letter for letter, the
same commands in the same order, the same messages and exit codes. They make and post Mike's videos.

**It won't all fit in one run.** Leave every merged step complete by itself, so stopping after any ticket leaves a working repo.
Plan the first wave's tickets now, and each later wave's when you reach it.

**How to split** (`CLAUDE.md`'s code design rules). A split that meets the numbers and breaks these fails its tasting:
1. **One job per function and module,** named for its job. Never `part1`/`part2`, `helpers2` or `misc`.
2. **Extend, don't edit.** An `if/elif` on a kind becomes a table of handlers where that is the natural shape.
3. **A wrapper keeps the promise.** It takes what the wrapped function takes and passes on what it doesn't use.
4. **Only what it uses.** A new function takes the values it needs, never a whole plan, row, file or state for one key of it.

**Size of a ticket:** one big file, or two to six small ones from the same folder that a cook finishes in one sitting. Most of the
128 files under 500 lines have one or two functions to split, so they don't get a ticket each.

## How many kitchens at once (Mike, 2026-12-27; it overrides the kitchen file's 2)

- **While a video run is in the run queue: two.**
- **Queue empty: up to six,** "if resources permit".
- Cooks and tasters count together.
- **Memory decides below that.** Look before each start (`(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory`, in KB):
  the first needs 5.5 GB free, every further one 8 GB. Under 5 GB start nothing; wait for one to end.
- **Heavy runs take a turn.** `scripts/check.py`, basedpyright and a whole test folder are heavy. Before one, an agent makes the
  folder `/tmp/d3-2-heavy-1` or `/tmp/d3-2-heavy-2` with a plain `mkdir` (it fails when the folder is taken: wait and try again) and
  removes it with `rmdir` as soon as the run ends. Under 8 GB free only `-1` is used. One older than 30 minutes was left behind
  by a stopped agent, and may be removed with `rmdir`. Put this in every ticket.
- No room for a full check for 20 minutes: the taster gives its verdict without it and says so. GitHub runs the same check
  on the pull request, and nothing merges before it is green.

## Merging, while videos run

The kitchen file's two conditions hold: the run queue is empty and no posting, pipeline or image script runs. Tonight that can take
hours, so **a merge that waits never stops the work:** open the pull request, let it be reviewed, set it `at-the-pass`, and start
the next ticket. Look at the queue again after each cook or taster ends, and merge everything that is ready when it is empty.
- At most ten pull requests wait at once. At ten, wait for the queue.
- Every ticket shrinks the same size list, so waiting pull requests will conflict there. Give the one next in line its merge round
  (merge `origin/master` in, run `--shrink` again) when its turn comes, not before. No rebase, no force push.
- Two tickets on one file go one after another. Merge master into the later one only after the earlier one is merged.
- The merge method is a pull request on `claude[bot]`'s approval and a green CI `check`, as in the kitchen file.

## First wave: what the video runs don't use

### 1. Posting a short: `schedule-tweets/scripts/`
`post_bitchute_short.py` (656 lines; `main` 503), `post_fb_short.py` (591), `post_ig_reel.py` (582), `post_rumble_short.py` (542),
`post_yt_short_api.py` (527), `post_tiktok_short.py`, `post_x_short.py`.

### 2. Posting to a feed: `schedule-tweets/scripts/`
`post_yt_community.py` (643), `post_yt_quiz.py` (582), `post_yt_poll.py`, `post_x_poll.py`, `post_thread.py`, `post_tweet.py`,
`post_ig_single.py`, `post_ig_carousel.py`.

### 3. Uploading a long video, and the small ones: `schedule-tweets/scripts/`
`upload_longform_facebook.py` (534), `upload_longform_bitchute.py`, `upload_longform_rumble.py`, `_diag_ig_reel.py`,
`inspect_fb_video.py`, `recapture_rumble_url.py`, `reconcile_short_urls.py`, `serve_dashboard.py`.

**For pieces 1 to 3:**
- **These post for real, on Mike's logged-in accounts.** Nothing proves them by a run, dry or not. Tests import them with
  the browser (Playwright), every request, `subprocess`, the clock and the queue files replaced, and a test that forgets one fails
  instead of reaching out: each test file blocks a real browser launch and a real socket first.
- **The danger is a double post, or a post marked wrong.** Pin the order of the steps: what is clicked, typed and waited for, when the
  queue entry changes state, and what happens on each way out (not logged in, no such entry, already posted, upload failed, link
  not found). Selectors and waiting times are pinned letter for letter and number for number.
- They are run by path, by Mike's sessions, by the dashboard and by the livestream post graph. Path, options, output and exit codes stay.
- Several do the same thing with small differences. Shared code is made only where the old code is the same, line for line.
  A difference is kept, even when it looks like a slip, and goes in "Found along the way".
- `test_poster_caption_stop.py` and the tests in `lib/` already pin some of it.

### 4. `video-creation/skills/music-sourcing/scripts/`
`soundstripe.py` (637), `analyze-music.py`, `_license_capture.py`, `_playlist_download.py`, `_playlist_enum.py`,
`_register_playlist.py`, `download_ss_sfx.py`.
- A real download records a license on Mike's account: browser and requests replaced in every test. The library files these
  scripts write (catalog, licenses) are made-up copies in a temp folder.
- `analyze-music.py` has a hyphen in its name and is run by path; its numbers are pinned on small made-up sound, made in the test.

### 5. `video-creation/assets/transitions/`
`_build-bearmarkets-rows.py` (661), `_build-scary-rows.py`, `_gen_galleries.py`.
- They write catalog rows and gallery pages. The output is byte for byte the same from the same made-up input, and the real
  catalog and galleries are never written. Long lists of rows move to data files with every reason kept, as D3-1's piece 1 did.

### 6. `x-reply-guy/scripts/`
`post_replies.py` (`main` 198 lines, complexity 69), `auto_reply_post.py`, `auto_reply_scan.py`, `generate_reply_images.py`,
`post_image_reply.py`, `scrape_feed.py`. The rules of pieces 1 to 3 hold: these reply for real.

### 7. `cleanup/`
`cleanup.py`, `reconcile_batch_status.py`, `remotion_comps.py`, `targets/logs_and_temp.py`, `targets/schedule_tweets.py`,
`targets/video_creation.py`.
- **They decide what gets deleted.** For made-up folders, the plan (what goes, what stays, and why) is the same, entry for entry, also for
  the cases that must be kept: a batch still in production, a file a queue still names. The Recycle Bin, the ChatGPT clean-up and
  the Remotion repo are replaced in every test.

### 8. Loose ones
`scripts/pr_stats.py`, `scripts/publish-shorts.py`, `video-creation/topic-radar/fetch-x-policy.py`,
`video-creation/whiteboard/scripts/render_styles.py`. `publish-shorts.py` moves a batch into the live posting queues: made-up queue
files only.

## Second wave: the graphs

Start it when the run queue is empty. If the first wave is all built and the queue still isn't, start it anyway: a worktree
touches nothing that runs, and only the merge waits.

### 9. What D3-1 left
- `video-creation/longform-edited/graph/longform_graph.py` (649): building and checking the comp (its T17), then mixing, the final
  render and staging (T18).
- `video-creation/livestream-repurpose/graph/run.py` (1,031): repurpose and post (T38), then intake, batch, lane3 and status (T39).
- What each takes out, and its traps, is written down in D3-1's record, `.claude/kitchen/ledger-2026-12-24-030157Z.md`: the four
  lines of 2026-12-25 03:16Z, and the line of 11:04:36Z. Read them before writing these tickets. Pieces 3 and 7 of
  `d3-size-limits-run-1.md` still hold.

### 10. `video-creation/longform-edited/graph/`
`short_graph.py` (1,473, 18 entries), then `common.py` (770), `vertical_graph.py` (585), `ytpost_graph.py` (522), `run.py` (506).
- After piece 9's `longform_graph.py`: `short_graph.py` and `vertical_graph.py` use it as `G.<name>`.
- `common.py` is imported by all of them, so it goes when no other ticket in this folder is open.
- Node names, `ORDER`, state keys, stored classes, checkpoint files and thread names don't change: projects are resumed for days.
- One ticket per stage of `short_graph.py`, one after another.

### 11. `video-creation/livestream-repurpose/graph/`
`intake_graph.py` (702), `repurpose_graph.py`. The same rules. The trap of D3-1's piece 2 (names the two checks replace with fakes)
still holds for anything near `batch_graph.py`.

## Third wave: the tools the video runs call

They are run by path from the graphs and by agents: list every user first (graphs, agent files, skills, playbooks). Paths, options,
machine-read lines, written files and exit codes stay.

### 12. `video-creation/longform-edited/scripts/` (23 files)
Biggest: `render_cover_plan.py` (`render_broll` 191 lines, complexity 84), `yt_delivery.py` (90), `list_face_joins.py` (58).

### 13. `video-creation/longform-edited/skills/` (15 files)
Biggest: `lint_screenplay.py` (`lint` 104), `lint_edit_plan.py` (89), `gen_editplan.py` (85), `lint_transition_assets.py`,
`lint_transitions.py`. A lint gives the same findings, in the same order and words, on good and bad input. No threshold changes.

### 14. `video-creation/longform-presentation/skills/` (15 files)
Biggest: `code_zoom.py` (509 lines), `lint_script.py` (83), `script_common.py` (62), `cue_scenes.py`.

### 15. `video-creation/livestream-repurpose/scripts/` (6) and `skills/` (3)
With `test_clip_evals.py`, a test file whose `main` is 284 lines: every assertion it has today is still made.

### 16. `video-creation/skills/` (17 files, without music-sourcing), `video-creation/shorts/_tooling/` (4), `repurpose/scripts/` (3)
- `run_queue.py` and `stage_lock.py` decide who owns the machine and the ChatGPT browser. No test touches the real queue or lock.
- `usage_ledger.py` (9 entries) keeps Mike's record of used assets: made-up copies only.
- `lane3_batch.py` and `queue_writer.py` (`validate_lane3_plan` 91) write Mike's queues: made-up copies only.

## Not in this order

`scripts/check-lane2-build.py`, `scripts/check.py`, `scripts/check-remotion-render.py` and `scripts/persona-lint.py` define the checks. The
blast-radius rules close them to the kitchen, and Mike hasn't opened them.

## Rules for this order

- **Test first.** Before a function is split, a test pins what it does today on small made-up inputs, with every agent, subprocess,
  network call, browser and clock replaced. It is green on the old code, is committed with the split, and stays green. Where a
  test already pins it, name it in the pull request instead.
- **Nothing real runs:** no `run.py`, agent, render, ffmpeg on a real video, image, music, upload, reply or post. No real project, batch,
  queue or library file is written.
- **A bug found on the way is reported, not fixed** ("Found along the way").
- **New code meets every limit and is strictly typed.** The type baseline is empty and stays empty. No `__all__`, ignore or
  switched-off rule to hide an error.
- **The size list only shrinks,** and only by running
  `python C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/code-limits/scripts/code_limits.py --shrink` from the worktree's root.
- **What may change:** the scripts the pieces name, new modules, data files and tests beside them, their callers' imports,
  instructions that name moved code, and the size list through `--shrink`. No check file, `ruff.toml` included.
- **Temp files** go in one folder per ticket, `/tmp/d3-2-<ticket>/`, and the agent that made it removes it at the end.

## Done means

- `python scripts/check.py` passes, the full run, before each pull request (or on GitHub, as said under memory).
- After each ticket its files' entries are gone from `.claude/code-limits-baseline.json`.
- **The taster shows each pinning test can fail:** it changes one line of behaviour in its own worktree, sees red, and restores it.
  Breaks run through the kitchen plugin's `capped.py`. A test line that can never go red goes back to the cook. It also reads
  old against new: every moved line is moved, not changed, or the change is named in the pull request.
- The taster says, for each new module, which one job it has. If it needs an "and", it goes back.
- A change the cook left out of the report, that can't alter behaviour, is named in the pull request and is not a fail by itself.
