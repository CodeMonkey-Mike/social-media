# run.py — CLI runner for the livestream-repurpose graphs.
#
#   INTAKE (Wave 1, the default when no segment word is given):
#   python video-creation/livestream-repurpose/graph/run.py \
#       --source "video-creation/livestream-repurpose/media/<folder>/<recording>.mkv" \
#       --min-sil 0.5
#
#   CUT (Wave 2 — Lane 2 Phase 4 exec, AFTER the clip-strategist's clip-plan.json
#   lands in shorts/<batch>/; ends at Mike's Phase 4b dashboard review):
#   python video-creation/livestream-repurpose/graph/run.py cut --batch <batch>
#       [--plan PATH] [--master PATH] [--thread ID] [--resume]
#       [--stub ok|fail] [--test-sandbox DIR] [--no-register] [--force]
#
#   TIGHTEN (Wave 3 — Lane 2 Phase 5 exec + 5B desilence, AFTER Mike's 4b
#   verdicts are applied to clip-plan.json AND the tighten-strategists'
#   tighten-plan.json lands; ends at Mike's 2nd review of the tightened clips.
#   --min-sil here is the 5B knob = Mike's per-batch call, e.g. 0.25 / 0.45):
#   python video-creation/livestream-repurpose/graph/run.py tighten --batch <batch>
#       --min-sil 0.25 [--plan PATH] [--clip-plan PATH] [--master PATH]
#       [--transcript PATH] [--title TEXT] [--subtitle TEXT] [--thread ID]
#       [--resume] [--stub ok|fail] [--test-sandbox DIR] [--force]
#
#   FINISH (Wave 4 — Phase 5C fillers + Phase 6 caption source + render-assets,
#   AFTER Mike's 2nd review; the invocation IS his approval record. 5C spans are
#   judgment: adjudicated into shorts/<batch>/filler-plan.json BEFORE the run,
#   or no plan file = all passthrough. Ends at the builder frontier — Phase 7
#   stays with the remotion-builder agents):
#   python video-creation/livestream-repurpose/graph/run.py finish --batch <batch>
#       [--plan PATH] [--model medium] [--title TEXT] [--subtitle TEXT]
#       [--thread ID] [--resume] [--stub ok|fail] [--test-sandbox DIR] [--force]
#
#   PUBLISH (Wave 5 — Phase 8 exec. Runs AS SOON AS every clip is 7-built with a
#   PASS gate — STAGING IS MIKE'S REVIEW HANDOFF (2026-08-07, batch eliza: "if
#   you completed the shorts, they should be in the queue, ready for my
#   review"); an authorization note gates POSTING only, never staging. The
#   graph's own `frontier`/`verify_frontier` entry nodes re-check that frontier from
#   disk (added 2026-08-12). hook/caption/tags/title land in
#   shorts/<batch>/publish-meta.json BEFORE the run. Stages the queue +
#   md5-verifies + persona-lints; POSTING stays Mike-gated and sequential):
#   python video-creation/livestream-repurpose/graph/run.py publish --batch <batch>
#       [--date YYYY-MM-DD] [--meta PATH] [--id-prefix XX] [--thread ID]
#       [--resume] [--stub ok|fail] [--test-sandbox DIR]
#
#   REPURPOSE (Wave 6 — Lane 3 text/image exec, AFTER the drafting judgment lands
#   in repurpose/output/<batch>-lane3-plan.json: topics, fact-checked copy, image
#   prompts. Generates the images via the ported Python browser stack
#   (gen_images.py + chat_pool/chat_delete, the chatgpt-image plugin in claude-toolkit),
#   appends the queue entries, persona-lints, flips batches.json
#   pipelines.repurpose=done. Mike reviews the pending entries on :8766):
#   python video-creation/livestream-repurpose/graph/run.py repurpose --batch <batch>
#       [--plan PATH] [--thread ID] [--resume] [--stub ok|fail]
#       [--test-sandbox DIR] [--fake-gen (sandbox only)]
#
#   POST (posting tail, 2026-08-11 — ONE pending entry to ONE platform per
#   invocation; the invocation IS Mike's decision to post. SEQUENTIAL ONLY, one
#   attempt: on failure READ THE LOG, never relaunch — the post may have landed.
#   --kind longform = rumble | bitchute | facebook off longs.json; --kind short =
#   blessed shorts posters off shorts.json (bitchute so far). Python
#   uploaders; the JS twins were deleted 2026-11-22):
#   python video-creation/livestream-repurpose/graph/run.py post
#       --platform rumble|bitchute|facebook [--kind longform|short] [--thread ID]
#       [--resume] [--stub ok|fail]
#
# Wave 1 of the livestream migration (ORCHESTRATOR-PLAN.md §"Livestream migration"):
# ONE invocation runs Phase 1 (LOW BPS) + Lane 1 (longform desilence/stage/queue) +
# Phase 1B (verticalize) + Phase 2 (transcribe + glossary + derivatives), then ENDS.
# Phase 3+ (clip-strategist, Lane 3, Mike's gates) continues in the Claude session
# off the same on-disk artifacts, exactly as before — the graph's END is a frontier.
#
# The human decisions travel IN the invocation (no interrupts, same contract as the
# LinkedIn lanes):
#   --min-sil N       the desilencer's one knob for the Lane 1 longform cut.
#                     Omit for the CANONICAL longform default 0.5s (announced
#                     loudly; any other value prints a DEVIATION banner — a
#                     per-batch call is never the new default, 2026-08-11).
#   longform-meta.json  {title, description, tags[], batch?, source?} — the
#                     judgment fields for the longs.json entry, authored BEFORE the
#                     run (default location: next to the recording; --meta to point
#                     elsewhere). Validated up front so a bad meta file fails in
#                     seconds, not after a 20-minute encode.
#
# Flags:
#   --source PATH        the raw recording inside its named media folder (required
#                        for real runs; the folder name becomes the artifact name)
#   --min-sil N          Lane 1 min-silence seconds (omit = canonical 0.5 default,
#                        printed loudly; any other value prints a DEVIATION banner)
#   --meta PATH          longform-meta.json (default: <media folder>/longform-meta.json)
#   --skip-longform      run everything except Lane 1 (a per-run Mike override)
#   --cpu-verticalize    use the documented CPU-filter fallback for Step 1B
#   --thread ID          checkpoint thread id (default intake-<slug>-<YYYYMMDD>)
#   --resume             continue THIS thread from its last checkpoint (use after a
#                        crash/kill: completed nodes skip, the interrupted node
#                        re-runs whole; every node is redo-safe)
#   --stub ok|fail       structural test: no ffmpeg, no whisper, no writes
#   --test-sandbox DIR   redirect the production write targets (longform staged
#                        root, longs.json, transcripts dir) into DIR — a full real
#                        run against scratch. Loudly bannered; never use for a
#                        real stream.
#
# Exit codes: 0 = done · 1 = failed. No restriction concept in this pipeline; the
# halt route is for failures only. One attempt per run — on failure READ THE
# OUTPUT, diagnose, then re-run (with --resume if the failure was environmental).

import argparse
import io
import json
import os
import re
import shutil
import sqlite3
import sys
import time
from datetime import date, datetime
from pathlib import Path
from typing import Any, Mapping

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if isinstance(sys.stderr, io.TextIOWrapper):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from intake_graph import (  # noqa: E402
    CHECKPOINT_DB, DATA, LONGS_FILE, STAGED_ROOT, TRANSCRIPTS,
    ffprobe_geometry, build_intake_graph, finish_progress, record_run,
    set_current_batch,
)
from segment_types import ExpectedImage, SegmentReport
from shorts_types import FinishExpected
from shorts_graph import (  # noqa: E402
    build_cut_graph, build_finish_graph, build_publish_graph, build_tighten_graph,
)
from repurpose_graph import RepurposeState, build_repurpose_graph  # noqa: E402
from batch_graph import (  # noqa: E402  (the batch orchestrator, 2026-09-10)
    GATE_EXIT_CODE, BatchState, build_batch_graph, build_lane3_graph, lanes_status,
    print_lanes_footer, reg_entry as batch_reg_entry, reg_write as batch_reg_write,
)
from langgraph.types import Command  # noqa: E402

from langgraph.checkpoint.sqlite import SqliteSaver  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.append(str(REPO_ROOT / "scripts"))
from sibling_repos import remotion_dir  # noqa: E402  the Remotion repo (renders in its out/)
LSR_SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills" / "run-queue"))
import run_queue as RQ  # noqa: E402  (the machine-wide run queue + supervisor, 2026-10-27)
# the batch segments the supervisor may re-drive once on a failure (render/build work; never register, launch_lane3,
# the gates, lane2_publish or verify_batch)
RETRY_BATCH = {"intake", "lane2_select", "lane2_cut", "lane2_tighten_plan", "lane2_tighten", "lane2_finish", "lane2_build"}


def _gate_of(final: Mapping[str, Any]) -> str:
    """The HITL gate a batch run stopped at ('4b' / '2nd'), for the desktop notification."""
    intr = final.get("__interrupt__") or []
    v = intr[0].value if intr and hasattr(intr[0], "value") else {}
    return (v or {}).get("gate", "next") if isinstance(v, dict) else "next"

def _at_gate(final: Mapping[str, Any]) -> bool:
    return bool(final.get("__interrupt__"))

VIDEO_EXTS = {".mp4", ".mkv", ".mov"}
MIN_FREE_GB = 5   # LOW BPS + vertical + staged longform for a 1-2h stream, with margin


def slugify(stem: str) -> str:
    s = re.sub(r"[^a-z0-9-]", "", stem.lower().replace(" ", "-"))
    return re.sub(r"-{2,}", "-", s).strip("-")


