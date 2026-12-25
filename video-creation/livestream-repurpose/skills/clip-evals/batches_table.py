"""batches_table.py: the table of the `list` command, a line of text per batch on record (cut from clip_evals.py, order
D3-1).
"""
from __future__ import annotations

from collections.abc import Container
from typing import Any, Optional

Clip = dict[str, Any]          # a row of clips_on_record.clip_table

HEAD = (f"  {'batch':26s} {'prompt version':14s} {'model':24s} {'4b kept/killed':>14s} {'2nd kept/killed':>15s} "
        f"{'kills why':>9s} {'misses':>9s} {'transcript':>10s} {'replays':>7s}")


def _tally(cl: list[Clip], gate: str) -> str:
    got = [c["gates"][gate] for c in cl if gate in c["gates"]]
    return f"{got.count('kept')}/{got.count('killed')}" if got else "-"


def _first(cl: list[Clip], field: str) -> Any:
    return next((c[field] for c in cl if c[field]), None)


def _kills_why(b: Any, cl: list[Clip], reasons: Container[tuple[Any, Any]]) -> str:
    """How many of the killed clips have a reason: (batch, clip) is in `reasons`."""
    kills = [c for c in cl if "killed" in c["gates"].values()]
    return f"{sum(1 for c in kills if (b, c['clip_id']) in reasons)}/{len(kills)}" if kills else "-"


def batch_line(b: Any, cl: list[Clip], misses: Optional[list[dict[str, Any]]], reasons: Container[tuple[Any, Any]], *,
               saved: bool, replays: int) -> str:
    """Batch `b` with its clips `cl`. `misses` is None when nobody was asked, `saved` says its transcript is kept."""
    pv = _first(cl, "prompt_version") or "not recorded"
    model = _first(cl, "model") or "unknown"
    miss = str(len(misses)) if misses is not None else "not asked"
    transcript = "saved" if saved else "gone"
    return (f"  {b[:26]:26s} {pv:14s} {model[:24]:24s} {_tally(cl, '4b'):>14s} {_tally(cl, '2nd'):>15s} "
            f"{_kills_why(b, cl, reasons):>9s} {miss:>9s} {transcript:>10s} {replays:7d}")
