"""newest_first.py: puts what every outlet or every site had into one list, newest first."""
from js_compat import parsed_ms
from radar_types import Article, DatedClip, Json


def sorted_news(news_results: list[Json]) -> list[DatedClip]:
    clips = [v for r in news_results for v in r["clips"]]
    return sorted(clips, key=lambda v: v["date"], reverse=True)  # reverse keeps ties in order, as JS sort


def sorted_articles(site_results: list[Json]) -> list[Article]:
    arts: list[Article] = [a for r in site_results for a in r["articles"]]
    return sorted(arts, key=lambda a: -parsed_ms(a["pubDate"]))
