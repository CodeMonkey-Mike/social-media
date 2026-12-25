"""clip_evals.py: the eval SCORE LAYER for the livestream clip-strategist (Lane 2).

Full doc: clip-evals.md (same folder). In short:

  the RECORD   evals/clip-verdicts.jsonl   append-only. One line per clip per gate ("kept" / "killed"), plus
               "missed" lines (what the strategist should have found). The batch graph writes it at the 4b and
               2nd gates. Never rewritten, never recycled, committed to Git.
  the INPUTS   evals/transcripts/<batch>/  the transcript files the strategist read, kept so an old batch can
               be replayed after cleanup recycled the batch itself.
  REPLAYS      evals/replays/<batch>--<prompt version>--rN.json   what the strategist picks from an old
               transcript under the prompt as it is NOW.
  the SCORE    precision / recall from the record, and every replay matched against the recorded verdicts.

Commands:
  python clip_evals.py list
  python clip_evals.py score [--batch B] [--json]
  python clip_evals.py replay --batch B [--brief "..."]
  python clip_evals.py missed --batch B "12:30-14:10 the ETF rant; 45:00 kaspa hashrate"     (or: none)
                                         a topic that comes back: "2:44-6:44, 28:04-28:53 the IPO talk" = ONE miss
  python clip_evals.py why --batch B "2: duplicate of clip 1; 5: weak hook"     (why a clip was killed)
  python clip_evals.py record --batch B --gate 4b|2nd     (repair: re-record a gate from the plan on disk)

To LOOK at it: the dashboard's Evals page, http://localhost:8766/evals.html (it reads dashboard_data() below).

This file spawns nothing itself: `replay` goes through batch_graph.spawn_agent, so the Fable-to-Opus fallback
and the API-overload respawn are the batch orchestrator's own.

WHERE THE RECORD IS, only this file knows: EVALS and the four path functions stay here, and what works on a file is
given its path when it is called. A module with a path of its own would go past the temp folder the tests set, and write
into Mike's real record (test_clip_evals_record_folder.py).
"""
from __future__ import annotations

import argparse
import io
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from batches_table import HEAD as LIST_HEAD, batch_line
from clip_evals_types import ReasonResult, RecordScore
from clip_overlap import (MATCH_MIN as MATCH_MIN, best_match as best_match, match_score as match_score,
                          overlap as overlap, seconds as seconds, segs_of as segs_of)
from clips_on_record import clip_table
from evals_page import page_data
from gate_verdicts import gate_lines, verdict_line as verdict_line
from json_on_disk import append_jsonl, read_jsonl
from kept_transcripts import TRANSCRIPT_FILES, keep_transcripts
from kill_reasons import parse_reasons as parse_reasons, reason_lines, reason_table
from missed_clips import miss_table, missed_lines, parse_missed as parse_missed
from plan_stamp import stamp_plan
from record_score import score_record
from replay_agreement import noise_table as noise_table, pick_agreement as pick_agreement
from replay_files import read_replays
from replay_plan import check_replay_plan as check_replay_plan
from replay_score import MISS_NEAR_S as MISS_NEAR_S, REUSE_MIN_S as REUSE_MIN_S, score_all, score_replay
from saved_scores import score_lines
from score_report import print_replay, print_score
from strategist_replay import ReplayError, replay_batch
from strategist_version import (AGENT as AGENT, PROMPT_FILES as PROMPT_FILES, agent_model as agent_model,
                                fell_back as fell_back, prompt_info)

HERE = Path(__file__).resolve().parent
LSR = HERE.parents[1]                       # video-creation/livestream-repurpose
REPO_ROOT = LSR.parents[1]
SHORTS = REPO_ROOT / "video-creation" / "shorts"
EVALS = Path(os.environ.get("CLIP_EVALS_DIR") or (LSR / "evals"))   # tests point this at a temp folder

GATES = ("4b", "2nd")


# ── paths ────────────────────────────────────────────────────────────────────

def record_path() -> Path:
    return EVALS / "clip-verdicts.jsonl"


def transcripts_dir(batch: str) -> Path:
    return EVALS / "transcripts" / batch


def replays_dir() -> Path:
    return EVALS / "replays"


def scores_path() -> Path:
    return EVALS / "scores.jsonl"


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


# ── the record: each reads it, asks the module that decides, and appends ─────

def read_record() -> list[dict[str, Any]]:
    return read_jsonl(record_path())


