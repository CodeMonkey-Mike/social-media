"""fetch_sources.py: asks every source of the dashboard for its news, all of them at the same time.

A source that fails costs its own rows only: its error comes back beside its empty list.
"""
import json
import re
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

from feed_reader import parse_feed, parse_rss_items
from feed_window import creator_videos, recent_items
from js_compat import JS_TRIM
from news_clips import clips_in_window, crypto_only, listed_upload
from outside_text import http_text, ytdlp
from polymarket_odds import polymarket_events
from radar_types import Article, Clip, Json, PmEvent, Polymarket, Runner

# How deep to page each outlet's uploads tab. High-volume channels (Fox Business, CNBC) post 50+
# clips/day, so 5 days needs a few hundred entries.
NEWS_DEPTH = 400

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) " "Chrome/126.0 Safari/537.36")


def fetch_creator(c: Json, cutoff: float) -> Json:
    url = "https://www.youtube.com/feeds/videos.xml?channel_id=" + c["channel_id"]
    try:
        return {**c, "videos": creator_videos(parse_feed(http_text(url)), cutoff), "error": None}
    except Exception as e:
        return {**c, "videos": [], "error": str(e)}


def outlet_clips(o: Json, cutoff_day: str, run: Runner | None = None) -> list[Clip]:
    run = run or ytdlp
    out = run([
        "--no-update", "--flat-playlist",
        "--playlist-items", "1:" + str(NEWS_DEPTH),
        "--extractor-args", "youtubetab:approximate_date",
        "--print", "%(id)s\t%(upload_date)s\t%(title)s",
        "https://www.youtube.com/channel/" + o["channel_id"] + "/videos",
    ])
    uploads = [listed_upload(line, o["name"]) for line in re.split(r"\r?\n", out) if line]

    def upload_date(video_id: str) -> str:
        return run([
            "--no-update", "--skip-download", "--print", "%(upload_date)s",
            "https://www.youtube.com/watch?v=" + video_id,
        ]).strip(JS_TRIM)

    return clips_in_window(crypto_only(uploads), cutoff_day, upload_date)


def fetch_outlet(o: Json, cutoff_day: str) -> Json:
    try:
        return {**o, "clips": outlet_clips(o, cutoff_day), "error": None}
    except Exception as e:
        return {**o, "clips": [], "error": str(e).split("\n")[0][:200]}


def site_articles(s: Json, cutoff: float) -> list[Article]:
    """The site's articles inside the window, each with the site it came from."""
    xml = http_text(s["feed"], {"User-Agent": UA, "Accept": "application/rss+xml,application/xml,*/*"})
    return [{**a, "site": s["name"]} for a in recent_items(parse_rss_items(xml), cutoff)]


def fetch_site(s: Json, cutoff: float) -> Json:
    try:
        return {**s, "articles": site_articles(s, cutoff), "error": None}
    except Exception as e:
        return {**s, "articles": [], "error": str(e)}


def fetch_polymarket(pm_config: Json) -> Polymarket:
    seen: set[object] = set()
    events: list[PmEvent] = []
    errors: list[str] = []
    for q in pm_config["queries"]:
        try:
            text = http_text("https://gamma-api.polymarket.com/public-search?q=" + urllib.parse.quote(q, safe="-_.!~*'()"),
                             {"User-Agent": UA})
            events += polymarket_events(q, json.loads(text), pm_config["events_per_query"], seen)
        except Exception as e:
            errors.append(q + ": " + str(e))
    return {"events": events, "errors": errors}


def fetch_all(creators: list[Json], outlets: list[Json], sites: list[Json], pm_config: Json, cutoff: float,
              cutoff_day: str) -> tuple[list[Json], list[Json], list[Json], Polymarket]:
    """Every creator's, outlet's and site's result in the config's order, whatever finishes first, and Polymarket's."""
    workers = len(creators) + len(outlets) + len(sites) + 1
    with ThreadPoolExecutor(max_workers=workers) as pool:
        f_creators = [pool.submit(fetch_creator, c, cutoff) for c in creators]
        f_news = [pool.submit(fetch_outlet, o, cutoff_day) for o in outlets]
        f_sites = [pool.submit(fetch_site, s, cutoff) for s in sites]
        f_pm = pool.submit(fetch_polymarket, pm_config)
        creator_results = [f.result() for f in f_creators]
        news_results = [f.result() for f in f_news]
        site_results = [f.result() for f in f_sites]
        polymarket = f_pm.result()
    return creator_results, news_results, site_results, polymarket
