#!/usr/bin/env python
"""cue_script.py: line a SCRIPT.md up with the FINAL spine's word timings (scripted option of format 4).

Read script.md (this folder) first. Run it after the spine is final and transcribed, before cover_runs.py.

  python cue_script.py "media/standard/<p>/SCRIPT.md" --words "media/standard/<p>/spine/<final spine>.medium-words.json"
      [--spine "media/standard/<p>/spine/<final spine>.mp4"] [--out-dir "media/standard/<p>/overlays"] [--allow-missing]
      [--allow-face-mismatch]          (--spine is required when the script has `[FACE]` lines)

What it does (no judgment, no rewriting; the word JSON is never edited):
  1. ALIGN. Mike reads the script, so the transcript is close. Every spoken line's words are aligned to the transcript
     words in ONE monotonic pass (difflib over the two token streams: a line can never match earlier than the line
     before it). Per line: the first and last word he said, status KEPT (said as written), CHANGED (reworded) or
     MISSING (not said), and the heard text.
  2. AD-LIBS. A stretch of 4+ transcript words no script line covers is reported; it inherits the scene of the line
     before it (the card on screen stays up; under a screen-share line the recording keeps playing).
  3. THE NUMBER CHECK. Per line, the numbers and magnitudes (thousand / million / billion / percent) in the script
     against what he said. Every mismatch is listed at the TOP of the report: "170 thousand" read as "170 million"
     is caught here, before any card is rendered over it.
  4. WINDOWS. A line's window starts in the pause before its first word (up to 0.3 s early, never before the
     previous word ends) and runs to the next line's window, so the windows are contiguous. Consecutive `[COVER]`
     lines form one RUN (cover_runs.py renders each run as one clip); consecutive lines on the same card and state
     are one card window inside it. A run's edges sit in the silence next to the neighbouring `[SCREENSHARE]` line.
  5. FACE SCENES (script.md, "Face scenes"; 2026-11-22). When the script has `[FACE]` lines, the full-camera scenes are
     found in the spine's picture (face_scenes.py: both side edges black = the full-camera OBS scene) and saved as
     `face_windows` (cover_runs.py centres his face in them). Every `[FACE]` line must sit inside one: a line said on
     the screen-share scene (OBS not switched, or switched late) is a FAIL, because the video would show the screen
     share where the script says his face. Re-record, retag the line, or re-run with --allow-face-mismatch when Mike
     accepts it. A face window that holds no `[FACE]` line is a FLAG (under a cover nobody sees it).
  6. FACE CIRCLES (script.md, "Face circles"; 2027-01-01). A `[FACE CIRCLE]` line is a cover line, and `face_circles` says
     when his face is in the circle over it: from its first word to its last one. Whoever draws the circle reads it there.

Writes <out-dir>/cues.json (the machine record cover_runs.py reads) and <out-dir>/CUE-REPORT.md (for a human).
FAIL (exit 1) only when a `[COVER]` line is MISSING (it has no window, so its card would never show; read the list,
then re-run with --allow-missing if Mike dropped those lines on purpose), a `[FACE]` line is not on the full-camera
scene (above, 5), or the windows are not monotonic. Number
mismatches, changed lines and ad-libs are FLAGS, never failures.

PINS: `--pin <script line>=<seconds>` sets a line's window start by hand (a mis-resolved start, an ad-lib that should
already show the next card, or a MISSING line he said in other words: a pinned line always gets a window). Pins are
saved in <out-dir>/cue-pins.json and re-applied on every run; delete the entry to drop one. Never edit the word JSON.

`number_mismatches` in the machine line counts the lines where he said a DIFFERENT number (both sides disagree); a
number only left out or only added is listed under them in the report and is not counted.

The parts, one job each, beside this file: cue_refusals.py (why a script can't be cued yet) · transcript_words.py (what he
said) · script_aligner.py and line_spans.py (step 1) · adlibs.py (2) · number_check.py (3) · line_windows.py, window_check.py,
cue_lines.py (each line's record) and cue_runs.py (4) · face_check.py (5) · face_circles.py (6) · cue_report.py · cue_labels.py (how a time and a card
are written) · spine_length.py (what is asked of ffprobe). This file holds the order of the steps and the command line.

Machine line: SCRIPT-CUE PASS|FAIL lines=N kept=N changed=N missing=N adlibs=N number_mismatches=N runs=N faces=N
"""
import argparse
import io
import json
import sys
from pathlib import Path
from typing import Any, NamedTuple

