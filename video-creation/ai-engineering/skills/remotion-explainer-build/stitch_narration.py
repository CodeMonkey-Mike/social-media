#!/usr/bin/env python
"""
stitch_narration.py: join an explainer video's chunk mp3s into audio/full-narration.mp3.

Takes the chunk order from <project>/tts-chunks.json and concatenates <project>/audio/<file> with a 0.35 s gap
between chunks (one sync-safe ffmpeg filter_complex). The gap is build_timeline.py's GAP, imported from it, so
the stitched track and the timeline cannot drift apart. This is the review and mux track.

Usage:
  python video-creation/ai-engineering/skills/remotion-explainer-build/stitch_narration.py "<media/<video> folder>"

Python port of stitch-narration.js (2026-12-05): the same ffmpeg command, so the same mp3. The JS was a
template copied into every project's scripts/; this is the one shared copy. It names every missing chunk at
once (the JS stopped at the first).
"""
import argparse
import io
import json
import subprocess
import sys
from pathlib import Path

from build_timeline import GAP

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def filter_graph(n: int) -> str:
    """Resample every input to 44.1 kHz, put GAP seconds of silence between neighbours, concat the lot."""
    parts = [f"[{i}:a]aresample=44100[a{i}]" for i in range(n)]
    parts += [f"aevalsrc=0:d={GAP}:s=44100[s{g}]" for g in range(1, n)]
    seq = "".join(f"[a{i}]" + (f"[s{i + 1}]" if i < n - 1 else "") for i in range(n))
    return ";".join(parts) + ";" + seq + f"concat=n={2 * n - 1}:v=0:a=1[out]"


def main() -> int:
    ap = argparse.ArgumentParser(description="Join the chunk mp3s into audio/full-narration.mp3.")
    ap.add_argument("project", help="the video's folder (it holds tts-chunks.json and audio/)")
    args = ap.parse_args()

    project = Path(args.project).resolve()
    chunks_file = project / "tts-chunks.json"
    if not chunks_file.is_file():
        ap.error(f"no tts-chunks.json in {project}")
    audio = project / "audio"
    out = audio / "full-narration.mp3"
    order = [c["file"] for c in json.loads(chunks_file.read_text(encoding="utf-8"))]
    if not order:
        sys.exit("tts-chunks.json lists no chunks")
    missing = [f for f in order if not (audio / f).exists()]
    if missing:
        sys.exit("missing " + ", ".join(missing))

    cmd = ["ffmpeg", "-loglevel", "error"]
    for f in order:
        cmd += ["-i", str(audio / f)]
    cmd += ["-filter_complex", filter_graph(len(order)), "-map", "[out]",
            "-c:a", "libmp3lame", "-q:a", "2", "-y", str(out)]
    subprocess.run(cmd, check=True)
    print("built", out, "from", len(order), "chunks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
