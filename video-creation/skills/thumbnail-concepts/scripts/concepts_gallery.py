"""concepts_gallery.py: the THUMBNAIL CONCEPTS browse page (video-creation/skills/thumbnail-concepts/thumbnail-concepts.md).

  python video-creation/skills/thumbnail-concepts/scripts/concepts_gallery.py          # rebuild assets/thumbnail-concepts/browse/gallery.html
  python video-creation/skills/thumbnail-concepts/scripts/concepts_gallery.py check    # the catalog against its rules + which pictures are missing here

One page, like the effects browser (assets/effects/browse/): a section per SET (one video's examples), a card per
CONCEPT with the finished example, what it shows, the look it takes, how it was made and the recipe to copy, then
every concept again at PHONE SIZE on YouTube's dark page and on its white page (the size a viewer picks at).
The page reads only assets/thumbnail-concepts/library.json and links the pictures by relative path. The pictures are
git-ignored, so `check` only LISTS the ones this machine lacks; a broken catalog row is what makes it fail.
"""
from __future__ import annotations

import html
import io
import json
import sys
from pathlib import Path
from typing import Any
from urllib.parse import quote

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

LIBRARY = Path(__file__).resolve().parents[3] / "assets" / "thumbnail-concepts"
CATALOG = LIBRARY / "library.json"
PAGE = LIBRARY / "browse" / "gallery.html"
MODES = ("light", "dark", "face")
STATUSES = ("winner", "example", "kept")
REQUIRED = ("set", "n", "name", "mode", "look", "words", "picture", "file", "made_with", "words_in_code", "use_for", "status")
Row = dict[str, Any]

CSS = """
:root{color-scheme:dark;--bg:#0c0d10;--card:#15171c;--line:#23262d;--text:#e8eaed;--muted:#8a90a0;--accent:#3fd0ff;--win:#5fe0a5}
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--text);line-height:1.45}
header,section{padding:20px 28px;border-bottom:1px solid var(--line)}
h1{margin:0 0 6px;font-size:22px} h2{margin:0 0 4px;font-size:18px} h3{margin:10px 0 4px;font-size:16px}
p{margin:4px 0} .muted{color:var(--muted)} .brief{max-width:1100px;color:var(--muted);font-size:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(440px,1fr));gap:18px;margin-top:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}
.card.winner{border-color:var(--win)}
.card img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;background:#000}
.body{padding:12px 14px 14px;font-size:14px}
.badge{display:inline-block;font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;padding:2px 8px;border-radius:999px;
  border:1px solid var(--line);color:var(--muted);margin:0 6px 4px 0}
.badge.winner{color:#06140d;background:var(--win);border-color:var(--win)}
.words{font-weight:700} dl{margin:8px 0 0;display:grid;grid-template-columns:86px 1fr;gap:3px 10px} dt{color:var(--muted)} dd{margin:0}
details{margin-top:8px} summary{cursor:pointer;color:var(--accent)} pre{white-space:pre-wrap;font-size:12px;color:var(--muted);margin:6px 0 0}
a{color:var(--accent)} code{font-size:12.5px}
.phone{display:flex;flex-wrap:wrap;gap:14px;padding:16px;border-radius:12px;margin-top:10px}
.phone.dark{background:#0f0f0f} .phone.white{background:#fff;color:#0f0f0f}
.phone figure{margin:0;width:168px} .phone img{width:168px;height:94.5px;object-fit:cover;border-radius:8px;display:block}
.phone figcaption{font-size:11px;margin-top:3px}
"""


def load_library(path: Path = CATALOG) -> Row:
    return json.loads(path.read_text(encoding="utf-8"))


def file_url(rel: str) -> str:
    """A catalog path (relative to the library folder) as a link from browse/gallery.html."""
    return "../" + quote(rel.replace("\\", "/"))


def row_problems(cid: str, row: Row, sets: Row) -> list[str]:
    """What is wrong with one concept row (an empty list = nothing)."""
    out = [f"{cid}: no `{key}`" for key in REQUIRED if key not in row]
    if out:
        return out
    if row["set"] not in sets:
        out.append(f"{cid}: its set `{row['set']}` is not in `sets`")
    if row["mode"] not in MODES:
        out.append(f"{cid}: mode `{row['mode']}` is not one of {', '.join(MODES)}")
    if row["status"] not in STATUSES:
        out.append(f"{cid}: status `{row['status']}` is not one of {', '.join(STATUSES)}")
    written = " ".join([str(row.get("tag", "")), *[str(w) for w in row["words"]]])
    if "\u2014" in written or "\u2013" in written:
        out.append(f"{cid}: a dash in its words (no em dashes on a thumbnail)")
    return out


def set_problems(sid: str, set_row: Row, concepts: Row) -> list[str]:
    """What is wrong with one set: its winner, and two concepts sharing a number."""
    out: list[str] = []
    mine = {cid: row for cid, row in concepts.items() if row.get("set") == sid}
    winner = set_row.get("winner")
    shipped = sorted(cid for cid, row in mine.items() if row.get("status") == "winner")
    if shipped != ([winner] if winner else []):
        out.append(f"set {sid}: `winner` is {winner!r} but the rows marked winner are {shipped}")
    numbers = [row.get("n") for row in mine.values()]
    if len(numbers) != len(set(numbers)):
        out.append(f"set {sid}: two concepts share a number")
    return out


def problems(lib: Row) -> list[str]:
    """Every broken rule in the catalog."""
    sets, concepts = lib.get("sets", {}), lib.get("concepts", {})
    out: list[str] = []
    for cid, row in concepts.items():
        out += row_problems(cid, row, sets)
    for sid, set_row in sets.items():
        out += set_problems(sid, set_row, concepts)
    return out