def validate_meta(path: str):
    """Fail fast on the judgment file — BEFORE any encoding starts."""
    if not os.path.isfile(path):
        print(f"longform-meta.json not found: {path}\n"
              "Author it first (title / description / tags for the longs.json entry), "
              "or pass --skip-longform.", file=sys.stderr)
        sys.exit(1)
    try:
        with open(path, encoding="utf-8") as f:
            meta = json.load(f)
    except Exception as e:
        print(f"longform-meta.json is not valid JSON: {e}", file=sys.stderr)
        sys.exit(1)
    missing = [k for k in ("title", "description", "tags") if not meta.get(k)]
    if missing:
        print(f"longform-meta.json missing field(s): {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)
    if "—" in json.dumps(meta, ensure_ascii=False):
        print("EM DASH in longform-meta.json — persona hard rule; fix it before running.",
              file=sys.stderr)
        sys.exit(1)
    # day-relative words are false by post time (the long posts days after the stream):
    # persona avoid_in_drafts, Mike 2026-09-11. Same gate as queue_writer.DAY_WORDS.
    import re as _re
    _dw = _re.compile(r"\b(today|tonight|yesterday|tomorrow|this (morning|afternoon|evening)|last night)\b", _re.I)
    hit = _dw.search(str(meta.get("title", "")) + " " + str(meta.get("description", "")))
    if hit:
        print(f"day-relative word {hit.group(0)!r} in longform-meta.json title/description; "
              "write 'this week' or the date (persona hard rule, 2026-09-11).", file=sys.stderr)
        sys.exit(1)


def report_intake(final: Mapping[str, Any]) -> int:
    status = final.get("status", "?")
    print(f"GRAPH {status.upper()}")
    if status != "done":
        print(f"  {final.get('error', 'no error detail')}")
        return 1
    s = final["intake"]
    if s.get("sandbox"):
        print("  ** TEST SANDBOX RUN — nothing was written to production paths **")
    print(f"  master: {s['master_duration_s']:.1f}s at {s.get('master_mbps') or '?'} Mbps"
          if s.get("master_duration_s") else "  master: (stub)")
    lf = s.get("longform")
    if lf == "skipped":
        print("  longform: skipped (--skip-longform)")
    elif isinstance(lf, dict):
        already = " (already queued — resume no-op)" if lf.get("already_present") else ""
        thumb = "thumb staged" if lf.get("thumb_staged") else "NO THUMB (null in queue)"
        print(f"  longform: {lf.get('duration_s') or '?'}s staged "
              f"(-{lf.get('removed_s') or '?'}s silence) at {lf.get('mbps') or '?'} Mbps · "
              f"{thumb}")
        print(f"  queued:   {lf.get('queued_id')}{already} · longs total {lf.get('queue_total')}")
    v = s.get("vertical") or {}
    print(f"  vertical: {v.get('geometry') or '?'} · {v.get('duration_s') or '?'}s")
    print(f"  transcript: {s.get('words') or 0} words / {s.get('segments') or 0} segments")
    print(f"  glossary: {s.get('glossary') or 'none'}")
    flags = s.get("flags") or []
    if flags:
        print("  ** GLOSSARY FLAGS — adjudicate before Phase 3 (real KRC20 token vs "
              "Kaspa mishear; zcash vs zKAS = ASK MIKE):")
        for fl in flags:
            print(f"     - {fl}")
    else:
        print("  glossary flags: none")
    # LANE FRONTIER footer (Mike, 2026-08-15). Same idiom as the finalized_short_gate's
    # BATCH FRONTIER: state what is UNBLOCKED, do not leave the orchestrator to infer it.
    # WHY: the old one-line "next:" read as an ordered list, and combined with the docs
    # calling Lane 3 "off Lane 2's transcript" it got read as a DEPENDENCY. Lane 3 was
    # serialized behind Lane 2 for no reason and burned wall-clock. The transcript is a
    # SHARED segment-1 artifact; Lane 2 (segments 2-5) and Lane 3 (segment 6) are
    # SIBLINGS off it, touch disjoint files, and use disjoint resources (ffmpeg/GPU vs
    # the pooled ChatGPT browser behind the `chatgpt` stage lock).
    batch = s.get("slug") or "<batch>"   # slug IS the batch id (IntakeState.slug)
    print()
    print("  " + "-" * 68)
    print("  LANE FRONTIER — Lanes 2 and 3 are BOTH unblocked now. RUN THEM IN PARALLEL;")
    print("  neither waits on the other, and Lane 3 never waits on Lane 2 at all.")
    print(f"    Lane 2: clip-strategist off the _chunks_90s file -> shorts/{batch}/clip-plan.json")
    print(f"            then: python video-creation/livestream-repurpose/graph/run.py cut --batch {batch}")
    print(f"    Lane 3: draft off the _plain transcript -> repurpose/output/{batch}-lane3-plan.json")
    print(f"            then: python video-creation/livestream-repurpose/graph/run.py repurpose --batch {batch}")
    print("  Lane 3's ONLY precondition is its plan file. Do not hold it for Lane 2.")
    print("  " + "-" * 68)
    return 0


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


def main_cut():
    sys.path.insert(0, str(LSR_SCRIPTS))
    from cut_topics import validate_plan  # noqa: E402  (one source of truth)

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
    args = ap.parse_args()

    if args.stub:
        init = {
            "batch": "stub-batch", "plan_path": "stub-plan.json", "master": "stub.mp4",
            "out_base": "stub-out", "registry_root": "stub-root",
            "run_date": args.date, "note": None, "no_register": False, "force": False,
            "test_sandbox": "", "stub": args.stub,
            "expected": [{"n": 1, "slug": "stub-clip", "sum_s": 42.0},
                         {"n": 2, "slug": "stub-clip-b", "sum_s": 21.0}],
            "master_geometry": "1080x1920", "status": "running",
        }
        thread = args.thread or f"cut-stub-{datetime.now():%Y%m%d-%H%M%S}"
        banner = f"Cut graph | STUB MODE: {args.stub}"
    else:
        if not args.batch:
            print("--batch is required for a real run.", file=sys.stderr)
            sys.exit(1)
        if args.test_sandbox:
            sandbox = os.path.abspath(args.test_sandbox)
            out_base = os.path.join(sandbox, "shorts", args.batch)
            registry_root = sandbox
            os.makedirs(out_base, exist_ok=True)
            reg_file = os.path.join(registry_root, "batches.json")
            if not os.path.isfile(reg_file):
                with open(reg_file, "w", encoding="utf-8") as f:
                    json.dump({"$note": "TEST SANDBOX batches.json — not production",
                               "batches": []}, f, indent=2)
        else:
            out_base = args.out_base or str(REPO_ROOT / "video-creation" / "shorts" / args.batch)
            registry_root = args.registry_root or str(REPO_ROOT)

        plan_path = os.path.abspath(args.plan) if args.plan else os.path.join(
            out_base, "clip-plan.json")
        if not os.path.isfile(plan_path):
            print(f"clip-plan.json not found: {plan_path}\n"
                  "The clip-strategist's plan must land on disk BEFORE the cut segment "
                  "runs (the agent-handoff gate: the plan IS the gate artifact).", file=sys.stderr)
            sys.exit(1)
        try:
            with open(plan_path, encoding="utf-8") as f:
                plan = json.load(f)
        except Exception as e:
            print(f"clip-plan.json is not valid JSON: {e}", file=sys.stderr)
            sys.exit(1)

        if args.master:
            master = os.path.abspath(args.master)
        else:
            sv = plan.get("source_vertical")
            if not sv:
                print("clip-plan.json has no source_vertical and no --master given.", file=sys.stderr)
                sys.exit(1)
            master = sv if os.path.isabs(sv) else str(REPO_ROOT / sv)
        if not os.path.isfile(master):
            print(f"vertical master not found: {master}", file=sys.stderr)
            sys.exit(1)

        validate_plan(plan, master)          # fail fast, same checks the cutter runs
        geo = ffprobe_geometry(master)
        if geo is None:
            print(f"cannot probe the master: {master}", file=sys.stderr)
            sys.exit(1)
        master_geometry = f"{geo[0]}x{geo[1]}"
        if not args.test_sandbox and master_geometry != "1080x1920":
            print(f"WARNING: master geometry {master_geometry} != 1080x1920 — a real "
                  "batch master should be the verified VERTICAL.", file=sys.stderr)

        expected = [{"n": c["clip_id"], "slug": c["slug"],
                     "sum_s": round(sum(float(s["end"]) - float(s["start"])
                                        for s in c["segments"]), 3)}
                    for c in plan["clips"]]
        init = {
            "batch": args.batch, "plan_path": plan_path, "master": master,
            "out_base": out_base, "registry_root": registry_root,
            "run_date": args.date, "note": args.note,
            "no_register": args.no_register, "force": args.force,
            "test_sandbox": args.test_sandbox, "stub": "",
            "expected": expected, "master_geometry": master_geometry,
            "status": "running",
        }
        thread = args.thread or f"cut-{args.batch}-{date.today():%Y%m%d}"
        set_current_batch(args.batch)
        banner = (f"Cut graph | {args.batch} | {len(expected)} clips | master {master_geometry}"
                  + (f" | TEST SANDBOX {args.test_sandbox}" if args.test_sandbox else ""))

    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(CHECKPOINT_DB), check_same_thread=False)
    app = build_cut_graph(checkpointer=SqliteSaver(conn))

    print(banner)
    print(f"thread: {thread} | checkpoints: {CHECKPOINT_DB.name}"
          + (" | RESUME" if args.resume else ""))
    print("-" * 60)

    started_at, t0 = datetime.now().isoformat(timespec="seconds"), time.monotonic()
    try:
        final = app.invoke(None if args.resume else init,
                           config={"configurable": {"thread_id": thread}})
    except BaseException as e:
        finish_progress("crashed", f"{type(e).__name__}: {e}")
        if args.resume:
            print("\n(--resume needs a thread that already has a checkpoint; run without "
                  "--resume for a fresh batch.)", file=sys.stderr)
        raise
    print("-" * 60)

    record_run(lane=2, thread=thread, final=final, started_at=started_at,
               ended_at=datetime.now().isoformat(timespec="seconds"),
               duration_s=time.monotonic() - t0, stub=args.stub,
               requested=init.get("batch") if not args.stub else "stub")
    finish_progress(final.get("status", "unknown"), final.get("error"))

    sys.exit(report_cut(final))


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


