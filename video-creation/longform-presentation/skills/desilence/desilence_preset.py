"""longform-presentation desilence PRESET: the track's standing silence definition, pinned IN CODE.

THE POLICY (Mike, 2026-10-13; tail pad widened 2026-10-14):
  * A pause >= MIN_SIL = 0.8 s is dead air and is cut. Anything shorter is natural cadence and stays
    whole (a presenter's beats cluster at 0.6-0.8 s; 800 ms sits just above that cluster, so it takes
    the dead air and leaves the delivery alone).
  * Every cut pause keeps PAD_TAIL = 0.2 s AFTER the sentence that ends it and PAD_HEAD = 0.1 s BEFORE
    the sentence that starts next, so sentences land 0.3 s apart, never back-to-back. The tail pad is the
    wider one on purpose: a word-final release after a closure (the k+s of "banks", the j of "age") is a
    short island the detector folds into the silence, and on history-of-crypto such releases measured
    up to 55 ms past the old 0.1 s tail pad (7 of 273 cuts); 0.2 s covers every measured case with
    margin (Mike heard the endings clipped, 2026-10-14).
  * ONE zone, no intro/body split.
  * DECK LECTURES (format 1, an input under media/deck-lecture/) get their own defaults (Mike, 2026-11-08, after
    the 300 ms residual read "too fast" on Crypto vs. The Traditional Financial System): the same 0.8 s
    min-silence, DECK_PAD_TAIL 0.3 + DECK_PAD_HEAD 0.2 = 0.5 s between sentences, and DECK_SLIDE_PAUSE 0.9 s
    kept in a cut pause that holds a slide change (found in the picture). Formats 2 and 4 keep 0.2 + 0.1.
  * FACE SCENES of a scripted standard video (2026-11-22, ../script/script.md "Face scenes"): when the project's
    SCRIPT.md has `[FACE]` lines, the full-camera scenes are found in the picture (../script/face_scenes.py) and every
    pause between the first and the last word of a face scene is KEPT (the canonical tool's --keep-face-pauses rule,
    Mike lets-get-rich 2026-10-31: "the face scenes are intentional"; a silence over 2.5 s is still dead air and is cut
    down to 0.45 s). Automatic, no flag; --no-face-pauses turns it off.

This file holds NO detection or cutting logic. Detection (dual-threshold -57/-52 dBFS RMS, 80 ms
blip-absorb), the 8 ms declick and the frame-locked trim/atrim/concat render are all imported from the
ONE canonical tool, video-creation/skills/desilencer/scripts/desilence.py (read desilencer.md first).
This wrapper exists so the track default lives in code rather than prose (a knob that lives only in a
doc drifts the moment context rolls off: the shorts lane's 0.95 incident, 2026-08-11). It:
  1. pins MIN_SIL / PAD_TAIL / PAD_HEAD and banners any override loudly (the invocation is the deviation's record);
  2. always writes the cut/keep map beside the output (source coords; the keep joins are the natural
     sentence boundaries if a comp ever needs jump-cut anchors);
  3. runs the desilencer skill's swallowed-speech QA on the planned cuts and the A/V drift check on
     the rendered file;
  4. brings the EDIT of a desilence-only video (media/desilence-only/, no later step) to YouTube's level, or fails
     (video-creation/skills/loudness/loudness.md, 2026-12-28); any other EDIT keeps the recording's level;
  5. --dry-run previews the cut list + QA without rendering (about a minute on a 10 min file).

Usage (paths are arguments; run from anywhere):
  python video-creation/longform-presentation/skills/desilence/desilence_preset.py "media/<format>/<project>/<master>.mkv"
      -> media/<format>/<project>/<project> EDIT.mp4  (+ <project> EDIT.map.json); <project> = the folder name
  ... --out "media/<format>/<project>/<name>.mp4"   explicit output (the map goes beside it as <name>.map.json)
  ... --dry-run                            plan + QA only, no render
  ... --min-sil 0.6 --pad-tail 0.15 --pad-head 0.05
                                           an explicit DEVIATION (Mike's call; bannered, never the new default)
  ... --slide-pause 0.9                   a cut pause holding a slide change keeps 0.9 s of air (detected from the
                                           picture; a change inside speech is reported only). DEFAULT ON for a
                                           deck lecture (media/deck-lecture/), --slide-pause 0 turns it off
  ... --no-face-pauses                    a scripted video with `[FACE]` lines: do not protect the face-scene pauses
  ... --nvenc [--bps 2M]                   the canonical tool's NVENC proxy path (capped at 2.5 Mbps) instead
                                           of the default libx264 crf 18; crf 18 is the deliverable quality
                                           for on-screen text, NVENC is for proxies only

Input: the recording to tighten: "<project> DEFUMBLED.mp4" (Phase 1, crf 18) or the master .mkv directly when
the take needed no defumble; the crf 18 EDIT is the one lossy generation (no LOW BPS working copy on this
track, recycled 2026-10-13). Defumble FIRST if the take needs it (video-creation/skills/defumbler/defumbler.md);
this pass cuts silence only.
A >10 min encode is launched detached (visible console + log) and polled; never as a tracked
background task (OS-level memory kills take those down mid-render and leave a moov-less file).

Timeline note: the rendered EDIT runs a few ms longer per join than the map's cumulative keep lengths (the
video side of a join rounds up to the next frame and the concat pads the audio with silence to match; measured
+1.7 s over 273 joins on history-of-crypto). Cue work therefore runs on a transcript OF THE EDIT, never on the
map's arithmetic.
"""
import argparse, json, os, subprocess, sys, time
from pathlib import Path
from typing import Any