import cue_refusals
import cue_report
import cue_runs
import face_check
import line_windows
import window_check
from adlibs import find_adlibs
from cue_labels import mmss
from cue_lines import cue_rows, with_a_window
from face_circles import find_circles
from line_spans import line_spans
from number_check import number_mismatches
from presentation_script_types import CueRow, Cues, Mismatch, Parsed, ScriptLine, Word
from script_aligner import align
from spine_length import duration_of
from transcript_words import Transcript, load_words

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import script_common as SC  # noqa: E402
import face_scenes as FS  # noqa: E402  (the ONE face-scene detector; cover_runs.py and the desilence preset use it too)

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


class Inputs(NamedTuple):
    parsed: Parsed
    clips: list[dict[str, Any]]                      # the `[INSERT]` clips spliced into the spine, inserts.json's entries
    words: list[Word]


def read_inputs(script_path: str | Path, words_path: str | Path, spine: str | Path | None, inserts_path: str | Path | None) -> Inputs:
    """The files, each one read once the one before it can be cued. Raises cue_refusals.Refusal when one can't."""
    parsed = SC.parse(Path(script_path).read_text(encoding="utf-8"))
    clips: list[dict[str, Any]] = []
    if parsed["inserts"]:
        ins_rec = json.loads(cue_refusals.baked_file(inserts_path).read_text(encoding="utf-8"))
        clips = ins_rec["inserts"]
        cue_refusals.check_same_files(ins_rec, words_path, spine)
    cue_refusals.check_lint_clean(parsed)
    cue_refusals.check_faces_have_a_spine(parsed["lines"], spine)
    words = load_words(words_path)
    cue_refusals.check_something_to_cue(words, parsed["lines"])
    return Inputs(parsed, clips, words)


def spine_seconds(spine: str | Path | None, words: list[Word]) -> float:
    """The spine's length, or just after the last word when there is no spine or ffprobe finds none."""
    return (duration_of(spine) if spine else None) or round(words[-1]["end"] + 0.35, 3)


def full_camera_windows(lines: list[ScriptLine], spine: str | Path | None, clips: list[dict[str, Any]]) -> list[list[float]]:
    """Where the recording is on the full-camera scene. The picture is only looked at for a script with `[FACE]` lines."""
    if not any(e["tag"] == "FACE" for e in lines):
        return []
    assert spine is not None                     # `[FACE]` lines with no spine were refused before
    return face_check.without_clips(FS.detect(spine), clips)


def machine_line(rows: list[CueRow], adlibs: int, mism: list[Mismatch], runs: int, faces: int, failed: bool) -> str:
    n_kept = sum(1 for r in rows if r["status"].startswith("KEPT"))
    n_chg = sum(1 for r in rows if r["status"].startswith(("CHANGED", "PINNED")))
    n_miss = sum(1 for r in rows if r["status"] == "MISSING")
    n_diff = sum(1 for m in mism if m["kind"] == "different")
    return (f"SCRIPT-CUE {'FAIL' if failed else 'PASS'} lines={len(rows)} kept={n_kept} changed={n_chg} missing={n_miss} "
            f"adlibs={adlibs} number_mismatches={n_diff} runs={runs} faces={faces}")


def build(script_path: str | Path, words_path: str | Path, spine: str | Path | None = None, allow_missing: bool = False, pins: dict[str, float] | None = None, allow_face_mismatch: bool = False, inserts_path: str | Path | None = None) -> tuple[Cues | None, list[str]]:
    """The steps in order -> (what cues.json holds, what is wrong with it), or (None, [the reason]) for a script it refuses."""
    try:
        parsed, clips, words = read_inputs(script_path, words_path, spine, inserts_path)
    except cue_refusals.Refusal as why:
        return None, [str(why)]
    lines, pins = parsed["lines"], pins or {}
    hits, toks = align(lines, words)
    heard = Transcript(words, toks)
    dur = spine_seconds(spine, words)

    spans = line_spans(hits, heard)
    adlibs = find_adlibs(lines, spans, heard)
    starts = line_windows.pinned(line_windows.first_starts(lines, spans, heard), lines, pins)
    starts, cut_after = line_windows.around_clips(starts, lines, clips)
    rows = cue_rows(lines, hits, spans, line_windows.windows(starts, lines, cut_after, dur), heard, pins)
    live = with_a_window(rows)
    mism = number_mismatches(live)
    problems = window_check.window_problems(live, cut_after) + ([] if allow_missing else window_check.missing_cover_problems(rows))
    runs = cue_runs.find_runs(live, parsed["cards"], cut_after)
    flags = cue_runs.short_scene_flags(live) + cue_runs.short_card_flags(runs)

    # FACE SCENES (5): where the recording is on the full-camera scene, and does every `[FACE]` line sit inside one?
    face_windows = full_camera_windows(lines, spine, clips)
    checked = face_check.check_face_lines(live, face_windows)
    (flags if allow_face_mismatch else problems).extend(face_check.off_camera(checked))
    flags += face_check.empty_window_flags(face_windows, checked) + face_check.unsaid_flags(rows)

    machine = machine_line(rows, len(adlibs), mism, len(runs), len(face_windows), bool(problems))
    cues: Cues = {"script": str(Path(script_path).resolve()), "words": str(Path(words_path).resolve()),
            "spine": str(Path(spine).resolve()) if spine else None, "duration": round(dur, 3),
            "lead_s": line_windows.LEAD, "allow_missing": bool(allow_missing),
            "pins": pins,
            "project": parsed["settings"].get("project"),
            "extras": SC.extras(parsed["settings"])[0],     # vertical / short / yt post, as named in the header (absent = off)
            "cards": {k: {"kind": v["kind"], "states": v["states"]} for k, v in parsed["cards"].items()},
            "inserts": clips,                               # the clips spliced into the spine (clip_insert.py): where and how long
            "lines": rows, "adlibs": adlibs, "number_mismatches": mism, "runs": runs, "face_circles": find_circles(live), "flags": flags,
            "face_windows": face_windows, "face_check": checked, "allow_face_mismatch": bool(allow_face_mismatch),
            "problems": problems, "machine": machine}
    return cues, problems


