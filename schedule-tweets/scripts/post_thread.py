# post_thread.py — the ONE X thread poster (CANONICAL Python port of the former
# post-thread.js, 2026-08-11 posting-tail migration). Status: LIVE-BLESSED 2026-08-12
# (thread-2026-08-12-200-week-line, 7/7 verified). The JS twin was DELETED 2026-10-21
# under the Python-only repo rule; there is no rollback script and none is needed.
#
# 1:1 port on playwright.sync_api: same xbot-profile Chrome, same selectors, same
# stuck-in-'posting' manual-review bail, same char_count pre-flight validation, same
# duplicate-thread pre-check against the home feed, same tweet-1..N reply-chain typing
# + per-tweet verification, same post-publish root-page walk that re-matches every
# tweet by text snippet before gating status on `verified`, same x-threads.json
# write-back semantics (thread_root_url / posted_at / per-tweet posted_url / status).
#
# Divergences from the JS twin (allowed by the porting spec — nothing else diverges):
#   - a final machine line: `POST OK platform=x url=...` on success / `POST FAIL
#     platform=x reason=...` on failure (flush=True), for a LangGraph wrapper to
#     parse. Printed at every point the JS itself writes a terminal thread.status of
#     'posted' or 'failed' (char_count validation fail, duplicate-detected-posted,
#     verified/unverified gate, and the outer catch) — NOT on the early "no eligible
#     threads" / stuck-in-'posting' exits, which the JS treats as distinct non-error
#     exits that never touch thread.status.

import io
import json
import math
import os
import random
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if isinstance(sys.stderr, io.TextIOWrapper):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SCRIPT_DIR = Path(__file__).resolve().parent
THREADS_JSON = SCRIPT_DIR.parent / "data" / "x-threads.json"
CHROME_PROFILE = r"C:\Users\mnede\AppData\Local\Google\Chrome\xbot-profile"

# Timing constants — mirrored from reply-guy post_replies.py
CHAR_DELAY_MIN = 60    # ms per keystroke
CHAR_DELAY_MAX = 150


def env_int(name: str, default: int) -> int:
    v = os.environ.get(name)
    return int(v) if v else default


ACTION_MIN = env_int("XTH_ACTION_MIN", 4000)          # ms between UI actions
ACTION_MAX = env_int("XTH_ACTION_MAX", 7000)
PRE_COMPOSE_MIN = env_int("XTH_PRE_COMPOSE_MIN", 60000)  # ms before opening composer (60-180s)
PRE_COMPOSE_MAX = env_int("XTH_PRE_COMPOSE_MAX", 180000)
PRE_POST_MIN = env_int("XTH_PRE_POST_MIN", 60000)     # ms before clicking Post all
PRE_POST_MAX = env_int("XTH_PRE_POST_MAX", 180000)


def js_round(x: float) -> int:
    return math.floor(x + 0.5)


def now_iso_z() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def random_between(a: int, b: int) -> int:
    return random.randint(a, b)


def action_pause(page: Any, label: str = "") -> None:
    ms = random_between(ACTION_MIN, ACTION_MAX)
    print(f"  ~ {ms / 1000:.1f}s pause{f' ({label})' if label else ''}", flush=True)
    page.wait_for_timeout(ms)


def long_wait(page: Any, min_ms: int, max_ms: int, label: str = "") -> None:
    ms = random_between(min_ms, max_ms)
    print(f"  waiting {js_round(ms / 1000)}s{f' ({label})' if label else ''}...", flush=True)
    page.wait_for_timeout(ms)


def mouse_click(page: Any, locator: Any) -> None:
    bbox = locator.bounding_box()
    if bbox and bbox["width"] > 0:
        page.mouse.click(bbox["x"] + bbox["width"] / 2, bbox["y"] + bbox["height"] / 2)
    else:
        locator.click()


def texts_match(a: str, b: str) -> bool:
    def normalize(s: str) -> str:
        s = re.sub(r"\n{3,}", "\n\n", s)
        s = re.sub(r"\n+$", "", s)
        return s.strip()
    return normalize(a) == normalize(b)


def type_human(page: Any, text: str) -> None:
    for ch in text:
        page.keyboard.type(ch)
        page.wait_for_timeout(random_between(CHAR_DELAY_MIN, CHAR_DELAY_MAX))