def main_tighten():
    sys.path.insert(0, str(LSR_SCRIPTS))
    from tighten_clips import (  # noqa: E402  (one source of truth)
        dur as clip_dur, load_words, validate_tighten_plan,
    )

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
    args = ap.parse_args()

    if args.stub:
        init = {
            "batch": "stub-batch", "plan_path": "stub-tighten-plan.json",
            "clip_plan_path": "stub-clip-plan.json", "master": "stub.mp4",
            "transcript": "stub-words.json", "out_base": "stub-out",
            "min_sil": 0.25, "title": None, "subtitle": None, "force": False,
            "test_sandbox": "", "stub": args.stub,
            "expected": [{"n": 1, "slug": "stub-clip", "tight_s": 42.0,
                          "kept_voiced_s": 30.0},
                         {"n": 2, "slug": "stub-clip-b", "tight_s": 21.0,
                          "kept_voiced_s": 15.0}],
            "master_geometry": "1080x1920", "status": "running",
        }
        thread = args.thread or f"tighten-stub-{datetime.now():%Y%m%d-%H%M%S}"
        banner = f"Tighten graph | STUB MODE: {args.stub}"
    else:
        if not args.batch:
            print("--batch is required for a real run.", file=sys.stderr)
            sys.exit(1)
        # The canonical shorts 5B default is IN CODE, not prose (Mike, 2026-08-11,
        # after a session anchored on the tutorial batch's one-off 0.95 instead of
        # the documented 250 ms and shipped under-cut clips): video-creation/
        # SKILL.md §Phase 5B — "min-silence 250 ms (default; it's the one knob)".
        # Omitting --min-sil uses it; passing any other value is a per-batch
        # DEVIATION that must be Mike's call, and the banner below is its record.
        if args.min_sil is None:
            args.min_sil = 0.25
            print("min-sil not given -> canonical shorts 5B default 0.25s (250 ms, "
                  "video-creation/SKILL.md §Phase 5B). Pass --min-sil to deviate.")
        elif abs(args.min_sil - 0.25) > 1e-9:
            print(f"min-sil DEVIATION: {args.min_sil}s (canonical shorts default is "
                  "0.25s). A deviation is Mike's explicit per-batch call; this "
                  "banner is its record (e.g. tutorial ran 0.95 for a captions-only "
                  "batch, 2026-08-09).")
        if not (0.15 <= args.min_sil <= 2.0):
            print(f"--min-sil {args.min_sil}s is outside the sane 0.15-2.0s range.",
                  file=sys.stderr)
            sys.exit(1)
        if args.test_sandbox:
            sandbox = os.path.abspath(args.test_sandbox)
            out_base = os.path.join(sandbox, "shorts", args.batch)
            os.makedirs(out_base, exist_ok=True)
        else:
            out_base = args.out_base or str(REPO_ROOT / "video-creation" / "shorts" / args.batch)

        plan_path = os.path.abspath(args.plan) if args.plan else os.path.join(
            out_base, "tighten-plan.json")
        cplan_path = os.path.abspath(args.clip_plan) if args.clip_plan else os.path.join(
            out_base, "clip-plan.json")
        if not os.path.isfile(plan_path):
            print(f"tighten-plan.json not found: {plan_path}\n"
                  "The tighten-strategists' plan must land on disk BEFORE the tighten "
                  "segment runs (the agent-handoff gate: the plan IS the gate artifact).", file=sys.stderr)
            sys.exit(1)
        if not os.path.isfile(cplan_path):
            print(f"clip-plan.json not found: {cplan_path}", file=sys.stderr)
            sys.exit(1)
        try:
            with open(plan_path, encoding="utf-8") as f:
                tighten_plan = json.load(f)
            with open(cplan_path, encoding="utf-8") as f:
                clip_plan = json.load(f)
        except Exception as e:
            print(f"plan file is not valid JSON: {e}", file=sys.stderr)
            sys.exit(1)

        if args.master:
            master = os.path.abspath(args.master)
        else:
            sv = clip_plan.get("source_vertical")
            if not sv:
                print("clip-plan.json has no source_vertical and no --master given.", file=sys.stderr)
                sys.exit(1)
            master = sv if os.path.isabs(sv) else str(REPO_ROOT / sv)
        if not os.path.isfile(master):
            print(f"vertical master not found: {master}", file=sys.stderr)
            sys.exit(1)

        stem = Path(master).stem
        transcript = os.path.abspath(args.transcript) if args.transcript else str(
            REPO_ROOT / "video-creation" / "livestream-repurpose" / "transcripts"
            / stem / f"{stem}.json")
        if not os.path.isfile(transcript):
            print(f"whisper transcript not found: {transcript}", file=sys.stderr)
            sys.exit(1)

        # fail fast, same checks + measures the tightener runs (one source of truth)
        words = load_words(transcript)
        if not words:
            print(f"transcript has no word timestamps: {transcript}", file=sys.stderr)
            sys.exit(1)
        measures = validate_tighten_plan(tighten_plan, clip_plan, clip_dur(master), words)
        geo = ffprobe_geometry(master)
        if geo is None:
            print(f"cannot probe the master: {master}", file=sys.stderr)
            sys.exit(1)
        master_geometry = f"{geo[0]}x{geo[1]}"
        if not args.test_sandbox and master_geometry != "1080x1920":
            print(f"WARNING: master geometry {master_geometry} != 1080x1920 — a real "
                  "batch master should be the verified VERTICAL.", file=sys.stderr)

        expected = [{"n": t["n"], "slug": t["id"],
                     "tight_s": round(measures[t["id"]]["tight_s"], 3),
                     "kept_voiced_s": round(measures[t["id"]]["kept_voiced_s"], 3)}
                    for t in tighten_plan["clips"]]
        init = {
            "batch": args.batch, "plan_path": plan_path, "clip_plan_path": cplan_path,
            "master": master, "transcript": transcript, "out_base": out_base,
            "min_sil": args.min_sil, "title": args.title, "subtitle": args.subtitle,
            "force": args.force, "test_sandbox": args.test_sandbox, "stub": "",
            "expected": expected, "master_geometry": master_geometry,
            "status": "running",
        }
        thread = args.thread or f"tighten-{args.batch}-{date.today():%Y%m%d}"
        set_current_batch(args.batch)
        banner = (f"Tighten graph | {args.batch} | {len(expected)} clips | "
                  f"min-sil {args.min_sil}s | master {master_geometry}"
                  + (f" | TEST SANDBOX {args.test_sandbox}" if args.test_sandbox else ""))

    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(CHECKPOINT_DB), check_same_thread=False)
    app = build_tighten_graph(checkpointer=SqliteSaver(conn))

    print(banner)
    print(f"thread: {thread} | checkpoints: {CHECKPOINT_DB.name}"
          + (" | RESUME" if args.resume else ""))
    print("-" * 60)

    started_at, t0 = datetime.now().isoformat(timespec="seconds"), time.monotonic()
    try:
        final = app.invoke(None if args.resume else init,
                           config={"configurable": {"thread_id": thread}})
    except BaseException as e:
        finish_progress("crashed", f"{type(e).__name__}: {e}")
        if args.resume:
            print("\n(--resume needs a thread that already has a checkpoint; run without "
                  "--resume for a fresh batch.)", file=sys.stderr)
        raise
    print("-" * 60)

    record_run(lane=3, thread=thread, final=final, started_at=started_at,
               ended_at=datetime.now().isoformat(timespec="seconds"),
               duration_s=time.monotonic() - t0, stub=args.stub,
               requested=init.get("batch") if not args.stub else "stub")
    finish_progress(final.get("status", "unknown"), final.get("error"))

    sys.exit(report_tighten(final))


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


