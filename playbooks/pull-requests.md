# Playbook: pull requests (how every change reaches master)

_Mike, 2026-12-10 (roadmap K22). Every change to code, agents, skills, checks or docs reaches master through a pull
request, and the Claude session does all of it: it reviews its own change first, opens the PR, answers the second
reviewer and merges. Mike never has to create or merge one. He wants the numbers ("I shipped N PRs"):
`python scripts/pr_stats.py`._

## Always
- **The session's own review comes first,** before the PR exists. It is the main review (roadmap K11). The second
  review on the PR, by `claude[bot]`, is an extra pair of eyes, not a replacement.
- **Never commit a change on master, and never merge into master locally.** master moves only by fast-forwarding to
  GitHub's (`git merge --ff-only origin/master`).
- **The one exception is pipeline output:** queue data after a posting run, run records, a batch's own files. Commit
  it on master and push it at once: `git pull --rebase origin master`, then `git push origin master`. Anything that
  changes how something works goes through a PR.
- **Don't merge a change that a running pipeline loads by path** while it runs: check the run queue
  (`video-creation/skills/run-queue/state/queue.json`) and that no posting, pipeline or image script is running.
- `gh` is the GitHub CLI (`C:\Program Files\GitHub CLI\gh.exe`, installed 2026-12-10, logged in as CodeMonkey-Mike).
  A session started before the install has no `gh` on its PATH: use the full path.

## The flow
1. **Branch.** `git fetch origin`, then work in a worktree on a new branch from GitHub's master:
   `git worktree add .claude/worktrees/<name> -b <name> origin/master`. Commit there; the pre-commit hook runs the
   checks.
2. **Review it yourself** and fix what you find: read the whole diff, and run `python scripts/check.py` (every test
   file and the repo-wide checks, in parallel, about 2 minutes; `--quick` leaves out the slow ones, `--only <text>`
   runs a few).
3. **Open the PR.** `git push -u origin <name>`, then
   `gh pr create --base master --title "<what changed>" --body-file <file>`. The body says what changed, why (Mike's
   words or the roadmap item) and which checks ran, and ends with
   `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.
4. **Wait for the second review.** It starts by itself (`.github/workflows/claude-code-review.yml`) and takes a few
   minutes: `gh pr checks <n> --watch`.
5. **Read the verdict:** `gh pr view <n> --json reviews` (the verdict is the last `claude` review: APPROVED or
   CHANGES_REQUESTED) and `gh api repos/CodeMonkey-Mike/social-media/pulls/<n>/comments` (its findings, each on its
   line).
   - **Approved:** merge (step 7).
   - **Changes requested:** take each finding in turn. A real one: fix it on the branch, commit and push; the push
     starts a fresh review. One you disagree with: reply in its thread with the reason,
     `gh api repos/CodeMonkey-Mike/social-media/pulls/<n>/comments/<id>/replies -f body="..."`. If a round was replies
     only, nothing was pushed, so start the review again by hand: `gh run rerun <run id>` (`gh pr checks <n>` shows
     the run).
6. **At most 3 rounds.** If the bot still asks for changes after its third verdict, stop and ask Mike.
7. **Merge:** `gh pr merge <n> --repo CodeMonkey-Mike/social-media --merge --author-email
   8772268+CodeMonkey-Mike@users.noreply.github.com` (a merge commit; GitHub deletes the branch). Always pass that
   address. A commit GitHub makes itself (a merge, an API commit) carries the account's primary email unless the
   account keeps it private, and this repo is public: PR #1's merge published Mike's personal address. Mike turned
   on "Keep my email addresses private" on 2026-12-10, and GitHub accepts the no-reply address only while that
   setting is on, so if it is ever turned off the merge fails ("Invalid email address") instead of leaking. Stop and
   tell Mike if it does. Then bring the main checkout up to date:
   `git -C C:\Users\mnede\Documents\Claude\social-media fetch origin`, confirm that no file the merge touches has
   local changes there (another session often works there), and run
   `git -C C:\Users\mnede\Documents\Claude\social-media merge --ff-only origin/master`. Remove the worktree and the
   local branch.

## Good to know
- **The kitchen** (roadmap K12, the claude-toolkit `kitchen` plugin, on here since 2026-12-10): for an order of
  several PRs, `claude --agent chef` plans the tickets, cooks build each in its own worktree and a taster checks
  each before this flow's PR. The repo's rules for it: `.claude/kitchen.md`; orders: `.claude/kitchen/orders/`;
  its ledger, `.claude/kitchen/ledger.md`, says what it needs from Mike.
- **A PR that changes the review workflow itself gets no bot review.** The action skips while its workflow file
  differs from master's copy (seen on PR #1), so a PR can never rewrite its own review. The session's review is the
  only one: say so in the PR, and merge on it.
- **What the bot flags:** only what would block a merge (a failure, a wrong result, lost data, a security hole, a
  clear break of a CLAUDE.md rule), at most 5 findings a round, worst first, and always a verdict at the end. Its
  instructions are in the workflow file. If GitHub refuses its review, it posts the verdict as a comment that starts
  `Claude review:`. It runs Opus at high effort (Mike, 2026-12-10; `--model` and `--effort` in the workflow).
- **The token:** the bot runs on Mike's Claude subscription (repo secret `CLAUDE_CODE_OAUTH_TOKEN`, made 2026-12-10;
  it lasts a year, so renew it before 2027-12-10): run `/install-github-app` again, or `claude setup-token` and
  `gh secret set CLAUDE_CODE_OAUTH_TOKEN --repo CodeMonkey-Mike/social-media`.
- **The numbers:** `python scripts/pr_stats.py` prints, per month, PRs opened, merged and closed without merging, and
  what the bot did: how many it approved first time, asked to change, and got a fix for. `--json` for the same as
  data. A record of what happened, not a target.