def close_typeahead(page: Any) -> None:
    # A tweet that ENDS in an @handle or $cashtag leaves X's suggestion dropdown open
    # after keystroke typing, and that dropdown replaces the composer toolbar, so
    # addButton vanishes from the DOM (tweet 5 = "...Follow: @TurboToadToken",
    # 2026-10-10 diag). Moving the caret off the token closes it without touching the
    # text; Escape is avoided because it can trigger X's discard-draft prompt.
    sel = '[id^="typeaheadDropdown"][role=listbox], [data-testid="typeaheadResult"]'
    if page.locator(sel).count() == 0:
        return
    page.keyboard.press("Control+Home")
    page.wait_for_timeout(800)
    if page.locator(sel).count():
        print("  typeahead still open after Control+Home", flush=True)
    else:
        print("  closed mention/cashtag typeahead", flush=True)


def wait_for_home_or_login(page: Any, timeout_ms: int = 30000) -> str:
    # Sync-API stand-in for the JS `Promise.race` between two waitForSelector calls:
    # polls both selectors for visibility (matching waitForSelector's default
    # 'visible' state) until one appears or timeout_ms elapses.
    deadline = time.monotonic() + timeout_ms / 1000
    while True:
        if page.locator('[data-testid="primaryColumn"]').first.is_visible():
            return "home"
        if page.locator('input[autocomplete="username"]').first.is_visible():
            return "login"
        if time.monotonic() >= deadline:
            return "unknown"
        page.wait_for_timeout(250)


def click_post_button(page: Any) -> str | None:
    return page.evaluate("""() => {
  const testids = ['tweetButton'];
  for (const tid of testids) {
    const btns = Array.from(document.querySelectorAll(`[data-testid="${tid}"]`));
    const visible = btns.find(b =>
      b.offsetParent !== null &&
      b.getBoundingClientRect().width > 0 &&
      !b.disabled
    );
    if (visible) { visible.click(); return tid; }
  }
  return null;
}""")


