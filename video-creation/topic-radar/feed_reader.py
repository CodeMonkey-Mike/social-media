"""feed_reader.py: reads the text of a feed (YouTube's, RSS or Atom) into its entries.

Every entry comes back, whatever its date. The regexes match what JavaScript's would (js_compat.py).
"""
import re

from js_compat import DOT, JS_SPACE, JS_TRIM
from radar_types import RssItem, Video


def decode_entities(s: str) -> str:
    s = re.sub(r"<!\[CDATA\[([\s\S]*?)\]\]>", lambda m: m.group(1), s)
    s = (s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"'))
    s = re.sub(r"&#0?39;", "'", s).replace("&apos;", "'")
    s = re.sub(r"&#([0-9]+);", lambda m: chr(int(m.group(1))), s)
    return s.strip(JS_TRIM)


def _get(block: str, pattern: str) -> str:
    m = re.search(pattern, block)
    return (m.group(1) if m else "") or ""


def parse_feed(xml: str) -> list[Video]:
    """Minimal Atom parsing: YouTube's feed shape is stable and machine-generated."""
    entries: list[Video] = []
    for block in xml.split("<entry>")[1:]:
        views = _get(block, r'<media:statistics views="([0-9]+)"')
        entries.append({
            "videoId": _get(block, "<yt:videoId>(" + DOT + "*?)</yt:videoId>"),
            "title": decode_entities(_get(block, r"<title>([\s\S]*?)</title>")),
            "published": _get(block, "<published>(" + DOT + "*?)</published>"),
            "thumb": _get(block, '<media:thumbnail url="(' + DOT + '*?)"'),
            "views": int(views) if views else 0,
        })
    return entries


def parse_rss_items(xml: str) -> list[RssItem]:
    """RSS 2.0 <item> feeds and Atom <entry> feeds both come through here; normalized to
    {title, link, pubDate, thumb}."""
    item_re = "<item[" + JS_SPACE + ">]"
    entry_re = "<entry[" + JS_SPACE + ">]"
    is_atom = not re.search(item_re, xml) and bool(re.search(entry_re, xml))
    items: list[RssItem] = []
    for block in re.split(entry_re if is_atom else item_re, xml)[1:]:
        items.append({
            "title": decode_entities(_get(block, r"<title[^>]*>([\s\S]*?)</title>")),
            "link": (decode_entities(_get(block, r'<link[^>]*href="([^"]+)"')) if is_atom
                     else decode_entities(_get(block, r"<link>([\s\S]*?)</link>"))),
            "pubDate": (_get(block, r"<pubDate>([\s\S]*?)</pubDate>")
                        or _get(block, r"<published>([\s\S]*?)</published>")
                        or _get(block, r"<updated>([\s\S]*?)</updated>")),
            "thumb": (_get(block, r'<media:(?:content|thumbnail)[^>]*url="([^"]+)"')
                      or _get(block, r'<enclosure[^>]*url="([^"]+)"')),
        })
    return items
