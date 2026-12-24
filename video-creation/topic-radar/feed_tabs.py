"""feed_tabs.py: builds the three tabs that list what the feeds had: creators, news clips and articles."""
from page_rows import esc, idea_block_for, video_row
from radar_types import Article, DatedClip, Json
from value_text import fmt_age, fmt_day_age, fmt_views


def creator_section(r: Json, now: int, days_s: str) -> str:
    """One creator's card, with a row for each upload."""
    channel_url = "https://www.youtube.com/channel/" + r["channel_id"] + "/videos"
    if r["error"]:
        body = '<div class="feed-error">Feed failed: ' + esc(r["error"]) + "</div>"
    elif not r["videos"]:
        body = '<div class="no-uploads">No uploads in the last ' + days_s + " days</div>"
    else:
        body = "\n".join(video_row(
            "https://www.youtube.com/watch?v=" + v["videoId"], v["thumb"], v["title"],
            fmt_age(v["published"], now) + (" &middot; " + fmt_views(v["views"]) + " views" if v["views"] else ""))
            for v in r["videos"])
    return (
        '<section class="creator">'
        + '<div class="creator-head">'
        + '<a class="creator-name" href="' + channel_url + '" target="_blank" rel="noopener">' + esc(r["name"]) + "</a>"
        + '<span class="badge">' + str(len(r["videos"])) + "</span>"
        + "</div>"
        + body
        + "</section>")


def creators_tab(creator_results: list[Json], now: int, days_s: str) -> str:
    return "\n".join(creator_section(r, now, days_s) for r in creator_results)


def failed_feeds(results: list[Json]) -> str:
    """A line for each outlet or site that couldn't be read."""
    return "\n".join(
        '<div class="feed-error">' + esc(r["name"]) + " failed: " + esc(r["error"]) + "</div>"
        for r in results if r["error"])


def news_tab(news_results: list[Json], news_clips: list[DatedClip], ideas: list[Json], rendered_ideas: set[int], today_day: str,
             days_s: str) -> str:
    """The outlets that failed, then every clip with its idea. rendered_ideas is shared with the articles tab."""
    outlet_errors = failed_feeds(news_results)
    news_rows = "\n".join(
        video_row("https://www.youtube.com/watch?v=" + v["videoId"],
                  "https://i.ytimg.com/vi/" + v["videoId"] + "/mqdefault.jpg", v["title"],
                  '<span class="outlet-pill">' + esc(v["outlet"]) + "</span> " + fmt_day_age(v["date"], today_day))
        + idea_block_for(ideas, "news", v["videoId"], rendered_ideas)
        for v in news_clips)
    return ('<section class="creator">'
            + outlet_errors
            + (news_rows if news_clips
               else '<div class="no-uploads">No crypto clips found in the last ' + days_s + " days</div>")
            + "</section>")


def articles_tab(site_results: list[Json], articles: list[Article], ideas: list[Json], rendered_ideas: set[int], now: int,
                 days_s: str) -> str:
    """The sites that failed, then every article with its idea. rendered_ideas is shared with the news tab."""
    site_errors = failed_feeds(site_results)
    article_rows = "\n".join(
        video_row(a["link"], a["thumb"], a["title"],
                  '<span class="outlet-pill">' + esc(a["site"]) + "</span> " + fmt_age(a["pubDate"], now))
        + idea_block_for(ideas, "articles", a["link"], rendered_ideas)
        for a in articles)
    return ('<section class="creator">'
            + site_errors
            + (article_rows if articles
               else '<div class="no-uploads">No articles found in the last ' + days_s + " days</div>")
            + "</section>")
