"""
desilence.py — CANONICAL silence removal for ALL tracks (shorts, longform-edited, longform-presentation).

This is the ONE place silence detection lives. Read `desilencer/desilencer.md` before using it.

METHOD (FIXED — Mike's Audition workflow, validated 2026-05-23; do NOT change the thresholds):
  - Dual-threshold level detector on per-20 ms RMS (via ffmpeg astats), NOT single-threshold
    `silencedetect` (that is peak-sensitive and a tiny lip-click/breath onset spiking to ~-40 dB
    fools it into thinking a clean -65 dB pause is "audio"). silencedetect is BANNED for cut edges.
  - silence < -57 dBFS, audio > -52 dBFS (5 dB hysteresis). A word's decaying tail stays audible
    down to ~-55 dB, so it is correctly KEPT (above -57) and never clipped.
  - min-audio 250 ms: an audio blip shorter than this (click, lip-smack, breath onset) is absorbed
    into the surrounding silence, so it cannot protect a pause from being cut.
  - DECLICK every join: 8 ms audio fade-in/out on each kept segment -> every splice lands at zero
    amplitude -> no pop. (NOT padding; it does not extend kept audio or change pacing.)
  - Video + audio are cut on the SAME keep-spans (one filter_complex, trim+atrim+concat) so they
    stay frame-locked. Works on audio-only inputs too.

WHAT IS A PARAMETER (per Mike): the MIN-SILENCE DURATION — how long a quiet gap must be before it
gets cut. He routinely asks for 200 ms, 600 ms, etc. Single value via --min-sil, OR two zones via
--split/--sil-pre/--sil-post (e.g. tight 200 ms intro, looser 600 ms body). The -57/-52 thresholds
are the METHOD and are NOT exposed as a knob (dialing them hot is what clips words).

Usage:
  # single zone, 600 ms
  python desilence.py in.mp4 --out out.mp4 --min-sil 0.6
  # two zones: 200 ms before 18s, 600 ms after
  python desilence.py in.mp4 --out out.mp4 --split 18 --sil-pre 0.2 --sil-post 0.6
  # the same, and the intro keeps its own pads: 50 ms a side before 18s, 100 ms a side after
  python desilence.py in.mp4 --out out.mp4 --split 18 --sil-pre 0.2 --sil-post 0.6 --pad 0.1 --pad-pre 0.05
  # export the cut/keep map so a downstream editor can remap its cue times
  python desilence.py in.mp4 --out out.mp4 --min-sil 0.6 --map-out map.json

RENDER TRANSPORT (2026-08-02, method UNCHANGED): the original single filtergraph
(every keep-span as a trim/atrim branch into one concat) is O(spans x frames) and
STALLED live on an hour-long livestream (878 spans: ~17% output in ~110 min, ffmpeg
pegged on one core — what-if-1000x Lane 1). Above RENDER_BATCH_AUTO spans the render
now runs in seek-windowed BATCHES: each batch input-seeks its window, applies the
IDENTICAL trim/atrim + 8 ms afade declick graph (times shifted), encodes with the
IDENTICAL codec params, and the parts are concat-demuxer stream-copied. Same cut
points, same fades, same output — different transport. Small files (shorts, chapter
files) still take the original single-pass path, byte-for-byte the same behavior.
--render-batch N forces a batch size (testing); 0 = auto. Also stdout is now
line-buffered so long renders stream progress instead of buffering it silently.
"""
import argparse, json, os, re, subprocess, sys, io
from typing import Any
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace",
                              line_buffering=True)

# FIXED METHOD CONSTANTS — do not expose as CLI knobs (see module docstring).
#   MIN_AUD = blip-absorb ceiling: an audio island shorter than this is treated as a click/lip-smack
#   and folded into the surrounding silence. MUST stay BELOW the shortest real word (~120 ms) or it
#   eats words: the shorts tool's 0.25 swallowed short words like "for"/"to" when they sat between two
#   pauses (silverscript, 2026-06-13 — "for two years" became "two years"). 0.08 absorbs true clicks
#   (<60 ms) while preserving every real word.
SIL_TH, AUD_TH, MIN_AUD, WIN = -57.0, -52.0, 0.08, 0.02
FADE = 0.008  # 8 ms declick fade at each kept-segment edge
# Batched-render thresholds (transport only, see header). Auto-batch above 60 spans;
# 40 spans/window keeps each part's filtergraph tiny and each render seconds long.
RENDER_BATCH_AUTO, RENDER_BATCH_SIZE = 60, 40


