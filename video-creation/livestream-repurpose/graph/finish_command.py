"""finish_command.py: the `finish` subcommand of run.py (cut from run.py, order D3-1): Lane 2 Phases 5C and 6, from Mike's
2nd review of the tightened clips to the builders' start.

run.py's header says how to call it. What it checks, it checks before the graph starts, and it writes nothing but a
sandbox's assets folder.
"""
from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any, NoReturn

from clips_to_finish import clips_to_finish
from intake_graph import REPO_ROOT, SCRIPTS
from plan_file import plan_path, read_plan
from refusal import refuse, required_batch
from scoped_directives import require_scoped_directives
from segment_run import run_to_exit
from segment_start import SegmentStart, stub_start, thread_of_today
from segment_types import SegmentReport
from shorts_folder import shorts_folder
from shorts_graph import FinishState, build_finish_graph
from shorts_types import FinishExpected

Clip = dict[str, Any]                               # one clip's row in progress.json
Measures = Mapping[str, Mapping[str, Any]]          # slug -> what finish_batch.py measured of its clip


def main_finish(report: SegmentReport) -> NoReturn:
    """`report`: report_finish, as run.py wraps it."""
    sys.path.insert(0, str(SCRIPTS))
    from finish_batch import (  # noqa: E402  (one source of truth)
        load_progress, resolve_spine, validate_filler_plan, dur as clip_dur,
    )

    args = _options().parse_args()
    start = (_stub_start(args.stub, args.thread) if args.stub
             else _real_start(args, load_progress=load_progress, resolve_spine=resolve_spine, clip_dur=clip_dur,
                              validate=validate_filler_plan))
    run_to_exit(start, lane=4, build_graph=build_finish_graph, report=report, resume=args.resume)


def _options() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="run.py finish",
                                 description="Run the Lane 2 FINISH segment (Phase 5C fillers "
                                             "+ Phase 6 caption source + render-assets) "
                                             "through LangGraph. Run ONLY after Mike's 2nd "
                                             "review — the invocation IS his approval record.")
    ap.add_argument("--batch")
    ap.add_argument("--plan", default=None,
                    help="filler-plan.json (default shorts/<batch>/filler-plan.json; "
                         "absent = no approved 5C spans = all passthrough)")
    ap.add_argument("--out-base", default=None)
    ap.add_argument("--model", default="medium")
    ap.add_argument("--title", default=None)
    ap.add_argument("--subtitle", default=None)
    ap.add_argument("--force", action="store_true",
                    help="let finalize reset progress entries already past this stage")
    ap.add_argument("--thread", default=None)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--stub", choices=["ok", "fail"], default="")
    ap.add_argument("--test-sandbox", default="")
    return ap


# ── what the graph starts with ──────────────────────────────────────────────────────────────────────────────────────
def _stub_start(stub: str, thread: str | None) -> SegmentStart:
    state: FinishState = {
        "batch": "stub-batch", "plan_path": "", "out_base": "stub-out",
        "assets_root": "", "model": "medium", "title": None, "subtitle": None,
        "force": False, "test_sandbox": "", "stub": stub,
        "expected": [{"n": 1, "slug": "stub-clip", "base_s": 42.0,
                      "removed_s": 1.2, "n_spans": 2},
                     {"n": 2, "slug": "stub-clip-b", "base_s": 21.0,
                      "removed_s": 0.0, "n_spans": 0}],
        "status": "running",
    }
    return stub_start("finish", stub, state, thread)


