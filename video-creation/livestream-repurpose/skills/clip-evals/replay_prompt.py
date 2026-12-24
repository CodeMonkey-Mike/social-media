"""replay_prompt.py: what a replay asks the clip-strategist (cut from clip_evals.py, order D3-1).

The instructions are the ones a real batch gets, word for word. A replay adds a note: nothing is cut, there is no video
to look at, and the answers are off limits.
"""
from __future__ import annotations

from typing import Any

REPLAY_NOTE = (
    "\n\nREPLAY FOR EVALUATION, NOT A PRODUCTION RUN. Nothing will be cut from this plan. The vertical master is "
    "NOT on disk: {length}. Do not run ffmpeg, ffprobe or cut_topics.py. Work ONLY from the three transcript files "
    "listed above, and from nothing else about this batch: do not open any earlier plan for it, and do not read "
    "anything else under `video-creation/livestream-repurpose/evals/` (that folder holds the answer key). Write "
    "ONLY the plan file named above, in the same schema, then finish."
)


def _length(master: Any, last: Any) -> str:
    """How long the recording is, in words: from the vertical master's seconds, or from the last word's."""
    return (f"it is {master:.0f} s long, so no segment may end after that" if master else
            f"the last word is spoken at {last:.0f} s, so no segment may end after that" if last else
            "no segment may end after the last word of the transcript")


def replay_prompt(instructions: str, master: Any, last: Any) -> str:
    return instructions + REPLAY_NOTE.format(length=_length(master, last))
