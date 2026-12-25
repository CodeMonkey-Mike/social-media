"""sound_kinds.py: the kinds of sound the event log names, and what is special about each. A new kind is a new row here."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SoundKind:
    on_a_beat: bool = False          # with a `spine pause` it starts on the first frame of its beat pause
    ends_on_its_peak: bool = False   # `CUT ON` a moment: it is cut just after its measured peak
    seated: bool = False             # its gain is measured against the voice, whatever the row says
    capped_tail: bool = False        # a file longer than --sfx-max loses its tail: only a tail is capped, never a build


# in the order of longform-edited.md section 7, which is the order the event log's tag pattern lists them
EVENT_KINDS = {
    "IMPACT": SoundKind(capped_tail=True),
    "RISER": SoundKind(ends_on_its_peak=True),
    "BRAAM": SoundKind(on_a_beat=True),
    "DRONE": SoundKind(seated=True),
    "ACCENT": SoundKind(capped_tail=True),
    "DOWNSHIFTER": SoundKind(),
    "WHOOSH": SoundKind(),
    "TEXTURE": SoundKind()}
TRANSITION = SoundKind(capped_tail=True)             # a library transition's own sound
