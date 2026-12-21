# post_x_short.py — CANONICAL Python port of post-x-short.js (2026-08-11,
# posting-tail migration). Status: LIVE-BLESSED 2026-11-18 (two clean posts,
# p-20261116-dumping-and-im-buying + p-20261116-pengu-flips-pepe-impact, after the
# deliberate fix below). This is the production X-short poster; the JS twin is retired.
# Uploads one pending short to X from data/shorts.json. Same pattern as
# post_tweet.py: launch_persistent_context with xbot-profile. Videos are attached
# via the hidden fileInput; X processes them before posting.
#
# 1:1 port on playwright.sync_api: same xbot-profile Chrome, same video-attach +
# processing-bar wait (with the thumbnail-visible fallback for small files that skip
# the progress bar), same caption built via lib/strip_hashtags.build_caption (hashtags
# stripped, short.tags re-appended per the platform's limit), same shorts.json
# write-back semantics under platforms.x. NOTE (preserved, not "fixed"): unlike its
# 3 siblings this script has no caption-typed verification step, and its "pre-post
# wait" reuses PRE_COMPOSE_MIN/MAX — there is no separate PRE_POST_MIN/MAX constant
# in the JS twin, so none is added here either. Its toast wait is 30000ms (the other
# 3 scripts use 15000ms) — also preserved exactly.
#
# Divergences from the JS twin (allowed by the porting spec — nothing else diverges):
#   - a final machine line: `POST OK platform=x url=...` on success / `POST FAIL
#     platform=x reason=...` on failure (flush=True), for a LangGraph wrapper to
#     parse. Printed only where the JS itself resolves to a terminal platforms.x
#     status of 'posted' or 'failed' — NOT on the early "no pending X shorts" exit
#     or the pre-launch "video file not found" exit, neither of which touch
#     platforms.x.status in the JS.
#   - a short with no caption text (or no `caption` key) stops before posting: a line on stderr,
#     exit 1, no machine line, shorts.json untouched (2026-12-21).
#
# Deliberate fix (2026-11-18; the JS twin, since deleted, had the defect): both passes of that day's
# run failed pre-Post with `locator.click: Timeout 30000ms` on tweetTextarea_0, a
# `[data-testid="mask"]` from #layers intercepting the click right after the video
# attached. Two read-only probes (short + 150 s home idle, same video) could not reproduce
# it, and the twin saved no evidence, so the overlay is intermittent and unidentified.
# The page holds TWO composers (the compose modal + the inline home one), and every
# composer locator was unscoped `.first`, so "modal never opened" and "modal covered"
# looked identical. Now: (1) every composer locator is scoped to the compose dialog and
# the open-wait requires the dialog's textarea; (2) the caption click times out in 5 s
# and falls back to a JS focus + click (post_thread.py's documented pattern), printing
# what covers the box; (3) the typed caption is read back from the dialog's textarea
# and must match before Post (the other X posters already verify; this one never did);
# (4) any failure saves a screenshot + the #layers text to tmp/x-short-debug/.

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

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
from strip_hashtags import caption_or_stop  # noqa: E402

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if isinstance(sys.stderr, io.TextIOWrapper):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SCRIPT_DIR = Path(__file__).resolve().parent
SHORTS_JSON = SCRIPT_DIR.parent / "data" / "shorts.json"
CHROME_PROFILE = r"C:\Users\mnede\AppData\Local\Google\Chrome\xbot-profile"
WORKSPACE_ROOT = r"C:\Users\mnede\Documents\Claude\social-media\schedule-tweets"
PLATFORM = "x"


def env_int(name: str, default: int) -> int:
    v = os.environ.get(name)
    return int(v) if v else default


CHAR_DELAY_MIN = 60
CHAR_DELAY_MAX = 150
ACTION_MIN = env_int("XS_ACTION_MIN", 4000)
ACTION_MAX = env_int("XS_ACTION_MAX", 7000)
PRE_COMPOSE_MIN = env_int("XS_PRE_COMPOSE_MIN", 60000)
PRE_COMPOSE_MAX = env_int("XS_PRE_COMPOSE_MAX", 180000)

# The compose modal. The home feed renders its own inline composer with the same
# tweetTextarea_0 / fileInput test ids, so every composer locator is scoped to this.
DIALOG = '[role="dialog"]'
MODAL_TEXTAREA = f'{DIALOG} [data-testid="tweetTextarea_0"]'
DEBUG_DIR = Path(WORKSPACE_ROOT) / "tmp" / "x-short-debug"

