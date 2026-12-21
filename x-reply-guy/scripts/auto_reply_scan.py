#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
auto_reply_scan.py — Fast scan of the Reply Guy list for tweets posted in the last
2 minutes that are safe to auto-reply to (x-reply-auto skill).

Reply Guy list ONLY (2026-08-28: Following feed scan removed on Mike's request — it
surfaced people he knows personally, and an automated reply landing on them read as
weird/out of character). Top-of-feed only — NO scrolling. The list is
reverse-chronological, so the freshest tweets are at the very top; a tweet under 2
minutes old, if one exists, will be in the first few articles.

Guardrails applied here (so blocked tweets never reach the drafting step):
  - Skip retweets / pinned
  - Skip replies (tweets that are themselves replies — best-effort DOM check)
  - Skip scam / ragebait (BLOCKLIST substring match)
  - Skip tweets Mike already replied to (posted_replies.json)
  - Age filter: <= MAX_AGE_SECONDS

Writes qualifying candidates, freshest-first, to data/auto_reply_candidates.json.
Always exits 0. An empty array means nothing fresh — the skill no-ops.

Usage:  python scripts/auto_reply_scan.py
Chrome (xbot-profile) must be fully closed before running.
"""

import io, json, re, sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from reply_types import Candidate

# Types: the type checker's environment has no Playwright, so a Playwright page is typed Any.

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("ERROR: playwright not installed.")
    sys.exit(1)

LIST_URL        = "https://x.com/i/lists/2051819466921533779"
CHROME_PROFILE  = r"C:\Users\mnede\AppData\Local\Google\Chrome\xbot-profile"
MAX_AGE_SECONDS = 3600  # look back up to 1 hour; Claude picks the best reply-worthy tweet from the pool
TOP_N           = 25   # top-of-feed articles to inspect (no scroll; covers ~1h at current list activity)

ROOT            = Path(__file__).resolve().parent.parent  # x-reply-guy/ (the scripts live in x-reply-guy/scripts/)
POSTED_FILE     = ROOT / "data" / "posted_replies.json"
CANDIDATES_FILE = ROOT / "data" / "auto_reply_candidates.json"

# Scam / ragebait blocklist — case-insensitive substring match. Edit freely.
BLOCKLIST = [
    "airdrop", "giveaway", "give away", "free mint", "presale", "pre-sale",
    "send eth", "send sol", "send 0.", "send me", "drop your wallet", "drop wallet",
    "claim now", "claim your", "first 100", "first 1000", "like + rt", "like and rt",
    "rt + comment", "comment '", 'comment "', "tag 3", "tag three", "dm me", "dm for",
    "1000x guaranteed", "guaranteed 100x", "next 100x gem", "claim 👇",
    "link in bio", "join my", "join our", "telegram link", "whitelist spot",
]


def seconds_ago(iso_ts: str) -> float:
    try:
        dt = datetime.fromisoformat(iso_ts.replace("Z", "+00:00"))
        return (datetime.now(timezone.utc) - dt).total_seconds()
    except Exception:
        return 9e9


def load_posted_urls() -> set[str]:
    if not POSTED_FILE.exists():
        return set()
    try:
        data = json.loads(POSTED_FILE.read_text(encoding="utf-8"))
        return {r.get("tweet_url") for r in data if r.get("tweet_url")}
    except Exception:
        return set()


def is_blocked(text: str) -> bool:
    low = text.lower()
    return any(k in low for k in BLOCKLIST)


def wait_for_feed(page: Any, min_articles: int = 8, settle_ms: int = 8000):
    """Wait for the timeline to actually render before collecting.

    X is an SPA — articles render after navigation with a delay. Collecting too
    early sees only the first 1-3 articles and would miss genuinely-fresh tweets.
    Wait for the first article, then poll until the feed has populated (or settle).
    """
    try:
        page.wait_for_selector("article[data-testid='tweet']", timeout=15000)
    except Exception:
        return
    waited = 0
    while waited < settle_ms:
        if page.locator("article[data-testid='tweet']").count() >= min_articles:
            break
        page.wait_for_timeout(700)
        waited += 700


def collect_top(page: Any, source_label: str, top_n: int) -> list[Candidate]:
    """Collect the top-of-feed tweets without scrolling."""
    out: list[Candidate]
    seen: set[str]
    out, seen = [], set()
    articles = page.locator("article[data-testid='tweet']")
    count = min(articles.count(), top_n)
    for i in range(count):
        try:
            art = articles.nth(i)

            # Skip retweets / pinned
            sc = art.locator('[data-testid="socialContext"]')
            if sc.count() > 0:
                sctxt = sc.inner_text().lower()
                if "reposted" in sctxt or "pinned" in sctxt:
                    continue

            # Skip replies (best-effort): a reply shows a "Replying to ..." context line
            if art.locator('text=/^Replying to/').count() > 0:
                continue

            # .first on every per-tweet field: a QUOTE tweet nests a second tweetText /
            # time / User-Name inside the article, and Playwright's strict mode makes
            # inner_text()/get_attribute() throw on a multi-match, which the except
            # below swallowed, so every quote tweet was silently dropped (2026-10-13).
            # The outer tweet's elements always come first in DOM order.
            text_el = art.locator("[data-testid='tweetText']").first
            if text_el.count() == 0:
                continue
            text = text_el.inner_text(timeout=2000).strip()
            if not text or text in seen:
                continue

            time_el = art.locator("time").first
            ts = time_el.get_attribute("datetime") if time_el.count() > 0 else ""
            if not ts:
                continue

            author_el = art.locator('[data-testid="User-Name"]').first
            author = (author_el.inner_text(timeout=2000).split("\n")[0].strip()
                      if author_el.count() > 0 else "")

            link_el = art.locator("a[href*='/status/']").first
            url = ""
            if link_el.count() > 0:
                href = link_el.get_attribute("href") or ""
                url = f"https://x.com{href}" if href.startswith("/") else href
            url = re.sub(r"[?#].*$", "", url)

            seen.add(text)
            out.append({
                "author": author,
                "tweet_url": url,
                "tweet_text": text,
                "source": source_label,
                "age_seconds": round(seconds_ago(ts)),
                "timestamp": ts,
            })
        except Exception:
            continue
    return out


def main():
    posted_urls = load_posted_urls()
    scanned: list[Candidate] = []

    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(
            user_data_dir=CHROME_PROFILE, channel="chrome", headless=False, slow_mo=50,
            args=["--disable-blink-features=AutomationControlled"],
            ignore_default_args=["--enable-automation"],
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            # Reply Guy list (reverse-chron) — the ONLY source (Following feed removed 2026-08-28)
            print("Loading Reply Guy list...")
            page.goto(LIST_URL, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(3000)
            if page.locator('input[name="text"], input[name="password"]').count() > 0:
                print("ERROR: not logged in to X on xbot-profile. Aborting.")
                CANDIDATES_FILE.write_text("[]", encoding="utf-8")
                ctx.close()
                return
            wait_for_feed(page)
            scanned += collect_top(page, "Reply Guy list", TOP_N)
        finally:
            ctx.close()

    # Diagnostic: show every scanned tweet with its age (freshest first) so we can
    # confirm the feeds are recent-sorted and see what the newest tweet actually is.
    print("\n--- All scanned tweets (freshest first) ---")
    for c in sorted(scanned, key=lambda x: x["age_seconds"]):
        m, s = divmod(int(c["age_seconds"]), 60)
        age_str = f"{m}m{s:02d}s" if m else f"{s}s"
        print(f"  [{age_str:>8}] {c['source']:<16} {c['author'][:22]:<22} {c['tweet_text'][:55]}")

    # Filter: age, already-replied, blocklist
    qualifying: list[Candidate] = []
    for c in scanned:
        if c["age_seconds"] > MAX_AGE_SECONDS:
            continue
        if c["tweet_url"] and c["tweet_url"] in posted_urls:
            continue
        if is_blocked(c["tweet_text"]):
            continue
        qualifying.append(c)

    # Dedup by url, sort freshest-first
    by_url: dict[str, Candidate] = {}
    for c in qualifying:
        if c["tweet_url"] and c["tweet_url"] not in by_url:
            by_url[c["tweet_url"]] = c
    qualifying = sorted(by_url.values(), key=lambda c: c["age_seconds"])

    CANDIDATES_FILE.write_text(
        json.dumps(qualifying, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"\nScanned {len(scanned)} top-of-feed tweets from the Reply Guy list.")
    print(f"{len(qualifying)} qualifying (<= {MAX_AGE_SECONDS}s, not blocked, not already-replied).")
    if qualifying:
        top = qualifying[0]
        print(f"Freshest: [{top['age_seconds']}s] {top['author']} ({top['source']})")
        print(f"  {top['tweet_text'][:100]}")
    else:
        print("No fresh reply-able tweets. The skill will no-op.")
    print(f"Wrote {CANDIDATES_FILE}")


if __name__ == "__main__":
    main()
