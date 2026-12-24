"""plan_gate.py: the gate where Mike approves a video's plan before anything of it is made.

It has a module of its own because it belongs to no single document: it shows him what the coverage node and the music_plan
node made. longform_graph.py takes the node from here by its name.
"""
import common as C
from clips_to_watch import with_clips
from longform_state import LongformState, project_dir as _proj


def gate_plan(state: LongformState) -> C.NodeUpdate:
    proj = _proj(state)
    return C.gate(state, "plan", "the cover plan, the music plan and the BROLL-PLAN worklists",
                  with_clips(proj, [C.doc(proj, "cover_plan"), C.doc(proj, "music_plan"), C.doc(proj, "broll_plan")]))
