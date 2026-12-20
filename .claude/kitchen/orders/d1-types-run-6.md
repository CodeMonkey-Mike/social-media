# Order D1-6: finish the long-video graph folder (about 200 type errors)

_From: Mike, 2026-12-19 ("open up a kitchen to process 200 of the type errors from the social media project"; roadmap
Track D, D1, one of his add-on batches). The baseline holds 6,339 errors. This order clears the last ones in
`video-creation/longform-edited/graph/`, which D1-2 to D1-5 have been emptying:

| File | Old errors | Line limit (held) |
|---|---|---|
| `vertical_graph.py` | 56 | 597 |
| `ytpost_graph.py` | 65 | 522 |
| `short_graph.py` | 62 | 1,476 |
| `run.py` | 40 | 506 |

223 in all (Mike asked about 200; the fourth file finishes the folder). Every file ends at 0, so its baseline entry
goes away and the folder is fully typed. Read order D1-4 (`d1-types-run-4.md`) and D1-5 (`d1-types-run-5.md`),
their rules and "How it ended"; this order keeps their rules except where it says otherwise.
Start it with `python C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/kitchen/scripts/run_order.py
.claude/kitchen/orders/d1-types-run-6.md`.
**Kitchens at once: one (Mike, 2026-12-19: "open up a kitchen").**_

## What I want

All 223 gone: none of the four files has a baseline entry when the order ends. **What the files do stays exactly the
same.** They are the LangGraphs that run every short, vertical and YouTube post, and `run.py` starts every graph, so a
behaviour change here breaks real runs. This order adds types and nothing else, except the small named changes below.

Kinds of error, on 2026-12-19:
- `vertical_graph.py`: reportReturnType 21, unknown/missing parameter types 18, missing type arguments 7, unused
  variables 4, unused functions 2, lambda 2, optional access 1, argument 1.
- `ytpost_graph.py`: reportReturnType 22, unknown/missing parameter types 31, missing type arguments 11, argument 1.
- `short_graph.py`: unknown/missing parameter types 42, unused variables 7, lambda 5, missing type arguments 3,
  argument 2, optional access 2, call 1.
- `run.py`: unknown/missing parameter types 31, argument 5, attribute access 2, lambda 1, missing type argument 1.

**Where to start:** the 43 reportReturnType errors are mostly nodes returning `C.fail_node(...)`, which `common.py`
types as `dict[str, Any]` while the node promises its state type (D1-4's find). Typing `fail_node`'s return so it
fits the nodes' state types fixes them at the source. `common.py` must stay at 0 errors, and `longform_graph.py` and
the other callers must stay clean; a fix that needs `Any` or `cast` there is named in the PR.

## The pieces

**Two tickets, one PR each, one after the other (never at once):**
1. **T1:** `vertical_graph.py` and `ytpost_graph.py` (121), plus the `fail_node` return type in `common.py`.
2. **T2:** `short_graph.py` and `run.py` (102), branched from `master` after T1 merges. `run.py` imports every graph,
   so it goes last.

Errors one ticket clears in the other ticket's files may drop from the baseline too.

## Rules for this order

- **Types only:** annotations on parameters, returns and variables, type aliases, `TypedDict`s, `Protocol`s, and
  imports from `typing`.
  - Where a type alone can't clear an error (an unused variable, an optional value read without a check), make the
    smallest code change that keeps the behaviour, and name it in the PR body with its line. An unused variable from
    unpacking becomes `_`; one that holds a call's result keeps the call.
  - **The two unused functions in `vertical_graph.py`** (`_qa_path_exists` and `_hfiles`, D1-4's find) may be deleted
    if `git grep -n -w` finds no use of either name anywhere in the repo, strings included. Name both in the PR. If
    either is used anywhere, leave it and put it on the ledger's Waiting line for Mike.
- **Size limits:** `.claude/code-limits-baseline.json` holds each of the four files at its exact length (table above),
  and some functions at their own lengths and complexity. No file and no held function may grow overall. Annotations
  go on lines that already exist. New type aliases, `TypedDict`s or `Protocol`s go in a new types module in the same
  folder (or an existing one there), which meets every check in full. Never raise a limit.
- **Nothing that silences the checker** (Mike, 2026-12-18: errors are fixed for real, never declared away): no
  `__all__` line, no alias that keeps an old name alive, no `# type: ignore`, no `# pyright: ignore`, no config
  change, no rule switched off, no broad `Any`.
  - `Any` and `cast` only where the value really has no known type at that point (parsed JSON, an untyped library).
    Name each one in the PR body.
  - If a cheap move would clear many errors at once without changing the code, don't use it: put it in "Found along
    the way" for Mike.
- **A real bug the types reveal is not fixed.** It goes in the PR body and in "Found along the way".
- **The baselines only shrink.** Each ticket ends with `python -m basedpyright --writebaseline`, run once the check is
  otherwise clean. No file's or (file, rule)'s count grows. An annotation can move an old error's column on the same
  line in a file this order doesn't finish (`common.py` callers elsewhere); a re-keyed entry like that (same error,
  same line, same rule, new column) is allowed, and the PR lists each one. Any other added entry fails the ticket.
- **What may change:** the four files, `common.py`, a types module in the graph folder, any file a ticket's Scope
  names because a fix moved an error there (cleared there the same way), and `.claude/basedpyright-baseline.json`.
  `.claude/code-limits-baseline.json`, `.claude/code-limits.json`, `ruff.toml` and `pyrightconfig.json` don't change.
- **Nothing live:** no network, and no real run of anything except `python scripts/check.py` and the tests it runs.
  **Never run a graph** (`run.py`), a render, or anything that reads a project folder, media or queue data.
- **Worktree setup:** a worktree has no `.venv-check`, so basedpyright counts differently until the cook (and the
  taster) builds it the way `scripts/check.py`'s `ensure_types_venv` does (D1-4's and D1-5's finding).

## Done means

- `python scripts/check.py` passes (the full run, not `--quick`, before each PR).
- After T1: `vertical_graph.py` and `ytpost_graph.py` have no baseline entry; `common.py` and `longform_graph.py`
  still have none. After T2: none of the four files has one, so `video-creation/longform-edited/graph/` has no entry
  at all. The total drops by at least 223 from 6,339.
- **The behaviour is unchanged, shown by code.** For each changed `.py` file, the taster:
  1. parses the old and new versions with Python's `ast`;
  2. strips the types, the same way as D1-4 (annotations, `x: T = v` to `x = v`, bare `x: T` dropped, `cast(T, v)`
     to `v`, type-only imports, aliases, `TypedDict` and `Protocol` classes);
  3. compares the two.

  Every file comes out identical, or each difference is one the PR body names.
- The taster checks that no typed node function changes how LangGraph builds the graph (D1-4: typing `route`'s
  parameter changed the built graph). Any node or router whose first parameter gains a type the graph reads is named
  in the PR, with the built graph's nodes and edges compared before and after (`graph.get_graph()`, built only, never
  run).
