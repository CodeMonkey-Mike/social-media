"""cue_lines.py: writes each script line's row of cues.json (a part of cue_script.py; script.md, step 6).

A row holds the line's window, what he said in it and its status: KEPT (said as written), CHANGED (reworded), MISSING (not
said) or PINNED (not said as written, its window given by hand).
"""
from line_spans import Span
from line_windows import Window
from presentation_script_types import AlignHit, CueRow, ScriptLine, Word
from transcript_words import Said, Transcript

KEPT = 0.85           # the share of a line's words he must have said for the line to count as said as written
MISSING: CueRow = {"status": "MISSING", "score": 0.0, "tIn": None, "tOut": None, "said_in": None, "said_out": None, "heard": ""}


def status_of(hit: AlignHit | None, is_pinned: bool) -> tuple[str, float]:
    """(status, score) of a line that has a window."""
    if hit is None:
        return "PINNED", 0.0
    return ("KEPT" if hit["score"] >= KEPT else "CHANGED") + (" (pinned)" if is_pinned else ""), hit["score"]


def said_inside(window: Window, words: list[Word]) -> Said:
    """Not matched, but pinned by hand: what he says in its window."""
    ws = [w for w in words if window.start - 0.05 <= w["start"] < window.end]
    s0, s1 = (ws[0]["start"], ws[-1]["end"]) if ws else (window.start, window.start)
    return Said("".join(w["raw"] for w in ws).strip(), s0, s1)


def in_its_window(window: Window, said: Said, status: str, score: float) -> CueRow:
    """The second half of a row, for a line that has a window. MISSING is the other one."""
    return {"status": status, "score": round(score, 3), "tIn": window.start, "tOut": window.end, "said_in": round(said.start, 3),
            "said_out": round(said.end, 3), "heard": said.text}


def cue_rows(lines: list[ScriptLine], hits: list[AlignHit | None], spans: dict[int, Span], windows: dict[int, Window], heard: Transcript,
             pins: dict[str, float]) -> list[CueRow]:
    """Every spoken line of the script, in its order."""
    rows: list[CueRow] = []
    for i, e in enumerate(lines):
        row: CueRow = {"n": e["n"], "tag": e["tag"], "card": e["card"], "state": e["state"], "text": e["text"]}
        if e.get("face_circle"):
            row["face_circle"] = True
        if i in windows:
            said = heard.said(*spans[i]) if i in spans else said_inside(windows[i], heard.words)
            row.update(in_its_window(windows[i], said, *status_of(hits[i], str(e["n"]) in pins)))
        else:
            row.update(MISSING)
        rows.append(row)
    return rows


def with_a_window(rows: list[CueRow]) -> list[CueRow]:
    """The rows of the lines he said, or that were pinned."""
    return [r for r in rows if r["status"] != "MISSING"]
