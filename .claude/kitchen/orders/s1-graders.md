# Order S1: five graders, each seen failing once

_From: roadmap S1 (`C:\Users\mnede\Documents\Claude\workflow-enhancements\ROADMAP.md`): "For each Python lint and the
clip eval, add one known-bad fixture and assert the grader goes red on it." Picked for the first kitchen run (K12
pilot) on 2026-12-10, with Mike's OK to pilot in this repo and to merge on `claude[bot]`'s approval. The other graders
come later, in orders like this one._

## What I want

A grader that has never been seen failing proves nothing: it may pass everything. For each grader below, one new
test file shows it going red on a known-bad input and green on a known-good one.

| Ticket | Grader |
|---|---|
| T1 | `scripts/persona-lint.py` (queue data: titles, hooks, captions) |
| T2 | `video-creation/longform-edited/skills/doc-reference/lint_screenplay.py` |
| T3 | `video-creation/longform-edited/skills/edit-plan-and-cue-sheet/lint_edit_plan.py` |
| T4 | `video-creation/longform-edited/skills/comp-build/lint_comp_imports.py` |
| T5 | `video-creation/longform-edited/skills/comp-build/lint_transitions.py` |

For each grader, one ticket and one PR:
- **One new pytest file next to the grader:** `test_<the grader's file name, with - as _>.py`.
- **The bad input:** pick one rule the grader exists for (its docstring says which). Build a known-bad input for
  that rule in a temp folder (pytest's `tmp_path`), run the grader on it the way its docstring says, and assert:
  - it fails (a non-zero exit code);
  - its output names the broken rule or the offending text.
- **The good input:** build a known-good input that differs from the bad one only in that rule, and assert the
  grader passes it. Then the test can't pass merely because the grader fails on everything.
- **The test's docstring** says which rule it covers and why that rule matters, in a sentence from the grader's own
  docstring.

## Rules for this order

- **Edit only:** the new test file next to each grader. No other file.
- **Never change a grader**, not even to make it testable (roadmap S2: report, don't loosen). If a grader can't be
  run on a temp input as it stands, or it doesn't go red on a clearly bad input, stop that ticket. Mark it blocked
  with what you found: that is a finding for Mike, not a failure.
- **Inputs are built inside the test:** no fixture files, no real project, batch or queue data, no network, no
  claude, no media.
- **The tickets are independent:** cook them two at a time.

## Done means

For each ticket:
1. `python -m pytest -q -p no:cacheprovider <the new test file>` passes.
2. `python scripts/check.py --quick` passes (it picks the new test up by itself).
3. The taster breaks the grader's rule in its own worktree (the smallest change to the grader that stops it
   catching the bad input), sees the new test go red on the right assertion, and restores the grader.

## Merge

On `claude[bot]`'s approval, by the kitchen's merge rule in `.claude/kitchen.md`.
