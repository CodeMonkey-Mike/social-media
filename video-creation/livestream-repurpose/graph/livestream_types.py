"""livestream_types.py: the types batch_graph.py uses beside its three state classes (order D1-7, 2026-12-20).

A node returns only the part of the state it changes, and LangGraph merges that part in. The state classes mark the
keys every run carries (`batch`, ...) as Required, so a node's partial return is typed with an update class here
instead: NodeUpdate (a lane 3 node), BatchUpdate (a batch node) and ClipUpdate (a node of the per-short build
subgraph). A node declared to return one has every key it returns checked, so a misspelled key fails the type check.

batch_graph.py imports this module for real, never under TYPE_CHECKING: LangGraph reads each node's type hints when it
builds a graph, and a name it can't resolve there makes it skip the node's input schema. So this module imports nothing
from the graphs.
"""
import threading
from pathlib import Path
from typing import Any, TypedDict


class NodeUpdate(TypedDict, total=False):
    """What a lane 3 node returns, and the keys every batch node may return."""
    steps: dict[str, dict[str, str]]   # batch_graph._step: {node: {"status", "detail", "at"}}
    status: str                        # "failed", or "done" from verify_batch
    error: str


class BatchUpdate(NodeUpdate, total=False):
    """What a node of the batch graph returns."""
    lane3_pid: int                     # launch_lane3: the detached Lane 3 process
    build_plan: dict[str, Any]         # lane2_build: progress.json clip rows (parsed JSON) and the two limits
    clip_results: list[dict[str, Any]]  # lane2_build clears it with LangGraph's Overwrite([])
    summary: dict[str, object]         # verify_batch: one line per lane


class ClipUpdate(TypedDict, total=False):
    """What a node of the per-short build subgraph (clip_build) returns."""
    round: int
    remake: bool
    verdict: str | None
    # clip_images re-reads broll-images.json, which may be missing or malformed (broll_items gives None); the node
    # then fails on it, so None never reaches the state, but the type checker can't tell.
    items: list[dict[str, Any]] | None
    images_done: bool
    notes: str
    error: str | None
    clip_results: list[dict[str, Any]]  # the short's {n, slug, error} row; n and slug come from progress.json


class MediaPaths(TypedDict):
    """batch_graph.media_paths: every intake artifact path of a batch, derived from its media folder."""
    media_dir: Path
    name: str
    vertical: Path
    tdir: Path
    plain: Path
    chunks: Path
    words: Path
    words_json: Path
    meta: Path


class ClipSlots(TypedDict):
    """batch_graph._slots: one batch's two limits on the per-short build subgraph."""
    prep: threading.BoundedSemaphore   # clips in plan / images / image_check at once
    build: threading.BoundedSemaphore  # builders at once
    held: set[int]                     # the clip numbers holding a prep slot


class LanesStatus(TypedDict):
    """batch_graph.lanes_status: each lane's state in words, and the lanes still pending."""
    lane1_longform: str
    lane2_shorts: str
    lane3_repurpose: str
    pending: list[str]
