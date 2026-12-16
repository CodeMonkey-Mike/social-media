# Order D1-2: 200 type errors in longform_graph.py

_From: Mike, 2026-12-15 ("can you fix 200 of those type errors from that file?"; roadmap Track D, D1, as one of his
add-on batches). `video-creation/longform-edited/graph/longform_graph.py` has the most old type errors in this repo:
815 on master, about a tenth of the 7,792 left. This run clears 200 of them. Start it with
`python C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/kitchen/scripts/run_order.py
.claude/kitchen/orders/d1-types-run-2.md`._

## What I want

At least 200 of the file's 815 baseline errors gone, so its entry in `.claude/basedpyright-baseline.json` drops to
615 or fewer. Not all of them: Mike asked for 200, and the rest wait for later batches. Going a little over 200 is
fine when the same fix clears several; don't aim past about 250.

**What the file does stays exactly the same.** It is the longform-edited LangGraph that runs every long video, so a
behaviour change here breaks real runs. This order adds types and nothing else.

The errors on master, by kind: argument types 238, private names used from other modules 198, return types 121,
unknown parameter types 118, missing type arguments 53, missing parameter types 52, and a few small kinds.

**Which 200:** the chef picks. Prefer the kinds a plain annotation clears inside this file: missing and unknown
parameter types, return types, missing type arguments, and the argument errors those fixes clear along the way. Leave
the private-name errors for a later batch unless a fix is one line: they need a public alias in another module.

## The pieces

**One ticket, one PR.** All the errors are in one file, so two cooks would only collide.

## Rules for this order

- **Types only:** annotations on parameters, returns and variables, type aliases, `TypedDict`s, and imports from
  `typing`.
  - Where a type alone can't clear an error, make the smallest code change that keeps the behaviour, and name it in
    the PR body with its line.
- **The file is at its size limit.** `.claude/code-limits-baseline.json` holds it at 3,689 lines, exactly its length
  on master, so the ticket may not add a line to it overall. Annotations go on the lines that are already there. New
  type aliases or `TypedDict`s go in a new module beside it (a types module in
  the same folder; the cook didn't need one), which meets every check in full: no baseline entry, and
  the code limits. Never raise a limit.
- **Nothing that silences the checker:** no `# type: ignore`, no `# pyright: ignore`, and no config change.
  - `Any` and `cast` only where the value really has no known type at that point (parsed JSON, an untyped library).
    Name each one in the PR body.
- **A real bug the types reveal is not fixed.** It goes in the PR body and in the ledger's "Found along the way", for
  Mike.
- **The baselines only shrink.** The ticket ends with `python -m basedpyright --writebaseline`, run only once the
  check is otherwise clean; its diff shows only removals. A fix here that makes new errors appear in another file
  clears them there too, with types only, and the ticket names that file in its Scope.
- **What may change:** `longform_graph.py`, the new types module if one is needed, any file the Scope names under
  the rule above, and `.claude/basedpyright-baseline.json`. `ruff.toml`, `pyrightconfig.json` and
  `.claude/code-limits*.json` don't change.
- **Nothing live:** no network, and no real run of anything except `python scripts/check.py` and the tests it runs.
  **Never run the longform graph** (`run.py`), a render, or anything that reads a project folder, media or queue data.

## Done means

- `python scripts/check.py` passes (the full run, not `--quick`, before the PR).
- The file's baseline entry has 615 or fewer errors, and the baseline's diff only removes.
- **The behaviour is unchanged, shown by code.** For each changed file, the taster:
  1. parses the old and new versions with Python's `ast`;
  2. strips the types: argument and return annotations; `x: T = v` back to `x = v`; a bare `x: T` dropped;
     `cast(T, v)` back to `v`; imports used only for types; type aliases and `TypedDict` classes;
  3. compares the two.

  Every file comes out identical, or each difference is one the PR body names.
- The taster puts one wrong annotation into the file, shows the check go red, then restores it.
- The file's line count is 3,689 or fewer.

## Merge

Merge on `claude[bot]`'s approval and a passing CI `check`, as the kitchen file's Merge section says, with its gate
(the run queue empty, no posting, pipeline or image script running). A longform run imports this file, so the gate
matters here: wait for it, never skip it. The main checkout has other sessions' local changes (queue data in
`schedule-tweets/data/`); if a fast-forward is refused, record it and leave the main checkout alone.

## How it ended (2026-12-16)

One ticket, merged as PR #44, approved in the first review round, taster PASS, no taster fails. `longform_graph.py` went
from 815 old type errors to 578 (237 cleared), and the whole baseline from 7,792 to 7,555, with no entry added. The
chef ran from 03:39Z to 04:19Z. The main find for the next batch: about 220 of the errors left in this file come from
`common.py` taking the graph's state as a bare `dict` (its `_step`, `_fail`, `gate` and `placeholder`); typing those
four should clear most of them. The rest of what the cook and taster found is in the ledger, not fixed.
