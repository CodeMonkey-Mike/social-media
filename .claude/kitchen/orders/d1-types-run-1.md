# Order D1-1: types for 497 old errors, the first run

_From: Mike, 2026-12-15 ("do 500 on the social media repo"; roadmap Track D, D1). Strict types were switched on here on
2026-12-12 for new code only: master's `.claude/basedpyright-baseline.json` holds 11,006 old errors in 387 files.
This is the first run at them. Mike's plan is about 500 errors this time, with whole files picked at random. Start it
with `python C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/kitchen/scripts/run_order.py
.claude/kitchen/orders/d1-types-run-1.md`._

## What I want

These 27 files reach zero strict type errors and leave the baseline. The counts are from master ae1e9824:

| Errors | File |
|---|---|
| 58 | `schedule-tweets/scripts/post_ig_carousel.py` |
| 47 | `schedule-tweets/scripts/post_tweet.py` |
| 35 | `schedule-tweets/scripts/post_tiktok_short.py` |
| 19 | `schedule-tweets/scripts/upload_longform_bitchute.py` |
| 6 | `schedule-tweets/scripts/yt_reauth.py` |
| 1 | `schedule-tweets/scripts/_diag_yt_poll_viewmodel.py` |
| 41 | `video-creation/longform-edited/skills/clip-inserts/capture_clip_insert.py` |
| 37 | `video-creation/longform-edited/scripts/retime_swap_to_voice.py` |
| 21 | `video-creation/longform-edited/scripts/audit_coverage.py` |
| 21 | `video-creation/longform-edited/scripts/measure_face_reframe.py` |
| 9 | `video-creation/longform-edited/scripts/yt_delivery.py` |
| 5 | `video-creation/longform-edited/scripts/check_short_edge_text.py` |
| 2 | `video-creation/longform-edited/scripts/check_card_words.py` |
| 43 | `video-creation/skills/chunked-render/test_chunked_render.py` |
| 19 | `video-creation/skills/effects-library/scripts/effects_gallery.py` |
| 17 | `video-creation/skills/filler-removal/scripts/filler_map.py` |
| 6 | `video-creation/skills/defumbler/scripts/remove_spans.py` |
| 19 | `video-creation/longform-presentation/skills/spotlight/render_spotlight.py` |
| 7 | `video-creation/longform-presentation/skills/card-overlays/share_pages.py` |
| 18 | `video-creation/shorts/_tooling/whisper_jobs.py` |
| 13 | `video-creation/longform-discussion/scripts/market_data.py` |
| 8 | `video-creation/livestream-repurpose/scripts/longform_stage.py` |
| 2 | `video-creation/livestream-repurpose/scripts/longform_desilence_fast.py` |
| 1 | `video-creation/livestream-repurpose/skills/remotion-shorts-build/scripts/finalized_short_gate.py` |
| 8 | `video-creation/ai-engineering/skills/remotion-explainer-build/build_timeline.py` |
| 32 | `cleanup/test_logs_and_temp.py` |
| 2 | `x-reply-guy/scripts/reply_verify.py` |

**What every script does stays exactly the same.** This order adds types and nothing else.

