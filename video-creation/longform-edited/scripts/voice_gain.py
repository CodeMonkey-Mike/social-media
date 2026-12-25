"""voice_gain.py: raises Mike's voice, and lowers the clips that are spliced into it to the raised voice."""
from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from mix_meter import window_lufs
from mix_types import ClipMatch


def match_clips(vo: Path, clip_win: Sequence[tuple[float, float]], voice_db: float) -> list[ClipMatch]:
    """Measure the voice without its clips, then each clip -> what each clip is lowered by (never raised). [] when there is no
    clip, or the voice can't be measured."""
    voice_l = window_lufs(vo, exclude=clip_win) if clip_win else None
    if voice_l is None:
        return []
    clip_match: list[ClipMatch] = []
    target = voice_l + (voice_db or 0.0)
    for c0, c1 in clip_win:
        cl = window_lufs(vo, c0, c1)
        gdb = min(0.0, round(target - cl, 2)) if cl is not None else 0.0
        clip_match.append({"window": [c0, c1], "clip_lufs": cl, "target_lufs": round(target, 2), "gain_db": gdb})
        print(f"clip match {c0:.2f}-{c1:.2f}: clip {cl} LUFS, raised voice {target:.1f} LUFS -> {gdb:+.2f} dB")
    return clip_match


def volume_expr(voice_db: float, clip_win: Sequence[tuple[float, float]], clip_match: Sequence[ClipMatch]) -> str | None:
    """The voice's volume over time, as ffmpeg's `volume` filter reads it. None = it stays as it is."""
    if not (voice_db or any(c["gain_db"] for c in clip_match)):
        return None
    g = 10 ** ((voice_db or 0.0) / 20)
    expr = f"{g:.5f}"
    for c0, c1 in clip_win:   # nested if(): each clip window gets its own matched gain (unity when not matched)
        cg = next((10 ** (c["gain_db"] / 20) for c in clip_match if c["window"] == [c0, c1]), 1.0)
        expr = f"if(between(t,{c0:.3f},{c1:.3f}),{cg:.5f},{expr})"
    return expr
