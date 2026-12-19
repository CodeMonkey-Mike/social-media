# Order D1-5: the private-helper errors, fixed by renaming the helpers

_From: Mike, 2026-12-18 night ("fix 400 of the type errors in the social media project"; roadmap Track D, D1, one of
his add-on batches). On 2026-12-18 he ruled that the next batch he names must include the private-name errors that
D1-4's `__all__` lines had hidden (PR #56 put them back on the list): "No, I don't want to keep those errors... The
next time I tell you to fix some errors, those need to be included." So this batch is those errors, fixed for real.
Read order D1-4 (`d1-types-run-4.md`, its rules and "How it ended"); this order keeps its rules except where it says
otherwise. Start it with `python C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/kitchen/scripts/run_order.py
.claude/kitchen/orders/d1-types-run-5.md`.
**Kitchens at once: one (Mike, 2026-12-18: "No other jobs for tonight").**_

## Read first: the second run (2026-12-19), with Mike's answers

The first run (05:05Z-05:34Z; its ledger is the earlier `ledger-*.md` beside this one) cooked T1 but stopped before
tasting. The full check needed the type baseline rewritten, and the rewrite re-keys old errors: basedpyright keys an
entry by rule and column range, so an old error that stays, on a line where a renamed helper got longer, gets a new
entry. The order said the baseline's diff only removes, which no rename can meet. Mike, 2026-12-19, to all three
questions: **"Yes, it's okay with everything. Just proceed ahead and get all of it done."** So, overriding the
sections below where they differ:

- **Re-keyed entries are allowed.** The baseline rule becomes: no file and no (file, rule) count grows, and every
  added entry is an old error on the same line with the same rule as on master, at a new column. The taster proves
  it line by line with an empty baseline on master and on the branch.
- **`_asset_expectations` is in.** It is renamed to `asset_expectations`, and its `.claude/code-limits-baseline.json`
  key is renamed to match, with the same number (complexity 32). So all 20 helpers are renamed, and the
  `reportPrivateUsage` errors in `video-creation/longform-edited/graph/` are all gone.
- **The two typed files may grow:** `test_asset_qa_retry.py` 169 -> 182 lines and `render_comp.py` 178 -> 180 lines.
  Both are far under the 500-line limit.

**Where it stands:** the branch `kitchen/d1-5-t1-public-helper-names` is at **d3d91574**:
- the cooks' two commits (c5925887);
- one commit the session made by hand, because the kitchen can't edit the two list files: the
  `_asset_expectations` rename, its code-limits key, and the rewritten type baseline.

The full `python scripts/check.py` passes on it, 30 of 30. The baseline goes from 6,815 to **6,356** (459 cleared):
493 entries removed, 34 re-keyed (vertical_graph.py 16, ytpost_graph.py 14, short_graph.py 4). The hand commit's
message says 38 re-keyed: basedpyright printed 38 unmatched errors, 4 of which matched other entries, so 34 is right.
By file:

| File | Errors before | Errors after |
|---|---|---|
| `longform_graph.py` | 198 | 0 |
| `test_asset_qa_retry.py` | 44 | 0 |
| `render_comp.py` | 11 | 0 |
| `short_graph.py` | 162 | 62 |
| `vertical_graph.py` | 122 | 56 |
| `ytpost_graph.py` | 105 | 65 |

**What's left:** T1 from that branch as it is, with no more cooking unless the taster fails it:
1. Taste it against "Done means", with the changes above.
2. Open the PR. The body has:
   - the rename table, all 20 helpers;
   - every non-type change in the two typed files, with its line;
   - each `Any` and `cast`;
   - Mike's OK for the re-keyed entries and the code-limits key;
   - the found items.
3. Answer `claude[bot]`.
4. Merge with the gate.

Cook 2's worktree, `.claude/worktrees/agent-a6bd441b68bedaf5d`, is clean on the branch at d3d91574. Remove it when
the ticket is done.

