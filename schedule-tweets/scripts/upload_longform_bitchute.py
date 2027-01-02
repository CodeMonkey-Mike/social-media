# upload_longform_bitchute.py — CANONICAL Python port of upload-longform-bitchute.js
# (2026-08-11, posting-tail migration). Status: LIVE-BLESSED 2026-08-11, the only BitChute
# longform uploader (the JS twin was DELETED 2026-11-22: Python-only repo, Mike).
#
# 1:1 port on playwright.sync_api: same bitchutebot-profile Chrome, same selectors,
# same mandatory-thumbnail rule (a missing thumbnail turns Proceed into a permanent
# silent no-op — grab a frame off the video), same .webp refusal, same letters-only
# search-terms filter, same upload_code URL capture, same title-keyed longs.json
# write-back. Since 2027-01-02 the end of the run (wait for the video, Proceed, proof
# that it is live) is lib/bitchute_submit.py.
import io
import os
import random
import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
from bitchute_submit import final_status, is_live, press_proceed, wait_for_video  # noqa: E402
from longform_queue import (  # noqa: E402
    pick_next_longform, record_longform_failure, record_longform_post, strip_music_credits)

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if isinstance(sys.stderr, io.TextIOWrapper):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

REJECTED_THUMBNAIL_EXTS = {".webp"}
CHROME_PROFILE = r"C:\Users\mnede\AppData\Local\Google\Chrome\bitchutebot-profile"
BITCHUTE_HOME = "https://www.bitchute.com/"
MIN_FILE_SIZE = 1_000_000

CHAR_DELAY_MIN, CHAR_DELAY_MAX = 40, 120
# Env-overridable like every other poster (same names and defaults the JS twin had; unset = defaults).
ACTION_MIN = int(os.environ.get("LFBC_ACTION_MIN") or 3000)
ACTION_MAX = int(os.environ.get("LFBC_ACTION_MAX") or 6000)


def rnd(a: int, b: int) -> int:
    return random.randint(a, b)


def action_pause(page: Any, label: str = "") -> None:
    ms = rnd(ACTION_MIN, ACTION_MAX)
    print(f"  ~ {ms / 1000:.1f}s{' (' + label + ')' if label else ''}", flush=True)
    page.wait_for_timeout(ms)


def type_human(page: Any, locator: Any, text: str) -> None:
    locator.click()
    page.wait_for_timeout(rnd(200, 500))
    for ch in text:
        page.keyboard.type(ch)
        page.wait_for_timeout(rnd(CHAR_DELAY_MIN, CHAR_DELAY_MAX))


def grab_thumbnail(page: Any) -> bool:
    """BitChute REQUIRES a thumbnail (see the JS twin's 2026-08-07 verification)."""
    try:
        video_el = page.locator("video").first
        video_el.wait_for(state="attached", timeout=30000)
        video_el.evaluate("el => { el.currentTime = 1; }")
        page.wait_for_timeout(1000)
        page.get_by_role("button", name="Grab Thumbnail").click(timeout=10000)
        print("  Grab Thumbnail clicked ✓")
        page.wait_for_timeout(1500)
        return True
    except Exception as e:
        print(f"  WARNING: Grab Thumbnail failed ({str(e).splitlines()[0]})")
        print("  BitChute will refuse Proceed without a thumbnail.")
        return False


def close_drawer(page: Any) -> None:
    try:
        backdrop = page.locator(".q-drawer__backdrop").first
        if backdrop.is_visible():
            page.keyboard.press("Escape")
            page.wait_for_timeout(600)
            if backdrop.is_visible():
                backdrop.click()
                page.wait_for_timeout(600)
    except Exception:
        pass


