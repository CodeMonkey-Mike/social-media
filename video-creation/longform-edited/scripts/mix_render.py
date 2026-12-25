"""mix_render.py: has ffmpeg lay the mix onto the video, the picture copied."""
from __future__ import annotations

import subprocess
from collections.abc import Sequence
from pathlib import Path

from mix_layers import Layer


def render(video: Path, vo: Path, layers: Sequence[Layer], fc: str, out: Path) -> str | None:
    """Run the filter text `fc` over the video, the voice and the layers into `out` -> None, or the last 1,500 letters of
    what ffmpeg said when it failed."""
    inputs = ["-i", str(video), "-i", str(vo)]          # 0 = picture, 1 = the VO (the spine's audio, or the video's own)
    for layer in layers:
        inputs += layer.inputs
    # the graph goes through a file: a video with many SFX rows passes Windows' 32 KB command line limit (WinError 206,
    # bullish-on-kaspa 2026-11-05, 24 beds + 111 sounds). `-/filter_complex` = ffmpeg 7+ "read this option's value from a file".
    fc_file = out.with_suffix(".filtergraph.txt")
    fc_file.write_text(fc, encoding="utf-8")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-/filter_complex", str(fc_file), "-map", "0:v", "-c:v", "copy", "-map", "[ao]",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    fc_file.unlink(missing_ok=True)
    # Python gives None for a message it can't decode (a curly quote in a file's name). The cut raises on it, as it must: a None
    # returned from here says that the mix worked
    return r.stderr[-1500:] if r.returncode != 0 else None