def record_gate(batch: str, gate: str, plan: dict[str, Any], missed: Optional[str] = None, at: Optional[str] = None,
                source: str = "gate") -> dict[str, int]:
    """Write one gate's verdicts. `plan` is clip-plan.json AFTER the gate's deletes were applied: `clips` are the
    survivors ("kept"), and `deleted_at_gate` rows for this gate are the kills (they carry the full clip).
    Safe to call twice: a (batch, clip, gate) already on record is skipped."""
    at = at or now_iso()
    new, counts = gate_lines(batch, gate, plan, read_record(), at, source)
    append_jsonl(record_path(), new)
    if missed:
        counts["missed"] = record_missed(batch, missed, gate=gate, at=at, source=source)
    return counts


def record_missed(batch: str, text: str, gate: Optional[str] = None, at: Optional[str] = None,
                  source: str = "cli") -> int:
    """Append "missed" lines. To add stretches to a miss ALREADY on record, record them again with the SAME note:
    lines of one batch that share a note are one miss (see miss_table), so recall still counts it once."""
    new = missed_lines(batch, text, read_record(), gate, at, source, now_iso)
    append_jsonl(record_path(), new)
    return len(new)


def record_reasons(batch: str, text: str, at: Optional[str] = None, source: str = "cli") -> ReasonResult:
    """WHY a clip was killed, in Mike's words. A kill counts in every score without one; the reason is what tells a
    prompt edit what to fix (a duplicate, a weak cut and an off-topic pick each need a different edit). All or
    nothing: if any item is unreadable or names a clip that is not a kill on record, nothing is written."""
    new, result = reason_lines(batch, text, read_record(), at, source, now_iso)
    append_jsonl(record_path(), new)
    return result


# ── when the strategist's plan is in ─────────────────────────────────────────

def save_transcripts(batch: str, sources: dict[str, Optional[Path]], master_seconds: Optional[float] = None,
                     brief: Optional[str] = None) -> int:
    """Keep the transcript files the strategist read (cleanup recycles the originals with the batch)."""
    return keep_transcripts(transcripts_dir(batch), batch, sources, master_seconds, brief, now_iso)


def stamp_selection(batch: str, plan_path: Path, template: str, brief: Optional[str], sources: dict[str, Optional[Path]],
                    master_seconds: Optional[float] = None, fallback_model: Optional[str] = None) -> str:
    """Right after the strategist's plan validates: write WHICH PROMPT produced it into clip-plan.json (the
    prompt can change before the gate is approved, hours later) and keep the transcripts."""
    info = prompt_info(template)
    stamp_plan(Path(plan_path), info, brief, now_iso, fallback_model)
    save_transcripts(batch, sources, master_seconds, brief)
    return info["prompt_version"]


# ── scoring: each reads the files and asks the module that scores ────────────

def has_transcript(batch: Any) -> bool:
    """The transcript the strategist read is saved, so the batch can be replayed."""
    return (transcripts_dir(batch) / TRANSCRIPT_FILES["chunks"]).is_file()


def load_replays(batch: Optional[str] = None) -> list[dict[str, Any]]:
    return read_replays(replays_dir(), batch)


def score_replays(lines: list[dict[str, Any]], batch: Optional[str] = None) -> dict[str, list[dict[str, Any]]]:
    clips, misses = clip_table(lines), miss_table(lines)
    return score_all(load_replays(batch), clips, misses)


def dashboard_data() -> dict[str, Any]:
    """Everything the dashboard's Evals page shows, in one object (served by
    schedule-tweets/scripts/serve_dashboard.py at /evals/data.json). Read-only: it computes, it writes nothing."""
    lines = read_record()
    rec, rep = score_record(lines), score_replays(lines)
    page = page_data(lines, rec, rep, load_replays(), has_transcript, now_iso)
    return {**page, "history": read_jsonl(scores_path())[-30:]}


def save_score(rec: RecordScore, rep: dict[str, list[dict[str, Any]]]) -> bool:
    """Append this score to scores.jsonl, unless it is identical to the last one saved."""
    new = score_lines(rec["rows"], rep["rows"], read_jsonl(scores_path()), now_iso)
    append_jsonl(scores_path(), new)
    return bool(new)


# ── commands ─────────────────────────────────────────────────────────────────

