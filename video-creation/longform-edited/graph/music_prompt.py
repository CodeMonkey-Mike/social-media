"""music_prompt.py: writes the prompt of the music-placement-strategist, the agent that plans the music under a video.

The prompt is made of values: paths, seconds, chapters. Nothing is read or judged here.
"""
from collections.abc import Sequence
from pathlib import Path

import common as C
from chapter_headers import Chapter
from music_plan_check import MAX_BREATH_S
from plan_variety import usage_prompt


def music_prompt(proj: Path, spine: Path, duration: float, chapters: Sequence[Chapter], catalog: Path) -> str:
    """`catalog` is the music library's list of tracks."""
    ch_lines = "\n".join(f"  - {cid} {title}: {a:.2f}-{z:.2f}s {tail}" for cid, title, a, z, tail in chapters)
    return (f"Author the MUSIC bed plan for the longform-edited project `{proj.name}` (folder `{proj}`).\n"
            f"FINAL spine: `{spine}` ({duration:.2f}s, 30 fps; every timecode in your plan is a FINAL-spine second, "
            "pre-card-pause; the comp routes them through sh()).\n"
            f"Chapter map (from AS-RECORDED.md `{C.doc(proj, 'as_recorded')}`, its FACE windows section tells you the face beats):\n{ch_lines}\n"
            f"Register / gear map + the MUSIC-MOOD-PLAN with the track shortlist: `{C.doc(proj, 'screenplay')}` "
            f"(section MUSIC-MOOD-PLAN); rulings: `{C.doc(proj, 'project_log')}`. Cover plan (the hard beats and marquee "
            f"reveals the music must respect): `{C.doc(proj, 'cover_plan')}`.\n"
            f"Catalog with the precomputed waveform analysis: `{catalog}` (files under video-creation/assets/music/<folder>/).\n"
            "Hard rules the graph verifies from disk: EVERY chapter above appears in `beds`; the beds cover the whole spine "
            f"0-{duration:.2f}s with at most a {MAX_BREATH_S}s breath between them (no silent stretch); every `source_file` "
            "is an existing file path (absolute, or relative to the repo root); a bed whose file is shorter than its span "
            "MUST have cover 'loop' with a REMIX loop region: `loop_in_sec` and `loop_out_sec` on the beat grid, a whole "
            "number of bars apart inside one steady section, never a whole-file restart (music.md section LOOP); "
            "`level_db_under_vo` between -24 and -12; no em dashes anywhere. "
            "Prefer the instrumental variant under VO. Right-align the final bed so its ending lands on the last spoken word "
            "when the screenplay asks for it, and state the exact source_in that achieves it.\n"
            + usage_prompt(proj, "music") +
            "The screenplay's shortlist was written before this report existed: if a shortlisted track is BLOCKED or was "
            "used in the last three videos, replace it with a fresh track of the same role and say so in open_questions.\n"
            f"Return the JSON per your definition AND also save it to EXACTLY `{C.doc(proj, 'music_plan')}` with Bash (a quoted heredoc).")
