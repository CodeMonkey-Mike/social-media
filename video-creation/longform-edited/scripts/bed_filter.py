"""bed_filter.py: the ffmpeg filter chain of one bed: its part of the file, its loop, its fades, its level and its place."""
from __future__ import annotations

import math

from mix_types import Bed


def has_region(b: Bed) -> bool:
    """Does the bed name a region to loop?"""
    return b.get("loop_in") is not None and b.get("loop_out") is not None


def bed_chain(k: int, b: Bed, file_len: float) -> str:
    """The filter chain for one resolved bed. REMIX LOOP (music.md section LOOP, Mike 2026-10-06): when the bed names a
    bar-aligned region loop_in/loop_out (file seconds), the region is repeated with aloop as many times as the span
    needs (N extra passes) and the file's real ending stays in place; nothing restarts from the top. A right-aligned
    bed (align_end) sheds the surplus from its head so the ending lands on the span end; any other bed sheds it from
    the tail. Legacy rows with cover=loop and no region keep the old whole-file restart (the input gets -stream_loop).
    A region's passes and trims are also written into the bed (`loop_resolved`), for the side file and the dry run."""
    length = b["t_end"] - b["t_start"]
    g = 10 ** (b["gain_db"] / 20)
    expr = f"{g:.6f}"
    for au in b["automation"]:
        mlt = 10 ** (au["rel_db"] / 20)
        r = max(0.05, au["ramp"])
        f = f"clip((t-{au['start']:.3f})/{r:.3f},0,1)*clip(({au['end']:.3f}-t)/{r:.3f},0,1)"
        expr += f"*(1+({mlt:.6f}-1)*{f})"
    fo_st = max(0.0, length - b["fade_out"])
    tail = ((f"afade=t=in:st=0:d={b['fade_in']:.3f}," if b["fade_in"] > 0 else "")
            + f"afade=t=out:st={fo_st:.3f}:d={b['fade_out']:.3f},volume='{expr}':eval=frame,"
            f"adelay={int(round(b['t_start'] * 1000))}|{int(round(b['t_start'] * 1000))}[m{k}]")
    li, lo = b.get("loop_in"), b.get("loop_out")
    if li is not None and lo is not None:
        src_in = b["source_in"]
        avail = max(0.0, file_len - src_in)
        reps = 0 if avail + 0.01 >= length else int(math.ceil((length - avail) / (lo - li)))
        total = avail + reps * (lo - li)
        head = max(0.0, total - length) if b.get("align_end") else 0.0
        b["loop_resolved"] = {"loop_in": li, "loop_out": lo, "extra_passes": reps, "head_trim": round(head, 3),
                              "tail_trim": round(0.0 if b.get("align_end") else max(0.0, total - length), 3)}
        loop = (f"aloop=loop={reps}:size={int(round((lo - li) * 48000))}:start={int(round((li - src_in) * 48000))},"
                if reps > 0 else "")
        return (f"[{k}:a]atrim=start={src_in:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
                f"{loop}atrim=start={head:.3f}:end={head + length:.3f},asetpts=PTS-STARTPTS," + tail)
    return (f"[{k}:a]atrim=start={b['source_in']:.3f}:end={b['source_in'] + length:.3f},asetpts=PTS-STARTPTS,"
            f"aformat=sample_rates=48000:channel_layouts=stereo," + tail)
