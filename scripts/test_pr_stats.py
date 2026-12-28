"""Tests for pr_stats.py: the counting, from literal pull requests in the shape `gh pr list --json` returns.
No network: gh is never called. Run: python -m pytest -p no:cacheprovider scripts/test_pr_stats.py"""

import sys
from collections.abc import Iterable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pytest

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


# What the four tests above leave open in verdicts and summarize (Mike's order D3-2, before the two were split).
APPROVED, CHANGES = "Claude review: approved", "Claude review: changes requested"
NOON = "2026-12-14T12:00:00Z"


def comment(author: dict[str, str], body: str | None, at: str | None) -> dict[str, Any]:
    return {"author": author, "body": body, "createdAt": at}


def one_pr(reviews: Iterable[dict[str, Any]] = (), comments: Iterable[dict[str, Any]] = ()) -> dict[str, Any]:
    return pr(8, "OPEN", "2026-12-14T09:00:00Z", reviews=reviews, comments=comments)


def at(hour: int) -> datetime:
    return datetime(2026, 12, 14, hour, tzinfo=timezone.utc)


def test_verdicts_have_their_time_and_come_oldest_first():
    """Reviews and comments in one row. Two at the same time go by their word, whichever came first."""
    given = one_pr(
        [review(BOT, "CHANGES_REQUESTED", NOON), review({"login": "claude[bot]"}, "APPROVED", NOON),
         review(BOT, "CHANGES_REQUESTED", "2026-12-14T06:00:00-05:00")],
        [comment(BOT, f"{CHANGES} at 1a2b3c4d.", "2026-12-14T13:00:00Z"), comment(BOT, APPROVED, "2026-12-14T10:00:00Z")])
    assert pr_stats.verdicts(given) == [
        (at(10), "approved"), (at(11), "changes"), (at(12), "approved"), (at(12), "changes"), (at(13), "changes")]


@pytest.mark.parametrize("no_verdict", [
    review(BOT, "COMMENTED", NOON), review(BOT, "DISMISSED", NOON), {"author": BOT, "submittedAt": NOON},
    review(MIKE, "APPROVED", NOON), {"author": None, "state": "APPROVED", "submittedAt": NOON},
    {"author": BOT, "state": "APPROVED", "submittedAt": None}, {"author": BOT, "state": "CHANGES_REQUESTED"}])
def test_a_review_that_is_no_verdict(no_verdict: dict[str, Any]):
    assert pr_stats.verdicts(one_pr(reviews=[no_verdict])) == []


@pytest.mark.parametrize("no_verdict", [
    comment(BOT, "Two findings.", NOON), comment(BOT, f"Before: {APPROVED}", NOON), comment(BOT, APPROVED.lower(), NOON),
    comment(BOT, None, NOON), comment(MIKE, APPROVED, NOON), comment(BOT, CHANGES, None), {"author": BOT, "body": APPROVED}])
def test_a_comment_that_is_no_verdict(no_verdict: dict[str, Any]):
    assert pr_stats.verdicts(one_pr(comments=[no_verdict])) == []


@pytest.mark.parametrize(("start", "kind"), [(APPROVED, "approved"), (CHANGES, "changes")])
def test_a_verdict_comment_may_start_with_white_space(start: str, kind: str):
    assert pr_stats.verdicts(one_pr(comments=[comment(BOT, f"\n \t{start} at 1a2b3c4d.", NOON)])) == [(at(12), kind)]


def test_a_pull_request_without_reviews_or_comments():
    assert pr_stats.verdicts({"number": 8}) == []
    assert pr_stats.verdicts({"number": 8, "reviews": None, "comments": None}) == []


def test_a_summary_of_three_months_given_newest_first():
    s = pr_stats.summarize([
        pr(30, "OPEN", "2026-12-02T09:00:00Z"),
        pr(31, "MERGED", "2026-12-03T09:00:00Z", merged="2026-12-04T09:00:00Z", closed="2026-12-04T09:00:00Z"),
        # opened in October, each with its end in a later month: approved and merged, merged unseen, closed unseen
        pr(11, "MERGED", "2026-10-22T09:00:00Z", merged="2026-11-02T09:00:00Z", closed="2026-11-02T09:00:00Z",
           reviews=[review(BOT, "APPROVED", "2026-11-01T09:00:00Z")]),
        pr(9, "MERGED", "2026-10-20T09:00:00Z", merged="2026-11-01T09:00:00Z", closed="2026-11-01T09:00:00Z"),
        pr(10, "CLOSED", "2026-10-21T09:00:00Z", closed="2026-12-01T09:00:00Z"),
        # asked to change and fixed, still open
        pr(12, "OPEN", "2026-10-05T09:00:00Z", reviews=[review(BOT, "CHANGES_REQUESTED", "2026-11-06T09:00:00Z")],
           commits=[commit("2026-11-07T09:00:00Z")])])
    none = {"opened": 0, "merged": 0, "closed": 0, "reviewed": 0, "first_pass": 0, "changes": 0, "fixed": 0}
    assert [*s["months"].items()] == [
        ("2026-10", {**none, "opened": 4, "reviewed": 2, "first_pass": 1, "changes": 1, "fixed": 1}),
        ("2026-11", {**none, "merged": 2}),
        ("2026-12", {**none, "opened": 2, "merged": 1, "closed": 1})]
    assert s["total"] == {"opened": 6, "merged": 3, "closed": 1, "reviewed": 2, "first_pass": 1, "changes": 1, "fixed": 1}
    assert (s["open_now"], s["merged_without_verdict"]) == ([12, 30], [9, 31])
    assert [*s] == ["months", "total", "open_now", "merged_without_verdict"]        # the order --json prints them in


def test_a_summary_of_no_pull_requests():
    s = pr_stats.summarize([])
    assert (s["months"], s["open_now"], s["merged_without_verdict"]) == ({}, [], [])
    assert [*s["total"].items()] == [("opened", 0), ("merged", 0), ("closed", 0), ("reviewed", 0), ("first_pass", 0),
                                     ("changes", 0), ("fixed", 0)]
