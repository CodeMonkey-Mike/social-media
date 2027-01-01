"""face_circles.py: finds when his webcam face is in the circle (a part of cue_script.py; script.md, "Face circles").

A `[FACE CIRCLE]` line is a cover line with his face over it. The circle is up from the line's first word to its last one, not for
the whole window of the card under it. Lines back to back share one circle, so it never leaves and pops in again between them.
"""
from presentation_script_types import CueRow, FaceCircle


def find_circles(live: list[CueRow]) -> list[FaceCircle]:
    """The circles among the lines that have a window. Clips spliced in between two lines part them: their windows don't touch."""
    circles: list[FaceCircle] = []
    before: CueRow | None = None                             # the circle line just before this one
    for r in live:
        if not r.get("face_circle"):
            before = None
            continue
        if before is not None and abs(before["tOut"] - r["tIn"]) < 1e-3:
            circles[-1]["tOut"] = r["said_out"]
            circles[-1]["lines"].append(r["n"])
        else:
            circles.append({"tIn": r["said_in"], "tOut": r["said_out"], "lines": [r["n"]]})
        before = r
    return circles