def main() -> None:
    data = json.loads(THREADS_JSON.read_text(encoding="utf-8"))

    # Bail if anything is stuck in 'posting' — those need manual review. The
    # prior behavior auto-picked up 'posting' threads, which would re-post any
    # thread whose prior run died after submission but before status flipped.
    stuck = [t for t in data["threads"] if t.get("status") == "posting"]
    if stuck:
        print(f"{len(stuck)} thread(s) stuck in 'posting' \u2014 manual review required:", file=sys.stderr)
        for t in stuck:
            snippet = ((t.get("tweets") or [{}])[0].get("text") or "")[:60]
            print(f"  - {t.get('id')}: \"{snippet}\"", file=sys.stderr)
        print("Check x.com to see if any actually published, then update data/x-threads.json before retrying.",
              file=sys.stderr)
        sys.exit(2)

    thread = next((t for t in data["threads"] if t.get("status") == "pending"), None)

    if not thread:
        print("No eligible threads. Exiting.")
        return

    print(f"Processing: {thread['id']} (status: {thread['status']})")
    tweets = thread["tweets"]

    for t in tweets:
        if t["char_count"] > 25000:
            thread["status"] = "failed"
            thread["validation_error"] = f"Tweet {t['position']} exceeds 25,000 chars"
            THREADS_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(thread["validation_error"], file=sys.stderr)
            print(f"POST FAIL platform=x reason={thread['validation_error'][:120]}", flush=True)
            sys.exit(1)

    thread["status"] = "posting"
    THREADS_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("Launching Chrome...")

    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            CHROME_PROFILE,
            channel="chrome",
            headless=False,
            slow_mo=50,
            ignore_default_args=["--enable-automation"],
            args=["--disable-blink-features=AutomationControlled"],
            no_viewport=True,
        )

        browser.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

        page = browser.pages[0] if browser.pages else browser.new_page()

        try:
            page.goto("https://x.com/home")
            page.wait_for_load_state("load")

            state = wait_for_home_or_login(page, 30000)

            if state != "home":
                raise RuntimeError(
                    f"X did not load the home feed (state: {state}). Check that xbot-profile is logged in.")
            print("Home feed loaded.")

            # Duplicate check — scan visible tweet texts for the first ~40 chars of tweet 1
            hook = tweets[0]["text"][:40]
            tweet_texts = page.locator('[data-testid="tweetText"]').all_text_contents()
            if any(t.startswith(hook) for t in tweet_texts):
                print("Duplicate detected \u2014 thread already live. Marking posted, exiting.")
                thread["status"] = "posted"
                THREADS_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                print("POST OK platform=x url= note=duplicate-already-live", flush=True)
                return

            # Open composer
            print("Pre-composer wait (60\u2013180s)...")
            long_wait(page, PRE_COMPOSE_MIN, PRE_COMPOSE_MAX, "before composer")

            compose_btn = page.locator('[data-testid="SideNav_NewTweet_Button"]')
            mouse_click(page, compose_btn)
            page.wait_for_selector('[data-testid="tweetTextarea_0"]', timeout=10000)
            action_pause(page, "composer open")

            # Tweet 1 — .first because the home feed has an inline tweetTextarea_0 too
            print(f"Typing tweet 1/{len(tweets)} ({tweets[0]['char_count']} chars)...")
            first = page.locator('[data-testid="tweetTextarea_0"]').first
            first.click()
            page.keyboard.press("Control+Home")
            page.wait_for_timeout(500)
            type_human(page, tweets[0]["text"])
            page.wait_for_timeout(1000)

            got0 = first.evaluate("el => el.innerText")
            if not texts_match(got0, tweets[0]["text"]):
                raise RuntimeError(
                    f"Tweet 1 verification failed.\n"
                    f"Expected: {json.dumps(tweets[0]['text'])}\nGot:      {json.dumps(got0)}")
            print("Tweet 1 verified \u2713")
            close_typeahead(page)

            # Tweets 2-N
            for i in range(1, len(tweets)):
                action_pause(page, "before addButton")

                # Target only the <BUTTON> with addButton testid — the nav link is an <A>, so
                # the `button` tag selector naturally excludes it without needing ancestor scoping.
                add_btn = page.locator('button[data-testid="addButton"]').last
                new_ta_sel = f'[data-testid="tweetTextarea_{i}"]'

                # Past ~5 tweets the composer modal is taller than the viewport and addButton
                # sits BELOW it. The old raw-coordinate mouse_click landed off-screen and did
                # nothing, so tweetTextarea_5 was never created (2026-07-30, 08-25, 10-05,
                # 10-09). Scroll the button in, click via the locator, JS-click as fallback,
                # and re-click once only if the new textarea still is not attached.
                def click_add() -> None:
                    try:
                        add_btn.scroll_into_view_if_needed(timeout=10000)
                        add_btn.click(timeout=5000)
                    except Exception as e:
                        print(f"  addButton click blocked ({e.__class__.__name__}), using JS click", flush=True)
                        add_btn.evaluate("el => el.click()")

                click_add()
                try:
                    page.wait_for_selector(new_ta_sel, state="attached", timeout=15000)
                except Exception:
                    print(f"  tweetTextarea_{i} not attached after addButton; clicking it once more", flush=True)
                    click_add()
                    page.wait_for_selector(new_ta_sel, state="attached", timeout=30000)
                ta = page.locator(f'[data-testid="tweetTextarea_{i}"]')
                try:
                    ta.scroll_into_view_if_needed(timeout=10000)
                except Exception as e:
                    print(f"  scroll_into_view_if_needed failed ({e}); continuing", flush=True)
                action_pause(page, f"textarea {i} ready")

                try:
                    ta.click(timeout=5000)
                except Exception:
                    print("  normal click blocked, using JS click", flush=True)
                    ta.evaluate("el => el.click()")
                page.keyboard.press("Control+Home")
                page.wait_for_timeout(500)
                print(f"Typing tweet {i + 1}/{len(tweets)} ({tweets[i]['char_count']} chars)...")
                type_human(page, tweets[i]["text"])
                page.wait_for_timeout(1000)

                got = ta.evaluate("el => el.innerText")
                if not texts_match(got, tweets[i]["text"]):
                    raise RuntimeError(
                        f"Tweet {i + 1} verification failed.\n"
                        f"Expected: {json.dumps(tweets[i]['text'])}\nGot:      {json.dumps(got)}")
                print(f"Tweet {i + 1} verified \u2713")
                close_typeahead(page)

            # Post
            print("Pre-post wait (60\u2013180s)...")
            long_wait(page, PRE_POST_MIN, PRE_POST_MAX, "before Post all")

            clicked = click_post_button(page)
            if not clicked:
                raise RuntimeError("Post button not found via JS evaluate")
            print(f"Clicked Post button ({clicked}). Waiting for confirmation toast...")

            toast = page.locator('[data-testid="toast"]')
            toast.wait_for(timeout=15000)

            # Extract the tweet URL from the "View" anchor inside the toast before clicking anything.
            # Clicking the toast itself navigates to /home on some X versions — the href is more reliable.
            root_url = toast.evaluate("""el => {
  const a = el.querySelector('a[href*="/status/"]');
  return a ? 'https://x.com' + a.getAttribute('href') : null;
}""")

            if root_url:
                print(f"Thread live at: {root_url}")
            else:
                print("Thread live \u2014 could not extract URL from toast.")

            # --- Post-publish verification: walk the thread root page -----------------
            # Confirms every tweet in the thread actually rendered live AND captures
            # individual posted_url for each. Without this, a partial-thread silent
            # failure (first tweet posted, replies dropped) still produces a valid root
            # URL and marks all N tweets as posted. End-of-flow goto is acceptable
            # here — the post is already submitted and the browser closes after.
            verified = False
            per_tweet_urls = [None] * len(tweets)

            if root_url:
                print(f"\nVerifying thread on root page: {root_url}")
                try:
                    resp = page.goto(root_url, wait_until="domcontentloaded", timeout=30000)
                    http_status = resp.status if resp else 0
                    print(f"  HTTP {http_status}")
                    page.wait_for_timeout(random_between(3500, 5500))

                    # Snapshot articles + their text + their status URL
                    on_page = page.evaluate("""() => {
  const articles = Array.from(document.querySelectorAll('article[data-testid="tweet"]'));
  return articles.map(a => {
    const textEl = a.querySelector('[data-testid="tweetText"]');
    const linkEl = a.querySelector('a[href*="/status/"][role="link"]');
    return {
      text: textEl ? textEl.innerText : '',
      href: linkEl ? linkEl.getAttribute('href') : null,
    };
  });
}""")
                    print(f"  Found {len(on_page)} tweet articles on page (expected {len(tweets)})")

                    def norm(s: str) -> str:
                        return re.sub(r"\s+", " ", s).strip()

                    matched = 0
                    for i in range(len(tweets)):
                        expected = norm(tweets[i]["text"][:40])
                        hit = next((o for o in on_page if expected in norm(o["text"])), None)
                        if hit and hit.get("href"):
                            per_tweet_urls[i] = "https://x.com" + hit["href"]
                            matched += 1
                    print(f"  Matched {matched}/{len(tweets)} tweets by text snippet")

                    if 200 <= http_status < 400 and matched == len(tweets):
                        verified = True
                        print("  Verified \u2713 \u2014 every thread tweet is live")
                    else:
                        print(f"  Verification failed \u2014 {len(tweets) - matched} tweet(s) missing on the page")
                except Exception as e:
                    print(f"  Verification error: {e}")
            else:
                print("  Skipping verification \u2014 no root URL captured")

            # Gate status on verification
            thread["thread_root_url"] = root_url
            thread["posted_at"] = now_iso_z()
            for i in range(len(tweets)):
                if per_tweet_urls[i]:
                    tweets[i]["posted_url"] = per_tweet_urls[i]

            if root_url and verified:
                thread["status"] = "posted"
                thread.pop("error", None)
                print("threads.json updated (verified posted). Done.")
            else:
                thread["status"] = "failed"
                thread["error"] = (
                    f"Root captured but verification failed \u2014 possible partial thread: {root_url}"
                    if root_url else "No root URL captured")
                print(f"threads.json marked failed: {thread['error']}")
            THREADS_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

            if thread["status"] == "posted":
                print(f"POST OK platform=x url={root_url or ''}", flush=True)
            else:
                print(f"POST FAIL platform=x reason={thread['error'].splitlines()[0][:120]}", flush=True)

        except Exception as err:
            thread["status"] = "failed"
            thread["error"] = str(err)
            THREADS_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"\nPosting failed: {err}", file=sys.stderr)
            print(f"POST FAIL platform=x reason={str(err).splitlines()[0][:120]}", flush=True)
            sys.exit(1)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
