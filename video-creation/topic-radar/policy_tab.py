"""policy_tab.py: builds the Policy Radar tab: the Polymarket odds over the policy reporters' cached X posts."""
from js_compat import date_ms, js_str
from page_rows import esc
from radar_types import Json, PmEvent, Polymarket
from value_text import fetched_age, fmt_age, fmt_views, fmt_vol


def odds_card(e: PmEvent) -> str:
    """One event, with a line for each of its markets."""
    rows = "".join(
        '<div class="odds-row">'
        + '<span class="odds-label">' + esc(m["label"]) + "</span>"
        + '<span class="odds-pct">' + ("?" if m["yesPct"] is None else js_str(m["yesPct"]) + "%")
        + " " + esc(m["outcome"]) + "</span>"
        + "</div>"
        for m in e["markets"])
    return (
        '<a class="odds-card" href="https://polymarket.com/event/' + esc(e["slug"]) + '" target="_blank" rel="noopener">'
        + '<div class="odds-title">' + esc(e["title"]) + "</div>"
        + rows
        + '<div class="video-meta">' + fmt_vol(e["volume"]) + ' volume &middot; matched "' + esc(e["query"]) + '"</div>'
        + "</a>")


def posts_in_window(posts: list[Json] | None, cutoff: float) -> list[Json]:
    def in_window(p: Json) -> bool:
        ms = date_ms(p.get("timestamp"))
        return ms is not None and ms >= cutoff

    return [p for p in (posts or []) if in_window(p)]


def reporter_section(acc: Json, cutoff: float, now: int, days_s: str) -> str:
    """One reporter's name and posts (or why there is none)."""
    posts = posts_in_window(acc.get("posts"), cutoff)
    if acc.get("error"):
        body = '<div class="feed-error">' + esc(acc["error"]) + "</div>"
    elif posts:
        body = "".join(
            '<a class="video-row" href="' + esc(p.get("url")) + '" target="_blank" rel="noopener">'
            + '<div class="video-info">'
            + '<div class="video-title xpost">' + esc(p.get("text")) + "</div>"
            + '<div class="video-meta">' + fmt_age(p["timestamp"], now)
            + (" &middot; " + fmt_views(p["likes"]) + " likes" if p.get("likes") else "") + "</div>"
            + "</div>"
            + "</a>"
            for p in posts)
    else:
        body = '<div class="no-uploads">No posts in the last ' + days_s + " days</div>"
    return (
        '<div class="creator-head" style="margin-top:14px">'
        + '<a class="creator-name" href="https://x.com/' + esc(acc["handle"]) + '" target="_blank" rel="noopener">@'
        + esc(acc["handle"]) + "</a>"
        + '<span class="video-meta">' + esc(acc.get("note") or "") + "</span>"
        + "</div>" + body)


def x_posts(x_policy: Json | None, x_accounts: list[Json], cutoff: float, now: int, days_s: str) -> str:
    """Every reporter's posts from the X cache, or how to fill it when there is none."""
    if not x_policy:
        return ('<div class="no-uploads">No X data cached yet. Run <b>python fetch-x-policy.py</b> '
                + "(needs Chrome free; uses the xbot-profile like x-reply-guy), then rebuild. Watchlist: "
                + ", ".join("@" + esc(a["handle"]) for a in x_accounts) + "</div>")
    blocks = [reporter_section(acc, cutoff, now, days_s) for acc in x_policy["accounts"]]
    return ('<div class="video-meta" style="margin-bottom:10px">X posts fetched '
            + esc(fetched_age(x_policy["fetched_at"], now))
            + " (refresh: python fetch-x-policy.py, then rebuild)</div>"
            + "\n".join(blocks))


def policy_tab(polymarket: Polymarket, x_policy: Json | None, x_accounts: list[Json], cutoff: float, now: int, days_s: str) -> str:
    odds_cards = "\n".join(odds_card(e) for e in polymarket["events"])
    pm_errors = "".join('<div class="feed-error">Polymarket ' + esc(e) + "</div>" for e in polymarket["errors"])
    x_section = x_posts(x_policy, x_accounts, cutoff, now, days_s)
    return ('<section class="creator">'
            + '<div class="creator-head"><span class="creator-name">Polymarket odds</span></div>'
            + pm_errors
            + (odds_cards or '<div class="no-uploads">No active markets matched</div>')
            + "</section>"
            + '<section class="creator">'
            + '<div class="creator-head"><span class="creator-name">X policy reporters</span></div>'
            + x_section
            + "</section>")