def dur(p: str) -> float:
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]
    ).decode().strip())


def has_video(p: str) -> bool:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
         "stream=codec_type", "-of", "csv=p=0", p]).decode().strip()
    return "video" in out


def levels(f: str) -> list[tuple[float, float]]:
    """Per-WIN (20 ms) RMS level in dBFS via ffmpeg astats -> [(t, rms_db), ...]."""
    n = int(round(44100 * WIN))
    r = subprocess.run(
        ["ffmpeg", "-i", f, "-af",
         f"aresample=44100,asetnsamples=n={n}:p=0,astats=metadata=1:reset=1,ametadata=print",
         "-f", "null", "-"], capture_output=True, text=True)
    ts = [float(x) for x in re.findall(r'pts_time:([\d.]+)', r.stderr)]
    vs = [(-100.0 if x in ('-inf', 'nan') else float(x))
          for x in re.findall(r'lavfi\.astats\.Overall\.RMS_level=(-?[\d.]+|-inf|nan)', r.stderr)]
    m = min(len(ts), len(vs))
    return [(ts[i], vs[i]) for i in range(m)]


def coalesce(regs: list[list[Any]]) -> list[list[Any]]:
    out: list[list[Any]] = []
    for typ, s, e in regs:
        if out and out[-1][0] == typ:
            out[-1][2] = e
        else:
            out.append([typ, s, e])
    return out


def regions(lv: list[tuple[float, float]]) -> list[list[Any]]:
    """Hysteresis state machine -> [['aud'|'sil', s, e], ...]. Short audio blips (< MIN_AUD)
    are absorbed into silence so clicks/breath-onsets can't protect a pause. NO min-silence
    collapse here — which silences to actually CUT is a zone decision made by the caller."""
    if not lv:
        return []
    regs: list[list[Any]] = []
    st = 'sil'
    start = lv[0][0]
    for t, v in lv:
        if st == 'sil' and v > AUD_TH:
            regs.append(['sil', start, t]); st = 'aud'; start = t
        elif st == 'aud' and v < SIL_TH:
            regs.append(['aud', start, t]); st = 'sil'; start = t
    regs.append([st, start, lv[-1][0] + WIN])
    for r in regs:                       # absorb tiny audio blips (clicks/lip-smacks)
        if r[0] == 'aud' and (r[2] - r[1]) < MIN_AUD:
            r[0] = 'sil'
    return coalesce(regs)


