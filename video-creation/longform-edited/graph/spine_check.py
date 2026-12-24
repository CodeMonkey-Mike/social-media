"""spine_check.py: judges a spine file, a film made in the longform graph's spine stage.

spine_check() gives the reason to refuse a file, or None. The spine stage asks it about every film an agent makes (compress
judges its own proxy), and so does the step that puts Mike's enhanced sound back. What is known about a film comes from
ffprobe (media_probe.py).
"""
from collections.abc import Sequence
from pathlib import Path
from typing import Optional

from media_probe import ffprobe_values, probe_duration


def _av_end_drift(path: Path) -> Optional[float]:
    """Signed A/V end drift in seconds (video end minus audio end, start_time + duration per stream)."""
    v = ffprobe_values(path, "stream=start_time,duration")
    try:
        nums = [float(x) if x not in ("N/A", "") else 0.0 for x in v]
        if len(nums) >= 4:
            return (nums[0] + nums[1]) - (nums[2] + nums[3])
        return nums[0] - nums[1]
    except Exception:
        return None


def _av_ok(path: Path, tol: float = 0.06, ref: Optional[Path] = None):
    """A/V drift = do the two streams END together (start_time + duration per stream), not "are the two
    duration fields equal". An NVENC encode with B-frames gives the video an edit-list start offset of about
    one frame while the AAC audio starts at 0 and carries up to a frame of end padding; comparing raw
    durations adds those two artifacts and failed a perfectly synced spine by 3 ms (every-job coarse
    desilence, 2026-10-06: video 0.023 + 1143.058, audio 0 + 1143.122, ends 40 ms apart, durations 63 ms).
    With `ref` (the step's INPUT), only the drift the step ADDED is judged: a camera master whose audio already
    ends 66 ms before its video passes that gap down every step, and failing the defumbler for it was a false
    FAIL (inference 2026-10-26: source 66 ms, defumbled 72 ms, 63 joins added 6 ms).
    A file whose OWN drift is within `tol` always passes: a step that RE-SYNCS an inherited offset is not drift
    (only-18-months-left 2026-10-26: the proxy carried +56 ms, the defumbler re-synced it to +10 ms, the final
    spine ended at -34 ms; judged against the proxy that read as 90 ms "added" and failed a synced spine)."""
    d = _av_end_drift(path)
    if d is None:
        return True
    if abs(d) <= tol:
        return True
    base = _av_end_drift(ref) if ref is not None and Path(ref).is_file() else 0.0
    return abs(d - (base or 0.0)) <= tol


def _length(path: Optional[Path]) -> Optional[float]:
    """The film's length, or None when there is no film to compare with or ffprobe can't tell."""
    return probe_duration(path) if path is not None else None


def _wrong_rate(rates: Sequence[str]) -> Optional[str]:
    if rates and rates[0] not in ("30/1", "30000/1000"):
        return f"fps {rates[0]} (expected 30/1; comp-build.md section 1)"
    return None


def _added_drift(path: Path, source: Optional[Path]) -> Optional[str]:
    if not _av_ok(path, ref=source):
        return "A/V duration drift over 60 ms (beyond what its input already carried)"
    return None


def _not_shorter(d: float, ref: Optional[float]) -> Optional[str]:
    if ref and d >= ref:
        return f"{d:.1f}s is not shorter than its input {ref:.1f}s"
    return None


def _other_length(d: float, ref: Optional[float]) -> Optional[str]:
    if ref and abs(d - ref) > 0.05:
        return f"{d:.2f}s != input {ref:.2f}s (blackout paints, never cuts)"
    return None


def _missing_sidecar(sidecars: Sequence[Path]) -> Optional[str]:
    for sc in sidecars:
        if not Path(sc).is_file():
            return f"sidecar missing: {Path(sc).name}"
    return None


def spine_check(out_path: Path, shorter_than: Optional[Path] = None, same_as: Optional[Path] = None,
                sidecars: Sequence[Path] = (), drift_ref: Optional[Path] = None) -> Optional[str]:
    """The first reason to refuse the file, in this order, or None. A reason that shows ends the look: nothing after it is
    asked of ffprobe."""
    d = probe_duration(out_path)
    if not d:
        return "unreadable / zero duration"
    return (_wrong_rate(ffprobe_values(out_path, "stream=r_frame_rate"))
            or _added_drift(out_path, drift_ref or shorter_than or same_as)
            or _not_shorter(d, _length(shorter_than))
            or _other_length(d, _length(same_as))
            or _missing_sidecar(sidecars))
