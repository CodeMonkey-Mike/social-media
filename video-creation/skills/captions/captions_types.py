"""captions_types.py: the word shapes build_captions.py passes between its steps (order D1-8, ticket T6, 2026-12-21).

Types only: importing this module runs nothing but definitions. build_captions.py imports it for real; it is run as a
script from this folder (every caller runs it by path), so this folder is first on sys.path when it loads.
"""
from typing import NamedTuple, TypedDict


class RawWord(TypedDict):
    """One Whisper word as load_words reads it: the token (stripped) and its start and end in seconds."""
    w: str
    start: float
    end: float


class CapWord(TypedDict):
    """One word after cleanup(): its start (t), its end, and the cleaned token. What the presets group and emit."""
    t: float
    end: float
    w: str


class Spot(NamedTuple):
    """Where cleanup() stands: the token its rules look at, and what they need to know around it."""
    cur: CapWord            # the token
    core: str               # its lowercase letters and digits, what the rules compare
    nxt: CapWord | None     # the token after it, None at the end
    words: list[CapWord]    # the words emitted so far. A rule adds to them, or changes the last one
    protected: bool         # the token stands in a PROTECTED_DOUBLES run