def face_windows(src: str, total: float) -> list[tuple[float, float]]:
    """The NON-black picture spans = the FACE windows of a cover-blacked spine (cover-blackout paints every
    COVER beat black, so black = cover). ffmpeg blackdetect (>= 0.1 s black, pixel threshold 0.10); a face
    sliver under 0.1 s is ignored. Used by --pad-cover-only."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-an", "-vf", "blackdetect=d=0.1:pix_th=0.10",
                        "-f", "null", "-"], capture_output=True, text=True)
    black = [(float(a), float(b)) for a, b in
             re.findall(r"black_start:([\d.]+)\s+black_end:([\d.]+)", r.stderr)]
    face, cur = [], 0.0
    for a, b in sorted(black):
        if a - cur > 0.1:
            face.append((cur, a))
        cur = max(cur, b)
    if total - cur > 0.1:
        face.append((cur, total))
    return face


def zone_pads(pad: float, pad_head: float | None, pad_pre: float | None,
              pad_head_pre: float | None) -> tuple[tuple[float, float], tuple[float, float]]:
    """The (tail, head) pads of the zone BEFORE --split and of the zone after it. --pad-head defaults to --pad,
    --pad-pre to --pad (no pads of its own: one pair for the whole file) and --pad-head-pre to --pad-pre."""
    if pad_head is None:
        pad_head = pad
    if pad_pre is None:
        pre = (pad, pad_head if pad_head_pre is None else pad_head_pre)
    else:
        pre = (pad_pre, pad_pre if pad_head_pre is None else pad_head_pre)
    return pre, (pad, pad_head)


def zone_cuts(regs: list[list[Any]], split: float, sil_pre: float, sil_post: float, pad: float,
              pad_head: float | None = None, face: list[tuple[float, float]] | None = None,
              pad_pre: float | None = None, pad_head_pre: float | None = None) -> list[tuple[float, float]]:
    """For each SILENCE region, cut it if it is >= the zone's min-silence. Keep shorter gaps
    (natural cadence). pad leaves a sliver of silence AFTER the word that ends the region (the tail
    pad); pad_head leaves one BEFORE the word that starts the next (default = pad, symmetric).
    Default 0 — declick handles clicks, so no pad is needed for a clean join. The -57 floor itself
    never cuts into a word tail, but a word-final release after a closure (the k+s of "banks", the
    j of "age") is a < 80 ms island that MIN_AUD folds into the silence: measured on
    history-of-crypto (2026-10-14) such releases spill up to 55 ms past a 100 ms tail pad, so a
    track that cares about word endings runs a 200 ms tail pad (longform-presentation preset).
    face = FACE windows (--pad-cover-only, Mike 2026-10-19): a pad is kept only on COVER picture, so the tail
    pad is dropped when the cut starts inside a face window and the head pad when it ends inside one (a face
    scene gets the plain cut, exactly as with pad 0).
    pad_pre / pad_head_pre = the pads of the zone BEFORE split, when the intro keeps a different residual from
    the body (Mike, kitchen 2026-12-19: 50 ms in the intro, 100 ms after it); a region belongs to the zone its
    START is in, exactly as for the min-silence. Left out, both zones use pad / pad_head."""
    pre_pads, post_pads = zone_pads(pad, pad_head, pad_pre, pad_head_pre)
    pads = {True: pre_pads, False: post_pads}   # keyed by: the region starts before the split
    mins = {True: sil_pre, False: sil_post}
    faces = face or []

    def in_face(t: float) -> bool:
        return any(fa <= t < fz for fa, fz in faces)

    cuts: list[tuple[float, float]] = []
    for typ, s, e in regs:
        if typ != 'sil':
            continue
        tail, head = pads[s < split]
        if (e - s) >= mins[s < split]:
            a = s + (0.0 if in_face(s) else tail)
            b = max(a, e - (0.0 if in_face(e) else head))
            if b - a > 0.02:
                cuts.append((a, b))
    return cuts


FACE_PAUSE_MAX = 2.5    # a held silence longer than this inside a face scene is dead air, not delivery
FACE_PAUSE_KEEP = 0.45  # what is left of it (half after the word before, half before the word after)


def face_inner_spans(face: list[tuple[float, float]] | None, regs: list[list[Any]],
                     max_pause: float | None = FACE_PAUSE_MAX, keep: float = FACE_PAUSE_KEEP) -> list[tuple[float, float]]:
    """--keep-face-pauses (Mike, lets-get-rich 2026-10-31: "the face scenes are intentional"): for every FACE window,
    the span from its FIRST audio onset to its LAST audio end. Every pause between the first and the last spoken word
    of a face scene is his delivery (a point at the screen, a beat before the payoff) and is never cut; the dead air
    BEFORE the first word and AFTER the last word inside the window is the gap between lines and is cut as usual.
    CAP (Mike, lets-get-rich draft 2026-11-01: "the video is dead for 10 seconds. We need to cut that all out"): a silence
    longer than `max_pause` inside the span is NOT delivery (a 10.5 s read of the screen survived the protection); it is
    left out of the protected span except `keep / 2` on each side, so the cut takes it down to `keep`. Measured on
    lets-get-rich: every intentional face pause was 0.9 s or less. max_pause None/0 = protect everything (the old rule)."""
    spans = []
    for fa, fz in face or []:
        aud = [(s, e) for typ, s, e in regs if typ == 'aud' and e > fa and s < fz]
        if aud:
            a, b = max(fa, aud[0][0]), min(fz, aud[-1][1])
            if b > a:
                cur = a
                for typ, s, e in regs:
                    if max_pause and typ == 'sil' and s >= a and e <= b and e - s > max_pause:
                        spans.append((cur, s + keep / 2))
                        cur = e - keep / 2
                spans.append((cur, b))
    return spans


def protect_cuts(cuts: list[tuple[float, float]], spans: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Subtract the protected spans from every cut; a remnant under 20 ms is dropped."""
    out = []
    for a, b in cuts:
        pieces = [(a, b)]
        for pa, pb in spans:
            nxt = []
            for x, y in pieces:
                if pb <= x or pa >= y:
                    nxt.append((x, y))
                    continue
                if pa > x:
                    nxt.append((x, pa))
                if pb < y:
                    nxt.append((pb, y))
            pieces = nxt
        out += [(x, y) for x, y in pieces if y - x > 0.02]
    return out


