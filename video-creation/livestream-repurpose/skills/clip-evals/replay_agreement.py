"""replay_agreement.py: how far the replays of one prompt agree with each other (cut from clip_evals.py, order D3-1).

The strategist picks other clips each time it runs. What two runs of the SAME prompt differ by is noise.
"""
from __future__ import annotations

from typing import Any, Optional

from clip_evals_types import NoiseRow
from clip_overlap import MATCH_MIN, match_score
from percentages import pct
from replay_score import picks_of


def _matching_pairs(sa: list[list[list[float]]], sb: list[list[list[float]]]) -> list[tuple[float, float, int, int]]:
    """Every pick of one run with every pick of the other that passes the match rule: (IoU, share, place, place)."""
    cands = []
    for i, x in enumerate(sa):
        for j, y in enumerate(sb):
            share, iou = match_score(x, y)
            if share >= MATCH_MIN:
                cands.append((iou, share, i, j))
    return cands


def pick_agreement(a: dict[str, Any], b: dict[str, Any]) -> Optional[float]:
    """How alike two replays' picks are, 0 to 100. Picks are paired ONE TO ONE (best intersection-over-union
    first, and a pair must pass the usual match rule), then: 2 x pairs / all picks of both runs. One to one
    matters: a run that adds a short impact clip beside the same long clip has made one more pick, and a looser
    pairing would hide that by letting the impact clip ride on the long one."""
    sa, sb = ([segs for _, segs in picks_of((rep.get("plan") or {}).get("clips"))] for rep in (a, b))
    if not sa or not sb:
        return None
    used_a, used_b = set[int](), set[int]()
    for _, _, i, j in sorted(_matching_pairs(sa, sb), reverse=True):
        if i not in used_a and j not in used_b:
            used_a.add(i)
            used_b.add(j)
    return pct(2 * len(used_a), len(sa) + len(sb))


def _precision(scored: dict[str, Any]) -> Optional[float]:
    """Of one run. None when every pick was new territory."""
    good = scored.get("hit", 0) + scored.get("found_miss", 0)
    return pct(good, good + scored.get("bad", 0))


def _agreement(runs: list[dict[str, Any]]) -> Optional[float]:
    """The mean over every two runs that can be compared."""
    pairs = [pick_agreement(a, b) for i, a in enumerate(runs) for b in runs[i + 1:]]
    pairs = [x for x in pairs if x is not None]
    return round(sum(pairs) / len(pairs), 1) if pairs else None


def _spread(precisions: list[Optional[float]]) -> Optional[float]:
    known = [x for x in precisions if x is not None]
    return round(max(known) - min(known), 1) if len(known) >= 2 else None


def _row(of: tuple[Any, Any, Any], runs: list[dict[str, Any]], by_file: dict[Any, dict[str, Any]]) -> NoiseRow:
    """`of` is what the runs have in common: the batch, the prompt version and the model."""
    batch, version, model = of
    agreement = _agreement(runs)
    precisions = [_precision(by_file.get(r.get("file")) or {}) for r in runs]
    return {
        "batch": batch, "prompt_version": version, "model": model, "runs": len(runs),
        "picks": [len((r.get("plan") or {}).get("clips") or []) for r in runs],
        "agreement": agreement, "precisions": precisions, "precision_spread": _spread(precisions)}


def noise_table(replays: list[dict[str, Any]], scored: list[dict[str, Any]]) -> list[NoiseRow]:
    """The noise floor: for every batch replayed MORE THAN ONCE under one prompt and model, how much the runs
    differ from each other. A prompt edit only counts when it moves the score by more than this."""
    by_file = {r["file"]: r for r in scored}
    groups = {}
    for r in replays:
        groups.setdefault((r.get("batch"), r.get("prompt_version"), r.get("model")), []).append(r)
    return [_row(of, runs, by_file) for of, runs in sorted(groups.items(), key=str) if len(runs) >= 2]
