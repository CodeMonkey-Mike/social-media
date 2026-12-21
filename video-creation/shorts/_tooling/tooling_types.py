"""tooling_types.py: the shapes the shorts tooling reads back from its own files (order D1-8, ticket T7, 2026-12-21).

Types only: importing this module runs nothing but definitions. stage_lock.py imports it. stage_lock.py runs as a
script from this folder, and its one in-process importer (cleanup/remotion_comps.py) puts this folder on sys.path
first, so the import finds this file.
"""
from typing import NotRequired, TypedDict


class LockRecord(TypedDict):
    """One held slot of a stage lock: what stage_lock.py's acquire writes to .locks/<stage>.<slot>.lock."""
    owner: str                    # --owner (default "unknown")
    pid: int                      # the acquiring process
    ts: float                     # time.time() when it was taken
    stage: str                    # "chatgpt" or "render"
    slot: int
    holder_pid: NotRequired[int]  # --holder-pid, only when given: the slot is then broken only when it is dead
