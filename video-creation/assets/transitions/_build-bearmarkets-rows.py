#!/usr/bin/env python
"""
_build-bearmarkets-rows.py -- the transitions Mike's 2022 video "044 Bear Markets" used in its first 1:50 that the
library could not play yet, built for the Halloween longform `only-18-months-left` (2026-10-25). FIVE rows:

  motion-shake-optics-2x-long   MotionShake + the FULL 60 s Corner Pin master (lib/shake/motion-shake-optics-2x-60s.json)
  motion-shake-optics-3x-long   MotionShake + the FULL 60 s master (lib/shake/motion-shake-optics-3x-60s.json)
  zoom-mirror-punch-in          MirrorZoomPunch: the Finzar "Nice Camera Shake" preset (mirror-tiled zoom punch)
  scary-pumpkin-fire            AlphaPlate: the transparent jack-o-lantern-bursts-into-fire plate (lib/scary/scary-pumpkin-fire.webm)
  scary-6-normal75              StingerPlate blend 'normal' @ 0.6: the Bear Markets look of scary-6 (same plate + sound)

Source of every number: the scout study of Bear Markets 0:00-1:50 (read from the Premiere project, verified on the
render; nothing after 1:50 used), its Corner Pin exports and effect dumps, and the Finzar .prfpset (its "Nice Camera
Shake" keyframes are identical to the Bear Markets instance). The shakes are the Swiftly Studio 850 "Motion Shake
Optics - 2x / - 3x" presets (the 2 s rows motion-shake-optics-2x / -3x carry their first 2.08 s; Bear Markets held
them 5.4 / 2.7 / 3.3 s on Mike's face, so the long rows carry the whole master).

What this script does (idempotent; re-run any time):
  --ingest-shake <dir>   copies the two 60 s Corner Pin exports (motion-shake-optics-{2x,3x}-60s-cornerpin.json) into
                         the lib layout as compact masters, after checking them against the inline 2 s rows (their
                         first 53 keys must match) and the rows' lens curvature.
  --ingest-pumpkin <mov> transcodes the 4K ProRes 4444 alpha source (PREMULTIPLIED on black; a fit against the Bear
                         Markets render picked premultiplied + linear-light compositing) ONCE to a 1920x1080 30 fps VP9
                         WebM with alpha, UNPREMULTIPLIED (the browser composites straight alpha), frames 0-305 (the
                         Bear Markets span 0-10.167 s + 1 frame), no audio (the source has none).
  default                measures the assets (shake: per-key edge coverage through the engine's lens model, hard-fail
                         on any exposed edge; pumpkin: per-frame alpha coverage at the 113 % / y +15 px placement,
                         hard-fail on a plate without alpha), reads scary-6's row, builds the five rows and merges them
                         into library.json BY ID (replaced in place, never touching another row; the same JS-compatible
                         serializer as _build-scary-rows.py, round trip asserted byte-identical before writing).
  --report               prints the measurements, writes nothing.
Re-run AFTER _build-scary-rows.py if that one changes scary-6 (scary-6-normal75 copies its cut). (`_enrich-meta.js`,
deleted 2026-11-27, rewrote every row's meta: never restore and run it.)

Usage (from the repo root):
  python video-creation/assets/transitions/_build-bearmarkets-rows.py --ingest-shake <study>/data --ingest-pumpkin "<...>/evil-pumpkin-with-fire-2022-08-04-16-48-37-utc.mov"
  python video-creation/assets/transitions/_build-bearmarkets-rows.py
  python video-creation/assets/transitions/_build-bearmarkets-rows.py --report

The work is in the modules beside this file, one job each (order D3-2). This file knows the paths, runs the programs,
prints, and stops the build:
  bearmarkets_study.py             the study's numbers: the shakes, the mirror punch's keyframes, the pumpkin's timing
  bearmarkets_shake_ingest.py      a Corner Pin export, checked, as the text of a master
  bearmarkets_shake_measure.py     what a master does to the picture
  bearmarkets_pumpkin_measure.py   what the plate covers, laid as its row lays it
  bearmarkets_rows.py              the five rows
  bearmarkets_merge.py             the five rows among the catalog's
  js_json.py, comp_grid.py         JSON as JavaScript writes it; the 30 fps, 1080p frame grid
"""
import argparse
import io
import json
import subprocess
import sys
from pathlib import Path
from typing import NoReturn