- The taster puts one wrong annotation into each changed file, shows the check go red, then restores it.
- Each file is no longer than its line limit above.

## Merge

Merge on `claude[bot]`'s approval and a passing CI `check`, as the kitchen file's Merge section says, with its gate:
the run queue empty, and no posting, pipeline or image script running. Every graph imports `common.py`, so the gate
matters here: wait for it, never skip it. (The gate's `run\.py` pattern can also match a stand-in `run.py` in the temp
folder; wait for it to end.)

The main checkout has other sessions' local changes:
- queue data in `schedule-tweets/data/` and `video-creation/longform-edited/graph/data/lane_runs.json`;
- deleted files in `video-creation/longform-edited/media/plan-to-make-millions/`.

If a fast-forward is refused, record it and leave the main checkout alone. Leave the worktrees
`agent-a2bf6a86c1d18d281` and `file-placement-rules` alone: they aren't this order's.

## How it ended (2026-12-20)

Two tickets, merged as PR #61 (618304f8, `vertical_graph.py` + `ytpost_graph.py`) and PR #62 (19c99233, `short_graph.py`
+ `run.py`), each approved by `claude[bot]` on the first review, with the pipeline gate held. All 223 errors are gone:
the baseline went 6,339 -> 6,116 with nothing added or re-keyed, and `video-creation/longform-edited/graph/` has no
baseline entry left. `fail_node`, `gate` and `placeholder` now return a typed partial state (`graph_types.NodeUpdate`),
carried by the nodes of all four graphs; the two unused functions in `vertical_graph.py` were deleted. Over the whole
order: 4 cook rounds, 1 taster fail (T2: `Any` on `main_longform`'s start state where the type was known), 0 review
rounds; the chef ran 02:11Z to 07:19Z, of which 3 h 40 min was T1's merge waiting for Mike's longform run to leave the
run queue.

Found, not fixed (the ledger's "Found along the way"):
- `run.py:316-320`: on `--resume` with a decision, falsy values (`--card-pause 0`, the spine values) are dropped from
  the state update; possibly a real bug;
- `ShortState.brief` is `str`, but `run.py` puts `None` there without `--brief`;
- `.claude/code-limits-baseline.json` still holds `vertical_graph.py` at 597 lines (now 585);
- `v_comp` calls `paused_meta` and discards the result (`vertical_graph.py:331`); `_plan_check`'s unused `faces`; the
  unused `qa_stem` alias (`short_graph.py:619`); the test's fake step recorder returns a list, which keeps `s_variants`
  at `dict[str, Any]`;
- for the next typing order: `pyrightconfig.json`'s `baselineFile` overrides `--baselinefile`, so an empty-baseline
  count needs a temp config; `.claude/kitchen.md`'s "Worktree setup: none" leaves out `.venv-check`.
