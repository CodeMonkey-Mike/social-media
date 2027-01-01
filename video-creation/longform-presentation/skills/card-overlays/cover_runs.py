#!/usr/bin/env python
"""cover_runs.py: the COVER RUNS of a SCRIPTED standard presentation video (format 4, scripted option).

Read ../script/script.md and card-overlays.md ("Cover runs") first. card_overlays.py is built for a handful of
separate overlays that each fade back to the recording; a scripted video is covered for most of its runtime by cards
that follow each other. So every RUN of consecutive `[COVER]` lines is rendered here as ONE clip, and the UNCHANGED
card_overlays.py composites those clips: its clip fade-in / fade-out is the move between a screen-share scene and a
cover run, and inside a run the recording can never show through, because a new card is composited over the
PREVIOUS card, never over the recording.

  python cover_runs.py "media/standard/<p>/overlays/cues.json"            # check -> build -> render -> qa
  python cover_runs.py "media/standard/<p>/overlays/cues.json" --step check | build | render | qa
      [--spine <final spine.mp4>] [--out "../<p> FINAL-v1.mp4"] [--deck "../<p>.html"]
      [--cards-dir <folder> ...] [--crf 10]

Input : overlays/cues.json (cue_script.py: the lines, the windows, the runs).
Cards : stills `<id>.png` / `<id>-<state>.png` and animated-chart pages `<id>.html` (time-driven, `window.setT(t)`,
        rendered for their window through html_clip.py), at 1920x1080. Looked up in <project>/assets/cards/,
        then assets/diagrams/, then assets/charts/ (--cards-dir replaces the list).
Frame : a cover ALWAYS fills the whole 1920x1080 frame, hiding the webcam and the CTA (Mike 2026-11-14: scripted =
        screen-share scenes + full-screen cover scenes; there is no deck-area cover and no setting for it).
Output: overlays/runs/<run id>.mp4 (one clip per run, EXACTLY round(out*fps) - round(in*fps) frames, near-lossless
        yuv444p) and overlays/cards.json with one `kind: clip` entry per run (existing non-run cards are kept).
        `render` then runs card_overlays.py --step render on it; `qa` writes the per-card contact sheet into
        <project>/_qa/ and runs the LEAK CHECK (frames of the FINAL inside every run, compared with the run clip).

Inside a run: the first card is simply up (card_overlays.py fades the clip in over the recording); a NEW card enters
with the 11-frame 0.93 -> 1 scale + alpha entrance over the previous card; a new STATE of the same card is a 6-frame
cross-fade; an animated chart plays from t = 0 at its window start, fades in over the previous card and holds its
last frame for the next card to enter over.

THE VERTICAL CUT (`--vertical`, an extra Mike names in the script header or asks for later; script.md "The extras"):
the SAME cues rendered a second time at 1080x1920. Nothing of the 16:9 is touched: the card set is looked up in
<project>/assets/vertical/cards | diagrams | charts (the same file names, every card rebuilt native vertical by its
builder), the run clips go to overlays/runs-v/, the spec to overlays/cards-v.json, the deliverable is
"<project> VERTICAL-v1.mp4". A `[COVER]` scene is the vertical card, full frame. A `[SCREENSHARE]` scene cannot ship as
filmed in 9:16, so the recording is RE-STACKED: the slide area across the top at full width, the webcam centred under
it (card_overlays.py "layout", one encode, the spine's own frame timestamps). The two source rectangles default to the
standard recording layout; on a new OBS layout pass --deck-rect / --cam-rect (x,y,w,h in spine pixels; --cam-rect none
= the slide alone). They are saved in cards-v.json. The QA step adds one tile per screen-share scene and the LAYOUT
PROOF (<project>/_qa/<VERTICAL>-layout-proof.png): both rectangles drawn on a real frame, beside the frame they make.

  python cover_runs.py "media/standard/<p>/overlays/cues.json" --vertical [--step check | build | render | qa]
      [--deck-rect 0,0,1464,1080] [--cam-rect 1466,400,454,680 | none] [--bg 0x0a0c10] [--out "../<p> VERTICAL-v2.mp4"]

FACE SCENES (`[FACE]` lines, 2026-11-22; ../script/script.md "Face scenes"): cue_script.py found the full-camera OBS
scenes in the spine's picture (`face_windows` in cues.json). The build step MEASURES the one crop that centres his face
(../script/face_scenes.py, the longform-edited solver: face on the horizontal centre, eye line about 40% down, bars out
of frame; for --vertical the live height cut to 9:16 around his face), saves it in overlays/face-reframe.json
(face-reframe-v.json) and writes `face_reframe` into cards.json, so card_overlays.py zooms those windows in the same
encode. The QA step writes <project>/_qa/<FINAL>-face-proof.png (the crop drawn on each window, beside the frame it
makes); open it.

The parts, one job each, beside this file: cover_job.py (what the job is) · vertical_frame.py · run_frames.py (the plan in
frames) · card_files.py (which file a card is) · cover_check.py · run_clip.py, with card_moves.py, chart_clip.py and
run_signature.py (one run's clip) · cards_spec.py · face_crop.py · cards_sheet.py, crop_proof.py and leak_check.py (the QA) ·
video_probe.py and video_frames.py (what is asked of ffprobe and ffmpeg). A new kind of card is a row in the tables of
card_files.py, cover_check.py and run_clip.py. This file holds the steps and the command line.

Machine lines: COVER-RUNS PASS|FAIL runs=N cards=N frames=N faces=N   ·   LEAK-CHECK PASS|FAIL samples=N min_psnr=<dB>
"""
import argparse
import io
import json
import subprocess
import sys
from functools import partial
from pathlib import Path
from typing import Any

