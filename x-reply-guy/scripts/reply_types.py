"""reply_types.py: the shapes the reply-guy scripts build themselves (order D1-8, ticket T8, 2026-12-21).

Types only: importing this module runs nothing but definitions. scrape_feed.py, auto_reply_scan.py and
generate_reply_images.py import it; each is run as a script from this folder, so this folder is first on sys.path.

A queue entry (data/replies_to_post.json, data/auto_reply_pending.json) and a style in example-images/library.json are
parsed JSON, so the scripts keep them as dict[str, Any]. A Playwright page or locator is Any in the scripts: the type
checker's environment has no Playwright.
"""
from typing import NotRequired, TypedDict


class FeedPost(TypedDict):
    """One post scrape_feed.py collected; the top ones go to data/feed.json, following_feed.json, foryou_feed.json."""
    text: str
    author: str               # the User-Name block's text: name, handle and age, one per line
    timestamp: str | None     # the <time> element's datetime attribute ("" when the post had no <time>)
    minutes_ago: int
    likes: int
    replies: int
    reposts: int
    engagement: int           # likes + 2 x replies + 3 x reposts
    url: str


class Candidate(TypedDict):
    """One top-of-feed tweet auto_reply_scan.py read; the qualifying ones go to data/auto_reply_candidates.json."""
    author: str
    tweet_url: str
    tweet_text: str
    source: str               # the feed it came from ("Reply Guy list")
    age_seconds: int
    timestamp: str


class GenItem(TypedDict):
    """One item of the list generate_reply_images.py hands gen_batch.py (data/reply-images/_batch-items.json)."""
    image_id: str
    slug: str
    prompt: str
    ref: NotRequired[str]     # the style's exemplar image, when the style is in library.json
