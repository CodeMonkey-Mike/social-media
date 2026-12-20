"""edit_plan_types.py: the row shape reconcile_docs.py builds from TRANSITION-PLAN.json (order D1-7, ticket T6, 2026-12-20).

Types only: importing this module runs nothing but definitions. reconcile_docs.py imports it for real; the graph runs
reconcile_docs.py as a script (`python -u <path>`), so this folder is first on sys.path when it loads.
"""
from typing import TypedDict


class PlanRow(TypedDict):
    """One TRANSITION-PLAN.json row as reconcile_docs.main normalises it."""
    tc: float     # the scene change's time on the final spine, seconds
    role: str     # "card", "face-cut", "MELT-transform", ...
    id: str       # the prefixed transition id (rmn: / lib: / hand:)
    dur: float    # duration_s, 0 when the plan leaves it out
