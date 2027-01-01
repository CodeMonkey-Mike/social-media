"""cue_report.py: writes CUE-REPORT.md, the cues for a human (a part of cue_script.py; script.md, step 6).

One function per section, in the order of the report. A new section is a new function and its line in `report`.
"""
from pathlib import Path
from typing import Any

from cue_labels import card_label, mmss
from presentation_script_types import Adlib, CueRow, CueRun, Cues, FaceCheck, FaceCircle, Mismatch


def extras_line(ex: dict[str, bool | int]) -> str:
    """The extras named in the script header, as one line (script.md, "The extras": each is built only when it is on)."""
    return ("Extras named in the script header: vertical cut " + ("ON" if ex.get("vertical") else "off") + ", short "
            + (f"ON ({ex['short']} s)" if ex.get("short") else "off") + ", YT post " + ("ON" if ex.get("yt_post") else "off") + ".")


def scene_label(r: CueRow) -> str:
    """The line's tag, and the card a `[COVER]` line is under."""
    if r["tag"] != "COVER":
        return r["tag"]
    return f"{'FACE CIRCLE' if r.get('face_circle') else 'COVER'} {card_label(r['card'], r['state'])}"


def head(script: str, words: str, machine: str) -> list[str]:
    return ["# CUE-REPORT", "",
            f"_Written by `cue_script.py` from `{Path(script).name}` and `{Path(words).name}`. Regenerated on every run: "
            "fix the script or pass a flag, never edit this file. Times are FINAL-spine seconds._", "",
            f"`{machine}`", ""]


def number_rows(mism: list[Mismatch]) -> list[str]:
    return [f"| {m['n']} | {mmss(m['tIn'])} | {', '.join(m['script_only'])} | {', '.join(m['heard_only'])} | {m['heard']} |" for m in mism]


def numbers_section(mism: list[Mismatch]) -> list[str]:
    lines = ["## 1. Numbers he said differently from the script (read these first)", ""]
    diff = [m for m in mism if m["kind"] == "different"]
    other = [m for m in mism if m["kind"] != "different"]
    if diff:
        lines += ["| script line | at | the script says | he said | the line as heard |", "|---|---|---|---|---|", *number_rows(diff),
                  "", "A mismatch is a FLAG, not a failure: a card prints the sourced figure, the voice says the other one. Mike rules "
                  "(re-record the line, or leave it); Whisper can also mishear a number, so listen at the timecode before raising it.", ""]
    else:
        lines += ["None: no number was said differently from the script.", ""]
    if other:
        lines += ["Numbers only left out or only added (not counted in the machine line; usually harmless, a dropped year or an extra figure):",
                  "", "| script line | at | in the script only | said only | the line as heard |", "|---|---|---|---|---|", *number_rows(other), ""]
    return lines


def missing_section(rows: list[CueRow], allow_missing: bool) -> list[str]:
    lines = ["## 2. Script lines he did not say", ""]
    miss = [r for r in rows if r["status"] == "MISSING"]
    if not miss:
        return [*lines, "None.", ""]
    lines += ["| script line | scene | the line |", "|---|---|---|"]
    lines += [f"| {r['n']} | {scene_label(r)} | {r['text']} |" for r in miss]
    return [*lines, "", "A missing `[COVER]` line has no window, so that card (or state) never shows for it. "
            + ("Accepted with --allow-missing." if allow_missing else "The run FAILS until it is re-run with --allow-missing "
               "(Mike dropped the lines) or the script is fixed."), ""]


def reworded_section(rows: list[CueRow]) -> list[str]:
    lines = ["## 3. Lines he reworded", ""]
    chg = [r for r in rows if r["status"].startswith(("CHANGED", "PINNED"))]
    if not chg:
        return [*lines, "None.", ""]
    lines += ["| script line | at | match | as scripted | as heard |", "|---|---|---|---|---|"]
    lines += [f"| {r['n']} | {mmss(r['said_in'])} | {r['score']:.2f} | {r['text']} | {r['heard']} |" for r in chg]
    return [*lines, ""]


