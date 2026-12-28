"""pr_stats.py: the pull request numbers for this repo (Mike, 2026-12-10; roadmap K22, the counts K16 asks for).

Per month: pull requests opened, merged, and closed without merging. Next to them, what the second reviewer did
(claude[bot], run by .github/workflows/claude-code-review.yml): on how many PRs it gave a verdict, how many it
approved on its first verdict, how many it asked to change, and on how many of those a fix was pushed after its
request. That last number says whether the second review earns its cost: it found something the session's own
review had missed. These numbers are a record of what happened, not a target.

A verdict is a claude[bot] review that approves or requests changes or, when GitHub refused the review, its comment
that starts "Claude review: approved" or "Claude review: changes requested". The bot's side is counted in the month
the PR was opened. Months are UTC.

Usage:
  python scripts/pr_stats.py                      this repo
  python scripts/pr_stats.py --repo OWNER/NAME    another repo
  python scripts/pr_stats.py --json               the same numbers as JSON
Needs the GitHub CLI (gh), logged in. The flow the numbers come from: playbooks/pull-requests.md.
Tests: python -m pytest -p no:cacheprovider scripts/test_pr_stats.py
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, TypedDict

REPO = Path(__file__).resolve().parent.parent
BOT_LOGINS = {"claude", "claude[bot]"}  # GitHub's GraphQL API names the app "claude", its REST API "claude[bot]"
FIELDS = "number,state,createdAt,mergedAt,closedAt,reviews,comments"  # commits: see fetch()
COLUMNS = ("opened", "merged", "closed", "reviewed", "first_pass", "changes", "fixed")
VERDICT_STATES = {"APPROVED": "approved", "CHANGES_REQUESTED": "changes"}
VERDICT_COMMENTS = (("Claude review: approved", "approved"), ("Claude review: changes requested", "changes"))

# Types: a pull request, a review, a comment and a commit are gh's parsed JSON, so they are dict[str, Any].


class PrFacts(TypedDict):
    """What pr_facts reads off one pull request."""
    number: int
    opened: str | None      # the month it opened, YYYY-MM in UTC (None only for a PR with no createdAt)
    merged: str | None      # the month it merged, None when it didn't
    closed: str | None      # the month it was closed without merging, None otherwise
    open: bool
    verdicts: int
    first_pass: bool
    changes: bool
    fixed: bool


class Summary(TypedDict):
    """summarize's numbers, which render prints and --json dumps."""
    months: dict[str | None, dict[str, int]]   # opened month -> one count per COLUMNS name
    total: dict[str, int]                      # one count per COLUMNS name
    open_now: list[int]
    merged_without_verdict: list[int]


def when(ts: str | None) -> datetime | None:
    """GitHub's timestamps carry Z or an offset (a commit keeps its author's, e.g. -05:00): compare them as times."""
    return datetime.fromisoformat(ts.replace("Z", "+00:00")) if ts else None


def month(ts: str | None) -> str | None:
    t = when(ts)
    return t.astimezone(timezone.utc).strftime("%Y-%m") if t else None


def is_bot(item: dict[str, Any]) -> bool:
    return (item.get("author") or {}).get("login") in BOT_LOGINS


def review_verdicts(reviews: list[dict[str, Any]]) -> list[tuple[datetime, str]]:
    """The bot's reviews that are a verdict, in the order they come."""
    out = []
    for r in reviews:
        kind = VERDICT_STATES.get(r.get("state", ""))
        if kind and is_bot(r) and r.get("submittedAt"):
            out.append((when(r["submittedAt"]), kind))
    return out


def comment_verdicts(comments: list[dict[str, Any]]) -> list[tuple[datetime, str]]:
    """The bot's comments that start as a verdict does, in the order they come."""
    out = []
    for c in comments:
        body = (c.get("body") or "").lstrip()
        for start, kind in VERDICT_COMMENTS:
            if is_bot(c) and body.startswith(start) and c.get("createdAt"):
                out.append((when(c["createdAt"]), kind))
    return out


def verdicts(pr: dict[str, Any]) -> list[tuple[datetime, str]]:
    """The second reviewer's verdicts on one PR, oldest first: (time, "approved" or "changes"). Its inline comments
    arrive as reviews in the COMMENTED state: those are findings, not verdicts."""
    return sorted(review_verdicts(pr.get("reviews") or []) + comment_verdicts(pr.get("comments") or []))


