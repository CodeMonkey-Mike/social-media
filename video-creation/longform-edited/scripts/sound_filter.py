"""sound_filter.py: the ffmpeg filter chain of one sound: its part of the file, its fades, its level and its place."""
from __future__ import annotations

from mix_types import EventSound, TransitionSound
from sound_kinds import EVENT_KINDS, TRANSITION


def sound_chain(k: int, s: EventSound | TransitionSound, file_len: float, sfx_max: float) -> str:
    """The chain of the sound that is input `k`. `sfx_max` = the seconds after which a hit's tail is cut."""
    kind = EVENT_KINDS[s["kind"]] if "kind" in s else TRANSITION
    trim = ""
    play = s.get("play")
    if play:
        p0, p1 = play
        ln_ = max(0.05, min(p1, file_len) - p0)
        fo_ = min(s.get("fade_out") or 0.05, ln_)
        trim = f"atrim=start={p0:.3f}:end={p0 + ln_:.3f},asetpts=PTS-STARTPTS,afade=t=out:st={ln_ - fo_:.3f}:d={fo_:.3f},"
    elif kind.capped_tail and file_len > sfx_max:   # only a tail is capped, never a build
        trim = f"atrim=end={sfx_max:.2f},afade=t=out:st={sfx_max - 0.5:.2f}:d=0.5,"
    fi = s.get("fade_in")
    if fi:
        trim += f"afade=t=in:st=0:d={fi:.3f},"
    return (f"[{k}:a]{trim}aformat=sample_rates=48000:channel_layouts=stereo,volume={10 ** (s['gain_db'] / 20):.4f},"
            f"adelay={int(round(s['t'] * 1000))}|{int(round(s['t'] * 1000))}[s{k}]")
