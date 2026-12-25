"""cut_command.py: the `cut` subcommand of run.py (cut from run.py, order D3-1): Lane 2 Phase 4, from the clip-strategist's
clip-plan.json to Mike's 4b review.

run.py's header says how to call it. What it checks, it checks before the graph starts, and it writes nothing but a
sandbox's folders.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Callable, Mapping
from datetime import date
from typing import Any, NoReturn

from intake_graph import REPO_ROOT, SCRIPTS
from plan_file import plan_path, read_plan
from refusal import require_file, required_batch
from segment_run import run_to_exit
from segment_start import SegmentStart, stub_start, thread_of_today
from segment_types import SegmentReport
from shorts_folder import shorts_folder
from shorts_graph import CutState, build_cut_graph
from shorts_types import CutExpected
from vertical_master import find_master, master_size


def main_cut(report: SegmentReport) -> NoReturn:
    """`report`: report_cut, as run.py wraps it."""
    sys.path.insert(0, str(SCRIPTS))
    from cut_topics import validate_plan  # noqa: E402  (one source of truth)

    args = _options().parse_args()
    start = (_stub_start(args.stub, args.date, args.thread) if args.stub
             else _real_start(args, validate_plan))
    run_to_exit(start, lane=2, build_graph=build_cut_graph, report=report, resume=args.resume)


def _options() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="run.py cut",
                                 description="Run the Lane 2 CUT segment (Phase 4 exec) "
                                             "through LangGraph.")
    ap.add_argument("--batch")
    ap.add_argument("--plan", default=None)
    ap.add_argument("--master", default=None)
    ap.add_argument("--out-base", default=None)
    ap.add_argument("--registry-root", default=None)
    ap.add_argument("--date", default=str(date.today()))
    ap.add_argument("--note", default=None)
    ap.add_argument("--no-register", action="store_true")
    ap.add_argument("--force", action="store_true",
                    help="let finalize overwrite a progress.json already past the cut phase")
    ap.add_argument("--thread", default=None)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--stub", choices=["ok", "fail"], default="")
    ap.add_argument("--test-sandbox", default="")
    return ap


# ── what the graph starts with ──────────────────────────────────────────────────────────────────────────────────────
def _stub_start(stub: str, run_date: str, thread: str | None) -> SegmentStart:
    state: CutState = {
        "batch": "stub-batch", "plan_path": "stub-plan.json", "master": "stub.mp4",
        "out_base": "stub-out", "registry_root": "stub-root",
        "run_date": run_date, "note": None, "no_register": False, "force": False,
        "test_sandbox": "", "stub": stub,
        "expected": [{"n": 1, "slug": "stub-clip", "sum_s": 42.0},
                     {"n": 2, "slug": "stub-clip-b", "sum_s": 21.0}],
        "master_geometry": "1080x1920", "status": "running",
    }
    return stub_start("cut", stub, state, thread)


def _real_start(args: argparse.Namespace, validate_plan: Callable[[Any, str], object]) -> SegmentStart:
    """From every option but --stub and --resume, or a refusal. `validate_plan`: cut_topics.py's, which prints its own
    refusal."""
    batch = required_batch(args.batch)
    sandbox: str = args.test_sandbox
    out_base = shorts_folder(batch, sandbox=sandbox, given=args.out_base, repo=REPO_ROOT)
    registry_root = os.path.abspath(sandbox) if sandbox else args.registry_root or str(REPO_ROOT)
    if sandbox:
        _make_sandbox(out_base, registry_root)

    clip_plan = plan_path(args.plan, out_base, "clip-plan.json")
    require_file(clip_plan, f"clip-plan.json not found: {clip_plan}\n"
                 "The clip-strategist's plan must land on disk BEFORE the cut segment "
                 "runs (the agent-handoff gate: the plan IS the gate artifact).")
    plan = read_plan(clip_plan, "clip-plan.json")
    master = find_master(args.master, lambda: plan.get("source_vertical"), REPO_ROOT)

    validate_plan(plan, master)          # fail fast, same checks the cutter runs
    size = master_size(master, in_sandbox=bool(sandbox))
    expected = _expected(plan["clips"])
    state: CutState = {
        "batch": batch, "plan_path": clip_plan, "master": master,
        "out_base": out_base, "registry_root": registry_root,
        "run_date": args.date, "note": args.note,
        "no_register": args.no_register, "force": args.force,
        "test_sandbox": sandbox, "stub": "",
        "expected": expected, "master_geometry": size,
        "status": "running",
    }
    banner = (f"Cut graph | {batch} | {len(expected)} clips | master {size}"
              + (f" | TEST SANDBOX {sandbox}" if sandbox else ""))
    return SegmentStart(state=state, thread=args.thread or thread_of_today("cut", batch), banner=banner, batch=batch,
                        requested=batch)


def _make_sandbox(out_base: str, registry_root: str) -> None:
    """The batch's folder and an empty batches.json: what is there already stays."""
    os.makedirs(out_base, exist_ok=True)
    reg_file = os.path.join(registry_root, "batches.json")
    if not os.path.isfile(reg_file):
        with open(reg_file, "w", encoding="utf-8") as f:
            json.dump({"$note": "TEST SANDBOX batches.json — not production",
                       "batches": []}, f, indent=2)


def _expected(clips: list[dict[str, Any]]) -> list[CutExpected]:
    """The clips the graph checks the cut against, from the plan's."""
    return [{"n": c["clip_id"], "slug": c["slug"],
             "sum_s": round(sum(float(s["end"]) - float(s["start"])
                                for s in c["segments"]), 3)}
            for c in clips]


# ── how it ended ────────────────────────────────────────────────────────────────────────────────────────────────────
def report_cut(final: Mapping[str, Any]) -> int:
    status = final.get("status", "?")
    print(f"GRAPH {status.upper()}")
    if status != "done":
        print(f"  {final.get('error', 'no error detail')}")
        return 1
    s = final["cut"]
    if s.get("sandbox"):
        print("  ** TEST SANDBOX RUN — nothing was written to production paths **")
    if s.get("stub"):
        print(f"  batch: {s.get('batch')} (stub) · {s.get('clips')} clips")
        return 0
    print(f"  batch: {s['batch']} · {s['clips']} clips · "
          f"{s.get('total_s') or '?'}s total")
    for slug, d in (s.get("clip_durations") or {}).items():
        print(f"    - {slug}: {d:.1f}s")
    print(f"  dashboard:  {s.get('dashboard')}")
    print(f"  registered: {'yes (active)' if s.get('registered') else 'SKIPPED (--no-register)'}"
          " · progress.json at the 4b gate")
    print("  next: Mike's Phase 4b review on the dashboard (delete calls by clip number); "
          "then tighten-strategists per survivor -> `run.py tighten --batch <b> --min-sil N`.")
    return 0
