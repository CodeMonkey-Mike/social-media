"""score_report.py: prints the scores as tables in the terminal (cut from clip_evals.py, order D3-1)."""
from __future__ import annotations

from typing import Any, Optional

from clip_evals_types import RecordScore


def _fmt(v: Optional[float], suffix: str = "%") -> str:
    return "-" if v is None else f"{v}{suffix}"


def print_score(rec: RecordScore, rep: dict[str, list[dict[str, Any]]], detail: bool = True) -> None:
    print("FROM THE GATE RECORD (what was proposed, and what was kept or killed)")
    print(f"  {'prompt version | model':44s} {'batches':>7s} {'judged':>6s} {'kept':>5s} {'kill 4b':>7s} "
          f"{'precision':>9s} {'kill 2nd':>8s} {'final':>7s} {'recall':>14s}")
    for r in rec["rows"]:
        recall = (f"{_fmt(r['recall'])} ({r['recall_batches']} b.)" if r["recall_batches"] else "not reviewed")
        print(f"  {r['group'][:44]:44s} {r['batches']:7d} {r['judged']:6d} {r['kept_4b']:5d} {r['killed_4b']:7d} "
              f"{_fmt(r['selection_precision']):>9s} {r['killed_2nd']:8d} {_fmt(r['final_precision']):>7s} "
              f"{recall:>14s}")
    if not rec["rows"]:
        print("  (nothing on record yet)")
    if rec["left_out_batches"]:
        print(f"  left out (a kill that cannot be tied to a proposal): {', '.join(rec['left_out_batches'])}")
    print("\nREPLAYS (old transcripts re-run under a later prompt, matched to the 4b verdicts)")
    print(f"  {'prompt version | model':44s} {'replays':>7s} {'picks':>5s} {'kept':>5s} {'killed':>6s} "
          f"{'misses':>6s} {'new':>4s} {'precision':>9s} {'kept found':>10s} {'kills repicked':>14s}")
    for g in rep["rows"]:
        print(f"  {g['group'][:44]:44s} {g['replays']:7d} {g['picks']:5d} {g['hit']:5d} {g['bad']:6d} "
              f"{g['found_miss']:6d} {g['unjudged']:4d} {_fmt(g['precision_on_judged']):>9s} "
              f"{_fmt(g['kept_refound_pct']):>10s} {_fmt(g['killed_repicked_pct']):>14s}")
    if not rep["rows"]:
        print("  (no replays yet: python clip_evals.py replay --batch <batch>)")
    if detail:
        for r in rep["replays"]:
            print(f"\n  {r['file']}")
            for d in r["detail"]:
                print(f"    {d['seconds']:6.1f}s  {str(d['slug'])[:46]:46s} {d['result']}")


def print_replay(name: str, res: dict[str, Any]) -> None:
    """One replay by itself, right after it ran. `name` is its file."""
    print(f"\n{name}: {res['picks']} picks | {res['hit']} match a kept clip | {res['bad']} re-pick a "
          f"killed clip | {res['found_miss']} find a recorded miss | {res['unjudged']} have no verdict")
    for d in res["detail"]:
        print(f"  {d['seconds']:6.1f}s  {str(d['slug'])[:46]:46s} {d['result']}")
    print("\nfull table: python video-creation/livestream-repurpose/skills/clip-evals/clip_evals.py score")
