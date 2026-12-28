# Video ideas from the harness work: the harness, the kitchen, the feature map, blast radius, the ontology, tests, MCP, checks

_Ideas 1 and 2 added 2026-12-12, 3 to 5 on 2026-12-15, each at Mike's request. All are for the AI Engineering
Simplified channel. Counts are as of 2026-12-12:
re-count before scripting (the commands are below each idea). Not started: no format or track chosen yet._

## 1. The harness updates

**What it is:** the harness is everything around the model that decides how well an agent works in a repo: the
instructions it loads, the tools it may use, the checks that stop it, and the review after it. Over about a week we
rebuilt it across four repos (social-media, monkeystack, coin-research, cryptorich-web).

**What we built, in order:**
- **Trimmed what loads every session** (2026-12-08/09): connectors off, skills listed in an empty folder from 40 to
  25, agent descriptions from 18,494 characters to 5,702. A normal session went from 59,257 tokens to 54,980.
- **One shared toolkit** (monkeystack, public): 11 plugins, each off by default and switched on per repo.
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
- **Blast radius** (K3, built 2026-12-13, the lists' new name, Mike's pick): "never do X" sentences became hard blocks.
  Its own video idea: 4 below.

**The angle:** an agent is only as good as the rails around it. Each step is one rail, with the thing it caught (the
check that found a crash in `gen_editplan.py`; the file clean-up that found the server's whole `.env` riding inside
every cryptorich-web Docker image, because of a misspelled `.dockerignore`).

