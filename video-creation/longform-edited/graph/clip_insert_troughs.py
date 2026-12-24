"""clip_insert_troughs.py: tries every clip insert of a cover plan on the spine's sound: is there a silence to splice it into?"""
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import common as C


def insert_troughs(ins: Sequence[dict[str, Any]], spine: Path) -> list[str]:
    """Every clip insert's splice_at must snap into a silence trough on the SOURCE spine (bake_card_pauses.snap, the
    lint's own containment guard), checked at the PLAN gate so a bad boundary never reaches the build (every-job,
    2026-10-08: the point after 'Nvidia' had no 30 ms trough and was only found at bake time). Returns the bad ones."""
    if not ins:
        return []
    if str(C.SCRIPTS) not in sys.path:
        sys.path.insert(0, str(C.SCRIPTS))
    from bake_card_pauses import snap
    bad: list[str] = []
    for r in ins:
        t = float(r["splice_at"])
        at, where = snap(spine, t)
        if at is None:
            bad.append(f"{r.get('id')} @{t:.2f}s: {where}")
        else:
            print(f"[longform] coverage: {r.get('id')} splice {t:.2f}s -> trough {at:.3f}s ({where})", flush=True)
    return bad