def missing_files(lib: Row, root: Path = LIBRARY) -> list[str]:
    """The pictures the catalog names that are not on this machine (they are git-ignored, so this is a list, not a failure)."""
    out: list[str] = []
    for cid, row in lib.get("concepts", {}).items():
        for rel in [row.get("file", ""), row.get("art", ""), *row.get("refs", [])]:
            if rel and not (root / rel).exists():
                out.append(f"{cid}: {rel}")
    return out


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def badges(row: Row) -> str:
    items = [("winner", "winner")] if row["status"] == "winner" else []
    words = "words in code" if row["words_in_code"] else "words in the picture"
    items.append(("", row["mode"]))
    if row.get("family") and row["family"] != words:          # a family named after its words would say it twice
        items.append(("", row["family"]))
    items.append(("", words))
    return "".join(f'<span class="badge {cls}">{esc(text)}</span>' for cls, text in items)


def links(row: Row) -> str:
    """Links to the full-size example, the picture alone and the style references."""
    out = [f'<a href="{file_url(row["file"])}">full size</a>']
    if row.get("art"):
        out.append(f'<a href="{file_url(row["art"])}">the picture alone</a>')
    out += [f'<a href="{file_url(ref)}">reference {i}</a>' for i, ref in enumerate(row.get("refs", []), 1)]
    return " · ".join(out)


def concept_card(cid: str, row: Row) -> str:
    """One concept: the example, what is written on it, the look, how it was made, the recipe to copy."""
    facts = [("Look", row["look"]), ("Picture", row["picture"]), ("Made with", row["made_with"]), ("Use it for", row["use_for"])]
    if row.get("type"):
        facts.insert(2, ("Type", row["type"]))
    if row.get("recipe"):
        facts.append(("Recipe", f'{row["recipe"]}()'))
    if row.get("notes"):
        facts.append(("Notes", row["notes"]))
    rows = "".join(f"<dt>{esc(key)}</dt><dd>{esc(value)}</dd>" for key, value in facts)
    prompt = f'<details><summary>The brief the picture was made from</summary><pre>{esc(row["prompt"])}</pre></details>' if row.get("prompt") else ""
    return (f'<article class="card {esc(row["status"])}" id="{esc(cid)}">'
            f'<a href="{file_url(row["file"])}"><img loading="lazy" src="{file_url(row["file"])}" alt="{esc(row["name"])}"></a>'
            f'<div class="body"><h3>{esc(row["n"])} · {esc(row["name"])}</h3>{badges(row)}'
            f'<p class="words">{esc(" / ".join(str(w) for w in row["words"]))}</p>'
            f'<dl>{rows}</dl><p>{links(row)}</p>{prompt}</div></article>')


def set_concepts(sid: str, concepts: Row) -> list[tuple[str, Row]]:
    """A set's concepts, in the order of their numbers."""
    return sorted(((cid, row) for cid, row in concepts.items() if row["set"] == sid), key=lambda item: int(item[1]["n"]))


def phone_strip(items: list[tuple[str, Row]], tone: str) -> str:
    """Every concept of a set at phone size on one page colour (`dark` or `white`)."""
    figures = "".join(f'<figure><img loading="lazy" src="{file_url(row["file"])}" alt=""><figcaption>{esc(row["n"])} · {esc(row["name"])}</figcaption></figure>'
                      for _, row in items)
    return f'<div class="phone {tone}">{figures}</div>'


def set_section(sid: str, set_row: Row, concepts: Row) -> str:
    items = set_concepts(sid, concepts)
    recipes = f'<p class="muted">Recipes: <code>{esc(set_row["recipes"])}</code></p>' if set_row.get("recipes") else ""
    cards = "".join(concept_card(cid, row) for cid, row in items)
    return (f'<section id="{esc(sid)}"><h2>{esc(set_row["label"])}</h2>'
            f'<p class="muted">{esc(set_row["video"])} · {esc(set_row["track"])} · {esc(set_row["date"])} · {len(items)} concepts</p>'
            f'<p class="brief">{esc(set_row["brief"])}</p>{recipes}<div class="grid">{cards}</div>'
            f'<h3>At phone size</h3>{phone_strip(items, "dark")}{phone_strip(items, "white")}</section>')


def page(lib: Row) -> str:
    sets, concepts = lib["sets"], lib["concepts"]
    sections = "".join(set_section(sid, set_row, concepts) for sid, set_row in sets.items())
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>Thumbnail concepts</title><style>{CSS}</style></head><body>"
            f'<header><h1>Thumbnail concepts</h1><p class="muted">{len(concepts)} concepts in {len(sets)} sets. '
            "A concept is a finished example, the picture it was built on and the recipe to make the next one. "
            "How to use one: <code>video-creation/skills/thumbnail-concepts/thumbnail-concepts.md</code></p></header>"
            f"{sections}</body></html>\n")


def main(argv: list[str]) -> int:
    lib = load_library()
    broken = problems(lib)
    for line in broken:
        print("PROBLEM", line)
    if argv[:1] == ["check"]:
        for line in missing_files(lib):
            print("not on this machine:", line)
        print(f"THUMBNAIL-CONCEPTS {'FAIL' if broken else 'PASS'} ({len(lib['concepts'])} concepts, {len(broken)} problems)")
        return 1 if broken else 0
    if broken:
        return 1
    PAGE.parent.mkdir(parents=True, exist_ok=True)
    PAGE.write_text(page(lib), encoding="utf-8", newline="\n")
    print(f"wrote {PAGE} ({len(lib['concepts'])} concepts)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
