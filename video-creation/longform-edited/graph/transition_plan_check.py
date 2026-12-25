"""transition_plan_check.py: judges a transition plan, the TRANSITION-PLAN.json that says how each scene of a video changes into the
next.

transition_plan_check() gives the first reason to refuse a plan, or None. The transitions node halts the video on that one
reason, and the plan is fixed by it, so the order counts: the plan as a whole comes first, then its two picks, then its rows, all
of the first bad row's checks before the next row's, and its budget last. What the video's face style asks of the same plan is in
face_style_check.py.
"""
import json
import re
from collections.abc import Sequence, Set
from typing import Any, Optional

from transition_library import library_ids

Row = Any   # a row of the plan's `transitions`, the JSON object itself: a key may be missing, and hold anything
MARQUEES = ("MELT-transform", "SPIN-newfacet")   # the roles the budget counts


# ── the plan as a whole ─────────────────────────────────────────────────────────────────────────────────────────────
def _missing_key(plan: dict[str, Any]) -> Optional[str]:
    for k in ("card_pick", "face_glitch_pick", "transitions", "melt_spin_budget", "consistency_check"):
        if k not in plan:
            return f"missing key {k}"
    return None


def _em_dash(plan: dict[str, Any]) -> Optional[str]:
    if "\u2014" in json.dumps(plan, ensure_ascii=False):
        return "em dash in the plan text (persona rule)"
    return None


# ── the two picks ───────────────────────────────────────────────────────────────────────────────────────────────────
def _bad_card_pick(card: str) -> Optional[str]:
    if not re.match(r"^(rmn|hand):[a-z0-9-]+$", card):
        return f"card_pick.id must be rmn:<presentation> or hand:<name> (e.g. hand:cube-3d), got {card!r}"
    return None


def _bad_face_pick(face: str, ids: Set[str]) -> Optional[str]:
    fam_ok = face.startswith("lib:") and (face[4:] in ids or any(i.startswith(face[4:] + "-") for i in ids))
    if not (face.startswith("hand:") or fam_ok):
        return f"face_glitch_pick.id must be hand:<name>, a library id or a library family (lib:blocks-max), got {face!r}"
    return None


# ── one row ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def _bad_id(tid: str, tc: float, ids: Set[str]) -> Optional[str]:
    if not re.match(r"^(rmn|lib|hand):", tid):
        return f"row at {tc:.2f}s has no source prefix on its id: {tid!r}"
    if tid.startswith("lib:") and tid[4:] not in ids:
        return f"row at {tc:.2f}s: {tid} does not resolve in the transition library"
    return None


def _bad_marquee(r: Row, tc: float) -> Optional[str]:
    role = str(r.get("role", ""))
    if role not in MARQUEES:
        return None
    if not r.get("sfx_duck"):
        return f"{role} at {tc:.2f}s must set sfx_duck true"
    if not re.search(r"TRANSFORM|NEW.?FACET", str(r.get("why", "")), re.I):
        return f"{role} at {tc:.2f}s: why must justify TRANSFORM vs NEW FACET"
    return None


def _bad_row(r: Row, duration: float, ids: Set[str]) -> Optional[str]:
    try:
        tc = float(r.get("tc"))
    except (TypeError, ValueError):
        return f"row without a numeric tc: {str(r)[:70]}"
    if tc < 0 or tc > duration + 0.6:
        return f"row at {tc}s is outside the spine ({duration:.2f}s)"
    return _bad_id(str(r.get("id", "")), tc, ids) or _bad_marquee(r, tc)


# ── all the rows ────────────────────────────────────────────────────────────────────────────────────────────────────
def _bad_rows(rows: Sequence[Row], duration: float, ids: Set[str]) -> Optional[str]:
    if not rows:
        return "transitions is empty"
    for r in rows:
        why = _bad_row(r, duration, ids)
        if why:
            return why
    return None


def _bad_budget(budget: Any, rows: Sequence[Row]) -> Optional[str]:
    bud = budget or {}
    melt, spin = (sum(str(r.get("role", "")) == role for r in rows) for role in MARQUEES)
    if int(bud.get("melt_used", -1)) != melt or int(bud.get("spin_used", -1)) != spin:
        return f"melt_spin_budget says melt {bud.get('melt_used')} / spin {bud.get('spin_used')} but the rows carry {melt} / {spin}"
    return None


# ── the whole plan ──────────────────────────────────────────────────────────────────────────────────────────────────
def transition_plan_check(plan: dict[str, Any], duration: float) -> Optional[str]:
    """TRANSITION-PLAN.json verified from disk: schema, one card pick (rmn:), one face pick, every lib: id
    resolves in the library, every row source-tagged with a numeric tc on the spine, melt/spin rows duck
    the SFX and justify TRANSFORM vs NEW FACET, the budget matches the rows, no em dashes."""
    why = _missing_key(plan) or _em_dash(plan)
    if why:
        return why
    ids = library_ids()   # only now: a plan refused before never gets there
    rows = plan.get("transitions") or []
    return (_bad_card_pick(str((plan.get("card_pick") or {}).get("id", "")))
            or _bad_face_pick(str((plan.get("face_glitch_pick") or {}).get("id", "")), ids)   # only read when the card pick has passed
            or _bad_rows(rows, duration, ids)
            or _bad_budget(plan.get("melt_spin_budget"), rows))
