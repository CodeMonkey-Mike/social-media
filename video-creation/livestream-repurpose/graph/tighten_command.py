"""tighten_command.py: the `tighten` subcommand of run.py (cut from run.py, order D3-1): Lane 2 Phase 5 and the 5B
desilence, from the tighten-strategists' tighten-plan.json to Mike's 2nd review.

run.py's header says how to call it. What it checks, it checks before the graph starts, and it writes nothing but a
sandbox's folder.
"""
from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any, NoReturn

from intake_graph import REPO_ROOT, SCRIPTS
from plan_file import plan_path, read_plan
from refusal import refuse, require_file, required_batch
from segment_run import run_to_exit
from segment_start import SegmentStart, stub_start, thread_of_today
from segment_types import SegmentReport
from shorts_folder import shorts_folder
from shorts_graph import TightenState, build_tighten_graph
from shorts_types import TightenExpected
from vertical_master import find_master, master_size

Words = list[tuple[float, float]]                   # each spoken word's start and end
Measures = Mapping[str, Mapping[str, Any]]          # slug -> what tighten_clips.py measured of its clip


def main_tighten(report: SegmentReport) -> NoReturn:
    """`report`: report_tighten, as run.py wraps it."""
    sys.path.insert(0, str(SCRIPTS))
    from tighten_clips import (  # noqa: E402  (one source of truth)
        dur as clip_dur, load_words, validate_tighten_plan,
    )

    args = _options().parse_args()
    start = (_stub_start(args.stub, args.thread) if args.stub
             else _real_start(args, load_words=load_words, clip_dur=clip_dur, validate=validate_tighten_plan))
    run_to_exit(start, lane=3, build_graph=build_tighten_graph, report=report, resume=args.resume)


def _options() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="run.py tighten",
                                 description="Run the Lane 2 TIGHTEN segment (Phase 5 exec "
                                             "+ 5B desilence) through LangGraph.")
    ap.add_argument("--batch")
    ap.add_argument("--min-sil", type=float, default=None,
                    help="5B min-silence seconds. Omit for the CANONICAL shorts default "
                         "0.25 (the 250 ms in video-creation/SKILL.md §5B). Any other "
                         "value is a per-batch DEVIATION that must be Mike's call "
                         "(tutorial ran 0.95 once, for a captions-only batch)")
    ap.add_argument("--plan", default=None, help="tighten-plan.json")
    ap.add_argument("--clip-plan", default=None)
    ap.add_argument("--master", default=None)
    ap.add_argument("--transcript", default=None)
    ap.add_argument("--out-base", default=None)
    ap.add_argument("--title", default=None)
    ap.add_argument("--subtitle", default=None)
    ap.add_argument("--force", action="store_true",
                    help="let finalize reset progress entries already past 5B")
    ap.add_argument("--thread", default=None)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--stub", choices=["ok", "fail"], default="")
    ap.add_argument("--test-sandbox", default="")
    return ap


# ── what the graph starts with ──────────────────────────────────────────────────────────────────────────────────────
def _stub_start(stub: str, thread: str | None) -> SegmentStart:
    state: TightenState = {
        "batch": "stub-batch", "plan_path": "stub-tighten-plan.json",
        "clip_plan_path": "stub-clip-plan.json", "master": "stub.mp4",
        "transcript": "stub-words.json", "out_base": "stub-out",
        "min_sil": 0.25, "title": None, "subtitle": None, "force": False,
        "test_sandbox": "", "stub": stub,
        "expected": [{"n": 1, "slug": "stub-clip", "tight_s": 42.0,
                      "kept_voiced_s": 30.0},
                     {"n": 2, "slug": "stub-clip-b", "tight_s": 21.0,
                      "kept_voiced_s": 15.0}],
        "master_geometry": "1080x1920", "status": "running",
    }
    return stub_start("tighten", stub, state, thread)