**How the files were picked:** at random from the baseline, with a fixed seed, until the total reached about 500. Some
files were left out:
- anything in a video, batch, project, media or output folder (the kitchen file's blast-radius list);
- check and lint scripts named `scripts/check-*` or `*lint*`;
- any file with local changes in the main checkout. Other sessions are working there: for example, the thumbnail
  `build.py` files are deleted locally. That is also why the main checkout's own baseline differs from master's.

## The pieces

The chef splits them. About four or five tickets by folder works: `schedule-tweets` (166), `longform-edited` (136),
`video-creation/skills` (85), and the rest (110). Tickets touch different files, so two cooks may work at once.

- **The baseline file is shared,** and it's the only expected conflict. The toolkit's order T10 showed how to handle
  it: a branch that conflicts with master gets a merge round. Merge `origin/master` into it, take master's baseline,
  let basedpyright drop the ticket's entries again, and check that the diff only removes. No rebase and no force
  push.
- **A test and the script it imports:** typing one can move the other's errors. `test_chunked_render.py`'s script
  `chunked_render.py` is still in the baseline. When a file on this list makes new errors appear in a file that isn't
  on it, the ticket clears them in that file too, with types only. The ticket names that file in its Scope.
- **Line ranges:** if a fix needs a line in a file outside this list, it's the same rule. Name it in the Scope, types
  only.

## Rules for this order

- **Types only:** annotations on parameters, returns and variables, type aliases, `TypedDict`s, and imports from
  `typing`.
  - Where a type alone can't clear an error, make the smallest code change that keeps the behaviour, and name it in
    the PR body with its line. For example, `sys.stdout.reconfigure` gets the `isinstance(stream,
    io.TextIOWrapper)` guard, and a private name used from another module gets a public alias beside its definition.
- **Nothing that silences the checker:** no `# type: ignore`, no `# pyright: ignore`, and no config change.
  - `Any` and `cast` only where the value really has no known type at that point (parsed JSON, an untyped library).
    Name each one in the PR body.
- **A real bug the types reveal is not fixed.** It goes in the PR body and in the ledger's "Found along the way", for
  Mike.
- **The baselines only shrink.** Each ticket ends with `python -m basedpyright --writebaseline`, run only once the
  check is otherwise clean; its diff shows only removals.
  - `ruff.toml` (and its per-file exceptions for these files), `pyrightconfig.json` and `.claude/code-limits.json`
    don't change. The Ruff exceptions wait for a later order (roadmap D2).
  - If types push a file past its recorded size in `.claude/code-limits-baseline.json`, keep it within (shorter
    annotations, a type alias). Never raise it.
- **What may change:** only the `.py` files listed above (plus any file a ticket's Scope names under "The pieces"),
  and `.claude/basedpyright-baseline.json`. This is the Scope naming the baseline, which the kitchen file's "Checks"
  line asks for.
- **Nothing live:** no network, and no real run of any script except `python scripts/check.py` and the tests it
  runs. **Never run a posting, upload, render or pipeline script**, or anything that reads real queue data, media or a
  project folder. Many of these files do exactly that: `post_*.py`, `upload_*.py`, `yt_reauth.py`, `render_*`,
  `capture_clip_insert.py`. Typing them is fine; running them is not.

## Done means

- `python scripts/check.py` passes (the full run, not `--quick`, before each PR).
- The 27 files are gone from `.claude/basedpyright-baseline.json`, and the baseline's diff only removes.
- **The behaviour is unchanged, shown by code.** For each changed file, the taster:
  1. parses the old and new versions with Python's `ast`;
  2. strips the types: argument and return annotations; `x: T = v` back to `x = v`; a bare `x: T` dropped;
     `cast(T, v)` back to `v`; imports used only for types; type aliases and `TypedDict` classes;
  3. compares the two.

  Every file comes out identical, or each difference is one the PR body names.
- The taster puts one wrong annotation into each ticket's files, shows the check go red, then restores it.
- No script on the list gets a real run. The `ast` comparison is the proof. The tests the check already runs are the
  only runs.

## Merge

Merge on `claude[bot]`'s approval and a passing CI `check`, as the kitchen file's Merge section says, with its gate
(the run queue empty, no posting, pipeline or image script running). The main checkout's
`.claude/basedpyright-baseline.json` has another session's local changes, so expect step 3 of "After merging" to skip
the fast-forward. Record it and leave the main checkout alone.

## How it ended (2026-12-15)

All 4 tickets merged, each approved in the first review round, with taster PASS and no taster fails:
T1 #34, T2 #33, T3 #35, T4 #36. The baseline went from 11,006 errors in 387 files to 10,503 in 360 (the 497 listed,
plus 6 more the new types cleared). No config change, no ignore comment, no line added to the baseline. The chef ran
from 13:47Z to 15:04Z, 58 turns.

The main checkout stayed on ae1e9824: its baseline file has another session's local changes (14 thumbnail `build.py`
entries removed), so the fast-forward was skipped each time, as expected. The bugs and leftovers the cooks and tasters
found are in the ledger's "Found along the way" and were not fixed; the stale `ruff.toml` entries go to D2.
