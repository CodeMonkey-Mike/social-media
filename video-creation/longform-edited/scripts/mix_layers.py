"""mix_layers.py: makes every bed and sound a layer of the mix: an input of ffmpeg, the filter chain for it, and its label. Each
file's length is asked just before its chain is written."""
from __future__ import annotations

from typing import NamedTuple

from bed_filter import bed_chain, has_region
from mix_meter import duration
from mix_types import Bed, EventSound, TransitionSound
from sound_filter import sound_chain


class Layer(NamedTuple):
    inputs: list[str]                # its part of ffmpeg's command line
    chain: str
    label: str


def bed_layer(k: int, b: Bed) -> Layer:
    file_len = duration(b["file"])
    restarts = b["loop"] and not has_region(b)
    if restarts:
        print(f"WARN bed {b['chapter']}: cover=loop with no loop_in_sec/loop_out_sec, falling back to a whole-file restart "
              "(music.md: loops are bar-aligned section repeats; give the region)", flush=True)
    return Layer([*(["-stream_loop", "-1"] if restarts else []), "-i", b["file"]], bed_chain(k, b, file_len), f"[m{k}]")


def sound_layer(k: int, s: EventSound | TransitionSound, sfx_max: float) -> Layer:
    return Layer(["-i", s["file"]], sound_chain(k, s, duration(s["file"]), sfx_max), f"[s{k}]")


def layers_of(beds: list[Bed], sounds: list[EventSound | TransitionSound], sfx_max: float, first_input: int) -> list[Layer]:
    """The beds, then the sounds, numbered from `first_input` on."""
    layers = [bed_layer(k, b) for k, b in enumerate(beds, first_input)]
    return layers + [sound_layer(k, s, sfx_max) for k, s in enumerate(sounds, first_input + len(beds))]
