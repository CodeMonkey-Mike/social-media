"""Remove explicit time spans from a video (fumbles, false starts, dead takes) while keeping
A/V locked. Single-pass filter_complex (trim+atrim+concat), so audio and video cannot drift.
Cuts are the COMPLEMENT of the kept spans over [0, duration]. 8ms declick fades on every join.

DEFUMBLER RULE: every --cut span you pass here MUST start and end INSIDE a silence gap (use the
sil_before/sil_after from chunk_map's .json). Never pass a span whose edge lands on a spoken word —
that is what clips words. See defumbler.md.

Usage:
    python remove_spans.py "media/<file>.mp4" --out "media/<out>.mp4" \
        --cut 106.70-108.02 --cut 167.94-174.62 ...
    ... --crf 18        libx264 crf 18 instead of the default NVENC 2 Mbps proxy encode (deliverable
                       quality for on-screen text; longform-presentation uses this because the defumbled
                       file is the master its spotlight render takes the head/tail footage from)

AUDIO-ONLY input (a .wav, e.g. an Adobe Enhance Speech return; added 2026-11-28): the same atrim + declick +
concat graph without the video branch. A .wav --out is written as PCM 16-bit (no lossy generation); any
other extension keeps the AAC encode.
"""
import argparse, os, subprocess, sys


def dur(p: str):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", p]).decode().strip())


def stream_dur(p: str, kind: str):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", f"{kind}:0",
         "-show_entries", "stream=duration", "-of", "csv=p=0", p]).decode().strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cut", action="append", default=[], help="span to REMOVE, 'start-end' in seconds")
    ap.add_argument("--cuts-file", help="text file with one 'start-end' span per line (for large cut lists)")
    ap.add_argument("--bps", default="2M", help="NVENC target bitrate (default encode: h264_nvenc, capped 2.5M)")
    ap.add_argument("--crf", type=int, default=None,
                    help="encode with libx264 at this crf instead of NVENC (deliverable quality, e.g. 18 for "
                         "on-screen text; the longform-presentation track's choice when the cut file IS the "
                         "master for the head/tail of a spotlight render)")
    args = ap.parse_args()

    if not os.path.isfile(args.src):
        print("no such file:", args.src); sys.exit(1)
    total = dur(args.src)

    spans = list(args.cut)
    if args.cuts_file:
        with open(args.cuts_file, encoding="utf-8") as f:
            spans += [ln.strip() for ln in f if ln.strip() and "-" in ln]
    cuts = []
    for c in spans:
        a, b = c.split("-")
        cuts.append((float(a), float(b)))
    cuts.sort()
    removed = sum(b - a for a, b in cuts)

    keeps, cur = [], 0.0
    for a, b in cuts:
        if a > cur:
            keeps.append((cur, a))
        cur = max(cur, b)
    if cur < total:
        keeps.append((cur, total))

    print(f"src {total:.2f}s; removing {len(cuts)} span(s) totaling {removed:.2f}s -> {len(keeps)} keep spans")

    import json
    with open(args.out + ".spans.json", "w", encoding="utf-8") as f:
        json.dump({"src": args.src, "cuts": cuts, "keeps": keeps}, f, indent=1)

    vid = bool(subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=index",
         "-of", "csv=p=0", args.src]).decode().strip())
    parts, labels = [], []
    for i, (a, b) in enumerate(keeps):
        d = b - a
        fade = f",afade=t=in:st=0:d=0.008,afade=t=out:st={max(0.0, d - 0.008):.3f}:d=0.008" if d > 0.02 else ""
        if vid:
            parts.append(f"[0:v]trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS[v{i}];")
        parts.append(f"[0:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS{fade}[a{i}];")
        labels.append(f"[v{i}][a{i}]" if vid else f"[a{i}]")
    parts.append("".join(labels) + f"concat=n={len(keeps)}:v={1 if vid else 0}:a=1"
                 + ("[outv][outa]" if vid else "[outa]"))
    fc_path = args.out + ".filter.txt"
    with open(fc_path, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))

    venc = []
    if vid and args.crf is not None:
        venc = ["-c:v", "libx264", "-crf", str(args.crf), "-preset", "medium", "-pix_fmt", "yuv420p"]
    elif vid:
        venc = ["-c:v", "h264_nvenc", "-rc", "vbr", "-b:v", args.bps,
                "-maxrate", "2.5M", "-bufsize", "4M", "-preset", "p5"]
    aenc = (["-c:a", "pcm_s16le"] if args.out.lower().endswith(".wav")
            else ["-c:a", "aac", "-b:a", "128k"])
    print("encode:", " ".join(venc + aenc))
    r = subprocess.run(["ffmpeg", "-y", "-i", args.src,
                        "-filter_complex_script", fc_path]
                       + (["-map", "[outv]"] if vid else []) + ["-map", "[outa]"]
                       + venc + aenc + [args.out], capture_output=True, text=True)
    try: os.remove(fc_path)
    except OSError: pass
    if r.returncode != 0:
        print("FFMPEG FAIL:\n", r.stderr[-1800:]); sys.exit(1)

    od = dur(args.out)
    if vid:
        vd, ad = stream_dur(args.out, "v"), stream_dur(args.out, "a")
        print(f"DONE  {total:.2f}s -> {od:.2f}s   (video {vd:.2f}/audio {ad:.2f}, drift {abs(vd-ad)*1000:.0f}ms)")
    else:
        plan = sum(b - a for a, b in keeps)
        print(f"DONE  {total:.2f}s -> {od:.2f}s   (audio only; plan {plan:.2f}s, delta {(od-plan)*1000:+.0f}ms)")
    print(f"out={args.out}")


if __name__ == "__main__":
    main()
