"""music_plan.py: MUSIC-PLAN.json, what plays under every second of a video.

One node, music_plan: it sends the music-placement-strategist for the plan, judges it, and has the plan stage's documents
linted. longform_graph.py takes the node from here by its name.

What comes from `common` is read off the module when the node runs (`C.spawn_agent(...)`), never copied into a name here:
the checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
import json
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import common as C
from chapter_headers import Chapter, read_chapters
from docset_lint import run_lint_docset
from longform_state import LongformState, project_dir as _proj, redo_requested as _redo
from media_probe import probe_duration
from music_plan_check import music_plan_check
from music_prompt import music_prompt
from plan_variety import usage_check

MUSIC_LIB = C.REPO_ROOT / "video-creation" / "assets" / "music" / "library.json"
NO_MUSIC_RE = re.compile(r"\bno\s+(?:background\s+)?(?:music|bed)\b", re.I)


def _no_music_ruled(proj: Path) -> bool:
    """True when the project's own PROJECT-LOG.md / CONSTRAINTS.md records Mike's "no music" ruling for this video."""
    for name in ("project_log", "constraints"):
        try:
            p = C.doc(proj, name)
        except Exception:
            continue
        if p.is_file() and NO_MUSIC_RE.search(p.read_text(encoding="utf-8", errors="replace")):
            return True
    return False


def _finish(state: LongformState, node: str, detail: str) -> C.NodeUpdate:
    """The end of both kinds of plan: the plan stage's documents are linted, and the node's step says `detail`."""
    ok, _, out = run_lint_docset(state, node, "plan")
    if not ok:
        return C.fail_node(state, node, "plan-stage document set incomplete (see FAIL lines above)", out)
    return {"steps": C.record_step(state, node, "ran", detail)}


def _take_no_music(state: LongformState, node: str, n_chapters: int) -> C.NodeUpdate:
    # A video Mike ruled NO MUSIC (pieverse, 2026-11-11): the strategist saves an explicit `no_music: true` plan with empty
    # beds instead of inventing beds. Accepted ONLY when the ruling is on record in the project's own docs; an empty plan
    # with no recorded ruling still fails (an empty `beds` otherwise means the strategist skipped the job).
    if not _no_music_ruled(_proj(state)):
        return C.fail_node(state, node, "MUSIC-PLAN.json says no_music but neither PROJECT-LOG.md nor CONSTRAINTS.md records Mike's "
                                    "no-music ruling: record it there, or re-run with --redo music_plan to get beds")
    return _finish(state, node, f"MUSIC-PLAN.json = NO MUSIC (Mike's ruling is on record), no bed over "
                                f"{n_chapters} chapters, no ledger entry, plan-stage docset PASS")


def _take_beds(state: LongformState, node: str, plan: dict[str, Any], chapters: Sequence[Chapter], duration: float) -> C.NodeUpdate:
    why = music_plan_check(plan, chapters, duration)
    if why:
        return C.fail_node(state, node, f"MUSIC-PLAN.json failed verification: {why} (fix MUSIC-PLAN.json and re-drive; "
                                    "--redo music_plan re-runs the strategist instead)")
    v_ok, v_msg = usage_check(state, node, _proj(state), "music")
    if not v_ok:
        return C.fail_node(state, node, "MUSIC-PLAN.json repeats the previous video's music (see the USAGE FAIL lines above): pick other "
                                    "tracks (--redo music_plan re-runs the strategist), or record Mike's waiver as `usage_waivers` in the plan")
    n = len(plan["beds"])
    return _finish(state, node, f"MUSIC-PLAN.json ok ({n} beds over {len(chapters)} chapters), {v_msg}, plan-stage docset PASS")


def music_plan(state: LongformState) -> C.NodeUpdate:
    """Wave C node 3 (2026-09-28): the music-placement-strategist (Fable/max, read-only) carves the beds
    against the FINAL spine's chapter map + the catalog's waveform analysis; the node persists MUSIC-PLAN.json
    and verifies it from disk (every chapter has a bed, beds cover the spine with at most a breath between,
    every file exists, short beds loop, levels sane), then runs the plan-stage docset lint so the whole plan
    stage is complete before GATE 3."""
    node = "music_plan"
    proj, scope = _proj(state), state.get("scope", "ALL")
    dest = C.doc(proj, "music_plan")
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    fs = C.final_spine(proj, scope)
    if not fs:
        return C.fail_node(state, node, "final spine missing")
    duration = probe_duration(fs) or 0.0
    chapters = read_chapters(proj)
    if not chapters:
        return C.fail_node(state, node, "no `### CHn - TITLE (tIn-tOut)` chapter headers in AS-RECORDED.md")
    if not MUSIC_LIB.is_file():
        return C.fail_node(state, node, f"music catalog missing: {MUSIC_LIB}")
    if not (dest.is_file() and not _redo(state, node)):
        prompt = music_prompt(proj, fs, duration, chapters, MUSIC_LIB)
        rc, out = C.spawn_agent(state, node, "music-placement-strategist", prompt, f"agent-music-{proj.name}.log")
        if not C.persist_agent_json(out, dest, want_key="beds"):
            return C.fail_node(state, node, f"music-placement-strategist returned no usable MUSIC-PLAN.json (rc {rc})", out)
    try:
        plan = json.loads(dest.read_text(encoding="utf-8"))
    except Exception as e:
        return C.fail_node(state, node, f"MUSIC-PLAN.json invalid JSON: {e}")
    if plan.get("no_music") is True:
        return _take_no_music(state, node, len(chapters))
    return _take_beds(state, node, plan, chapters, duration)