from bearmarkets_merge import check_merged, merge_rows
from bearmarkets_pumpkin_measure import measure_plate
from bearmarkets_rows import normal75_row, pumpkin_row, punch_row, shake_row
from bearmarkets_shake_ingest import check_inline_row, export_corners, master_text, read_export
from bearmarkets_shake_measure import border_through_lens, motion_of, read_master, tightest_margin
from bearmarkets_study import PUMPKIN_FRAMES, SHAKES
from comp_grid import COMP_FPS
from js_json import js_dump
from transition_types import BuiltRow, ParsedRow, PumpkinMeasure, RunText, ShakeMeasure

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = Path(__file__).resolve().parent                       # video-creation/assets/transitions
LIB_JSON = HERE / "library.json"
SHAKE_DIR = HERE / "lib" / "shake"
PUMPKIN = HERE / "lib" / "scary" / "scary-pumpkin-fire.webm"
DOC_NOTE = (" BEAR MARKETS 5 (added 2026-10-25, _build-bearmarkets-rows.py, the transitions Mike's 2022 video "
            "'044 Bear Markets' used): motion-shake-optics-2x-long / -3x-long (MotionShake + the full 60 s Corner Pin "
            "masters in lib/shake/), zoom-mirror-punch-in (MirrorZoomPunch, the Finzar Nice Camera Shake preset), "
            "scary-pumpkin-fire (AlphaPlate, the transparent jack-o-lantern fire plate lib/scary/scary-pumpkin-fire.webm), "
            "scary-6-normal75 (StingerPlate blend normal 0.6, the Bear Markets look of scary-6).")
VP9_CRF = 24


def die(msg: str) -> NoReturn:
    print(f"BEAR MARKETS BUILD FAIL: {msg}", file=sys.stderr)
    sys.exit(1)


def run(cmd: list[str], binary: bool = False) -> str | bytes:
    kw: RunText = {} if binary else {"text": True, "encoding": "utf-8", "errors": "replace"}
    r = subprocess.run(cmd, capture_output=True, **kw)
    if r.returncode != 0:
        err = r.stderr if not binary else r.stderr.decode("utf-8", "replace")
        die(f"command failed ({r.returncode}): {' '.join(map(str, cmd))}\n{err[-2000:]}")
    return r.stdout


def load_lib():
    raw = LIB_JSON.read_bytes()
    doc = json.loads(raw.decode("utf-8"))
    return raw, doc


# ------------------------------------------------------------------ ingest: shakes
def shake_path(n: str) -> Path:
    return SHAKE_DIR / f"motion-shake-optics-{n}-60s.json"


def ingest_shake(src_dir: Path, rows_by_id: dict[str, ParsedRow]):
    SHAKE_DIR.mkdir(parents=True, exist_ok=True)
    for n, (preset, _) in SHAKES.items():
        src = src_dir / f"motion-shake-optics-{n}-60s-cornerpin.json"
        d = read_export(src, preset, die)
        corners = export_corners(d, src.name, die)
        row = rows_by_id.get(f"motion-shake-optics-{n}")
        if not row:
            die(f"library row motion-shake-optics-{n} missing (the 2 s row the long one extends)")
        worst = check_inline_row(row["params"], d["lens_curvature"], corners, src.name, die)
        dst = shake_path(n)
        dst.write_text(master_text(n, preset, d["lens_curvature"], d.get("corner_data_md5"), corners, worst),
                       encoding="utf-8", newline="\n")
        print(f"  ingested {dst.relative_to(HERE)} ({dst.stat().st_size / 1e3:.0f} KB, inline-row match {worst:.6f})")


# ------------------------------------------------------------------ ingest: pumpkin
def ingest_pumpkin(src: Path):
    if not src.is_file():
        die(f"pumpkin source missing: {src}")
    PUMPKIN.parent.mkdir(parents=True, exist_ok=True)
    tmp = PUMPKIN.with_suffix(".tmp.webm")
    # scale in the source's premultiplied space (lanczos weights sum to 1, so YUV scaling = RGB scaling), then to
    # planar RGB + alpha (BT.709 limited -> full), UNpremultiply, back to BT.709 limited 4:2:0 + alpha for VP9
    vf = ("scale=1920:1080:flags=lanczos,"
          "scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=gbrap16le,"
          "unpremultiply=inplace=1,"
          "scale=out_color_matrix=bt709:out_range=tv,format=yuva420p")
    run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-map", "0:v:0", "-frames:v", str(PUMPKIN_FRAMES), "-an",
         "-vf", vf, "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", str(VP9_CRF),
         "-row-mt", "1", "-threads", "16", "-deadline", "good", "-cpu-used", "2", "-auto-alt-ref", "0",
         "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
         str(tmp)])
    tmp.replace(PUMPKIN)
    print(f"  ingested {PUMPKIN.relative_to(HERE)} ({PUMPKIN.stat().st_size / 1e6:.1f} MB, VP9 alpha, "
          f"{PUMPKIN_FRAMES} frames)")


