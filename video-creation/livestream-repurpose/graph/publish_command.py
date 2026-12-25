"""publish_command.py: the `publish` subcommand of run.py (cut from run.py, order D3-1): Lane 2 Phase 8, from the built
shorts to Mike's posting queue.

run.py's header says how to call it. What it checks, it checks before the graph starts, and it writes nothing but a
sandbox's folder and queue: the graph does the staging.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
from collections.abc import Mapping
from datetime import date
from pathlib import Path
from types import ModuleType
from typing import Any, NoReturn

from clips_to_publish import clips_to_publish
from intake_graph import REPO_ROOT
from plan_file import plan_path
from publish_date import require_first_date
from publish_places import places_in_repo, places_in_sandbox
from refusal import refuse, require_file, required_batch
from segment_run import run_to_exit
from segment_start import SegmentStart, stub_start
from segment_types import SegmentReport
from shorts_folder import shorts_folder
from shorts_graph import PublishState, build_publish_graph
from shorts_to_stage import shorts_to_stage
sys.path.append(str(REPO_ROOT / "scripts"))
from sibling_repos import remotion_dir  # noqa: E402  the Remotion repo (renders in its out/)


def main_publish(report: SegmentReport) -> NoReturn:
    """`report`: report_publish, as run.py wraps it."""
    publish_shorts = _load(REPO_ROOT / "scripts" / "publish-shorts.py")   # one source of truth: its own validators

    args = _options().parse_args()
    start = (_stub_start(args.stub, args.date, args.thread) if args.stub
             else _real_start(args, publish_shorts))
    run_to_exit(start, lane=5, build_graph=build_publish_graph, report=report, resume=args.resume)


def _load(script: Path) -> ModuleType:
    """publish-shorts.py, by its path: no `import` can name a file with a hyphen."""
    spec = importlib.util.spec_from_file_location("publish_shorts", str(script))
    assert spec is not None          # a .py path always gives a spec ...
    assert spec.loader is not None   # ... with a source loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _options() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="run.py publish",
                                 description="Run the Lane 2 PUBLISH segment (Phase 8 exec) "
                                             "through LangGraph. Run AS SOON AS every clip "
                                             "is 7-built with a PASS gate — staging IS "
                                             "Mike's review handoff (2026-08-07); an "
                                             "authorization note gates POSTING only. The "
                                             "judgment fields land in publish-meta.json "
                                             "BEFORE the run. Stages the queue only — "
                                             "POSTING stays Mike-gated.")
    ap.add_argument("--batch")
    ap.add_argument("--date", default=str(date.today()),
                    help="publish date — MUST match the batch's first publish run "
                         "(a different date re-queues everything under new ids)")
    ap.add_argument("--meta", default=None,
                    help="publish-meta.json (default shorts/<batch>/publish-meta.json)")
    ap.add_argument("--id-prefix", default=None)
    ap.add_argument("--out-root", default=None)
    ap.add_argument("--dest-root", default=None)
    ap.add_argument("--shorts-json", default=None)
    ap.add_argument("--progress-json", default=None)
    ap.add_argument("--thread", default=None)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--stub", choices=["ok", "fail"], default="")
    ap.add_argument("--test-sandbox", default="")
    return ap


# ── what the graph starts with ──────────────────────────────────────────────────────────────────────────────────────
def _stub_start(stub: str, run_date: str, thread: str | None) -> SegmentStart:
    state: PublishState = {
        "batch": "stub-batch", "run_date": run_date, "meta_path": "stub-meta.json",
        "out_root": "stub-out", "dest_root": "stub-dest",
        "shorts_json": "stub-shorts.json", "progress_path": "stub-progress.json",
        "id_prefix": "", "test_sandbox": "", "stub": stub,
        "expected": [{"n": 1, "slug": "stub-clip", "id": "sb-20260101-stub-clip",
                      "render": "stub-out/stub-batch/1-stub-clip.mp4",
                      "staged_name": "1-stub-clip.mp4"}],
        "status": "running",
    }
    return stub_start("publish", stub, state, thread)


def _real_start(args: argparse.Namespace, publish_shorts: ModuleType) -> SegmentStart:
    """From every option but --stub and --resume, or a refusal. `publish_shorts`: the script, whose load_meta refuses in
    words of its own."""
    batch = required_batch(args.batch)
    run_date: str = args.date
    sandbox: str = args.test_sandbox
    folder = shorts_folder(batch, sandbox=sandbox, given=None, repo=REPO_ROOT)
    usual = (places_in_sandbox(sandbox, folder) if sandbox else
             # asked for only when there is no --out-root: it can raise
             places_in_repo(REPO_ROOT, folder, args.out_root or str(remotion_dir() / "out")))
    places = usual.unless_given(out_root=args.out_root, dest_root=args.dest_root, shorts_json=args.shorts_json,
                                progress_json=args.progress_json)
    if sandbox:
        _make_sandbox(places.dest_root, places.shorts_json)

    meta_path = plan_path(args.meta, folder, "publish-meta.json")
    require_file(meta_path, f"publish-meta.json not found: {meta_path}\n"
                 "The judgment fields (hook/caption/tags/title) must land on disk BEFORE "
                 "the publish segment runs (the handoff contract).")
    meta = publish_shorts.load_meta(Path(meta_path))   # its own hard validation
    clips = _clips_of(places.progress_json)
    ready = clips_to_publish(clips, run_date)
    require_first_date(batch, run_date, places.dest_root)

    prefix = args.id_prefix or publish_shorts.derive_prefix(batch)
    date_compact = run_date.replace("-", "")
    expected = shorts_to_stage(ready, renders=os.path.join(places.out_root, batch), id_start=f"{prefix}-{date_compact}",
                               described=meta, number=publish_shorts.NUM_PREFIX)
    state: PublishState = {
        "batch": batch, "run_date": run_date, "meta_path": meta_path,
        "out_root": places.out_root, "dest_root": places.dest_root, "shorts_json": places.shorts_json,
        "progress_path": places.progress_json, "id_prefix": args.id_prefix or "",
        "test_sandbox": sandbox, "stub": "",
        "expected": expected, "status": "running",
        # publish-shorts globs the render dir, so the ready set is what keeps a
        # held-back render (BLOCKED / superseded / mid-rebuild) out of the queue.
        "only_slugs": ",".join(e["slug"] for e in expected),
    }
    banner = (f"Publish graph | {batch} | {len(expected)} of "
              f"{len(clips)} clips | date {run_date}"
              + (f" | TEST SANDBOX {sandbox}" if sandbox else ""))
    return SegmentStart(state=state, thread=args.thread or f"publish-{batch}-{date_compact}", banner=banner, batch=batch,
                        requested=batch)


def _make_sandbox(dest_root: str, shorts_json: str) -> None:
    """The folder for the staged shorts and an empty queue: what is there already stays."""
    os.makedirs(dest_root, exist_ok=True)
    if not os.path.isfile(shorts_json):
        with open(shorts_json, "w", encoding="utf-8") as f:
            # plain hyphen: this file goes through the persona-lint gate
            json.dump({"$note": "TEST SANDBOX shorts.json - not production",
                       "shorts": []}, f, indent=2)


def _clips_of(progress_path: str) -> list[dict[str, Any]]:
    """progress.json's clips: one at least."""
    prog = _read_progress(progress_path)
    if not isinstance(prog, dict) or not prog.get("clips"):
        refuse(f"progress.json missing/empty: {progress_path}")
    return prog["clips"]


