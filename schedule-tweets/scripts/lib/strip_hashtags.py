# strip_hashtags.py — CANONICAL Python port of lib/strip-hashtags.js (2026-08-11,
# posting-tail migration; the JS twin was DELETED 2026-11-22). Plain canonical-port
# header — no machine line. Every function is pure except caption_or_stop, the posters'
# clean stop (a line on stderr, exit 1).
#
# Shared caption builder for vertical-short posters.
#
# MODEL (2026-06-05, per Mike): the `tags` array on each short is the SINGLE SOURCE OF TRUTH for
# hashtags. Stored captions are kept HASHTAG-FREE. At post time, each platform poster calls
# caption_or_stop() (YouTube calls build_caption() itself), and build_caption() strips any stray
# #hashtags from the caption and appends the first N tags
# (the most relevant, by array order) as #Hashtags — N per the platform's limit below. This bakes
# the "X max 2 / BitChute 3 / others 5-6" policy into the posters instead of hand-authoring it.
#
# Rumble appends 0 hashtags to the description (it has a dedicated tags input box, filled separately
# from short.tags). YouTube appends 3 to the description AND sends the full array to its tags field.
# $cashtags ($KAS, $BTC) are NOT hashtags and always pass through untouched.
#
# 1:1 port: same exported function names (snake_cased), same regex semantics, same
# per-platform hashtag limits/order. Divergences (order D1-8, 2026-12-21): build_caption builds
# a missing text (None) as an empty one, never as the word "None" (the JS built "null"); and
# has_caption_text + caption_or_stop are new: a short with no caption text (missing, empty or
# hashtags only) stops the poster before it posts or writes the queue.
import re
import sys

# Per-platform count of hashtags appended to the caption/description from `short.tags`.
PLATFORM_HASHTAG_LIMITS = {
    "x": 2,          # X caps tightly; the 2 most relevant only
    "tiktok": 5,
    "ig_reels": 5,
    "facebook": 5,
    "bitchute": 3,   # BitChute allows ~3
    "rumble": 0,     # Rumble uses its dedicated tags box (short.tags) — no hashtags in the description
    "yt_shorts": 3,  # 3 in the description (YouTube surfaces the first 3); full array also goes to the YT tags field
}


def strip_hashtags(text: str | None) -> str | None:
    """Tidy whitespace only. Kept for backward compat (some callers/tools may still import it)."""
    if not text:
        return text
    out = str(text)
    out = re.sub(r"[ \t]{2,}", " ", out)
    out = re.sub(r"[ \t]+$", "", out, flags=re.MULTILINE)
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out.strip()


def remove_hashtags(text: str | None) -> str | None:
    """Remove #hashtag tokens (NOT $cashtags), then tidy whitespace."""
    if not text:
        return text
    out = str(text)
    # drop #word tokens, keep the preceding char
    out = re.sub(r"(^|[\s(])#[A-Za-z0-9_]+", r"\1", out)
    out = re.sub(r"[ \t]{2,}", " ", out)
    out = re.sub(r"[ \t]+$", "", out, flags=re.MULTILINE)
    out = re.sub(r"[ \t]+\n", "\n", out)
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out.strip()


def to_hashtag(tag: str | None) -> str:
    """Convert a raw tag to a hashtag form: "KaspaWiseman" -> "#KaspaWiseman"
    (strip any spaces/punctuation; tag boxes keep spaces, captions don't)."""
    clean = re.sub(r"[^A-Za-z0-9]", "", str(tag or ""))
    return ("#" + clean) if clean else ""


def build_caption(text: str | None, tags: list[str] | None, platform: str) -> str:
    """Build the final caption/description for a platform: hashtag-free base +
    the first N tags as #Hashtags. A missing text builds as an empty one."""
    base = remove_hashtags(text) or ""
    n = PLATFORM_HASHTAG_LIMITS.get(platform, 0)
    if n <= 0:
        return base
    tags_line = " ".join(filter(None, (to_hashtag(t) for t in (tags or [])[:n])))
    return f"{base}\n\n{tags_line}" if tags_line else base


def has_caption_text(text: str | None) -> bool:
    """True when words are left once the hashtags are out: None, "" and hashtags-only text are no caption."""
    return bool(remove_hashtags(text))


def caption_or_stop(text: str | None, tags: list[str] | None, platform: str,
                    short_id: str | None, title: str | None) -> str:
    """The caption a short poster posts, or its clean stop for a short with no caption text: one line on stderr and
    exit 1, before anything is posted or written to the queue, as a poster stops for a missing video file."""
    if not has_caption_text(text):
        print(f"No caption text for {platform}: {short_id}: {title} (the caption is missing, empty or hashtags "
              "only). Nothing posted and shorts.json unchanged: add the caption, then run again.", file=sys.stderr)
        sys.exit(1)
    return build_caption(text, tags, platform)
