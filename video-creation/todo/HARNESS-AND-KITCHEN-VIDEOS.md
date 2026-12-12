# Two video ideas: the harness updates, and the kitchen

_Added 2026-12-12 at Mike's request. Both are for the AI Engineering Simplified channel. Counts are as of 2026-12-12:
re-count before scripting (the commands are below each idea). Not started: no format or track chosen yet._

## 1. The harness updates

**What it is:** the harness is everything around the model that decides how well an agent works in a repo: the
instructions it loads, the tools it may use, the checks that stop it, and the review after it. Over about a week we
rebuilt it across four repos (social-media, claude-toolkit, coin-research, cryptorich-web).

**What we built, in order:**
- **Trimmed what loads every session** (2026-12-08/09): connectors off, skills listed in an empty folder from 40 to
  25, agent descriptions from 18,494 characters to 5,702. A normal session went from 59,257 tokens to 54,980.
- **One shared toolkit** (claude-toolkit, public): 11 plugins, each off by default and switched on per repo.
- **A second reviewer on every PR** (K22): `claude[bot]` reviews every pull request in all four repos, and the
  session fixes or answers each finding before it merges.
- **Every file in its place** (file placement): a check at every commit; 23 orphan scripts deleted in social-media.
- **Checks before "done"** (K1, K4): one check command per repo, run by CI on every PR, and GitHub won't merge a red
  one. Strict types in all four, with today's errors frozen in a baseline that only shrinks (878, 973 and 11,007 in
  the three Python repos). Size limits on files and functions. A Stop hook that won't let an agent finish while its
  own edits fail.
- **Proof of what a user sees** (K5, K13): in cryptorich-web an agent starts its own copy of the site and uses it,
  with screenshots.
- **A lean CLAUDE.md** (K2): three repos, each under 100 lines, with a proof table, a glossary and five plain rules.
- **Next, one-way doors** (K3, planned): turn "never do X" sentences into hard blocks. Already measured: the blocks
  hold even when an agent runs with permissions skipped.

**The angle:** an agent is only as good as the rails around it. Each step is one rail, with the thing it caught (the
check that found a crash in `gen_editplan.py`; the file clean-up that found the server's whole `.env` riding inside
every cryptorich-web Docker image, because of a misspelled `.dockerignore`).

**Where the facts are:** `workflow-enhancements/ROADMAP.md` (the K items and the dated log),
`workflow-enhancements/trim-the-harness.md`, `workflow-enhancements/k1-k4-checks-plan.md`,
`workflow-enhancements/k3-one-way-doors-plan.md` (all in `C:\Users\mnede\Documents\Claude\workflow-enhancements\`).
PR counts: `python scripts/pr_stats.py` here, or `gh pr list --state merged` per repo.

## 2. The kitchen

**What it is:** a crew of agents that turns one written order into finished, reviewed, merged pull requests while
Mike is away. A **chef** splits the order into tickets and never writes code. **Cooks** each build one ticket in their
own copy of the repo. A **taster** checks each branch with fresh eyes before its PR, and fixes nothing. Then
`claude[bot]` reviews the PR, and the chef merges it. The builder never grades its own work.

**What it has done (2026-12-11 to 12-12):** 14 orders in four repos, 28 pull requests merged:

| Repo | Orders | Kitchen PRs merged |
|---|---|---|
| social-media | 1 | 5 |
| claude-toolkit | 5 | 8 |
| coin-research | 4 | 8 |
| cryptorich-web | 4 | 7 |

**Moments worth showing:**
- The first order: five PRs merged in 17 minutes, unattended, each approved on the bot's first review.
- The models: the chef on Fable, cooks on Opus at extra-high effort, tasters on Opus at max. A finding on the way:
  the chef had been running at medium effort all along, because an agent file's effort setting doesn't reach the
  session's main thread. The command line does.
- The stop test: the chef was killed mid-order on purpose. On restart it read where each ticket really was, kept a
  half-finished cook's commits, and spotted a test edit the dead cook never undid.
- The first taster fail: a new line in a CLAUDE.md told agents to run every command a doc gives, the production
  deploy included. The taster sent it back.
- Mike went out for about two hours and came back to 9 merged PRs across three repos (7 of them by the kitchen): a
  test order, K2 in three repos, and a follow-up order built from the tasters' notes.

**The angle:** the words come from Lauren Tan's kitchen (chef, cooks, orders; videos 06 and 10 in
`workflow-enhancements/video-notes/`); the taster and the ledger are ours. The point to land: the builder never
grades its own work, and Mike reads a summary instead of carrying screenshots.

**Where the facts are:** each repo's `.claude/kitchen/orders/` (the orders) and `.claude/kitchen/ledger.md` (the last
order's log, git-ignored); `claude-toolkit/plugins/kitchen/README.md` (the design and its track record);
`workflow-enhancements/kitchen-rollout.md`. Kitchen PR count per repo:
`gh pr list --repo CodeMonkey-Mike/<repo> --state merged --limit 300 --json headRefName --jq '[.[] | select(.headRefName | startswith("kitchen/"))] | length'`.

## Open for Mike

- Which track for each: a video he records over the screen (longform-presentation), or the AI voice-over explainer
  (ai-engineering).
- One video or two. The kitchen runs on the harness, so the harness video can end where the kitchen video starts.