def main() -> None:
    job = pick_next_longform("bitchute")
    if not job:
        print("No pending BitChute longform in longs.json (every entry already posted/skipped).",
              file=sys.stderr)
        sys.exit(1)
    metadata, video_path, thumb_path = job["metadata"], job["video_path"], job["thumb_path"]
    if not video_path or not video_path.exists():
        print(f"video_path missing on disk: {video_path}", file=sys.stderr)
        sys.exit(1)
    if thumb_path and thumb_path.suffix.lower() in REJECTED_THUMBNAIL_EXTS:
        print(f'Thumbnail "{thumb_path.name}" is .webp — BitChute silently rejects .webp thumbnails.',
              file=sys.stderr)
        print("Convert it to PNG or JPG and re-run (BitChute would refuse Proceed).",
              file=sys.stderr)
        sys.exit(1)

    file_size = video_path.stat().st_size
    if file_size < MIN_FILE_SIZE:
        print(f"Video below 1MB minimum ({file_size} bytes)", file=sys.stderr)
        sys.exit(1)
    has_thumb = bool(thumb_path)
    title = (metadata.get("title") or "").strip()
    description = strip_music_credits((metadata.get("description") or "").strip())
    tags = metadata.get("tags") or []
    # Max 3 search terms, letters A-Z only (digits throw a validation popup that
    # blocks publish AND is misread as the missing-thumbnail modal).
    search_terms = " ".join([t for t in tags if re.fullmatch(r"[A-Za-z]+", t)][:3])

    print(f'\nLongform: "{title}"')
    print(f"File:  {video_path}")
    print(f"Size:  {file_size / 1024 / 1024:.1f} MB")
    print(f"Thumb: {thumb_path if has_thumb else '(none)'}")
    print(f"Description: {len(description)} chars")
    print(f"Search terms: {search_terms}", flush=True)

    from playwright.sync_api import sync_playwright

    print("\nLaunching Chrome...", flush=True)
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            CHROME_PROFILE, channel="chrome", headless=False, slow_mo=50,
            ignore_default_args=["--enable-automation"],
            args=["--disable-blink-features=AutomationControlled"], no_viewport=True)
        context.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        page = context.pages[0] if context.pages else context.new_page()
        video_url = None
        try:
            print(f"Navigating to {BITCHUTE_HOME}...", flush=True)
            page.goto(BITCHUTE_HOME, wait_until="domcontentloaded")
            page.wait_for_timeout(2000)
            print(f"  Landed: {page.url}")

            close_drawer(page)

            print("Waiting for upload icon (video_call) to confirm logged-in state...", flush=True)
            try:
                page.wait_for_function(
                    "() => !![...document.querySelectorAll('button')].find("
                    "b => b.innerText && b.innerText.trim().includes('video_call'))",
                    timeout=600000)
                print("  Logged in ✓")
                page.wait_for_timeout(1500)
                close_drawer(page)
            except Exception:
                raise RuntimeError("Timed out waiting for upload icon — sign in to BitChute and retry.")

            close_drawer(page)
            page.wait_for_timeout(500)

            print("Clicking upload button (video_call icon)...", flush=True)
            upload_icon = page.locator('button:has-text("video_call")').first
            upload_icon.wait_for(state="attached", timeout=10000)
            upload_icon.evaluate("el => el.click()")
            print("  Upload icon clicked ✓")
            page.wait_for_timeout(800)

            print('Clicking "Upload Video" dropdown item...', flush=True)
            upload_video_el = page.get_by_text("Upload Video", exact=True).first
            try:
                upload_video_el.wait_for(state="visible", timeout=10000)
            except Exception:
                pass

            with context.expect_page(timeout=15000) as page_info:
                upload_video_el.evaluate("el => el.click()")
            upload_page = page_info.value
            upload_page.wait_for_load_state("domcontentloaded")
            print(f"  Upload page: {upload_page.url}")
            action_pause(upload_page, "upload page loaded")

            print(f"Attaching video ({file_size / 1024 / 1024:.1f} MB)...", flush=True)
            video_input = upload_page.locator('input[type="file"]').nth(0)
            video_input.wait_for(state="attached", timeout=20000)
            video_input.set_input_files(str(video_path))
            print("  Video attached ✓")
            upload_page.wait_for_timeout(2000)

            print(f"Typing title ({len(title)} chars)...", flush=True)
            title_el = upload_page.locator('input[placeholder="Title"]').first
            title_el.wait_for(state="visible", timeout=15000)
            type_human(upload_page, title_el, title)
            print("  Title typed ✓")
            action_pause(upload_page, "after title")

            print(f"Typing description ({len(description)} chars)...", flush=True)
            desc_el = upload_page.locator("textarea").first
            desc_el.wait_for(state="visible", timeout=10000)
            type_human(upload_page, desc_el, description)
            print("  Description typed ✓")
            action_pause(upload_page, "after description")

            print(f"Typing search terms: {search_terms}", flush=True)
            tags_el = upload_page.locator('input[placeholder="Search Terms"]').first
            tags_el.wait_for(state="visible", timeout=10000)
            type_human(upload_page, tags_el, search_terms)
            print("  Search terms typed ✓")
            action_pause(upload_page, "after tags")

            # Thumbnail — MANDATORY (Proceed silently no-ops without one).
            if has_thumb:
                print(f"Attaching custom thumbnail: {thumb_path}", flush=True)
                try:
                    thumb_input = upload_page.locator('input[type="file"]').nth(1)
                    thumb_input.wait_for(state="attached", timeout=10000)
                    thumb_input.set_input_files(str(thumb_path))
                    print("  Thumbnail attached ✓")
                except Exception as e:
                    print(f"  Warning: thumbnail attach failed ({str(e).splitlines()[0]}) — "
                          "falling back to Grab Thumbnail")
                    grab_thumbnail(upload_page)
            else:
                print("No thumbnail supplied — grabbing a frame off the video (BitChute requires one)...",
                      flush=True)
                grab_thumbnail(upload_page)
            action_pause(upload_page, "after thumbnail")

            print("Waiting for the video to finish uploading...", flush=True)
            wait_for_video(upload_page)

            # "Publish right away" (usually checked by default)
            try:
                publish_cb = upload_page.locator("input#publish").first
                publish_cb.wait_for(state="attached", timeout=5000)
                if not publish_cb.is_checked():
                    upload_page.locator('label[for="publish"]').click()
                    print("  Publish right away — toggled ON ✓")
                else:
                    print("  Publish right away — already checked ✓")
            except Exception:
                print("  Warning: publish checkbox not found via #publish — proceeding")
            upload_page.wait_for_timeout(800)

            url_before = upload_page.url
            print(f"  URL before Proceed: {url_before}")

            accepted = press_proceed(upload_page)
            if not accepted:
                print("  WARNING: BitChute never moved on to /content after Proceed")

            # The upload_code in the upload-page URL IS the final video ID (verified
            # 2/2 on 2026-08-07) — deterministic, beats scraping /content.
            code_match = re.search(r"[?&]upload_code=([A-Za-z0-9]+)", url_before)
            if code_match:
                video_url = f"https://www.bitchute.com/video/{code_match.group(1)}/"
            else:
                print("  URL capture: no upload_code in the upload URL — falling back to /content scrape.")
                try:
                    upload_page.goto("https://www.bitchute.com/content",
                                     wait_until="domcontentloaded")
                    upload_page.wait_for_timeout(8000)
                    video_url = upload_page.evaluate(
                        "(wantTitle) => { const norm = s => (s || '').replace(/\\s+/g, ' ')"
                        ".trim().toLowerCase(); const want = norm(wantTitle).slice(0, 40);"
                        " for (const a of document.querySelectorAll('a[href*=\"/video/\"]')) {"
                        " const card = a.closest('div, li, article') || a;"
                        " if (norm(card.innerText).includes(want)) {"
                        " return new URL(a.getAttribute('href'), location.origin).href; } }"
                        " return null; }", title)
                except Exception as e:
                    print(f"  URL capture failed: {str(e).splitlines()[0]}")

            live = bool(video_url) and is_live(upload_page, video_url, title)
            status = final_status(accepted, live)
            if status == "failed":
                reason = "Not published: BitChute never accepted Proceed and the video is not public"
                record_longform_failure("bitchute", metadata.get("title"), reason)
                raise RuntimeError(reason)
            if video_url:
                print(f"\nPosted: {video_url}")
                record_longform_post("bitchute", metadata.get("title"), video_url, status)
                print(f"POST OK platform=bitchute url={video_url}"
                      + ("" if live else " status=posted_unverified"), flush=True)
            else:
                print("\nPosted (processing) — video URL not captured.")
                print("WARNING: longs.json still says pending. Run scripts/_list_bitchute_content.py "
                      "and record the URL, otherwise the next run will re-upload this same video.")
                print("POST FAIL platform=bitchute reason=no-url-captured", flush=True)
            print("Done ✓")
            print("\nLeaving browser open 60s for settle/inspection.", flush=True)
            upload_page.wait_for_timeout(60000)
            sys.exit(0 if video_url else 1)
        except SystemExit:
            raise
        except Exception as err:
            print(f"\nFailed: {err}", file=sys.stderr, flush=True)
            print(f"POST FAIL platform=bitchute reason={str(err).splitlines()[0][:120]}", flush=True)
            try:
                page.wait_for_timeout(60000)
            except Exception:
                pass
            sys.exit(1)
        finally:
            try:
                context.close()
            except Exception:
                pass


if __name__ == "__main__":
    main()