import cards_sheet
import cards_spec
import cover_check
import crop_proof
import face_crop
import leak_check
import run_clip
import run_signature
import vertical_frame
from card_files import label
from card_overlays_types import Run
from cover_job import Job, make_job

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "script"))
import face_scenes as FS  # noqa: E402  (the ONE face-scene detector + the measured face crop)

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

stacked_panes = vertical_frame.stacked_panes     # longest-bear's _previews/build_vertical.py takes it from here


# ── check ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def check(job: Job) -> bool:
    """Print what is wrong with the plan, the flags first -> whether it can be built."""
    found = [*cover_check.line_findings(job.cues["lines"], job.plan, bool(job.cues.get("allow_missing"))),
             *cover_check.plan_findings(job.plan, job.dirs, job.size, job.fps, job.vertical),
             *cover_check.face_findings(job.has_face_lines, job.cues.get("face_windows")),
             *cover_check.circle_findings(job.cues.get("face_circles", []), job.proj)]
    for level in ("FLAG", "FAIL"):
        for f in found:
            if f.level == level:
                print(f"  {level}  {f.text}")
    return not any(f.level == "FAIL" for f in found)


def machine_line(ok: bool, plan: list[Run], faces: int) -> str:
    return (f"COVER-RUNS {'PASS' if ok else 'FAIL'} runs={len(plan)} cards={sum(len(r['segments']) for r in plan)} "
            f"frames={sum(r['frames'] for r in plan)} faces={faces}")


# ── build ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def build_run(run: Run, runs_dir: Path, dirs: list[Path], size: tuple[int, int], fps: int, crf: int) -> None:
    """The run's clip, unless the one an earlier build left was made from exactly the same."""
    out = runs_dir / f"{run['id']}.mp4"
    if run_signature.is_unchanged(out, run_signature.signature(run, dirs, size, fps, crf)):
        print(f"  {run['id']}: unchanged, kept ({run['frames']} frames)")
        return
    print(f"  {run['id']}: {run['frames']} frames, {len(run['segments'])} card window(s): " + " > ".join(label(s) for s in run["segments"]), flush=True)
    run_clip.render_run(run, out, dirs, size, fps, crf)
    run_signature.keep(out, run_signature.signature(run, dirs, size, fps, crf))


def build(job: Job) -> None:
    """One clip per run, then the spec that puts the clips over the recording."""
    job.runs_dir.mkdir(parents=True, exist_ok=True)
    for run in job.plan:
        build_run(run, job.runs_dir, job.dirs, job.size, job.fps, job.crf)
    runs = [cards_spec.run_card(run, job.cues["lines"], job.runs_dir.name,
                                cards_spec.hard_cuts(run, round(job.dur * job.fps), job.face_windows, job.cues.get("inserts", [])))
            for run in job.plan]
    others = cards_spec.other_cards(job.old_spec, runs)
    face = None
    if job.face_windows:
        measured = face_crop.face_crop(job.spine, job.face_windows, job.size, job.face_json, job.proj / "_qa", FS.measure)
        face = {"crop": measured["crop"], "windows": job.face_windows}
    named = {"deck": job.deck, "spine": cards_spec.from_overlays(job.spine, job.proj), "out": job.out}
    cards_spec.write_spec(job.cards_json, cards_spec.make_spec(job.old_spec, named, job.layout, face, [*others, *runs]))
    print(f"WROTE {job.cards_json} ({len(runs)} run(s)" + (f" + {len(others)} other card(s)" if others else "") + ")")


# ── render (the unchanged card_overlays.py) ──────────────────────────────────────────────────────────────────────────
def render(job: Job) -> None:
    rc = subprocess.run([sys.executable, "-u", str(HERE / "card_overlays.py"), str(job.cards_json), "--step", "render"]).returncode
    if rc:
        sys.exit(rc)