def _real_start(args: argparse.Namespace, *, load_words: Callable[[str], Words], clip_dur: Callable[[str], float],
                validate: Callable[[Any, Any, float, Words], Measures]) -> SegmentStart:
    """From every option but --stub and --resume, or a refusal. The three functions are tighten_clips.py's: `validate`
    prints its own refusal."""
    batch = required_batch(args.batch)
    min_sil = _min_silence(args.min_sil)
    sandbox: str = args.test_sandbox
    out_base = shorts_folder(batch, sandbox=sandbox, given=args.out_base, repo=REPO_ROOT)
    if sandbox:
        os.makedirs(out_base, exist_ok=True)

    tighten_plan_path = plan_path(args.plan, out_base, "tighten-plan.json")
    clip_plan_path = plan_path(args.clip_plan, out_base, "clip-plan.json")
    require_file(tighten_plan_path, f"tighten-plan.json not found: {tighten_plan_path}\n"
                 "The tighten-strategists' plan must land on disk BEFORE the tighten "
                 "segment runs (the agent-handoff gate: the plan IS the gate artifact).")
    require_file(clip_plan_path, f"clip-plan.json not found: {clip_plan_path}")
    tighten_plan = read_plan(tighten_plan_path, "plan file")
    clip_plan = read_plan(clip_plan_path, "plan file")
    master = find_master(args.master, lambda: clip_plan.get("source_vertical"), REPO_ROOT)
    transcript = _transcript_of(master, args.transcript, REPO_ROOT)

    # fail fast, same checks + measures the tightener runs (one source of truth)
    words = load_words(transcript)
    if not words:
        refuse(f"transcript has no word timestamps: {transcript}")
    measures = validate(tighten_plan, clip_plan, clip_dur(master), words)
    size = master_size(master, in_sandbox=bool(sandbox))
    expected = _expected(tighten_plan["clips"], measures)
    state: TightenState = {
        "batch": batch, "plan_path": tighten_plan_path, "clip_plan_path": clip_plan_path,
        "master": master, "transcript": transcript, "out_base": out_base,
        "min_sil": min_sil, "title": args.title, "subtitle": args.subtitle,
        "force": args.force, "test_sandbox": sandbox, "stub": "",
        "expected": expected, "master_geometry": size,
        "status": "running",
    }
    banner = (f"Tighten graph | {batch} | {len(expected)} clips | "
              f"min-sil {min_sil}s | master {size}"
              + (f" | TEST SANDBOX {sandbox}" if sandbox else ""))
    return SegmentStart(state=state, thread=args.thread or thread_of_today("tighten", batch), banner=banner, batch=batch,
                        requested=batch)


def _min_silence(given: float | None) -> float:
    """The 5B min-silence in seconds. `given`: --min-sil."""
    # The canonical shorts 5B default is IN CODE, not prose (Mike, 2026-08-11,
    # after a session anchored on the tutorial batch's one-off 0.95 instead of
    # the documented 250 ms and shipped under-cut clips): video-creation/
    # SKILL.md §Phase 5B — "min-silence 250 ms (default; it's the one knob)".
    # Omitting --min-sil uses it; passing any other value is a per-batch
    # DEVIATION that must be Mike's call, and the banner below is its record.
    if given is None:
        print("min-sil not given -> canonical shorts 5B default 0.25s (250 ms, "
              "video-creation/SKILL.md §Phase 5B). Pass --min-sil to deviate.")
        return 0.25
    if abs(given - 0.25) > 1e-9:
        print(f"min-sil DEVIATION: {given}s (canonical shorts default is "
              "0.25s). A deviation is Mike's explicit per-batch call; this "
              "banner is its record (e.g. tutorial ran 0.95 for a captions-only "
              "batch, 2026-08-09).")
    if not (0.15 <= given <= 2.0):
        refuse(f"--min-sil {given}s is outside the sane 0.15-2.0s range.")
    return given


def _transcript_of(master: str, given: str | None, repo: Path) -> str:
    """The words JSON whisper made of the master. `given`: --transcript, from the current folder."""
    stem = Path(master).stem
    transcript = os.path.abspath(given) if given else str(
        repo / "video-creation" / "livestream-repurpose" / "transcripts"
        / stem / f"{stem}.json")
    require_file(transcript, f"whisper transcript not found: {transcript}")
    return transcript


def _expected(clips: list[dict[str, Any]], measures: Measures) -> list[TightenExpected]:
    """The clips the graph checks the tightened files against, from the plan's."""
    return [{"n": t["n"], "slug": t["id"],
             "tight_s": round(measures[t["id"]]["tight_s"], 3),
             "kept_voiced_s": round(measures[t["id"]]["kept_voiced_s"], 3)}
            for t in clips]


# ── how it ended ────────────────────────────────────────────────────────────────────────────────────────────────────
def report_tighten(final: Mapping[str, Any]) -> int:
    status = final.get("status", "?")
    print(f"GRAPH {status.upper()}")
    if status != "done":
        print(f"  {final.get('error', 'no error detail')}")
        return 1
    s = final["tighten"]
    if s.get("sandbox"):
        print("  ** TEST SANDBOX RUN — nothing was written to production paths **")
    if s.get("stub"):
        print(f"  batch: {s.get('batch')} (stub) · {s.get('clips')} clips")
        return 0
    print(f"  batch: {s['batch']} · {s['clips']} clips tightened+desilenced "
          f"(min-sil {s.get('min_sil')}s) · {s.get('total_s') or '?'}s total")
    for slug, d in (s.get("clip_durations") or {}).items():
        print(f"    - {slug}: {d:.1f}s")
    print(f"  dashboard: {s.get('dashboard')} · progress at the 2nd-review gate")
    print("  next: Mike's 2nd review of the tightened clips on the dashboard; then "
          "5C (optional) -> captions (6) -> remotion-builder (7) -> publish (8).")
    return 0