def _real_start(args: argparse.Namespace, *, load_progress: Callable[[Path], dict[str, Any]],
                resolve_spine: Callable[[Path, Clip], Path], clip_dur: Callable[[Path], float | None],
                validate: Callable[[Any, list[Clip], dict[str, float]], Measures]) -> SegmentStart:
    """From every option but --stub and --resume, or a refusal. The four functions are finish_batch.py's: each but
    `clip_dur` prints its own refusal."""
    batch = required_batch(args.batch)
    sandbox: str = args.test_sandbox
    out_base = shorts_folder(batch, sandbox=sandbox, given=args.out_base, repo=REPO_ROOT)
    assets_root = os.path.join(os.path.abspath(sandbox), "assets") if sandbox else ""
    if sandbox:
        os.makedirs(assets_root, exist_ok=True)
        _require_scratch_batch(out_base)

    clips = clips_to_finish(load_progress(Path(out_base)).get("clips", []), force=args.force)
    filler_plan_path, filler_plan = _filler_plan(args.plan, out_base)
    require_scoped_directives(os.path.join(out_base, "clip-plan.json"), REPO_ROOT)

    # fail fast with the script's own validator (one source of truth)
    spine_durs = _spine_durations(clips, lambda clip: clip_dur(resolve_spine(Path(out_base), clip)))
    expected = _expected(clips, validate(filler_plan, clips, spine_durs))
    state: FinishState = {
        "batch": batch, "plan_path": filler_plan_path, "out_base": out_base,
        "assets_root": assets_root, "model": args.model,
        "title": args.title, "subtitle": args.subtitle, "force": args.force,
        "test_sandbox": sandbox, "stub": "",
        "expected": expected, "status": "running",
    }
    # publish-shorts globs the render dir, so the ready set is what keeps a
    # held-back render (BLOCKED / superseded / mid-rebuild) out of the queue.
    only_slugs = ",".join(e["slug"] for e in expected)
    n_span = sum(1 for e in expected if e["n_spans"])
    banner = (f"Finish graph | {batch} | {len(expected)} clips | "
              f"{n_span} with 5C spans | whisper {args.model}"
              + (f" | TEST SANDBOX {sandbox}" if sandbox else ""))
    return SegmentStart(state={**state, "only_slugs": only_slugs},      # FinishState has no such key
                        thread=args.thread or thread_of_today("finish", batch), banner=banner, batch=batch,
                        requested=batch)


def _require_scratch_batch(out_base: str) -> None:
    if not os.path.isdir(out_base):
        refuse(f"sandbox batch folder not found: {out_base} (stage a scratch batch "
               "with progress.json + tightened spines first)")


def _filler_plan(given: str | None, out_base: str) -> tuple[str, Any]:
    """Its path and what it holds. `given`: --plan."""
    path = plan_path(given, out_base, "filler-plan.json")
    if not os.path.isfile(path):
        return "", None     # optional handoff artifact: absent = all passthrough
    return path, read_plan(path, "filler-plan.json")


def _spine_durations(clips: list[Clip], spine_dur: Callable[[Clip], float | None]) -> dict[str, float]:
    """slug -> the length of its tightened spine. `spine_dur` measures a clip's; None: it can't."""
    spine_durs: dict[str, float] = {}
    for c in clips:
        d = spine_dur(c)
        if d is None:
            refuse(f"{c['slug']}: cannot probe the tightened spine")
        spine_durs[c["slug"]] = d
    return spine_durs


def _expected(clips: list[Clip], measures: Measures) -> list[FinishExpected]:
    """The clips the graph checks the finished files against."""
    return [{"n": c.get("n"), "slug": c["slug"],
             "base_s": round(measures[c["slug"]]["base_s"], 3),
             "removed_s": round(measures[c["slug"]]["removed_s"], 3),
             "n_spans": len(measures[c["slug"]]["spans"])}
            for c in clips]


# ── how it ended ────────────────────────────────────────────────────────────────────────────────────────────────────
def report_finish(final: Mapping[str, Any]) -> int:
    status = final.get("status", "?")
    print(f"GRAPH {status.upper()}")
    if status != "done":
        print(f"  {final.get('error', 'no error detail')}")
        return 1
    s = final["finish"]
    if s.get("sandbox"):
        print("  ** TEST SANDBOX RUN — nothing was written to production paths **")
    if s.get("stub"):
        print(f"  batch: {s.get('batch')} (stub) · {s.get('clips')} clips")
        return 0
    print(f"  batch: {s['batch']} · {s['clips']} clips finished "
          f"({s.get('filler_cuts', 0)} with 5C cuts) · {s.get('total_s') or '?'}s total")
    for slug, d in (s.get("clip_durations") or {}).items():
        w = (s.get("words") or {}).get(slug, "?")
        print(f"    - {slug}: {d:.1f}s · {w} words")
    print(f"  dashboard: {s.get('dashboard')} · progress at the ready-for-build gate")
    print("  next: remotion-builder (7) per clip — builder b-roll runs the canonical "
          "gen_batch.py (the chatgpt-image plugin in claude-toolkit); "
          "then `run.py publish` THE MOMENT every builder reports 7-built PASS (staging "
          "IS Mike's review handoff — he reviews from the queue; only POSTING is his gate).")
    return 0
