"""edit_plan_prompt.py: writes the prompt of the edit-plan-author, the agent that refines the seed into EDIT-PLAN.md and writes
CUE-SHEET.md beside it.

The prompt is made of values: paths, seconds, the face style, the clause of the face mode. Nothing is read or judged here.
"""
from pathlib import Path
from typing import Optional

import common as C
from blueprint_lints import LINT_EDIT_PLAN


# ── the video ───────────────────────────────────────────────────────────────────────────────────────────────────────
def _video(proj: Path, spine: Optional[Path], duration: float) -> str:
    seed = proj / "_previews" / "EDIT-PLAN.seed.md"
    return (f"Author the pre-build blueprint pair for the longform-edited project `{proj.name}` (folder `{proj}`): "
            f"`{C.doc(proj, 'edit_plan')}` and `{C.doc(proj, 'cue_sheet')}`.\n"
            "Seed event log (every SAY line, cover beat, bed, duck, hard hit, FACE window and chapter "
            f"card, already on FINAL-spine seconds): `{seed}`. FINAL spine: `{spine}` ({duration:.2f}s, 30 fps).\n"
            f"Plans: `{C.doc(proj, 'as_recorded')}` (chapter map + FACE windows + flags), `{C.doc(proj, 'cover_plan')}`, "
            f"`{C.doc(proj, 'music_plan')}` (beds, automation, hard hits, the ONE vibe-cut duck), `{C.doc(proj, 'project_log')}` "
            "(Mike's rulings for THIS video: read its `Open flags` section, every flag is load-bearing, e.g. face background-swap "
            "clips in assets/face-swap/, image slots that play a motion clip from assets/img-motion/, on-screen figure rules).\n")


# ── the punch points of the face windows ────────────────────────────────────────────────────────────────────────────
LEAKS = ("The seed already carries `[PUNCH-IN]` + `[LIGHTLEAK]` on each punch point: keep them ON those joins (never a fixed +2 s punch, "
         "never a mid-hold leak pulse); a window with no interior join gets neither (overlays.md section 1, Mike 2026-10-07).\n")
PUNCH_POINTS = {   # {a face style: what its seed carries}; a style without a row has the light leaks
    "glitch": "The seed already carries `[PUNCH-IN]` + `[GLITCH]` on each punch point (FACE STYLE glitch, Mike 2026-10-16: a random "
              "glitch offset / glitch blocks hit across the join, a random split swinging offset on every cover->face cut-in, NO light "
              "leaks): keep them ON those joins (never a fixed +2 s punch); a window with no interior join gets neither.\n"}


def _face_joins(proj: Path, face_style: str) -> str:
    return (f"FACE joins: `{proj / 'spine' / 'jumpcuts-final.json'}` (every desilencer/defumbler jump cut inside each FACE window, frame-exact). "
            + PUNCH_POINTS.get(face_style, LEAKS))


# ── the assets, and the work ────────────────────────────────────────────────────────────────────────────────────────
def _assets(proj: Path) -> str:
    return (f"Built assets + their word-cued states: `{proj / 'assets'}` (read assets/diagrams/_state-cues.md and "
            "assets/charts/*.spec.md; card states are the -sN files).\n"
            "SFX kit: video-creation/assets/sfx/ (Impacts/library.json + WHEN-TO-USE-IMPACTS.md, risers/). Pick every impact by "
            "MEASURED tail and name the file in the log.\n")


def _work(proj: Path, duration: float) -> str:
    return ("Follow your agent definition: refine the seed (never re-derive timecodes), remove the SEED marker and every "
            "placeholder, zero orphans, no em dashes, write ONLY the two files, then run "
            f"`python {LINT_EDIT_PLAN} \"{proj}\" --duration {duration:.3f}` until it prints EDIT-PLAN-LINT PASS and "
            "report its last line plus every open decision that would move a cue.")


# ── the whole prompt ────────────────────────────────────────────────────────────────────────────────────────────────
def edit_plan_prompt(proj: Path, spine: Optional[Path], duration: float, face_style: str, mode_clause: str) -> str:
    """`mode_clause` is what face_mode_clause.py says of the video, "" for a gated one."""
    return _video(proj, spine, duration) + _face_joins(proj, face_style) + mode_clause + _assets(proj) + _work(proj, duration)
