"""transition_prompt.py: writes the prompt of the transition-strategist, the agent that gives each scene change its transition.

The prompt is made of values: paths, seconds, the clause of the face windows. Nothing is read or judged here.
"""
from pathlib import Path
from typing import Optional

import common as C
from plan_variety import usage_prompt
from transition_library import TRANSITION_LIB


def transition_prompt(proj: Path, spine: Optional[Path], duration: float, face_clause: str) -> str:
    """`face_clause` is what face_style_clause.py says of the video."""
    return (f"Author the TRANSITION plan for the longform-edited project `{proj.name}` (folder `{proj}`).\n"
            f"FINAL spine: `{spine}` ({duration:.2f}s, 30 fps; every tc is a final-spine second, pre-card-pause).\n"
            f"Placement (every scene change to assign): `{C.doc(proj, 'cue_sheet')}` (layer-grouped; its TRANSITIONS section "
            f"lists the candidates) and `{C.doc(proj, 'edit_plan')}` (time-ordered event log; rows marked `→TRANSITIONS.md` are "
            f"yours to resolve). FACE windows + chapter cards: `{C.doc(proj, 'as_recorded')}`. Cover beats + marquee notes: "
            f"`{C.doc(proj, 'cover_plan')}`. Music hits: `{C.doc(proj, 'music_plan')}`. Rulings: `{C.doc(proj, 'project_log')}`.\n"
            f"Library meta: `{TRANSITION_LIB}` (ids must resolve exactly).\n"
            "Hard rules the graph verifies from disk: ONE rmn: card pick (fires at every chapter `card ON`); ONE face pick "
            "(hand:film-burn or a lib:blocks-max-* id) with a `face-cut` row at EVERY FACE cut-in and cut-out edge; a `card` row at "
            "every title card; every row source-tagged (rmn:/lib:/hand:) with a numeric tc on the spine; melt/spin rows set "
            "sfx_duck true and justify TRANSFORM vs NEW FACET; melt_spin_budget equals the rows; no em dashes anywhere.\n"
            + usage_prompt(proj, "transitions") +
            "The gated slots are the card move, the melt look, the spin look and the FACE LIGHT-LEAK SET (ledger slot face_leak); the face "
            "pick and the AI-still glitch are reported for your judgment; fade / cross-fade / cross-warp stay the constant house style.\n"
            + face_clause +
            f"Return the JSON per your definition AND also save it to EXACTLY `{C.doc(proj, 'transition_plan')}` with Bash (a quoted heredoc).")
