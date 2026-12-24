"""batch_state.py: the state classes of batch_graph.py's three graphs, the keys each one carries from node to node (cut
from batch_graph.py, order D3-1): the batch graph, the subgraph that builds one short, and lane 3.

LangGraph reads these classes and their type hints when it builds a graph, so this module is imported for real, never
under TYPE_CHECKING, and holds everything the hints name. A checkpoint stores a run's keys and values, never the class:
a key renamed here is lost to every run that was stopped before.
"""
from __future__ import annotations

from typing import Annotated, Any, List, Optional, Required, TypedDict


def _add_clip_results(old: Optional[List[dict[str, Any]]], new: Optional[List[dict[str, Any]]]) -> List[dict[str, Any]]:
    """Reducer for `clip_results`: every clip_build run adds its row. lane2_build clears the list with
    Overwrite([]) before each fan-out, so a re-drive on the same thread never sees the last run's rows."""
    return list(old or []) + list(new or [])


class BatchState(TypedDict, total=False):
    batch: Required[str]
    source: Required[Optional[str]]   # None on a --batch re-drive without --source (run.py main_batch)
    media_dir: Optional[str]
    min_sil: float               # Lane 1 longform desilence knob (canonical 0.5)
    shorts_min_sil: float        # Lane 2 5B knob (canonical 0.25)
    skip_longform: bool
    skip_shorts: bool            # --skip-shorts: no Lane 2 at all (Mike's per-run ask; persisted as pipelines.shorts=skip)
    publish_date: Optional[str]  # run.py: --publish-date, None when not given
    until: str
    approve: List[str]
    delete_4b: List[int]
    delete_2nd: List[int]
    missed: Optional[str]        # --missed "...": what the clip-strategist should have found (evals recall)
    missed_gate: str             # the gate that --missed was said at
    max_builders: int
    max_prep: Optional[int]      # clips in steps 1-3 (plan, images, image check) at once; env BATCH_MAX_PREP
    build_clips: List[int]       # per-run --clips scope for lane2_build (empty = every surviving clip)
    build_plan: dict[str, Any]   # lane2_build -> lane2_build_join: the shorts sent to clip_build, awaited, verified
    clip_results: Annotated[List[dict[str, Any]], _add_clip_results]   # one {n, slug, error} row per clip_build run
    lane3_brief: Optional[str]
    clip_brief: Optional[str]
    stub: str
    steps: dict[str, dict[str, str]]
    lane3_pid: Optional[int]
    status: str
    error: str
    waiting_gate: str
    summary: dict[str, object]


class ClipBuildState(TypedDict, total=False):
    # sent in by lane2_build (the Send payload)
    batch: Required[str]
    stub: str
    clip: Required[dict[str, Any]]   # the short's progress.json row (n, slug, ...)
    max_prep: int
    max_builders: int
    # the short's own working state
    round: int                   # the image round last started (0 = none yet in this run)
    remake: bool                 # the next images visit is a fix round
    verdict: Optional[str]       # the last image check's verdict in this run
    items: List[dict[str, Any]]  # the last valid image worklist (if a fix agent breaks the file)
    images_done: bool            # the images are settled: go build
    notes: str                   # what the builder is told about the images
    error: Optional[str]
    # handed back to the batch graph: the ONLY key that leaves the subgraph
    clip_results: Annotated[List[dict[str, Any]], _add_clip_results]


class ClipBuildOutput(TypedDict, total=False):
    clip_results: Annotated[List[dict[str, Any]], _add_clip_results]


class Lane3State(TypedDict, total=False):
    batch: Required[str]
    stub: str
    steps: dict[str, dict[str, str]]
    status: str
    error: str
