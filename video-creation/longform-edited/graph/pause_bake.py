"""pause_bake.py: has a video's planned pauses baked into its spine.

bake_card_pauses.py bakes the title cards and the beat pauses, and bake_clip_insert.py the clips, together with what the first one
baked: it reads that one's sidecar.

What comes from `common` is read off the module when a node runs (`C.run_streaming(...)`), never copied into a name here:
the checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, Optional

import common as C
from card_waivers import card_cut_waivers
from longform_state import LongformState, project_dir as _proj
from paused_spine_files import BakeFiles
from planned_pauses import BeatPause, ClipInsert, PlannedPauses

BAKE_CARD_PAUSES = C.SCRIPTS / "bake_card_pauses.py"
BAKE_CLIP_INSERT = C.SCRIPTS / "bake_clip_insert.py"   # clip inserts: freeze + THE CLIP'S AUDIO in the VO gap (2026-10-08)


def _card_entries(cards: Sequence[tuple[float, str]], waivers: Mapping[str, Any]) -> list[str]:
    """A waived card is baked at its exact second, any other in the silence nearest to its own."""
    return [f"{waivers[lbl]['at']}!:{lbl}" if lbl in waivers else f"{t}:{lbl}" for t, lbl in cards]


def _beat_entries(beats: Sequence[BeatPause]) -> list[str]:
    return [f"{b.at}@{b.seconds}:{b.label}" for b in beats]


def _bake_cards(state: LongformState, node: str, spine: Path, entries: Sequence[str], pause_s: float, files: BakeFiles) -> Optional[C.NodeUpdate]:
    """The first film. `entries` are its pauses as the baker reads them. The halt when it fails, else None."""
    args = [sys.executable, "-u", str(BAKE_CARD_PAUSES), str(spine), "--cards", ",".join(entries),
            "--pause", f"{pause_s}", "--out", str(files.cards), "--json", str(files.cards_sidecar)]
    rc, out = C.run_streaming(args, state, node)
    if rc != 0:
        return C.fail_node(state, node, "bake_card_pauses.py failed (a boundary with no silence trough: move that card per comp-build §5, as kaspa 30bps did)", out)
    return None


def _write_empty_sidecar(sidecar: Path, spine: Path, pause_s: float) -> None:
    """no title cards: an empty card sidecar for the insert baker"""
    C.write_json_atomic(sidecar, {"pauses": [], "pause_s": pause_s, "source": str(spine),
                                  "note": "no chapter card ON; written so bake_clip_insert.py can bake the clip inserts"})


def _bake_clips(state: LongformState, node: str, spine: Path, inserts: Sequence[ClipInsert], files: BakeFiles) -> Optional[C.NodeUpdate]:
    """The film with every pause. The halt when it fails, else None."""
    args = [sys.executable, "-u", str(BAKE_CLIP_INSERT), str(spine), "--cards-json", str(files.cards_sidecar),
            "--out", str(files.final), "--json", str(files.final.with_suffix(".json"))]
    for i in inserts:
        args += ["--insert", f"{i.at}:{i.file}:{i.id}"]
    rc, out = C.run_streaming(args, state, node)
    if rc != 0:
        return C.fail_node(state, node, "bake_clip_insert.py failed (a splice point with no silence trough, or a clip without its own "
                                    "audio: see above; move splice_at in COVER-PLAN.json or recapture the clip, then re-drive)", out)
    return None


def bake_pauses(state: LongformState, node: str, spine: Path, planned: PlannedPauses, pause_s: float, files: BakeFiles) -> Optional[C.NodeUpdate]:
    """Makes `files` out of the final spine. The halt when a baker fails, else None."""
    halt = None
    if planned.cards or planned.beats:
        entries = _card_entries(planned.cards, card_cut_waivers(_proj(state))) + _beat_entries(planned.beats)
        halt = _bake_cards(state, node, spine, entries, pause_s, files)
    else:
        _write_empty_sidecar(files.cards_sidecar, spine, pause_s)
    if halt or not planned.inserts:
        return halt
    return _bake_clips(state, node, spine, planned.inserts, files)
