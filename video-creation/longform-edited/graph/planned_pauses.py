"""planned_pauses.py: reads from a video's documents where its voice has to pause.

AS-RECORDED.md has the title cards (chapter_headers.py reads those), EDIT-PLAN.md the beat pauses, COVER-PLAN.json the clip inserts.
Every second is one of the final spine.
"""
import json
import re
from pathlib import Path
from typing import NamedTuple, Optional

import common as C
from asset_files import asset_files
from asset_folders import ASSET_FOLDERS

BEAT_PAUSE_RE = re.compile(r"spine pause\s+(\d+(?:\.\d+)?)\s*s(?:\s+at\s+(\d+(?:\.\d+)?))?", re.I)


class BeatPause(NamedTuple):
    """braam pauses between sentences (EDIT-PLAN `[BRAAM] ... spine pause <dur> s`), baked like cards"""
    at: float
    seconds: float
    label: str


class ClipInsert(NamedTuple):
    """Somebody else's clip, that plays with its own voice while ours waits."""
    at: float
    file: Optional[Path]   # None when it is not in assets/clip-inserts/
    id: str


class PlannedPauses(NamedTuple):
    """A list for each kind of pause, so any() of it says whether there is one."""
    cards: list[tuple[float, str]]   # (planned second, the card's title)
    inserts: list[ClipInsert]
    beats: list[BeatPause]


def _plan_inserts(proj: Path) -> list[ClipInsert]:
    """Every COVER-PLAN clip insert by its second, the file resolved in assets/clip-inserts/."""
    plan_p = C.doc(proj, "cover_plan")
    if not plan_p.is_file():
        return []
    try:
        plan = json.loads(plan_p.read_text(encoding="utf-8"))
    except Exception:
        return []
    out: list[ClipInsert] = []
    for ci in plan.get("clip_inserts") or []:
        ident = str(ci.get("id"))
        files = asset_files(proj, {"id": ident, "kind": "clip-insert", "folder": ASSET_FOLDERS["clip-insert"]})
        out.append(ClipInsert(float(ci.get("splice_at") or 0), files[0] if files else None, ident))
    return sorted(out, key=lambda x: x.at)


def _event_rows(edit_plan: str) -> list[tuple[float, str]]:
    """(second, text) of every row of the event log. A row starts with `m:ss.s`, and goes on in the lines that start with a blank."""
    rows: list[tuple[float, str]] = []
    for ln in edit_plan.splitlines():
        m = re.match(r"^(\d+):(\d{2}\.\d)\s+", ln)
        if m:
            rows.append((int(m.group(1)) * 60 + float(m.group(2)), ln))
        elif rows and ln.startswith(" ") and ln.strip():
            t_row, text = rows[-1]
            rows[-1] = (t_row, f"{text} {ln.strip()}")
    return rows


def _beat_pauses(proj: Path) -> list[BeatPause]:
    """BEAT PAUSES from the EDIT-PLAN event log: a `[BRAAM]` row that says `spine pause <dur> s [at <source s>]`
    (Mike 2026-10-17, tao-detailed: a braam goes BETWEEN sentences, after the intense line, with the figures on screen,
    and the voice stays silent until the braam ends; longform-edited.md section 7). [(planned source t, dur, label)]."""
    ep = C.doc(proj, "edit_plan")
    if not ep.is_file():
        return []
    out: list[BeatPause] = []
    for t_row, text in _event_rows(ep.read_text(encoding="utf-8")):
        if "[BRAAM]" not in text:
            continue
        m = BEAT_PAUSE_RE.search(text.split("[BRAAM]", 1)[1])
        if m:
            out.append(BeatPause(float(m.group(2)) if m.group(2) else t_row, float(m.group(1)), f"BRAAM-{len(out) + 1}"))
    return out


def planned_pauses(proj: Path, cards: list[tuple[float, str]]) -> PlannedPauses:
    """Every pause of the video. The title cards are read already: a card without a title halts the node before anything else."""
    return PlannedPauses(cards=cards, inserts=_plan_inserts(proj), beats=_beat_pauses(proj))
