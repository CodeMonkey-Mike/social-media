# Order D1-4: 400 more type errors, in the two files with the most

_From: Mike, 2026-12-17 ("process 400 of the type errors from the files that contain the most type errors"; roadmap
Track D, D1, one of his add-on batches). The two files with the most old type errors in this repo, of the 7,007 left
in `.claude/basedpyright-baseline.json`: `video-creation/longform-edited/graph/longform_graph.py` (257) and
`video-creation/longform-edited/graph/short_graph.py` (228). This run clears 400 of their 485. Order D1-3
(`d1-types-run-3.md`, read its rules and "How it ended") cleared 321 in `longform_graph.py`; this order keeps its rules.
Start it with `python C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/kitchen/scripts/run_order.py
.claude/kitchen/orders/d1-types-run-4.md`.
**Kitchens at once: two (Mike, 2026-12-17).** The toolkit's order T15 runs at the same time in its own repo. In this
repo, this order starts only after order S12 has finished (its `.claude/kitchen/ledger.md` says "order finished" after
the 2026-12-17 restart): one order per repo at a time._

## What I want

At least 400 of the two files' 485 baseline errors gone, counted together. Going a little over is fine when one fix
clears several; don't aim past about 460. **If either file ends at 50 errors or fewer, type it completely** (Mike's rule
for an edited old file), so its baseline entry goes away.

**What the files do stays exactly the same.** They are the LangGraphs that run every long video and every short, so a
behaviour change here breaks real runs. This order adds types and nothing else.

**Where to start:** D1-3's finds. In `common.py`, `doc_check`'s return annotation `(bool, List[str])` is a tuple, not a
type (line 683 on 2026-12-17); and a few helpers read state keys the state type marks optional (`project_dir`,
`face_max`, `project`, `until`). `short_graph.py:743`'s pairs keep `_reject_qa_fails` untyped. Then the kinds a plain
annotation clears inside each file: missing and unknown parameter types, return types, missing type arguments, and the
argument errors those clear along the way. The private-name errors need a public alias in another module: leave them
unless a fix is one line.

## The pieces

**Two tickets, one PR each, one after the other (never at once):** `longform_graph.py` first, then `short_graph.py`,
the second branched from `master` after the first merges. Both lean on `common.py`, so two cooks at once would collide.
Errors one ticket clears in the other file, or in `vertical_graph.py`, `ytpost_graph.py` and `run.py`, may drop from
the baseline too and count toward the 400.

## Rules for this order

- **Types only:** annotations on parameters, returns and variables, type aliases, `TypedDict`s, `Protocol`s, and
  imports from `typing`.
  - Where a type alone can't clear an error, make the smallest code change that keeps the behaviour, and name it in
    the PR body with its line.
- **The files are at their size limits.** `.claude/code-limits-baseline.json` holds `longform_graph.py` at 3,689 lines,
  `short_graph.py` at 1,476 and `common.py` at 771, exactly their lengths on master, and some functions at their own
  lengths. So a ticket may not add a line to any of them overall, nor to a held function. Annotations go on the lines
  that are already there. New type aliases, `TypedDict`s or `Protocol`s go in a new types module in the same folder,
  which meets every check in full: no baseline entry, and the code limits. Never raise a limit.
- **Nothing that silences the checker:** no `# type: ignore`, no `# pyright: ignore`, and no config change.
  - `Any` and `cast` only where the value really has no known type at that point (parsed JSON, an untyped library).
    Name each one in the PR body. (D1-3's one failed check: `Any` used where the state's type was known.)
- **A real bug the types reveal is not fixed.** It goes in the PR body and in the ledger's "Found along the way", for
  Mike.
