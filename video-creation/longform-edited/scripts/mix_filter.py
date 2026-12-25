"""mix_filter.py: puts the filter text of a mix together: every layer, the voice, their sum, and the end of it."""
from __future__ import annotations

from collections.abc import Sequence

from mix_layers import Layer


def filter_text(layers: Sequence[Layer], vo_pad: float, volume: str | None, total: float, mtotal: float, peak_ceiling: float) -> str:
    """ffmpeg's filter graph for a video of `total` seconds whose voice is input 1. `volume` = the voice's volume expression;
    `mtotal` = the second the music is placed up to; `peak_ceiling` in dBFS, 0 = no limiter."""
    chains = [layer.chain for layer in layers]
    vo_in = "[1:a]"
    if vo_pad:
        chains.append(f"[1:a]apad=whole_dur={total:.3f}[vop]")
        vo_in = "[vop]"
    if volume is not None:
        chains.append(f"{vo_in}volume='{volume}':eval=frame[vog]")
        vo_in = "[vog]"
    mix = vo_in + "".join(layer.label for layer in layers) + f"amix=inputs={1 + len(layers)}:normalize=0:duration=first"
    if mtotal > total:   # trimmed hold: the music runs past the video's end, so fade the cut (0.2 s, after the last word)
        mix += f"[am];[am]afade=t=out:st={max(0.0, total - 0.2):.3f}:d=0.2"
    if peak_ceiling:   # the final sum through a brick-wall limiter (4x oversampled peak detection via aresample)
        lim = 10 ** (peak_ceiling / 20)
        mix += f"[apre];[apre]aresample=192000,alimiter=limit={lim:.4f}:attack=1:release=50:level=disabled,aresample=48000"
    return ";".join([*chains, mix + "[ao]"])
