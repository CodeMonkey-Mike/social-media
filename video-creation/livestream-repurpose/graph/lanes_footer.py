"""lanes_footer.py: ends a segment's report with the BATCH LANES footer (cut from run.py, order D3-1)."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from batch_graph import print_lanes_footer, reg_entry
from segment_types import SegmentReport


def with_lanes_footer(fn: SegmentReport, key: str, batch_field: str = "batch") -> SegmentReport:
    """Every segment report now ends with the BATCH LANES footer, so a pending lane is
    visible at the end of EVERY invocation, not only in the intake's frontier banner."""
    def wrapped(final: Mapping[str, Any]) -> int:
        rc = fn(final)
        try:
            s = final.get(key) if isinstance(final, dict) else None
            b = (s or {}).get(batch_field)
            if b and not (s or {}).get("stub") and not (s or {}).get("sandbox") \
                    and reg_entry(b):
                print_lanes_footer(b)
        except Exception:
            pass
        return rc
    return wrapped