def adlibs_section(adlibs: list[Adlib]) -> list[str]:
    lines = ["## 4. Ad-libs (said, in no script line)", ""]
    if not adlibs:
        return [*lines, "None.", ""]
    lines += ["| after script line | from | to | on screen | what he said |", "|---|---|---|---|---|"]
    lines += [f"| {a['after_line'] if a['after_line'] is not None else '(start)'} | {mmss(a['tIn'])} | {mmss(a['tOut'])} | "
              f"{a['scene']} | {a['text']} |" for a in adlibs]
    return [*lines, ""]


def flags_section(flags: list[str], problems: list[str]) -> list[str]:
    return ["## 5. Flags", "", *([f"- {f}" for f in flags] or ["None."]), *[f"- **FAIL:** {p}" for p in problems]]


def faces_section(face_windows: list[list[float]], face_check: list[FaceCheck]) -> list[str]:
    if not (face_windows or face_check):
        return []
    lines = ["", "## 5b. Face scenes (the full-camera OBS scene, found in the picture)", ""]
    lines += [f"- full-camera window {mmss(w)} to {mmss(z)} ({z - w:.2f} s)" for w, z in face_windows] \
        or ["- no full-camera window found in the spine"]
    lines += [f"- script line {c['n']} `[FACE]`, said {mmss(c['said_in'])} to {mmss(c['said_out'])}: "
              + ("on the full-camera scene" if c["ok"] else f"**only {c['on_face_s']:.2f} s on the full-camera scene**")
              for c in face_check]
    return lines


def clips_section(clips: list[dict[str, Any]]) -> list[str]:
    if not clips:
        return []
    return ["", "## 5c. Clips spliced in (their own voice; `clip_insert.py`)", "",
            *[f"- {ins['id']}: {len(ins['clips'])} clip(s), {mmss(ins['at'])} to {mmss(ins['at'] + ins['dur'])} ({ins['dur']:.2f} s), "
              f"after script line {ins['after_line']}; no cover plays over them" for ins in clips]]


def circles_section(circles: list[FaceCircle]) -> list[str]:
    if not circles:
        return []
    return ["", "## 5d. Face circles (his webcam face over the cover; drawn with the cover, never by `cover_runs.py`)", "",
            *[f"- {mmss(c['tIn'])} to {mmss(c['tOut'])} ({c['tOut'] - c['tIn']:.2f} s), script line(s) {', '.join(map(str, c['lines']))}" for c in circles]]


def run_row(run: CueRun) -> str:
    order = " > ".join(f"{card_label(s['card'], s['state'])} ({s['tOut'] - s['tIn']:.1f} s)" for s in run["segments"])
    return f"| {run['id']} | {mmss(run['tIn'])} | {mmss(run['tOut'])} | {run['tOut'] - run['tIn']:.1f} s | {order} |"


def runs_section(runs: list[CueRun]) -> list[str]:
    lines = ["", "## 6. Cover runs (one clip each, built by `cover_runs.py`)", ""]
    if not runs:
        return [*lines, "No cover run: the whole video plays as filmed.", ""]
    return [*lines, "| run | from | to | length | cards in order |", "|---|---|---|---|---|", *[run_row(run) for run in runs], ""]


def line_row(r: CueRow) -> str:
    if r["status"] == "MISSING":
        return f"| {r['n']} | {scene_label(r)} | | | MISSING | ({r['text']}) |"
    return f"| {r['n']} | {scene_label(r)} | {r['tIn']:.3f} | {r['tOut']:.3f} | {r['status']} | {r['heard']} |"


def lines_section(rows: list[CueRow]) -> list[str]:
    return ["## 7. Every line", "", "| script line | scene | window in | window out | status | as heard |", "|---|---|---|---|---|---|",
            *[line_row(r) for r in rows]]


def report(cues: Cues) -> str:
    lines = [*head(cues["script"], cues["words"], cues["machine"]), extras_line(cues["extras"]), "",
             *numbers_section(cues["number_mismatches"]),
             *missing_section(cues["lines"], cues["allow_missing"]),
             *reworded_section(cues["lines"]),
             *adlibs_section(cues["adlibs"]),
             *flags_section(cues["flags"], cues["problems"]),
             *faces_section(cues["face_windows"], cues["face_check"]),
             *clips_section(cues["inserts"]),
             *circles_section(cues["face_circles"]),
             *runs_section(cues["runs"]),
             *lines_section(cues["lines"])]
    return "\n".join(lines).replace(chr(0x2014), ", ") + "\n"
