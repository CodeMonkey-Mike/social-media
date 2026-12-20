"""script_types.py: the row types the longform-edited scripts share (order D1-7, 2026-12-20).

WindowRow is one visible window of the FINAL spine with its kind, as window_kinds.visible_windows returns it (read by
build_project_captions.py, list_face_joins.py and measure_face_reframe.py). SwapSidecar is the sidecar JSON
face_swap_batch.py writes next to a returned background-swap clip (<name>-higgsfield-bg-swap.json) and reads back for
its preview.

The scripts import this module for real. It holds types only and imports nothing from the scripts.
"""
from typing import Any, TypedDict


class WindowRow(TypedDict):
    n: int               # the AS-RECORDED.md FACE-windows row number
    a: float             # window start, FINAL-spine seconds
    z: float             # window end
    kind: str | None     # "face" / "screenshare"; None only while visible_windows is still reading a mixed-mode row


class SwapSidecar(TypedDict):
    name: str
    clip: str
    clip_frames: int | None          # None when ffprobe gives no frame count
    clip_s: float
    fps: int
    window_s: list[float]            # [w0, w1], FINAL-spine seconds
    window_frames: list[int]
    window_starts_at_clip_s: float
    window_starts_at_clip_frame: int
    built_from: str
    retime: dict[str, Any]           # the parsed .retime.json report (retime_swap_to_voice.py), {} when none
