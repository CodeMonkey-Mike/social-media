"""youtube_level.py: brings a finished video to YouTube's playback level, and says when one is not there (loudness.md).

  python video-creation/skills/loudness/youtube_level.py raise "<FINAL>.mp4" [more files]   # in place, picture copied
  python video-creation/skills/loudness/youtube_level.py check "<FINAL>.mp4" [more files]   # exit 1 when one is off

YouTube turns a loud video DOWN to about -14 LUFS and never turns a quiet one up, so a video delivered at -22 plays 8 dB
under everybody else's. One gain for the whole mix (the voice / music balance stays), then a limiter that holds the peaks
under the ceiling. A file that is already there is left alone, so running it twice is safe.
Machine lines: LOUDNESS PASS|FAIL file=<name> lufs=<L> peak=<P> · exit 0 = every file passes
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

TARGET = -14.0        # LUFS, integrated
TOLERANCE = 1.0       # a file within this of the target passes
CEILING_DB = -1.5     # the limiter's ceiling: room for YouTube's own re-encode
SILENT = -60.0        # under this there is nothing to raise


def level_filter(gain_db: float) -> str:
    """The whole mix up (or down) by one gain, its peaks held under the ceiling. Limited at 192 kHz: the peaks between samples count."""
    limit = 10 ** (CEILING_DB / 20)
    return (f"volume={gain_db:.2f}dB,aresample=192000,alimiter=limit={limit:.4f}:attack=5:release=80:level=disabled:latency=1,"
            "aresample=48000")


def measure(path: Path, audio_filter: str = "") -> tuple[float | None, float | None]:
    """(integrated LUFS, peak dBFS) of a file, as it is or through a filter. None where there is no sound to measure."""
    chain = f"{audio_filter},ebur128=peak=true" if audio_filter else "ebur128=peak=true"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", chain, "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    peak = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return (float(lufs[-1]) if lufs else None), (float(peak[-1]) if peak else None)


def level_fault(lufs: float | None) -> str | None:
    """What is wrong with a finished video's loudness, None when nothing is."""
    if lufs is None or lufs < SILENT:
        return "no sound to measure"
    if abs(lufs - TARGET) > TOLERANCE:
        return (f"loudness {lufs} LUFS, YouTube plays at {TARGET:.0f}: run `python video-creation/skills/loudness/youtube_level.py raise` "
                "on the file")
    return None


def gain_for(path: Path, lufs: float) -> float:
    """The gain that lands the file on the target THROUGH the limiter, which takes a little back on a peaky mix."""
    gain = TARGET - lufs
    for _ in range(3):
        got, _peak = measure(path, level_filter(gain))
        if got is None or abs(got - TARGET) <= 0.1:
            break
        gain += TARGET - got
    return gain


def raise_to_target(path: Path) -> str:
    """Bring a finished video to the target in place (the picture is copied) -> what was done, for the log."""
    lufs, _ = measure(path)
    fault = level_fault(lufs)
    if fault is None or lufs is None or lufs < SILENT:
        return f"loudness {lufs} LUFS: " + ("left as it is" if fault is None else "no sound to raise")
    gain = gain_for(path, lufs)
    tmp = path.with_name(path.stem + ".level.tmp" + path.suffix)
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(path), "-map", "0:v?", "-map", "0:a:0", "-c:v", "copy", "-af", level_filter(gain),
           "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", str(tmp)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"ffmpeg could not level {path.name}: {r.stderr[-800:]}")
    now, _ = measure(tmp)
    still = level_fault(now)
    if still:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"{path.name} did not reach the target, it is left as it was: {still}")
    tmp.replace(path)
    return f"loudness {lufs} -> {now} LUFS ({gain:+.1f} dB, peaks held under {CEILING_DB} dB)"


def level_for_youtube(path: Path) -> str | None:
    """What a delivery step calls: bring the finished video to the target, say so, then check it -> what is still wrong, or None."""
    try:
        print(f"LEVEL {path.name}: {raise_to_target(path)}", flush=True)
    except RuntimeError as e:
        return str(e)
    return level_fault(measure(path)[0])


def level_or_stop(path: Path) -> None:
    """For a script: the finished video at YouTube's level, or the script ends here with the reason."""
    if fault := level_for_youtube(path):
        sys.exit(f"FAIL loudness: {fault}")


def level_filter_to_match(quiet: Path, leveled: Path) -> str:
    """The filter that gives sound taken from the quiet recording the gain its leveled video got."""
    a, b = measure(quiet)[0], measure(leveled)[0]
    if a is None or b is None:
        sys.exit(f"FAIL loudness: no sound to measure in {quiet.name} or {leveled.name}")
    return level_filter(b - a)


def report(path: Path) -> bool:
    lufs, peak = measure(path)
    fault = level_fault(lufs)
    print(f"LOUDNESS {'FAIL' if fault else 'PASS'} file={path.name} lufs={lufs} peak={peak}" + (f"  ({fault})" if fault else ""))
    return fault is None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("do", choices=("raise", "check"))
    ap.add_argument("files", nargs="+", type=Path)
    a = ap.parse_args()
    missing = [str(f) for f in a.files if not f.is_file()]
    if missing:
        sys.exit("no such file: " + ", ".join(missing))
    if a.do == "raise":
        for f in a.files:
            print(f"{f.name}: {raise_to_target(f)}")
    sys.exit(0 if all([report(f) for f in a.files]) else 1)


if __name__ == "__main__":
    main()
