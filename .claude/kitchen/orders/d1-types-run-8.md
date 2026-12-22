# Order D1-8: every type error left that a kitchen may fix

_From: Mike, 2026-12-20, going to bed: "if the kitchens complete all tasks before i wake up in the morning, I think it
is ok to start a new order for all the remaining type fixes for the social media repo" (roadmap Track D, D1). It
starts after order D1-7, which ended 2026-12-21 08:07Z with all 10 tickets merged (6,104 -> 3,061).
The session ran `scripts/check-lane2-build.py` on master after D1-7's PR #83: 69 of 69 cases pass.
Start it with `python C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/kitchen/scripts/run_order.py
.claude/kitchen/orders/d1-types-run-8.md`.
**Kitchens at once:** claude-toolkit (order T16) and cryptorich-web (order W8) may be running too, each in its own
repo. Nothing here touches them.
Read order D1-7 (`d1-types-run-7.md`) first, its rules and its ledger's end: this order keeps D1-7's rules except
where it says otherwise. D1-7's one exception (the S20 bug fix) does **not** carry over: here no bug is fixed._

**One cook at a time** (Mike, after two memory stops on 2026-12-20; this overrides the kitchen file's 2), and one
taster at a time. Run one basedpyright or `scripts/check.py` at a time, and stop any test run a ticket started once it
has its answer. If Claude Code stops the order for low memory, a fresh chef picks it up from the ledger (chef.md,
"Picking up a stopped order").

## What I want

After D1-7 (master 5a4b299b, 2026-12-21) the baseline holds **3,061 errors in 96 files**: 3,025 in 95 files outside
D1-7's areas, and `cut_clips.py`'s 36. This order clears **2,828 of them, in 92 files**, so the total ends at 233.
The chef checks these numbers against master when it starts and records them in the ledger. Each ticket's files
end with no baseline entry. **What the files do stays exactly the same.** They run Mike's live video tools (the long
video formats, the run queue, the chunked renders, music and effects, captions), the X reply bot and the repurpose
queues, so a behaviour change here breaks real runs or real posts.

**Left out, and why** (the final report lists them for Mike):
- `scripts/check-lane2-build.py` (159), `scripts/persona-lint.py` (26), `scripts/check-fable-fallback.py` (12): check
  files. The blast-radius rule `check-files` asks a person before they change, so a kitchen can't. 197 errors.
  **Changed 2026-12-21, Mike: "yes".** They are now ticket T10, and the session opened them to this order (PR #88). With T9 and T10
  the order clears all 3,061 in 96 files, so the total ends at 0, less anything a ticket can't finish. T10's
  taster also runs `python scripts/check-lane2-build.py` before and after: 69 of 69 both times.
- `video-creation/livestream-repurpose/scripts/cut_clips.py` (36): D1-7's T4 found a real bug in it (a phrase missing
  from the transcript crashes the script, ledger "Found along the way"). The check won't pass an edited file that
  keeps any of its few old errors, and this order fixes no bug, so the file stays untouched.
  **Changed 2026-12-21, Mike's answer: "you can fix it."** It is now ticket T9 (see "The pieces"), so the order
  clears 2,864 in 93 files and the total ends at 197 (the three check files).
- Anything D1-7 left in its own areas: it goes in the ledger as left over, not cooked here.

Kinds of error on 2026-12-20, outside D1-7's areas: mostly unknown or missing parameter types (about 2,800 with the
left-out files). Then argument types (about 216), `reportTypedDictNotRequiredAccess` (124), missing type arguments
(118), attribute access (91), lambdas (87), optional member access (54). The `reportTypedDictNotRequiredAccess` rule
from D1-7 holds: fixed in the type when the key is always set first, otherwise the code stays and it goes on the
Waiting line.

## The pieces

Eight tickets, one PR each, sized like D1-7's:

| Ticket | Files | Errors |
|---|---|---|
| T1 | longform-presentation `skills/script/` (5 files) and `skills/spotlight/` (4 files) | 377 |
| T2 | longform-presentation's other skills: `card-overlays/` (3), `clip-insert/` (2), `code-zoom/`, `desilence/`, `music-bed/` (2), `thumbnail/` | 394 |
| T3 | `video-creation/longform-discussion/scripts/` (3 files) and `video-creation/topic-radar/` (2 files) | 382 |
| T4 | `video-creation/skills/run-queue/` (3), `skills/chunked-render/`, `skills/cache-cleanup/` (2) | 330 |
| T5 | `video-creation/skills/music-sourcing/scripts/` (9), `skills/sfx-library/`, `skills/usage-ledger/` | 341 |
| T6 | `video-creation/assets/transitions/` (3), and the skills `desilencer`, `captions`, `linkedin-cut`, `defumbler`, `filler-removal`, `cover-blackout`, `burst-removal` | 329 |
| T7 | `video-creation/shorts/_tooling/` (5), skills `elevenlabs-lipsync` (3), `envato-broll` (2), `overlay-alpha` (2), `receipt-capture`; `yuli-y-ana/channel/`, `watch/hyperedit-analysis/` (2), `whiteboard/scripts/`, `vertical-ai-persona/` (4), `ai-engineering/skills/` (2) | 315 |
| T8 | `x-reply-guy/scripts/` (8), `repurpose/scripts/` (3), and the root `scripts/` files that aren't check files: `pr_stats.py`, `publish-shorts.py`, `register_batch.py`, `sibling_repos.py`, `test_check_file_placement.py`, `test_persona_lint.py`, `test_pr_stats.py` | 360 |
| T9 | `video-creation/livestream-repurpose/scripts/cut_clips.py`: fix its bug, then type it (added 2026-12-21, Mike: "you can fix it.") | 36 |
| T10 | The three check scripts: `scripts/check-lane2-build.py` (159), `scripts/persona-lint.py` (26), `scripts/check-fable-fallback.py` (12). Typing only, as T1-T8. See "Part 2" | 197 |
| T11-T16 | The found bugs, see "Part 2" | |

- Every ticket is in its own area, so any order works. With one cook, start with the biggest.
- **The baseline file is shared** and is the only expected conflict: handle it as D1-7 did (merge `origin/master`,
  take master's baseline, let basedpyright drop the ticket's entries again, check the diff only removes). No rebase,
  no force push.
- A ticket changes only its own files and, if it needs one, a new types module in its own folder. A fix that needs a
  file in another ticket or outside this order (`sibling_repos.py` is imported widely; `longform-edited/graph/common.py`
  is shared) isn't made there: it goes on the Waiting line.
- **Extra care, because these run Mike's machine while he sleeps:**
  - T4: the run queue and the chunked render drive every video run. Never run `run_queue.py` with any command but
    `status` (the merge gate), never run `chunked_render.py`, and never run the cache clean-up. Their tests run only
    through `scripts/check.py`.
  - T8: `x-reply-guy` posts on X, `publish-shorts.py` and `repurpose/scripts/queue_writer.py` write the posting
    queues. Never run them, and never import them in a way that runs their top level.
  - T5 and T3: `soundstripe.py`, the license and playlist scripts, `topic-radar`'s fetches and `longform-discussion`
    reach paid accounts or the network. Never run them.

## Part 2: the found bugs (added 2026-12-21)

Mike, 2026-12-21, on the 197 in the check scripts: "yes". On the bugs D1-7 found and didn't fix: "can we fix them
now?" So this order also fixes what D1-7's ledger (`ledger-2026-12-20-204239Z.md`, "Found along the way") and this
ledger found. The tickets below come after the tickets in flight. Among them, T11 goes first, because it touches
the live posting, and T16 goes last, because its new search paths may surface errors in other tickets' files.
Otherwise the chef picks the order. One cook, as before.

**How every fix in Part 2 is made** (these replace "no bug is fixed" for T11-T16 only):
- Each fix is its own commit, with a test shown red on the code before it first. The PR body lists each fix and
  its test.
- Tests use stand-ins only: made-up data in a temp folder, the browser, ffmpeg, the network and every platform
  faked. Nothing posts, renders, opens Chrome, spends credits or reads Mike's real queues or media. Every
  blast-radius rule still holds.
