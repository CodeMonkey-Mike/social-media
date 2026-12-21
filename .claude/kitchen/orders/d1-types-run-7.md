# Order D1-7: about 3,000 type errors, four whole areas fully typed

_From: Mike, 2026-12-20 ("open up a kitchen for fixing 3,000 type errors in the social media folder"; roadmap Track D,
D1). The baseline on master holds 6,104 errors in 214 files. This order clears 3,060 of them, in 118 files: every
error in four whole areas, so each area ends with no baseline entry at all.
Start it with `python C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/kitchen/scripts/run_order.py
.claude/kitchen/orders/d1-types-run-7.md`.
**Kitchens at once: three (Mike, 2026-12-20).** claude-toolkit runs order T16 and cryptorich-web runs order W8 at the
same time, each in its own repo. Nothing here touches them.
Read order D1-6 (`d1-types-run-6.md`) first, its rules and "How it ended": this order keeps its rules except where it
says otherwise._

**After the memory stop (2026-12-20, about 22:00Z):** all three kitchens were stopped when the machine ran out of memory (Mike's longform render was running too). Mike chose: **one cook at a time in this order** (this overrides the kitchen file's 2), and only two kitchens at once for now. A fresh chef picks the order up from the ledger (chef.md, "Picking up a stopped order"): don't plan again. Stop any build, test run or dev server a ticket started once it has its answer.

## What I want

All 3,060 gone: none of the files below has a baseline entry when the order ends. **What the files do stays exactly
the same.** They run Mike's live pipelines (the livestream clips, the long videos, the posting to every platform) and
the clean-up job, so a behaviour change here breaks real runs or real posts. This order adds types and nothing else,
except the small named changes the rules allow.

| Area | Errors | Files |
|---|---|---|
| `video-creation/livestream-repurpose/` | 1,302 | 30 |
| `video-creation/longform-edited/` (its `scripts/` and `skills/`; `graph/` is already at 0) | 604 | 43 |
| `schedule-tweets/` | 765 | 36 |
| `cleanup/` | 389 | 9 |

Kinds of error, on 2026-12-20: mostly unknown or missing parameter types (about 2,250). Then:
- `reportTypedDictNotRequiredAccess` 173, all in livestream-repurpose's graphs;
- missing type arguments about 160;
- attribute access about 107;
- argument types, lambdas, and some unused variables and redefined constants.