def pr_facts(pr: dict[str, Any]) -> PrFacts:
    v = verdicts(pr)
    first_request = next((t for t, kind in v if kind == "changes"), None)
    fixed = first_request is not None and any(
        (at := when(c.get("committedDate"))) and at > first_request for c in pr.get("commits") or [])
    return {
        "number": pr["number"],
        "opened": month(pr.get("createdAt")),
        "merged": month(pr.get("mergedAt")),
        "closed": month(pr.get("closedAt")) if pr.get("state") == "CLOSED" else None,  # closed without merging
        "open": pr.get("state") == "OPEN",
        "verdicts": len(v),
        "first_pass": bool(v) and v[0][1] == "approved",
        "changes": first_request is not None,
        "fixed": fixed,
    }


def count_by_month(facts: list[PrFacts]) -> dict[str | None, dict[str, int]]:
    """One count per COLUMNS name for each month in which a PR was opened, merged or closed."""
    months: dict[str | None, dict[str, int]] = defaultdict(lambda: dict.fromkeys(COLUMNS, 0))
    for f in facts:
        months[f["opened"]]["opened"] += 1
        if f["merged"]:
            months[f["merged"]]["merged"] += 1
        if f["closed"]:
            months[f["closed"]]["closed"] += 1
        if f["verdicts"]:
            row = months[f["opened"]]
            row["reviewed"] += 1
            row["first_pass"] += f["first_pass"]
            row["changes"] += f["changes"]
            row["fixed"] += f["fixed"]
    return months


def summarize(prs: list[dict[str, Any]]) -> Summary:
    facts = [pr_facts(p) for p in prs]
    months = count_by_month(facts)
    return {
        "months": dict(sorted(months.items())),
        "total": {k: sum(m[k] for m in months.values()) for k in COLUMNS},
        "open_now": sorted(f["number"] for f in facts if f["open"]),
        "merged_without_verdict": sorted(f["number"] for f in facts if f["merged"] and not f["verdicts"]),
    }


def render(s: Summary, repo: str) -> str:
    def row(label: str | None, r: dict[str, int]) -> str:
        return (f"{label:<8} {r['opened']:>6} {r['merged']:>6} {r['closed']:>6} | {r['reviewed']:>8} "
                f"{r['first_pass']:>9} {r['changes']:>7} {r['fixed']:>5}")

    def numbers(ns: list[int]) -> str:
        return ", ".join(f"#{n}" for n in ns) or "none"

    lines = [f"Pull requests in {repo} (months in UTC)", "",
             f"{'month':<8} {'opened':>6} {'merged':>6} {'closed':>6} | {'reviewed':>8} {'1st-pass':>9} "
             f"{'changes':>7} {'fixed':>5}"]
    lines += [row(m, r) for m, r in s["months"].items()]
    lines += [row("total", s["total"]), "",
              "closed = closed without merging. Right of the bar: claude[bot], by the month the PR opened.",
              "reviewed = PRs it gave a verdict on; 1st-pass = approved on its first verdict; changes = it asked for",
              "changes at least once; fixed = a commit came after its first request (it caught something).",
              f"Open now: {numbers(s['open_now'])}. Merged with no bot verdict: "
              f"{numbers(s['merged_without_verdict'])}."]
    return "\n".join(lines)


def gh(*args: str) -> str:
    exe = shutil.which("gh") or r"C:\Program Files\GitHub CLI\gh.exe"
    if not Path(exe).is_file():
        sys.exit("pr_stats: the GitHub CLI (gh) is not installed: winget install --id GitHub.cli")
    r = subprocess.run([exe, *args], cwd=REPO, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        sys.exit(f"pr_stats: gh {' '.join(args[:2])} failed: {(r.stderr or r.stdout).strip()}")
    return r.stdout


def fetch(repo: str) -> list[dict[str, Any]]:
    """Every PR of the repo. Commit times are fetched only for the PRs the bot asked to change, the only ones that
    need them: asking for every PR's commits in the list query breaks GitHub's limit of 500,000 nodes per query."""
    prs = json.loads(gh("pr", "list", "--repo", repo, "--state", "all", "--limit", "1000", "--json", FIELDS))
    for p in prs:
        if any(kind == "changes" for _, kind in verdicts(p)):
            p["commits"] = json.loads(gh("pr", "view", str(p["number"]), "--repo", repo, "--json", "commits"))["commits"]
    return prs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Pull request numbers per month (playbooks/pull-requests.md).")
    ap.add_argument("--repo", help="OWNER/NAME (default: this repo)")
    ap.add_argument("--json", action="store_true", help="print the numbers as JSON")
    a = ap.parse_args(argv)
    repo = a.repo or gh("repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner").strip()
    s = summarize(fetch(repo))
    print(json.dumps({"repo": repo, **s}, indent=2) if a.json else render(s, repo))
    return 0


if __name__ == "__main__":
    sys.exit(main())