def main_finish():
    sys.path.insert(0, str(LSR_SCRIPTS))
    from finish_batch import (  # noqa: E402  (one source of truth)
        load_progress, resolve_spine, validate_filler_plan, dur as clip_dur,
    )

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
    args = ap.parse_args()

    if args.stub:
        init = {
            "batch": "stub-batch", "plan_path": "", "out_base": "stub-out",
            "assets_root": "", "model": "medium", "title": None, "subtitle": None,
            "force": False, "test_sandbox": "", "stub": args.stub,
            "expected": [{"n": 1, "slug": "stub-clip", "base_s": 42.0,
                          "removed_s": 1.2, "n_spans": 2},
                         {"n": 2, "slug": "stub-clip-b", "base_s": 21.0,
                          "removed_s": 0.0, "n_spans": 0}],
            "status": "running",
        }
        thread = args.thread or f"finish-stub-{datetime.now():%Y%m%d-%H%M%S}"
        banner = f"Finish graph | STUB MODE: {args.stub}"
    else:
        if not args.batch:
            print("--batch is required for a real run.", file=sys.stderr)
            sys.exit(1)
        assets_root = ""
        if args.test_sandbox:
            sandbox = os.path.abspath(args.test_sandbox)
            out_base = os.path.join(sandbox, "shorts", args.batch)
            assets_root = os.path.join(sandbox, "assets")
            os.makedirs(assets_root, exist_ok=True)
            if not os.path.isdir(out_base):
                print(f"sandbox batch folder not found: {out_base} (stage a scratch batch "
                      "with progress.json + tightened spines first)", file=sys.stderr)
                sys.exit(1)
        else:
            out_base = args.out_base or str(REPO_ROOT / "video-creation" / "shorts" / args.batch)

        prog = load_progress(Path(out_base))
        # clips Mike deleted at the 4b/2nd gate carry gate="deleted-<gate>" and stay in
        # progress.json (numbers frozen); they are not part of the frontier (silver, 2026-09-11)
        prog_clips = [c for c in prog.get("clips", []) if c.get("slug")
                      and not str(c.get("gate", "")).startswith("deleted")]
        if not prog_clips:
            print("progress.json has no surviving clips.", file=sys.stderr)
            sys.exit(1)
        not_ready = [c["slug"] for c in prog_clips
                     if c.get("phase") not in ("5B-desilenced", "5C-final", "6-transcribed")]
        if not_ready and not args.force:
            print(f"clips not at the post-2nd-review frontier (phase 5B-desilenced): "
                  f"{not_ready}\nRun the tighten segment first (or --force if you mean to "
                  "re-finish).", file=sys.stderr)
            sys.exit(1)

        plan_path = os.path.abspath(args.plan) if args.plan else os.path.join(
            out_base, "filler-plan.json")
        plan = None
        if os.path.isfile(plan_path):
            try:
                with open(plan_path, encoding="utf-8") as f:
                    plan = json.load(f)
            except Exception as e:
                print(f"filler-plan.json is not valid JSON: {e}", file=sys.stderr)
                sys.exit(1)
        else:
            plan_path = ""      # optional handoff artifact: absent = all passthrough

        # fail fast on unscoped build directives (clip_directives is the one
        # source of truth; finish is the last machine-owned step before Phase 7
        # dispatch, so an unscoped directive REFUSES the handoff here instead of
        # surviving to staged shorts like the 2026-08-10 tutorial scoping bug)
        sys.path.insert(0, str(REPO_ROOT / "video-creation" / "shorts" / "_tooling"))
        from clip_directives import validate_directives  # noqa: E402
        cplan_path = os.path.join(out_base, "clip-plan.json")
        if os.path.isfile(cplan_path):
            unscoped = validate_directives(cplan_path)
            if unscoped:
                for d in unscoped:
                    print(f"build_directives {d['id']!r} has no applies_to; scope it "
                          "or the Phase 7 handoff cannot be composed. (Do NOT widen "
                          "an existing directive's applies_to to silence this.)",
                          file=sys.stderr)
                sys.exit(1)

        # fail fast with the script's own validator (one source of truth)
        spine_durs = {}
        for c in prog_clips:
            d = clip_dur(resolve_spine(Path(out_base), c))
            if d is None:
                print(f"{c['slug']}: cannot probe the tightened spine", file=sys.stderr)
                sys.exit(1)
            spine_durs[c["slug"]] = d
        measures = validate_filler_plan(plan, prog_clips, spine_durs)

        expected: list[FinishExpected] = [{"n": c.get("n"), "slug": c["slug"],
                                           "base_s": round(measures[c["slug"]]["base_s"], 3),
                                           "removed_s": round(measures[c["slug"]]["removed_s"], 3),
                                           "n_spans": len(measures[c["slug"]]["spans"])}
                                          for c in prog_clips]
        init = {
            "batch": args.batch, "plan_path": plan_path, "out_base": out_base,
            "assets_root": assets_root, "model": args.model,
            "title": args.title, "subtitle": args.subtitle, "force": args.force,
            "test_sandbox": args.test_sandbox, "stub": "",
            "expected": expected, "status": "running",
            # publish-shorts globs the render dir, so the ready set is what keeps a
            # held-back render (BLOCKED / superseded / mid-rebuild) out of the queue.
            "only_slugs": ",".join(e["slug"] for e in expected),
        }
        thread = args.thread or f"finish-{args.batch}-{date.today():%Y%m%d}"
        set_current_batch(args.batch)
        n_span = sum(1 for e in expected if e["n_spans"])
        banner = (f"Finish graph | {args.batch} | {len(expected)} clips | "
                  f"{n_span} with 5C spans | whisper {args.model}"
                  + (f" | TEST SANDBOX {args.test_sandbox}" if args.test_sandbox else ""))

    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(CHECKPOINT_DB), check_same_thread=False)
    app = build_finish_graph(checkpointer=SqliteSaver(conn))

    print(banner)
    print(f"thread: {thread} | checkpoints: {CHECKPOINT_DB.name}"
          + (" | RESUME" if args.resume else ""))
    print("-" * 60)

    started_at, t0 = datetime.now().isoformat(timespec="seconds"), time.monotonic()
    try:
        final = app.invoke(None if args.resume else init,
                           config={"configurable": {"thread_id": thread}})
    except BaseException as e:
        finish_progress("crashed", f"{type(e).__name__}: {e}")
        if args.resume:
            print("\n(--resume needs a thread that already has a checkpoint; run without "
                  "--resume for a fresh batch.)", file=sys.stderr)
        raise
    print("-" * 60)

    record_run(lane=4, thread=thread, final=final, started_at=started_at,
               ended_at=datetime.now().isoformat(timespec="seconds"),
               duration_s=time.monotonic() - t0, stub=args.stub,
               requested=init.get("batch") if not args.stub else "stub")
    finish_progress(final.get("status", "unknown"), final.get("error"))

    sys.exit(report_finish(final))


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


def main_publish():
    import importlib.util
    spec = importlib.util.spec_from_file_location("publish_shorts", str(REPO_ROOT / "scripts" / "publish-shorts.py"))
    assert spec is not None          # a .py path always gives a spec ...
    assert spec.loader is not None   # ... with a source loader
    publish_shorts = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(publish_shorts)   # one source of truth: its own validators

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
    args = ap.parse_args()

    if args.stub:
        init = {
            "batch": "stub-batch", "run_date": args.date, "meta_path": "stub-meta.json",
            "out_root": "stub-out", "dest_root": "stub-dest",
            "shorts_json": "stub-shorts.json", "progress_path": "stub-progress.json",
            "id_prefix": "", "test_sandbox": "", "stub": args.stub,
            "expected": [{"n": 1, "slug": "stub-clip", "id": "sb-20260101-stub-clip",
                          "render": "stub-out/stub-batch/1-stub-clip.mp4",
                          "staged_name": "1-stub-clip.mp4"}],
            "status": "running",
        }
        thread = args.thread or f"publish-stub-{datetime.now():%Y%m%d-%H%M%S}"
        banner = f"Publish graph | STUB MODE: {args.stub}"
    else:
        if not args.batch:
            print("--batch is required for a real run.", file=sys.stderr)
            sys.exit(1)
        if args.test_sandbox:
            sandbox = os.path.abspath(args.test_sandbox)
            out_root = args.out_root or os.path.join(sandbox, "out")
            dest_root = args.dest_root or os.path.join(sandbox, "shorts-dest")
            shorts_json = args.shorts_json or os.path.join(sandbox, "shorts.json")
            progress_path = args.progress_json or os.path.join(
                sandbox, "shorts", args.batch, "progress.json")
            meta_default = os.path.join(sandbox, "shorts", args.batch, "publish-meta.json")
            os.makedirs(dest_root, exist_ok=True)
            if not os.path.isfile(shorts_json):
                with open(shorts_json, "w", encoding="utf-8") as f:
                    # plain hyphen: this file goes through the persona-lint gate
                    json.dump({"$note": "TEST SANDBOX shorts.json - not production",
                               "shorts": []}, f, indent=2)
        else:
            out_root = args.out_root or str(remotion_dir() / "out")
            dest_root = args.dest_root or str(REPO_ROOT / "schedule-tweets" / "shorts")
            shorts_json = args.shorts_json or str(
                REPO_ROOT / "schedule-tweets" / "data" / "shorts.json")
            progress_path = args.progress_json or str(
                REPO_ROOT / "video-creation" / "shorts" / args.batch / "progress.json")
            meta_default = str(
                REPO_ROOT / "video-creation" / "shorts" / args.batch / "publish-meta.json")
        meta_path = os.path.abspath(args.meta) if args.meta else meta_default
        if not os.path.isfile(meta_path):
            print(f"publish-meta.json not found: {meta_path}\n"
                  "The judgment fields (hook/caption/tags/title) must land on disk BEFORE "
                  "the publish segment runs (the handoff contract).", file=sys.stderr)
            sys.exit(1)
        meta = publish_shorts.load_meta(Path(meta_path))   # its own hard validation

        prog = None
        if os.path.isfile(progress_path):
            try:
                with open(progress_path, encoding="utf-8") as f:
                    prog = json.load(f)
            except Exception as e:
                print(f"progress.json unparseable: {e}", file=sys.stderr)
                sys.exit(1)
        if not isinstance(prog, dict) or not prog.get("clips"):
            print(f"progress.json missing/empty: {progress_path}", file=sys.stderr)
            sys.exit(1)
        # INCREMENTAL PUBLISH (Mike, 2026-08-18). This used to demand that EVERY clip be
        # 7-built+PASS before anything could ship. That made sense when a batch finished in one
        # sitting; it does not here. Remotion encodes h264 on CPU on this box, renders are
        # serialized 2-at-a-time by the render lock, and a six-clip batch spans a whole day, so
        # an all-or-nothing frontier left finished shorts unpostable for hours.
        #
        # Now: publish EVERY clip that is ready, name the ones that are not, and let the run
        # repeat as each straggler lands. What is NOT relaxed is the completion signal itself -
        # a clip still ships only at phase '7-built' with a PASS gate. An mp4 on disk proves
        # nothing (a BLOCKED or superseded render sits in the same folder), so the ready set is
        # passed down as --only-slugs and publish-shorts stages nothing else.
        #
        # Safe to repeat because ids are <prefix>-<date>-<slug>: publish-shorts skips ids already
        # in shorts.json and never re-copies an existing mp4. Keep --date CONSTANT across the
        # runs of one batch or every clip re-queues under a new id.
        ready, pending = [], []
        for c in prog["clips"]:
            ok = c.get("phase") == "7-built" and "PASS" in str(c.get("gate", ""))
            (ready if ok else pending).append(c)
        if not ready:
            print("no clip is at '7-built' with a PASS gate yet - nothing to publish.", file=sys.stderr)
            print(f"  pending: {[c['slug'] for c in pending]}", file=sys.stderr)
            sys.exit(1)
        _ = [c["slug"] for c in ready]
        if pending:
            print("  " + "-" * 68)
            print(f"  INCREMENTAL PUBLISH - staging {len(ready)} ready clip(s); "
                  f"{len(pending)} NOT publishable yet and deliberately held back:")
            for c in pending:
                print(f"    - {c['slug']}: phase={c.get('phase')} gate={c.get('gate')}")
            print(f"  Re-run this SAME command (same --date {args.date}) as each lands; "
                  "already-staged clips are skipped.")
            print("  " + "-" * 68)

        # the --date dedupe trap, mechanized: publishing the same batch under a second
        # date re-queues every clip with new ids (publish-shorts globs the whole out dir)
        import glob as _glob
        other = [d for d in _glob.glob(os.path.join(dest_root, f"{args.batch}-*"))
                 if os.path.isdir(d)
                 and os.path.basename(d) != f"{args.batch}-{args.date}"]
        if other:
            print(f"REFUSED: this batch is already staged under a different date: {other}\n"
                  f"Pass --date {os.path.basename(other[0])[len(args.batch) + 1:]} to "
                  "resume that publish instead of double-queuing.", file=sys.stderr)
            sys.exit(1)

        prefix = args.id_prefix or publish_shorts.derive_prefix(args.batch)
        date_compact = args.date.replace("-", "")
        expected = []
        for c in ready:          # ready clips only: a held-back clip is not staged or verified
            slug = publish_shorts.NUM_PREFIX.sub("", c["slug"])
            render = os.path.join(out_root, args.batch, f"{c.get('n')}-{slug}.mp4")
            if not os.path.isfile(render):
                print(f"render missing for clip {c.get('n')} ({slug}): {render}", file=sys.stderr)
                sys.exit(1)
            if slug not in meta:
                print(f"publish-meta.json has no entry for {slug!r} — every surviving "
                      "clip needs its judgment fields before the segment runs.",
                      file=sys.stderr)
                sys.exit(1)
            expected.append({"n": c.get("n"), "slug": slug,
                             "id": f"{prefix}-{date_compact}-{slug}",
                             "render": render,
                             "staged_name": os.path.basename(render)})

        init = {
            "batch": args.batch, "run_date": args.date, "meta_path": meta_path,
            "out_root": out_root, "dest_root": dest_root, "shorts_json": shorts_json,
            "progress_path": progress_path, "id_prefix": args.id_prefix or "",
            "test_sandbox": args.test_sandbox, "stub": "",
            "expected": expected, "status": "running",
            # publish-shorts globs the render dir, so the ready set is what keeps a
            # held-back render (BLOCKED / superseded / mid-rebuild) out of the queue.
            "only_slugs": ",".join(e["slug"] for e in expected),
        }
        thread = args.thread or f"publish-{args.batch}-{date_compact}"
        set_current_batch(args.batch)
        banner = (f"Publish graph | {args.batch} | {len(expected)} of "
                  f"{len(prog['clips'])} clips | date {args.date}"
                  + (f" | TEST SANDBOX {args.test_sandbox}" if args.test_sandbox else ""))

    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(CHECKPOINT_DB), check_same_thread=False)
    app = build_publish_graph(checkpointer=SqliteSaver(conn))

    print(banner)
    print(f"thread: {thread} | checkpoints: {CHECKPOINT_DB.name}"
          + (" | RESUME" if args.resume else ""))
    print("-" * 60)

    started_at, t0 = datetime.now().isoformat(timespec="seconds"), time.monotonic()
    try:
        final = app.invoke(None if args.resume else init,
                           config={"configurable": {"thread_id": thread}})
    except BaseException as e:
        finish_progress("crashed", f"{type(e).__name__}: {e}")
        if args.resume:
            print("\n(--resume needs a thread that already has a checkpoint; run without "
                  "--resume for a fresh batch.)", file=sys.stderr)
        raise
    print("-" * 60)

    record_run(lane=5, thread=thread, final=final, started_at=started_at,
               ended_at=datetime.now().isoformat(timespec="seconds"),
               duration_s=time.monotonic() - t0, stub=args.stub,
               requested=init.get("batch") if not args.stub else "stub")
    finish_progress(final.get("status", "unknown"), final.get("error"))

    sys.exit(report_publish(final))


