"""livestream_script_types.py: the row types the livestream-repurpose scripts build and pass on (order D1-7, 2026-12-20).

CutResult is one clip's row in <batch>/_cut_results.json, as cut_topics.stage_cut builds it. FillerMeasure is what
finish_batch.validate_filler_plan returns for one clip (its approved 5C spans and the seconds they remove).
ClipMeasures is what tighten_clips.clip_measures computes for one clip, and TightenLogRow is one clip's row in
<batch>/tighten_log.json, as tighten_clips.stage_tighten builds it.

A value copied from a plan file (clip-plan.json, tighten-plan.json, filler-plan.json) is parsed JSON: the fields
typed dict[str, Any] hold the plan's own rows as they were read.

The scripts import this module for real (the graph imports them with this folder on sys.path). It holds types only
and imports nothing from the scripts.
"""
from typing import Any, TypedDict

Span = tuple[float, float]       # (start, end) seconds on the vertical master


class CutResult(TypedDict):
    n: int                       # the clip-plan's clip_id
    slug: str
    title: str
    topic: str                   # the clip-plan's topic_id
    variant: str
    duration: float              # the cut file's seconds
    timecodes: str               # "mm:ss.ss-mm:ss.ss + ..." in assembly order
    n_segs: int
    output_mp4: str              # <slug>/<slug>-full.mp4, relative to the batch folder


class FillerMeasure(TypedDict):
    spans: list[dict[str, Any]]  # the filler-plan's spans for the clip, [] = passthrough
    removed_s: float
    base_s: float                # the tightened spine's seconds


class ClipMeasures(TypedDict):
    segs: list[Span]             # the clip's segments in assembly order, boundary re-locks applied
    removals: list[Span]
    keeps: list[Span]
    raw_dur: float
    relocked_dur: float
    tight_s: float
    voiced_total: float
    kept_voiced_s: float
    pct_voiced: float


class TightenLogRow(TypedDict):
    n: int
    slug: str
    variant: str
    raw_s: float
    relocked_s: float
    tightened_s: float
    desilenced_s: float
    span_removed_pct: float
    voiced_content_removed_pct: float
    voiced_gate: str
    min_sil_5b: float
    total_reduction_pct: float
    boundary_relock: list[dict[str, Any]] | None   # the tighten-plan's own re-lock rows
    removals: list[dict[str, Any]]                 # the tighten-plan's own removal rows
    notes: str