# ── qa ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
def qa(job: Job) -> bool:
    """The pictures Mike opens, in <project>/_qa/, then the leak check -> whether nothing leaks."""
    final = (job.overlays / json.loads(job.cards_json.read_text(encoding="utf-8"))["out"]).resolve()
    if not final.is_file():
        sys.exit(f"no FINAL to QA: {final}")
    stem = job.proj / "_qa" / final.stem.replace(" ", "-")
    stem.parent.mkdir(exist_ok=True)
    tile_size, cols, leak_size = ((216, 384), 8, (270, 480)) if job.vertical else ((384, 216), 5, (480, 270))
    draw_tile = partial(cards_sheet.draw_tile, final, tile_size)
    cards = [draw_tile(t) for t in cards_sheet.card_tiles(job.plan, job.fps)]
    scenes: list[Any] = []
    if job.layout:                       # the vertical cut: the screen-share scenes are re-stacked
        shares = cards_sheet.share_tiles(job.cues["lines"])
        scenes += [draw_tile(t) for t in shares]
        if shares:
            crop_proof.save_layout_proof(job.spine, final, shares[0].t, job.layout, stem)
    scenes += [draw_tile(t) for t in cards_sheet.insert_tiles(job.cues.get("inserts", []))]
    if job.face_windows:
        scenes += crop_proof.save_face_proof(job.spine, final, job.face_windows, face_crop.saved(job.face_json).get("crop"), job.size, stem, draw_tile)
    if cards or scenes:
        cards_sheet.save_sheet(cards, scenes, tile_size, cols, Path(f"{stem}-cover-cards-sheet.png"))
    clean, said = leak_check.verdict(leak_check.compare(job.plan, final, job.runs_dir, job.region, leak_size, job.fps))
    print("\n".join(said))
    return clean


# ── the command line ─────────────────────────────────────────────────────────────────────────────────────────────────
def options() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Build the cover runs of a scripted standard presentation video.")
    ap.add_argument("cues", help="media/standard/<project>/overlays/cues.json (from cue_script.py)")
    ap.add_argument("--step", choices=["check", "build", "render", "qa", "all"], default="all")
    ap.add_argument("--spine", default=None, help="the FINAL spine (default: the one cue_script.py recorded)")
    ap.add_argument("--out", default=None, help='the deliverable, relative to overlays/ (default "../<project> FINAL-v1.mp4")')
    ap.add_argument("--deck", default=None, help='the deck HTML, relative to overlays/ (default "../<project>.html")')
    ap.add_argument("--cards-dir", action="append", default=[], help="where the card stills / chart pages live (repeatable)")
    ap.add_argument("--crf", type=int, default=10, help="run clips are an intermediate: near-lossless by default")
    ap.add_argument("--vertical", action="store_true",
                    help="build the VERTICAL cut (1080x1920) from the same cues: the card set in assets/vertical/, the run clips in "
                         "overlays/runs-v/, the spec overlays/cards-v.json, the deliverable '<project> VERTICAL-v1.mp4'")
    ap.add_argument("--deck-rect", default=None, help="--vertical: the slide area of the recording, x,y,w,h in spine pixels (default 0,0,1464,1080)")
    ap.add_argument("--cam-rect", default=None, help="--vertical: the webcam in the recording, x,y,w,h (default 1466,400,454,680), or `none`")
    ap.add_argument("--bg", default=None, help="--vertical: the frame colour around the stacked recording (default 0x0a0c10)")
    a = ap.parse_args()
    if not a.vertical and (a.deck_rect or a.cam_rect or a.bg):
        sys.exit("--deck-rect / --cam-rect / --bg belong to --vertical")
    return a


def owed_line(ex: dict[str, Any]) -> str:
    """The extras Mike named in the script header (script.md "The extras"): say what is still owed, so none is forgotten."""
    owed = (["the VERTICAL cut (this command again with --vertical)"] if ex.get("vertical") else []) \
        + ([f"the {ex['short']} s SHORT, after the vertical (run.py short --project <this project folder> "
            f"--seconds {ex['short']}: script.md 'The extras')"] if ex.get("short") else []) \
        + (["the YT post, once the video is live (run.py ytpost --project <this project folder> --url <link>)"] if ex.get("yt_post") else [])
    return "EXTRAS named in the script header, still to make: " + "; ".join(owed)


def main() -> None:
    a = options()
    job = make_job(a)
    if a.step in ("check", "build", "all") and not check(job):
        print(machine_line(False, job.plan, len(job.face_windows)))
        sys.exit(1)
    if a.step in ("build", "all"):
        build(job)
    if a.step in ("check", "build", "all"):
        print(machine_line(True, job.plan, len(job.face_windows)))
    if a.step in ("render", "all"):
        render(job)
    if a.step in ("qa", "all") and not qa(job):
        sys.exit(1)
    extras = job.cues.get("extras") or {}
    if a.step in ("render", "qa", "all") and not job.vertical and any(extras.values()):
        print(owed_line(extras))


if __name__ == "__main__":
    main()