- **The baselines only shrink.** Each ticket ends with `python -m basedpyright --writebaseline`, run only once the
  check is otherwise clean; its diff shows only removals. A fix that makes new errors appear in another file clears
  them there too, with types only, and the ticket names that file in its Scope. (The blast radius makes the baseline
  file `ask`, so the kitchen can't edit it by hand; `--writebaseline` is how it changes.)
- **What may change:** the two files, `common.py`, the new types module if one is needed, any file a Scope names under
  the rule above, and `.claude/basedpyright-baseline.json`. `ruff.toml`, `pyrightconfig.json` and
  `.claude/code-limits*.json` don't change.
- **Nothing live:** no network, and no real run of anything except `python scripts/check.py` and the tests it runs.
  **Never run a graph** (`run.py`), a render, or anything that reads a project folder, media or queue data.

## Done means

- `python scripts/check.py` passes (the full run, not `--quick`, before each PR).
- The two files' baseline entries together hold 85 errors or fewer (485 - 400), and a file at 50 or fewer has none. No
  other file's entry grows, and the baseline's diff only removes.
- **The behaviour is unchanged, shown by code.** For each changed file, the taster:
  1. parses the old and new versions with Python's `ast`;
  2. strips the types: argument and return annotations; `x: T = v` back to `x = v`; a bare `x: T` dropped;
     `cast(T, v)` back to `v`; imports used only for types; type aliases, `TypedDict` and `Protocol` classes;
  3. compares the two.

  Every file comes out identical, or each difference is one the PR body names.
- The taster puts one wrong annotation into each changed file, shows the check go red, then restores it.
- Each file is no longer than its line limit above.

## Merge

Merge on `claude[bot]`'s approval and a passing CI `check`, as the kitchen file's Merge section says, with its gate:
the run queue empty, and no posting, pipeline or image script running. Every graph imports `common.py`, so the gate
matters here: wait for it, never skip it. The main checkout has other sessions' local changes (queue data in
`schedule-tweets/data/`). If a fast-forward is refused, record it and leave the main checkout alone.

## How it ended (2026-12-18)

Two tickets, merged as PR #51 (abaaaf7b, `longform_graph.py`) and PR #52 (aaf044cb, `short_graph.py`), each approved
by `claude[bot]` on the first review, with the pipeline gate held. The two files went from 485 old errors to 65, so
420 are cleared: `longform_graph.py` 257 -> 1, `short_graph.py` 228 -> 64. The whole baseline went from 7,007 to
6,424 (other files dropped too: `common.py` 63 -> 21, `vertical_graph.py` 122 -> 56, `ytpost_graph.py` 105 -> 65),
with no entry added. Over the whole order: 2 cook rounds, 0 taster fails, 0 review rounds; the chef ran 03:18Z to
04:50Z, at the same time as the toolkit's order T15.

How 400 was reached: 298 of the 485 were private-name errors (`C._fail`, `C._step`, `C._write_json_atomic`,
`C._now_iso`). One `__all__` line in `common.py` naming the four helpers makes basedpyright treat them as public, which
cleared 274 of them in the two files (and about 84 more in `vertical_graph.py` and `ytpost_graph.py`). It is a code
line, not a type; no file star-imports `common.py`, so run time is unchanged. The other way is a rename at about 400
call sites.

Two parts of "Done means" are not met as written, both by decision:
- `longform_graph.py` ends at 1, not 0: its last error is a real bug the order forbade fixing (below).
- `short_graph.py` stopped at 64, above 50: finishing it would pass "about 460" and need code changes plus an
  `__all__` line in `vertical_graph.py`, a file this order didn't name.

Waiting on Mike:
- **The card_pauses crash**, `longform_graph.py:2923-2924`: the filter regex lets a `card ON` header through that the
  extraction regex can't match (an empty title, or a straight opening quote with a curly closing one), so `.group(1)`
  runs on `None` and the node crashes. A header with curly quotes on both sides drops its card silently. Fix it in the
  node, or stop it earlier with a check in `lint_as_recorded.py:68`? Until it's fixed, any change to
  `longform_graph.py` fails the edited-types check.
- Keep the `__all__` lines in `common.py` and `longform_graph.py`, or rename the helpers?
- `route(state: LongformState)` is typed (since D1-3), which changes the built longform graph (LangGraph skips its
  passthrough merge). Harmless today; keep it typed?
- Finish `short_graph.py` in a later ticket (50 plain-annotation errors and 14 that need code)?

Found, not fixed:
- `video-creation/longform-edited/skills/doc-reference/lint_as_recorded.py:68` checks that a `### CH<n>` header exists
  but never its `card ON "..."` text, so a file the lint passes can reach the card_pauses crash;
- `video-creation/longform-edited/graph/vertical_graph.py:134` `_qa_path_exists` and `:160` `_hfiles` are never called;
- `common.py:497` `_fail` returns `dict[str, Any]`, which keeps every node's return loose, so a misspelled key in a
  node's return isn't caught. Typing it as a partial state would let the nodes use their state type.

For the next order: a worktree has no `.venv-check`, so basedpyright counts one error fewer until the cook builds it as
`check.py` does; basedpyright rewrites the baseline by itself whenever errors only drop; and the merge gate's `run\.py`
pattern also matches the toolkit taster's stand-in `run.py` in the temp folder (the chef waited 45 s for it to end).
