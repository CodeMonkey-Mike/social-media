#!/usr/bin/env python
"""
Topic Radar dashboard builder. Python port of build-dashboard.js (2026-11-23, Mike's Python-only rule).

Tab 1 "Creator Watch List": each watchlist creator's uploads from the last N days, via YouTube RSS
(creators.json).
Tab 2 "News Clips": crypto-keyword-matched uploads from the Lane 2 business news outlets (outlets.json),
via yt-dlp flat-playlist (RSS only holds 15 entries, hours of output for these channels, so we page
deeper instead).
Tab 3 "Crypto Sites": recent articles from crypto news sites (sites.json) via their RSS feeds.
Tab 4 "Policy Radar": Polymarket odds (polymarket.json) + the X posts fetch-x-policy.py last cached.
video-ideas.json pins suggested video titles under matching rows (news rows match by videoId, article
rows by link URL) so curation survives rebuilds.
Output is a fully static dashboard.html next to this script; no server.

    python video-creation/topic-radar/build_dashboard.py [--days 5]

Companion docs (same folder): CLAUDE.md = how to operate/refresh this tool; PLAYBOOK.md = the
topic-finding doctrine it implements (Lanes 1-3).

This file runs one build. Each part of the work has a module beside it: fetch_sources.py asks the sources
(outside_text.py is what reaches outside), feed_reader.py, feed_window.py, news_clips.py and
polymarket_odds.py say what of an answer counts, radar_page.py builds the page out of feed_tabs.py and
policy_tab.py.

The page it writes is byte-for-byte what the JavaScript builder wrote for the same data (checked on
2026-11-23 before the JS file was deleted), so js_compat.py copies JavaScript's rounding and date
parsing on purpose.
"""
import io
import json
import math
import sys
import time
from pathlib import Path

from fetch_sources import fetch_all
from js_compat import js_str
from newest_first import sorted_articles
from radar_page import render
from radar_types import Config, Json, Polymarket
from value_text import day_str

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DIR = Path(__file__).resolve().parent


def read_json(name: str):
    return json.loads((DIR / name).read_text(encoding="utf-8"))


def load_config() -> Config:
    return {
        "creators": read_json("creators.json"),
        "outlets": read_json("outlets.json"),
        "sites": read_json("sites.json"),
        "ideas": read_json("video-ideas.json") if (DIR / "video-ideas.json").exists() else [],
        "pm_config": read_json("polymarket.json"),
        "x_accounts": read_json("x-accounts.json"),
        "x_policy": read_json("x-policy.json") if (DIR / "x-policy.json").exists() else None,
    }


def parse_days(argv: list[str]) -> float:
    """--days N, default 5 (a missing, zero or non-numeric value also gives 5, as the JS builder did)."""
    if "--days" in argv:
        i = argv.index("--days")
        try:
            n = float(argv[i + 1])
        except (IndexError, ValueError):
            return 5
        if not n or math.isnan(n):
            return 5
        return int(n) if n == int(n) else n
    return 5


def print_results(creator_results: list[Json], news_results: list[Json], site_results: list[Json], polymarket: Polymarket,
                  x_policy: Json | None) -> None:
    """One line for each source: what it had, or its error."""
    for r in creator_results:
        print(r["name"].ljust(18) + ("ERROR: " + r["error"] if r["error"] else str(len(r["videos"])) + " video(s)"))
    for r in news_results:
        print((r["name"] + " (news)").ljust(22) + ("ERROR: " + r["error"] if r["error"] else str(len(r["clips"])) + " crypto clip(s)"))
    for r in site_results:
        print((r["name"] + " (site)").ljust(22) + ("ERROR: " + r["error"] if r["error"] else str(len(r["articles"])) + " article(s)"))
    print("Polymarket".ljust(22) + str(len(polymarket["events"])) + " event(s)" + (" ERRORS: " + "; ".join(polymarket["errors"]) if polymarket["errors"] else ""))
    print("X policy cache".ljust(22)
          + ("fetched " + x_policy["fetched_at"] if x_policy else "none (run fetch-x-policy.py)"))


def main() -> None:
    days = parse_days(sys.argv)
    cfg = load_config()
    now = time.time_ns() // 1_000_000
    cutoff = now - days * 864e5
    cutoff_day = day_str(cutoff)

    print("Fetching " + str(len(cfg["creators"])) + " creator feeds, " + str(len(cfg["outlets"])) + " outlet channels (yt-dlp, slow), " + str(len(cfg["sites"])) + " article feeds...", flush=True)
    creator_results, news_results, site_results, polymarket = fetch_all(
        cfg["creators"], cfg["outlets"], cfg["sites"], cfg["pm_config"], cutoff, cutoff_day)

    # Machine-readable dump of the article list so curation (picking the best stories for
    # video-ideas.json) doesn't require scraping the HTML back.
    (DIR / "articles.json").write_text(json.dumps(sorted_articles(site_results), indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")

    html, counts = render(now, days, cfg, creator_results, news_results, site_results, polymarket)
    out_path = DIR / "dashboard.html"
    out_path.write_text(html, encoding="utf-8", newline="\n")

    print_results(creator_results, news_results, site_results, polymarket, cfg["x_policy"])
    print("\nWrote " + str(out_path) + " (" + str(counts["videos"]) + " creator videos, "
          + str(counts["news"]) + " news clips, " + str(counts["articles"]) + " articles, last "
          + js_str(days) + " days)")


if __name__ == "__main__":
    main()
