"""feed_window.py: keeps what of a feed was published inside the window."""
from js_compat import date_ms
from radar_types import RssItem, Video


def creator_videos(videos: list[Video], cutoff: float) -> list[Video]:
    """The feed's entries inside the window, newest first."""
    dated = [(date_ms(v["published"]), v) for v in videos]
    kept = [(ms, v) for ms, v in dated if ms is not None and ms >= cutoff]
    kept.sort(key=lambda p: -p[0])
    return [v for _, v in kept]


def recent_items(items: list[RssItem], cutoff: float) -> list[RssItem]:
    """The items inside the window that have a title and a link, in the feed's order."""
    out: list[RssItem] = []
    for a in items:
        ms = date_ms(a["pubDate"]) if a["pubDate"] else None
        if a["title"] and a["link"] and ms is not None and ms >= cutoff:
            out.append(a)
    return out