def options() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Cue a SCRIPT.md against the final spine's word timings.")
    ap.add_argument("script")
    ap.add_argument("--words", required=True, help="the FINAL spine's <name>.medium-words.json")
    ap.add_argument("--spine", default=None, help="the FINAL spine (for its duration; recorded for cover_runs.py)")
    ap.add_argument("--out-dir", default=None, help="default: <script folder>/overlays")
    ap.add_argument("--allow-missing", action="store_true", help="Mike dropped the missing [COVER] lines on purpose: do not fail on them")
    ap.add_argument("--allow-face-mismatch", action="store_true", help="Mike accepts a [FACE] line that is not on the full-camera scene: a flag, not a failure")
    ap.add_argument("--inserts", default=None,
                    help="`[INSERT]` clips: <out-dir>/inserts.json from clip_insert.py bake (default); then --words / --spine are the "
                         "<spine>+clips files it wrote")
    ap.add_argument("--pin", action="append", default=[], metavar="LINE=SECONDS",
                    help="pin a script line's window start by hand (repeatable; saved in <out-dir>/cue-pins.json, re-applied every run)")
    return ap.parse_args()


def add_pins(pins: dict[str, float], given: list[str]) -> None:
    """Put the `--pin LINE=SECONDS` of the command line among the pins kept from the runs before."""
    for pin in given:
        n, _, t = pin.partition("=")
        pins[str(int(n))] = float(t)


def print_findings(cues: Cues) -> None:
    for m in cues["number_mismatches"]:
        print(f"  NUMBER ({m['kind']})  script line {m['n']} at {mmss(m['tIn'])}: script {m['script_only'] or '-'} | said {m['heard_only'] or '-'}")
    for r in cues["lines"]:
        if r["status"] == "MISSING":
            print(f"  MISSING script line {r['n']} ({r['tag']}): {r['text'][:80]}")
    for f in cues["flags"]:
        print(f"  FLAG  {f}")
    for p in cues["problems"]:
        print(f"  FAIL  {p}")


def main() -> None:
    a = options()
    out_dir = Path(a.out_dir) if a.out_dir else Path(a.script).resolve().parent / "overlays"
    pins_p = out_dir / "cue-pins.json"
    pins = json.loads(pins_p.read_text(encoding="utf-8")) if pins_p.is_file() else {}
    add_pins(pins, a.pin)
    if a.pin:
        out_dir.mkdir(parents=True, exist_ok=True)
        pins_p.write_text(json.dumps(pins, indent=1) + "\n", encoding="utf-8", newline="\n")
    cues, problems = build(a.script, a.words, a.spine, a.allow_missing, pins, a.allow_face_mismatch,
                           a.inserts or str(out_dir / "inserts.json"))
    if cues is None:
        for p in problems:
            print(f"  FAIL  {p}")
        print("SCRIPT-CUE FAIL lines=0 kept=0 changed=0 missing=0 adlibs=0 number_mismatches=0 runs=0 faces=0")
        sys.exit(1)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "cues.json").write_text(json.dumps(cues, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    (out_dir / "CUE-REPORT.md").write_text(cue_report.report(cues), encoding="utf-8", newline="\n")
    print_findings(cues)
    print(f"WROTE {out_dir / 'cues.json'}")
    print(f"WROTE {out_dir / 'CUE-REPORT.md'}")
    print(cue_report.extras_line(cues["extras"]))
    print(cues["machine"])
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
