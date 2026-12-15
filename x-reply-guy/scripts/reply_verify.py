"""reply_verify.py: after clicking Post on an X reply, wait for proof that it was sent (2026-12-10).

Either signal counts:
  - X's "Your post was sent" toast. It is the one signal that still works on the tweet page, where the inline
    "Post your reply" box keeps a composer textarea on screen after a successful post;
  - the composer textarea going away (the popup reply box closed).

Used by post_image_reply.py and post_gif_reply.py. Before this, the image helper saw the toast but still returned
"uncertain" when the composer stayed on screen, and the GIF helper never looked for the toast, so every GIF reply
came back "uncertain" although it had posted (2026-12-10: the @MustStopMurad GIF reply was live 1 s after Post).
"""

from __future__ import annotations

import time
from typing import Any

SENT_JS = """
() => {
    const toasts = Array.from(document.querySelectorAll('[data-testid="toast"]'));
    const toast = toasts.some(t => /post was sent|reply was sent/i.test(t.textContent || ''));
    const ta = document.querySelector('[data-testid="tweetTextarea_0"]');
    const open = !!ta && ta.offsetParent !== null;
    return { toast, open };
}
"""


def wait_for_sent(page: Any, seconds: float = 12.0, poll_ms: int = 400) -> tuple[bool, bool]:
    """Poll until X shows the sent toast or the composer closes, or `seconds` pass.
    Returns (toast_seen, composer_closed)."""
    toast_seen = composer_closed = False
    deadline = time.time() + seconds
    while time.time() < deadline:
        try:
            state = page.evaluate(SENT_JS)
            toast_seen = toast_seen or bool(state.get("toast"))
            composer_closed = composer_closed or not state.get("open", True)
            if toast_seen or composer_closed:
                break
        except Exception:
            pass  # right after Post the page can be mid-navigation: look again
        page.wait_for_timeout(poll_ms)
    return toast_seen, composer_closed


def outcome(toast_seen: bool, composer_closed: bool) -> str:
    """"posted" when either signal was seen, else "uncertain" (which still almost always posted: never retry)."""
    return "posted" if (toast_seen or composer_closed) else "uncertain"