- What changes is the buggy path only. Everywhere else, behaviour stays exactly the same, and the taster's `ast`
  comparison names each difference and finds no other.
- If the right behaviour isn't clear from the code, its docs and git history, the cook doesn't guess: the chef
  puts the options on the Waiting line and the ticket goes on without that one fix.
- A file a fix edits must also pass check-edited-types, as in T1-T8.
- A comment or doc that is wrong is just corrected.

| Ticket | What |
|---|---|
| T11 | **The posters.** `schedule-tweets/scripts/lib/strip_hashtags.py` `build_caption` can give None. Then `post_rumble_short.py`, `post_fb_short.py`, `post_bitchute_short.py` and `post_x_short.py` crash on `len()`, and with hashtags the caption starts with the literal word "None" (`post_ig_reel.py:262`, `post_tiktok_short.py:199`, `post_yt_short_api.py:434` pass the same expression). Fix: a short with no caption text stops before any browser or API call, with a clear message naming the short, the way each poster already stops for other missing data, so the queue never shows it as posted. Also: `recapture_rumble_url.py:152-153` (the short removed from `shorts.json` mid-run: say so and write nothing, instead of crashing); `lib/longform_queue.py:103-107` (the success print moves out of the try, so a print error can't report a written file as "write failed"); `post_yt_short_api.py` `find_via_rss` with `attempts <= 0` (raise a clear `ValueError`, not `raise None`). |
| T12 | **The livestream graph** (`video-creation/livestream-repurpose/graph/`). (1) The S20 limit: in a fix round with a missing or broken worklist, `_run_generator` (`batch_graph.py:1103-1104`) hands `gen_batch.py` the bad file, so make `gen_batch.py` get the same list `clip_images` uses. (2) `clip_image_check` (:1369, `or`) and `clip_images` (None only) treat an empty worklist differently: make them agree, on whichever the code shows is meant. (3) `BatchState.source` and `media_dir` hold None on a `--batch` re-drive without `--source` (`run.py:1636/1641/1656`): type it and handle it where it's read. (4) `RepurposeState.expected_entries` can hold None: stop it at the plan check if no real plan in the repo lacks both ids, else the Waiting line. (5) `repurpose_graph.py:277`, the stub branch's `_cmd_for(state, 'lint', None)`. (6) Stale text: `posting_graph.py:40-41` (the JS posters were deleted 2026-11-22), `schedule-tweets/langgraph.html:1066` (`_run_streaming` is now `run_streaming`), `longform-presentation/media/standard/Architecture-decisions/RESEARCH.md:107` (`API_OVERLOAD_WAIT_S` lives in the toolkit's `headless_agent.py`). The taster runs `python scripts/check-lane2-build.py` on the branch: it drives the graph's build step with fakes in a temp folder and must stay 69 of 69 (more if the ticket adds cases). |
| T13 | **Video tools.** `livestream-repurpose/skills/remotion-shorts-build/scripts/render_short.py:99-100`: a 0/0 or N/A frame rate ends in the tool's FATAL line, not a traceback. `longform-edited/scripts/short_spans_from_16x9.py:144/:150`: the face-crop values from `face-crop.json` are computed and never used; find out from git history and the skill's docs whether the crop should use them; if that isn't clear, the Waiting line. The same for the unused values at `desilence_synced.py:109` and `measure_face_crop.py:75`: used if they were meant to be, removed if they are dead. `face_swap_batch.py` `sidecar_single`: check ffprobe's return code. `mix_music.py` docstring line 9 (CARD_T/PAUSE after the rename). `window_kinds.py:136`: the mixed-mode rows typed. |
| T14 | **The presentation, discussion and radar tools** (this order's finds). `longform-presentation/skills/clip-insert/clip_insert.py:139-142`: `bake()` stops with a clear message on a malformed `[INSERT]` line; its docstring at :95. `music-bed/music_bed.py:58`: call `tempfile.gettempdir()` instead of a second python. `skills/spotlight/render_spotlight.py:79`: the redundant assert. `skills/script/script_common.py:16-24`: the docstring's returned keys. `longform-discussion/scripts/discussion.py:775,787`: `cmd_tabs` calls `tab_target` once. `topic-radar/build_dashboard.py:789`: a `fetched_at` that doesn't parse shows as unknown and the dashboard still builds. `topic-radar/CLAUDE.md`: the files table lists `radar_types.py`. Anything T4-T10 find later joins this ticket or a new one at the end, under the same rules, unless it needs Mike's call. |
| T15 | **Clean-up tools.** `cleanup/remotion_comps.py:160/:167`: a valid `import{X} from './y'` line is read like any other import, not a crash. `cleanup/test_logs_and_temp.py:93` reads the plan as `Plan`, so `logs_and_temp.plan` returns `Plan` like the other three targets. |
| T16 | **Check config, last.** `pyrightconfig.json`: add the search paths the checker misses: `schedule-tweets/scripts/lib`, the root `scripts/` (`sibling_repos`), `stage_lock`, `cache_cleanup`, `window_kinds` (the graph environment), `clip-evals` (the livestream graph and `schedule-tweets/scripts` environments), and an environment for `longform-edited/skills/board-camera` like its siblings. Every error the new paths surface is fixed for real, with no baseline entry added or re-keyed; if they surface more than about 300, the chef splits the ticket. `ruff.toml`: drop the stale F401 ignores (`gen_captions_generic.py`, `parse_transcript.py`, `setup_render_assets.py`, `posting_graph.py`) and any other the check shows is stale. `.claude/code-limits-baseline.json`: the six `run.py` functions held above their size (`main`, `main_cut`, `main_tighten`, `main_finish`, `main_publish`, `main_post`) go down to their real size. `.claude/kitchen.md:13`: "Worktree setup" names building `.venv-check`. The taster proves each config change only tightens. |

Not in Part 2, because they aren't bugs: the three dicts typed `dict[str, Any]` because the code reshapes them
(`clip_evals.py:596`, `batch_graph.py:130`, `mix_music.py:356/:362`), and lane 3's router typed with the batch
state (`batch_graph.py:1698`). They go in the final report as candidates for a later order. Putting
`check-lane2-build.py` into `scripts/check.py` isn't in it either: `check.py` stays locked. T10's cook reports
whether CI has what that check needs, and the session decides.

## Rules for this order

D1-7's rules, word for word, with these changes:
- **One exception, T9 (Mike, 2026-12-21: "you can fix it.").** `cut_clips.py`'s bug is fixed: when
  `find_phrase_start`, `find_phrase_end` or `seg_end_after` gives None, the prints after the lookups (:68, :81, :91,
  :103, :117, :124, :139) must not crash, so the script reaches its own skip (:177-179) and says which clip was
  skipped. For clips whose phrases are all found, the printed lines, the ffmpeg commands and the files written stay
  exactly the same. The fix is its own commit, with a test shown red on master first. The test uses stand-ins only:
  a made-up transcript in a temp folder, ffmpeg faked, nothing written under the repo, and the real media and
  transcript never read. The script itself is never run. If the test needs the top-level code moved into a
  function, that move is named in the PR and the taster's `ast` comparison allows it and nothing else. Then the
  types, as for every other file. The PR body names the fix first.
- **No other bug is fixed in T1-T10.** D1-7's S20 exception doesn't apply. Part 2 (T11-T16) has its own rules. A real bug the types reveal goes in the PR body and in
  "Found along the way". If it blocks a file (the check won't pass a file that keeps a few old errors), the file stays
  untouched and goes in the final report, as `cut_clips.py` did.
- The unused-import rule is D1-7's corrected one (lines 80-84 of its order).
- `.claude/blast-radius.json` doesn't change, and nothing works around one of its refusals. The session opened six
  check files to this order (PR #88, the rule's `except` list) for T10 and T16 only. Those tickets may only tighten
  a check. `scripts/check.py`, the workflows, the hooks and the type baseline stay locked.

## Done means

- `python scripts/check.py` passes, the full run, before each PR.
- After each ticket, none of its files has a baseline entry. At the end, none of the 92 files has one, and the total
  is the starting count minus what was cleared, with no entry added or re-keyed.
- **The behaviour is unchanged, shown by code:** the taster's `ast` comparison, exactly as D1-7's "Done means" says.
- The taster puts one wrong annotation into each changed file, shows the check go red, then restores it.
- No held file is longer than its limit in `.claude/code-limits-baseline.json`.

## Merge

As D1-7: merge on `claude[bot]`'s approval and a passing CI `check`, only while the run queue is empty and no
posting, pipeline or image script is running. T4 and T8 matter most: never skip the gate. If a fast-forward of the
main checkout is refused, record it and leave the main checkout alone; it has other sessions' local changes.

## At the end

The final report gives Mike: the count before and after, each PR, the left-out files with their counts and reasons,
every bug found, and anything on the Waiting line.

## How it ended (2026-12-22)

All 18 tickets merged, none blocked or dropped: PRs #85 to #87, #89 to #95, #97, #99 to #101 and #103 to #106, each
approved by `claude[bot]` on the first review, with the pipeline gate held at every merge. The type baseline went from
3,061 errors in 96 files to 17 in 1 file: 3,044 cleared, none added or re-keyed. The 17 are in
`video-creation/skills/run-queue/test_write_rc.py`, which needs pytest in the checker's environment (`.venv-check`) or
stubs: Mike's call. Over the order: 23 cook rounds, 3 taster fails (T13, T15, T17), 0 review rounds.

Part 2 fixed the found bugs, each with a test that was red first: the posters' missing caption (a short with no
caption now stops before any browser or API call), cut_clips' missing-phrase crash, the livestream fix round's broken
worklist (S20's limit), render_short's 0/0 frame rate, bake's malformed `[INSERT]`, chunked_render's `--frames`,
parse_root's import written without a space, and more. T16 dropped 34 stale Ruff ignores (199 -> 165 pairs) and
lowered the size baseline to today's sizes (36 lowered, 2 dropped); T18 gave the type checker 29 missing search paths
and a board-camera environment and fixed the 3 errors they surfaced.

The session's own PRs: #88 (the blast-radius `except` list for T10 and T16), #96 (Mike: "Yes, you can add an exception
to that rule for this order only.", the matching line in `.claude/kitchen.md`, plus the "Worktree setup" fix that was
T16's kitchen.md item) and the PR that brings this file into history, which takes both exceptions out again and
corrects `RESEARCH.md`'s overload-wait row (the order's T12 stale text, in a media folder the kitchen doesn't write).

Stops: three memory stops (2026-12-21 about 12:00Z, a pause by the session at about 15:40Z while Mike's browsers took
about 15 GB, and one at 06:21Z, just as the order finished) and the weekly usage limit (2026-12-21 about 19:30Z until
the 8 PM ET reset). Each fresh chef run picked up from the ledger.

Mike's answers during the order: cut_clips "you can fix it." (T9); the check scripts "yes" (T10); the found bugs "can
we fix them now?" (Part 2, T11 to T17); the kitchen.md exception (above); remotion_comps' `IMPORT_RE`: "Leave it as it
is, since nothing uses that style today." (T15's item B reverted).

Left for Mike (the ledger's Waiting line): (1) pytest in `.venv-check` or stubs for `test_write_rc.py`'s 17; (2) an
empty image worklist in a livestream fix round: option A, empty is valid everywhere, or option B, empty after round 0
is a broken file and the last good list is restored (the taster reads the code as B); (3) the comp clean-up now reads a
`Root.tsx` import written without a space, but the import graph still doesn't see it: leave it, or make `parse_root`
stop on it. Nothing uses that style today.

Found, not fixed: 71 items in the ledger's "Found along the way", mostly stale docs and comments. Among them:
`render_comp.py`'s `--frames` and chunked_render's `--deadline`; persona-lint passing a file that isn't JSON;
`scripts/check-lane2-build.py` never run by `scripts/check.py` or CI (it needs `langgraph-checkpoint-sqlite`, which
`scripts/requirements-check.txt` lacks); and 33 repo-local imports the checker still can't resolve.