Two finds from the first run stay found, not fixed:
- the unused alias at `short_graph.py:618`;
- the test's fake step recorder, which returns a list where the real one returns a dict.

## What I want

The baseline has 6,815 errors. 416 of them are `reportPrivateUsage` errors in `video-creation/longform-edited/graph/`:
one module calls another module's helper whose name starts with an underscore (`C._fail(...)`, `G._duration(...)`).
The helpers are shared, so they shouldn't be named private. **Rename each helper to a public name, at its definition
and at every use, everywhere in the repo.** That clears 415 of the 416 (one is left out, below).

The 20 helpers (count of errors, where defined; counted 2026-12-18 with an empty baseline):

| Helper | Errors | Defined in |
|---|---|---|
| `_fail` | 186 | `common.py` |
| `_step` | 145 | `common.py` |
| `_write_json_atomic` | 25 | `common.py` |
| `_now_iso` | 4 | `common.py` |
| `_duration` | 10 | `longform_graph.py` |
| `_qa_stem` | 9 | `longform_graph.py` |
| `_qa_names_id` | 6 | `longform_graph.py` |
| `_pascal` | 5 | `longform_graph.py` |
| `_paused_meta` | 4 | `longform_graph.py` |
| `_reject_qa_fails` | 4 | `longform_graph.py` |
| `_mid_frame` | 3 | `longform_graph.py` |
| `_lufs` | 3 | `longform_graph.py` |
| `_end_hold_extra` | 2 | `longform_graph.py` |
| `_has_audio_stream` | 2 | `longform_graph.py` |
| `_asset_files` | 2 | `longform_graph.py` |
| `_qa_feedback` | 1 | `longform_graph.py` |
| `_recycle` | 1 | `longform_graph.py` |
| `_dims` | 2 | `vertical_graph.py` |
| `_cover_windows_final` | 1 | `short_graph.py` |
| `_asset_expectations` | 1 | `longform_graph.py`: **left out, see below** |

By file: `longform_graph.py` 198, `short_graph.py` 100, `vertical_graph.py` 66, `ytpost_graph.py` 40,
`test_asset_qa_retry.py` 12.

**Same-named helpers elsewhere are not these.** `video-creation/livestream-repurpose/graph/` and
`schedule-tweets/scripts/` have their OWN `_fail`, `_step`, `_write_json_atomic` and `_now_iso`, defined there. They are
not imports of `common.py`. Don't touch them.

**Left out: `_asset_expectations`.** `.claude/code-limits-baseline.json` holds it by name (complexity 32). Renaming it
would need that entry renamed, and that file is Mike's (the blast radius asks). Its one error stays in the baseline;
the session asks Mike about it after the order.

**Then the edited-files rule:** every file this order edits that ends with 50 old errors or fewer is typed completely,
so its baseline entry goes away. Expected, from the counts above:
- `longform_graph.py` 198 -> 0 and `common.py` stays 0.
- `test_asset_qa_retry.py` 44 -> 32 after the renames, so its 32 other errors are typed too (-> 0).
- `video-creation/longform-edited/scripts/render_comp.py` (11 old errors): its docstring at line 60 names
  `longform_graph._end_hold_extra`, so updating it makes the file an edited file: type its 11 too (-> 0).
- `short_graph.py` 162 -> 62, `vertical_graph.py` 122 -> 57, `ytpost_graph.py` 105 -> 65: all above 50, so they keep
  their other errors.

So about 458 errors in all (415 + 32 + 11): the baseline goes from 6,815 to about 6,357. A plain rename can surface
an error the old name hid; clear any such error in the files it lands in, the same way.

## Choosing the new names

