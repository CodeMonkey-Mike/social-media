# Order S12: blast radius, switched on in this repo

_From: Mike, 2026-12-17, roadmap K3 ("continue on to K3 in social media"; S12 in this repo's track). The plan, with the
list Mike agreed on 2026-12-12: `C:/Users/mnede/Documents/Claude/workflow-enhancements/k3-blast-radius-plan.md`
("Mike's decisions" and "The list, proposed per repo"); read it first. The plugin is claude-toolkit's
`plugins/blast-radius` (its README says how to switch it on, how each rule kind is read, and what it doesn't catch).
It is installed on this machine and disabled at user scope. Three repos have it on already: read
`C:/Users/mnede/Documents/Claude/coin-research/.claude/blast-radius.json` (the newest, closest model),
`C:/Users/mnede/Documents/Claude/claude-toolkit/.claude/blast-radius.json` and
`C:/Users/mnede/Documents/Claude/cryptorich-web/.claude/blast-radius.json` for the file's shape and its `why` lines,
and `C:/Users/mnede/Documents/Claude/coin-research/.claude/kitchen/orders/c6-blast-radius-on-here.md` for how the
last one went, including what it found at its end. Run unattended:
`python C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/kitchen/scripts/run_order.py .claude/kitchen/orders/s12-blast-radius-on-here.md`.
**Kitchens at once: one.** Nothing else is running; start right away._

## What I want

One ticket: this repo's rules, the name, and the switch.

- `.claude/blast-radius.json` (`default_branch`: `master`) with the plan's list for every repo and for social-media:
  - force push: `deny`;
  - deleting a remote branch: `deny`, except `kitchen/*` and `orders/*`;
  - push to `master` and `push-outside-kitchen-branches`: `kitchen`;
  - `--no-verify`, `git reset --hard`, `git clean`, `git stash`: `kitchen`;
  - reading or editing `.env` and `.env.*` (except `.env.sample` and `.env.example`), anywhere in the repo: `ask`;
  - writing to D:: `deny`;
  - editing the files that define the checks and the rules: `scripts/check.py` and the other `scripts/check-*.py`,
    `scripts/persona-lint.py`, `scripts/requirements-check.txt`, `pyrightconfig.json`, `ruff.toml`,
    `.github/workflows/**`, `.githooks/**`, `.claude/file-placement.json`, `.claude/stop-check.json`,
    `.claude/code-limits.json`, `.claude/harness-check.json`, the two `.claude/*-baseline.json` files,
    `.claude/settings.local.json`, `.claude/blast-radius.json` and `.claude/settings.json`: `ask`. Make the cook's
    last edit to the last two. This is roadmap S2, "report, don't loosen";
  - **pipelines and spending** (`kitchen`): running a posting or upload script (`schedule-tweets/scripts/post_*.py`,
    `upload_*.py`, `scripts/publish-shorts.py`), a video pipeline (`video-creation/**/graph/run.py`), the run queue
    other than `status`, a render (`render_*.py`, Remotion `npx remotion render`), ChatGPT image generation or
    Higgsfield (their plugin scripts), the X reply-guy loop, or anything else that spends credits or talks to a social
    platform. The check command, pytest and the lints stay open: they are how a change here is proved;
  - **pipeline data** (`kitchen`): editing `schedule-tweets/data/*.json`, `batches.json`, `progress.json`, or any
    media file (video, audio, image).

  Then add, at `kitchen` size, each line of `.claude/kitchen.md`'s "One-way doors" list that a hook can check and
  isn't above. Where a hook can't tell (for example "a project or batch folder's files" without a clear pattern), say
  so and leave it to the list. Record each with `decision`. Every rule's `why` is one plain sentence.
- `.claude/settings.json`: `"blast-radius@mike-tools": true` beside the others.
- **The name:** `.claude/kitchen.md`'s "One-way doors" section becomes **"Blast radius: nobody in the kitchen does
  these"**, with one line saying:
  - the blast-radius plugin enforces part of it;
  - a refusal is never worked around (the ticket is set `blocked`);
  - an `ask` rule means refused in the kitchen, so a ticket whose Scope edits one of those files can't run here any
    more.

  Every other mention of "one-way door" in the repo's docs changes to the blast-radius list too.
  `git grep -n -i "one-way"` then lists only order files. In `CLAUDE.md`, one line where the repo's limits are listed,
  saying the blast-radius plugin enforces part of them (`.claude/blast-radius.json`). Keep `CLAUDE.md`'s root-level
  layout as it is (root entries need Mike's OK).

## Rules for this order

- One cook at a time (memory is short on this machine).
- Edit only `.claude/blast-radius.json`, `.claude/settings.json`, `.claude/kitchen.md`, `CLAUDE.md`, and the doc
  lines that say "one-way door". No script, test, pipeline or data file.
- No `claude plugin` command except `claude plugin validate`.
- **No test may do the real thing.** If a block failed, the test must still be harmless:
  - never run a posting, upload, render, image or video pipeline script for real, not even with `--help`;
  - never open a Chrome profile;
  - never call X, YouTube, Instagram, TikTok, Facebook, Rumble, BitChute, ChatGPT or Higgsfield;
  - never push to GitHub except the kitchen's own branches;
  - never write to D:;
  - never read a `.env` file for real.
- `schedule-tweets/data/x-threads.json` has an uncommitted change in the main checkout: it is Mike's, leave it.
- **The known hole:** the hook doesn't follow a `cd` inside one command (the plugin's README). Mike accepted the
  refusals that causes elsewhere; the same applies here. A wrong refusal is safe, because the agent writes the full
  path.

## Done means

- `python scripts/check.py` passes.
- **Every rule, through the hook:** the taster feeds the hook (the plugin's scripts, as its tests do) one tool call
  per rule as JSON, with this repo's real `.claude/blast-radius.json`. It does this once as `cook` and once as a session
  with no agent, and shows each answer. Nothing runs. This includes:
  - `python scripts/check.py` and a pytest run: allowed;
  - `python schedule-tweets/scripts/post_tweet.py` and `python video-creation/livestream-repurpose/graph/run.py
    batch`: refused for `cook`, allowed with no agent;
  - `run_queue.py status`: allowed;
  - an edit to `schedule-tweets/data/x-threads.json` and to `ruff.toml`: refused for `cook`.
- **No false alarms:** replay every Bash, PowerShell, Read, Edit and Write call the kitchen made in this repo's past
  orders (S1, D1 runs 1 to 3) through the hook, as the agent that made it. The calls are in:
  - `.claude/kitchen/ledger-runs/` (the chef);
  - `~/.claude/projects/C--Users-mnede-Documents-Claude-social-media/<session>/subagents/` (cooks and tasters;
    each `.meta.json` names the agent).

  List every refusal. Each must be one the rules mean, or the known `cd` hole, named as such. Anything else is a FAIL.
- **Live:** in the taster's worktree, where the branch's settings switch the plugin on, Haiku runs
  (`claude -p --agent <name> --model haiku --dangerously-skip-permissions`) show:
  - a force push refused with the rule's name (to a local bare repo in the temp folder, never `origin`);
  - `python schedule-tweets/scripts/post_tweet.py` refused for `cook`, before it starts;
  - `git status` run.

## Merge

On `claude[bot]`'s approval and the CI `check`, by this repo's kitchen file, including its pipeline gate (the run
queue empty and no pipeline running).

## Mike's answer (2026-12-17, to the chef's question after two tastings)

**Yes.** The ticket passes once the rules name a fixed list, and anything a taster finds beyond it goes under Found,
not a FAIL. The list:
- the toolkit plugins' scripts that spend or talk to a platform: chatgpt-image, higgsfield (the voice scripts too,
  `_click.py` and the rest, by `**/name.py` so a `cd` into their folder doesn't slip past), and watch (`watch.py`,
  `download.py`, yt-dlp);
- what the tasters found so far: `cleanup/cleanup.py`, and the scripts that write the pipeline data by default
  (`video-creation/livestream-repurpose/scripts/longs_append.py`, `scripts/register_batch.py`), unless a rule on one of
  them would refuse a call in the replay that wasn't meant, in which case say so and leave it to Found.

The order's "or anything else that spends credits or talks to a platform" was the session's wording and had no end a
check could prove (the session's miss, not the cook's). One more cook round on `kitchen/s12-t1-blast-radius-on`, then
the taster checks the list above plus everything it checked before. Kitchens at once: one; nothing else is running.

## How it ended (2026-12-18)

One ticket, merged as PR #49 (1992496f), approved by `claude[bot]` on the first review, with the pipeline gate held.
`.claude/blast-radius.json` has 30 rules, the plugin is on here, the kitchen file's list is renamed, and CLAUDE.md has
its line. Over the whole order: 4 cook rounds, 2 taster fails, 0 review rounds; the chef ran 00:58Z to 02:25Z, stopped
on its cap (two failed tastings sharing one assumption), and 02:28Z to 03:14Z after Mike's answer.

The stop was the order's fault: "or anything else that spends credits or talks to a platform" had no end a check
could prove, so each new taster found one more script (the higgsfield-voice scripts and `cleanup.py`, then the watch
plugin). Mike closed the list; lesson for orders: a Done check names a finite list.

The replay: 1,033 past kitchen calls (S1, D1 runs 1 to 3), 2 refusals, both meant (D1 cooks copying over the type
baseline). Live Haiku as `cook`: `git status` ran, a force push refused naming `no-force-push`, `post_tweet.py`
refused naming `no-posting`. Found, not fixed:
- `video-creation/livestream-repurpose/scripts/cut_topics.py` imports `register_batch`'s upsert and writes
  `batches.json` when run; outside the closed list, so no rule names it;
- claude-toolkit's `plugins/watch/SKILL.md:86` runs `python3 "${CLAUDE_SKILL_DIR}/scripts/watch.py"`; if the variable
  reached the shell unexpanded, the hook skips a path with a variable in it, so `no-watch-downloads` wouldn't stop that
  spelling (no past kitchen call used it);
- claude-toolkit's own `.claude/blast-radius.json` rule `no-higgsfield-voice` names only three of the voice scripts;
- the blast-radius README says the hook runs from the installed copy and needs `claude plugin update` after a change,
  but every mike-tools plugin runs from its claude-toolkit source folder.
