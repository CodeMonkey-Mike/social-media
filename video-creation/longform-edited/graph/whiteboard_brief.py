"""whiteboard_brief.py: writes the brief of a whiteboard beat, the page its builder works from.

The page is made of the beat's row in the cover plan, the accent colour the plan gives its chapter, the face windows that fall in
it, and the words Mike says in it. Each part of the page is a function of values; write_brief() does the reading and the writing.
"""
import json
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any, Optional

import common as C
from face_windows import windows_in_table
from whiteboard_beat import WB_CANVAS, WB_FPS, wb_window_frames
from whiteboard_scene import scene_file

Row = dict[str, Any]       # one entry of the plan's `whiteboards`
Word = tuple[float, str]   # (spine_s, word)


def _words_between(wj: Optional[Path], a: float, z: float) -> list[Word]:
    """[(spine_s, word)] spoken inside [a, z] from the final spine's Whisper words JSON."""
    try:
        segs = json.loads(Path(wj).read_text(encoding="utf-8")).get("segments", []) if wj else []
    except Exception:
        return []
    out: list[Word] = []
    for s in segs:
        for w in s.get("words") or []:
            t = float(w.get("start", -1))
            if a - 0.05 <= t <= z + 0.05:
                out.append((t, str(w.get("word", w.get("text", ""))).strip()))
    return out


# ── the parts of the page ───────────────────────────────────────────────────────────────────────────────────────────
def _chapter(ch: str, theme: dict[str, Any]) -> str:
    """The beat's chapter, and the chapter's accent colour when it has one."""
    accent = (f" · accent {theme.get('accent')} ({theme.get('accent_name', '')}) for the ONE highlight mark "
              "of the beat; the pen is otherwise unchanged") if theme.get("accent") else ""
    return (ch or "?") + accent


def _faces(faces_in: Sequence[tuple[float, float]], a: float) -> str:
    """The seconds Mike is visible in, counted from the beat's start at `a` too."""
    return "; ".join(f"{fa:.2f}-{fz:.2f} s (local {fa - a:.2f}-{fz - a:.2f}): the clip keeps running under Mike's face, so draw "
                     "nothing new there; the cover returns on the next word" for fa, fz in faces_in) if faces_in else "none"


def _facts(proj: Path, row: Row, a: float, z: float, theme: dict[str, Any], faces_in: Sequence[tuple[float, float]]) -> list[str]:
    """The title, and a line for each thing the builder has to keep to."""
    return [f"# {row['id']} whiteboard beat brief ({proj.name})", "",
            "_Written by the longform graph's `assets` node from COVER-PLAN.json `whiteboards[]` (whiteboard-beat.md procedure step 2). "
            "Regenerated on every run: change COVER-PLAN.json, never this file._", "",
            f"- **Window on the FINAL spine:** in {a:.3f} s, out {z:.3f} s = {z - a:.3f} s = {wb_window_frames(row)} frames at {WB_FPS} fps. "
            f"LOCAL time 0 = {a:.3f} s on the spine; every cue is local seconds.",
            f"- **Comp id:** `{row['comp']}` -> `{scene_file(row['comp']).as_posix()}` (FPS {WB_FPS}, DUR "
            f"{wb_window_frames(row)}), registered in `Root.tsx` at {WB_CANVAS}, no audio.",
            f"- **Pen:** `{row['pen']}` · **Canvas:** {WB_CANVAS} (longform-edited: the full frame).",
            f"- **Chapter:** {_chapter(str(row.get('chapter') or ''), theme)}",
            f"- **Fact source:** `{C.doc(proj, 'data')}`. Numbers allowed on screen: "
            + (", ".join(str(n) for n in row.get("numbers") or []) or "NONE (labels are words only)") + ".",
            f"- **Do not draw:** {row.get('do_not_draw') or '(nothing named; still obey DATA.md do-not-air)'}",
            f"- **FACE interruptions inside the window:** {_faces(faces_in, a)}.",
            f"- **Screenplay line:** {row.get('screenplay') or '(see SCREENPLAY.md WHITEBOARD lines)'}", ""]


def _scene(scene: str) -> list[str]:
    return ["## The scene (what is drawn, in what order, the payoff)", "", scene.strip(), ""]


def _cues(cues: Iterable[object]) -> list[str]:
    """Nothing at all when the plan proposes none."""
    if not cues:
        return []
    return ["## Draw-on cues the plan proposes (re-derive every time from the word timings below)", "",
            *(f"- {json.dumps(c, ensure_ascii=False) if isinstance(c, dict) else c}" for c in cues), ""]


def _words(verbatim: str, words: Sequence[Word], a: float) -> list[str]:
    """What the plan says he says, then each word with its time, from the beat's start at `a` too."""
    return ["## The words in the window (verbatim)", "", f"> {verbatim.strip()}", "", "| local s | spine s | word |", "|---|---|---|",
            *(f"| {t - a:.2f} | {t:.2f} | {w} |" for t, w in words)]


# ── the page ────────────────────────────────────────────────────────────────────────────────────────────────────────
def write_brief(proj: Path, row: Row, wj: Optional[Path], themes: Optional[dict[str, Any]]) -> Path:
    """whiteboard-beat.md procedure step 2: the brief, beside the clip (regenerated from COVER-PLAN every run).

    `themes` has the look the plan gives each chapter: {chapter: {accent, accent_name, ...}}."""
    wid, a, z = str(row["id"]), float(row["tIn"]), float(row["tOut"])
    dest = proj / "assets" / "whiteboard" / f"{wid}.brief.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    faces_in = [(fa, fz) for fa, fz in windows_in_table(proj) if fa < z and fz > a]
    theme = (themes or {}).get(str(row.get("chapter") or "")) or {}
    lines = [*_facts(proj, row, a, z, theme, faces_in), *_scene(str(row.get("scene", ""))), *_cues(row.get("cues") or []),
             *_words(str(row.get("words", "")), _words_between(wj, a, z), a)]
    dest.write_text("\n".join(lines).replace("\u2014", ", ") + "\n", encoding="utf-8", newline="\n")
    return dest
