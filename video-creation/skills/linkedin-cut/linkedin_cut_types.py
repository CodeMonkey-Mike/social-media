"""linkedin_cut_types.py: the shape linkedin_cut.py builds from Whisper's word timestamps (order D1-8, ticket T6,
2026-12-21).

Types only: importing this module runs nothing but definitions. linkedin_cut.py imports it for real; it is run as a
script from this folder, so this folder is first on sys.path when it loads.
"""
from typing import TypedDict


class Word(TypedDict):
    """One spoken word near the limit: its text, and its start and end in seconds of the FINAL."""
    w: str
    s: float
    e: float
