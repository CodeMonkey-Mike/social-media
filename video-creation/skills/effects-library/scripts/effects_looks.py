"""effects_looks.py: the LOOKS a theme keeps on record (Mike, 2027-01-01, on four board camera looks: "put them on record in the
gallery ... just so we can reference them in case I want to do that look in the future").

A device is a move; a LOOK is the paint: the wall, the materials, the colours, the character. A theme row may carry `looks`, a list of
{id, label, folder, what, pick_it_for, watch_out, used_in, pictures: [{file, shows}]}. `folder` is under assets/effects/ and holds each
picture's .html source beside it, the shared CSS and JS, and look.md (wall, material, colours with hex, type, what would move well).
The sources are tracked; the .png pictures are git-ignored like every picture here (lost: open the .html at 1920x1080 and shoot it).

effects_gallery.py draws the cards, effects_catalog.py `check` runs `look_fails` and its `report` prints `looks_line`.
"""
import html
from pathlib import Path
from typing import Any
from urllib.parse import quote


def theme_looks(theme: dict[str, Any]) -> list[dict[str, Any]]:
    """A theme's looks, in its order (empty when it keeps none)."""
    return [x for x in theme.get("looks") or [] if isinstance(x, dict)]


def look_pictures(look: dict[str, Any]) -> list[dict[str, Any]]:
    """A look's pictures: the file name and what it shows."""
    return [x for x in look.get("pictures") or [] if isinstance(x, dict)]


def look_fails(themes: dict[str, Any], effects: Path) -> list[str]:
    """One line for every file a look needs and the disk does not have: its look.md, and each picture with its .html source."""
    out: list[str] = []
    for tid, theme in themes.items():
        for look in theme_looks(theme):
            pictures = [str(p.get("file")) for p in look_pictures(look)]
            needed = ["look.md", *pictures, *(Path(p).with_suffix(".html").name for p in pictures)]
            folder = effects / str(look.get("folder"))
            out += [f"theme {tid}: look {look.get('id')!r} is missing {name} in {look.get('folder')}"
                    for name in needed if not (folder / name).is_file()]
            if not pictures:
                out.append(f"theme {tid}: look {look.get('id')!r} names no pictures")
    return out


def looks_line(theme: dict[str, Any]) -> str:
    """The report's line for a theme's looks ('' when it keeps none)."""
    names = [f"{x.get('label')} ({x.get('folder')})" for x in theme_looks(theme)]
    return f"   looks: {', '.join(names)}" if names else ""


def looks_badge(theme: dict[str, Any]) -> str:
    """The root card's badge ('' when the theme keeps no looks)."""
    n = len(theme_looks(theme))
    return f'<span class="badge look">{n} look(s)</span>' if n else ""


def _esc(s: object) -> str:
    return html.escape(str(s if s is not None else ""), quote=True)


def _picture(look: dict[str, Any], picture: dict[str, Any]) -> str:
    """One picture, a link to itself at full size. A theme page sits two folders under assets/effects/."""
    src = "../../" + quote(f"{look.get('folder')}/{picture.get('file')}")
    shows = _esc(picture.get("shows"))
    return (f'<div class="player"><a href="{src}"><img loading="lazy" src="{src}" alt="{_esc(look.get("label"))}: {shows}"></a>'
            f'<div class="cap">{shows}</div></div>')


def look_card(look: dict[str, Any]) -> str:
    """One look: what it is, when to pick it, what to watch out for, where it was used, and its pictures."""
    notes = [("Pick it for", look.get("pick_it_for")), ("Watch out", look.get("watch_out")), ("Used in", look.get("used_in"))]
    lines = "".join(f'<p class="motion"><b>{name}:</b> {_esc(text)}</p>' for name, text in notes if text)
    pictures = "".join(_picture(look, p) for p in look_pictures(look))
    return (f'<section class="dev" id="look-{_esc(look.get("id"))}"><h2>{_esc(look.get("label"))}<span class="id">{_esc(look.get("folder"))}</span></h2>'
            f'<p class="trigger">{_esc(look.get("what"))}</p>{lines}<div class="players">{pictures}</div></section>')


def look_cards(theme: dict[str, Any]) -> list[str]:
    """The looks of a theme page under their heading, then a heading for the moves below. Nothing for a theme that keeps no looks."""
    looks = theme_looks(theme)
    if not looks:
        return []
    return ['<h2 class="group">Looks</h2>', *(look_card(x) for x in looks), '<h2 class="group">Moves</h2>']
