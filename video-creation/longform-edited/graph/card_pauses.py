"""card_pauses.py: gives a video's build its spine: the final spine, with every planned pause in it.

One node, card_pauses. longform_graph.py takes it from here by its name.

What comes from `common` is read off the module when the node runs (`C.final_spine(...)`), never copied into a name here:
the checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
import json
import shutil
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Optional

import common as C
from chapter_headers import card_titles
from longform_state import LongformState, project_dir as _proj, redo_requested as _redo
from media_probe import probe_duration
from pause_bake import bake_pauses
from paused_spine_files import bake_files, paused_file
from paused_spine_gates import judge_paused_spine, speed_gate
from paused_spine_reuse import still_fits
from planned_pauses import ClipInsert, PlannedPauses, planned_pauses
from title_card_pause import DEFAULT_CARD_PAUSE


# ── the build's copy ────────────────────────────────────────────────────────────────────────────────────────────────
def _copy_film(film: Path, dest: Path) -> None:
    """Leaves a film alone that is there and has the same size."""
    if not dest.is_file() or dest.stat().st_size != film.stat().st_size:
        shutil.copyfile(film, dest)


def _give_to_build(proj: Path, node: str, paused: Path) -> None:
    dest = proj / "assets" / "spine.mp4"
    dest.parent.mkdir(parents=True, exist_ok=True)
    _copy_film(paused, dest)
    C.mark_manual(proj, node)  # the spine letter advanced; downstream nodes read assets/spine.mp4


# ── a video without a pause ─────────────────────────────────────────────────────────────────────────────────────────
def _identity_copy(spine: Path, paused: Path, pause_s: float) -> float:
    """The final spine as the paused one, with a sidecar without a pause. Gives its length."""
    _copy_film(spine, paused)
    d = probe_duration(paused) or 0.0
    C.write_json_atomic(paused.with_suffix(".json"), {
        "pauses": [], "pause_s": pause_s, "source": str(spine), "output": str(paused), "output_duration_s": round(d, 3), "fps": 30.0,
        "note": "no card ON, no clip insert, no beat pause: an identity copy of the final spine, so sh(t) = t"})
    return d


def _without_a_pause(state: LongformState, node: str, spine: Path, pause_s: float) -> C.NodeUpdate:
    """NOTHING TO BAKE (growth-scale-up 2026-10-28, the first video with no card ON, no clip insert and no beat pause: one
    carved bed, so no title cards): the build spine IS the final spine. It is written as the next-letter paused spine with
    an empty-pauses sidecar and copied to assets/spine.mp4, so comp_build, verify_comp, mix_audio and verify_final keep
    their one contract. The old `--done card_pauses` advice left all four without a paused spine."""
    paused = paused_file(spine, state.get("scope", "ALL"))
    d = _identity_copy(spine, paused, pause_s)
    halt = speed_gate(state, node, paused)
    if halt:
        return halt
    _give_to_build(_proj(state), node, paused)
    return {"steps": C.record_step(state, node, "ran", f"nothing to bake (no card ON, no clip insert, no beat pause): {paused.name} = "
                                                 f"{spine.name} ({d:.2f}s), copied to assets/spine.mp4")}


# ── a video with pauses ─────────────────────────────────────────────────────────────────────────────────────────────
def _missing_clips(state: LongformState, node: str, inserts: Sequence[ClipInsert]) -> Optional[C.NodeUpdate]:
    """The halt when a clip insert has no file, else None."""
    missing = [i.id for i in inserts if i.file is None]
    if missing:
        return C.fail_node(state, node, f"clip insert file(s) missing in assets/clip-inserts/: {', '.join(missing)} "
                                    "(the assets node captures them with capture_clip_insert.py; re-drive from assets)")
    return None


def _from_before(state: LongformState, node: str, spine: Path, planned: PlannedPauses) -> Optional[Path]:
    """The paused spine on the disk that this run can use again, or None."""
    existing = C.paused_spine(_proj(state), state.get("scope", "ALL"))
    if existing and existing.with_suffix(".json").is_file() and not _redo(state, node) and still_fits(existing, spine, planned):
        return existing
    return None


def _summary(n_cards: int, pause_s: float, pauses: Sequence[Any], film: str, seconds: float) -> str:
    """What the node says of a paused spine that passed. The cards are counted in the plan, the rest in `pauses`, its sidecar's rows."""
    n_ins = sum(1 for p in pauses if p.get("clip"))
    n_beat = sum(1 for p in pauses if p.get("beat"))
    return (f"{n_cards} card pause(s) x {pause_s}s + {n_beat} beat pause(s) + {n_ins} clip insert(s) baked -> {film} ({seconds:.2f}s), "
            "gate PASS, copied to assets/spine.mp4")


# ── the node ────────────────────────────────────────────────────────────────────────────────────────────────────────
def card_pauses(state: LongformState) -> C.NodeUpdate:
    """Wave E node 1 (2026-09-28; clip inserts 2026-10-09): bake the title-card pauses AND the clip inserts into the
    FINAL spine. Cards ON come from AS-RECORDED's chapter headers; bake_card_pauses.py SNAPS each to the silence
    trough at the chapter boundary (RMS scan, the lint's method) and inserts freeze + silence (sync-safe
    filter_complex). Clip inserts come from COVER-PLAN.json `clip_inserts` (skills/clip-inserts): bake_clip_insert.py
    reuses the snapped cards, snaps each splice point and inserts freeze + THE CLIP'S OWN AUDIO for the clip's
    length, so the spliced voice is in the VO track. lint-pause-silence.py then gates every SNAPPED point on the
    SOURCE spine; check_spine_fps + duration (source + every pause's own dur) are verified on the output, which
    becomes spine/<scope>.<next letter>.paused.mp4 (+ .json: pauses[].at/dur/clip, the comp's time map) and is
    copied to assets/spine.mp4 (comp-build §10/§13a/§3d)."""
    node = "card_pauses"
    proj, scope = _proj(state), state.get("scope", "ALL")
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    fs = C.final_spine(proj, scope)   # the SOURCE spine (never the paused one)
    cards, untitled = card_titles(proj)
    if not fs or untitled:
        return C.fail_node(state, node, "final spine missing" if not fs else f'card ON without a title in straight quotes (write card ON "THE TITLE") in AS-RECORDED.md: {", ".join(untitled)}')
    pause_s = float(state.get("card_pause") or DEFAULT_CARD_PAUSE)
    planned = planned_pauses(proj, cards)
    if not any(planned):
        return _without_a_pause(state, node, fs, pause_s)
    halt = _missing_clips(state, node, planned.inserts)
    if halt:
        return halt
    files = bake_files(fs, scope, planned)
    paused = _from_before(state, node, fs, planned)
    if paused is None:
        halt = bake_pauses(state, node, fs, planned, pause_s, files)
        if halt:
            return halt
        paused = files.final
    sidecar = json.loads(paused.with_suffix(".json").read_text(encoding="utf-8"))
    verdict = judge_paused_spine(state, node, paused, sidecar, fs, pause_s)
    if verdict.halt:
        return verdict.halt
    _give_to_build(proj, node, paused)
    said = _summary(len(cards), pause_s, sidecar.get("pauses") or [], paused.name, verdict.seconds)
    return {"steps": C.record_step(state, node, "ran", said)}