- The new name is the old one without the underscore, **unless that word is already used anywhere in the defining
  module, or in any module that calls the helper** (a local variable, a parameter, a global, an import, an attribute):
  then a public name that says what the helper does and that is used nowhere in those modules. Already in use on
  2026-12-18 (counted as whole words in the graph folder): `fail`, `step`, `duration` (72 times), `lufs`, `dims`,
  `recycle`. A name that only shadows in one function still counts as taken: a local `duration` in a function that
  also calls the helper would break that function at run time.
- One name per helper, everywhere. The PR body has the full table: old name -> new name.

## The pieces

**One ticket, one PR.** The test file uses helpers from both `common.py` and `longform_graph.py`, and the edited-files
check wants it complete in the PR that edits it, so the renames can't be split across tickets.

## Rules for this order

- **A rename and nothing else.** Every use of an old name becomes the new name: definitions, calls, `from ... import`
  lines, `monkeypatch.setattr(..., "_name", ...)` and `mock.patch("..._name")` strings, `getattr` strings. Find them
  with a whole-word search of the whole repo (`git grep -n -w`), not only the type checker's list. A helper that is also
  called inside its own module gets renamed there too.
- **Comments and docs that name a renamed helper are updated** in the same PR, in any file in the repo, except order
  files in `.claude/kitchen/orders/` (they are history). Known on 2026-12-18:
  `video-creation/skills/run-queue/run-queue.md:48` (`_reject_qa_fails`),
  `video-creation/longform-edited/skills/comp-build/comp-build.md:690` (`_recycle`),
  `video-creation/longform-edited/scripts/render_comp.py:60` (`_end_hold_extra`).
- **Typing `test_asset_qa_retry.py` and `render_comp.py`:** D1-4's rules hold (types only; the smallest code change
  that keeps the behaviour where a type alone can't clear an error, named in the PR with its line; `Any` and `cast`
  only where the value has no known type, each named).
- **Nothing that silences the checker:** no `__all__` line, no alias that keeps the old name alive (`_fail = fail`), no
  `# type: ignore`, no `# pyright: ignore`, no config change, no rule switched off (Mike, 2026-12-18: errors are fixed
  for real, never declared away). If a cheap move would clear many errors at once without changing the code, don't use
  it: put it in the ledger's "Found along the way" for Mike.
- **A real bug the renames or the types reveal is not fixed.** It goes in the PR body and in "Found along the way".
- **Size limits:** a rename adds no lines. No file or held function may grow overall
  (`.claude/code-limits-baseline.json` holds `longform_graph.py`, `short_graph.py` and `common.py` at their lengths).
  A longer new name must not push a line over its file's own line rules. Never raise a limit.
- **The baselines only shrink.** End with `python -m basedpyright --writebaseline`, run once the check is otherwise
  clean; its diff only removes. `.claude/code-limits-baseline.json`, `ruff.toml`, `pyrightconfig.json` and
  `.claude/code-limits.json` don't change.
- **What may change:** the five graph files above, `common.py`, `render_comp.py`, the docs that name a renamed helper,
  and `.claude/basedpyright-baseline.json`.
- **Nothing live:** no network, and no real run of anything except `python scripts/check.py` and the tests it runs.
  **Never run a graph** (`run.py`), a render, or anything that reads a project folder, media or queue data.
- **Worktree setup:** a worktree has no `.venv-check`, so basedpyright counts differently until the cook (and the
  taster) builds it the way `scripts/check.py`'s `ensure_types_venv` does (D1-4's finding).

## Done means

- `python scripts/check.py` passes (the full run, not `--quick`, before the PR).
- `git grep -n -w` finds none of the 20 old names in `video-creation/longform-edited/` (`.py` and `.md`), nor in
  `video-creation/skills/run-queue/run-queue.md` or `.claude/code-limits-baseline.json`.
- The baseline lists no `reportPrivateUsage` error in `video-creation/longform-edited/graph/`.
  `longform_graph.py`, `test_asset_qa_retry.py` and `render_comp.py` have no baseline entry. No file's or (file,
  rule)'s count grows; every added entry is a re-keyed old error (see "Read first"). The total is 6,356.
