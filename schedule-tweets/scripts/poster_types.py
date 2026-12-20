"""poster_types.py: the types the posting scripts in this folder share (order D1-7, 2026-12-20).

Types only: nothing here runs. A poster imports it for real, never under TYPE_CHECKING, the way
video-creation/longform-edited/graph/graph_types.py is imported, so this module imports nothing from the posters.
"""
from typing import TypedDict


class Channel(TypedDict):
    """post_yt_community.py's CHANNELS table: one YouTube channel's queue, Chrome profile, debug port and handle."""
    queue: str              # the queue file in data/
    profile: str            # the Chrome profile folder's name
    port: int               # Chrome's remote debugging port
    handle: str             # the channel's @handle, without the @
    image_dirs: list[str]   # where its images are looked up by image_id
    platform: str           # the name on the POST OK/FAIL machine line


class Hit(TypedDict):
    """post_yt_short_api.py: an upload the pre-upload duplicate check found on the channel."""
    videoId: str
    url: str
    title: str | None         # None when the Data API row has no title
    publishedAt: str | None   # None when the source doesn't give it (the channel page)
    source: str               # which check found it: data-api, rss, channel-page/<tab>
