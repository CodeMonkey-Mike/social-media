"""tab_target.py: what a tab opens: a captured clip its own local player page, any other tab its URL (cut out of
discussion.py, order D3-1, ticket T25, 2026-12-24).

Three users: discussion.py for the listing and the tabs it opens, tab_check.py, which works each target out again for
itself, and clip_capture.py, which writes a new clip's page.
"""
from pathlib import Path

from discussion_types import Json

PLAYER = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>html,body{{margin:0;height:100%;background:#000}}video{{width:100%;height:100%;object-fit:contain;display:block;outline:none}}</style>
</head><body><video src="{src}" controls preload="auto"></video>
<script>
const v = document.querySelector('video');
v.focus();
addEventListener('keydown', e => {{
  if (e.code === 'Space' && e.target !== v) {{ e.preventDefault(); v.paused ? v.play() : v.pause(); }}
  if (e.key === 'r' || e.key === 'R') {{ v.currentTime = 0; v.pause(); }}
}});
</script></body></html>
"""


def write_player(mp4: Path, title: str) -> Path:
    """Why a page and not the bare mp4: Chrome AUTOPLAYS a video opened directly, with sound, background tabs included
    (measured 2026-11-05), so a window of clip tabs would all talk at once and be over before Mike reached them. This
    page holds on the first frame until he presses space (or clicks play). R goes back to the start."""
    page = mp4.with_suffix(".html")
    page.write_text(PLAYER.format(title=title.replace("<", ""), src=mp4.name), encoding="utf-8")
    return page


def tab_target(tab: Json) -> str | None:
    """What actually opens: an approved clip's local PLAYER page, every other tab's URL. None = not ready (a clip not
    captured yet, or a local chart still 'pending' its build)."""
    if tab["kind"] == "clip":
        f = tab.get("file")
        if not f or not Path(f).is_file():
            return None
        return write_player(Path(f).resolve(), tab["label"]).as_uri()
    return None if tab["url"].startswith("pending") else tab["url"]


def tab_targets(rows: list[tuple[int, Json, Json]]) -> list[str | None]:
    """tab_target of each row, in row order, worked out once: it looks at the disk and writes a clip's player page."""
    return [tab_target(tab) for _, _, tab in rows]
