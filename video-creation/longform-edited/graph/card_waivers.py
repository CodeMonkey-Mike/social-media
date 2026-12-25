"""card_waivers.py: reads the title cards whose cut Mike waived (`card_cut_waivers` in the settings of GRAPH-PROGRESS.json).

It is below the nodes, because two of them need it: card_pauses bakes such a card at its exact second, and neither it nor
verify_comp judges that cut for silence.
"""
from pathlib import Path
from typing import Any

import common as C


def card_cut_waivers(proj: Path) -> dict[str, Any]:
    """{card title: {"at": the exact second, "why": his reason}}, as the settings have it."""
    return C.setting(proj, "card_cut_waivers", {}) or {}


def waived_cards(proj: Path) -> dict[float, tuple[str, str]]:
    """Card cuts Mike waived (`card_cut_waivers` in GRAPH-PROGRESS.json settings): {round(at, 3): (label, why)}."""
    return {round(float(w["at"]), 3): (lbl, w.get("why", "")) for lbl, w in card_cut_waivers(proj).items()}