MIN_SIL = 0.8        # s: a pause this long or longer is dead air -> cut
PAD_TAIL = 0.2       # s kept AFTER the sentence that ends a cut pause (word-final releases live here)
PAD_HEAD = 0.1       # s kept BEFORE the sentence that starts after it -> 0.3 s residual between sentences
DECK_PAD_TAIL = 0.3     # deck lectures (media/deck-lecture/): 0.5 s residual between sentences
DECK_PAD_HEAD = 0.2
DECK_SLIDE_PAUSE = 0.9  # deck lectures: air kept at a slide change
SPEECH_FLAG = 0.10   # s of > AUD_TH audio inside a planned cut that flags it (desilencer.md QA)

HERE = os.path.dirname(os.path.abspath(__file__))
CANON_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "..", "skills", "desilencer", "scripts"))
sys.path.insert(0, CANON_DIR)
import desilence as d  # noqa: E402  the ONE silence tool; nothing here re-implements it
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "script")))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skills" / "loudness"))
from youtube_level import level_or_stop  # noqa: E402


def script_has_face(folder: str) -> str | None:
    """The project's SCRIPT.md (in the input's folder or up to two folders above it: the input may sit in spine/ or
    raw/) has `[FACE]` lines -> its path, else None."""
    import script_common as SC
    cur = folder
    for _ in range(3):
        sp = os.path.join(cur, "SCRIPT.md")
        if os.path.isfile(sp):
            with open(sp, encoding="utf-8") as f:
                lines = SC.parse(f.read())["lines"]
            return sp if any(e["tag"] == "FACE" for e in lines) else None
        cur = os.path.dirname(cur)
    return None


def tc(t: float) -> str:
    m, s = divmod(max(0.0, t), 60)
    return f"{int(m)}:{s:05.2f}"


def stream_dur(p: str, kind: str) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", f"{kind}:0", "-show_entries",
         "stream=duration", "-of", "csv=p=0", p]).decode().strip().rstrip(",")
    return float(out) if out else float("nan")


def qa_swallowed(lv: list[tuple[float, float]], cuts: list[tuple[float, float]]) -> list[tuple[float, float, float, float]]:
    """desilencer.md QA: longest run of > AUD_TH audio inside each planned cut; flag >= SPEECH_FLAG."""
    flags = []
    for a, b in cuts:
        run = best = 0.0
        peak = -100.0
        for t, v in lv:
            if a <= t < b:
                run = run + d.WIN if v > d.AUD_TH else 0.0
                best = max(best, run)
                peak = max(peak, v)
        if best >= SPEECH_FLAG:
            flags.append((a, b, best, peak))
    return flags


SLIDE_FPS, SLIDE_W, SLIDE_H = 5, 96, 54   # slide-change scan: tiny grayscale frames, 5 per second
SLIDE_DIFF = 2.5     # mean abs luma change over 0.4 s that marks a slide transition (fades measure 4-7, a still slide < 0.3)