**Where the facts are:** `workflow-enhancements/ROADMAP.md` (the K items and the dated log),
`workflow-enhancements/trim-the-harness.md`, `workflow-enhancements/k1-k4-checks-plan.md`,
`workflow-enhancements/k3-blast-radius-plan.md` (all in `C:\Users\mnede\Documents\Claude\workflow-enhancements\`).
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
| monkeystack | 5 | 8 |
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
order's log, git-ignored); `monkeystack/plugins/kitchen/README.md` (the design and its track record);
`workflow-enhancements/kitchen-rollout.md`. Kitchen PR count per repo:
`gh pr list --repo CodeMonkey-Mike/<repo> --state merged --limit 300 --json headRefName --jq '[.[] | select(.headRefName | startswith("kitchen/"))] | length'`.

## 3. The feature map

**What it is:** a map of every part of a site a user can reach, written from the user's side, so an agent knows how
to get to a feature, how to drive it, and what counts as proof that it works. One file per area, four sections each:
Sub-features, How to get to it (what a user clicks), Driving it (the route, the test login, the labels, the GraphQL
calls the page sends), Gotchas. A README holds the shared rules: the starting state, how to drive the site, how to
report proof and what was skipped, and a full sweep in the map's order. The rule that keeps it true: a change to
something a user sees updates its feature file in the same PR.

**What happened:** built for cryptorich-web by kitchen order W4 (2026-12-13, PRs #66 and #67): 12 pages, 4 cook
rounds, 2 taster fails. Each taster started its own copy of the site and followed three paths from the files, with
screenshots; a path that didn't work as written was a fail. The local backend has no showcase coins or power law
data, so those parts say "from the code, not driven". Mike read it and approved it as it is on 2026-12-15.

**The angle:** the idea is Lauren Tan's (her `sidebar.md`, video 06 in `workflow-enhancements/video-notes/`). An agent
that has to rediscover the site every time guesses; one that reads the map drives it, and the map says what proof
looks like.

**Where the facts are:** `cryptorich-web/.claude/skills/verify-web/features/` (README and the area files),
`cryptorich-web/.claude/kitchen/orders/w4-feature-map.md`, roadmap K6 in `workflow-enhancements/ROADMAP.md`.

## 4. Blast radius

**What it is:** blast radius is how much damage an action does if the agent got it wrong (the name is from video 03;
Mike chose it over the lists' old name). Each repo lists what can't be undone: deploys, force pushes, secrets, payments
and login code, the check settings themselves. A hook in the toolkit (the `blast-radius` plugin) refuses those
actions before they run, so a rule is enforced, not just written in a sentence.

**Moments worth showing:**
- It's on in monkeystack (Mike's 12 rules plus 6) and cryptorich-web (Mike's 16 plus 4). A replay of 1,346 real
  kitchen calls through the cryptorich-web rules found one wrong refusal.
- The rules protect themselves: the rules file and the settings are blocked too, so no agent can loosen a rule or
  switch the guard off.
- A taster found a hole: with permission prompts off, as the kitchen runs, Claude Code obeys the hook's "ask" for
  files outside `.claude/` but not inside it. The fix: with prompts off, every "ask" is a refusal.
- Knowing when to stop: following a `cd` through a command failed its tasting twice, each time on a new way the shell
  changes folders. It had caused 6 false alarms in about 2,600 calls, so Mike dropped it.

**Where the facts are:** `monkeystack/plugins/blast-radius/`, each repo's `.claude/blast-radius.json`,
`workflow-enhancements/k3-blast-radius-plan.md`, roadmap K3.

## 5. The ontology

**What it is:** a machine-checked map of what a site's words mean (regular membership, premium, the Chatbot, the
Trade Assister), how they connect and where each lives in the code. Agents draft it, Mike certifies each term, and it
is built with the industry's standard tools: RDF (every fact a triple, one ID per real thing), OWL rules and a reasoner
(what depends on what, worked out, not written), SHACL (checks at the gate on every PR), SPARQL (asking the graph),
PROV (where each fact came from). Then agents ask it before they code, over MCP (GraphRAG).

**Status (2026-12-16):** built and certified. The toolkit's `ontology` plugin (orders T12 and T13, toolkit PRs #52 and
#53); cryptorich-web's `ontology.yaml` drafted by order W7 (PR #80, 21 terms) and certified by Mike, all 21 (PR #84),
with the generated glossary replacing CLAUDE.md's hand-written one. Moments worth showing:
- The first order stopped itself after two failed tastings on crashes from bad YAML, and the fix was a rule (refuse
  YAML's shorthand), not a third round of patches.
- Drafting it caught real things: the file said three times it "isn't settled" which product is premium, and Mike
  settled it in one line (Premium Membership is premium, VIP is regular; PR #83). The taster also found that
  `/api/chat` has no login or premium check of its own, now roadmap B1 for the backend.

**The angle:** Mike's line: "I built a machine-checked ontology: agents draft it, I certify it, it compiles to RDF,
SHACL checks it on every PR, an OWL reasoner works out dependencies, and agents query it over MCP." The demo from
video 17: the same model and the same question, wrong without the graph and right with it, traced to the fact. It
also pays off ideas 3 and 4: the feature map says how to get to things, the ontology says what they are, and the
reasoner answers the blast-radius question ("what breaks if this changes?") the standard way.

**Where the facts are:** roadmap K23 and K24, `workflow-enhancements/video-notes/15-nvidia-auto-ontology-syed-humair.md`
and `17-ontology-explained-syed-humair.md`, `monkeystack/plugins/ontology/` once built.

## 6. Tests that run themselves

**What it is:** before this, the proof that something worked on the site was screenshots an agent took once. Now the
site has tests that run on every change by themselves: quick tests of code and single parts of a page (Vitest), and
browser tests that open the real site at desktop and phone width (Playwright), named for the areas of the feature map.

**The angle, Mike's idea:** a release is the "epic". Every pull request runs only the browser tests for the areas it
changed, so it stays fast; every merge to main runs all of them; and a release needs main's check to have passed, so
nothing goes live without the full suite. A stand-in backend answers the pages' data, so the tests need no database,
no keys and no network.

**Moments worth showing:**
- Each sample test was shown failing on a planted bug first (the hero button pointing at `/product`), then passing.
- The first run on GitHub failed for a reason nobody wrote code for: GitHub's "latest" Ubuntu had moved to 26.04,
  where this Playwright can't install its browser. One line pinned it to 24.04, and the 8 browser checks passed.
- The coin images change the same night (GRAM and TAO, chosen by Mike on a GitHub issue from six ChatGPT options) is
  the first visible change the homepage test now guards.

**Where the facts are:** cryptorich-web PR #78, its `e2e/` folder and CLAUDE.md, roadmap K7,
`workflow-enhancements/k7-test-tooling-plan.md`.

## 7. Agents ask the ontology (GraphRAG over MCP)

**What it is:** an MCP server in the toolkit's ontology plugin (roadmap K24) with three read-only tools: look up a
term by any name the code uses, list what breaks if it changes (the reasoner's answer), and a SPARQL query. Every
answer cites where the fact came from and when Mike certified it. The kitchen's cooks and tasters ask it before they
code.

**The angle, from Mike's own question (2026-12-16):** "Before this project, I suggested putting our tools in our own
MCP server, and you said it wasn't needed. Now you're saying we need one. What changed?" The answer is the rule the
toolkit was built on (`video-creation/todo/SHARED-TOOLKIT.md`): not one big toolbox server, because those tools are
skills with judgment and minutes-long jobs; but a small server for one job that keeps something in memory (here, the
reasoned graph) is the right call. And the honest part: a plain skill running `ontology.py` would answer the same
questions; MCP was chosen for the hands-on experience. When to use MCP, and when not, is the video.

**The demo:** video 17's test. The same question to two fresh agents, one with the tools and one without ("I want to
change how premium is checked. What might break?"), compared on accuracy, files read and time.

**Status (2026-12-17): built and on in cryptorich-web** (order T14, toolkit PRs #55, #56; cryptorich-web PR #85). The
chef caught a bug before the tasting (a term's own id lost to another term's name). **The with-and-without result,
the honest twist for the video:** two questions ("what breaks if I change how premium is checked?", "a VIP member
can't open the chatbot, is that expected?"), each to two fresh agents. Both got them right, in about the same time.
The run without the tools still knew "VIP is regular membership", because CLAUDE.md's glossary is generated from the
ontology. So the value is the certified ontology; on a small repo the generated glossary already delivers most of it,
and the tools add the rules word for word, the links and who certified what. That is a better lesson than "MCP made
it smarter".

**Where the facts are:** roadmap K24, the plan above, `monkeystack/plugins/ontology/` once built, and
`SHARED-TOOLKIT.md` for the earlier plugin-not-MCP decision.

## 8. Make it a check

**What it is:** when Mike corrects an agent ("don't do X", "always Y"), a sentence in CLAUDE.md is the weakest fix:
the next agent may not read it or follow it. `/make-it-a-check "<the correction>"` (roadmap K8, a toolkit plugin) hands
the correction to a fresh agent, `check-maker`, which writes the cheapest check that fails on it (a type, a lint rule,
a test, a check-script rule, or a blast-radius rule for an action), plants the mistake once to show the check go red,
takes it out to show green, deletes the prose rule it replaces, and logs the mistake. A mistake log per repo keeps a
running count of checks added, and lists anything corrected twice that is still only prose: "twice becomes a check".

**Moments worth showing:**
- The proof run (2026-12-18): "don't use print in lib/, use the logger" became ruff's `T201` for `lib/` only, red on
  a planted `print()`, green without it, the CLAUDE.md line removed (or cut to a pointer).
- The honest no: "write commit messages in a friendlier tone" got no check, because no check can tell friendly from
  not; it was logged as `prose` with the reason, and a second time it shows up in `repeats`.
- The kitchen made the same mistake the tool exists to catch: the chef wrote "every refusal has a test", a list with
  no end, and its own taster failed it (the night before, order S12 had stopped on an "anything else" list).
- The running count, like the chart in video 12. It starts at 0 on 2026-12-18.

**The first real rule (not done yet):** the B1 guard in cryptorich-web, a test that the chatbot's `/api/chat`
without a login fails before any AI call.

**Where the facts are:** `monkeystack/plugins/make-it-a-check/` (README, the agent, `scripts/mistakes.py`), roadmap
K8, toolkit PRs #58 to #60, each repo's mistake log (the toolkit's is `.claude/agent-mistakes.md`).
Re-count: `python monkeystack/plugins/make-it-a-check/scripts/mistakes.py --root <repo> count`.

## 9. Types find bugs

**What it is:** social-media had 10,698 type errors in 373 files when strict types came in (2026-12-13; new code has
had to be typed since). Kitchen orders D1-1 to D1-8 typed the old code, with a rule: types only, and the taster proves
each file still does the same thing by comparing its code with the types stripped (Python's `ast`). Bugs a cook or
taster finds are reported, not fixed. On 2026-12-22 the list was down to 17 errors in 1 file. Then Mike asked "can we
fix them now?" (roadmap S21): every bug the typing turned up was fixed in its own commit, each with a test that fails
first.

**Moments worth showing:**
- The posters: a short with no caption would have posted the word "None", or crashed. The type checker saw that
  `build_caption` can return None; now such a short stops before any browser or API call.
- `cut_clips.py`'s missing-phrase crash: the order left the file out, Mike: "you can fix it."
- The shortcut Mike undid (2026-12-18): one `__all__` line hid 413 errors. Mike: "No, I don't want to keep those
  errors"; the rule since: typing fixes errors for real, never declares them away.
- S20: a D1-7 cook found that a livestream fix round dies on a missing image list; it went on the roadmap first,
  then got its fix with a test.
- D1-8: 18 PRs, every one approved on the first review, through three memory stops and the weekly usage limit; the
  cooks and tasters logged 71 smaller finds along the way.
- The chart: errors left per order, 10,698 down to 17.

**Where the facts are:** roadmap D1 and S21; the order files `.claude/kitchen/orders/d1-types-run-*.md` (each ends
with "How it ended"); the ledgers `.claude/kitchen/ledger-*.md` (local, git-ignored: "Found along the way"); PRs #33
to #107.

## 10. The scorecard: does the agents' work hold up?

**What it is:** a script that reads what the kitchen and GitHub already record, in nine repos, and writes one page a
month (roadmap K16, built 2026-12-28). It asks two things of every merge: was it right the first time, and did a later
pull request have to fix it?

**Numbers for December, as of 2026-12-28** (re-count before scripting):
- Right the first time: 202 of 266 kitchen tickets (76%). The taster sent back nearly all of the rest.
- Caused a later fix: 6 of 265 of the kitchen's merges (2%), 11 of 262 of the sessions' own (4%).
- With more tickets worked on at once in a repo, fewer were right the first time: 86% with one or two, 75% with three
  or four, 67% with five or more. The fixes needed later did not rise: 5, 1 and 0. Say on screen what that doesn't
  prove: the big batches were also other work (clean-up), and most are too young to judge.

**Moments worth showing:**
- A script can't give the fix rate. It found 174 suspects, by asking git who wrote the lines a fix changed. Each was
  read. Only 9 were really caused by the merge the script pointed at; most of the rest were bugs that were there
  before, or no fix at all. Another 18 were found only by reading.
- So the raw number would have blamed the clean-up: whoever last touched a line looks guilty.
- The scorecard got its own review: a fresh agent recomputed all the tickets and found two that were counted as
  clean after five failed tastings between them, because the work had moved to another order.
- The merges with the most later fixes are the tools around the agents (the kitchen, the review template, the
  blast-radius hook), not the products.

**Where the facts are:** `monkeystack/plugins/scorecard/` (README), roadmap K16, and the month's page and log in
`workflow-enhancements/scorecard/` (private: they name tickets of private repos, so show counts, not rows).

## 11. One order, one merge into master: feature branch, task branches

**What it is:** the kitchen now works the way a company team does (Mike's idea and his old company's workflow,
2026-12-28; kitchen 0.3.0, the task pull requests in the version after it). An order is a story, its tickets are tasks:

```
master
  └─ feat/<order>                one per order
       ├─ task/<order>-T1  →  pull request into feat/<order>, reviewed, merged there
       ├─ task/<order>-T2  →  pull request into feat/<order>, reviewed, merged there
       └─ the order is done  →  ONE pull request into master: all checks, one last review, one merge
```

**The word to teach:** the **base branch**, the branch a pull request merges into. A task's base is the feature branch,
and the feature branch's base is `master`. It isn't "rebase", which moves commits onto a newer version.

**Why we changed (the hook):** the checks ran on every pull request, and again after every merge. In December the
private repos used about 2,960 minutes of GitHub's machines, and the month's free allowance ran out on the 28th, in the
middle of the first release of a new site. Agents ship so many pull requests that the checks became the bill.

**What each step runs:**

| | Claude's review | Checks on GitHub or CircleCI |
|---|---|---|
| Task pull request, into the feature branch | yes | no: the cook and the taster ran them on the PC |
| Feature pull request, into `master` | yes | yes, all of them |
| A release | | only when Mike says so |

**Moments worth showing:**
- Fewer checks doesn't have to mean fewer pull requests. The first version did both: tasks stayed on the PC and an order
  was one pull request. Mike turned that down: he wants every task reviewed on its own, and the "1,000 PRs a month" count
  stays real.
- The session built that first version from "one pull request per order", taken too literally. Mike asked "can you
  confirm this?", and the answer was no. Reading back what you think you agreed on is the cheapest check there is.
- A guard stopped a mistake nobody had seen: the blast-radius rules let a kitchen push only `kitchen/*` branches, so
  the first version would have been refused at its first push. The trial in an empty test repo had passed, because the
  guard wasn't on there.
- Tasks that each pass can still break each other. So the taster checks the whole feature branch once before the last
  pull request.
- Two tasks that change the same line: the second one conflicts, and a cook brings the feature branch into the task's
  branch and keeps both changes.
- CircleCI starts on every push, also without a pull request, and each merged task is a push to the feature branch. So
  it needs its own setting: only build branches that have a pull request, and never task branches.

**The angle:** nothing here is new to a developer on a team, and that is the point. Agents work better in the workflow
teams already have than in one invented for them.

**Before filming:** wait for the first real order that ran this way, then show its pull requests on GitHub and compare its
minutes with an order from before. Say minutes, not the account's bill.

**Where the facts are:** `monkeystack/plugins/kitchen/README.md` ("One order, one pull request") and `agents/chef.md`;
monkeystack PR #110 (the first version) and the one after it; roadmap K12; the minutes per repo in Mike's private notes.

## Open for Mike

- Which track for each: a video he records over the screen (longform-presentation), or the AI voice-over explainer
  (ai-engineering).
- One video or two. The kitchen runs on the harness, so the harness video can end where the kitchen video starts.
- Ideas 3 to 5 can stand alone or be one series: the feature map, blast radius, then the ontology that ties them.
  Idea 6 (tests) follows the feature map: its areas name the browser tests. Idea 7 (MCP) can close idea 5 or stand
  alone as "when to use MCP, and when not". Idea 8 (checks) follows blast radius: the same move, from a
  sentence to a rule that fails, for code instead of actions.
  Idea 9 (types find bugs) fits after the kitchen (2) or before checks (8): the strict type check is one of those
  checks, and the bugs it found are the payoff.
  Idea 10 (the scorecard) closes the series: after all of that, does it work?
  Idea 11 (feature and task branches) follows the kitchen (2): it is how the same crew works since 2026-12-28.
