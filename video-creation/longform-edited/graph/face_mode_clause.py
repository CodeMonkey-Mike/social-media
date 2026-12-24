"""face_mode_clause.py: says, for the edit-plan-author's prompt, how the FACE rows of a video with screen shares are written.

In a gated video, the house default, every FACE window is Mike's full-screen face, and there is nothing to say. A new face mode
is a new row of CLAUSES, never a branch.
"""
import json
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path
from typing import Any

import common as C

Row = Mapping[str, Any]   # a row of COVER-PLAN.json: its JSON's own values


# ── the rows of the cover plan ──────────────────────────────────────────────────────────────────────────────────────
def _read_cover_plan(path: Path) -> Any:
    """What is in the plan's JSON. An empty plan when there is none, or none that can be read."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _seconds(row: Row) -> str:
    """A row's place on the final spine. A missing time is 0."""
    return f"{float(row.get('tIn') or 0):.2f}-{float(row.get('tOut') or 0):.2f}"


def _windows(rows: Iterable[Row]) -> str:
    return ", ".join(f"F{w.get('n')} {_seconds(w)} {w.get('kind')}" for w in rows)


def _bodies(rows: Iterable[Row]) -> str:
    return "; ".join(f"{r.get('id')} F{r.get('face')} {_seconds(r)} s {r.get('cover_type')} {r.get('asset')}" for r in rows)


# ── the clause of each face mode ────────────────────────────────────────────────────────────────────────────────────
def _mixed(plan: Any) -> str:
    """A plan that is no JSON object crashes here, as it always did."""
    vw = plan.get("visible_windows") or []
    fbs = plan.get("face_body") or []
    return ("FACE MODE = MIXED (house rule #1c): the visible windows are of two kinds (COVER-PLAN visible_windows: "
            + _windows(vw)
            + "). Each SCREENSHARE window is Mike's OBS screen share played verbatim, its deck area painted by the comp with "
            "COVER-PLAN face_body[]: " + _bodies(fbs)
            + ". Write that body (id, asset, state) into each SCREENSHARE FACE row's text; NO [PUNCH-IN], [LIGHTLEAK], [GLITCH] or "
            "caption row inside a SCREENSHARE window (the seed carries none there). The `kind: face` windows are the gated face: "
            "keep their punch-in, leak / glitch and caption rows exactly as for any gated video. Keep the `[SCREEN SHARE ...]` / "
            "`[kind: face ...]` tag on every FACE row, and name the kind on each FACE span row of the CUE-SHEET.\n")


def _screenshare(plan: Any) -> str:
    """A plan that is no JSON object has no bodies."""
    fbs = (plan.get("face_body") or []) if isinstance(plan, dict) else []
    return ("FACE MODE = SCREEN SHARE (house rule #1b): every FACE window is Mike's OBS screen share played verbatim, its deck area "
            "painted by the comp with COVER-PLAN face_body[]: "
            + _bodies(fbs)
            + ". Write that body (id, asset, state) into each FACE row's text so the event log reads it; NO [PUNCH-IN], [LIGHTLEAK] or "
            "[GLITCH] rows in this video (the seed carries none; a screen share is never zoomed), no caption rows, and no SFX hung on a "
            "screen-share beat's body change beyond what the CUE-SHEET's container rules allow.\n")


CLAUSES: dict[str, Callable[[Any], str]] = {"mixed": _mixed, "screenshare": _screenshare}   # {a face mode: its clause of the plan}


def face_mode_clause(proj: Path) -> str:
    """Screen-share face mode (house rule #1b): the seed carries no punch / leak rows; the FACE rows name their deck-area body.
    Mixed (#1c): the same for the SCREENSHARE windows only; the gated FACE windows keep the normal face treatment."""
    for mode, clause in CLAUSES.items():
        if C.face_mode(proj) == mode:   # the setting is read once for each row, in the table's order
            return clause(_read_cover_plan(C.doc(proj, "cover_plan")))
    return ""
