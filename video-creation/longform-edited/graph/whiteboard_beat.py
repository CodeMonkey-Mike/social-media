"""whiteboard_beat.py: what a whiteboard beat is on this track: its length, its canvas and frame rate, the pens it can be
drawn with, and how its seconds on screen are counted against the video's.

It is below the stages, because more than one needs it: the plan is made and checked by it, and the assets stage builds and
renders the beats by it.
"""
import re
import sys
from typing import Any

import common as C

if str(C.REPO_ROOT / "scripts") not in sys.path:   # sibling_repos.py is in the repo's scripts/ folder, not in this one
    sys.path.append(str(C.REPO_ROOT / "scripts"))
from sibling_repos import remotion_dir  # noqa: E402  the Remotion repo

# WHITEBOARD BEATS (Mike, 2026-11-01, left-behind: the first longform-edited video carrying them, 25 percent of the runtime).
# A cover row of type `whiteboard` is a 15 to 30 s hand-drawn scene (video-creation/skills/whiteboard-beat/whiteboard-beat.md):
# COVER-PLAN `whiteboards[]` carries the brief, the assets node has the whiteboard-builder agent build the scene comp,
# visual-qa clears its stills, chunked-render renders it to assets/whiteboard/<id>.mp4, and the comp plays that clip as a
# full-frame cover. Not an Envato / ChatGPT item: never counted against those budgets.
WB_MIN_S, WB_MAX_S = 15.0, 30.0
WB_CANVAS = "1920x1080"   # longform-edited composites a beat over the FULL frame (whiteboard-beat.md, canvas row)
WB_FPS = 30
PEN_TS = remotion_dir() / "src" / "whiteboard" / "pen.ts"


def _read_pen_file() -> str:
    """The text of the kit's pen file, empty when it can't be opened."""
    try:
        return PEN_TS.read_text(encoding="utf-8")
    except OSError:
        return ""


def _pens_named(pen_ts: str) -> set[str]:
    m = re.search(r"PENS[^=]*=\s*\{([^}]*)\}", pen_ts)
    return set(re.findall(r"['\"]([\w-]+)['\"]\s*:", m.group(1))) if m else set()


def wb_pens() -> set[str]:
    """The pen ids the kit registers (`PENS` in remotion/src/whiteboard/pen.ts): a beat never names a pen the kit lacks."""
    return _pens_named(_read_pen_file()) or {"paper-pastel", "neon-ink"}


def wb_runtime(plan: dict[str, Any], duration: float, card_pause: float) -> float:
    """The DELIVERED runtime estimate the share is measured against: the source spine + every clip insert's own length
    + one title-card pause per carded chapter (Mike's '6 minute video' is what the viewer watches)."""
    n_titles = sum(1 for b in plan.get("cover_beats") or [] if str(b.get("cover_type", "")).lower() == "title")
    clips = sum(float(r.get("seconds") or 0) for r in plan.get("clip_inserts") or [])
    return float(duration) + clips + n_titles * float(card_pause)


def wb_on_screen(plan: dict[str, Any]) -> dict[str, float]:
    """{WB id: seconds on screen} = the sum of its cover rows (a FACE line inside a beat is not whiteboard time) plus any
    `face_body` row that paints the beat into a screen share's deck area (house rule #1b: still whiteboard on screen)."""
    out = {}
    for b in list(plan.get("cover_beats") or []) + list(plan.get("face_body") or []):
        if str(b.get("cover_type", "")).lower() == "whiteboard":
            wid = str(b.get("asset", ""))
            out[wid] = out.get(wid, 0.0) + float(b["tOut"]) - float(b["tIn"])
    return out


def wb_window_frames(row: dict[str, Any]) -> int:
    """How many frames the beat's window on the spine has: its clip is rendered at this length."""
    return int(round((float(row["tOut"]) - float(row["tIn"])) * WB_FPS))
