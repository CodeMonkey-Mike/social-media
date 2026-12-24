"""raw_takes.py: says which raw takes a spine's low-bitrate proxy is made of.

Before there is a proxy they are chosen, from the masters in the project's raw/ folder. Once several are joined into one, the
list that to_low_bps.py leaves next to it (`<scope>.lowbps.takes.json`) names them; for a single take it writes none.
"""
import json
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Optional


def _pick_raw(takes: Sequence[Path], scope: str) -> Optional[Path]:
    named = [t for t in takes if t.stem == scope]
    if named:
        return named[0]
    return takes[0] if len(takes) == 1 else None


def _natural(p: Path):
    return [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", p.name)]


def takes_for_proxy(takes: Sequence[Path], scope: str) -> list[Path]:
    """The raw take(s) the proxy is built from: the take named <scope>, or the only take, or, for scope ALL with
    SEVERAL takes and none named ALL, EVERY take in natural name order (OBS names its files by start time, and
    chapter-range names sort the same way): to_low_bps.py joins them into ONE proxy and the chain runs once
    (Mike 2026-11-23, plan-to-make-millions: Chapter 1 recorded as one file, the rest as another)."""
    one = _pick_raw(takes, scope)
    if one:
        return [one]
    return sorted(takes, key=_natural) if scope == "ALL" and len(takes) > 1 else []


def takes_json(lowbps: Path) -> Path:
    return lowbps.with_name(lowbps.name[:-4] + ".takes.json")


def take_boundaries(lowbps: Path) -> list[tuple[str, float]]:
    """[(file, start s)] of every take AFTER the first in a joined proxy; [] for a single-take proxy."""
    try:
        takes = json.loads(takes_json(lowbps).read_text(encoding="utf-8")).get("takes") or []
        return [(str(t["file"]), float(t["start"])) for t in takes[1:]]
    except Exception:
        return []