def report_repurpose(final: Mapping[str, Any]) -> int:
    status = final.get("status", "?")
    print(f"GRAPH {status.upper()}")
    if status != "done":
        print(f"  {final.get('error', 'no error detail')}")
        return 1
    s = final["repurpose"]
    if s.get("sandbox"):
        print("  ** TEST SANDBOX RUN — nothing was written to production paths **")
    if s.get("fake_gen"):
        print("  ** FAKE GEN — placeholder renders, the browser stack did not run **")
    if s.get("stub"):
        print(f"  batch: {s.get('batch')} (stub) · {s.get('images_ok')} images")
        return 0
    im = s.get("images") or {}
    print(f"  batch: {s['batch']} · date {s.get('date')} · images "
          f"{im.get('generated')} generated / {im.get('skipped')} skipped / "
          f"{im.get('verified')} verified of {im.get('planned')} planned")
    print(f"  entries: {s.get('entries_added')} added / {s.get('entries_skipped')} "
          "already present")
    for fname, d in (s.get("queues") or {}).items():
        print(f"    - {fname}: {d.get('planned')} planned · queue total "
              f"{d.get('queue_total')}")
    if s.get("partial"):
        print(f"  lint {s.get('lint')} · batches.json {s.get('registered')} "
              "pipelines.repurpose=PARTIAL")
        print("  ** HELD BACK (image not verified) — everything else is queued: "
              + json.dumps(s.get("held"))
              + "\n     re-run `run.py repurpose --batch <b>` after the missing images land "
                "(generate skips what exists and retries the rest in a fresh chat).")
    else:
        print(f"  lint {s.get('lint')} · batches.json {s.get('registered')} "
              "pipelines.repurpose=done")
    print("  next: visual-QA the images, then Mike reviews the pending entries on the "
          ":8766 dashboard. POSTING stays his — sequential, one poster at a time.")
    return 0


def main_repurpose():
    sys.path.insert(0, str(REPO_ROOT / "repurpose" / "scripts"))
    from queue_writer import (  # noqa: E402  (one source of truth)
        QUEUE_FILES, validate_lane3_plan,
    )

    ap = argparse.ArgumentParser(prog="run.py repurpose",
                                 description="Run the Lane 3 REPURPOSE segment (Wave 6) "
                                             "through LangGraph. Drafting is judgment "
                                             "and happens BEFORE this run: the batch's "
                                             "lane3-plan.json (copy + image prompts) "
                                             "must be on disk. This executes the plan: "
                                             "images via the ported browser stack, "
                                             "queue appends, lint, batches.json.")
    ap.add_argument("--batch")
    ap.add_argument("--plan", default=None,
                    help="lane3-plan.json (default repurpose/output/"
                         "<batch>-lane3-plan.json)")
    ap.add_argument("--thread", default=None)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--stub", choices=["ok", "fail"], default="")
    ap.add_argument("--test-sandbox", default="")
    ap.add_argument("--fake-gen", action="store_true",
                    help="placeholder renders (sandbox only; REFUSED on a real run)")
    args = ap.parse_args()

    if args.stub:
        init: RepurposeState = {
            "batch": "stub-batch", "plan_path": "stub-plan.json",
            "run_date": str(date.today()), "data_dir": "stub-data",
            "images_base": "stub-images", "registry": "", "registry_root": "stub",
            "fake_gen": False, "test_sandbox": "", "stub": args.stub,
            "expected_images": [{"id": "deadbee1", "purpose": "x-tweets",
                                 "slug": "stub", "file": "stub.png"}],
            "expected_entries": {"x_tweets": ["deadbee1"]},
            "status": "running",
        }
        thread = args.thread or f"repurpose-stub-{datetime.now():%Y%m%d-%H%M%S}"
        banner = f"Repurpose graph | STUB MODE: {args.stub}"
    else:
        if not args.batch:
            print("--batch is required for a real run.", file=sys.stderr)
            sys.exit(1)
        plan_path = os.path.abspath(args.plan) if args.plan else str(
            REPO_ROOT / "repurpose" / "output" / f"{args.batch}-lane3-plan.json")
        if not os.path.isfile(plan_path):
            print(f"lane3-plan.json not found: {plan_path}\n"
                  "Draft Lane 3 first (topics, fact-check, copy, image prompts) and "
                  "save the plan — the judgment lands on disk BEFORE the segment runs "
                  "(the clip-plan.json handoff contract).", file=sys.stderr)
            sys.exit(1)
        try:
            with open(plan_path, encoding="utf-8") as f:
                plan = json.load(f)
        except Exception as e:
            print(f"lane3-plan.json is not valid JSON: {e}", file=sys.stderr)
            sys.exit(1)
        if plan.get("batch") != args.batch:
            print(f"plan batch {plan.get('batch')!r} != --batch {args.batch!r} — "
                  "wrong plan file?", file=sys.stderr)
            sys.exit(1)

        if args.test_sandbox:
            sandbox = os.path.abspath(args.test_sandbox)
            data_dir = os.path.join(sandbox, "data")
            images_base = os.path.join(sandbox, "images")
            registry = os.path.join(sandbox, "chatgpt-image-chats.json")
            registry_root = sandbox
            os.makedirs(data_dir, exist_ok=True)
            for sub in ("x", "yt", "ig"):
                os.makedirs(os.path.join(images_base, sub), exist_ok=True)
            for fname, listkey in QUEUE_FILES.values():
                p = os.path.join(data_dir, fname)
                if not os.path.isfile(p):
                    with open(p, "w", encoding="utf-8") as f:
                        # plain hyphen: these files go through the persona-lint gate
                        json.dump({"$note": f"TEST SANDBOX {fname} - not production",
                                   listkey: []}, f, indent=2)
            if not os.path.isfile(registry):
                with open(registry, "w", encoding="utf-8") as f:
                    json.dump({"cap": 25, "chats": [], "retired": []}, f, indent=2)
            bj = os.path.join(sandbox, "batches.json")
            if not os.path.isfile(bj):
                with open(bj, "w", encoding="utf-8") as f:
                    json.dump({"batches": []}, f, indent=2)
            fake_gen = True   # the sandbox NEVER drives the real browser/registry
            if not args.fake_gen:
                print("(test-sandbox forces --fake-gen: placeholder renders, no "
                      "browser, no real registry)")
        else:
            if args.fake_gen:
                print("REFUSED: --fake-gen outside --test-sandbox would write "
                      "placeholder renders into the REAL images dirs.",
                      file=sys.stderr)
                sys.exit(1)
            data_dir = str(REPO_ROOT / "schedule-tweets" / "data")
            images_base = str(REPO_ROOT / "schedule-tweets" / "images")
            registry = ""
            registry_root = str(REPO_ROOT)
            fake_gen = False

        # Fail fast on the handoff artifact — the same validator lane3_batch.py runs.
        validate_lane3_plan(plan, data_dir=data_dir, images_base=images_base)

        sub_for = {"x-tweets": "x", "yt-posts": "yt", "ig-single": "ig",
                   "ig-carousel": "ig"}
        expected_images: list[ExpectedImage] = [
            {"id": im["image_id"], "purpose": im["purpose"], "slug": im["slug"],
             "file": os.path.join(images_base, sub_for[im["purpose"]],
                                  f"{im['purpose']}-{im['image_id']}-{im['slug']}.png")}
            for im in plan.get("images") or []]
        expected_entries = {
            key: [e.get("id") or e.get("image_id") for e in (plan.get(key) or [])]
            for key in QUEUE_FILES}

        run_date = plan.get("date") or str(date.today())
        init = {
            "batch": args.batch, "plan_path": plan_path, "run_date": run_date,
            "data_dir": data_dir, "images_base": images_base, "registry": registry,
            "registry_root": registry_root, "fake_gen": fake_gen,
            "test_sandbox": args.test_sandbox, "stub": "",
            "expected_images": expected_images, "expected_entries": expected_entries,
            "status": "running",
        }
        thread = args.thread or f"repurpose-{args.batch}-{run_date.replace('-', '')}"
        set_current_batch(args.batch)
        n_entries = sum(len(v) for v in expected_entries.values())
        banner = (f"Repurpose graph | {args.batch} | {len(expected_images)} images | "
                  f"{n_entries} queue entries | date {run_date}"
                  + (" | FAKE GEN" if fake_gen else "")
                  + (f" | TEST SANDBOX {args.test_sandbox}" if args.test_sandbox
                     else ""))

    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(CHECKPOINT_DB), check_same_thread=False)
    app = build_repurpose_graph(checkpointer=SqliteSaver(conn))

    print(banner)
    print(f"thread: {thread} | checkpoints: {CHECKPOINT_DB.name}"
          + (" | RESUME" if args.resume else ""))
    print("-" * 60)

    started_at, t0 = datetime.now().isoformat(timespec="seconds"), time.monotonic()
    try:
        final = app.invoke(None if args.resume else init,
                           config={"configurable": {"thread_id": thread}})
    except BaseException as e:
        finish_progress("crashed", f"{type(e).__name__}: {e}")
        if args.resume:
            print("\n(--resume needs a thread that already has a checkpoint; run "
                  "without --resume for a fresh batch.)", file=sys.stderr)
        raise
    print("-" * 60)

    record_run(lane=6, thread=thread, final=final, started_at=started_at,
               ended_at=datetime.now().isoformat(timespec="seconds"),
               duration_s=time.monotonic() - t0, stub=args.stub,
               requested=init.get("batch") if not args.stub else "stub")
    finish_progress(final.get("status", "unknown"), final.get("error"))

    sys.exit(report_repurpose(final))