# What is on top of the modal textarea's centre, plus the text of every #layers child,
# i.e. the evidence that was missing on 2026-11-18.
BLOCKER_JS = r"""() => {
  const el = document.querySelector('[role="dialog"] [data-testid="tweetTextarea_0"]');
  let covered_by = null;
  if (el) {
    const r = el.getBoundingClientRect();
    const top = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
    if (top && !(top === el || el.contains(top)))
      covered_by = (top.getAttribute('data-testid') || top.tagName) + ' ' + (top.className || '');
  }
  return JSON.stringify({
    url: location.href,
    modal_textarea: !!el,
    covered_by,
    masks: document.querySelectorAll('[data-testid="mask"]').length,
    layers: [...document.querySelectorAll('#layers > div')]
      .map(d => (d.innerText || '').replace(/\s+/g, ' ').slice(0, 400)).filter(Boolean),
  }, null, 1);
}"""


def js_round(x: float) -> int:
    return math.floor(x + 0.5)


def now_iso_z() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def rnd(a: int, b: int) -> int:
    return random.randint(a, b)


def action_pause(page: Any, label: str = "") -> None:
    ms = rnd(ACTION_MIN, ACTION_MAX)
    print(f"  ~ {ms / 1000:.1f}s{f' ({label})' if label else ''}", flush=True)
    page.wait_for_timeout(ms)


def long_wait(page: Any, min_ms: int, max_ms: int, label: str = "") -> None:
    ms = rnd(min_ms, max_ms)
    print(f"  waiting {js_round(ms / 1000)}s{f' ({label})' if label else ''}...", flush=True)
    page.wait_for_timeout(ms)


def mouse_click(page: Any, locator: Any) -> None:
    bbox = locator.bounding_box()
    if bbox and bbox["width"] > 0:
        page.mouse.click(bbox["x"] + bbox["width"] / 2, bbox["y"] + bbox["height"] / 2)
    else:
        locator.click()


def type_human(page: Any, text: str) -> None:
    for ch in text:
        page.keyboard.type(ch)
        page.wait_for_timeout(rnd(CHAR_DELAY_MIN, CHAR_DELAY_MAX))


def save_error_evidence(page: Any, label: str) -> None:
    DEBUG_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    png = DEBUG_DIR / f"{label}-{stamp}.png"
    txt = DEBUG_DIR / f"{label}-{stamp}.txt"
    try:
        page.screenshot(path=str(png), full_page=False)
    except Exception as e:
        print(f"  (screenshot failed: {e})", flush=True)
    try:
        txt.write_text(page.evaluate(BLOCKER_JS), encoding="utf-8")
    except Exception as e:
        print(f"  (layer dump failed: {e})", flush=True)
    print(f"  Evidence saved: {png}", flush=True)


CASHTAG_RE = re.compile(r"\$[A-Za-z][A-Za-z0-9_]*")


def same_text(a: str, b: str) -> bool:
    # Draft.js reports blank lines between blocks inconsistently in innerText, so compare
    # with every whitespace run collapsed: this still proves the caption landed in full.
    # X also rewrites a cashtag that matches a listed crypto token to that token's own symbol
    # case: $PIPPIN becomes $pippin whether it is typed, typed with the suggestion list closed
    # by Escape, or pasted in one go (probed in the composer 2026-11-24, after the
    # calls-ripping-on-a-red-day short failed this check twice on 2026-11-20). So cashtags
    # compare without case; every other character must still match.
    def norm(s: str) -> str:
        s = " ".join((s or "").split())
        return CASHTAG_RE.sub(lambda m: m.group(0).lower(), s)
    return norm(a) == norm(b)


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