- **The behaviour is unchanged, shown by code.** For each changed `.py` file, the taster:
  1. parses the old and new versions with Python's `ast`;
  2. strips the types, the same way as D1-4 (annotations, `x: T = v` to `x = v`, bare `x: T` dropped, `cast(T, v)`
     to `v`, type-only imports, aliases, `TypedDict` and `Protocol` classes);
  3. in the OLD version, replaces each old helper name with its new name (function definitions, names, attributes,
     import names, and string constants equal to an old name);
  4. compares the two.

  Every file comes out identical, or each difference is one the PR body names.
- The taster also checks the renames can't change run time:
  - no renamed function is handed to LangGraph's `add_node` without an explicit node name;
  - no code reads a renamed function's `__name__`;
  - no new name shadows or is shadowed by another name in any scope that uses it.
- The taster puts one wrong annotation into each typed file (`test_asset_qa_retry.py`, `render_comp.py`), and one
  call to an old name into a graph file, and shows the check go red each time, then restores them.

## Merge

Merge on `claude[bot]`'s approval and a passing CI `check`, as the kitchen file's Merge section says, with its gate:
the run queue empty, and no posting, pipeline or image script running. Every graph imports `common.py`, so the gate
matters here: wait for it, never skip it. (D1-4: the gate's `run\.py` pattern can also match a stand-in `run.py` in
the temp folder; wait for it to end.)

The main checkout has other sessions' local changes:
- queue data in `schedule-tweets/data/`;
- deleted files in `video-creation/longform-edited/media/plan-to-make-millions/`.

Another session (Mike's video script) may be working there tonight. If a fast-forward is refused, record it and leave
the main checkout alone.

## How it ended (2026-12-19)

One ticket, merged as PR #57 (d2a393bf), approved by `claude[bot]` on the first review, with the pipeline gate held.
The 20 shared helpers have public names at every use, with no aliases (13 drop the underscore; `_fail` ->
`fail_node`, `_step` -> `record_step`, `_duration` -> `probe_duration`, `_lufs` -> `measure_lufs`, `_dims` ->
`probe_dims`, `_recycle` -> `recycle_paths`). `test_asset_qa_retry.py` and `render_comp.py` are typed completely.
The baseline went from 6,815 to 6,356 (459 cleared), and no `reportPrivateUsage` error is left in the longform-edited
graphs.

It took two runs:
- **First run (05:05Z-05:34Z):** two cooks built the branch, then stopped before tasting. The rewritten baseline
  re-keyed 34 old errors (same line, same rule, new column) because a longer name sat on their line. This order said
  the baseline's diff only removes, which no rename can meet.
- **Mike, 2026-12-19:** "Yes, it's okay with everything." That covered the re-keyed entries, the two files growing
  (169 -> 182, 178 -> 180) and `_asset_expectations`, with its code-limits key renamed and the number kept.
- **The session's hand commit (d3d91574):** that rename and both list files. The kitchen can't edit them.
- **Second run (13:55Z-14:23Z):** taster PASS on all 8 checks, then the PR and the merge.

Over the whole order: 2 cook rounds, 0 taster fails, 0 review rounds.

**Lesson for the next order that renames:** say up front that a re-keyed entry (an old error at a new column) is
expected, and get Mike's OK when the order is written.

Found, not fixed (the ledger's "Found along the way"):
- 17 `reportPrivateUsage` errors left in `video-creation/livestream-repurpose/`, the same shared-helper pattern;
- `render_comp.py`'s own `end_hold_extra` reads MUSIC-PLAN's spine length, while `longform_graph.py` measures the
  final spine, so the two can disagree although its docstring calls them the same;
- the unused alias at `short_graph.py:618`;
- the test's fake step recorder returns a list where the real one returns a dict;
- `.claude/kitchen.md` says a worktree needs no setup, but basedpyright counts differently until `.venv-check` exists.
