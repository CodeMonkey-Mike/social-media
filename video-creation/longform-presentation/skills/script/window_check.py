"""window_check.py: finds what is wrong with the lines' windows (a part of cue_script.py; script.md, step 6).

Each finding is a FAIL: cover_runs.py could not build from these windows.
"""
from presentation_script_types import CueRow


def window_problems(live: list[CueRow], cut_after: dict[int, tuple[float, float]]) -> list[str]:
    """The windows of the lines that have one follow each other in the script's order, without a hole, and the last one is not
    empty."""
    problems: list[str] = []
    for a, b in zip(live, live[1:]):
        gap_s = cut_after[a["n"]][1] if a["n"] in cut_after else 0.0     # the clips sit between these two lines
        if not (a["tIn"] < b["tIn"] and abs(a["tOut"] + gap_s - b["tIn"]) < 1e-3):
            problems.append(f"windows not monotonic at script lines {a['n']} -> {b['n']} ({a['tIn']} -> {b['tIn']})")
    if live and not live[-1]["tIn"] < live[-1]["tOut"]:
        problems.append(f"the last line's window is empty ({live[-1]['tIn']} -> {live[-1]['tOut']})")
    return problems


def missing_cover_problems(rows: list[CueRow]) -> list[str]:
    """The `[COVER]` lines he did not say: their cards would never show."""
    missing_cover = [r["n"] for r in rows if r["status"] == "MISSING" and r["tag"] == "COVER"]
    if not missing_cover:
        return []
    return [f"{len(missing_cover)} `[COVER]` line(s) were not said and have no window (script lines "
            f"{', '.join(map(str, missing_cover))}): read them in CUE-REPORT.md; if Mike dropped them on purpose "
            "re-run with --allow-missing, otherwise fix the script line or the transcript match"]
