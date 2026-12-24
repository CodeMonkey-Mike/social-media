# Order D3-1: the three biggest scripts within the size limits

_From: Mike, 2026-12-23, for the night: `build_captions.py`, then `batch_graph.py`, then `longform_graph.py` (roadmap
Track D, D3). Mike, the same evening: split them by the code rules at the same time. Start it from the main checkout with
`python C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/kitchen/scripts/run_order.py
.claude/kitchen/orders/d3-size-limits-run-1.md`._

**Kitchens at once: three** (Mike, 2026-12-24, on going to bed: "i stopped a lot of resources. feel free to open many
kitchens now"). It overrides the kitchen file's 2, and nothing waits for the backend's order any more. One works on
`batch_graph.py`, one on `longform_graph.py` and one on pieces 4 to 6. Tickets on the same file still go one after another.

**More files, added the same night** (Mike, 2026-12-23: "we will try to tackle some more large files"): pieces 4 to 6
below. They share no code with the first three. The third kitchen takes them, in that order, side by side with the
other two. `longform_graph.py` never waits for them.

**Four more, added 2026-12-24 in the morning** (Mike, on stepping away: "open up at least three kitchens for the social
media repo to keep working on those large files"): pieces 7 to 10 below. **Three kitchens, and a fourth only while more
than 12 GB is free** when it starts. One stays on `longform_graph.py`. The others take pieces 7 to 10, one file each.

## What I want

Limits: 500 lines a file, 80 a function, complexity 12, nesting 4 (`.claude/code-limits.json`). What the old code broke
is held in `.claude/code-limits-baseline.json`. At the end these files, and every module cut from them, have no
entry there. **What the scripts do stays exactly the same:** the same files written, the same prompts to the agents
letter for letter, the same commands in the same order, the same messages and exit codes. They make Mike's live videos.

**It is long, and it may not all fit.** Work in this order, and leave every merged step complete by itself, so stopping
after any ticket leaves a working repo.

**How to split** (`CLAUDE.md`'s code design rules, Mike 2026-12-20). A split that meets the numbers and breaks these fails
its tasting:
1. **One job per function and module.** Reading files, calling an outside program and deciding are separate functions. A
   module is named for its job. Never `part1`/`part2`, `helpers2` or `misc`.
2. **Extend, don't edit.** An `if/elif` on a kind becomes a table of handlers where that is the natural shape.
3. **A wrapper keeps the promise.** It takes what the wrapped function takes and passes on what it doesn't use.
4. **Only what it uses.** A new function takes the values it needs, not the whole state it reads one key from.

## The pieces

You make the tickets, one pull request each, sized so a cook finishes in one sitting. What I know already:

### 1. `video-creation/skills/captions/build_captions.py` (4,255 lines; `cleanup` 28, `build_montserrat` 16)

- **About 3,870 lines are three lists:** `CORRECTIONS` (45 rows), `PHRASE_CORRECTIONS` (447) and `PROTECTED_DOUBLES` (52).
  Nine lines in ten are comments that say why a row exists. They move to data files beside the script (JSON), each row
  with its values and its comment as a `why` text. **No reason is lost.**
- **The order of the rows matters:** the first match wins.
- **Proof:** the loaded lists equal the old lists, value for value and in order. Every old comment line's words are found
  again in the data. And the script's output is byte for byte the same, before and after, for both styles, on small word
  files made for the test (real words files may be read, never written).
- **The script keeps its path and command line.** `short_graph.py`, `longform_graph.py`, `short_captions.py` and
  `build_project_captions.py` run it by path, from other folders, so it finds its data beside itself.
- **People and agents add rows to these lists all the time.** Update what tells them where:
  `.claude/agents/shared/captions-builder.md`, `video-creation/skills/captions/captions.md`,
  `video-creation/skills/README.md` and the other current instructions that name the lists. Leave history (project logs)
  as it is. A row of the wrong shape, or an `N`-word match with a replacement longer than it, stops the script with a
  clear message: today the second one silently loses words. That check is the one new behaviour allowed; if a row that
  exists today breaks it, leave the check out and put the row in "Found along the way".

### 2. `video-creation/livestream-repurpose/graph/batch_graph.py` (1,919 lines; 9 functions too complex)

**The trap, and it is a dangerous one.** `scripts/check-lane2-build.py` runs the real graph with its outside effects
replaced by fakes, by setting names on the `batch_graph` module: `SHORTS`, `DATA`, `spawn_agent`, `_run_generator`,
`_stage_lock`, `_beat`, `pid_alive`, `CHATGPT_TURNS` and `time`. `scripts/check-fable-fallback.py` does the same with `DATA`,
`_beat` and `claude_cmd`. If moved code uses its own copy of one of these, the fake no longer reaches it, and the check
then **starts real agents and real image generation in Mike's ChatGPT**.
- Those two checks are check files: the kitchen can't edit them. So the names they set stay in `batch_graph.py`, and
  moved code gets them **passed in** from there when it runs. It never imports or defines its own.
- **First ticket: a test for this trap,** before anything moves. It reads the source of every module cut from
  `batch_graph.py` and fails when one of them imports, defines or reaches around for one of those names. It also proves
  that the list of names is still what the two checks set.
- **Never run `check-lane2-build.py` or `check-fable-fallback.py` on moved code until that test is green on it.** Then
  `check-lane2-build.py` must pass with the same number of cases as before (69 on 2026-12-21), for cook and taster.
- **These names are used from outside,** and stay importable from `batch_graph`: what `run.py`, `clip_evals.py`, both
  checks and the tests take from it.
- **A run that stopped can be resumed from its checkpoint,** so node names, state keys and the thread's shape don't
  change, and no class that a checkpoint stores moves to another module.
- Natural pieces: paths and the registry; the gates and their evals; the build step (plan, images, image check, build,
  and its slots); publishing and the final check; lane 3; the status report.

### 3. `video-creation/longform-edited/graph/longform_graph.py` (3,650 lines; 40 entries)

- **`short_graph.py` and `vertical_graph.py` use it as `G.<name>`,** and `run.py` imports three names. Point each at the
  new module where that is clear, or keep the name importable from `longform_graph`. Never leave one broken: a test
  resolves every `G.<name>` they use.
- **Node names, `ORDER`, state keys and stored classes don't change,** as above: projects are resumed for days.
- One ticket per stage, one after another, because they share the file. Natural stages: starting a project and the
  screenplay; the spine (compress to its final check); the enhanced audio; coverage and whiteboard checks; music; assets
  and the whiteboard lane; the edit plan, transitions and face style; card pauses and captions; building and checking
  the comp; mixing, the final render and staging.
- The biggest: `comp_build` 145 lines, `coverage` 136, `card_pauses` 129, `assets` 121, `_cover_plan_check` 119 with
  complexity 77.

### 4. `video-creation/longform-discussion/scripts/discussion.py` (867 lines, 13 entries) and `topics_doc.py` (588, 8)

- Mike runs `discussion.py` by path with its subcommands. Its path, its commands, their options, output and exit codes
  stay the same. What `test_discussion_tabs.py` takes from it stays importable.
- It reaches out to the web, a browser and downloads. The guard refuses running it, so nothing is proved by a real run:
  the tests import it with every request, browser and subprocess replaced.
- `topics_doc.py` writes the topics document Mike reads and rules on. The document is byte for byte the same on made-up
  sessions, for both channels.

### 5. `video-creation/topic-radar/build_dashboard.py` (902 lines, 6 entries)

- Mike runs it by path, and it writes `dashboard.html`. The page is byte for byte the same from the same made-up
  answers and the same clock.
- The guard refuses running it, as above: tests only, with every request replaced.
- `cut_topics.py`, `finish_batch.py`, `tighten_clips.py`, `fetch-x-policy.py` and `radar_types.py` name a
  `build_dashboard`. Look which of them mean this file, and keep those working.

### 6. `video-creation/longform-presentation/skills/card-overlays/cover_runs.py` (665 lines, 9 entries) and
`skills/script/cue_script.py` beside it (571, 7)

- Both are run by path and imported by their neighbours (`card_overlays.py`, `share_pages.py`, `face_scenes.py`), and
  `short_graph.py` uses `cover_runs.py`. List every user first; paths, options and imported names stay.
- Pin the commands they build (ffmpeg, the browser) as lists, letter for letter, for the 16:9 and the `--vertical` way.
  Nothing is rendered.

### 7. `video-creation/livestream-repurpose/graph/run.py` (1,826 lines, 20 entries)

- Mike's agents run it by path. Every subcommand (`cut`, `tighten`, `finish`, `publish`, `repurpose`, `post`, `batch`,
  `lane3`, `status`, and the plain intake), its options, messages, machine lines and exit codes stay the same. The commands
  it tells people to run next are pinned letter for letter.
- Eight `main_*` functions hold nearly all of it. The natural cut is one module per subcommand, and `run.py` keeps the
  table of subcommands and the start.
- It gives every graph its checkpoint file and thread. Those paths and names don't change: batches are resumed for days.
- `test_batch_graph_outside_names.py` reads `run.py` to find what it takes from `batch_graph`. When that import moves to a
  new module, the test follows it, so it never passes on an empty list.
- It registers with the machine-wide run queue. No test may touch the real queue file.

### 8. `video-creation/livestream-repurpose/skills/clip-evals/clip_evals.py` (1,023 lines, 10 entries)

- Run by path (`CLAUDE.md` names it) and imported by `batch_graph.py`'s modules, `seed_verdicts.py`, its own test and
  `schedule-tweets/scripts/serve_dashboard.py`. List every user first; what they take stays importable from `clip_evals`.
- **It keeps Mike's record of kept and killed clips.** No test writes that record: made-up folders only.
- The scores, the tables and the dashboard's data are the same, value for value. `dashboard_data` has complexity 51.
- `cmd_replay` starts a real agent: replaced in every test.

### 9. `video-creation/livestream-repurpose/graph/shorts_graph.py` (1,181 lines, 8 entries), after piece 8

- Four graphs in one file: cut, tighten, finish, publish. One module each, and what they share in its own.
- `run.py` and `intake_graph.py` take names from it, and the text patterns that read the scripts' machine lines are pinned
  with real-looking lines. Node names, state keys and stored classes don't change, as in pieces 2 and 3.
- `publish` reaches Mike's posting queues: made-up queue files only.

### 10. `video-creation/longform-edited/scripts/mix_music.py` (592 lines; `main` is 435 lines, complexity 211)

- Run by path from `longform_graph.py` and `vertical_graph.py`. Its options, machine lines, `mix-audio.json` and exit codes
  stay the same.
- **The ffmpeg command is the product:** its filter text is pinned letter for letter, for a plan with beds, ducks, each kind
  of sound effect and library transitions, for each option, and for `--plan-preview`. ffmpeg and ffprobe never run.

**Not in this order, because they lean on piece 3 while it is being cut:** the longform `short_graph.py` and
`vertical_graph.py` (beyond the import lines piece 3 names).

## Rules for this order

- **Test first.** Before a function is split, a test pins what it does today on small made-up inputs, with every agent,
  subprocess, network call, browser and clock replaced. It is green on the old code, is committed with the split, and
  stays green. Where a test already pins it, name it in the pull request instead.
- **Nothing real runs:** no `run.py`, agent, render, ffmpeg on a real video, image, music, upload or post. No real project,
  batch or queue file is written.
- **A bug found on the way is reported, not fixed** ("Found along the way").
- **New code meets every limit and is strictly typed.** The type baseline is empty and stays empty. No `__all__`,
  ignore or switched-off rule to hide an error (Mike, 2026-12-18).
- **The size list only shrinks,** and only by running
  `python C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/code-limits/scripts/code_limits.py --shrink` from the
  worktree's root. The taster reads its diff: removals and lower numbers only.
- **What may change:** the scripts the pieces name, new modules, data files and tests beside them, their callers' imports, the
  instructions named above, and the size list through `--shrink`. No check file.
- A pull request that conflicts with master gets a merge round (merge `origin/master` in, run `--shrink` again). No
  rebase, no force push.
- **Memory:** other restaurants run at the same time. Two `scripts/check.py`, basedpyright or test runs at once while more
  than 8 GB is free, otherwise one, every run stopped once it has its answer. Before starting a cook or a taster, look at
  the free memory (`(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory`, in KB). Under 5 GB: wait for a running
  one to end.

## Done means

- `python scripts/check.py` passes, the full run, before each pull request.
- After each ticket its entries are gone from `.claude/code-limits-baseline.json`.
- **The taster shows each pinning test can fail:** it changes one line of behaviour in its own worktree, sees red, and
  restores it. It also reads old against new: every moved line is moved, not changed, or the change is named in the
  pull request.
- The taster says, for each new module, which one job it has. If it needs an "and", it goes back.

## Merge

On `claude[bot]`'s approval and a passing CI `check`, with the kitchen file's two conditions (empty run queue, nothing
running).