def cmd_score(args: argparse.Namespace) -> int:
    lines = read_record()
    rec, rep = score_record(lines, args.batch), score_replays(lines, args.batch)
    if args.json:
        print(json.dumps({"record": rec, "replays": rep}, indent=2, ensure_ascii=False))
    else:
        print_score(rec, rep)
    if not args.batch and (rec["rows"] or rep["rows"]) and save_score(rec, rep) and not args.json:
        print(f"\nsaved to {scores_path()}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    lines = read_record()
    clips, misses, reps = clip_table(lines), miss_table(lines), load_replays()
    reasons = reason_table(lines)
    batches = sorted({c["batch"] for c in clips.values()})
    print(f"{record_path()}: {len(lines)} lines, {len(batches)} batches")
    print(LIST_HEAD)
    for b in batches:
        print(batch_line(b, [c for c in clips.values() if c["batch"] == b], misses.get(b), reasons,
                         saved=has_transcript(b), replays=sum(1 for r in reps if r.get("batch") == b)))
    return 0


def cmd_dashboard_data(args: argparse.Namespace) -> int:
    print(json.dumps(dashboard_data(), indent=2, ensure_ascii=False))
    return 0


def cmd_missed(args: argparse.Namespace) -> int:
    n = record_missed(args.batch, args.text, gate=args.gate, source="cli")
    print(f"recorded {n} new missed line(s) for {args.batch}")
    return 0


def cmd_why(args: argparse.Namespace) -> int:
    res = record_reasons(args.batch, args.text)
    if res["problems"]:
        print("nothing recorded:\n  " + "\n  ".join(res["problems"]), file=sys.stderr)
        return 1
    print(f"recorded {res['recorded']} kill reason(s) for {args.batch}"
          + (f" ({res['already']} already on record)" if res["already"] else ""))
    return 0


def cmd_record(args: argparse.Namespace) -> int:
    plan_path = SHORTS / args.batch / "clip-plan.json"
    if not plan_path.is_file():
        print(f"no plan on disk: {plan_path}", file=sys.stderr)
        return 1
    counts = record_gate(args.batch, args.gate, json.loads(plan_path.read_text(encoding="utf-8")),
                         missed=args.missed, source="repair")
    print(f"{args.batch} gate {args.gate}: {counts}")
    return 0


def cmd_replay(args: argparse.Namespace) -> int:
    try:
        dest = replay_batch(args.batch, args.brief, transcript=transcripts_dir(args.batch), replays=replays_dir(),
                            graph=LSR / "graph", now=now_iso)
    except ReplayError as e:
        print(e, file=sys.stderr)
        return 1
    lines = read_record()
    res = score_replay({**json.loads(dest.read_text(encoding="utf-8")), "file": dest.name},
                       clip_table(lines), miss_table(lines))
    print_replay(dest.name, res)
    return 0


def main() -> int:
    try:
        if isinstance(sys.stdout, io.TextIOWrapper):
            sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    ap = argparse.ArgumentParser(description="The eval score layer for the livestream clip-strategist.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("score", help="precision / recall from the record, and every replay against it")
    s.add_argument("--batch")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_score)
    s = sub.add_parser("list", help="what is on record, batch by batch")
    s.set_defaults(fn=cmd_list)
    s = sub.add_parser("dashboard-data", help="the JSON the dashboard's Evals page reads (debugging)")
    s.set_defaults(fn=cmd_dashboard_data)
    s = sub.add_parser("replay", help="re-run the clip-strategist on a saved transcript and score its picks")
    s.add_argument("--batch", required=True)
    s.add_argument("--brief", default=None, help="override the batch's original per-run brief")
    s.set_defaults(fn=cmd_replay)
    s = sub.add_parser("missed", help="record what the strategist should have found")
    s.add_argument("--batch", required=True)
    s.add_argument("--gate", choices=GATES, default=None)
    s.add_argument("text", help='"12:30-14:10 the ETF rant; 45:00 kaspa hashrate"  or  none')
    s.set_defaults(fn=cmd_missed)
    s = sub.add_parser("why", help="record why a clip was killed (after its gate was approved)")
    s.add_argument("--batch", required=True)
    s.add_argument("text", help='"2: duplicate of clip 1; 5: weak hook"')
    s.set_defaults(fn=cmd_why)
    s = sub.add_parser("record", help="repair: re-record one gate from the clip-plan.json on disk")
    s.add_argument("--batch", required=True)
    s.add_argument("--gate", choices=GATES, required=True)
    s.add_argument("--missed", default=None)
    s.set_defaults(fn=cmd_record)
    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