def slide_changes(src: str) -> list[float]:
    """Times where the deck changes slide (deck screen captures only). The deck fades/slides between slides
    over ~0.5-1 s, which a frame-to-frame scene score misses; a 0.4 s-apart luma diff on tiny frames catches it.
    Marks within 2 s are one transition; its time is the fade's start."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-an", "-vf",
                          f"fps={SLIDE_FPS},scale={SLIDE_W}:{SLIDE_H},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, SLIDE_H, SLIDE_W).astype(np.float32)
    diff = np.abs(fr[2:] - fr[:-2]).mean(axis=(1, 2))
    out = []
    for i in np.nonzero(diff > SLIDE_DIFF)[0]:
        t = i / SLIDE_FPS
        if not out or t - out[-1][1] > 2.0:
            out.append([t, t])
        else:
            out[-1][1] = t
    return [round(a, 2) for a, _ in out]


def widen_at_slides(cuts: list[tuple[float, float]], regs: list[list[Any]], changes: list[float], pad_tail: float, pad_head: float, slide_pause: float) -> tuple[list[tuple[float, float]], list[tuple[float, str, float]]]:
    """A cut pause that holds a slide change keeps slide_pause of air instead of pad_tail + pad_head: the extra
    is split evenly between the end of the old slide's last sentence and the start of the new one's first.
    Returns (cuts, report rows). A change inside speech or inside an uncut (< min-sil) pause is reported, untouched."""
    extra = max(0.0, slide_pause - (pad_tail + pad_head)) / 2
    sils = [(s, e) for typ, s, e in regs if typ == "sil"]
    out, rows, hit = [], [], set()
    for a, b in cuts:
        cs = [c for c in changes if a - pad_tail - 0.05 <= c <= b + pad_head + 0.05]
        if cs:
            hit.update(cs)
            na, nb = a + extra, b - extra
            rows.append((cs[0], "widened", (b - a) - max(0.0, nb - na)))
            if nb - na > 0.02:
                out.append((na, nb))
        else:
            out.append((a, b))
    for c in changes:
        if c not in hit:
            sil = next(((s, e) for s, e in sils if s - 0.05 <= c <= e + 0.05), None)
            rows.append((c, f"uncut pause {(sil[1]-sil[0])*1000:.0f} ms, left as is" if sil
                         else "during speech, left as is", 0.0))
    return out, sorted(rows)


def is_the_deliverable(src: str) -> bool:
    """A recording under media/desilence-only/ gets nothing after this pass: the EDIT is what Mike uploads."""
    return "desilence-only" in Path(src).parts


def finish(src: str, out: str) -> None:
    """The EDIT that is uploaded as it is goes to YouTube's level. Every other EDIT still gets Enhance Speech, cards or
    music, and the tool that makes its FINAL does it there, once."""
    if is_the_deliverable(src):
        level_or_stop(Path(out))
    print("out =", out)


def main() -> None:
    ap = argparse.ArgumentParser(
        description="longform-presentation desilence preset (wraps the canonical desilencer)")
    ap.add_argument("src", help="recording to tighten (<project> DEFUMBLED.mp4, or the master .mkv when no defumble was needed)")
    ap.add_argument("--out", default=None, help='default: "<folder>/<folder name> EDIT.mp4"')
    ap.add_argument("--min-sil", type=float, default=None,
                    help=f"DEVIATION only; the preset is {MIN_SIL}s")
    ap.add_argument("--pad-tail", type=float, default=None,
                    help=f"DEVIATION only; the preset keeps {PAD_TAIL}s (deck lectures {DECK_PAD_TAIL}s) after the sentence before a cut")
    ap.add_argument("--pad-head", type=float, default=None,
                    help=f"DEVIATION only; the preset keeps {PAD_HEAD}s (deck lectures {DECK_PAD_HEAD}s) before the sentence after a cut")
    ap.add_argument("--slide-pause", type=float, default=None,
                    help=f"a cut pause that holds a SLIDE CHANGE keeps this much air (s) instead of the pad residual; "
                         f"deck lectures default to {DECK_SLIDE_PAUSE}, 0 = off")
    ap.add_argument("--no-face-pauses", action="store_true",
                    help="a scripted video with [FACE] lines: cut face-scene pauses like any other (default: keep them)")
    ap.add_argument("--dry-run", action="store_true", help="plan + QA, no render")
    ap.add_argument("--nvenc", action="store_true", help="NVENC proxy encode instead of libx264 crf 18")
    ap.add_argument("--bps", default="2M", help="NVENC target bitrate (only with --nvenc)")
    args = ap.parse_args()

    src = os.path.abspath(args.src)
    if not os.path.isfile(src):
        sys.exit(f"no such file: {src}")
    folder = os.path.dirname(src)
    project = os.path.basename(folder)
    out = os.path.abspath(args.out) if args.out else os.path.join(folder, f"{project} EDIT.mp4")
    map_out = os.path.splitext(out)[0] + ".map.json"
    if os.path.abspath(out) == src:
        sys.exit("output would overwrite the input")

    deck = "deck-lecture" in os.path.normpath(src).split(os.sep)
    d_tail, d_head = (DECK_PAD_TAIL, DECK_PAD_HEAD) if deck else (PAD_TAIL, PAD_HEAD)
    d_slide = DECK_SLIDE_PAUSE if deck else None
    kind = "deck-lecture preset" if deck else "longform-presentation preset"
    min_sil = MIN_SIL if args.min_sil is None else args.min_sil
    pad_tail = d_tail if args.pad_tail is None else args.pad_tail
    pad_head = d_head if args.pad_head is None else args.pad_head
    slide_pause = d_slide if args.slide_pause is None else (args.slide_pause or None)
    deviation = not (args.min_sil is None and args.pad_tail is None and args.pad_head is None
                     and args.slide_pause is None)
    if not deviation:
        print(f"{kind}: min-silence {min_sil*1000:.0f} ms, residual "
              f"{(pad_tail+pad_head)*1000:.0f} ms ({pad_tail*1000:.0f} ms kept after the sentence, "
              f"{pad_head*1000:.0f} ms before the next)"
              + (f", {slide_pause*1000:.0f} ms at a slide change" if slide_pause else "")
              + ", one zone  [longform-presentation/skills/desilence/desilence.md]")
    else:
        print("=" * 78)
        print(f"DEVIATION from the {kind} ({MIN_SIL*1000:.0f} ms / "
              f"{d_tail*1000:.0f}+{d_head*1000:.0f} ms pads"
              + (f" / {d_slide*1000:.0f} ms slide pause" if d_slide else "")
              + f"): running min-silence {min_sil*1000:.0f} ms, "
              f"tail pad {pad_tail*1000:.0f} ms, head pad {pad_head*1000:.0f} ms, slide pause "
              f"{'off' if not slide_pause else f'{slide_pause*1000:.0f} ms'}.")
        print("A deviation is Mike's explicit per-video call; this banner is its record. "
              "It never becomes the default.")
        print("=" * 78)
    if not (0.15 <= min_sil <= 3.0):
        sys.exit(f"--min-sil {min_sil}s is outside the sane 0.15-3.0 s range")
    if not (0.0 <= pad_tail and 0.0 <= pad_head and pad_tail + pad_head < min_sil):
        sys.exit(f"pads {pad_tail}+{pad_head}s must be >= 0 and together below the min-silence ({min_sil:.2f}s)")

    total = d.dur(src)
    vid = d.has_video(src)
    t0 = time.time()
    print(f"analyzing {os.path.basename(src)} ({tc(total)}) ...")
    lv: list[tuple[float, float]] = d.levels(src)
    regs: list[list[Any]] = d.regions(lv)
    cuts: list[tuple[float, float]] = d.zone_cuts(regs, float("inf"), min_sil, min_sil, pad_tail, pad_head)
    slide_rows = []
    if slide_pause:
        if not (pad_tail + pad_head <= slide_pause < min_sil * 4):
            sys.exit(f"--slide-pause {slide_pause}s must be >= the residual and sane")
        changes = slide_changes(src)
        cuts, slide_rows = widen_at_slides(cuts, regs, changes, pad_tail, pad_head, slide_pause)
        print(f"slide changes: {len(changes)} found; a cut pause holding one keeps {slide_pause*1000:.0f} ms")
        for c, what, given in slide_rows:
            print(f"  {tc(c)}  {what}" + (f" (+{given:.2f}s kept)" if given else ""))
    face_wins, face_kept = [], []
    script_face = script_has_face(folder)
    if script_face and vid:
        import face_scenes as FS
        face_wins = FS.detect(src)
        if args.no_face_pauses:
            print(f"face scenes: {len(face_wins)} found; --no-face-pauses, their pauses are cut like any other")
        else:
            face_kept = d.face_inner_spans(face_wins, regs)
            cuts = d.protect_cuts(cuts, face_kept)
            print(f"face scenes ({os.path.basename(script_face)} has [FACE] lines): {len(face_wins)} full-camera window(s) "
                  f"found, every pause inside them kept (over {d.FACE_PAUSE_MAX} s cut to {d.FACE_PAUSE_KEEP} s): "
                  + (", ".join(f"{tc(a)}-{tc(b)}" for a, b in face_wins) or "NONE, check the recording"))
    keeps, removed = d.complement(cuts, total)
    n_sil = sum(1 for r in regs if r[0] == "sil")
    print(f"{len(cuts)} of {n_sil} pauses are >= {min_sil*1000:.0f} ms -> {removed:.1f}s removed, "
          f"{tc(total)} -> {tc(total - removed)}  ({len(keeps)} keeps)  [{time.time()-t0:.0f}s]")
    if cuts:
        big = max(cuts, key=lambda c: c[1] - c[0])
        print(f"biggest cut {tc(big[0])} - {tc(big[1])} ({big[1]-big[0]:.1f}s)")

    with open(map_out, "w", encoding="utf-8") as f:
        json.dump({"src": src, "out": out,
                   "preset": {"min_sil": min_sil, "pad_tail": pad_tail, "pad_head": pad_head,
                              "residual": pad_tail + pad_head, "deviation": deviation,
                              "slide_pause": slide_pause, "deck_lecture": deck},
                   "slide_changes": [[round(c, 2), what] for c, what, _ in slide_rows],
                   "face_windows": [[round(a, 3), round(b, 3)] for a, b in face_wins],
                   "face_pauses_kept": [[round(a, 3), round(b, 3)] for a, b in face_kept],
                   "src_total": total, "removed": removed, "out_total": total - removed,
                   "cuts": [[round(a, 3), round(b, 3)] for a, b in sorted(cuts)],
                   "keeps": [[round(a, 3), round(b, 3)] for a, b in keeps]}, f, indent=1)
    print("map ->", map_out)

    flags = qa_swallowed(lv, cuts)
    if flags:
        print(f"QA swallowed-speech: {len(flags)} cut(s) hold >= {SPEECH_FLAG*1000:.0f} ms above "
              f"{d.AUD_TH:.0f} dB:")
        for a, b, run, peak in flags:
            kind = "SPEECH-LEVEL, inspect" if peak > -35 else "faint (breath-level), fine"
            print(f"  {tc(a)} - {tc(b)}: {run*1000:.0f} ms, peak {peak:.1f} dB -> {kind}")
    else:
        print("QA swallowed-speech: none (no cut holds speech-level audio)")

    if args.dry_run:
        print("DRY RUN: no render.")
        return
    if not cuts:
        print("nothing to cut; no render.")
        return

    mode = f"nvenc {args.bps}" if args.nvenc else "libx264 crf 18"
    transport = "batched" if len(keeps) > d.RENDER_BATCH_AUTO else "single pass"
    print(f"rendering -> {out}  ({mode}, {transport})")
    t1 = time.time()
    d.render(src, keeps, out, vid, args.bps, args.nvenc, True)
    od = d.dur(out)
    delta = od - (total - removed)
    tol = len(keeps) / 30.0   # every join may run to the next video frame (33 ms); measured ~6 ms avg
    print(f"DONE  {tc(total)} -> {tc(od)}  (plan {tc(total - removed)}, delta {delta:+.2f}s "
          f"{'= join frame-rounding, OK' if -0.05 <= delta <= tol else 'CHECK'}; up to {tol:.2f}s expected)  "
          f"[{(time.time()-t1)/60:.1f} min]")
    if vid:
        vd, ad = stream_dur(out, "v"), stream_dur(out, "a")
        drift = abs(vd - ad) * 1000
        print(f"A/V  video {vd:.2f}s / audio {ad:.2f}s, drift {drift:.0f} ms -> "
              f"{'OK' if drift < 50 else 'CHECK (>50 ms)'}")
    finish(src, out)


if __name__ == "__main__":
    main()
