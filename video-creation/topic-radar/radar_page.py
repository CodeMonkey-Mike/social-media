"""radar_page.py: builds the whole dashboard page: the title line, the four tabs with their numbers, and the frame around them."""
from feed_tabs import articles_tab, creators_tab, news_tab
from newest_first import sorted_articles, sorted_news
from page_frame import PAGE_HEAD, PAGE_TAIL
from page_rows import esc
from policy_tab import policy_tab, posts_in_window
from radar_types import Json, PageConfig, Polymarket
from value_text import day_str, fmt_generated


def render(now: int, days: float, cfg: PageConfig, creator_results: list[Json], news_results: list[Json], site_results: list[Json], polymarket: Polymarket) -> tuple[str, dict[str, int]]:
    """The whole dashboard page for one set of fetched results. Returns (html, counts)."""
    cutoff = now - days * 864e5
    today_day = day_str(now)
    ideas = cfg["ideas"]
    x_policy = cfg["x_policy"]
    days_s = str(days)

    total_videos = sum(len(r["videos"]) for r in creator_results)
    news_clips = sorted_news(news_results)
    articles = sorted_articles(site_results)
    rendered_ideas: set[int] = set()

    creator_sections = creators_tab(creator_results, now, days_s)
    news_section = news_tab(news_results, news_clips, ideas, rendered_ideas, today_day, days_s)
    articles_section = articles_tab(site_results, articles, ideas, rendered_ideas, now, days_s)
    policy_section = policy_tab(polymarket, x_policy, cfg["x_accounts"], cutoff, now, days_s)
    policy_count = len(polymarket["events"]) + (
        sum(len(posts_in_window(a.get("posts"), cutoff)) for a in x_policy["accounts"])
        if x_policy else 0)

    html = (PAGE_HEAD
            + '    <span class="generated">last ' + days_s + " days &middot; generated " + esc(fmt_generated(now))
            + " &middot; re-run build_dashboard.py to refresh</span>\n"
            + "  </header>\n"
            + "\n"
            + '  <div class="tabs">\n'
            + '    <button class="tab active" data-tab="creators">Creator Watch List <span class="badge">' + str(total_videos) + "</span></button>\n"
            + '    <button class="tab" data-tab="news">News Clips <span class="badge">' + str(len(news_clips)) + "</span></button>\n"
            + '    <button class="tab" data-tab="articles">Crypto Sites <span class="badge">' + str(len(articles)) + "</span></button>\n"
            + '    <button class="tab" data-tab="policy">Policy Radar <span class="badge">' + str(policy_count) + "</span></button>\n"
            + "  </div>\n"
            + "\n"
            + '  <div class="tab-content active" id="tab-creators">\n'
            + creator_sections + "\n"
            + "  </div>\n"
            + "\n"
            + '  <div class="tab-content" id="tab-news">\n'
            + news_section + "\n"
            + "  </div>\n"
            + "\n"
            + '  <div class="tab-content" id="tab-articles">\n'
            + articles_section + "\n"
            + "  </div>\n"
            + "\n"
            + '  <div class="tab-content" id="tab-policy">\n'
            + policy_section + "\n"
            + "  </div>\n"
            + PAGE_TAIL)
    return html, {"videos": total_videos, "news": len(news_clips), "articles": len(articles)}
