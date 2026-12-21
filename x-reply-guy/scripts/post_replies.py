#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
post_replies.py — Post pre-approved replies to X tweets.

Reads replies_to_post.json, posts each one with human-like typing,
then archives to posted_replies.json and clears the queue.

Usage:
    python scripts/post_replies.py              # post everything in queue
    python scripts/post_replies.py --limit 5    # post only the first 5, leave the rest queued
    python scripts/post_replies.py --dry-run    # preview without posting
"""

import io
import json
import os
import random
import sys
if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import time
from datetime import datetime
from pathlib import Path
from typing import Any

# Types: the type checker's environment has no Playwright, so a Playwright page or locator is typed Any.

def parse_limit() -> int | None:
    """Return --limit N value, or None if not provided."""
    for i, arg in enumerate(sys.argv[1:], 1):
        # i is the argv index of "--limit" itself, so N is at i + 1.
        if arg == "--limit" and i + 1 < len(sys.argv) and sys.argv[i + 1].isdigit():
            val = int(sys.argv[i + 1])
            if val > 0:
                return val
    return None

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
except ImportError:
    print("ERROR: playwright not installed.")
    sys.exit(1)

CHROME_PROFILE  = r"C:\Users\mnede\AppData\Local\Google\Chrome\xbot-profile"
CHAR_DELAY_MIN  = 60    # ms per keystroke
CHAR_DELAY_MAX  = 150
ACTION_MIN      = float(os.environ.get("RP_ACTION_MIN", 4))     # seconds between UI actions
ACTION_MAX      = float(os.environ.get("RP_ACTION_MAX", 7))
POST_DELAY_MIN  = float(os.environ.get("RP_POST_DELAY_MIN", 2))     # minutes between replies
POST_DELAY_MAX  = float(os.environ.get("RP_POST_DELAY_MAX", 6))
START_JITTER_MIN = int(os.environ.get("RP_START_JITTER_MIN", 10))   # seconds before the first reply
START_JITTER_MAX = int(os.environ.get("RP_START_JITTER_MAX", 45))
CLOSE_WAIT       = int(os.environ.get("RP_CLOSE_WAIT", 30))         # seconds to hold browser open at the end

ROOT               = Path(__file__).resolve().parent.parent  # x-reply-guy/ (the scripts live in x-reply-guy/scripts/)
REPLIES_FILE       = ROOT / "data" / "replies_to_post.json"
POSTED_FILE        = ROOT / "data" / "posted_replies.json"
OPPORTUNITIES_FILE = ROOT / "data" / "reply_opportunities.json"


def human_pause(label: str = ""):
    delay = random.uniform(ACTION_MIN, ACTION_MAX)
    print(f"  ~ {delay:.2g}s pause {f'({label})' if label else ''}")
    time.sleep(delay)


def mouse_click(page: Any, locator: Any):
    """Click using mouse coordinates to hit the visible button."""
    bbox = locator.bounding_box()
    if bbox and bbox["width"] > 0:
        page.mouse.click(
            bbox["x"] + bbox["width"] / 2,
            bbox["y"] + bbox["height"] / 2,
        )
    else:
        locator.click()


def type_humanly(page: Any, text: str):
    """Type with randomised per-character delay to mimic human typing."""
    for char in text:
        page.keyboard.type(char)
        page.wait_for_timeout(random.randint(CHAR_DELAY_MIN, CHAR_DELAY_MAX))


def already_replied(page: Any, tweet_url: str, reply_text: str) -> bool:
    """
    Navigate to the tweet and check if our reply text is already visible.
    Uses the first 40 chars of reply text as a fingerprint.
    """
    try:
        page.goto(tweet_url, wait_until="domcontentloaded", timeout=30_000)
        page.wait_for_timeout(2000)
        snippet = reply_text[:40].lower()
        return snippet in page.content().lower()
    except Exception:
        return False


def post_reply(page: Any, tweet_url: str, reply_text: str, author: str) -> str:
    """
    Navigate to tweet, open reply composer, type and post reply.
    Returns: "posted" | "error"
    """
    try:
        print(f"  Loading tweet...")
        page.goto(tweet_url, wait_until="domcontentloaded", timeout=30_000)
        page.wait_for_timeout(2500)

        # ── Click Reply button ──────────────────────────────────────────────
        reply_btn = page.locator('[data-testid="reply"]').first
        try:
            reply_btn.wait_for(state="visible", timeout=10_000)
        except PWTimeout:
            print("  Reply button not found")
            return "error"

        human_pause("before Reply")
        mouse_click(page, reply_btn)
        page.wait_for_timeout(1500)

        # ── Find reply textarea ─────────────────────────────────────────────
        # X renders two tweetTextarea_0 elements; target the visible one
        textarea = page.locator('[data-testid="tweetTextarea_0"]').first
        try:
            textarea.wait_for(state="visible", timeout=10_000)
        except PWTimeout:
            print("  Reply textarea not found")
            return "error"

        human_pause("before typing")
        textarea.click()
        page.wait_for_timeout(500)

        # ── Type with human-like keystroke delays ───────────────────────────
        print(f"  Typing {len(reply_text)} chars at {CHAR_DELAY_MIN}-{CHAR_DELAY_MAX}ms/char...")
        type_humanly(page, reply_text)
        page.wait_for_timeout(1000)

        human_pause("before Post")

        # Click Post via JavaScript — bypasses overlay/focus issues entirely
        posted_via_js = page.evaluate("""
            () => {
                const testids = ['tweetButtonInline', 'tweetButton'];
                for (const tid of testids) {
                    const btns = Array.from(document.querySelectorAll('[data-testid="' + tid + '"]'));
                    const visible = btns.find(b =>
                        b.offsetParent !== null &&
                        b.getBoundingClientRect().width > 0 &&
                        !b.disabled
                    );
                    if (visible) { visible.click(); return tid; }
                }
                return null;
            }
        """)
        if posted_via_js:
            print(f"  Clicked Post button via JS ({posted_via_js})")
        else:
            print("  No visible Post button found via JS")
            return "error"
        page.wait_for_timeout(4000)

        # ── Verify by navigating to the tweet and checking for our reply ───────
        snippet = reply_text[:40].lower()
        print("  Verifying reply on tweet page...")
        try:
            page.goto(tweet_url, wait_until="domcontentloaded", timeout=20_000)
            page.wait_for_timeout(3000)
            if snippet in page.content().lower():
                print("  CONFIRMED: reply visible on tweet page")
                return "posted"
            else:
                print("  Reply NOT found on tweet page")
                return "error"
        except Exception as e:
            print(f"  Could not verify: {e}")
            return "error"

    except PWTimeout:
        print("  Operation timed out")
        return "error"
    except Exception as e:
        print(f"  Error: {e}")
        return "error"


def remove_from_queue(tweet_url: str):
    """Remove a single entry from replies_to_post.json immediately after processing."""
    try:
        current = json.loads(REPLIES_FILE.read_text(encoding="utf-8"))
        updated = [r for r in current if r.get("tweet_url") != tweet_url]
        REPLIES_FILE.write_text(
            json.dumps(updated, indent=2, ensure_ascii=False), encoding="utf-8"
        )
    except Exception as e:
        print(f"  Warning: could not remove from queue: {e}")


def main():
    dry_run = "--dry-run" in sys.argv
    limit = parse_limit()

    if not REPLIES_FILE.exists():
        print(f"No queue file found at {REPLIES_FILE}")
        sys.exit(1)

    all_replies = json.loads(REPLIES_FILE.read_text(encoding="utf-8"))
    if not all_replies:
        print("Queue is empty — nothing to post.")
        return

    replies = all_replies[:limit] if limit else all_replies
    remaining = len(all_replies) - len(replies)

    print("=" * 55)
    print(f"{'DRY RUN — ' if dry_run else ''}Posting {len(replies)} repl{'y' if len(replies)==1 else 'ies'}"
          + (f" (of {len(all_replies)} queued, {remaining} remaining after)" if limit else ""))
    print(f"Keystroke delay: {CHAR_DELAY_MIN}–{CHAR_DELAY_MAX}ms/char")
    print(f"Delay between posts: {POST_DELAY_MIN}–{POST_DELAY_MAX} min")
    print("=" * 55)

    for i, r in enumerate(replies):
        author = r.get("author", "?")
        if r.get("image_path") or r.get("image_prompt"):
            ready = "ready" if (r.get("image_path") or "").strip() else "NOT GENERATED - left in queue"
            print(f"\n[{i+1}/{len(replies)}] -> {author}  [IMAGE: {r.get('image_style', '?')} | {ready}]")
            if (r.get("reply_text") or "").strip():
                print(f"  {r['reply_text'][:120]}")
        elif r.get("gif_search"):
            print(f"\n[{i+1}/{len(replies)}] -> {author}  [GIF: {r['gif_search']}]")
        else:
            print(f"\n[{i+1}/{len(replies)}] -> {author}")
            print(f"  {r.get('reply_text', '')[:120]}")
        if dry_run:
            print("  [DRY RUN]")

    if dry_run:
        # Text/emoji need no browser to preview. GIF and image entries are
        # fragile (picker selectors / media upload), so honor the "always
        # dry-run first" safety net: open the browser, attach + screenshot
        # each GIF/image, never post.
        gif_entries   = [r for r in replies if r.get("gif_search")]
        image_entries = [r for r in replies if (r.get("image_path") or "").strip()]
        ungenerated   = [r for r in replies
                         if (r.get("image_prompt") or "").strip() and not (r.get("image_path") or "").strip()]
        if ungenerated:
            print(f"\n[DRY RUN] {len(ungenerated)} image repl(y/ies) have no image yet — "
                  f"run `python scripts/generate_reply_images.py` first.")
        if not gif_entries and not image_entries:
            print("\n[DRY RUN] nothing to attach — nothing posted.")
            return
        print(f"\n[DRY RUN] launching browser to attach {len(gif_entries)} GIF(s) + "
              f"{len(image_entries)} image(s) for verification (will NOT post). "
              f"Review x-reply-guy/tmp/gif-debug/ and tmp/image-debug/ screenshots.")
        from post_gif_reply import post_gif_reply as _post_gif
        from post_image_reply import post_image_reply as _post_image
        with sync_playwright() as pw:
            ctx = pw.chromium.launch_persistent_context(
                user_data_dir=CHROME_PROFILE,
                channel="chrome",
                headless=False,
                slow_mo=50,
                args=["--disable-blink-features=AutomationControlled"],
                ignore_default_args=["--enable-automation"],
            )
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            for r in gif_entries:
                print(f"\n--- DRY RUN GIF: {r.get('author','?')} '{r['gif_search']}' ---")
                _post_gif(page, r, dry_run=True)
            for r in image_entries:
                print(f"\n--- DRY RUN IMAGE: {r.get('author','?')} [{r.get('image_style','?')}] ---")
                _post_image(page, r, dry_run=True)
            print(f"\nBrowser closing in {CLOSE_WAIT}s — review x-reply-guy/tmp/gif-debug/ + tmp/image-debug/ screenshots.")
            time.sleep(CLOSE_WAIT)
            ctx.close()
        return

    # Start jitter
    jitter = random.randint(START_JITTER_MIN, START_JITTER_MAX)
    print(f"\nStarting in {jitter}s...")
    time.sleep(jitter)

    posted_log = []
    if POSTED_FILE.exists():
        posted_log = json.loads(POSTED_FILE.read_text(encoding="utf-8"))

    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(
            user_data_dir=CHROME_PROFILE,
            channel="chrome",
            headless=False,
            slow_mo=50,
            args=["--disable-blink-features=AutomationControlled"],
            ignore_default_args=["--enable-automation"],
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()

        for i, r in enumerate(replies):
            author       = r.get("author", "?")
            tweet_url    = r["tweet_url"]
            gif_search   = (r.get("gif_search") or "").strip()
            reply_text   = (r.get("reply_text") or "").strip()
            image_path   = (r.get("image_path") or "").strip()
            image_prompt = (r.get("image_prompt") or "").strip()
            is_image     = bool(image_path or image_prompt)
            is_gif       = bool(gif_search) and not is_image

            kind = '[IMAGE]' if is_image else '[GIF]' if is_gif else ''
            print(f"\n--- [{i+1}/{len(replies)}] {author} {kind} ---")

            if is_image and not image_path:
                # Not ready — never attempted, so it STAYS in the queue (the
                # remove-after-processing rule only applies to attempts).
                print("  Image not generated yet — run `python scripts/generate_reply_images.py` first. LEFT IN QUEUE.")
                r["result"] = "skipped_ungenerated"
                continue

            if is_image:
                from post_image_reply import post_image_reply as _post_image
                result = _post_image(page, r, dry_run=False)
                if result in ("posted", "uncertain"):
                    r["posted_at"] = datetime.now().isoformat()
                    r["result"] = "posted_image" if result == "posted" else "uncertain_image"
                    print(f"  {'POSTED IMAGE' if result == 'posted' else 'UNCERTAIN IMAGE — check tweet manually'}")
                else:
                    r["result"] = "failed"
                    print("  FAILED IMAGE")
            elif is_gif:
                from post_gif_reply import post_gif_reply as _post_gif
                result = _post_gif(page, r, dry_run=False)
                if result in ("posted", "uncertain"):
                    r["posted_at"] = datetime.now().isoformat()
                    r["result"] = "posted_gif" if result == "posted" else "uncertain_gif"
                    print(f"  {'POSTED GIF' if result == 'posted' else 'UNCERTAIN GIF — check tweet manually'}")
                else:
                    r["result"] = "failed"
                    print("  FAILED GIF")
            else:
                if already_replied(page, tweet_url, reply_text):
                    print("  Already replied to this tweet — skipping")
                    r["result"] = "already_posted"
                    posted_log.append(r)
                    POSTED_FILE.write_text(
                        json.dumps(posted_log, indent=2, ensure_ascii=False), encoding="utf-8"
                    )
                    remove_from_queue(tweet_url)
                    continue

                result = post_reply(page, tweet_url, reply_text, author)

                if result == "posted":
                    print(f"  POSTED")
                    r["posted_at"] = datetime.now().isoformat()
                    r["result"] = "posted"
                else:
                    print(f"  FAILED")
                    r["result"] = "failed"

            # Archive outcome and remove from queue immediately — regardless of result.
            # A "failed" result is very often a false negative (reply posted but verify
            # couldn't see it under shadow-filter). Removing it prevents accidental
            # duplicate posts on the next run. See HARD RULE in CLAUDE.md.
            posted_log.append(r)
            POSTED_FILE.write_text(
                json.dumps(posted_log, indent=2, ensure_ascii=False), encoding="utf-8"
            )
            remove_from_queue(tweet_url)

            if i < len(replies) - 1:
                delay_s = random.randint(round(POST_DELAY_MIN * 60), round(POST_DELAY_MAX * 60))
                resume = datetime.fromtimestamp(time.time() + delay_s).strftime("%H:%M:%S")
                print(f"\n  Next reply at ~{resume} ({delay_s//60}m {delay_s%60}s)")
                time.sleep(delay_s)

        print(f"\nBrowser closing in {CLOSE_WAIT}s so you can verify...")
        time.sleep(CLOSE_WAIT)
        ctx.close()

    posted_count    = sum(1 for r in replies if r.get("result") in ("posted", "posted_gif", "posted_image", "already_posted"))
    uncertain_count = sum(1 for r in replies if r.get("result") in ("uncertain_gif", "uncertain_image"))
    failed_count    = sum(1 for r in replies if r.get("result") == "failed")
    skipped_count   = sum(1 for r in replies if r.get("result") == "skipped_ungenerated")

    # Remove successfully posted entries from reply_opportunities.json
    remove_posted_opportunities([r for r in replies if r.get("result") in
                                 ("posted", "posted_gif", "posted_image",
                                  "uncertain_gif", "uncertain_image", "already_posted")])

    summary = f"\nDone. {posted_count} posted"
    if uncertain_count:
        summary += f", {uncertain_count} uncertain GIF/image (likely posted — verify manually)"
    summary += f", {failed_count} failed (archived, NOT requeued — see posted_replies.json)."
    if skipped_count:
        summary += (f"\n{skipped_count} image repl(y/ies) left in queue awaiting generation — "
                    f"run `python scripts/generate_reply_images.py`.")
    print(summary)


def remove_posted_opportunities(posted: list[dict[str, Any]]):
    """Remove each posted reply's entry from reply_opportunities.json."""
    if not posted or not OPPORTUNITIES_FILE.exists():
        return

    posted_urls = {r.get("tweet_url") for r in posted if r.get("tweet_url")}
    if not posted_urls:
        return

    try:
        opps = json.loads(OPPORTUNITIES_FILE.read_text(encoding="utf-8"))
    except Exception:
        return

    before = len(opps)
    opps = [o for o in opps if o.get("tweet_url") not in posted_urls]
    after = len(opps)

    if after < before:
        OPPORTUNITIES_FILE.write_text(
            json.dumps(opps, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(f"  Removed {before - after} posted entries from reply_opportunities.json")


if __name__ == "__main__":
    main()
