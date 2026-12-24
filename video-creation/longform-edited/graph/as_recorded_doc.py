"""as_recorded_doc.py: AS-RECORDED.md, the script as Mike really said it, written off the final spine.

One node, as_recorded: it sends the as-recorded-author agent, then has lint_as_recorded.py judge the file. longform_graph.py
takes the node from here by its name.

What comes from `common` is read off the module when the node runs (`C.spawn_agent(...)`), never copied into a name here:
the checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
import re
import sys
from pathlib import Path
from typing import Optional

import common as C
from longform_state import LongformState, project_dir as _proj, redo_requested as _redo
from media_probe import probe_duration

LINT_AS_RECORDED = C.SKILLS / "doc-reference" / "lint_as_recorded.py"
AR_LINT_RE = re.compile(r"^AS-RECORDED-LINT (PASS|FAIL) faces=(\d+) fails=(\d+)", re.M)


def _lint_command(doc: Path, duration: Optional[float], face_max: Optional[int], mixed: bool) -> list[str]:
    args = [sys.executable, "-u", str(LINT_AS_RECORDED), str(doc)]
    if duration:
        args += ["--duration", f"{duration:.3f}"]
    if face_max is not None:
        args += ["--face-max", str(face_max)]
    if mixed:   # house rule #1c: every FACE-windows row names its kind
        args += ["--face-mode", "mixed"]
    return args


def _read_verdict(rc: int, out: str) -> tuple[bool, int]:
    """Whether the lint passed the file, and how many FACE windows it counted (-1 when it printed no verdict)."""
    m = AR_LINT_RE.search(out)
    if not m:
        return False, -1
    return rc == 0 and m.group(1) == "PASS", int(m.group(2))


def _window_kinds_fault(proj: Path, scope: str) -> Optional[str]:
    """FACE MODE = mixed: prints each visible window with its kind and gives None, or gives the FAIL line when a kind can't
    be settled."""
    # the ONE window-kind source (scripts/window_kinds.py): AS-RECORDED's kinds, in order, against the cover-blackout map
    try:
        wins = C.visible_windows(proj, scope)
    except C.WindowKindError as e:
        return f"FAIL  window kinds (FACE MODE = mixed): {e}"
    print("[longform] visible windows: " + ", ".join(f"F{w['n']} {w['a']:.2f}-{w['z']:.2f} {w['kind']}" for w in wins), flush=True)
    return None


def _lint_as_recorded(state: LongformState, node: str, dest: Path, spine: Path) -> tuple[bool, int, str]:
    """Whether AS-RECORDED.md passes, its number of FACE windows, and what the lint said."""
    proj = _proj(state)
    cmd = _lint_command(dest, probe_duration(spine), state.get("face_max"), C.face_mode(proj) == "mixed")
    rc, out = C.run_streaming(cmd, state, node)
    ok, faces = _read_verdict(rc, out)
    if ok and C.face_mode(proj) == "mixed" and (fault := _window_kinds_fault(proj, state.get("scope", "ALL"))):
        print(fault, flush=True)
        return False, faces, f"{out}\n{fault}\n"
    return ok, faces, out


def _as_recorded_mixed_clause(proj: Path, scope: str) -> str:
    """FACE MODE = mixed (house rule #1c): the FACE-windows table lists BOTH kinds and names each row's kind."""
    if C.face_mode(proj) != "mixed":
        return ""
    sp = C.spine_paths(proj, scope)
    return ("FACE MODE = MIXED (Mike, 2026-11-09; longform-edited.md house rule #1c): the picture has TWO kinds of visible window, "
            "both non-black, so blackdetect finds both: 👤 `[FACE]` beats (the full camera) and 🖥️ `[SCREENSHARE]` beats (Mike's "
            "screen-share layout: webcam bottom-right, CTA box top-right). List EVERY visible window in `## FACE windows` and name its "
            "kind in the scripted-beat cell: `CH2 Beat 3 [FACE]` or `CH2 Beat 4 [SCREENSHARE]`, exactly ONE kind per row. Where a "
            "FACE beat and a SCREENSHARE beat run back to back with no black between them, blackdetect returns ONE window: split it "
            "into two rows at the OBS scene-switch frame (find the frame from the picture, where the webcam layout appears or "
            "leaves). The graph reads the kinds with scripts/window_kinds.py and checks them, IN ORDER, against the cover-blackout "
            f"map `{Path(str(sp['b']) + '.cover.json').name}` in spine/ (it tagged each window from the screenplay); a count or order "
            "mismatch halts the node. Run `python video-creation/longform-edited/scripts/window_kinds.py \"" + str(proj)
            + "\"` before you finish: it must print WINDOW-KINDS PASS.\n")


def as_recorded(state: LongformState) -> C.NodeUpdate:
    """Wave C node 1 (2026-09-27): the as-recorded-author agent writes AS-RECORDED.md off the FINAL
    spine + transcript; the node verifies the SHAPE with lint_as_recorded.py (sections, beat verdicts,
    timecodes within the spine, the FACE budget). Every later plan step is built to this file."""
    node = "as_recorded"
    proj, scope = _proj(state), state.get("scope", "ALL")
    dest = C.doc(proj, "as_recorded")
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    fs = C.final_spine(proj, scope)
    wj = C.words_json(proj, scope)
    if not fs or not wj:
        return C.fail_node(state, node, "final spine / word JSON missing (verify_spine should have halted)")
    if dest.is_file() and dest.stat().st_size > 1500 and not _redo(state, node):
        ok, faces, out = _lint_as_recorded(state, node, dest, fs)
        if not ok:
            return C.fail_node(state, node, "AS-RECORDED.md on disk fails its format lint", out)
        return {"steps": C.record_step(state, node, "skipped", f"AS-RECORDED.md present, lint PASS ({faces} FACE windows)")}
    segs = fs.with_name(fs.name[:-4] + ".segments.txt")
    prompt = (f"Author AS-RECORDED.md for the longform-edited project `{proj.name}` (folder `{proj}`).\n"
              f"FINAL spine: `{fs}` ({probe_duration(fs) or 0:.2f}s). Word-time JSON (cue source, never edit): `{wj}`. "
              f"Transcriber breakdown + flags: `{segs}`. Screenplay: `{C.doc(proj, 'screenplay')}`. "
              f"Rulings + decisions: `{C.doc(proj, 'project_log')}`. Guards: `{C.doc(proj, 'data')}`.\n"
              f"SHAPE: copy video-creation/longform-edited/skills/doc-reference/AS-RECORDED.reference.md exactly; format owner "
              "video-creation/longform-edited/screenplay.md § AS-RECORDED. Measure the FACE windows from the picture "
              "(blackdetect), list the timecode chain from spine/, quote the words as SPOKEN, mark every beat row KEPT / "
              "CHANGED / AD-LIB / DROPPED, put the Whisper mishears in their own section, and carry the flags.\n"
              + _as_recorded_mixed_clause(proj, scope) +
              f"Write EXACTLY this file: `{dest}`. The graph runs lint_as_recorded.py on it and halts on a format failure. "
              "No em dashes. Finish by printing: AS-RECORDED-OK path=" + str(dest))
    rc, out = C.spawn_agent(state, node, "as-recorded-author", prompt, f"agent-as_recorded-{proj.name}.log")
    if not dest.is_file():
        return C.fail_node(state, node, f"as-recorded-author did not write {dest} (rc {rc})", out)
    ok, faces, lint_out = _lint_as_recorded(state, node, dest, fs)
    if not ok:
        return C.fail_node(state, node, "AS-RECORDED.md failed its format lint (see FAIL lines above; fix, then "
                                    "--redo as_recorded or resume)", lint_out)
    return {"steps": C.record_step(state, node, "ran", f"AS-RECORDED.md written, lint PASS ({faces} FACE windows)")}
