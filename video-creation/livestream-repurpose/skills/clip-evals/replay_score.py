"""replay_score.py: scores replays against Mike's recorded verdicts (cut from clip_evals.py, order D3-1).

Every pick of a replay is the clip it matches, a miss it finds, or new territory. clips_on_record.clip_table() and
missed_clips.miss_table() are the answer key.
"""
from __future__ import annotations

from collections.abc import Iterator
from typing import Any, NamedTuple, Optional

from clip_overlap import best_match, overlap, seconds, segs_of
from percentages import pct

MISS_NEAR_S = 30.0       # a miss given as one timestamp counts as found when a pick lands within 30 s of it
REUSE_MIN_S = 10.0       # a pick that carries >= 10 s of a KILLED clip is flagged, whatever it was matched to

Clips = dict[tuple[Any, Any], dict[str, Any]]          # clip_table's rows
Misses = dict[Any, list[dict[str, Any]]]               # miss_table's misses, per batch


def picks_of(plan_clips: Optional[list[dict[str, Any]]]) -> Iterator[tuple[dict[str, Any], list[list[float]]]]:
    """The picks among the clips of a replay's plan, with their segments. A clip without a segment is no pick."""
    for p in plan_clips or []:
        segs = segs_of(p)
        if segs:
            yield p, segs


# ── one pick ────────────────────────────────────────────────────────────────────────────────────────────────────────
class _Verdict(NamedTuple):
    """What a pick turned out to be."""
    kind: str                          # the count it goes into: "hit", "bad", "found_miss" or "unjudged"
    what: str                          # the same in words
    match: Optional[dict[str, Any]]    # the judged clip it is


def _found_miss(segs: list[list[float]], items: list[dict[str, Any]]) -> Optional[dict[str, Any]]:
    for m in items:
        for start, end in m.get("spans") or []:
            if end is not None:
                span = [[start, end]]
                if overlap(segs, span) >= min(10.0, 0.3 * min(seconds(segs), seconds(span))):
                    return m
            elif any(a - MISS_NEAR_S <= start <= b + MISS_NEAR_S for a, b in segs):
                return m
    return None


def _verdict(segs: list[list[float]], batch: Any, judged: list[dict[str, Any]], misses: Misses) -> _Verdict:
    m = best_match(segs, judged)
    if m and m["gates"]["4b"] == "killed":
        return _Verdict("bad", f"re-picks KILLED clip {m['clip_id']} ({m['slug']})", m)
    if m:
        return _Verdict("hit", f"matches kept clip {m['clip_id']} ({m['slug']})", m)
    miss = _found_miss(segs, misses.get(batch) or [])
    if miss:
        return _Verdict("found_miss", f"finds a recorded miss ({miss.get('note') or 'no note'})", None)
    return _Verdict("unjudged", "no verdict on record (new territory)", None)


def _reused(segs: list[list[float]], judged: list[dict[str, Any]], match: Optional[dict[str, Any]]) -> list[dict[str, Any]]:
    """The killed clips a pick carries a stretch of, beside the clip it is."""
    # The match rule works on whole clips, so a pick can match a KEPT clip and still carry a stretch of a
    # KILLED one. That does not change the score; it is shown so a reader can judge it.
    return [{"clip_id": c["clip_id"], "seconds": round(overlap(segs, c["segments"]), 1)}
            for c in judged if c is not match and c["gates"]["4b"] == "killed" and c.get("segments")
            and overlap(segs, c["segments"]) >= REUSE_MIN_S]


def _scored_pick(p: dict[str, Any], segs: list[list[float]], batch: Any, judged: list[dict[str, Any]],
                 misses: Misses) -> dict[str, Any]:
    kind, what, m = _verdict(segs, batch, judged, misses)
    reused = _reused(segs, judged, m)
    if reused:
        what += "; also reuses " + ", ".join(f"{r['seconds']:.0f} s of killed clip {r['clip_id']}" for r in reused)
    return {"slug": p.get("slug"), "title": p.get("title"), "seconds": seconds(segs), "segments": segs,
            "kind": kind, "match": m["clip_id"] if m else None, "reuses_killed": reused, "result": what}


# ── one replay ──────────────────────────────────────────────────────────────────────────────────────────────────────
def _judged(clips: Clips, batch: Any) -> list[dict[str, Any]]:
    return [c for c in clips.values() if c["batch"] == batch and c["matched"] and "4b" in c["gates"]]


def _total(judged: list[dict[str, Any]], verdict: str) -> int:
    return len({c["clip_id"] for c in judged if c["gates"]["4b"] == verdict})


def _matched(detail: list[dict[str, Any]], kind: str) -> set[Any]:
    return {d["match"] for d in detail if d["kind"] == kind}


def score_replay(rep: dict[str, Any], clips: Clips, misses: Misses) -> dict[str, Any]:
    """One replay against the recorded verdicts of its batch. The 4b verdict is the answer key: 4b judges the
    CHOICE of clip, while a 2nd-gate kill may judge the edit."""
    batch = rep.get("batch")
    judged = _judged(clips, batch)
    detail = [_scored_pick(p, segs, batch, judged, misses)
              for p, segs in picks_of((rep.get("plan") or {}).get("clips"))]
    kinds = [d["kind"] for d in detail]
    return {"file": rep.get("file"), "batch": batch, "prompt_version": rep.get("prompt_version"),
            "model": rep.get("model"), "picks": len(detail), "hit": kinds.count("hit"), "bad": kinds.count("bad"),
            "found_miss": kinds.count("found_miss"), "unjudged": kinds.count("unjudged"),
            "kept_total": _total(judged, "kept"), "killed_total": _total(judged, "killed"),
            "kept_refound": _matched(detail, "hit"), "killed_repicked": _matched(detail, "bad"),
            "reuses_killed": sum(1 for d in detail if d["reuses_killed"]), "detail": detail}


# ── all of them ─────────────────────────────────────────────────────────────────────────────────────────────────────
def _sums(per: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The scored replays summed per prompt version and model."""
    groups = {}
    for r in per:
        key = f"{r['prompt_version'] or 'unknown'} | {r['model'] or 'unknown'}"
        g = groups.setdefault(key, {"group": key, "replays": 0, "picks": 0, "hit": 0, "bad": 0, "found_miss": 0,
                                    "unjudged": 0, "kept_total": 0, "killed_total": 0, "kept_refound": 0,
                                    "killed_repicked": 0, "reuses_killed": 0})
        g["replays"] += 1
        for f in ("picks", "hit", "bad", "found_miss", "unjudged", "kept_total", "killed_total", "reuses_killed"):
            g[f] += r[f]
        g["kept_refound"] += len(r["kept_refound"])
        g["killed_repicked"] += len(r["killed_repicked"])
    rows = []
    for key in sorted(groups):
        g = groups[key]
        good = g["hit"] + g["found_miss"]
        g["precision_on_judged"] = pct(good, good + g["bad"])
        g["kept_refound_pct"] = pct(g["kept_refound"], g["kept_total"])
        g["killed_repicked_pct"] = pct(g["killed_repicked"], g["killed_total"])
        rows.append(g)
    return rows


def score_all(replays: list[dict[str, Any]], clips: Clips, misses: Misses) -> dict[str, list[dict[str, Any]]]:
    """Each replay's score, and their sums. The clips found again are sorted lists here, so it is plain JSON."""
    per = [score_replay(r, clips, misses) for r in replays]
    rows = _sums(per)
    for r in per:
        r["kept_refound"], r["killed_repicked"] = sorted(r["kept_refound"]), sorted(r["killed_repicked"])
    return {"rows": rows, "replays": per}
