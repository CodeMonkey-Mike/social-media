# social-media kitchen

_The repo's rules for the kitchen plugin's chef, cook and taster (claude-toolkit `plugins/kitchen`, roadmap K12;
switched on here 2026-12-10 for the pilot). Each agent reads this file before it starts._

## The repo

- **Default branch:** master
- **Main checkout:** `C:\Users\mnede\Documents\Claude\social-media`. Other sessions work here, and its uncommitted
  queue data and media are theirs. The chef never edits, commits, stashes or switches branches in it; it only fetches
  and fast-forwards after a merge (see Merge).
- **Read first:** `playbooks/pull-requests.md`, the PR flow every change here follows.
- **Worktree setup:** one step. A worktree has no `.venv-check`, the bare environment the type checker reads
  libraries from (`pyrightconfig.json`), so basedpyright counts differently until it exists. Before counting type
  errors, the cook and the taster build it the way `scripts/check.py`'s `ensure_types_venv` does:
  `python -m venv --without-pip .venv-check`. Beyond that, the checks need only Python and the claude-toolkit repo,
  which a worktree under `.claude/worktrees/` finds by walking up to the main checkout's parent folder
  (`scripts/sibling_repos.py`).

## The ledger

- **Folder:** `.claude/kitchen` in the main checkout. The ledger files are git-ignored; the orders in
  `.claude/kitchen/orders/` are tracked.
- **Command** (the chef's `LEDGER`): `python C:/Users/mnede/Documents/Claude/claude-toolkit/plugins/kitchen/scripts/ledger.py`
  with the folder `.claude/kitchen`, run from the main checkout.

## The crew

- **Cooks at once:** 2

## Proof

- **Check command:** `python scripts/check.py --quick`: every test file and the repo-wide checks, about 40 s. The
  full run, without `--quick`, takes about 2 minutes. `--only <text>` runs a few.
- **Commit hook:** `.githooks/pre-commit` runs file placement and the harness limits. It is on in every worktree of
  this clone (`core.hooksPath` is set once per clone).
- **How a change here is proved:**
  - **A new or changed test:** it passes, and the taster shows it red once by breaking the code it tests in its own
    worktree, then restoring it.
  - **A change to a script:** its own test, or a run on a stand-in in a temp folder. Never a run on real queue data,
    real media or a real project folder.

## Git and pull requests

- **Push:** `git -c http.version=HTTP/1.1 push -u origin <branch>`. Plain `git push` stalls here.
- **Commit trailer:** `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
- **gh:** `"C:\Program Files\GitHub CLI\gh.exe"`. An agent's shell often has no `gh` on its PATH (the pilot's didn't).
- **Open a PR:** `gh pr create --repo CodeMonkey-Mike/social-media --base master --title "..." --body-file -`, with
  the body on stdin (a heredoc), so no file is written: the chef has no Write tool. The body's last line is
  `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.
- **Reviews:** `claude[bot]` reviews every PR by itself, in about 3 to 10 minutes. Read the verdict with
  `gh pr view <n> --repo CodeMonkey-Mike/social-media --json reviews --jq '.reviews[-1] | "\(.state) \(.body)"' 2>/dev/null`;
  its last review is APPROVED or CHANGES_REQUESTED. Keep gh's stderr out of the answer: it carries hints (kitchen 0.1.4).
- **Findings:** `gh api repos/CodeMonkey-Mike/social-media/pulls/<n>/comments`
- **Reply in a thread:** `gh api repos/CodeMonkey-Mike/social-media/pulls/<n>/comments/<id>/replies -f body="..."`
- **Start a review again** after a round of replies only: `gh run rerun <run id>` (`gh pr checks <n>` shows the run).

## Merge

- **Who decides:** `claude[bot]`'s approval is enough for kitchen PRs (Mike, 2026-12-10).
- **Before merging:** both must hold.
  - `python video-creation/skills/run-queue/run_queue.py status` shows the queue empty.
  - No posting, pipeline or image script is running. In PowerShell this prints 0:
    `(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'post_|reply|run\.py|chatgpt|image' }).Count`

  If either doesn't hold, wait and check again; never merge over a running pipeline.
- **Merge:** `gh pr merge <n> --repo CodeMonkey-Mike/social-media --merge --author-email 8772268+CodeMonkey-Mike@users.noreply.github.com`.
  Always that address. If GitHub refuses it, stop and put it on the Waiting line.
- **After merging:**
  1. `git -C C:/Users/mnede/Documents/Claude/social-media branch --show-current` must print `master`. If it prints
     anything else, someone is working on that branch: don't fast-forward (it would drag their branch along).
     Record it with `decision` and skip steps 2 to 4.
  2. `git -C C:/Users/mnede/Documents/Claude/social-media fetch origin`.
  3. Check that no file the PR touched has local changes there: `git -C <main> status --short -- <files>` prints
     nothing.
  4. `git -C C:/Users/mnede/Documents/Claude/social-media merge --ff-only origin/master`.

  If step 3 finds local changes, or the fast-forward is refused, leave the main checkout alone and record it with
  `decision`.

## Blast radius: nobody in the kitchen does these

The blast-radius plugin enforces part of this list (`.claude/blast-radius.json`). A refusal is never worked around:
the ticket is set `blocked`. An `ask` rule means refused in the kitchen, so a ticket whose Scope edits one of those
files can't run here any more.

- **Git:** push to master, force-push, `--no-verify`, `git stash`, `git reset --hard`, `git clean`, or delete a branch
  that isn't the kitchen's own.
- **Pipelines and spending:** run a posting script, the video pipeline (`run.py`), a render, image generation,
  Higgsfield, or anything else that spends credits or talks to a social platform.
- **Pipeline data:** touch `schedule-tweets/data/*.json`, `batches.json`, any media file, or a project or batch
  folder's files.
- **Checks:** edit a lint, threshold or eval file to make something pass, unless the ticket's Scope names it. Never,
  whatever the Scope says: edit a file that defines the checks or the blast-radius rules, the ones rule `check-files`
  lists in `.claude/blast-radius.json` (among them `scripts/check.py`, the other `scripts/check-*.py`,
  `scripts/persona-lint.py`, the commit hook, the two baselines and `.claude/settings.json`). This is roadmap S2,
  "report, don't loosen".
  - **One exception, order D1-8 only** (Mike, 2026-12-21: "Yes, you can add an exception to that rule for this
    order only."). Tickets T10 and T16 of `.claude/kitchen/orders/d1-types-run-8.md` may edit the six files that
    rule `check-files` lists under `except`: `scripts/check-lane2-build.py`, `scripts/persona-lint.py`,
    `scripts/check-fable-fallback.py`, `pyrightconfig.json`, `ruff.toml` and `.claude/code-limits-baseline.json`.
    They may only tighten a check (fix the errors for real, add search paths, drop stale ignores, lower baseline
    entries to the real size), never loosen one; the taster proves it. `scripts/check.py`, the workflows, the hooks,
    the type baseline and `.claude/blast-radius.json` stay locked. No other order or ticket gets this. The session
    takes this exception out when D1-8 ends, with the `except` list.
- **D:** write anything to it (Mike, 2026-11-08).