def main():
    ap = argparse.ArgumentParser(description="Run livestream intake (Phases 1-2 + Lane 1) "
                                             "through LangGraph.")
    ap.add_argument("--source")
    ap.add_argument("--min-sil", type=float, default=None)
    ap.add_argument("--meta", default=None)
    ap.add_argument("--skip-longform", action="store_true")
    ap.add_argument("--cpu-verticalize", action="store_true")
    ap.add_argument("--thread", default=None)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--stub", choices=["ok", "fail"], default="")
    ap.add_argument("--test-sandbox", default="")
    args = ap.parse_args()

    if args.stub:
        stem, slug = "stub-stream", "stub-stream"
        init = {
            "source": "stub.mkv", "media_dir": "stub", "stem": stem, "slug": slug,
            "meta_path": "stub-meta.json", "min_sil": 0.5,
            "skip_longform": args.skip_longform, "cpu_verticalize": False,
            "test_sandbox": "", "stub": args.stub,
            "master": "stub LOW BPS.mp4", "vertical": "stub LOW BPS VERTICAL.mp4",
            "tdir": "stub-transcripts", "tjson": "stub.json",
            "staged_root": "stub-staged", "longs_file": "stub-longs.json",
            "status": "running",
        }
        thread = args.thread or f"intake-stub-{datetime.now():%Y%m%d-%H%M%S}"
        banner = f"Intake graph | STUB MODE: {args.stub}"
    else:
        if not args.source:
            print("--source is required for a real run.", file=sys.stderr)
            sys.exit(1)
        source = os.path.abspath(args.source)
        if not os.path.isfile(source):
            print(f"no such file: {source}", file=sys.stderr)
            sys.exit(1)
        if os.path.splitext(source)[1].lower() not in VIDEO_EXTS:
            print(f"source must be one of {sorted(VIDEO_EXTS)}", file=sys.stderr)
            sys.exit(1)
        if os.path.splitext(os.path.basename(source))[0].endswith(" LOW BPS"):
            print("source is already a LOW BPS file — point at the RAW recording.", file=sys.stderr)
            sys.exit(1)
        media_dir = os.path.dirname(source)
        stem = os.path.basename(media_dir)       # the folder name IS the artifact name
        slug = slugify(stem)
        if not slug:
            print(f"cannot derive a slug from folder name {stem!r}", file=sys.stderr)
            sys.exit(1)

        free_gb = shutil.disk_usage(media_dir).free / 1e9
        if free_gb < MIN_FREE_GB:
            print(f"REFUSED: only {free_gb:.1f} GB free on the media drive — an intake "
                  f"needs ~{MIN_FREE_GB} GB headroom (LOW BPS + vertical + staged "
                  "longform). Free space first; do not let a render die mid-file.",
                  file=sys.stderr)
            sys.exit(1)

        meta_path = os.path.abspath(args.meta) if args.meta else os.path.join(
            media_dir, "longform-meta.json")
        if not args.skip_longform:
            # The longform-intake convention IS 0.5s — every accepted longform used
            # it. Encode it as the code default (same hardening class as the shorts
            # 5B 0.25 default, after the 2026-08-11 min-sil incident): prose-held
            # knob values are invisible to validators, so the default lives HERE.
            if args.min_sil is None:
                args.min_sil = 0.5
                print("min-sil not given -> canonical longform intake default 0.5s "
                      "(matched the accepted longform pacing). Pass --min-sil to "
                      "deviate.")
            elif abs(args.min_sil - 0.5) > 1e-9:
                print(f"min-sil DEVIATION: {args.min_sil}s (canonical longform intake "
                      "default is 0.5s). A per-batch call, never the new default.")
            if not (0.15 <= args.min_sil <= 2.0):
                print(f"--min-sil {args.min_sil}s is outside the sane 0.15-2.0s range.",
                      file=sys.stderr)
                sys.exit(1)
            validate_meta(meta_path)

        if args.test_sandbox:
            sandbox = os.path.abspath(args.test_sandbox)
            staged_root = os.path.join(sandbox, "longform")
            longs_file = os.path.join(sandbox, "longs.json")
            tdir_root = os.path.join(sandbox, "transcripts")
            os.makedirs(staged_root, exist_ok=True)
            os.makedirs(tdir_root, exist_ok=True)
            if not os.path.isfile(longs_file):
                with open(longs_file, "w", encoding="utf-8") as f:
                    json.dump({"$note": "TEST SANDBOX longs.json — not production",
                               "longs": []}, f, indent=2)
        else:
            staged_root = str(STAGED_ROOT)
            longs_file = str(LONGS_FILE)
            tdir_root = str(TRANSCRIPTS)

        vstem = f"{stem} LOW BPS VERTICAL"
        init = {
            "source": source, "media_dir": media_dir, "stem": stem, "slug": slug,
            "meta_path": meta_path,
            "min_sil": args.min_sil if args.min_sil is not None else 0.0,
            "skip_longform": args.skip_longform,
            "cpu_verticalize": args.cpu_verticalize,
            "test_sandbox": args.test_sandbox, "stub": "",
            "master": os.path.join(media_dir, f"{stem} LOW BPS.mp4"),
            "vertical": os.path.join(media_dir, f"{vstem}.mp4"),
            "tdir": os.path.join(tdir_root, vstem),
            "tjson": os.path.join(tdir_root, vstem, f"{vstem}.json"),
            "staged_root": staged_root, "longs_file": longs_file,
            "status": "running",
        }
        thread = args.thread or f"intake-{slug}-{date.today():%Y%m%d}"
        set_current_batch(slug)
        banner = (f"Intake graph | {stem} | slug {slug}"
                  + (f" | min-sil {args.min_sil}s" if not args.skip_longform else " | NO LONGFORM")
                  + (" | CPU verticalize" if args.cpu_verticalize else "")
                  + (f" | TEST SANDBOX {args.test_sandbox}" if args.test_sandbox else ""))

    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(CHECKPOINT_DB), check_same_thread=False)
    app = build_intake_graph(checkpointer=SqliteSaver(conn))

    print(banner)
    print(f"thread: {thread} | checkpoints: {CHECKPOINT_DB.name}"
          + (" | RESUME" if args.resume else ""))
    print("-" * 60)

    started_at, t0 = datetime.now().isoformat(timespec="seconds"), time.monotonic()
    try:
        final = app.invoke(None if args.resume else init,
                           config={"configurable": {"thread_id": thread}})
    except BaseException as e:
        finish_progress("crashed", f"{type(e).__name__}: {e}")
        if args.resume:
            print("\n(--resume needs a thread that already has a checkpoint; run without "
                  "--resume for a fresh stream.)", file=sys.stderr)
        raise
    print("-" * 60)

    record_run(lane=1, thread=thread, final=final, started_at=started_at,
               ended_at=datetime.now().isoformat(timespec="seconds"),
               duration_s=time.monotonic() - t0, stub=args.stub,
               requested=init.get("slug") if not args.stub else "stub")
    finish_progress(final.get("status", "unknown"), final.get("error"))

    sys.exit(report_intake(final))


def report_post(final: Mapping[str, Any]) -> int:
    status = final.get("status", "?")
    print(f"GRAPH {status.upper()}")
    if status != "done":
        print(f"  {final.get('error', 'no error detail')}")
        print("  POSTING RULE: do NOT re-run on reflex. Read the uploader output above; "
              "check longs.json and the platform page first — a 'failed' post may "
              "already be live, and a re-run would duplicate it.")
        return 1
    s = final["post"]
    if s.get("status") == "posted_unverified":
        print(f"  {s['platform']}: POSTED (unverified) · {s.get('url')}")
        print("  Verify manually before counting it done; recapture tooling exists "
              "for rumble shorts, longform is a browser check.")
    else:
        print(f"  {s['platform']}: POSTED ✓ · {s.get('url')}")
    print(f"  \"{(s.get('title') or '')[:70]}\" · longs.json write-back verified from disk")
    return 0


