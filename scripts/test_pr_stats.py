"""Tests for pr_stats.py: the counting, from literal pull requests in the shape `gh pr list --json` returns.
No network: gh is never called. Run: python -m pytest -p no:cacheprovider scripts/test_pr_stats.py"""

import sys
from collections.abc import Iterable
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pr_stats  # noqa: E402

BOT = {"login": "claude"}
MIKE = {"login": "CodeMonkey-Mike"}


# A pull request as `gh pr list --json` returns it: parsed JSON, which pr_stats reads as dict[str, Any].
def pr(number: int, state: str, created: str, merged: str | None = None, closed: str | None = None, reviews: Iterable[dict[str, Any]] = (), comments: Iterable[dict[str, Any]] = (), commits: Iterable[dict[str, str]] = ()) -> dict[str, Any]:
    return {"number": number, "state": state, "createdAt": created, "mergedAt": merged, "closedAt": closed,
            "reviews": list(reviews), "comments": list(comments), "commits": list(commits)}


def review(author: dict[str, str], state: str, at: str):
    return {"author": author, "state": state, "submittedAt": at}


def commit(at: str):
    return {"committedDate": at}


PRS = [
    # 1: merged with no verdict (the PR that adds the review workflow is never reviewed)
    pr(1, "MERGED", "2026-12-10T19:36:00Z", merged="2026-12-10T19:39:23Z", closed="2026-12-10T19:39:23Z"),
    # 2: approved on the first verdict; the bot's inline-comment review (COMMENTED) and Mike's own are not verdicts
    pr(2, "MERGED", "2026-12-10T20:00:00Z", merged="2026-12-10T20:30:00Z", closed="2026-12-10T20:30:00Z",
       reviews=[review(BOT, "COMMENTED", "2026-12-10T20:05:00Z"), review(MIKE, "CHANGES_REQUESTED", "2026-12-10T20:06:00Z"),
                review(BOT, "APPROVED", "2026-12-10T20:10:00Z")]),
    # 3: changes requested at 10:00Z, fix committed at 09:30-05:00 (= 14:30Z, AFTER the request), then approved
    pr(3, "MERGED", "2026-12-11T09:00:00Z", merged="2026-12-11T15:00:00Z", closed="2026-12-11T15:00:00Z",
       reviews=[review(BOT, "CHANGES_REQUESTED", "2026-12-11T10:00:00Z"), review(BOT, "APPROVED", "2026-12-11T14:45:00Z")],
       commits=[commit("2026-12-11T03:50:00-05:00"), commit("2026-12-11T09:30:00-05:00")]),
    # 4: changes requested, answered in the thread only (no later commit), approved on a re-run
    pr(4, "MERGED", "2026-12-12T09:00:00Z", merged="2026-12-12T12:00:00Z", closed="2026-12-12T12:00:00Z",
       reviews=[review(BOT, "CHANGES_REQUESTED", "2026-12-12T10:00:00Z"), review(BOT, "APPROVED", "2026-12-12T11:00:00Z")],
       commits=[commit("2026-12-12T08:55:00Z")]),
    # 5: GitHub refused the review, so the verdict came as a comment (the workflow's fallback)
    pr(5, "OPEN", "2026-12-13T09:00:00Z",
       comments=[{"author": BOT, "body": "Claude review: approved at 1a2b3c4d. Checked the diff.",
                  "createdAt": "2026-12-13T09:10:00Z"},
                 {"author": MIKE, "body": "Claude review: changes requested (quoted by a person)",
                  "createdAt": "2026-12-13T09:11:00Z"}]),
    # 6: closed without merging, in a later month than it opened
    pr(6, "CLOSED", "2026-11-30T23:30:00Z", closed="2026-12-01T01:00:00Z"),
    # 7: opened late in November (UTC), merged in December
    pr(7, "MERGED", "2026-11-30T23:50:00Z", merged="2026-12-01T00:10:00Z", closed="2026-12-01T00:10:00Z",
       reviews=[review(BOT, "APPROVED", "2026-12-01T00:05:00Z")]),
]


def test_verdicts_only_count_the_bot_approving_or_requesting_changes():
    assert [k for _, k in pr_stats.verdicts(PRS[1])] == ["approved"]
    assert [k for _, k in pr_stats.verdicts(PRS[4])] == ["approved"]
    assert pr_stats.verdicts(PRS[0]) == []


def test_a_fix_is_a_commit_after_the_first_request_even_across_time_zones():
    assert pr_stats.pr_facts(PRS[2])["fixed"] is True
    assert pr_stats.pr_facts(PRS[3])["fixed"] is False
    assert pr_stats.pr_facts(PRS[3])["changes"] is True


def test_summary_per_month_and_total():
    s = pr_stats.summarize(PRS)
    assert s["months"] == {
        "2026-11": {"opened": 2, "merged": 0, "closed": 0, "reviewed": 1, "first_pass": 1, "changes": 0, "fixed": 0},
        "2026-12": {"opened": 5, "merged": 5, "closed": 1, "reviewed": 4, "first_pass": 2, "changes": 2, "fixed": 1},
    }
    assert s["total"] == {"opened": 7, "merged": 5, "closed": 1, "reviewed": 5, "first_pass": 3, "changes": 2,
                          "fixed": 1}
    assert s["open_now"] == [5]
    assert s["merged_without_verdict"] == [1]


def test_render_names_the_repo_and_the_totals():
    text = pr_stats.render(pr_stats.summarize(PRS), "owner/repo")
    assert text.splitlines()[0] == "Pull requests in owner/repo (months in UTC)"
    assert "total         7      5      1 |        5         3       2     1" in text
    assert "Open now: #5. Merged with no bot verdict: #1." in text
