"""queue_types.py: the types of the posting-queue lib in this folder (order D1-7, 2026-12-20).

Types only: nothing here runs. longform_queue.py imports it for real, never under TYPE_CHECKING, the way
video-creation/longform-edited/graph/graph_types.py is imported, so this module imports nothing from the lib.
"""
from pathlib import Path
from typing import Any, TypedDict


class LongformJob(TypedDict):
    """longform_queue.pick_next_longform: the next long whose platform row is pending."""
    entry: dict[str, Any]      # the longs.json row, parsed JSON
    metadata: dict[str, Any]   # the same row
    video_path: Path | None    # None when the row has no video_path
    thumb_path: Path | None    # None when the row has none, or it's missing on disk