def main_post():
    sys.path.insert(0, str(REPO_ROOT / "schedule-tweets" / "scripts" / "lib"))
    from longform_queue import pick_next_longform   # noqa: E402  (one source of truth)
    from posting_graph import (  # noqa: E402
        PostState, build_post_graph, LONGFORM_SCRIPTS, SHORT_SCRIPTS,
    )

    ap = argparse.ArgumentParser(prog="run.py post",
                                 description="Post ONE pending entry to ONE platform "
                                             "through LangGraph. SEQUENTIAL ONLY; one "
                                             "attempt; the invocation is Mike's "
                                             "authorization to post.")
    ap.add_argument("--kind", choices=["longform", "short"], default="longform")
    ap.add_argument("--platform",
                    choices=sorted(set(LONGFORM_SCRIPTS) | set(SHORT_SCRIPTS)))
    ap.add_argument("--thread", default=None)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--stub", choices=["ok", "fail"], default="")
    args = ap.parse_args()

    if args.stub:
        init: PostState = {"kind": args.kind, "platform": args.platform or "rumble",
                           "entry_id": "stub-entry", "entry_title": "stub", "stub": args.stub,
                           "status": "running"}
        thread = args.thread or f"post-stub-{datetime.now():%Y%m%d-%H%M%S}"
        banner = f"Post graph | STUB MODE: {args.stub}"
    else:
        if not args.platform:
            print("--platform is required for a real run.", file=sys.stderr)
            sys.exit(1)
        if args.kind == "short":
            # The shorts posters wired into SHORT_SCRIPTS only; any other one runs on its own.
            if args.platform not in SHORT_SCRIPTS:
                print(f"--kind short is wired for {sorted(SHORT_SCRIPTS)} only so far "
                      "(another platform's short is posted by running its Python poster "
                      "on its own: schedule-tweets/skills/SKILL.md).", file=sys.stderr)
                sys.exit(1)
            # Mirror the poster's own pick: first entry whose platform block is
            # 'pending' (a missing block is schema-added as pending by the script).
            sdata = json.loads((REPO_ROOT / "schedule-tweets" / "data" /
                                "shorts.json").read_text(encoding="utf-8"))
            entry = next(
                (s for s in sdata.get("shorts") or []
                 if (s.get("platforms", {}).get(args.platform) or
                     {"status": "pending"}).get("status") == "pending"),
                None)
            if not entry:
                print(f"Nothing pending for {args.platform} in shorts.json.", file=sys.stderr)
                sys.exit(1)
            stuck = [s for s in sdata.get("shorts") or []
                     if (s.get("platforms", {}).get(args.platform) or {})
                     .get("status") == "posting"]
            if stuck:
                print(f"Front door: {len(stuck)} entry(ies) stuck in 'posting' — the "
                      "poster will refuse (manual review; a prior run may have posted "
                      "without flipping the JSON).", file=sys.stderr)
                sys.exit(2)
            video_path = REPO_ROOT / "schedule-tweets" / entry["video_path"]
            thumb_ok = True
        else:
            job = pick_next_longform(args.platform)   # also runs the platform allow-list gate
            if not job:
                print(f"Nothing pending for {args.platform} in longs.json.", file=sys.stderr)
                sys.exit(1)
            entry, video_path = job["entry"], job["video_path"]
            thumb_ok = bool(job.get("thumb_path"))
        if not entry.get("id"):
            print("Front door: queue entry has no id — verify_post needs it. Fix "
                  "the queue file first.", file=sys.stderr)
            sys.exit(1)
        if not video_path or not video_path.exists():
            print(f"Front door: video missing on disk: {video_path}", file=sys.stderr)
            sys.exit(1)
        size_mb = video_path.stat().st_size / 1048576
        init = {"kind": args.kind, "platform": args.platform,
                "entry_id": entry["id"], "entry_title": entry.get("title", ""),
                "stub": "", "status": "running"}
        thread = args.thread or f"post-{entry['id']}-{args.platform}"
        set_current_batch(entry.get("batch") or entry["id"])
        banner = (f"Post graph | {args.kind} → {args.platform} | {entry['id']} | "
                  f"{size_mb:.0f} MB"
                  + ("" if thumb_ok else " | no thumbnail"))

    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(CHECKPOINT_DB), check_same_thread=False)
    app = build_post_graph(checkpointer=SqliteSaver(conn))

    print(banner)
    print(f"thread: {thread} | checkpoints: {CHECKPOINT_DB.name}"
          + (" | RESUME" if args.resume else ""))
    print("-" * 60)

    started_at, t0 = datetime.now().isoformat(timespec="seconds"), time.monotonic()
    try:
        final = app.invoke(None if args.resume else init,
                           config={"configurable": {"thread_id": thread}})
    except BaseException as e:
        finish_progress("crashed", f"{type(e).__name__}: {e}")
        raise
    print("-" * 60)

    record_run(lane=7, thread=thread, final=final, started_at=started_at,
               ended_at=datetime.now().isoformat(timespec="seconds"),
               duration_s=time.monotonic() - t0, stub=args.stub,
               requested=(f"{init.get('entry_id')}:{init.get('platform')}"
                          if not args.stub else "stub"))
    finish_progress(final.get("status", "unknown"), final.get("error"))

    sys.exit(report_post(final))



# ── BATCH ORCHESTRATOR (segment 9) + LANE 3 wrapper (segment 8) + STATUS ─────────────
# Built 2026-09-10 after batch `kaspa`, where the intake graph's LANE FRONTIER banner was
# read and Lane 3 was still never invoked. One invocation now owns all three lanes and
# refuses DONE while any lane is pending. See batch_graph.py for the topology.
#
#   python run.py batch --source "<recording>" [--min-sil 0.5] [--shorts-min-sil 0.25]
#       [--skip-longform] [--skip-shorts] [--until 4b|2nd|finish|build|publish] [--approve 4b,2nd]
#       [--delete N,N] [--lane3-brief "..."] [--clip-brief "..."] [--publish-date D]
#       [--max-builders 2] [--max-prep 4] [--thread ID] [--resume] [--stub ok|fail]
#   python run.py batch --batch <b> --resume --approve 4b [--delete 2,5]   (after a gate)
#       [--missed "12:30-14:10 the ETF rant; 45:00 kaspa hashrate" | --missed none]   (evals recall:
#        what the clip-strategist should have found; skills/clip-evals/clip-evals.md)
#   python run.py batch --batch <b> [--resume --approve 2nd] --clips 1 --until build   (build a SUBSET of clips; the rest held for a later --clips run)
#   python run.py lane3 --batch <b> [--resume] [--stub ok|fail]             (Lane 3 alone)
#   python run.py status --batch <b>                                        (exit 1 if pending)
#
# Exit codes: 0 done · 1 failed · 2 WAITING on a human gate (the resume command is printed).


def _parse_ints(csv: str | None) -> list[int]:
    return [int(x) for x in (csv or "").replace(" ", "").split(",") if x]


def _parse_list(csv: str | None) -> list[str]:
    return [x for x in (csv or "").replace(" ", "").split(",") if x]


def _now_iso_run():
    return datetime.now().isoformat(timespec="seconds")


def report_batch(final: Mapping[str, Any], batch: str) -> int:
    status = final.get("status", "?")
    intr = final.get("__interrupt__")
    if intr:
        v = intr[0].value if hasattr(intr[0], "value") else intr[0]
        v = v if isinstance(v, dict) else {}
        print("GRAPH WAITING")
        print(f"  HITL gate: {v.get('gate')} review · dashboard: {v.get('dashboard')}")
        print(f"  resume with: {v.get('resume')}")
        print(f"  Lane 3 keeps running concurrently; `run.py status --batch {batch}` "
              "shows every lane.")
        print_lanes_footer(batch)
        return GATE_EXIT_CODE
    print(f"GRAPH {status.upper()}")
    for node, st in (final.get("steps") or {}).items():
        print(f"  {node:20s} {st.get('status', '?'):8s} {st.get('detail', '')}")
    if status != "done":
        print(f"  {final.get('error', 'no error detail')}")
        print_lanes_footer(batch)
        return 1
    summ = final.get("summary") or {}
    if summ and not summ.get("stub"):
        print(f"  lane 1 longform : {summ.get('lane1_longform')}")
        print(f"  lane 2 shorts   : {summ.get('lane2_shorts')} ({summ.get('lane2_clips')} clips)"
              + (f" · scoped --until {summ['until']}" if summ.get("until") else ""))
        print(f"  lane 3 repurpose: {summ.get('lane3_repurpose')} · queued "
              f"{json.dumps(summ.get('lane3_queued'))}")
    if not summ.get("stub"):
        print_lanes_footer(batch)
    return 0


