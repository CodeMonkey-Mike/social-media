#!/usr/bin/env python
"""
build_timeline.py: write the timeline module of an ai-engineering explainer video.

Measures each chunk mp3 with ffprobe, lays the chunks out one after the other with a 0.35 s gap (the same gap
stitch_narration.py puts into audio/full-narration.mp3, so muxing that one file is frame-exact), and writes
<the Remotion repo>/src/<module>.ts with <PREFIX>_FPS / _VO_END / _TAIL / _DURATION_FRAMES / _CHUNKS.
Run it again whenever a chunk is re-rolled.

  <project>/tts-chunks.json   [{ "file": "chunk-01.mp3", "text": "..." }, ...]   the order and the names
  <project>/audio/<file>      the voiced chunks; one that is missing gets an ESTIMATED length (words / 2.8,
                              at least 8 s) and the file's second line says how many were estimated

Usage:
  python video-creation/ai-engineering/skills/remotion-explainer-build/build_timeline.py \
      "<media/<video> folder>" --module saveTokensTimeline --prefix ST
  python .../build_timeline.py "<project>" --module x --prefix X --out <file.ts>    # write somewhere else

Python port of build-timeline.js (2026-12-05). The JS was a template copied into every project's scripts/ and
edited there (MODULE, PREFIX); this is the one shared copy and the project supplies the two names. The file it
writes is the same character for character, apart from the script's name on the first line.
"""
import argparse
import io
import json
import math
import re
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import TypedDict

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if isinstance(sys.stderr, io.TextIOWrapper):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

GAP = 0.35    # seconds of silence between chunks; stitch_narration.py imports this one
TAIL = 1.6    # seconds the last container holds after the voice ends
FPS = 30

sys.path.append(str(Path(__file__).resolve().parents[4] / "scripts"))
from sibling_repos import remotion_dir  # noqa: E402
REMOTION_SRC = remotion_dir() / "src"   # its own repo since 2026-12-09 (was video-creation/remotion)

NAME_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
DIGITS_RE = re.compile(r"[0-9]+")
LEADING_NUMBER_RE = re.compile(r"\s*([0-9]+\.?[0-9]*(?:[eE][-+]?[0-9]+)?|\.[0-9]+(?:[eE][-+]?[0-9]+)?)")
# What JavaScript's \s matches, so the word count of an estimate is the one the JS made.
JS_SPACE_RE = re.compile("[\t\n\v\f\r    -     　﻿]+")


class Row(TypedDict):
    """One chunk on the timeline: its start in seconds, its mp3 and its container PNG."""
    start: float
    audio: str
    visual: str


def to_fixed3(x: float) -> float:
    """JS `+x.toFixed(3)`: three decimals, a tie going up (Python's round() sends a tie to the even digit)."""
    return float(Decimal(x).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))


def js_round(x: float) -> int:
    """JS Math.round: the nearest whole number, a tie going up."""
    floor = math.floor(x)
    return floor + 1 if x - floor >= 0.5 else floor


def js_num(x: float) -> str:
    """How JavaScript prints a number inside a string: 15.182, 85.87, and 0 (not 0.0)."""
    return str(int(x)) if x == int(x) else repr(float(x))


def probe(mp3: Path) -> float | None:
    """The file's duration in seconds, or None when ffprobe cannot give a positive number."""
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                              str(mp3)], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    m = LEADING_NUMBER_RE.match(out)
    d = float(m.group(1)) if m else float("nan")
    return d if math.isfinite(d) and d > 0 else None


def build(chunks: list[dict[str, str]], audio: Path) -> tuple[list[Row], float, int, int, list[str]]:
    """-> (rows, vo_end, duration_frames, estimated, unreadable files)."""
    durations, estimated, unreadable = [], 0, []
    for c in chunks:
        f = audio / c["file"]
        d = probe(f) if f.exists() else None
        if d is None:
            if f.exists():
                unreadable.append(c["file"])
            estimated += 1
            d = max(8, len(JS_SPACE_RE.split(c["text"])) / 2.8)
        durations.append(d)

    rows, t = [], 0
    for c, d in zip(chunks, durations):
        start = t
        t += d + GAP
        number = DIGITS_RE.search(c["file"])
        if not number:
            sys.exit(f"no number in the chunk file name {c['file']!r} (it names the container PNG)")
        rows.append({"start": to_fixed3(start), "audio": f"audio/{c['file']}",
                     "visual": f"render-assets/container-{number.group()}.png"})
    vo_end = to_fixed3(t - GAP)
    return rows, vo_end, js_round((vo_end + TAIL) * FPS), estimated, unreadable


def render(prefix: str, rows: list[Row], vo_end: float, duration_frames: int, estimated: int) -> str:
    note = f"{estimated} ESTIMATED (mp3 missing)." if estimated else "all durations measured from real mp3s."
    lines = "\n".join(f"  {{ start: {js_num(r['start'])}, audio: '{r['audio']}', visual: '{r['visual']}' }},"
                      for r in rows)
    return (f"// AUTO-GENERATED by build_timeline.py — do not hand-edit.\n// {note}\n"
            f"export const {prefix}_FPS = {FPS};\n"
            f"export const {prefix}_VO_END = {js_num(vo_end)};\n"
            f"export const {prefix}_TAIL = {js_num(TAIL)};\n"
            f"export const {prefix}_DURATION_FRAMES = {duration_frames};\n"
            f"export const {prefix}_CHUNKS: {{ start: number; audio: string; visual: string }}[] = [\n"
            f"{lines}\n];\n")


def main() -> int:
    ap = argparse.ArgumentParser(description="Write the Remotion timeline module of an explainer video.")
    ap.add_argument("project", help="the video's folder (it holds tts-chunks.json and audio/)")
    ap.add_argument("--module", required=True, help="timeline module name, e.g. saveTokensTimeline")
    ap.add_argument("--prefix", required=True, help="export prefix, e.g. ST")
    ap.add_argument("--out", help="write this .ts file instead of <the Remotion repo>/src/<module>.ts")
    args = ap.parse_args()
    for label, value in (("--module", args.module), ("--prefix", args.prefix)):
        if not NAME_RE.fullmatch(value):
            ap.error(f"{label} must be a plain name (letters, digits, underscore): {value!r}")

    project = Path(args.project).resolve()
    chunks_file = project / "tts-chunks.json"
    if not chunks_file.is_file():
        ap.error(f"no tts-chunks.json in {project}")
    chunks = json.loads(chunks_file.read_text(encoding="utf-8"))
    out_ts = Path(args.out).resolve() if args.out else REMOTION_SRC / f"{args.module}.ts"

    rows, vo_end, duration_frames, estimated, unreadable = build(chunks, project / "audio")
    out_ts.write_bytes(render(args.prefix, rows, vo_end, duration_frames, estimated).encode("utf-8"))
    if unreadable:
        print(f"WARNING: ffprobe could not measure {', '.join(unreadable)}: their lengths are ESTIMATED "
              "(is ffprobe on the PATH? is the mp3 whole?)", file=sys.stderr)
    print(f"wrote {out_ts} — {len(rows)} chunks, VO_END {js_num(vo_end)}s, {duration_frames} frames "
          f"@{FPS}, estimated:{estimated}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
