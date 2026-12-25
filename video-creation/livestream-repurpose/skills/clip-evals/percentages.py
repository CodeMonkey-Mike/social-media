"""percentages.py: a share as a percentage (cut from clip_evals.py, order D3-1)."""
from __future__ import annotations

from typing import Optional


def pct(num: float, den: float) -> Optional[float]:
    """One decimal. None when there is nothing to take a share of, which is not the same as 0."""
    return round(100.0 * num / den, 1) if den else None