def main() -> None:
    # --- Pick next pending short for X ---
    data = json.loads(SHORTS_JSON.read_text(encoding="utf-8"))
    short = next((s for s in data["shorts"]
                  if (s.get("platforms") or {}).get(PLATFORM, {}).get("status") == "pending"), None)

    if not short:
        print("No pending X shorts. Exiting.")
        sys.exit(0)

    video_path = Path(WORKSPACE_ROOT) / short["video_path"]
    if not video_path.exists():
        print(f"Video file not found: {video_path}", file=sys.stderr)
        sys.exit(1)

    caption = caption_or_stop(short.get("caption"), short.get("tags"), PLATFORM, short.get("id"), short.get("title"))

    # X has a 280 char limit — warn if caption is over
    if len(caption) > 280:
        print(f"Warning: caption is {len(caption)} chars (> 280). X may truncate or reject.", file=sys.stderr)

    print(f'\nShort: "{short["title"]}"')
    print(f"File:  {video_path} ({short['duration_seconds']}s)")
    print(f"Caption: {len(caption)} chars (hashtags stripped)")

    short["platforms"][PLATFORM]["status"] = "posting"
    SHORTS_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # --- Launch Chrome ---
    print("\nLaunching Chrome...")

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
            # --- Load home feed ---
            page.goto("https://x.com/home")
            page.wait_for_load_state("load")

            state = wait_for_home_or_login(page, 30000)

            if state != "home":
                raise RuntimeError(f"X home feed not loaded (state: {state}). Check xbot-profile.")
            print("Home feed loaded.")

            # --- Pre-compose wait ---
            print("Pre-compose wait (60\u2013180s)...")
            long_wait(page, PRE_COMPOSE_MIN, PRE_COMPOSE_MAX, "before composer")

            # --- Open composer ---
            compose_btn = page.locator('[data-testid="SideNav_NewTweet_Button"]')
            mouse_click(page, compose_btn)
            # The MODAL's textarea, not any textarea: the inline home composer satisfies an
            # unscoped wait even when the modal never opened.
            try:
                page.wait_for_selector(MODAL_TEXTAREA, timeout=10000)
            except Exception:
                raise RuntimeError("Compose modal did not open (no dialog textarea after the compose click).")
            action_pause(page, "composer open")

            # --- Attach video ---
            print("Attaching video...")
            file_input = page.locator(f'{DIALOG} input[data-testid="fileInput"]').first
            if file_input.count() == 0:
                raise RuntimeError("fileInput not found in the compose modal.")
            file_input.set_input_files(str(video_path))
            print("  Video set \u2014 waiting for processing...")

            # Wait for X to process the video (progress bar appears then disappears)
            # X shows [data-testid="progressBar"] while processing
            try:
                page.wait_for_selector('[data-testid="progressBar"], [role="progressbar"]', timeout=15000)
                print("  Processing started...")
                page.wait_for_function(
                    """() => {
  const bar = document.querySelector('[data-testid="progressBar"], [role="progressbar"]');
  return !bar || bar.getAttribute('aria-valuenow') === '100' ||
         getComputedStyle(bar).display === 'none';
}""",
                    timeout=5 * 60 * 1000)
                print("  Video processed \u2713")
            except Exception:
                # Progress bar may not appear for small files — check for thumbnail instead
                try:
                    page.wait_for_selector(
                        f'{DIALOG} [data-testid="attachments"] video, {DIALOG} [data-testid="attachments"] [role="img"]',
                        timeout=30000)
                    print("  Video attached (thumbnail visible) \u2713")
                except Exception:
                    print("  Warning: could not confirm video processing \u2014 continuing")
            action_pause(page, "after video attach")

            # --- Type caption ---
            textarea = page.locator(MODAL_TEXTAREA).first
            try:
                textarea.click(timeout=5000)
            except Exception as e:
                print(f"  caption click blocked ({e.__class__.__name__}); what is on top:", flush=True)
                print(page.evaluate(BLOCKER_JS), flush=True)
                save_error_evidence(page, "caption-click-blocked")
                print("  using JS focus + click", flush=True)
                textarea.evaluate("el => { el.focus(); el.click(); }")
            page.keyboard.press("Control+Home")
            page.wait_for_timeout(500)

            print(f"Typing caption ({len(caption)} chars)...")
            type_human(page, caption)
            page.wait_for_timeout(1000)

            got = textarea.evaluate("el => el.innerText")
            if not same_text(got, caption):
                raise RuntimeError(
                    "Caption verification failed (pre-Post, nothing published).\n"
                    f"Expected: {json.dumps(caption, ensure_ascii=False)}\n"
                    f"Got:      {json.dumps(got, ensure_ascii=False)}")
            print("Caption typed + verified \u2713")
            action_pause(page, "after caption")

            # --- Pre-post wait ---
            print("Pre-post wait...")
            long_wait(page, PRE_COMPOSE_MIN, PRE_COMPOSE_MAX, "before Post")

            # --- Post ---
            clicked = page.evaluate("""() => {
  const btns = [...document.querySelectorAll('[data-testid="tweetButton"]')];
  const btn  = btns.find(b => b.offsetParent !== null &&
                              b.getBoundingClientRect().width > 0 && !b.disabled);
  if (btn) { btn.click(); return true; }
  return false;
}""")
            if not clicked:
                raise RuntimeError("Post button not found or disabled.")
            print("Post clicked. Waiting for confirmation...")

            # --- Grab URL from toast ---
            toast = page.locator('[data-testid="toast"]')
            toast.wait_for(timeout=30000)

            url = toast.evaluate("""el => {
  const a = el.querySelector('a[href*="/status/"]');
  return a ? 'https://x.com' + a.getAttribute('href') : null;
}""")

            if url:
                print(f"\nPosted: {url}")
            else:
                print("\nPosted \u2014 URL not captured from toast.")

            # --- Update JSON ---
            short["platforms"][PLATFORM]["status"] = "posted"
            short["platforms"][PLATFORM]["posted_at"] = now_iso_z()
            short["platforms"][PLATFORM]["url"] = url
            SHORTS_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print("shorts.json updated. Done \u2713")
            print(f"POST OK platform=x url={url or ''}", flush=True)

        except Exception as err:
            save_error_evidence(page, "failed")
            short["platforms"][PLATFORM]["status"] = "failed"
            short["platforms"][PLATFORM]["error"] = str(err)
            SHORTS_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"\nFailed: {err}", file=sys.stderr)
            print(f"POST FAIL platform=x reason={str(err).splitlines()[0][:120]}", flush=True)
            sys.exit(1)
        finally:
            try:
                browser.close()
            except Exception:
                pass


if __name__ == "__main__":
    main()
