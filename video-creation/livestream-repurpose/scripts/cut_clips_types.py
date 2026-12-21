"""cut_clips_types.py: the rows cut_clips.py reads, builds and passes on (order D1-8, ticket T9, 2026-12-21).

WhisperSegment and WhisperWord are the transcript as Whisper writes it, with the keys cut_clips.py reads: a segment
always has start, end and text, its word list may be missing, and a word may lack its own times (the segment's are
used then). Word is one word of the flat list build_words makes. Clip is one topic: its (start, end) segments in
seconds, None where a phrase wasn't found (Span); FoundSpan is a segment with both ends found. Card is one clip's card
on the dashboard.

Types only; it imports nothing from the scripts.
"""
from typing import NotRequired, TypedDict

Span = tuple[float | None, float | None]    # (start, end) seconds; None = its phrase isn't in the transcript
FoundSpan = tuple[float, float]             # a segment with both ends found


class WhisperWord(TypedDict):
    word: str
    start: NotRequired[float]
    end: NotRequired[float]


class WhisperSegment(TypedDict):
    start: float
    end: float
    text: str
    words: NotRequired[list[WhisperWord]]


class Word(TypedDict):
    word: str        # lower case, punctuation stripped from its ends
    start: float
    end: float


class Clip(TypedDict):
    slug: str
    title: str
    segments: list[Span]
    multi: NotRequired[bool]    # set on the clips cut from two segments


class Card(TypedDict):
    slug: str
    title: str
    times: list[str]            # "m:ss–m:ss" for each segment found
    multi: bool
    duration: str               # "Xm YYs", or "0m 00s" for a skipped clip