def complement(cuts: list[tuple[float, float]], total: float) -> tuple[list[tuple[float, float]], float]:
    keeps, cur = [], 0.0
    removed = 0.0
    for a, b in sorted(cuts):
        if a > cur:
            keeps.append((cur, a))
        removed += max(0.0, b - max(a, cur))
        cur = max(cur, b)
    if cur < total:
        keeps.append((cur, total))
    return keeps, removed


def _filter_script(keeps: list[tuple[float, float]], vid: bool, declick: bool | float, t0: float = 0.0) -> str:
    """The ONE trim/atrim(+afade declick)+concat graph, span times shifted by t0
    (0 for the single-pass path; the window start for a batched part)."""
    parts, labels = [], []
    for i, (a, b) in enumerate(keeps):
        seg = b - a
        ra, rb = a - t0, b - t0
        if vid:
            parts.append(f"[0:v]trim=start={ra:.3f}:end={rb:.3f},setpts=PTS-STARTPTS[v{i}];")
        af = f"[0:a]atrim=start={ra:.3f}:end={rb:.3f},asetpts=PTS-STARTPTS"
        if declick:
            fo = max(0.0, seg - FADE)
            af += f",afade=t=in:st=0:d={FADE},afade=t=out:st={fo:.3f}:d={FADE}"
        parts.append(af + f"[a{i}];")
        labels.append((f"[v{i}]" if vid else "") + f"[a{i}]")
    parts.append("".join(labels) + f"concat=n={len(keeps)}:v={1 if vid else 0}:a=1["
                 + ("outv][outa]" if vid else "outa]"))
    return "\n".join(parts)


def _encode_args(vid: bool, bps: str, nvenc: bool) -> list[str]:
    args: list[str] = []
    if vid:
        args += ["-map", "[outv]"]
        if nvenc:
            args += ["-c:v", "h264_nvenc", "-rc", "vbr", "-b:v", bps, "-maxrate", "2.5M",
                     "-bufsize", "4M", "-preset", "p5"]
        else:
            args += ["-c:v", "libx264", "-preset", "slow", "-crf", "18"]
    args += ["-map", "[outa]", "-c:a", "aac", "-b:a", "192k"]
    return args


