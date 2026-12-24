"""page_rows.py: builds the pieces of HTML the dashboard's tabs share: a row and the idea under it."""
from js_compat import js_str
from radar_types import Json


def esc(s: object) -> str:
    return (js_str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&#39;"))


def video_row(href: str, thumb: str, title: str, meta_html: str) -> str:
    thumb_html = ('<img class="video-thumb" src="' + esc(thumb) + '" loading="lazy" alt="">' if thumb
                  else '<div class="video-thumb thumb-ph">&#128240;</div>')
    return ('<a class="video-row" href="' + esc(href) + '" target="_blank" rel="noopener">'
            + thumb_html
            + '<div class="video-info">'
            + '<div class="video-title">' + esc(title) + "</div>"
            + '<div class="video-meta">' + meta_html + "</div>"
            + "</div>"
            + "</a>")


def idea_block_for(ideas: list[Json], tab: str, key: str, rendered: set[int]) -> str:
    """Render the idea block for a row if an un-rendered idea matches its key."""
    for n, idea in enumerate(ideas):
        if idea.get("tab") == tab and key in idea["match"] and n not in rendered:
            rendered.add(n)
            titles = "".join(
                "<li>" + ("<strong>" + esc(t) + "</strong> &#11088;" if i == 0 else esc(t)) + "</li>"
                for i, t in enumerate(idea["titles"]))
            return ('<div class="idea">'
                    + '<div class="idea-head">&#127916; Video idea &middot; ' + esc(idea["story"]) + "</div>"
                    + '<ol class="idea-titles">' + titles + "</ol>"
                    + "</div>")
    return ""
