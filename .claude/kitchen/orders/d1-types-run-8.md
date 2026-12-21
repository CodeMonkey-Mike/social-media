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
- `video-creation/livestream-repurpose/scripts/cut_clips.py` (36): D1-7's T4 found a real bug in it (a phrase missing
  from the transcript crashes the script, ledger "Found along the way"). The check won't pass an edited file that
  keeps any of its few old errors, and this order fixes no bug, so the file stays untouched.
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

## Rules for this order

D1-7's rules, word for word, with these changes:
- **No bug is fixed.** D1-7's S20 exception doesn't apply. A real bug the types reveal goes in the PR body and in
  "Found along the way". If it blocks a file (the check won't pass a file that keeps a few old errors), the file stays
  untouched and goes in the final report, as `cut_clips.py` did.
- The unused-import rule is D1-7's corrected one (lines 80-84 of its order).
- `.claude/blast-radius.json` doesn't change, and nothing works around one of its refusals.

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