# ------------------------------------------------------------------ measure: shakes
def measure_shake(n: str, rows_by_id: dict[str, ParsedRow]) -> ShakeMeasure:
    path = shake_path(n)
    d, C = read_master(path, die)
    k = float(rows_by_id[f"motion-shake-optics-{n}"]["params"]["lensK"])
    if k != d["lensCurvature"]:
        die(f"{path.name}: lens curvature {d['lensCurvature']} != the 2 s row's {k}")
    motion = motion_of(C)
    worst, worst_t = tightest_margin(C, d["keyStep"], *border_through_lens(k))
    if worst <= 0:
        die(f"{path.name}: an edge would be exposed at t = {worst_t:.2f} s ({worst:.1f} px)")
    return {
        "n": n, "keys": d["keys"], "dur": d["durationSeconds"], "lensK": k, "kb": path.stat().st_size / 1e3,
        **motion, "edge_margin": worst, "edge_t": worst_t,
    }


# ------------------------------------------------------------------ measure: pumpkin
def measure_pumpkin() -> PumpkinMeasure:
    return measure_plate(PUMPKIN, run, die)


# ------------------------------------------------------------------ merge
def merge(rows: list[BuiltRow]) -> tuple[int, int, bool]:
    raw, doc = load_lib()
    if js_dump(doc).encode("utf-8") != raw:
        die("library.json does not round-trip byte-identically through the JS-compatible serializer; "
            "refusing to write (it would reformat other rows)")
    old = doc["transitions"]
    merged = merge_rows(old, rows)
    doc["transitions"] = merged
    if DOC_NOTE.strip() not in doc["$doc"]:
        doc["$doc"] = doc["$doc"] + DOC_NOTE
    check_merged(old, merged, die)
    out = js_dump(doc).encode("utf-8")
    LIB_JSON.write_bytes(out)
    return len(old), len(merged), raw != out


def main():
    assert __doc__ is not None   # the module docstring above; -OO strips it and this assert alike
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--ingest-shake", help="folder holding motion-shake-optics-{2x,3x}-60s-cornerpin.json (the study exports)")
    ap.add_argument("--ingest-pumpkin", help="the 4K ProRes 4444 alpha source evil-pumpkin-with-fire-...-utc.mov")
    ap.add_argument("--report", action="store_true", help="print the measurements, write nothing")
    a = ap.parse_args()
    _, doc = load_lib()
    by_id = {r["id"]: r for r in doc["transitions"]}
    if a.ingest_shake:
        ingest_shake(Path(a.ingest_shake), by_id)
    if a.ingest_pumpkin:
        ingest_pumpkin(Path(a.ingest_pumpkin))
    sm = {n: measure_shake(n, by_id) for n in SHAKES}
    pm = measure_pumpkin()
    s6 = by_id.get("scary-6")
    if not s6 or s6.get("engine") != "StingerPlate":
        die("library row scary-6 (StingerPlate) missing: run _build-scary-rows.py first")
    print(f"\n{'shake':6} {'keys':>5} {'dur s':>6} {'lensK':>6} {'tx px':>6} {'ty px':>6} {'roll':>5} {'overscan':>8} {'edge margin':>12} {'KB':>5}")
    for n, m in sm.items():
        print(f"{n:6} {m['keys']:>5} {m['dur']:>6} {m['lensK']:>6g} {m['tx']:>6.0f} {m['ty']:>6.0f} {m['rot']:>5.2f} {(m['scale'] - 1) * 100:>7.2f}% {m['edge_margin']:>7.1f} px@{m['edge_t']:.2f}s {m['kb']:>5.0f}")
    print(f"\npumpkin plate: {pm['frames']} frames, {pm['mb']:.1f} MB, md5 {pm['md5']}, alpha {pm['alpha_min']}-{pm['alpha_max']}; "
          f"window {pm['win']} f, swap frame {pm['swap']} (cut {pm['cut']}), swap {pm['flash_vs_cut_s']:+.2f} s from the TransitionClip cut frame")
    cov = pm["cov"]
    print("  opaque share (alpha > 0.95) at 113 % / y +15: " + " · ".join(f"+{f / COMP_FPS:.1f}s {cov[f] * 100:.0f}%" for f in (0, 21, 30, 45, 57, 63, 90, 150, 240, 270, pm['swap'], pm['win'] - 1)))
    print(f"  first frame >= 90 %: {pm['first90']} (+{(pm['first90'] or 0) / COMP_FPS:.2f} s), max {pm['cov_max'] * 100:.1f} %")
    if a.report:
        return
    rows = [shake_row(sm["2x"], "2x"), shake_row(sm["3x"], "3x"), punch_row(), pumpkin_row(pm), normal75_row(s6)]
    n_old, n_new, changed = merge(rows)
    print(f"\nBEAR MARKETS BUILD OK: {len(rows)} rows merged into {LIB_JSON.name} ({n_old} -> {n_new} rows{'' if changed else ', file unchanged'})")


if __name__ == "__main__":
    main()
