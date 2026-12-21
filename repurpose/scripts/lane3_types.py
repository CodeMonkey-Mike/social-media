"""lane3_types.py: the shapes Lane 3's queue writer and stage runner build (order D1-8, ticket T8, 2026-12-21).

Types only: importing this module runs nothing but definitions. queue_writer.py and lane3_batch.py import it. Both are
loaded with this folder on sys.path (lane3_batch.py runs as a script from here and puts it first; every importer of
queue_writer inserts repurpose/scripts first), so the import finds this file.

A lane3-plan.json, a queue file and batches.json are parsed JSON, so the scripts keep them and their rows as
dict[str, Any]. The queue entries below are the ones build_entries writes: each field as the queue file's own schema
has it (repurpose/SKILL.md), with None in every field a poster fills in later.
"""
from typing import TypedDict


class XTweetEntry(TypedDict):
    """A new x-tweets.json entry."""
    tweet: str
    hook: str
    status: str
    posted_at: str | None
    url: str | None
    views: int | None
    views_captured_at: str | None
    image_id: str
    image_path: str           # repo-relative: schedule-tweets/images/x/x-tweets-<id>-<slug>.png


class ThreadTweet(TypedDict):
    """One tweet of a new x-threads.json entry."""
    position: int             # 1-based
    text: str
    hook: str | None          # the first tweet's hook; None on every other tweet
    char_count: int
    posted_url: str | None
    views: int | None
    views_captured_at: str | None


class XThreadEntry(TypedDict):
    """A new x-threads.json entry."""
    id: str
    topic: str
    source_transcript: str
    variation_label: str
    created_at: str
    status: str
    posted_at: str | None
    thread_root_url: str | None
    tweets: list[ThreadTweet]


class XPollEntry(TypedDict):
    """A new x-polls.json entry."""
    id: str
    topic: str
    source_transcript: str
    tweet_text: str
    hook: str
    options: list[str]
    duration: str
    created_at: str
    status: str
    posted_at: str | None
    poll_url: str | None
    results: dict[str, int] | None      # option -> votes, once captured
    results_captured_at: str | None


class YtPostImage(TypedDict):
    """One slide of a new yt-posts.json entry."""
    seq: int                  # 1-based
    image_id: str
    image_path: str
    slide_text: str | None


class YtPostEntry(TypedDict):
    """A new yt-posts.json entry."""
    id: str
    topic: str
    source_transcript: str
    variation_label: str
    body_style: str
    cta_target: str
    created_at: str
    status: str
    posted_at: str | None
    post_url: str | None
    body: str
    engagement_question: str | None
    char_count: int
    images: list[YtPostImage]


class YtTextPollEntry(TypedDict):
    """A new yt-text-polls.json entry."""
    id: str
    topic: str
    source_post: str | None   # the yt-post it goes with, None for a standalone poll
    source_transcript: str
    question_text: str
    hook: str
    options: list[str]
    capture_results_after_days: int
    created_at: str
    status: str
    posted_at: str | None
    post_url: str | None
    results: dict[str, int] | None      # option -> votes, once captured
    results_captured_at: str | None


class IgSingleEntry(TypedDict):
    """A new ig-single-image.json entry."""
    id: str
    caption: str
    hook: str
    hashtags: list[str]
    hashtag_placement: str
    image_id: str
    image_path: str
    aspect_ratio: str
    status: str
    created_at: str
    posted_at: str | None
    post_url: str | None
    source_post: str | None


# Any of the six: build_entries maps each plan key (x_tweets, x_threads, ...) to a list of its own kind.
QueueEntry = XTweetEntry | XThreadEntry | XPollEntry | YtPostEntry | YtTextPollEntry | IgSingleEntry


class QueueTally(TypedDict):
    """append_to_queues' count for one queue file."""
    added: int
    skipped: int


class HeldLedger(TypedDict):
    """The HELD ledger lane3_batch.py's verify stage writes next to the plan (<batch>-lane3-held.json)."""
    batch: str
    written: str                    # ISO time, to the second
    blocked_images: list[str]       # the image_ids that did not verify, sorted
    problems: list[str]             # verify_images' problem lines
    held: dict[str, list[str]]      # x_tweets / ig_single / yt_posts -> the held entries' image_id or id