def main_batch():
    ap = argparse.ArgumentParser(prog="run.py batch",
                                 description="Drive a livestream through ALL THREE LANES in "
                                             "one invocation (the batch orchestrator).")
    ap.add_argument("--source", help="the raw recording (needed only until intake is done)")
    ap.add_argument("--batch", help="batch id (default: slug of the recording's folder)")
    ap.add_argument("--min-sil", type=float, default=0.5,
                    help="Lane 1 longform desilence knob (canonical 0.5)")
    ap.add_argument("--shorts-min-sil", type=float, default=0.25,
                    help="Lane 2 5B desilence knob (canonical 0.25)")
    ap.add_argument("--skip-longform", action="store_true")
    ap.add_argument("--skip-shorts", action="store_true",
                    help="no Lane 2 at all: no clip-strategist, no cut, no gates (persisted on the batches.json entry)")
    ap.add_argument("--until", choices=["", "4b", "2nd", "finish", "build", "publish"],
                    default="", help="stop Lane 2 at this stage (Lane 3 still runs to done)")
    ap.add_argument("--approve", default="", help="pre-approve gates: 4b,2nd")
    ap.add_argument("--delete", default="",
                    help="clip numbers to delete at the gate being approved, e.g. 2,5")
    ap.add_argument("--missed", default=None,
                    help='with --approve: what the clip-strategist should have found, for the evals record. '
                         '"MM:SS-MM:SS note; MM:SS note" (vertical-master times, as in the 90 s chunk '
                         'transcript), or "none" when nothing was missed')
    ap.add_argument("--lane3-brief", default=None, help="Mike's Lane 3 overrides for this batch")
    ap.add_argument("--clip-brief", default=None, help="Mike's clip-selection overrides")
    ap.add_argument("--publish-date", default=None)
    ap.add_argument("--max-builders", type=int, default=2)
    ap.add_argument("--max-prep", type=int, default=None,
                    help="clips planned + imaged at once at lane2_build (default 4 = batch_graph.PREP_WORKERS_DEFAULT; builds stay at --max-builders)")
    ap.add_argument("--clips", default="",
                    help="build ONLY these clip numbers at lane2_build, e.g. 1 or 2,3 (the rest are held, not deleted)")
    ap.add_argument("--thread", default=None)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--stub", choices=["ok", "fail"], default="")
    ap.add_argument("--skip-queue", action="store_true", help="start NOW, overlapping the run queue (Mike's explicit ask only)")
    args = ap.parse_args()

    approve = _parse_list(args.approve)
    deletes = _parse_ints(args.delete)
    delete_4b = deletes if "4b" in approve else []
    delete_2nd = deletes if ("2nd" in approve and "4b" not in approve) else []
    if args.missed and not approve:
        print("--missed belongs to a gate approval: pass it with --approve 4b (or 2nd). To add it later: "
              "python video-creation/livestream-repurpose/skills/clip-evals/clip_evals.py missed --batch <b> \"...\"",
              file=sys.stderr)
        sys.exit(1)
    missed_gate = approve[0] if (approve and args.missed) else ""

    if args.stub:
        batch = "stub-batch"
        init: BatchState = {"batch": batch, "source": "stub.mkv", "stub": args.stub, "steps": {},
                            "status": "running", "until": args.until, "approve": approve}
        thread = args.thread or f"batch-stub-{datetime.now():%Y%m%d-%H%M%S}"
        print(f"Batch orchestrator | STUB MODE: {args.stub}")
    else:
        if not args.batch and not args.source:
            print("--batch or --source is required.", file=sys.stderr)
            sys.exit(1)
        source = os.path.abspath(args.source) if args.source else None
        if source and not os.path.isfile(source):
            print(f"source not found: {source}", file=sys.stderr)
            sys.exit(1)
        batch = args.batch or slugify(Path(os.path.abspath(args.source)).parent.name)
        media_dir = str(Path(source).parent) if source else None
        e = batch_reg_entry(batch)
        if not media_dir and e and e.get("source_media"):
            media_dir = str((REPO_ROOT / e["source_media"]).parent)
        if (args.lane3_brief or args.clip_brief) and e:
            e.setdefault("briefs", {})
            if args.lane3_brief:
                e["briefs"]["lane3"] = args.lane3_brief
            if args.clip_brief:
                e["briefs"]["clips"] = args.clip_brief
            batch_reg_write(e)
            print(f"briefs recorded on batches.json entry {batch}")
        elif args.lane3_brief or args.clip_brief:
            print("NOTE: batch not registered yet; the register node will record the briefs.")
        init = {
            "batch": batch, "source": source, "media_dir": media_dir,
            "min_sil": args.min_sil, "shorts_min_sil": args.shorts_min_sil,
            "skip_longform": args.skip_longform, "skip_shorts": args.skip_shorts,
            "publish_date": args.publish_date,
            "until": args.until, "approve": approve, "delete_4b": delete_4b,
            "delete_2nd": delete_2nd, "missed": args.missed, "missed_gate": missed_gate,
            "max_builders": args.max_builders,
            "max_prep": args.max_prep,
            "build_clips": _parse_ints(args.clips),
            "lane3_brief": args.lane3_brief, "clip_brief": args.clip_brief,
            "stub": "", "steps": {}, "status": "running",
        }
        thread = args.thread or f"batch-{batch}"
        print(f"Batch orchestrator | {batch} | thread {thread}"
              + (f" | --until {args.until}" if args.until else "")
              + (" | NO SHORTS (--skip-shorts)" if args.skip_shorts else "")
              + (f" | approve {approve}" if approve else ""))
        set_current_batch(batch)

    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(CHECKPOINT_DB), check_same_thread=False)
    app = build_batch_graph(checkpointer=SqliteSaver(conn))
    config = {"configurable": {"thread_id": thread}, "recursion_limit": 200}
    started_at = _now_iso_run()
    t0 = time.monotonic()
    if args.resume:
        update = {k: v for k, v in init.items()
                  if k in ("approve", "delete_4b", "delete_2nd", "missed", "missed_gate", "until", "publish_date",
                           "shorts_min_sil", "max_builders", "max_prep", "build_clips", "lane3_brief", "clip_brief")}
        payload = ({"approve": approve[0], "delete": deletes, "missed": args.missed} if approve else None)
        # A plain resume (no approval) must carry NO state update: the checkpoint's own
        # pending writes + an update to the same key = InvalidUpdateError (caught live
        # 2026-09-10). Per-run knobs ride on env (BATCH_MAX_BUILDERS) in that case.
        first = Command(resume=payload, update=update) if payload else None
    else:
        first = init

    def invoke(retry: bool):
        try:
            return app.invoke(init if retry else first, config)
        except Exception as e:
            return {"status": "failed", "error": f"orchestrator crashed: {e!r}"}

    # the run queue + supervisor (video-creation/skills/run-queue, Mike 2026-10-27): the batch takes the machine-wide
    # turn, releases it at a gate / done / failure, and a failed render/build segment is re-driven ONCE (a fresh
    # `run.py batch`, the documented re-drive; nodes are redo-safe). register / launch_lane3 / publish / verify are never
    # retried. Lane 3 runs as a child of this turn.
    if args.stub:
        final = invoke(False)
    else:
        final = RQ.supervise(f"livestream batch {batch}", "batch", batch, invoke, RETRY_BATCH,
                             _at_gate, skip=args.skip_queue, describe_gate=_gate_of)
    ended_at = _now_iso_run()
    rc = report_batch(final, batch)
    status = "waiting" if rc == GATE_EXIT_CODE else final.get("status", "failed")
    finish_progress(status, None if rc == 0 else str(final.get("error") or "waiting"))
    record_run(9, thread, {**final, "status": status,
                           "batch": {"batch": batch, "steps": final.get("steps"),
                                     "summary": final.get("summary")}},
               started_at, ended_at, time.monotonic() - t0, stub=args.stub,
               requested={"batch": batch, "until": args.until, "approve": approve,
                          "resume": args.resume})
    sys.exit(rc)


def main_lane3():
    ap = argparse.ArgumentParser(prog="run.py lane3",
                                 description="Lane 3 end to end: drafter agent -> repurpose "
                                             "graph -> visual-qa. Normally launched by the "
                                             "batch orchestrator; safe to run alone.")
    ap.add_argument("--batch")
    ap.add_argument("--thread", default=None)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--stub", choices=["ok", "fail"], default="")
    args = ap.parse_args()
    if args.stub:
        batch = "stub-batch"
        init = {"batch": batch, "stub": args.stub, "steps": {}, "status": "running"}
        thread = args.thread or f"lane3-stub-{datetime.now():%Y%m%d-%H%M%S}"
        print(f"Lane 3 graph | STUB MODE: {args.stub}")
    else:
        if not args.batch:
            print("--batch is required.", file=sys.stderr)
            sys.exit(1)
        batch = args.batch
        if not batch_reg_entry(batch):
            print(f"batch {batch!r} is not registered in batches.json (run intake/cut or the "
                  "batch orchestrator first).", file=sys.stderr)
            sys.exit(1)
        init = {"batch": batch, "stub": "", "steps": {}, "status": "running"}
        thread = args.thread or f"lane3-{batch}"
        print(f"Lane 3 graph | {batch} | thread {thread}")
        set_current_batch(batch)
    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(CHECKPOINT_DB), check_same_thread=False)
    app = build_lane3_graph(checkpointer=SqliteSaver(conn))
    config = {"configurable": {"thread_id": thread}, "recursion_limit": 50}
    started_at = _now_iso_run()
    t0 = time.monotonic()
    try:
        final: dict[str, Any] = app.invoke(init, config)   # Any: LangGraph's invoke gives dict[str, Any]
    except Exception as e:
        final = {"status": "failed", "error": f"lane 3 graph crashed: {e!r}"}
    ended_at = _now_iso_run()
    status = final.get("status", "?")
    if status == "running":     # every node returned without a failure = done
        status = "done"
        final["status"] = "done"
    print(f"GRAPH {status.upper()}")
    for node, st in (final.get("steps") or {}).items():
        print(f"  {node:12s} {st.get('status', '?'):8s} {st.get('detail', '')}")
    if status != "done":
        print(f"  {final.get('error', 'no error detail')}")
    if not args.stub:
        print_lanes_footer(batch)
    finish_progress(status, final.get("error"))
    record_run(8, thread, {**final, "lane3": {"batch": batch, "steps": final.get("steps")}},
               started_at, ended_at, time.monotonic() - t0, stub=args.stub,
               requested={"batch": batch, "resume": args.resume})
    sys.exit(0 if status == "done" else 1)


def main_status():
    ap = argparse.ArgumentParser(prog="run.py status")
    ap.add_argument("--batch", required=True)
    args = ap.parse_args()
    if not batch_reg_entry(args.batch):
        print(f"batch {args.batch!r} is not registered in batches.json", file=sys.stderr)
        sys.exit(1)
    print_lanes_footer(args.batch)
    sys.exit(1 if lanes_status(args.batch)["pending"] else 0)


def _with_lanes_footer(fn: SegmentReport, key: str, batch_field: str = "batch") -> SegmentReport:
    """Every segment report now ends with the BATCH LANES footer, so a pending lane is
    visible at the end of EVERY invocation, not only in the intake's frontier banner."""
    def wrapped(final: Mapping[str, Any]) -> int:
        rc = fn(final)
        try:
            s = final.get(key) if isinstance(final, dict) else None
            b = (s or {}).get(batch_field)
            if b and not (s or {}).get("stub") and not (s or {}).get("sandbox") \
                    and batch_reg_entry(b):
                print_lanes_footer(b)
        except Exception:
            pass
        return rc
    return wrapped


report_intake = _with_lanes_footer(report_intake, "intake", "slug")
report_cut = _with_lanes_footer(report_cut, "cut")
report_tighten = _with_lanes_footer(report_tighten, "tighten")
report_finish = _with_lanes_footer(report_finish, "finish")
report_publish = _with_lanes_footer(report_publish, "publish")
report_repurpose = _with_lanes_footer(report_repurpose, "repurpose")

SEGMENTS = {"cut": main_cut, "tighten": main_tighten,
            "finish": main_finish, "publish": main_publish,
            "repurpose": main_repurpose, "post": main_post,
            "batch": main_batch, "lane3": main_lane3, "status": main_status}

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in SEGMENTS:
        if sys.argv[1] == "batch" and "--stub" not in sys.argv:   # a batch run is DETACHED + guarded (run-queue.md)
            b = sys.argv[sys.argv.index("--batch") + 1] if "--batch" in sys.argv else Path(sys.argv[sys.argv.index("--source") + 1]).stem if "--source" in sys.argv else "?"
            RQ.detach(f"livestream batch {b}")
        seg = sys.argv.pop(1)    # legacy no-segment invocation stays intake (Wave 1)
        SEGMENTS[seg]()
    else:
        main()
