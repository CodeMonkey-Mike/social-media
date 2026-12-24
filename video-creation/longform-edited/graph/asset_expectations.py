"""asset_expectations.py: lists every asset a cover plan commits a video to.

One row for each picture or film that has to be made: its id, its kind, the folder it goes in, and `spec`, the text that says
what it is. That text goes into the builders' prompts and into visual-qa's. The assets node has what is missing built from this
list, verify_assets holds the disk against it, and the vertical cut makes its own versions of what is on it.

A new kind of asset is one more function and its place in LISTS, never a branch in another kind's.
"""
from collections.abc import Callable, Sequence
from typing import Any

from asset_folders import ASSET_FOLDERS

Row = dict[str, Any]           # one entry of a list in the plan
# {id, kind, folder, spec}, and on a whiteboard the plan's own `row`. A plain dict: vertical_graph.py hands it on as one.
Expectation = dict[str, Any]


# ── one row, by the list it comes from ──────────────────────────────────────────────────────────────────────────────
def _envato(e: Row) -> Expectation:
    return {"id": f"BR-{e.get('n')}", "kind": "envato", "folder": ASSET_FOLDERS["envato"],
            "spec": f"Envato video, query: {e.get('query')}; beat {e.get('beat')}; target {e.get('seconds')}s"
                    f"{'; LEADING continuous camera' if e.get('lead') else ''}"}


def _chatgpt(g: Row) -> Expectation:
    return {"id": f"IMG-{g.get('n')}", "kind": "chatgpt", "folder": ASSET_FOLDERS["chatgpt"],
            "spec": f"ChatGPT image: {g.get('prompt_concept')}; reference: {g.get('reference')}; beat {g.get('beat')}"}


def _receipt(r: Row) -> Expectation:
    return {"id": str(r.get("id")), "kind": "receipt", "folder": ASSET_FOLDERS["receipt"],
            "spec": f"Receipt proving: {r.get('claim')}; capture: {r.get('capture')}"
                    f"{'; VERIFY the claim at capture' if r.get('verify') else ''}"}


def _clip_insert(ci: Row) -> Expectation:   # a third-party clip with its OWN voice (skills/clip-inserts)
    return {"id": str(ci.get("id")), "kind": "clip-insert", "folder": ASSET_FOLDERS["clip-insert"],
            "spec": f"CLIP INSERT (own voice, audio KEPT, caption burned): {ci.get('who', '')} says "
                    f"{str(ci.get('says', ''))[:160]}; source {ci.get('source')} {ci.get('start')}-{ci.get('end')} "
                    f"({ci.get('seconds')}s); caption: {ci.get('caption')}"
                    f"{'; expect: ' + str(ci.get('expect')) if ci.get('expect') else ''}"}


CONTAINER_KINDS = {"animated-chart": "chart", "chart": "chart", "diagram": "diagram", "timeline": "diagram", "title": "title"}


def _container_kind(c: Row) -> str:
    """The kind of asset a container is. One the plan calls by any other word is a card, or a title when its id says so."""
    kind = CONTAINER_KINDS.get(str(c.get("kind", "")).lower())
    return kind or ("title" if str(c.get("id", "")).startswith("title-card") else "card")


def _container(c: Row) -> Expectation:
    k = _container_kind(c)
    return {"id": str(c.get("id")), "kind": k, "folder": ASSET_FOLDERS[k],
            "spec": f"{c.get('kind')} container: {c.get('shows')}; beats {', '.join(c.get('beats') or [])}"}


def _whiteboard(w: Row) -> Expectation:   # a hand-drawn beat rendered to assets/whiteboard/<id>.mp4 (whiteboard-beat.md)
    return {"id": str(w.get("id")), "kind": "whiteboard", "folder": ASSET_FOLDERS["whiteboard"], "row": w,
            "spec": f"WHITEBOARD beat {w.get('id')} ({w.get('pen')} pen, {w.get('canvas')}, "
                    f"{float(w.get('tOut') or 0) - float(w.get('tIn') or 0):.1f}s): {str(w.get('scene', ''))[:300]}. A video "
                    "slot's .mid.png of a whiteboard beat is MID-DRAW: a partly drawn hand-drawn scene on paper is expected; "
                    "judge legibility, the pen, nothing clipped or overlapping, numbers as planned"}


# the plan's lists, in the order their assets are listed
LISTS: tuple[tuple[str, Callable[[Row], Expectation]], ...] = (
    ("envato_list", _envato), ("chatgpt_list", _chatgpt), ("receipts", _receipt), ("clip_inserts", _clip_insert),
    ("containers", _container), ("whiteboards", _whiteboard))


# ── the chapter titles no container names ───────────────────────────────────────────────────────────────────────────
def _title(cid: str, ch: str, b: Row) -> Expectation:
    return {"id": cid, "kind": "title", "folder": ASSET_FOLDERS["title"],
            "spec": f"{b.get('what') or 'TITLE CARD'} (chapter title slide, the locked title-slide style, the chapter accent "
                    f"per chapter_themes when present); beat {ch}@{b.get('tIn')}"}


def _chapters_with_a_title(containers: Sequence[Row]) -> set[str]:
    return {str(bt).split("@")[0].replace(" ", "") for c in containers if _container_kind(c) == "title"
            for bt in (c.get("beats") or [])}


def _other_titles(cover_beats: Sequence[Row], have_ids: set[str], have_ch: set[str]) -> list[Expectation]:
    """The title beats whose id and whose chapter are not there yet."""
    # A planned chapter TITLE beat is a renderable even when no container row names it (retire-early, 2026-10-10: four
    # title beats, no title containers, and the factory never built the cards). Deduped by id AND by chapter.
    titles: list[Expectation] = []
    for b in cover_beats:
        if str(b.get("cover_type", "")).lower() != "title":
            continue
        ch = str(b.get("chapter", "")).replace(" ", "")
        cid = str(b.get("asset") or f"title-{ch}")
        if cid in have_ids or ch in have_ch:
            continue
        have_ids.add(cid)
        have_ch.add(ch)
        titles.append(_title(cid, ch, b))
    return titles


# ── the whole plan ──────────────────────────────────────────────────────────────────────────────────────────────────
def asset_expectations(plan: dict[str, Any]) -> list[Expectation]:
    """Every renderable the cover plan commits to: [{id, kind, folder, spec}]."""
    exp = [expect(row) for key, expect in LISTS for row in plan.get(key) or []]
    return exp + _other_titles(plan.get("cover_beats") or [], {e["id"] for e in exp},
                               _chapters_with_a_title(plan.get("containers") or []))