**The 173 `reportTypedDictNotRequiredAccess`** are nodes reading a state key the state type marks as not required.
`state["x"]` and `state.get("x")` behave differently when the key is missing, so switching to `.get` is a behaviour
change. Where the graph always sets the key before that node runs (the graph's edges show it), the fix is in the type:
a node-input type that has the key as required, or the key made required. Where it isn't always set, keep the code and
put it on the ledger's Waiting line for Mike.

## The pieces

Nine tickets, one PR each. Each one is sized like D1-5 or D1-6:

| Ticket | Files | Errors |
|---|---|---|
| T1 | livestream-repurpose `graph/`: `batch_graph.py`, `repurpose_graph.py`, `posting_graph.py` | 266 |
| T2 | livestream-repurpose `graph/`: `shorts_graph.py`, `intake_graph.py`, `run.py`. After T1 merges: same folder, and `run.py` imports every graph | 297 |
| T3 | livestream-repurpose `skills/clip-evals/` (3 files) and `thumbnail/thumb_kit.py` | 360 |
| T4 | livestream-repurpose `scripts/` (19 files) and `skills/remotion-shorts-build/scripts/render_short.py` | 379 |
| T5 | longform-edited `scripts/` (19 files) | 342 |
| T6 | longform-edited `skills/` (24 files) | 262 |
| T7 | schedule-tweets `scripts/lib/` (2 files) and the six biggest posting scripts: `post_yt_short_api.py`, `post_yt_community.py`, `post_ig_single.py`, `upload_longform_facebook.py`, `post_ig_reel.py`, `post_x_poll.py` | 377 |
| T8 | the other 28 files in schedule-tweets `scripts/`. After T7 merges: `lib/` is shared | 388 |
| T9 | `cleanup/` (9 files) | 389 |

- **Two cooks at once** (this repo's kitchen file), on tickets in different areas. T2 waits for T1, and T8 waits for T7.
- **The baseline file is shared,** and it's the only expected conflict. Handle it as D1-1 did. A branch that conflicts
  with master gets a merge round:
  1. merge `origin/master` into it;
  2. take master's baseline;
  3. let basedpyright drop the ticket's entries again;
  4. check that the diff only removes.

  No rebase and no force push.
- Errors one ticket clears in another ticket's files may drop from the baseline too.
- A ticket changes only its own files and, if it needs one, a new types module in its own folder. If a fix needs a
  file outside its list (a shared helper in another area, or `longform-edited/graph/common.py`), don't make it there.
  Put it on the Waiting line.

## Rules for this order

- **Types only.** That means annotations on parameters, returns and variables, type aliases, `TypedDict`s,
  `Protocol`s, and imports from `typing`.
  - Where a type alone can't clear an error, make the smallest code change that keeps the behaviour. Name it in the PR
    body with its line. Examples: an unused variable from unpacking becomes `_`, and one that holds a call's result
    keeps the call. A redefined constant (`reportConstantRedefinition`) gets a lower-case name in its own file.
  - An unused function may be deleted only if `git grep -n -w` finds no use of the name anywhere in the repo,
    strings included. Name it in the PR. If it's used anywhere, leave it and put it on the Waiting line.
  - **An unused import** (the session's correction, 2026-12-20, ~21:45Z; the `git grep` rule was meant for functions,
    and a name like `os` can never meet it): remove it when the checker reports it unused in that file, and either
    another line of the file still imports that module, or the module is the standard library's or this repo's own
    and runs nothing but definitions when imported. Otherwise leave it and name it in "Found along the way". Name
    each removed import in the PR.
- **Size limits:** `.claude/code-limits-baseline.json` holds some of these files at their exact length, and some
  functions at their own length and complexity.
  - No held file and no held function may grow overall. Annotations go on lines that already exist.
  - New type aliases, `TypedDict`s or `Protocol`s go in a new types module in the same folder, and that module meets
    every check in full.
  - Never raise a limit.
- **Nothing that silences the checker** (Mike, 2026-12-18: errors are fixed for real, never declared away). That
  means no `__all__` line, no alias that keeps an old name alive, no `# type: ignore` or `# pyright: ignore`, no config
  change, no rule switched off, and no broad `Any`.
  - `Any` and `cast` are allowed only where the value really has no known type at that point (parsed JSON, an untyped
    library, Playwright's page results). Name each one in the PR body.
  - If a cheap move would clear many errors at once without changing the code, don't use it. Put it in "Found along
    the way" for Mike.
- **A real bug the types reveal is not fixed.** It goes in the PR body and in "Found along the way".
  - **One exception, Mike's answer of 2026-12-20: fix S20 first.** The clip_images bug in
    `livestream-repurpose/graph/batch_graph.py` (roadmap S20) blocks T2, because the check won't pass an edited file
    with 50 or fewer old errors that still has some. Mike chose "fix S20 first": a ticket of its own, its own PR,
    before T2. The fix: in `clip_images` (:1294), when the image worklist re-read gives `None`, fall back to the last
    good list (`state.get("items")`), the way `clip_image_check` (:1365) does. Write the test first and show it red
    on master: a fix round with a missing `broll-images.json` and one with a broken one, against stand-in files in a
    temp folder, with `spawn_agent`, the ChatGPT lock and `gen_batch.py` stubbed (nothing live, the graph never
    run). Nothing else in the file changes. The 3 type errors it leaves (:1325, :1330, :1336) go too. The PR says it
    is a behaviour fix, not types. T2 then renames the 8 helpers as planned. This is the only bug this order fixes.
- **The baselines only shrink.**
  - Each ticket ends with `python -m basedpyright --writebaseline`, run once the check is otherwise clean.
  - No file's or (file, rule)'s count grows.
  - Every file in a ticket ends at 0, so re-keyed entries (same error, same line, new column) can only happen in a
    file outside the ticket. Avoid them: a change that would move another file's columns isn't made, it goes on the
    Waiting line. Any added entry fails the ticket.
- **What may change:** the ticket's files, a new types module in its folder, and
  `.claude/basedpyright-baseline.json` (by `--writebaseline` only).
  - `.claude/code-limits-baseline.json`, `.claude/code-limits.json`, `ruff.toml` and `pyrightconfig.json` don't
    change. Ruff's per-file exceptions for these files are D2's job, not this order's.
- **Nothing live.** No network. No real run of anything except `python scripts/check.py` and the tests it runs.
  - **Never run a graph, a render, a posting or upload script, a `_diag_` or `_check_` script, or the clean-up
    job.**
  - Never run anything that reads a project folder, media, queue data or a browser profile. The blast-radius rules
    refuse most of these anyway.
  - A file is proved by the check and the `ast` comparison below, never by running it.
- **Worktree setup:** a worktree has no `.venv-check`. The cook and the taster build it the way `scripts/check.py`'s
  `ensure_types_venv` does before they count errors.
- **Empty-baseline counts:** `pyrightconfig.json`'s `baselineFile` beats the `--baselinefile` flag. To count a file's
  errors with no baseline, use a temp config that extends the real one and sets `baselineFile` to an empty file
  outside the repo.

## Done means

- `python scripts/check.py` passes. It's the full run, not `--quick`, before each PR.
- After each ticket, none of its files has a baseline entry. At the end, none of the four areas has one, and the total
  is at most 6,104 − 3,060 = 3,044.
- **The behaviour is unchanged, shown by code.** For each changed `.py` file, the taster:
  1. parses the old and new versions with Python's `ast`;
  2. strips the types the same way as D1-4 and D1-6: annotations, `x: T = v` to `x = v`, bare `x: T` dropped,
     `cast(T, v)` to `v`, type-only imports, aliases, `TypedDict` and `Protocol` classes;
  3. compares the two.

  Every file comes out identical, or each difference is one the PR body names.
- **The graphs (T1, T2):** the taster checks that no typed node or router changes how LangGraph builds the graph. Any
  node or router whose first parameter gains a type the graph reads is named in the PR. Its built graph's nodes and
  edges are compared before and after with `graph.get_graph()`: built only, never run.
- The taster puts one wrong annotation into each changed file, shows the check go red, then restores it.
- No held file is longer than its limit in `.claude/code-limits-baseline.json`.

## Merge

Merge on `claude[bot]`'s approval and a passing CI `check`, as the kitchen file's Merge section says, with its gate:
- the run queue is empty;
- no posting, pipeline or image script is running.

This matters most for T7 and T8, the posting scripts, so wait for the gate and never skip it. The gate's `run\.py`
pattern can also match a stand-in `run.py` in the temp folder; wait for that to end too.

The main checkout has other sessions' local changes:
- queue data;
- video project files;
- deleted files in `video-creation/longform-edited/media/plan-to-make-millions/`.

None of this order's files has a local change there (checked 2026-12-20). If a fast-forward is refused, record it and
leave the main checkout alone. Leave the worktrees `agent-a2bf6a86c1d18d281` and `file-placement-rules` alone: they
aren't this order's.
