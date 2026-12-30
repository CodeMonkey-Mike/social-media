"""paused_spine_reuse.py: says whether a paused spine on the disk still has the pauses its video plans."""
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from planned_pauses import BeatPause, ClipInsert, PlannedPauses


def _same_clips(pauses: Sequence[Any], inserts: Sequence[ClipInsert]) -> bool:
    return sorted(str(p.get("label") or "") for p in pauses if p.get("clip")) == sorted(i.id for i in inserts)


def _same_beats(pauses: Sequence[Any], beats: Sequence[BeatPause]) -> bool:
    """By the length that was asked for: `dur` is that length in whole frames (1.46 s is baked as 1.4667 s)."""
    have = sorted((round(float(p.get("dur_exact") or p["dur"]), 2), str(p["beat"])) for p in pauses if p.get("beat"))
    return have == sorted((round(b.seconds, 2), b.label) for b in beats)


def still_fits(paused: Path, spine: Path, planned: PlannedPauses) -> bool:
    """re-drive: reuse the latest paused spine only if it was baked from THIS source with exactly these inserts. The title cards
    are not compared. A sidecar that can't be read fits nothing."""
    try:
        sidecar = json.loads(paused.with_suffix(".json").read_text(encoding="utf-8"))
        pauses = sidecar.get("pauses") or []
        return (_same_clips(pauses, planned.inserts) and Path(str(sidecar.get("source") or "")).name == spine.name
                and _same_beats(pauses, planned.beats))
    except Exception:
        return False