def _ffmpeg_graph(in_args: list[str], src: str, fc_text: str, fc_path: str, enc_args: list[str], out: str) -> None:
    with open(fc_path, "w", encoding="utf-8") as f:
        f.write(fc_text)
    cmd = ["ffmpeg", "-y", *in_args, "-i", src, "-filter_complex_script", fc_path,
           *enc_args, out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    try:
        os.remove(fc_path)
    except OSError:
        pass
    if r.returncode != 0:
        print("FFMPEG FAIL:\n", r.stderr[-2000:]); sys.exit(1)


def render(src: str, keeps: list[tuple[float, float]], out: str, vid: bool, bps: str, nvenc: bool, declick: bool | float,
           batch: int = 0) -> None:
    n = len(keeps)
    enc = _encode_args(vid, bps, nvenc)
    size = batch if batch > 0 else (RENDER_BATCH_SIZE if n > RENDER_BATCH_AUTO else 0)
    if not size or n <= size:
        # single-pass path — unchanged behavior for shorts / chapter-length files
        _ffmpeg_graph([], src, _filter_script(keeps, vid, declick), out + ".filter.txt",
                      enc, out)
        return

    # batched path (see header): seek-windowed parts + stream-copy concat
    groups = [keeps[i:i + size] for i in range(0, n, size)]
    part_files = []
    try:
        for gi, g in enumerate(groups):
            w0, w1 = g[0][0], g[-1][1]
            part = f"{out}.part{gi:03d}.mp4"
            part_files.append(part)
            print(f"  render part {gi + 1}/{len(groups)}: {len(g)} spans, "
                  f"window {w0:.1f}s-{w1:.1f}s")
            _ffmpeg_graph(["-ss", f"{w0:.3f}", "-to", f"{w1 + 0.05:.3f}"], src,
                          _filter_script(g, vid, declick, t0=w0), part + ".filter.txt",
                          enc, part)
        lst = out + ".concat.txt"
        with open(lst, "w", encoding="utf-8") as f:
            for p in part_files:
                f.write("file '" + os.path.abspath(p).replace("\\", "/") + "'\n")
        r = subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                            "-c", "copy", "-fflags", "+genpts", out],
                           capture_output=True, text=True)
        try:
            os.remove(lst)
        except OSError:
            pass
        if r.returncode != 0:
            print("FFMPEG FAIL (concat):\n", r.stderr[-2000:]); sys.exit(1)
    finally:
        for p in part_files:
            try:
                os.remove(p)
            except OSError:
                pass


def parse_args() -> argparse.Namespace:
    """The command line. Two derived fields ride on the result: `any_pad` (some pad is set, in either zone) and
    `intro_pads` (the zone before --split was given pads of its own)."""
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-sil", type=float, default=0.25,
                    help="single-zone min silence to cut (sec). Default 0.25.")
    ap.add_argument("--split", type=float, default=None,
                    help="zone boundary (sec): before it use --sil-pre, after it --sil-post")
    ap.add_argument("--sil-pre", type=float, default=None, help="min silence before --split")
    ap.add_argument("--sil-post", type=float, default=None, help="min silence after --split")
    ap.add_argument("--pad", type=float, default=0.0,
                    help="silence to leave AFTER the word before each cut (sec; also before the next word "
                         "unless --pad-head); default 0")
    ap.add_argument("--pad-head", type=float, default=None,
                    help="silence to leave BEFORE the word after each cut (sec); default = --pad")
    ap.add_argument("--pad-pre", type=float, default=None,
                    help="with --split: the pad AFTER the word before each cut in the zone BEFORE the split (the "
                         "intro keeps its own residual); default = --pad")
    ap.add_argument("--pad-head-pre", type=float, default=None,
                    help="with --split: the pad BEFORE the word after each cut in the zone before the split; "
                         "default = --pad-pre")
    ap.add_argument("--pad-cover-only", action="store_true",
                    help="keep --pad/--pad-head only on COVER (black) picture; a cut edge inside a FACE window "
                         "(non-black, blackdetect) gets no pad. For cover-blacked longform-edited spines.")
    ap.add_argument("--keep-face-pauses", action="store_true",
                    help="never cut a pause between the first and the last spoken word of a FACE window (non-black, "
                         "blackdetect); the silence before the first word / after the last word is still cut. "
                         "For cover-blacked longform-edited spines whose face scenes are paced on purpose.")
    ap.add_argument("--face-pause-max", type=float, default=FACE_PAUSE_MAX,
                    help=f"with --keep-face-pauses: a face-scene silence LONGER than this is dead air and is cut down to "
                         f"{FACE_PAUSE_KEEP} s (default {FACE_PAUSE_MAX}; 0 = protect every pause)")
    ap.add_argument("--no-declick", action="store_true", help="disable 8 ms join fades (NOT advised)")
    ap.add_argument("--nvenc", action="store_true", help="use h264_nvenc --bps instead of libx264 crf18")
    ap.add_argument("--bps", default="2M")
    ap.add_argument("--map-out", default=None, help="write cut/keep JSON (source coords) for cue remap")
    ap.add_argument("--render-batch", type=int, default=0,
                    help="force batched-render window size (0 = auto: batch only above "
                         f"{RENDER_BATCH_AUTO} spans; transport only, method unchanged)")
    args = ap.parse_args()
    args.intro_pads = args.pad_pre is not None or args.pad_head_pre is not None
    if args.split is None and args.intro_pads:
        ap.error("--pad-pre / --pad-head-pre are the pads of the zone BEFORE --split: give --split")
    args.any_pad = bool(args.pad or args.pad_head or args.pad_pre or args.pad_head_pre)
    return args


