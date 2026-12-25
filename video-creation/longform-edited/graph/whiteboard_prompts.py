"""whiteboard_prompts.py: writes the prompts of the two agents a whiteboard beat needs: the whiteboard-builder, who draws it, and
visual-qa, who judges its stills.

The prompts are made of values: paths, the beat's row in the cover plan, what an earlier build failed on. Nothing is read or
judged here.
"""
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Optional

import common as C
from whiteboard_beat import WB_CANVAS, WB_FPS, wb_window_frames
from whiteboard_render import WB_PUBLIC_DIR
from whiteboard_scene import ROOT_TSX, WB_BEATS_DIR, scene_file


def builder_prompt(proj: Path, row: dict[str, Any], brief: Path, wj: Optional[Path], qa_dir: Path, feedback: str) -> str:
    wid, comp = str(row["id"]), str(row["comp"])
    return (f"Build whiteboard beat {wid} for the longform-edited project `{proj.name}` (folder `{proj}`), exactly per "
            "`video-creation/skills/whiteboard-beat/whiteboard-beat.md` and your agent definition (read both first).\n"
            f"Brief (the window, the scene, the numbers allowed, the do-not-draw, the words with their times): `{brief}`. Word timings "
            f"(the FINAL spine's Whisper words JSON, the cue source): `{wj}`; the beat is {float(row['tIn']):.3f}-{float(row['tOut']):.3f} s "
            f"on that spine (local 0 = {float(row['tIn']):.3f}). Fact source: `{C.doc(proj, 'data')}`.\n"
            f"Comp id EXACTLY `{comp}`: write `{scene_file(comp).as_posix()}` (export the component, FPS = "
            f"{WB_FPS}, DUR = {wb_window_frames(row)}) and register it in `{ROOT_TSX.as_posix()}` as "
            f"`<Composition id=\"{comp}\" ... width={{1920}} height={{1080}} />`. Pen `{row['pen']}`, canvas {WB_CANVAS} (the full frame).\n"
            f"QA stills: at least 6 frames (`npx remotion still`, bundle / work dirs on C: (%TEMP%), NEVER D:, public dir "
            f"`{WB_PUBLIC_DIR.as_posix()}`, NEVER the shared assets folder) "
            f"written into `{qa_dir}` as `{wid}-f<frame>.png`, never into assets/. Write your CUES table (local s, spine s, the word, "
            f"what draws) to `{proj / 'assets' / 'whiteboard' / (wid + '.cues.md')}` (the edit-plan author hangs the draw-on SFX on it).\n"
            "Do NOT render the clip (the graph renders it through chunked-render once visual-qa clears your stills). Other whiteboard "
            f"beats of this video may already exist in {WB_BEATS_DIR.as_posix()}/: reuse their kit objects, never edit their scene "
            "files. Never touch the spine, the transcript or a project document. Return the report your agent definition specifies."
            + feedback)


def stills_prompt(proj: Path, row: dict[str, Any], stills: Sequence[Path], dest: Path) -> str:
    """`dest` is where visual-qa saves its verdict."""
    wid = str(row["id"])
    return (f"Visual QA of whiteboard beat {wid} for the longform-edited project `{proj.name}` (folder `{proj}`): STILLS from its "
            f"Remotion scene `{row['comp']}`, BEFORE the clip is rendered. The contract is `video-creation/skills/whiteboard-beat/"
            "whiteboard-beat.md` (its Lessons section lists the defects a builder stops seeing) and `video-creation/whiteboard/"
            f"whiteboard.md`. Pen `{row['pen']}` (paper-pastel = paper + pencil-pastel strokes; neon-ink = black + gold glow), canvas "
            f"{WB_CANVAS}, the brief `{proj / 'assets' / 'whiteboard' / (wid + '.brief.md')}`. Open EVERY still and check: "
            "every label fully inside the canvas with margin; nothing overlapping; two words never read as one (word gaps); "
            "decimals legible; the ONLY numbers on screen are "
            + (", ".join(str(n) for n in row.get("numbers") or []) or "none") +
            " (from DATA.md); no em dash; each object reads as what it is; draw order sane (no shadow or label before its object); "
            "the pen correct. Stills (the beat draws on, so early frames are partly drawn by design):\n"
            + "\n".join(f"- `{s}`" for s in stills)
            + f"\nReturn your JSON verdict ({{\"assets\": [{{\"path\", \"verdict\": \"PASS|FAIL\", \"defects\": [], \"fix\": \"\"}}]}}) "
              f"AND save it to EXACTLY `{dest}` with Bash (a quoted heredoc). Every still listed must appear with PASS or FAIL.")


def rebuild_order(defects: Sequence[str]) -> str:
    """What the builder is told of a build whose stills failed."""
    return ("\nYour previous build of this beat FAILED visual-qa on its stills; fix exactly these and re-shoot "
            "the stills:\n" + "\n".join(f"- {d}" for d in defects))
