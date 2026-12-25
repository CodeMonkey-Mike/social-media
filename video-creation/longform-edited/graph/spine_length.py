"""spine_length.py: says how long a video's final spine is, for a node that goes on without one."""
from pathlib import Path
from typing import Optional

from media_probe import probe_duration


def spine_length(spine: Optional[Path]) -> float:
    """In seconds. 0.0 when there is no spine, or none that ffprobe can measure."""
    return (probe_duration(spine) or 0.0) if spine else 0.0
