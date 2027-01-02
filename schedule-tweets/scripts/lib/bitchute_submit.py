"""The end of a BitChute longform upload: wait for the video, press Proceed, and prove that it is live.

Why (2027-01-02): Proceed is enabled while the video is still uploading. Pressed too early, BitChute opens an
"ERROR! missing video - try upload again" pop-up that stays over the page and blocks every later click, so the robinhood
documentary timed out after 15 minutes, and the script still recorded it as posted.
"""
import re
import time
from typing import Any

UPLOAD_MAX_S = 60 * 60
POLL_MS = 3000
SUBMIT_TRIES = 10
RETRY_PAUSE_MS = 30000       # after a pop-up, so that the tries last longer than a slow upload
SUBMIT_WAIT_S = 90
SUBMIT_BUTTON = 'button.btn.btn-primary[type="submit"]'
POPUP_TEXT = "text=/missing (video|thumbnail)|try upload again/i"
LIVE_TRIES = 20
LIVE_WAIT_MS = 15000
USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/120 Safari/537.36")

# The page's first FilePond box is the video's, the second is the thumbnail's.
VIDEO_STATE_JS = r"""() => {
  const root = document.querySelector('.filepond--root');
  const item = root && root.querySelector('.filepond--item');
  const status = item && item.querySelector('.filepond--file-status-main');
  return { state: (item && item.getAttribute('data-filepond-item-state')) || '',
           text: ((status && status.textContent) || '').trim() };
}"""


def video_upload_step(state: str, text: str) -> str:
    """'done', 'failed' or 'uploading', from what the video's upload box shows."""
    if "error" in state or re.search(r"error", text, re.I):
        return "failed"
    if state == "processing-complete" or re.fullmatch(r"upload complete", text, re.I):
        return "done"
    return "uploading"


def wait_for_video(page: Any, max_s: float = UPLOAD_MAX_S) -> None:
    """Return once the video itself has finished uploading. Raises when it failed or ran out of time."""
    start, shown = time.monotonic(), ""
    while True:
        box = page.evaluate(VIDEO_STATE_JS)
        step = video_upload_step(box["state"], box["text"])
        if step == "done":
            print("  Video upload complete ✓", flush=True)
            return
        if step == "failed":
            raise RuntimeError(f"BitChute reports a failed video upload: {box['text'] or box['state']}")
        if time.monotonic() - start > max_s:
            raise RuntimeError(f"Video still not uploaded after {max_s / 60:.0f} min (last: {box['text'] or 'no status'})")
        if box["text"] != shown:
            shown = box["text"]
            print(f"  {shown}", flush=True)
        page.wait_for_timeout(POLL_MS)


def close_popup(page: Any) -> str | None:
    """Close BitChute's error pop-up. Returns what it said, or None when there is none."""
    popup = page.locator(POPUP_TEXT).first
    if not popup.is_visible():
        return None
    said = popup.inner_text().strip()
    page.get_by_role("button", name="Close", exact=True).last.click(timeout=5000)
    page.wait_for_timeout(1000)
    return said


def _accepted(page: Any, wait_s: float) -> bool:
    """True once the page reaches /content. False when a pop-up opens first or the time is up."""
    end = time.monotonic() + wait_s
    while time.monotonic() < end:
        if "/content" in page.url:
            return True
        if page.locator(POPUP_TEXT).first.is_visible():
            return False
        page.wait_for_timeout(1000)
    return False


def press_proceed(page: Any, tries: int = SUBMIT_TRIES, wait_s: float = SUBMIT_WAIT_S,
                  pause_ms: float = RETRY_PAUSE_MS) -> bool:
    """Press Proceed until BitChute moves on to /content, closing its error pop-up between tries."""
    for attempt in range(1, tries + 1):
        if "/content" in page.url:          # the last press went through after its wait had ended
            return True
        try:
            said = close_popup(page)
            if said:
                print(f"  Closed BitChute's pop-up: {said!r}", flush=True)
                page.wait_for_timeout(pause_ms)
            page.locator(SUBMIT_BUTTON).first.click(timeout=10000)
            print(f"  Proceed pressed ({attempt}/{tries})", flush=True)
        except Exception as e:
            print(f"  Proceed {attempt}/{tries} failed: {str(e).splitlines()[0]}", flush=True)
        if _accepted(page, wait_s):
            print("  Redirected to /content ✓", flush=True)
            return True
    return False


def _plain(s: str) -> str:
    s = re.sub(r"&#0?39;|&#x27;|&apos;", "'", s.lower())
    s = s.replace("&amp;", "&").replace("&quot;", '"')
    return re.sub(r"\s+", " ", s).strip()


def page_shows_title(html: str, title: str) -> bool:
    """A video that doesn't exist still answers, with the site's own name as its og:title."""
    found = re.search(r'og:title"\s+content="([^"]*)"', html, re.I)
    want = _plain(title)[:40]
    return bool(found and want and want in _plain(found.group(1)))


def is_live(page: Any, url: str, title: str, tries: int = LIVE_TRIES, wait_ms: float = LIVE_WAIT_MS) -> bool:
    """True once the public video page carries this video's title."""
    for attempt in range(1, tries + 1):
        try:
            html = page.context.request.get(url, timeout=20000, headers={"User-Agent": USER_AGENT}).text()
            if page_shows_title(html, title):
                print("  The public page shows the video ✓", flush=True)
                return True
        except Exception as e:
            print(f"  Live check {attempt}/{tries}: {str(e).splitlines()[0]}", flush=True)
        if attempt < tries:
            page.wait_for_timeout(wait_ms)
    return False


def final_status(accepted: bool, live: bool) -> str:
    """What the queue records: posted only with proof that the video is public."""
    if live:
        return "posted"
    return "posted_unverified" if accepted else "failed"
