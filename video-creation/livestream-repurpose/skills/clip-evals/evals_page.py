"""evals_page.py: the data of the dashboard's Evals page, as one object (cut from clip_evals.py, order D3-1).

It opens nothing: clip_evals.dashboard_data() reads the files, asks page_data(), and adds the saved scores.
"""
from __future__ import annotations

from collections.abc import Callable
from typing import Any

from clip_evals_types import RecordScore
from clip_overlap import MATCH_MIN
from clips_on_record import clip_table
from evals_page_batches import page_batches
from percentages import pct
from replay_agreement import noise_table

Row = dict[str, Any]


# ── the totals ──────────────────────────────────────────────────────────────────────────────────────────────────────
def _judged(lines: list[Row], left_out: set[Any]) -> list[Row]:
    """The clips that count: judged at gate 4b, in a batch that no score leaves out."""
    return [c for c in clip_table(lines).values()
            if c["matched"] and c["batch"] not in left_out and "4b" in c["gates"]]


def _precision(scored: list[Row]) -> Row:
    kept = sum(1 for c in scored if c["gates"]["4b"] == "kept")
    return {"scored_batches": len({c["batch"] for c in scored}), "judged": len(scored), "kept": kept,
            "killed_4b": len(scored) - kept,
            "killed_2nd": sum(1 for c in scored if c["gates"].get("2nd") == "killed"),
            "precision": pct(kept, len(scored))}


def _recall(batches: list[Row]) -> Row:
    reviewed = [b for b in batches if b["misses_reviewed"] and b["scored"]]
    kept_rev = sum(b["gates"].get("4b", {}).get("kept", 0) for b in reviewed)
    n_missed = sum(len(b["misses"]) for b in reviewed)
    return {"recall": pct(kept_rev, kept_rev + n_missed), "recall_batches": len(reviewed), "missed": n_missed}


def _kills_with_reason(batches: list[Row]) -> int:
    return sum(1 for b in batches for c in b["clips"] if c["reasons"] and "killed" in c["verdicts"].values())


def _last_at(lines: list[Row]) -> Any:
    verdict_times: list[Any] = [x.get("at") for x in lines if x.get("at")]
    return max(verdict_times) if verdict_times else None


def _totals(lines: list[Row], batches: list[Row], left_out: set[Any], n_replays: int) -> Row:
    return {
        "lines": len(lines), "batches": len(batches), **_precision(_judged(lines, left_out)), **_recall(batches),
        "replays": n_replays, "replayable": sum(1 for b in batches if b["transcript_saved"]),
        "kills_with_reason": _kills_with_reason(batches),
        "left_out": sorted(left_out), "last_verdict_at": _last_at(lines),
    }


# ── the page ────────────────────────────────────────────────────────────────────────────────────────────────────────
def _with_when(scored: list[Row], replays: list[Row]) -> list[Row]:
    """The scored replays, each with when it ran and Mike's brief for it, from its file."""
    when = {r.get("file"): {"replayed_at": r.get("replayed_at"), "brief": r.get("brief")} for r in replays}
    return [{**r, **when.get(r["file"], {})} for r in scored]


def page_data(lines: list[Row], rec: RecordScore, rep: dict[str, list[Row]], replays: list[Row],
              has_transcript: Callable[[Any], bool], now: Callable[[], str]) -> Row:
    """The page without its history. `rec` is the record's score, `rep` the replays' (replay_score.score_all), and
    `replays` are the replays as they are on disk."""
    left_out = set(rec["left_out_batches"])
    batches = page_batches(lines, left_out, replays, has_transcript)
    scored = _with_when(rep["replays"], replays)
    return {
        "generated_at": now(), "match_min": MATCH_MIN,
        "totals": _totals(lines, batches, left_out, len(replays)),
        "score": {"record": rec["rows"], "replays": rep["rows"]},
        "noise": noise_table(replays, scored),
        "batches": batches,
        "replays": scored,
    }
