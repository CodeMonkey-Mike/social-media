# Order D1-3: 300 more type errors in longform_graph.py

_From: Mike, 2026-12-16 ("target the file in the social media project that has the most type errors and fix 300 of
them"; roadmap Track D, D1, as one of his add-on batches). `video-creation/longform-edited/graph/longform_graph.py`
still has the most old type errors in this repo: 578 on master, of the 7,555 left. The next is `short_graph.py`, with
311. This run clears 300 of them. Order D1-2 (`d1-types-run-2.md`, read its "How it ended") cleared the first 237.
Start it with `python C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/kitchen/scripts/run_order.py
.claude/kitchen/orders/d1-types-run-3.md`._

## What I want

At least 300 of the file's 578 baseline errors gone, so its entry in `.claude/basedpyright-baseline.json` drops to
278 or fewer. Going a little over is fine when the same fix clears several; don't aim past about 350.

**What the file does stays exactly the same.** It is the longform-edited LangGraph that runs every long video, so a
behaviour change here breaks real runs. This order adds types and nothing else.

**Where to start: D1-2's find.** About 220 of the errors left come from `common.py` (same folder) taking the graph's
state as a bare `dict`: its `_step`, `_fail`, `gate` and `placeholder`. Typing those four should clear most of them.
`common.py` is shared with `short_graph.py`, `vertical_graph.py`, `ytpost_graph.py` and `run.py`. So a change there
must leave those files with no new errors, and the errors it clears there may drop from the baseline too. They count
as a bonus, not toward the 300.

After that, prefer the kinds a plain annotation clears inside the file: missing and unknown parameter types, return
types, missing type arguments, and the argument errors those fixes clear along the way. The private-name errors need
a public alias in another module: leave them unless a fix is one line.

## The pieces

**One ticket, one PR.** The errors are in one file and the helper it leans on, so two cooks would only collide.

## Rules for this order

- **Types only:** annotations on parameters, returns and variables, type aliases, `TypedDict`s, `Protocol`s, and
  imports from `typing`.
  - Where a type alone can't clear an error, make the smallest code change that keeps the behaviour, and name it in
    the PR body with its line.
- **Both files are at their size limits.** `.claude/code-limits-baseline.json` holds `longform_graph.py` at 3,689 lines
  and `common.py` at 771, exactly their lengths on master. So the ticket may not add a line to either overall.
  Annotations go on the lines that are already there. New type aliases, `TypedDict`s or `Protocol`s go in a new types
  module in the same folder, which meets every check in full: no baseline entry, and the code limits. Never raise a
  limit.
- **Nothing that silences the checker:** no `# type: ignore`, no `# pyright: ignore`, and no config change.
  - `Any` and `cast` only where the value really has no known type at that point (parsed JSON, an untyped library).
    Name each one in the PR body.
- **A real bug the types reveal is not fixed.** It goes in the PR body and in the ledger's "Found along the way", for
  Mike.
- **The baselines only shrink.** The ticket ends with `python -m basedpyright --writebaseline`, run only once the
  check is otherwise clean; its diff shows only removals. A fix that makes new errors appear in another file clears
  them there too, with types only, and the ticket names that file in its Scope.
- **What may change:** `longform_graph.py`, `common.py`, the new types module if one is needed, any file the Scope
  names under the rule above, and `.claude/basedpyright-baseline.json`. `ruff.toml`, `pyrightconfig.json` and
  `.claude/code-limits*.json` don't change.
- **Nothing live:** no network, and no real run of anything except `python scripts/check.py` and the tests it runs.
  **Never run a graph** (`run.py`), a render, or anything that reads a project folder, media or queue data.

## Done means

- `python scripts/check.py` passes (the full run, not `--quick`, before the PR).
- `longform_graph.py`'s baseline entry has 278 or fewer errors. No other file's entry grows, and the baseline's diff
  only removes.
- **The behaviour is unchanged, shown by code.** For each changed file, the taster:
  1. parses the old and new versions with Python's `ast`;
  2. strips the types: argument and return annotations; `x: T = v` back to `x = v`; a bare `x: T` dropped;
     `cast(T, v)` back to `v`; imports used only for types; type aliases, `TypedDict` and `Protocol` classes;
  3. compares the two.

  Every file comes out identical, or each difference is one the PR body names.
- The taster puts one wrong annotation into each of the two files, shows the check go red, then restores it.
- `longform_graph.py` has 3,689 lines or fewer, and `common.py` 771 or fewer.

## Merge

Merge on `claude[bot]`'s approval and a passing CI `check`, as the kitchen file's Merge section says, with its gate:
the run queue empty, and no posting, pipeline or image script running. Every graph imports `common.py`, so the gate
matters here: wait for it, never skip it. The main checkout has other sessions' local changes (queue data in
`schedule-tweets/data/`). If a fast-forward is refused, record it and leave the main checkout alone.

## How it ended (2026-12-17)

One ticket, merged as PR #47, approved in the first review round. `longform_graph.py` went from 578 old type errors to
257 (321 cleared). Typing `common.py`'s state helpers also cleared errors in the other graphs, so the whole baseline
went from 7,555 to 7,007, with no entry added. 2 cook rounds and 1 failed check: `Any` was used where the state's type was known,
partly because of a hint in the chef's ticket. The chef ran from 03:08Z to 04:13Z. Found, not fixed:
- `common.py:683`, `doc_check`'s return annotation `(bool, List[str])` is a tuple, not a type; harmless at run time;
- a few helpers read keys the state marks as optional (`project_dir`, `face_max`, `project`, `until`). They are safe
  today, and marking `project` and `project_dir` as required could let them be typed;
- `short_graph.py:743`'s pairs keep `_reject_qa_fails` untyped (not a bug: the list is filtered first).
