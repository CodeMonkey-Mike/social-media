"""short_row.py: what a short's row in progress.json says about the short (cut from batch_graph.py, order D3-1)."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any


def is_built(c: Mapping[str, Any]) -> bool:
    return str(c.get("phase", "")) == "7-built" and "PASS" in str(c.get("gate", ""))


def is_deleted(c: Mapping[str, Any]) -> bool:
    """Mike killed it at a gate, 4b or 2nd (review_gates.mark_deleted)."""
    return str(c.get("gate", "")).startswith("deleted")
