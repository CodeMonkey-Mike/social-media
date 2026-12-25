"""mix_dry_run.py: prints where every bed and sound starts and stops, for `--dry-run`: nothing is rendered and nothing written."""
from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from bed_filter import bed_chain
from mix_meter import duration
from mix_types import Bed, EventSound


def print_bed(b: Bed) -> None:
    print(f"  BED {b['chapter']:10} {b['t_start']:8.3f} -> {b['t_end']:8.3f}  file@{b['source_in']:.3f}  gain {b['gain_db']} dB  "
          f"fade in {b['fade_in']} / out {b['fade_out']}  automation {len(b['automation'])}  {Path(b['file']).name}")
    if b["loop_in"] is not None and b["loop_out"] is not None:
        bed_chain(0, b, duration(b["file"]))   # resolve the loop for the report
    lr = b.get("loop_resolved")
    if lr is not None:
        print(f"      LOOP {lr['loop_in']:.3f}-{lr['loop_out']:.3f}s x{lr['extra_passes']} extra pass(es), head trim {lr['head_trim']}s, "
              f"tail trim {lr['tail_trim']}s, {'END-aligned' if b.get('align_end') else 'start-aligned'}")
    elif b["loop"]:
        print("      LOOP: whole-file restart (no region given; music.md wants loop_in_sec/loop_out_sec)")


def print_sound(x: EventSound) -> None:
    print(f"  SFX {x['kind']:11} {x['t']:8.3f}  src {x['source_t']:8.3f}  {x['gain_db']:6.1f} dB  {x.get('placed', ''):12} "
          f"play {x.get('play')} fi {x.get('fade_in')} fo {x.get('fade_out')}  {Path(x['file']).name}")


def print_mix(beds: Sequence[Bed], sounds: Sequence[EventSound]) -> None:
    for b in beds:
        print_bed(b)
    for x in sounds:
        print_sound(x)
    print("DRY-RUN (nothing rendered)")