def _read_progress(path: str) -> Any:
    """Parsed JSON of any shape. None: there is no such file."""
    if not os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        refuse(f"progress.json unparseable: {e}")


# ── how it ended ────────────────────────────────────────────────────────────────────────────────────────────────────
def report_publish(final: Mapping[str, Any]) -> int:
    status = final.get("status", "?")
    print(f"GRAPH {status.upper()}")
    if status != "done":
        print(f"  {final.get('error', 'no error detail')}")
        return 1
    s = final["publish"]
    if s.get("sandbox"):
        print("  ** TEST SANDBOX RUN — nothing was written to production paths **")
    if s.get("stub"):
        print(f"  batch: {s.get('batch')} (stub) · {s.get('added')} added")
        return 0
    print(f"  batch: {s['batch']} · date {s.get('date')} · {s.get('clips')} clips · "
          f"{s.get('added')} added / {s.get('skipped')} already present")
    print(f"  dest:  {s.get('dest_dir')} · queue total {s.get('queue_total')} · "
          f"lint {s.get('lint')}")
    print("  All staged copies md5-verified against their CURRENT renders; entries "
          "complete; all 7 platforms pending.")
    print("  next: Mike reviews on the :8766 dashboard. POSTING stays his — sequential, "
          "one poster at a time, never parallel.")
    return 0