def main():
    args = parse_args()

    if not os.path.isfile(args.src):
        print("no such file:", args.src); sys.exit(1)

    if args.split is not None:
        split = args.split
        pre = args.sil_pre if args.sil_pre is not None else args.min_sil
        post = args.sil_post if args.sil_post is not None else args.min_sil
    else:
        split, pre, post = float("inf"), args.min_sil, args.min_sil

    total = dur(args.src)
    vid = has_video(args.src)
    regs = regions(levels(args.src))
    face = None
    if (args.pad_cover_only and args.any_pad) or args.keep_face_pauses:
        if not vid:
            print("--pad-cover-only / --keep-face-pauses need a video stream (black = cover)"); sys.exit(1)
        face = face_windows(args.src, total)
    if args.pad_cover_only and args.any_pad:
        assert face is not None   # the branch above set it (or exited): same condition
        print(f"pad-cover-only: {len(face)} FACE window(s) get no pad: "
              + ", ".join(f"{a:.2f}-{b:.2f}" for a, b in face))
    cuts = zone_cuts(regs, split, pre, post, args.pad, args.pad_head,
                     face if args.pad_cover_only and args.any_pad else None, args.pad_pre, args.pad_head_pre)
    kept_face = []
    if args.keep_face_pauses:
        kept_face = face_inner_spans(face, regs, args.face_pause_max)
        cuts = protect_cuts(cuts, kept_face)
        print(f"keep-face-pauses: {len(kept_face)} protected span(s) keep every pause between the first and last word "
              f"(silences over {args.face_pause_max} s cut to {FACE_PAUSE_KEEP} s): "
              + ", ".join(f"{a:.2f}-{b:.2f}" for a, b in kept_face))
    keeps, removed = complement(cuts, total)

    zinfo = (f"zones: <{split}s>={pre*1000:.0f}ms / >={post*1000:.0f}ms"
             if split != float("inf") else f"min-sil {pre*1000:.0f}ms")
    zinfo += " | pads (tail, head) before / after the split: {} / {}".format(
        *zone_pads(args.pad, args.pad_head, args.pad_pre, args.pad_head_pre)) if args.intro_pads else ""
    print(f"src {total:.2f}s | {zinfo} | {len(cuts)} silence cuts = {removed:.1f}s removed "
          f"-> {len(keeps)} keeps {'(declicked)' if not args.no_declick else ''}")

    if args.map_out:
        with open(args.map_out, "w", encoding="utf-8") as f:
            json.dump({"src_total": total, "removed": removed, "out_total": total - removed,
                       "cuts": [[round(a, 3), round(b, 3)] for a, b in sorted(cuts)],
                       **({"pad_cover_only": True, "face_windows": [[round(a, 3), round(b, 3)] for a, b in face]}
                          if face is not None and args.pad_cover_only else {}),
                       **({"face_pauses_kept": [[round(a, 3), round(b, 3)] for a, b in kept_face]}
                          if args.keep_face_pauses else {}),
                       "keeps": [[round(a, 3), round(b, 3)] for a, b in keeps]}, f, indent=1)
        print("map ->", args.map_out)

    render(args.src, keeps, args.out, vid, args.bps, args.nvenc, not args.no_declick,
           batch=args.render_batch)
    od = dur(args.out)
    print(f"DONE  {total:.2f}s -> {od:.2f}s   out={args.out}")


if __name__ == "__main__":
    main()
