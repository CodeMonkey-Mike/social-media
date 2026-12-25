"""caption_track.py: gives a video's composition its captions.

One node, captions. longform_graph.py takes it from here by its name. build_project_captions.py writes them, and captions_off.py
does for a video without any.

What comes from `common` is read off the module when the node runs (`C.run_streaming(...)`), never copied into a name here:
the checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
import json
import sys
from collections.abc import Container, Mapping, Sequence
from pathlib import Path
from typing import Any, Optional

import common as C
from caption_check import Group, caption_groups, count_fault, group_fault, spans
from captions_off import write_captions_off
from longform_state import LongformState, project_dir as _proj, redo_requested as _redo

BUILD_CAPTIONS = C.SCRIPTS / "build_project_captions.py"
SCOPE_OPTIONS = {"all-faces": "--all-faces", "envato": "--over-envato"}   # {an item of the caption scope: what the builder is told}


def _build_command(proj: Path, scope: str, windows: Optional[str], caption_scope: Container[str]) -> list[str]:
    """`windows` are the ones Mike adds by hand, "a-b,a-b"."""
    args = [sys.executable, "-u", str(BUILD_CAPTIONS), str(proj), "--scope", scope]
    if windows:
        for w in str(windows).split(","):
            args += ["--window", w.strip()]
    return args + [option for item, option in SCOPE_OPTIONS.items() if item in caption_scope]


def _why_not(proj: Path, groups: Sequence[Group], sidecar: Mapping[str, Any]) -> Optional[str]:
    """The first reason not to use these captions, or None."""
    why = count_fault(groups, sidecar)
    if why:
        return why
    windows = spans(sidecar.get("windows") or [])
    shares: list[tuple[float, float]] = []
    if C.face_mode(proj) == "mixed":   # house rule #1c: never a caption on a screen share
        if "screenshare_windows" not in sidecar:
            return "FACE MODE = mixed but assets/captions.json predates the mixed build (no screenshare_windows): --redo captions"
        shares = spans(sidecar["screenshare_windows"])
    return group_fault(groups, windows, shares)


def _summary(groups: int, sidecar: Mapping[str, Any], module: str) -> str:
    covers = sidecar.get("cover_windows") or []
    return (f"{groups} caption groups over {len(sidecar.get('windows') or [])} window(s)"
            + (" (every FACE hold" if sidecar.get("all_faces") else " (FACE holds > 5 s")
            + (f" + {len(covers)} Envato beat(s))" if covers else ")") + f" -> {module}")


def captions(state: LongformState) -> C.NodeUpdate:
    """Wave E node 2 (2026-09-28): pure code. build_project_captions.py runs the ONE caption tool
    (skills/captions/build_captions.py, montserrat 2/4) on the FINAL word JSON, filters to the FACE holds
    over 5 s (captions.md: never over a cover, never over short face punctuation), applies the project's
    AS-RECORDED mishears, writes remotion/src/<Project>Captions.ts (SOURCE seconds + CAPTION_WINDOWS) and the
    assets/captions.json sidecar. Verified from disk: sidecar, groups > 0, every t inside a window, no leftover
    brand mishear, no em dash."""
    node = "captions"
    proj, scope = _proj(state), state.get("scope", "ALL")
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    side = proj / "assets" / "captions.json"
    if not (side.is_file() and not _redo(state, node)):
        cscope = C.caption_scope(proj)
        if "none" in cscope:
            ts_off = write_captions_off(proj.name, side)
            return {"steps": C.record_step(state, node, "ran", f"captions OFF for this video (scope none) -> empty {ts_off.name}")}
        rc, out = C.run_streaming(_build_command(proj, scope, state.get("caption_windows"), cscope), state, node)
        if rc != 0:
            return C.fail_node(state, node, "build_project_captions.py failed (no FACE hold over 5 s? pass --caption-windows a-b for a cold-open exception)", out)
    meta = json.loads(side.read_text(encoding="utf-8"))
    if meta.get("captions_none"):
        return {"steps": C.record_step(state, node, "skipped", "captions OFF for this video (scope none)")}
    ts = Path(meta.get("file", ""))
    if not ts.is_file():
        return C.fail_node(state, node, f"captions file missing: {ts}")
    rows = caption_groups(ts.read_text(encoding="utf-8"))
    why = _why_not(proj, rows, meta)
    if why:
        return C.fail_node(state, node, why)
    return {"steps": C.record_step(state, node, "ran", _summary(len(rows), meta, ts.name))}
